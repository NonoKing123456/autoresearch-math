"""Deterministic sanity checks for PROOF_NOTE.md using the standard library."""

from itertools import combinations, product
from math import exp, expm1, fsum, isclose, log, sqrt


GAMMA = 0.57721566490153286
C = exp(-2 * GAMMA)
BETA = 2 * C * log(2)


def check_separators():
    # Enumerate finite label strings. Include good centers and touching supports.
    size = 10
    triples = list(combinations(range(size), 3))
    occurrences = dict.fromkeys(triples, 0)
    for good in product((False, True), repeat=size):
        hits = {}
        for l, i, r in triples:
            if good[l] and good[r] and not any(good[l+1:i]) and not any(good[i+1:r]):
                assert i not in hits
                hits[i] = (l, i, r)
                occurrences[l, i, r] += 1
        assert set(hits) == {i for i in range(size) if any(good[:i]) and any(good[i+1:])}
        for (l, i, r), (a, j, b) in combinations(hits.values(), 2):
            if max(l, a) <= min(r, b):
                lo, hi = min(l, a), max(r, b)
                assert good[lo] and good[hi] and lo < min(i, j) <= max(i, j) < hi
    for (l, i, r), count in occurrences.items():
        n = r - l + 1
        assert count == 2 ** (size - n + 1)  # all exterior labels and center free
        for m in range(3, size + 1):
            total = sum(1 for a, j, b in triples if b - a + 1 == m and a <= r and b >= l)
            assert total <= (n + m - 1) * (m - 2)


def intensities(eps, steps):
    # Integrate in log time s. H(exp(s)) has derivative 1-exp(-exp(s)).
    # Composite Simpson for q,d, with a Simpson step for each H increment.
    lower, upper = -36.0, 48.0
    h = (upper - lower) / steps
    H = exp(lower)
    q, d = [], []
    for i in range(steps + 1):
        s = lower + i * h
        t = exp(s)
        if i:
            H -= h * (expm1(-exp(s-h)) + 4*expm1(-exp(s-h/2)) + expm1(-t)) / 6
        weight = 1 if i in (0, steps) else 4 if i % 2 else 2
        u = -expm1(-eps*t)
        mass = h * weight * t * exp(-2*H) / 3
        q.append(2 * mass * u)
        d.append(mass * u**2)
    assert abs(H - upper - GAMMA) < 1e-9
    return fsum(q), fsum(d)


def overlap(a, b):
    """Compare direct overlap, maximizing count event and inequality (19)."""
    assert 0 <= 2*b <= a
    p, r = exp(-a), exp(b-a)
    terms, positive = [], []
    for k in range(1, 600):
        terms.append(min(p, r))
        positive.append(max(p-r, 0))
        p *= a/k
        r *= (a-2*b)/k
    assert p + r < 1e-16
    value = 1 - fsum(terms)
    assert abs(value - fsum(positive)) < 2e-13
    correction = value + expm1(-b)
    assert -2e-13 <= correction <= 0.5*sqrt(expm1(4*b*b/a)) + 2e-13
    return value


def main():
    check_separators()
    for a in (1e-9, 0.1, 1, 10, 100):
        assert abs(overlap(a, 0)) < 2e-13
        assert abs(overlap(a, a/2) + expm1(-a)) < 2e-13
    print("eps       q/(2*c*eps*log(1/eps))    d/eps       (beta*eps-d)/eps^2")
    for eps in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6):
        q, d = intensities(eps, 32768)
        coarse = intensities(eps, 16384)
        assert all(isclose(v, w, rel_tol=1e-9) for v, w in zip((q, d), coarse))
        q2, _ = intensities(2*eps, 32768)
        assert isclose(d, q - q2/2, rel_tol=1e-9)
        assert 0 < BETA*eps - d < eps**2
        assert abs(q - 2*C*eps*log(1/eps)) < 2*eps
        print(f"{eps:8g} {q/(2*C*eps*log(1/eps)):18.8f} {d/eps:15.8f} {(BETA*eps-d)/eps**2:18.8f}")
        for length in (2, 1/sqrt(eps), 1/eps, 8/eps):
            a, b, B = length*q, BETA*length*eps, length*d
            assert abs(overlap(a, b)-overlap(a, B)) <= 5*abs(b-B) + 2e-13
    print(f"All checks passed. beta = {BETA:.10f}")


if __name__ == "__main__":
    main()
