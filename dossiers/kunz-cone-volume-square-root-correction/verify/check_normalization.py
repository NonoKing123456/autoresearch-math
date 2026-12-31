"""Exact p=5 volume and finite checks of the leading term. Python 3.9+."""

from fractions import Fraction
from itertools import combinations
from math import lcm


INDICES = range(1, 5)
PAIRS = [(i, j) for i in INDICES for j in INDICES if i <= j and (i+j) % 5]


def determinant(rows):
    if not rows:
        return 1
    return sum((-1)**i * x * determinant([r[:i] + r[i+1:] for r in rows[1:]])
               for i, x in enumerate(rows[0]) if x)


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def centroid(points):
    return tuple(sum(column)/len(points) for column in zip(*points))


def volume_ratio():
    rows = [tuple(int(i == k) + int(j == k) - int((i+j) % 5 == k)
                  for k in INDICES) for i, j in PAIRS]
    rows.extend(tuple(int(i == k) for k in INDICES) for i in INDICES)
    vertices = set()
    for basis in combinations(rows, 3):
        # Cofactors give a null vector. Normalize to coordinate sum one.
        ray = [(-1)**i * determinant([r[:i] + r[i+1:] for r in basis])
               for i in range(4)]
        if sum(ray):
            point = tuple(Fraction(x, sum(ray)) for x in ray)
            if all(dot(r, point) >= 0 for r in rows):
                vertices.add(point)
    period = lcm(*(x.denominator for v in vertices for x in v))
    faces = {frozenset(v for v in vertices if dot(r, v) == 0) for r in rows}
    facets = [f for f in faces if len(f) >= 3]
    assert len(vertices) == len(facets) == 8 and period == 30
    total = Fraction()
    center = centroid(vertices)
    for f in facets:
        edges = {f & g for g in facets if len(f & g) == 2}
        assert len(edges) == len(f)
        # A determinant in barycentric coordinates is a simplex volume ratio.
        for u, v in edges:
            total += abs(determinant([center, centroid(f), u, v]))
    assert 0 < total < 1
    return total, period


def count(g):
    # k=(a,b,c,h-c). For each a,b the eight constraints leave an interval.
    n = 0
    for a in range(1, g-2):
        for b in range(1, min(2*a, g-a-2)+1):
            h = g-a-b
            if h+1 < b:
                continue
            low = max(1, (h-a+1)//2, h-2*b, a//2)
            high = min(h-1, a+b, b+h+1-a, (2*h+1)//3)
            n += max(0, high-low+1)
    return n


def brute_count(g):
    n = 0
    for a, b, c in combinations(range(1, g), 3):
        k = (0, a, b-a, c-b, g-c)
        n += all(k[i] + k[j] + (i+j)//5 >= k[(i+j) % 5] for i, j in PAIRS)
    return n


if __name__ == "__main__":
    ratio, step = volume_ratio()
    assert all(count(g) == brute_count(g) for g in range(1, 33))
    # A cubic with leading coefficient gamma has third difference 6*gamma*step^3.
    # Test the candidate period on finite samples without assuming it is minimal.
    for residue in range(step):
        values = [count(residue + step*j) for j in range(1, 7)]
        for _ in range(3):
            values = [y-x for x, y in zip(values, values[1:])]
        assert all(diff == ratio*step**3 for diff in values), (residue, values)
    print(f"V_5 = {ratio}, relative volume = {ratio/6}")
    print(f"Third differences agree on all {step} classes at three starting points each.")
