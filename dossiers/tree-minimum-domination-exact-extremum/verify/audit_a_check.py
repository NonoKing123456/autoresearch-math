"""Independent integer audit. Run with Python 3.9+ from any directory."""

from fractions import Fraction
from functools import lru_cache
from itertools import product
from math import gcd, lcm

EMPTY = (1, 1, 0)
LEAF = (1, 1, 1)


def frontier(points):
    # With y processed from largest to smallest, only x and z remain to test.
    keep = []
    for y, x, z in sorted({(y, x, z) for x, y, z in points}, reverse=True):
        if all(a < x or c < z for a, _, c in keep):
            keep.append((x, y, z))
    return keep


def union(d, f):
    u, v, c = d
    p, m, a = f
    return u*p, v*m, c*m + (v-c)*a


def one_z(d, z):
    # z partitions its ordinary optima into root omitted and root selected.
    p, m, some = d
    q, omitted, selected = z
    take = p*q
    return take + m*(omitted+selected), take + some*omitted + m*selected, take


def append_y(z, child):
    q, omitted, selected = z
    p, m, a = child
    return q*m, omitted*m + q*a, selected*p


def unrestricted_extrema(limit):
    """Keep actual Y components and arbitrarily many Z siblings, including leaves."""
    forests = {0: [EMPTY]}
    zs = {0: [(1, 0, 1)]}
    xs, ys = {}, {}
    # Best product of external counts of an arbitrary child list.
    bag = [1]
    best_tree = [1]

    for n in range(1, limit + 1):
        # A root with at least two Z children must be taken. Any bag can
        # achieve this with two extra cost-zero leaves, each of count one.
        forced = bag[n-1]
        x_candidates = [(forced, forced, forced)]
        for i in range(n):
            x_candidates.extend(one_z(f, z)
                                for f, z in product(forests[i], zs[n-1-i]))
        xs[n] = frontier(x_candidates)

        # A Y root has at least one X child. Mark one such child.
        with_x = frontier(union(x, f) for i in range(1, n+1)
                          for x, f in product(xs[i], forests[n-i]))
        ys[n] = [(v, c, u) for u, v, c in with_x]

        # A nonempty forest either contains an X or can be built by adding a Y.
        with_y = (union((p, m, 0), f) for i in range(1, n+1)
                  for (p, m, _), f in product(ys[i], forests[n-i]))
        forests[n] = frontier([*with_x, *with_y])

        # All children at a Z root are Y. Accumulate zero/one selected child.
        zs[n] = frontier(append_y(z, y) for i in range(1, n+1)
                         for z, y in product(zs[n-i], ys[i]))

        best_tree.append(max(v[0] for group in (xs[n], ys[n], zs[n]) for v in group))
        bag.append(max(best_tree[i]*bag[n-i] for i in range(1, n+1)))
    return {n: max(m for _, m, _ in xs[n]) for n in xs}


