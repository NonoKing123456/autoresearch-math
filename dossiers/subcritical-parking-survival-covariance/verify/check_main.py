"""Independent finite checks for PROOF_NOTE.md. Run with Python 3, stdlib only."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb


def catalan(k):
    return comb(2 * k, k) // (k + 1)


def check_synchronous_gaps(k, steps=192):
    """Enclose the sum of no-exit success probabilities over balanced words.

    Sites are 0,...,2k-1. States keep vacant spots and the multiset of
    active locations. At a tie, exactly one arrival stays. Future directions
    are fresh and the identity of the winner is irrelevant for this check.
    Use a common denominator 2**k per step, padding unused random bits.
    """
    sites = frozenset(range(2 * k))
    counts = Counter((sites.difference(cars), cars)
                     for cars in combinations(range(2 * k), k))
    finished = (frozenset(), ())
    transitions = {}
    denominator = 1
    for _ in range(steps):
        new = Counter()
        for state, weight in counts.items():
            if state not in transitions:
                holes, cars = state
                assert len(holes) == len(cars)
                out = Counter()
                for jumps in product((-1, 1), repeat=len(cars)):
                    arrivals = [x + dx for x, dx in zip(cars, jumps)]
                    if not sites.issuperset(arrivals):
                        continue
                    filled = holes.intersection(arrivals)
                    for x in filled:
                        arrivals.remove(x)
                    dest = (holes - filled, tuple(sorted(arrivals)))
                    out[dest] += 1 << (k - len(cars))
                transitions[state] = out
            for dest, multiplicity in transitions[state].items():
                new[dest] += weight * multiplicity
        counts = new
        denominator <<= k
    lo = Fraction(counts[finished], denominator)
    hi = Fraction(sum(counts.values()), denominator)
    assert lo <= catalan(k) <= hi, (k, lo, hi)
    assert hi - lo < Fraction(1, 10**4)
    print(f"length {2*k}: C_{k}={catalan(k)}, bracket width {float(hi-lo):.3g}")


def check_renewal(p, size=64):
    """Compare the renewal recursion with the rationalized generating function."""
    q = 1 - p
    v = q - p
    base_squared = 4 * p * q
    f = [Fraction(0)] * (size + 1)
    for n in range(1, size + 1, 2):
        j = n // 2
        f[n] = q * catalan(j) * (p * q)**j
    u = [Fraction(1)]
    for n in range(1, size + 1):
        u.append(sum(f[j] * u[n-j] for j in range(1, n+1)))
        # [z^n] (1-z) U(z), obtained by expanding the square root
        delta = -p if n == 1 else Fraction(0)
        if n % 2 == 0:
            delta = -catalan(n // 2 - 1) * (p * q)**(n // 2)
        assert u[n] - u[n-1] == delta
        assert 0 < u[n] - v
        assert (u[n] - v)**2 <= base_squared**n / (1 - base_squared)**2
    print(f"p={p}: renewal recursion and tail bound through {size} passed")


if __name__ == "__main__":
    for pairs in range(5):
        check_synchronous_gaps(pairs)
    for density in (Fraction(1, 100), Fraction(1, 4), Fraction(49, 100)):
        check_renewal(density)
