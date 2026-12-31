"""Finite multinomial checks of the growing-cut entropy argument."""

from fractions import Fraction as Q
from math import comb, factorial, fsum, isclose, log, prod, sqrt


def allocations(n, k):
    if k == 1:
        yield (n,)
        return
    for m in range(n + 1):
        for tail in allocations(n - m, k - 1):
            yield (m,) + tail


def check(n, weights):
    p = tuple(Q(w, sum(weights)) for w in weights)
    logp = [log(float(x)) for x in p]
    target = fsum(float(x) * y for x, y in zip(p, logp))
    variance = fsum(float(x) * (y - target)**2 for x, y in zip(p, logp))
    probs, relative, deviation = [], [], []
    for counts in allocations(n, len(p)):
        prob = factorial(n) * prod(x**m / factorial(m) for x, m in zip(p, counts))
        probs.append(prob)
        empirical = fsum(m/n * log(m/n) for m in counts if m)
        sampled = fsum(m/n * y for m, y in zip(counts, logp))
        assert empirical - sampled >= -1e-14
        relative.append(float(prob) * (empirical - sampled))
        deviation.append(float(prob) * (sampled - target)**2)
    assert sum(probs) == 1
    assert isclose(fsum(deviation), variance / n, rel_tol=1e-10, abs_tol=1e-14)
    tagged = fsum(
        float(comb(n-1, j) * x**(j+1) * (1-x)**(n-1-j))
        * log(float((1+j)/(n*x)))
        for x in p for j in range(n)
    )
    assert isclose(fsum(relative), tagged, abs_tol=1e-14)
    jensen = fsum(float(x) * log(float(1 + (1-x)/(n*x))) for x in p)
    assert tagged <= jensen + 1e-14
    assert jensen <= 2 * fsum(sqrt(float(x)/n) for x in p)


if __name__ == "__main__":
    cases = [(1,), (1, 1), (1, 2, 7), (1, 3, 10**8), (1, 1, 1, 1)]
    for weights in cases:
        for n in range(1, 17):
            check(n, weights)
    print("Entropy identity, Jensen bound and sampled log-mass variance passed (80 cases).")
