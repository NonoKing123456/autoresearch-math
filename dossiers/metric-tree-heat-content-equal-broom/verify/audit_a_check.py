"""Audit the heat-content comparison with exact time moments (standard library).

Run with python verify/audit_a_check.py. On rational edges, repeated Poisson
solves give integral t^j Q(t) dt = j! <1,A^(-j-1)1> exactly. If Q_B-Q_T
is positive for every t>0, its moments give positive definite Gram matrices
for 1,t,t^2 with both weights 1 and t. These are necessary tests of the
pointwise claim. The computation uses no broom flux or merge formula.
"""

from fractions import Fraction as F
from itertools import product
from math import factorial
from random import Random


def evaluate(poly, length):
    value = F(0)
    for coeff in reversed(poly):
        value = value * length + coeff
    return value


def integral(poly, length):
    return length * evaluate([c / j for j, c in enumerate(poly, 1)], length)


def heat_moments(edges):
    # Each edge is (parent, length), with child = its 1-based position.
    # -u''=f implies u'(0) equals the integral of f over this edge and
    # all descendants. Integrate along the edge from its parent's value.
    source = [[F(1)] for _ in edges]
    moments = []
    for j in range(6):
        mass = [F(0)] * (1 + len(edges))
        for i in range(len(edges), 0, -1):
            parent, length = edges[i - 1]
            mass[i] += integral(source[i - 1], length)
            mass[parent] += mass[i]
        endpoint = [F(0)]
        solution = []
        total = F(0)
        for i, (parent, length) in enumerate(edges, 1):
            poly = [endpoint[parent], mass[i]]
            poly.extend(-c / (p * (p + 1)) for p, c in enumerate(source[i - 1], 1))
            endpoint.append(evaluate(poly, length))
            total += integral(poly, length)
            solution.append(poly)
        moments.append(factorial(j) * total)
        source = solution
    return moments


def geometry(edges):
    depth = [F(0)]
    children = [0] * (len(edges) + 1)
    for i, (parent, length) in enumerate(edges, 1):
        assert 0 <= parent < i and length > 0
        depth.append(depth[parent] + length)
        children[parent] += 1
    tips = [depth[i] for i, count in enumerate(children) if count == 0]
    forks = [count for count in children if count >= 2]
    return sum(length for _, length in edges), max(tips), tips, forks


def broom(stem, arm, n):
    edges = [(0, stem)] if stem else []
    return edges + [(len(edges), arm)] * n


def leading_minors(moments, shift):
    a, b, c, d, e = moments[shift:shift + 5]
    return (a, a*c - b*b, a*(c*e - d*d) - b*(b*e - c*d) + c*(b*d - c*c))


def cases():
    # Enumerate ordered parent arrays on four edges and all binary lengths.
    for parents in product(range(1), range(2), range(3), range(4)):
        for lengths in product((1, 2), repeat=4):
            yield list(zip(parents, lengths))
    tiny = F(1, 10**6)
    yield [(0, 1), (0, 1 - tiny), (0, 1)]        # just below saturation
    yield [(0, 1), (1, tiny), (1, 2*tiny)]        # L just above R
    yield [(0, tiny), (1, 1), (1, 1), (1, 1)]    # tiny positive stem
    yield [(0, 1), (1, 1), (2, 1), (1, 2)]       # subdivided equal arm
    rng = Random(251229)
    for _ in range(35):
        yield [(rng.randrange(i), F(rng.randint(1, 18), rng.randint(1, 7)))
               for i in range(1, rng.randint(5, 12))]


def main():
    # DN interval: integral Q = h^3/3 and integral t Q = 2h^5/15.
    # Higher moments on a Dirichlet-root star add over its intervals.
    arms = [F(1, 3), F(5, 2), F(9, 7)]
    individual = [heat_moments([(0, h)]) for h in arms]
    for h, row in zip(arms, individual):
        assert row[:2] == [h**3 / 3, 2*h**5 / 15]
        assert heat_moments([(0, h/4), (1, 3*h/4)]) == row
    assert heat_moments([(0, h) for h in arms]) == list(map(sum, zip(*individual)))

    equal = strict = 0
    for edges in cases():
        length, height, tips, forks = geometry(edges)
        if len(tips) < 2:
            continue
        observed = heat_moments(edges)
        for cap in (len(tips), len(tips) + 3):
            arm = F(length - height) / (cap - 1)
            target = broom(height - arm, arm, cap)
            target_length, target_height, target_tips, _ = geometry(target)
            assert (target_length, target_height, len(target_tips)) == (length, height, cap)
            gap = [a - b for a, b in zip(heat_moments(target), observed)]
            if forks == [cap] and len(set(tips)) == 1:
                assert gap == [0] * 6, (edges, cap, gap)
                equal += 1
            else:
                for shift in (0, 1):
                    minors = leading_minors(gap, shift)
                    assert min(minors) > 0, (edges, cap, shift, minors)
                strict += 1
    assert strict and equal
    print(f"Exact heat moments: {equal} equality and {strict} strict tree/allowance "
          f"cases passed, including {6*strict} positive Gram determinants.")


if __name__ == "__main__":
    main()
