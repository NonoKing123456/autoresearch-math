"""Finite Poisson checks for Lemma 3 and inversion, using only standard Python.

Keep paths of at most five steps, retaining the original Poisson rates.
Count coverage on a finite set containing both possible extension sites.
No sampling and no asymptotic assumption enter this test.
"""
from collections import defaultdict
from cmath import exp as cexp
from itertools import product
from math import exp, expm1, fsum, pi, sin, sqrt


def classes(p, depth=5):
    b = (1 - p) / 4
    sites = [(1, 0), (-1, 1), (0, 0), (-1, 0), (1, 1), (0, -1), (0, 1)]
    bits = {x: 1 << i for i, x in enumerate(sites)}
    rates = defaultdict(float)
    for j in range(depth + 1):
        for word in product([(0, 1), (1, 0), (0, -1), (-1, 0)], repeat=j):
            x = y = 0
            seen = bits[0, 0]
            before = 0
            for dx, dy in word:
                before = seen
                x, y = x + dx, y + dy
                seen |= bits.get((x, y), 0)
            paired = 0
            for i, (a, c) in enumerate(sites[:2]):
                bit = 1 << i
                long = (x, y) == (a, c) and not before & bit
                short = j < depth and abs(x-a) + abs(y-c) == 1 and not seen & bit
                if long or short:
                    assert not paired
                    paired = bit
            rates[seen, paired] += p * b**j
    for (seen, tag), rate in rates.items():
        if tag and not seen & tag:
            assert abs(rates[seen | tag, tag] - b * rate) < 1e-14
    return rates, len(sites)


def check(p, m):
    rates, size = classes(p)
    # State stores coverage, targets with paired copies, and targets
    # disqualified by repeated copies or a hit in the shortened union.
    states = {(0, 0, 0): 1.0}
    for (mask, tag), rate in rates.items():
        t = m * rate
        zero, one = exp(-t), t * exp(-t)
        many = -expm1(-t) - one
        updated = defaultdict(float)
        for (seen, any_pair, blocked), prob in states.items():
            updated[seen, any_pair, blocked] += zero * prob
            base = blocked | (mask & 3 & ~tag)
            updated[seen | mask, any_pair | tag, base | (tag & any_pair)] += one * prob
            updated[seen | mask, any_pair | tag, base | tag] += many * prob
        states = updated

    # For D_y, hits by paths outside A_y must be excluded. Compute its
    # moments independently by the disjoint-class Poisson formulas.
    def support(mask, tag):
        return (mask | tag) & 3

    def mass(predicate):
        return m * fsum(w for (mask, tag), w in rates.items()
                        if predicate(support(mask, tag), tag))

    overlap = mass(lambda s, t: s == 3)
    assert overlap > 0
    means = [mass(lambda s, t: t == i) * exp(-mass(lambda s, t: s & i))
             for i in (1, 2)]
    # Each unique paired copy must avoid the other site.
    joint = (mass(lambda s, t: s == t == 1) * mass(lambda s, t: s == t == 2)
             * exp(-mass(lambda s, t: s)))
    assert abs(joint - means[0] * means[1]) <= 2 * overlap + 1e-13
    zlaw = [1 - sum(means) + joint, sum(means) - 2*joint, joint]
    assert min(zlaw) > 0

    law = [0.0] * (size + 1)
    observed_z = [0.0] * 3
    for (seen, any_pair, blocked), prob in states.items():
        law[seen.bit_count()] += prob
        observed_z[(any_pair & ~blocked).bit_count()] += prob
    assert max(abs(a - b) for a, b in zip(observed_z, zlaw)) < 1e-12
    assert abs(sum(law) - 1) < 1e-12

    # Independently obtain E[z^range] by expanding over vacant subsets A.
    # Each factor z^(occupied) equals z + (1-z)*1_vacant.
    vacancy = [exp(-m * fsum(w for (mask, _), w in rates.items() if mask & a))
               for a in range(1 << size)]
    r = (1 - p) / (5 - p)
    grid = 64
    spectrum = []
    for j in range(-grid//2, grid//2):
        s = 2*pi*j/grid
        z = cexp(1j*s)
        cf = sum(v * z**(size-a.bit_count()) * (1-z)**a.bit_count()
                 for a, v in enumerate(vacancy))
        modulus = sqrt(1 - 4*r*(1-r)*sin(s/2)**2)
        assert abs(cf) <= sum(w * modulus**k for k, w in enumerate(zlaw)) + 1e-11
        spectrum.append((s, cf))
    for k in range(grid):
        recovered = sum(cf * cexp(-1j*k*s) for s, cf in spectrum) / grid
        assert abs(recovered - (law[k] if k <= size else 0)) < 1e-11


if __name__ == "__main__":
    for p, m in product((0.05, 0.4, 0.95), (0.25, 4, 32, 100)):
        check(p, m)
    print("12 finite Poisson models passed covariance, Fourier bound and inversion checks.")
