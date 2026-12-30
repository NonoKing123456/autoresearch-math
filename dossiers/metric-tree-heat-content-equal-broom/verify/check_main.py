"""Exact rational checks of the broom merger. Run with python verify/check_main.py.

Lengths of input branches are multiples of N, so the target has integral
lengths as well. Choose rational exp(k) and work with p/k throughout.
This tests algebra and boundary cases, not positivity after Laplace inversion.
"""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations_with_replacement


def check_family(base):
    @lru_cache(None)
    def C(x):
        return (base**x + base**(-x)) / 2

    @lru_cache(None)
    def S(x):
        return (base**x - base**(-x)) / 2

    def interval(x):
        return S(x) / C(x)

    def extend(a, p):
        factor = 1 / (C(a) + p * S(a))
        return (S(a) + p * C(a)) * factor, factor

    def broom(h, b, m):
        return extend(h - b, m * interval(b))[0]

    def check(branches, unused):
        N = sum(m for _, _, m in branches) + unused - 1
        data = sorted(((N*h, N*b, m) for h, b, m in branches), reverse=True)
        H = data[0][0]
        length = sum(h + (m-1)*b for h, b, m in data)
        d, remainder = divmod(length-H, N)
        assert remainder == 0 and 0 < d <= H

        def F(x):
            return S(x) * C(x) / C(H)**2

        def G(x):
            return (1 - C(H - 2*x) / C(H)) / 2

        def W(c, x):
            return 1 / (1 + c * G(x))

        inputs = 0
        correction = sum(interval(h) * (1-(C(h)/C(H))**2)
                         for h, _, _ in data[1:])
        # (weight, position, coefficient in the denominator)
        groups = [(1, h, 0) for h, _, _ in data[1:]]
        if unused:
            groups.append((unused, 0, 0))
        for h, b, m in data:
            p = broom(h, b, m)
            inputs += p
            if m == 1:
                continue
            c = m-1
            groups.append((c, b, c))
            u = extend(H-h, p)[1] * extend(H-h, interval(h))[1]
            assert 0 < u <= 1
            assert (p - interval(h)) * u == c * F(b) * W(c, b)
            correction += (p - interval(h)) * (1-u)
        assert sum(w for w, _, _ in groups) == N
        assert sum(w*x for w, x, _ in groups) == N*d
        jf = sum(w*F(x) for w, x, _ in groups) - N*F(d)
        jg = N*G(d) - sum(w*G(x) for w, x, _ in groups)
        assert jf >= 0 and jg >= 0
        gain = correction + W(N, d)*jf
        for w, x, c in groups:
            gap = N*G(d) - c*G(x)
            assert gap >= jg
            gain += w*F(x)*W(N, d)*W(c, x)*gap
        target = broom(H, d, N+1)
        assert inputs-target == gain
        assert (gain > 0) == (d < H)
        for a in (0, 3):
            p, u = extend(a, inputs)
            q, v = extend(a, target)
            assert p-q == u*v*gain

    # Each tuple specifies height, arm length, leaf count.
    cases = [(1, 1, 1), (3, 3, 1), (1, 1, 2), (3, 3, 3),
             (3, 1, 2), (3, 2, 4), (2, 1, 3)]
    count = 0
    for degree in (2, 3, 4):
        for branches in combinations_with_replacement(cases, degree):
            for unused in (0, 1, 3):
                check(branches, unused)
                count += 1
    return count


if __name__ == "__main__":
    for q in (Q(101, 100), Q(2)):
        print(f"exp(k) = {q}: {check_family(q)} exact comparisons passed")
