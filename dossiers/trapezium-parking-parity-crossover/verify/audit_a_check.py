"""Independent audit of selected gaps and the two line intensities in (5)-(6).

Run with standard Python. The line experiment samples a marked Poisson process
in space first and replays its trials in time order, testing every particle.
"""
from bisect import bisect_left
from fractions import Fraction as Q
from math import exp, expm1, sqrt
from random import Random
from statistics import mean, stdev


def clearance(first, second, c):
    return 1 if first == second else c


def feasible(particles, sign, length, c):
    """Positive-length components outside the union of all forbidden bands."""
    blocked = sorted((x - clearance(s, sign, c), x + clearance(s, sign, c))
                     for x, s in particles)
    result = []
    end = 0
    for low, high in blocked:
        if low > end:
            result.append((end, min(low, length)))
        end = max(high, end)
    if end < length:
        result.append((end, length))
    return [(lo, hi) for lo, hi in result if hi > lo]


def test_stopped_law():
    delta = Q(1, 4)
    eps = Q(1, 10**12)
    cases = 0
    for b in (Q(0), eps * 4, Q(1, 32), Q(1, 20)):
        c = (1 + b) / 2
        for u in sorted({eps, b - eps, b, b + eps, delta / 2, delta - eps}):
            if not 0 < u < delta:
                continue
            length = 1 + c + u
            ends = [(0, 1), (length, -1)]
            mass = [Q(0), Q(0)]
            for s in (-1, 1):
                for lo, hi in feasible(ends, s, length, c):
                    # Only a gap reaching the sum of two clearances can open
                    # or close a positive-length window for the next trial.
                    cuts = {lo, hi}
                    for x, endpoint_sign in ends:
                        for next_sign in (-1, 1):
                            offset = (clearance(s, next_sign, c)
                                      + clearance(next_sign, endpoint_sign, c))
                            threshold = offset if x == 0 else length - offset
                            if lo < threshold < hi:
                                cuts.add(threshold)
                    edges = sorted(cuts)
                    for left, right in zip(edges, edges[1:]):
                        one = ends + [((left + right) / 2, s)]
                        windows = [(k, start, stop) for k in (-1, 1)
                                   for start, stop in feasible(one, k, length, c)]
                        assert len(windows) <= 1
                        if windows:
                            k, start, stop = windows[0]
                            for y in (start, (start + stop) / 2, stop):
                                final = sorted(one + [(y, k)])
                                assert all(i[1] != j[1] for i, j in zip(final, final[1:]))
                                assert all(not feasible(final, z, length, c) for z in (-1, 1))
                        mass[bool(windows)] += right - left
            assert sum(mass) == 2 * u
            assert mass[0] / sum(mass) == min(1, b / u)
            cases += 1
    print(f"Exact first-split defect probabilities passed for {cases} threshold cases.")


WIDTH = 40
TIMES = (0.35, 1.0)
REPEATS = 1200


def line_history(rng):
    # At time 1, trial locations on the line are a rate-2 Poisson process.
    # An empty spatial interval longer than 1 disconnects its two sides.
    # Keep a margin wider than every measured gap so omission of a distant
    # neighbour cannot affect a length bin or selected-birth observation.
    trials = []
    for direction in (-1, 1):
        x = -4.0
        while True:
            jump = rng.expovariate(2 * TIMES[-1])
            if (direction < 0 or x >= WIDTH + 4) and jump > 1:
                break
            x += direction * jump
            trials.append((rng.random() * TIMES[-1], x, rng.choice((-1, 1))))
    return sorted(trials)


def observe(trials, b):
    c = (1 + b) / 2
    particles = []
    births = index = 0
    values = []
    for t in TIMES:
        while index < len(trials) and trials[index][0] <= t:
            _, x, s = trials[index]
            index += 1
            if any(abs(x - y) < clearance(s, k, c) for y, k in particles):
                continue
            pos = bisect_left(particles, (x, s))
            if 0 <= x < WIDTH:
                neighbours = particles[max(0, pos - 1):pos + 1]
                births += sum(s != k and 1 + c < abs(y - x) < 1 + c + 0.25
                              for y, k in neighbours)
            particles.insert(pos, (x, s))
        counts = [0, 0]
        for (x, s), (y, k) in zip(particles, particles[1:]):
            if 0 <= x < WIDTH and 2 <= y - x < 3:
                counts[s != k] += 1
        values.extend([*counts, births])
    return values


def ein(z):
    # Integral of (1-exp(-v))/v obtained from the exponential series.
    term = total = z
    for n in range(2, 60):
        term *= -z / n
        total += term / n
        if abs(term) < 1e-18:
            break
    return total


def predicted(b):
    c = (1 + b) / 2

    def amplitude(t):
        return 2 * t**2 * exp(-ein(2 * t) - ein(2 * c * t))

    def birth_rate(t):
        if t == 0:
            return 0
        slope = amplitude(t) * (exp(-2 * t) + exp(-2 * c * t)) / t
        return slope * (-expm1(-0.5 * t)) / (2 * t)

    result = []
    for t in TIMES:
        # Integrate the long-gap density over [2,3) and the selected-child
        # birth rate over u in (0,1/4) and time up to t.
        count = WIDTH * amplitude(t) * exp(-2 * (1 - c) * t) * (-expm1(-2 * t)) / (2 * t)
        panels = 256
        h = t / panels
        area = birth_rate(0) + birth_rate(t)
        area += sum((4 if i % 2 else 2) * birth_rate(i * h) for i in range(1, panels))
        result.extend([count, count, WIDTH * h * area / 3])
    return result


def test_line_intensities():
    for b in (0, 0.05):
        rng = Random(86347)
        rows = [observe(line_history(rng), b) for _ in range(REPEATS)]
        deviations = []
        for sample, target in zip(zip(*rows), predicted(b)):
            error = stdev(sample) / sqrt(REPEATS)
            deviation = abs(mean(sample) - target) / error
            assert deviation < 6, (b, mean(sample), target, error)
            deviations.append(deviation)
        print(f"b={b}: six finite-time intensity checks, max deviation "
              f"{max(deviations):.2f} Monte Carlo standard errors.")


if __name__ == "__main__":
    test_stopped_law()
    test_line_intensities()