def parameters(j, flag):
    if j % 2:
        return 11*5**((j-3)//2), flag*7*3**((j-3)//2)
    return 5**(j//2), flag*3**(j//2)


def reduced(kind, d, z):
    if kind == "D":
        return union(d, z)
    q, r, b = z
    if kind == "X":
        return one_z(d, (q, r-b, b))
    u, v, c = d
    q, omitted, selected = append_y((q, r-b, b), (v, c, u))
    return q, omitted+selected, selected


def splits(kind, n):
    if kind == "X":
        return (("D", n-1-j, "Z", j) for j in range(n))
    left, right = ("X", "D") if kind == "D" else ("D", "Z")
    return ((left, n-j, right, j) for j in range(n))


@lru_cache(None)
def seeds(kind, n, flag):
    if n == 0:
        return {"D": [EMPTY], "Z": [LEAF], "X": []}[kind]
    if n < 17:
        return frontier(reduced(kind, x, y)
                        for left, i, right, j in splits(kind, n)
                        for x, y in product(seeds(left, i, 1), seeds(right, j, 1)))

    # Expand the seed coordinates separately from the maps used on the inputs.
    a, b = parameters(n-1, flag)
    hub = (a+b, a+b, a)
    a, b = parameters(n-2, flag)
    r0 = (3*a+2*b, 2*a+b, a)
    a, b = parameters(n-3, flag)
    r1 = (6*a+4*b, 5*a+3*b, 2*a)
    if kind == "X":
        return [r0, r1, hub]
    if kind == "D":
        a, b = parameters(n, flag)
        return [r0, r1, hub, (a, b, b)]
    result = [(c, p+m, m) for p, m, c in (r1, hub)]
    for i in range(1, 4):
        t = 2**i
        a, b = parameters(n-i-1, flag)
        result.append(((t-1)*a, (2*t-1)*(a+b)+t*a, t*(a+b)))
    return result


def dot(x, y):
    return x[0]*y[0] + x[1]*y[1] + x[2]*y[2]


def clip(polygon, normal):
    """Intersect a polygon of normalized directions with w.normal >= 0."""
    result = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        sa, sb = dot(a, normal), dot(b, normal)
        if sa >= 0:
            result.append(a)
        if sa*sb < 0:
            t = Fraction(sa, sa-sb)
            result.append(tuple(x+t*(y-x) for x, y in zip(a, b)))
    return result


@lru_cache(None)
def support_tests(kind, s):
    lists = [seeds(kind, s, flag) for flag in (0, 1)]
    triangle = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
    tests = set()
    for pair in product(*lists):
        polygon = triangle
        for winner, group in zip(pair, lists):
            for point in group:
                normal = tuple(a-b for a, b in zip(winner, point))
                polygon = clip(polygon, normal)
        # Both supports are linear here. Convert each vertex to an integer ray.
        for w in polygon:
            scale = lcm(*(x.denominator for x in w))
            ray = tuple(int(scale*x) for x in w)
            direction = tuple(x//gcd(*ray) for x in ray)
            tests.add((direction, dot(direction, pair[0]), dot(direction, pair[1])))
    return tests


def check_closure():
    totals = {}
    for kind in "XDZ":
        counts = [0, 0]
        for n in range(17, 38):
            s = 17 if n % 2 else 18
            h = (n-s)//2
            for left, i, right, j in splits(kind, n):
                if max(i, j) > 18:
                    continue
                for e, f in product((0, 1) if i >= 17 else (1,),
                                    (0, 1) if j >= 17 else (1,)):
                    beta = e*f*3**h
                    tests = [(w, (5**h-beta)*a+beta*b)
                             for w, a, b in support_tests(kind, s)]
                    for x, y in product(seeds(left, i, e), seeds(right, j, f)):
                        z = reduced(kind, x, y)
                        counts[e*f] += 1
                        for w, bound in tests:
                            if dot(w, z) > bound:
                                raise AssertionError((kind, i, j, e, f, x, y, w, bound))
        totals[kind] = counts
    expected = {"X": [7352, 106626], "D": [5024, 96820], "Z": [7342, 101702]}
    if totals != expected:
        raise AssertionError(totals)
    print("All finite inclusions passed rational polygon clipping:", totals)


def construction(k, even):
    # Parent array in topological order, starting with the hub and its leaf.
    parents = [-1, 0]
    for i in range(k):
        v = 0
        for _ in range(3):
            parents.append(v)
            v = len(parents) - 1
        for _ in range(2 if even and i == 0 else 1):
            parents.extend((v, len(parents)))
    return parents


def optimum(parents):
    # A state records whether the vertex is selected and whether a child
    # selects itself. All its proper descendants must already be dominated.
    states = [{(True, False): (1, 1), (False, False): (0, 1)} for _ in parents]
    for v in range(len(parents)-1, 0, -1):
        parent = parents[v]
        merged = {}
        for (on, covered), (i, ways) in states[parent].items():
            for (child_on, below), (j, choices) in states[v].items():
                if not (on or child_on or below):
                    continue
                key = (on, covered or child_on)
                size = i + j
                count = ways * choices
                if key not in merged or size < merged[key][0]:
                    merged[key] = (size, count)
                elif size == merged[key][0]:
                    merged[key] = (size, merged[key][1] + count)
        states[parent] = merged
    feasible = [value for state, value in states[0].items() if any(state)]
    best = min(size for size, _ in feasible)
    return best, sum(count for size, count in feasible if size == best)


if __name__ == "__main__":
    check_closure()
    maxima = unrestricted_extrema(30)
    for n in range(15, 31):
        expected = {15: 80408, 16: 177858}.get(n, sum(parameters(n-1, 1)))
        if maxima[n] != expected:
            raise AssertionError((n, maxima[n], expected))
    print("Unrestricted child configurations:", {n: maxima[n] for n in (15, 16, 17, 18, 29, 30)})
    for k in (1, 7, 8, 9, 17, 64, 257, 1024):
        for even in (False, True):
            g = 2*k + 1 + even
            actual = optimum(construction(k, even))
            expected = (g, sum(parameters(g-1, 1)))
            if actual != expected:
                raise AssertionError((k, even, actual, expected))
    print("Both explicit trees verified at k = 1, 7, 8, 9, 17, 64, 257, 1024.")
