"""Finite checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""

from collections import Counter
from itertools import product
from math import exp, expm1, fsum, gcd, log, pi


def check_integrals():
    # Midpoint quadrature in u = log(x) handles the singularity at zero.
    step = 0.001
    xs = [exp((i + 0.5) * step) for i in range(-50000, 4000)]
    h = [-log(-expm1(-x)) for x in xs]
    h_mean = step * fsum(x * a for x, a in zip(xs, h))
    g_mean = step * fsum(x * x / expm1(x) for x in xs)
    h_second = step * fsum(x * a * a for x, a in zip(xs, h))
    # Sum through 100000 with an integral approximation to the tail.
    n = 100000
    zeta3 = fsum(k ** -3 for k in range(1, n + 1)) + 0.5 / n**2
    assert abs(h_mean - pi**2 / 6) < 1e-12
    assert abs(g_mean - pi**2 / 6) < 1e-12
    assert abs(h_second - 2 * zeta3) < 1e-12
    print(f"Integrals h, g, h^2 = {h_mean:.12f}, {g_mean:.12f}, {h_second:.12f}")


def check_collisions():
    # Equal first two costs allow several labels from one block.
    costs = (2, 2, 3)
    vectors = [
        (a, b, c)
        for a, b, c in product(*(range(10 // x + 1) for x in costs))
        if 7 <= 2 * a + 2 * b + 3 * c <= 10
    ]
    n = len(vectors)
    differences = Counter(
        tuple(x - y for x, y in zip(v, w)) for v in vectors for w in vectors
    )
    assert differences[(0, 0, 0)] == n
    for m in range(1, 13):
        samples = list(product(range(m), repeat=3))
        predicted = 0
        for (a, b, c), multiplicity in differences.items():
            hits = sum((a * u + b * v + c * w) % m == 0 for u, v, w in samples)
            divisor = gcd(m, a, b, c)
            assert m * hits == len(samples) * divisor
            predicted += multiplicity * (divisor - 1)
        observed = 0
        for u, v, w in samples:
            counts = Counter((a * u + b * v + c * w) % m for a, b, c in vectors)
            # Clear denominators in (15) and sum over all samples.
            excess = m * sum(k * k for k in counts.values()) - n * n
            assert (m - len(counts)) * n * n <= m * excess
            observed += excess
        assert observed == len(samples) * predicted
    print(f"Collision and missing-class checks passed for m=1..12, {n} vectors, "
          f"{len(differences)} differences")


def check_translations():
    # Sum over all shifts, including zero, for every possible initial subset.
    checked = 0
    for m in range(1, 13):
        for mask in range(1 << m):
            covered = {i for i in range(m) if mask & (1 << i)}
            missing = m - len(covered)
            total = 0
            for shift in range(m):
                enlarged = covered | {(a + shift) % m for a in covered}
                total += m - len(enlarged)
            assert total == missing * missing
            checked += 1
    print(f"Translation identity passed for all {checked} subsets with m=1..12")


if __name__ == "__main__":
    check_integrals()
    check_collisions()
    check_translations()
