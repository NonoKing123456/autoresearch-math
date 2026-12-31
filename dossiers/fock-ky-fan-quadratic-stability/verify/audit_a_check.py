"""Independent checks for the Fock Ky Fan stability proof. Run with python -IS."""
from itertools import accumulate
from math import acos, ceil, exp, factorial, fsum, lgamma, log, pi, sqrt
from random import Random


def poisson(j, t):
    if t == 0:
        return float(j == 0)
    return exp(j * log(t) - t - lgamma(j + 1))


def amplified(modes, gain):
    """Emit the photon-addition law separately for every occupied input mode."""
    out = []
    for mode in modes:
        i = mode
        mass = gain ** (-mode - 1)
        while True:
            if len(out) <= i:
                out.extend([0.] * (i + 1 - len(out)))
            out[i] += mass
            ratio = (1 - 1 / gain) * (i + 1) / (i + 1 - mode)
            # Later ratios only decrease, giving a geometric bound on the tail.
            if ratio < 1 and mass * ratio / (1 - ratio) < 1e-15:
                break
            mass *= ratio
            i += 1
    assert abs(fsum(out) - len(modes)) < 2e-12
    return sorted(out, reverse=True)


def disk_eigenvalues(area, count):
    # L_j is the Poisson probability above j. Sum from the far tail to avoid
    # subtracting from one. The omitted Poisson mass is below roundoff here.
    cutoff = max(count + 1, ceil(2 * area + 100))
    assert poisson(cutoff, area) / (1 - area / (cutoff + 1)) < 1e-17
    tails = list(accumulate(poisson(j, area) for j in range(cutoff, 0, -1)))
    return tails[::-1][:count]


def check_finite_gain():
    rng = Random(37801)
    inputs = [(0, 1), (0, 17), (8, 13, 30), (0, 1, 21, 22)]
    inputs += [tuple(sorted(rng.sample(range(21), n))) for n in (2, 4, 6)]
    levels = (0.03, 0.23, 0.61, 0.985)
    chains = hinges = 0
    for modes in inputs:
        rank = len(modes)
        endpoint = 2 * max(modes) + 32
        intervals = 8192
        step = endpoint / intervals
        densities = [fsum(poisson(j, i * step) for j in modes)
                     for i in range(intervals + 1)]
        # Beyond endpoint every summand decreases, so all hinges vanish.
        assert densities[-1] < min(levels)
        integrals = []
        for b in levels:
            values = [max(v - b, 0.) ** 2 for v in densities]
            integrals.append(step * (fsum(values) - (values[0] + values[-1]) / 2))
        # Q' and Q'' are Poisson averages of first and second differences
        # of indicator coefficients. Thus |Q'|<=1, |Q''|<=2 and the hinge
        # integrand has 6-Lipschitz derivative, including at a crossing.
        quad_error = endpoint * step ** 2 / 2 + 5e-12
        for g in (1.001, 1.7, 5., 24.):
            spectrum = amplified(modes, g)
            passive = amplified(range(rank), g)
            dimension = max(len(spectrum), len(passive))
            spectrum += [0.] * (dimension - len(spectrum))
            passive += [0.] * (dimension - len(passive))
            gaps = list(accumulate(x - y for x, y in zip(passive, spectrum)))
            assert min(gaps) >= -3e-12
            for b, integral in zip(levels, integrals):
                spectral = fsum(max(g * v - b, 0.) ** 2 for v in spectrum) / g
                assert -quad_error <= spectral - integral <= rank / (g - 1) + quad_error
                hinges += 1
            for s in (0.09, 2.4, 11.):
                weights = disk_eigenvalues(g * s, dimension)
                weighted = fsum(v * w for v, w in zip(spectrum, weights))
                maximum = fsum(disk_eigenvalues(s, rank))
                deficit = fsum(poisson(m, g * s) * gap for m, gap in enumerate(gaps, 1))
                assert abs(maximum - weighted - deficit) < 3e-12
                # Choose a disconnected set that probes the largest occupied mode.
                mode_count = max(modes) + 1
                start = mode_count + s / 3
                inner, left, right = [disk_eigenvalues(t, mode_count)
                                      for t in (s / 3, start, start + 2 * s / 3)]
                integral = fsum(inner[j] + right[j] - left[j] for j in modes)
                assert integral <= weighted + 3e-12
                chains += 1
    print(f"Finite-gain deficit chains: {chains}. Spectral versus density hinge tests: {hinges}.")


def disk_overlap(r, radius, shift):
    """Area of the disk intersection in coordinates with area element dx dy / pi."""
    if shift >= r + radius:
        return 0.
    if shift <= abs(r - radius):
        return min(r, radius) ** 2
    x = (shift ** 2 + r ** 2 - radius ** 2) / (2 * shift)
    y = shift - x

    def segment(a, chord):
        cosine = min(1., max(-1., chord / a))
        return a ** 2 * acos(cosine) - chord * sqrt(max(0., a ** 2 - chord ** 2))

    return (segment(r, x) + segment(radius, y)) / pi


def check_sharpness():
    cases = 0
    worst = 0.
    for rank, s in ((2, 0.45), (2, 10.), (4, 2.5), (7, 6.)):
        radius = sqrt(s)
        count = 120
        base = disk_eigenvalues(s, count)
        for divisor in (32, 64, 128):
            h = s / divisor
            small, large = sqrt(s - h), sqrt(s + h)
            low = disk_eigenvalues(s - h, count)
            high = disk_eigenvalues(s + h, count)
            spectrum = sorted((u + w - v for u, v, w in zip(low, base, high)), reverse=True)
            # Every omitted mode is bounded by the maximum of its integrand
            # times the area. The bound decreases with mode above count.
            tail_bound = s * (s + h) ** count / factorial(count)
            assert tail_bound < spectrum[rank - 1]
            coefficient = fsum(base[i] - spectrum[i] for i in range(rank)) / h ** 2
            relative = abs(coefficient / poisson(rank - 1, s) - 1)
            assert relative < 0.02
            if divisor == 128:
                worst = max(worst, relative)

            # Rotation reduces translation to a scalar distance. Between grid
            # points the symmetric difference is 4R/pi-Lipschitz in distance,
            # by slicing a translated disk along the direction of motion.
            stop = large + radius
            cells = ceil(stop * radius * 12 / h)
            mesh = stop / cells
            best = 2 * s
            for i in range(cells + 1):
                a = i * mesh
                overlap = (disk_overlap(small, radius, a) + disk_overlap(large, radius, a)
                           - disk_overlap(radius, radius, a))
                best = min(best, 2 * (s - overlap))
            assert best - 2 * radius * mesh / pi >= h - 1e-10
            assert best <= 2 * h + 1e-10
            cases += 1
    print(f"Annular spectra and translation minima: {cases}. "
          f"Largest relative coefficient error at h=s/128: {worst:.3g}.")


if __name__ == "__main__":
    check_finite_gain()
    check_sharpness()
