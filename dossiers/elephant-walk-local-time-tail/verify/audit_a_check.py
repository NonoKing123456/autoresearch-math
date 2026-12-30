"""Independent finite-horizon checks for the elephant-walk occupation proof.

Run with python verify/audit_a_check.py. Only the standard library is needed.
"""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import expm1, lcm, log1p, pi, sqrt


def check_last_visits(a, end=11):
    """Compare path weights with backward restart probabilities after each cutoff."""
    # Every path has a common denominator; keep integer weights on the tree.
    den = a.denominator
    num = a.numerator
    denominator = 2
    for j in range(1, end):
        denominator *= 2 * den * j

    zero_mass = [0] * (end + 1)
    # Store only the zero times, pooling paths with the same observations.
    skeletons = defaultdict(int)
    for steps in product((-1, 1), repeat=end):
        position = steps[0]
        weight = 1
        visits = []
        for j, step in enumerate(steps[1:], 1):
            weight *= den * j + step * num * position
            position += step
            if position == 0:
                visits.append(j + 1)
        skeletons[tuple(visits)] += weight
        for k in visits:
            zero_mass[k] += weight
    assert sum(skeletons.values()) == denominator

    # Independently solve the backward recurrence for the number of zeros
    # strictly after time j. Include sites of both signs and the terminal time.
    law = {x: (Fraction(1),) for x in range(-end, end + 1, 2)}
    restart_laws = {}
    if end % 2 == 0:
        restart_laws[end] = law[0]
    for j in range(end - 1, 0, -1):
        previous = {}
        for x in range(-j, j + 1, 2):
            counts = [Fraction(0)] * (end - j + 1)
            for direction in (-1, 1):
                y = x + direction
                p = (1 + direction * a * x / j) / 2
                for h, mass in enumerate(law[y]):
                    counts[h + (y == 0)] += p * mass
            previous[x] = counts
        law = previous
        if j % 2 == 0:
            restart_laws[j] = law[0]

    for cutoff in range(end + 1):
        late_hit_weight = sum(w for times, w in skeletons.items()
                              if times and times[-1] > cutoff)
        for m in range(1, end // 2 + 3):
            truncated_weight = sum(
                w * min(m, sum(t > cutoff for t in times))
                for times, w in skeletons.items()
            )
            from_restarts = sum(zero_mass[k] * sum(law_at_zero[:m])
                                for k, law_at_zero in restart_laws.items() if k > cutoff)
            assert truncated_weight == from_restarts <= m * late_hit_weight


def check_spatial_grids(a, end=10):
    """Exhaustively check signed Tanaka comparisons and the dyadic oscillation bound."""
    scale = lcm(*range(1, end)) * a.denominator
    for steps in product((-1, 1), repeat=end):
        path = [0]
        for step in steps:
            path.append(path[-1] + step)
        mu = [0] + [path[j] * a.numerator * (scale // (a.denominator * j))
                    for j in range(1, end)]
        for r in (1, 2, 3):
            split = r * r
            width = 1 << (2 * r - 1).bit_length()
            grid = range(-r, -r + width + 1)
            for u, v, early in ((1, split, True), (split, end, False)):
                noise = {}
                count = {}
                for x in grid:
                    count[x] = path[u:v].count(x)
                    noise[x] = sum(((path[j] > x) - (path[j] < x))
                                   * (steps[j] * scale - mu[j]) for j in range(u, v))
                osc = max(noise[x] for x in range(-r, r+1)) - min(
                    noise[x] for x in range(-r, r+1))
                mesh = width
                chain = 0
                while mesh:
                    chain += max(abs(noise[x + mesh] - noise[x])
                                 for x in range(-r, -r + width, mesh))
                    mesh //= 2
                assert osc <= 2 * chain
                for x in range(-r, r + 1):
                    if early:
                        outer = -r if x < 0 else r
                        bound = 2 * abs(x - outer) * scale + abs(noise[x] - noise[outer])
                        assert (count[x] - count[outer]) * scale <= bound
                    else:
                        drift = 2 * sum(abs(mu[j]) for j in range(u, v) if abs(path[j]) <= r)
                        assert abs(count[x] - count[0]) * scale <= 2 * abs(x) * scale + osc + drift


def lattice_second_moment(a, k):
    """Propagate E[H^i; S_j=x], i=0,1. Accumulate the increments of E[H^2]."""
    mass = [1.0]
    first = [0.0]
    second = 0.0
    for elapsed in range(k):
        if elapsed % 2 == 0:
            mid = elapsed // 2
            second += 2 * first[mid] + mass[mid]
            first[mid] += mass[mid]
        next_mass = [0.0] * (elapsed + 2)
        next_first = [0.0] * (elapsed + 2)
        for i, prob in enumerate(mass):
            x = 2 * i - elapsed
            right = (1 + a * x / (k + elapsed)) / 2
            next_mass[i] += (1 - right) * prob
            next_mass[i + 1] += right * prob
            next_first[i] += (1 - right) * first[i]
            next_first[i + 1] += right * first[i]
        mass, first = next_mass, next_first
    assert abs(sum(mass) - 1.0) < 1e-12
    return second / k


def diffusion_second_moment(a, bins):
    """Integrate twice the joint zero density on 1<s<t<2.

    Given Y_s=0, Var(Y_t) = t^(2a) s^(-delta)
    * [1-(t/s)^(-delta)]/delta. Use t=s+h to avoid cancellation.
    """
    delta = 2 * a - 1

    def density(start, h):
        clock = start ** (-delta) * (-expm1(-delta * log1p(h / start))) / delta
        return 1 / ((start + h) ** a * sqrt(2 * pi * clock))

    total = 0.0
    for i in range(bins):
        u = (i + 0.5) / bins
        s = 1 + u * u
        inner = 0.0
        for j in range(bins):
            v = (j + 0.5) / bins
            h = (2 - s) * v * v
            inner += 2 * (2 - s) * v * density(s, h)
        total += 2 * u * density(1, u*u) * inner
    return 2 * total / bins**2


def main():
    for a in (Fraction(50001, 100000), Fraction(3, 4), Fraction(99999, 100000)):
        for end in (10, 11):
            check_last_visits(a, end)
        check_spatial_grids(a)
        target = diffusion_second_moment(float(a), 256)
        assert abs(diffusion_second_moment(float(a), 128) - target) < 0.0002
        moments = [lattice_second_moment(float(a), k) for k in (64, 256, 1024)]
        errors = [abs(m - target) for m in moments]
        assert errors[0] > errors[1] > errors[2] and errors[2] < 0.035, (a, moments, target)
        print(f"a={a}, exact cutoff and spatial checks passed; "
              f"E[H^2]/k = {moments[-1]:.6f} at k=1024, diffusion = {target:.6f}")


if __name__ == "__main__":
    main()
