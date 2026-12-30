"""Exact small-history checks for (7) and the endpoint calculation.

Run with Python 3.9+ from the project directory using
    python verify/check_main.py
Only the standard library is needed.
"""

from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb


@lru_cache(None)
def deletions(mu, size):
    """All possible surviving subsets after one shared exponential gap."""
    out = []
    for keep in product((False, True), repeat=size):
        a = sum(keep)
        b = size - a
        # E[exp(-a mu S) (1-exp(-mu S))**b], S exponential of mean 1
        mass = sum((-1) ** j * comb(b, j) / (1 + (a + j) * mu)
                   for j in range(b + 1))
        assert mass > 0
        out.append((keep, mass))
    assert sum(mass for _, mass in out) == 1
    return out


def expected_last(directions, mu, proposal_probs):
    """Integrate over all refresh histories, using absolute lattice sites.

    Signed directions +/-i denote +/-e_i. proposal_probs specifies a
    separate open probability at each index, including deterministic 0,1.
    """
    d = max(map(abs, directions))
    dist = {((0,) * d, ()): Q(1)}
    for i, (direction, p) in enumerate(zip(directions, proposal_probs)):
        new = defaultdict(Q)
        last = Q(0)
        for (site, record), mass in dist.items():
            end = list(site)
            end[abs(direction) - 1] += 1 if direction > 0 else -1
            end = tuple(end)
            bond = tuple(sorted((site, end)))
            for keep, weight in deletions(mu, len(record)):
                table = dict(item for item, flag in zip(record, keep) if flag)
                prob = table.get(bond, p)
                for opened, chance in ((1, prob), (0, 1 - prob)):
                    if not chance:
                        continue
                    table[bond] = opened
                    dest = end if opened else site
                    part = mass * weight * chance
                    if i + 1 == len(directions):
                        last += part * (dest[0] - site[0])
                    else:
                        new[dest, tuple(sorted(table.items()))] += part
        dist = new
        if i + 1 < len(directions):
            assert sum(dist.values()) == 1
    return last


def check_single_zero():
    mu = Q(3, 10)
    r = 1 / (1 + mu)
    checked = 0
    for d, length in ((2, 6), (3, 4)):
        choices = (1,) + tuple(sign * axis for axis in range(2, d + 1)
                               for sign in (-1, 1))
        for n in range(1, length + 1):
            for seq in product(choices, repeat=n):
                if any(a != 1 and b != 1 for a, b in zip(seq, seq[1:])):
                    continue
                for i in range(n):
                    probs = [1] * n
                    probs[i] = 0
                    actual = int(seq[-1] == 1) - expected_last(seq, mu, probs)
                    target = r ** (n - 1 - i) if all(a == 1 for a in seq[i:]) else 0
                    assert actual == target, (seq, i, actual, target)
                    checked += 1
    print(f"Single-zero identity passed for {checked} histories.")


def check_endpoint():
    p = Q(9, 10)
    q = 1 - p
    for mu in (Q(3, 20), Q(3, 10), Q(3, 5)):
        r = 1 / (1 + mu)
        rho = p * r
        h = p * mu / (mu + q)
        h_at = [None] + [h + (p - h) * rho ** i for i in range(7)]
        for n in range(1, 8):
            seq = [1] * n
            base = expected_last(seq, mu, [p] * n)
            assert base == h_at[n]
            direct = Q(0)
            formula = -base
            for j in range(1, n + 1):
                seq[j - 1] = 2
                direct += expected_last(seq, mu, [p] * n) - base
                seq[j - 1] = 1
                if j < n:
                    beta = p + q * r * (h_at[j] - p)
                    formula += rho ** (n - j - 1) * (beta - h_at[j + 1])
            assert direct == formula, (mu, n, direct, formula)
        limit = -h + (p - h) * (1 - q * r) / (1 - rho)
        assert limit == p * (p * q - mu**2) / (mu + q)**2
        print(f"Endpoint recurrence passed through n=7, mu={mu}, V'(0)/k={limit}.")


if __name__ == "__main__":
    check_single_zero()
    check_endpoint()
