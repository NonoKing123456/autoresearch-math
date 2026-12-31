"""Exact arithmetic and direct EJR+ checks for PROOF_NOTE.md (stdlib only)."""

from fractions import Fraction
from itertools import combinations, combinations_with_replacement
from random import Random


def floor_term(k):
    return (k - 1) ** 2 // 4


def arithmetic():
    count = 0
    for k in range(3, 1001):
        F = floor_term(k)
        # E_s has denominator s*(k-1).
        for t in range(1, k + 1):
            q = k - t
            num = t * q * (k - 1) - k * F
            assert num <= t * q
            if t == 1 or num <= 0:
                continue
            count += 1
            assert (k - 2 * t) ** 2 <= k
            E = Fraction(num, t * (k - 1))
            D = max(0, q - 1 - Fraction(k * F, (t + 1) * (k - 1)))
            p = Fraction(q, k - 1)
            g = 1 - Fraction(F, t * (k - 1))
            assert 2 * g >= p and E <= p and E + D <= 1
            assert 3 * E <= 2
            if t >= 3:
                assert 3 * E + D <= 2
            if 2 * E > 1:
                assert k == 2 * t and E == p == g
                if t >= 4:
                    assert 5 * E + 3 * D <= 4
            m = (k * q + k - 2 + q) // (k - 1 + q)
            s = k + 2 - m
            assert m <= q and 2 * s > k and (2 * s - k) ** 2 > k
    print("Positive E pairs checked through k=1000:", count)


def sampling():
    # U = r/(k-1) tests every distinct outcome of the floor differences.
    count = 0
    for k in range(3, 51):
        for q in range(1, k - 1):
            denom = k - 1 + q
            m = (k * q + denom - 1) // denom
            frequency = [0] * k
            for r in range(k - 1):
                selected = 0
                for j in range(1, k + 1):
                    if j == 1 or ((j - 1) * q + r) // (k - 1) > (
                        (j - 2) * q + r
                    ) // (k - 1):
                        frequency[j - 1] += 1
                        selected += 1
                    assert min(m, selected) * denom >= j * q
                assert selected == q + 1
                count += 1
            assert frequency == [k - 1] + [q] * (k - 1)
    print("Sampling outcomes checked:", count)


def evaluate(profile, k, c):
    """Approval masks with integer multiplicities. Enumerate all committees."""
    n = sum(weight for _, weight in profile)
    optimum = fair = 0
    for seats in combinations(range(c), k):
        W = sum(1 << i for i in seats)
        reps = [(a, w, (a & W).bit_count()) for a, w in profile]
        coverage = sum(w for _, w, r in reps if r)
        optimum = max(optimum, coverage)
        if coverage <= fair:
            continue
        if all(
            k * sum(w for a, w, r in reps if r < ell and a & (1 << i)) < ell * n
            for i in range(c) if not W & (1 << i)
            for ell in range(1, k + 1)
        ):
            fair = coverage
    scale = k * (k - 1)
    assert fair * scale >= optimum * (scale - floor_term(k)), (profile, k, c)
    return optimum, fair


def antecedents():
    """Check the older profiles with full lists, plus the shortened even lists."""
    for k in range(2, 1001):
        target = 1 - Fraction(floor_term(k), k * (k - 1))
        baseline = 1 - Fraction(k * k // 4, k * k)
        assert baseline < target
        voters = k + (k % 2)
        singletons = 2 * k - voters
        opt = voters + min(singletons, k - 1)
        # With disjoint lists the large party requires voters/2 representatives.
        fair = voters + k - voters // 2
        if k % 2:
            assert opt == 2 * k and Fraction(fair, opt) == target
        else:
            assert opt == 2 * k - 1
            assert Fraction(fair, opt) - target == Fraction(
                k - 2, 4 * (2 * k - 1) * (k - 1)
            )
        if k <= 9:
            for length in ([k] if k % 2 else [k, k // 2]):
                profile = [((1 << length) - 1, voters)]
                profile += [(1 << (length + i), 1) for i in range(singletons)]
                assert evaluate(profile, k, length + singletons) == (opt, fair)
    print("Prior examples checked through k=1000, with committee enumeration through k=9")


def elections():
    for k in range(2, 13):
        t = (k + 1) // 2
        profile = [((1 << t) - 1, t * (k - 1))]
        profile += [(1 << (i + t), k - t) for i in range(k - 1)]
        n = k * (k - 1)
        assert evaluate(profile, k, t + k - 1) == (n, n - floor_term(k))
    print("Sharp examples checked through k=12")
    count = 0
    for c, n in [(3, 5), (4, 5), (5, 3)]:
        for masks in combinations_with_replacement(range(1 << c), n):
            profile = [(a, 1) for a in masks]
            for k in range(2, c):
                evaluate(profile, k, c)
                count += 1
    print("Exhaustive anonymous elections and committee sizes checked:", count)
    rng = Random(1729)
    for _ in range(2000):
        k = rng.randint(2, 8)
        c = k + rng.randint(1, 4)
        profile = [(rng.randrange(1 << c), rng.randint(1, 30))
                   for _ in range(rng.randint(2, 12))]
        evaluate(profile, k, c)
    print("Random integer-weight profiles checked: 2000")


if __name__ == "__main__":
    arithmetic()
    sampling()
    antecedents()
    elections()
