"""Reproducible checks for PROOF_NOTE.md. Only the standard library is needed."""

import cmath
import itertools
import math
import random
from fractions import Fraction as F


def exact_checks():
    """Test (1) with rational inputs, including q > n and both endpoint radii."""
    rng = random.Random(118)
    for j in range(5000):
        n = rng.randint(100, 1000000)
        r = (F(1), F(2), 1 + F(rng.randrange(1001), 1000))[j % 3]
        lam = n * (1 - 1 / r)
        q = F(rng.randrange(3 * n * 100), 100)
        h = F(rng.randrange(n * 100 + 1), 100)
        dot = F(rng.randint(-500, 500), 500)
        radius, shift = 1 - h / n, r - 1 + q / n
        sq = radius**2 + shift**2 + 2 * radius * shift * dot
        D = (lam + q) * (1 - dot)
        E = (q - h)**2 / (2 * r) + (lam * q + (lam + q / r) * h) * (1 - dot)
        assert n * (sq - r**2) / (2 * r) == q - h - D + E / n
        assert E >= 0
        if h <= q:
            assert E <= q**2 / 2 + 2 * q * D
        else:
            assert sq <= r**2


def max_lens_distance(a, b, x, r):
    """Farthest distance from x over centers in B(a,r) intersect B(b,r).

    On each boundary arc the maximum is at an endpoint or the farthest
    point of the full circle. This check is independent of the F expansion.
    """
    half = (b - a) / 2
    offset = 1j * half * math.sqrt(r**2 - abs(half)**2) / abs(half)
    candidates = [(a + b) / 2 + s * offset for s in (-1, 1)]
    for u, v in [(a, b), (b, a)]:
        far = u + r * (u - x) / abs(u - x)
        if abs(far - v) <= r:
            candidates.append(far)
    return max(abs(c - x) for c in candidates)


def triple(n, lam, left, right, low, high, frac):
    k = (1 + lam)**(1 / 3)
    r = n / (n - lam)
    a, b = left / k, right / k
    hm, hp = low * k, high * k
    wm = math.sin(b) / math.sin(a + b)
    wp = math.sin(a) / math.sin(a + b)
    m = wm * hm + wp * hp + lam * (wm + wp - 1)
    h = m - frac * 1e-5 * k**2 / n
    assert 0.019 <= (wm + wp - 1) * k**2 <= 0.026
    assert 1.019 <= m / k <= 1.032
    assert all(0.017 <= (h - end) / k <= 0.032 for end in (hm, hp))
    x = lam + h
    t1 = (x * math.cos(a) - lam - hm) / math.sin(a)
    t2 = (lam + hp - x * math.cos(b)) / math.sin(b)
    assert -k**2 <= t1 < t2 <= k**2
    for t in (t1, t2):
        assert k**3 <= math.hypot(x, t) <= lam + 2 * k
        assert abs(math.atan2(t, x)) <= 1 / k
    xm = (1 - hm / n) * cmath.exp(-1j * a)
    xp = (1 - hp / n) * cmath.exp(1j * b)
    x0 = 1 - h / n
    assert max(xm.real, xp.real) < x0
    margin = r - max_lens_distance(xm, xp, x0, r)
    assert margin > 0, (n, lam, a, b, hm, hp, h, margin)
    return margin * (n / k)**2


def check_triples():
    rng = random.Random(714)
    margins = []
    for n in (100, 101, 1000, 10000, 100000):
        for lam in (0, 1e-7, 0.99, 1, 1.5**3 - 1, 7, n / 4, n / 2):
            for args in itertools.product(*([(0.2, 0.21, 0.22)] * 2 +
                                           [(1, 1.001)] * 2 + [(0.01, 0.99)])):
                margins.append(triple(n, lam, *args))
    for _ in range(10000):
        n = rng.randint(100, 100000)
        lam = (n / 2) * rng.random()**4
        margins.append(triple(n, lam, rng.uniform(.2, .22), rng.uniform(.2, .22),
                              rng.uniform(1, 1.001), rng.uniform(1, 1.001),
                              rng.uniform(.01, .99)))
    print(f"{len(margins)} triples passed, minimum scaled lens margin {min(margins):.8g}")


if __name__ == "__main__":
    exact_checks()
    print("5000 rational expansion checks passed")
    check_triples()
