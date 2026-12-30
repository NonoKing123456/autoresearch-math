"""Independent checks for (8)-(11) and (17)-(19). Standard library only."""

from itertools import pairwise
from math import fsum, isclose, log, pi, sqrt
from random import Random


def check_plateau(a, b):
    """Radial subsolution on the unit disk with U constant on [a,b]."""
    def outer(r):
        return (1 - r**2) / 4 + b**2 * log(r) / 2

    level = outer(b)
    peak = level + a**2 / 4

    def volume(t):
        if t >= level:
            return pi * max(0, a**2 - 4 * (t - level))
        lo, hi = b, 1.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if outer(mid) > t:
                lo = mid
            else:
                hi = mid
        return pi * ((lo + hi) / 2)**2

    # The strict superlevel omits the entire annular plateau at its height.
    jump = pi * (b**2 - a**2)
    assert isclose(pi * b**2 - volume(level), jump, abs_tol=2e-15)
    assert volume(level - 1e-10 * level) > pi * b**2

    # Density one on the plateau and a positive normal derivative jump a/2
    # on its inner circle account for all of the measure 1 + Laplacian(U).
    interface_mass = 2 * pi * a * (a / 2)
    for low, high in ((0, level), (level, peak)):
        for fraction in (0.01, 0.2, 0.5, 0.8, 0.99):
            t = low + fraction * (high - low)
            step = 1e-5 * min(t - low, high - t)
            m = volume(t)
            drop = (volume(t - step) - volume(t + step)) / (2 * step)
            mu = interface_mass + jump if t < level else 0
            perimeter = 2 * pi * sqrt(m / pi)
            assert isclose(perimeter**2, drop * (m - mu), rel_tol=5e-7)
            assert drop / (4 * pi) - 1 >= mu / m - 5e-7
            assert peak - t - 1e-14 <= m / (4 * pi) <= 0.25 - t + 1e-14

    # Integrate -H'-1 using the endpoints of its two continuous branches.
    continuous_excess = ((pi - pi * b**2) + volume(level)) / (4 * pi) - peak
    assert continuous_excess >= -1e-14
    assert isclose(0.25 - peak, continuous_excess + jump / (4 * pi))


def check_shells(n, radii, occupied, field):
    """Exact shell integrals up to roundoff, with volume normalized by omega_n."""
    volumes = [hi**n - lo**n for lo, hi in pairwise(radii)]
    areas = [n * hi**(n - 1) for hi in radii[1:]]

    def integral(values):
        return fsum(x * v for x, v in zip(values, volumes))

    def variation(values):
        return fsum(area * abs(right - left)
                    for area, (left, right) in zip(areas, pairwise([*values, 0])))

    v = integral(occupied)
    if v < 0.5:
        return False
    perimeter = variation(occupied)
    # Extend F constantly outside B_1. Charge its jumps on the closure of E.
    df = fsum(areas[i] * abs(right - left)
              for i, (left, right) in enumerate(pairwise(field))
              if occupied[i] or occupied[i + 1])
    sorted_masses = sorted((x, mass) for x, mass, inside
                           in zip(field, volumes, occupied) if inside)
    cumulative = 0.0
    for median, mass in sorted_masses:
        cumulative += mass
        if cumulative >= v / 2:
            break
    lam = n / v**(1 / n)
    excess = perimeter - lam * v
    allowance = 1e-11 * n
    for sign in (-1, 1):
        h = [inside * min(1, max(0, sign * (x - median)))
             for x, inside in zip(field, occupied)]
        k = [inside - val for inside, val in zip(occupied, h)]
        assert variation(h) + variation(k) <= perimeter + 2 * df + allowance
        assert (2**(1 / n) - 1) * lam * integral(h) <= excess + 2 * df + allowance
        assert variation(h) <= excess + 2 * df + lam * integral(h) + allowance
    g = [inside * min(1, abs(x - median)) for x, inside in zip(field, occupied)]
    crossing_bound_set = fsum(max(0, hi**n - max(lo, 1 - val)**n)
                              for (lo, hi), val in zip(pairwise(radii), g))
    # From the proof of (19), interior mass costs at most 2 int(g) and
    # outer mass at most 2(n int(g) + TV(g)). Radial jumps are included.
    assert crossing_bound_set <= 2 * ((n + 1) * integral(g) + variation(g)) + allowance
    return True


def main():
    plateaus = [(0.01, 0.9), (0.2, 0.201), (0.5, 0.75), (0.85, 0.95)]
    for a, b in plateaus:
        check_plateau(a, b)

    rng = Random(710291)
    count = 0
    for n in (2, 3, 5, 12, 32):
        for thickness in (0.1, 1e-3, 1e-8):
            radii = [0, thickness, 1 - thickness, 1.0]
            for mask in ([1, 1, 1], [0, 1, 1], [1, 1, 0]):
                for values in ([0, 0, 0], [1e6, 0, thickness], [0, 1e6, -1e6]):
                    count += check_shells(n, radii, mask, values)
        for _ in range(240):
            radii = [0, *sorted(rng.random() for _ in range(12)), 1.0]
            mask = [rng.random() < 0.75 for _ in radii[1:]]
            field = [rng.choice((-1e4, -0.5, 0, 1e-6, 0.2, 2)) for _ in mask]
            count += check_shells(n, radii, mask, field)
    assert count > 900
    print(f"{len(plateaus)} positive-height plateaus, 40 regular levels, "
          f"{count} BV shell configurations passed.")


if __name__ == "__main__":
    main()
