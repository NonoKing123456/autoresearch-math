"""Independent exact checks for the subcubic-tree proof. Standard library only."""

from dataclasses import dataclass
from functools import cache
from itertools import combinations, combinations_with_replacement
from math import gcd, prod


if not __debug__:
    raise RuntimeError("Run without -O to enable the checks.")


@dataclass(frozen=True)
class State:
    size: int
    chosen: int
    dominated: int  # Root omitted and dominated by a child
    needs_parent: int  # Root is the only undominated vertex

    def ast(self):
        return self.chosen, self.chosen + self.dominated, self.dominated + self.needs_parent


def parent(*children):
    chosen = prod(c.dominated + c.needs_parent for c in children)
    needs_parent = prod(c.dominated for c in children)
    dominated = prod(c.chosen + c.dominated for c in children) - needs_parent
    return State(1 + sum(c.size for c in children), chosen, dominated, needs_parent)


def join(left, right):
    # Root the joined tree at the left endpoint. If selected it dominates
    # the right root. If omitted it either was dominated or needs the right root.
    return (left.chosen * (right.dominated + right.needs_parent)
            + left.dominated * (right.chosen + right.dominated)
            + left.needs_parent * right.chosen)


@cache
def classify(shape):
    return parent(*(classify(child) for child in shape))


def check_small_trees(limit):
    shapes = {1: [()]}
    cuts = 0
    for size in range(1, limit + 1):
        if size > 1:
            batch = [(s,) for s in shapes[size - 1]]
            for n in range(1, (size - 1) // 2 + 1):
                m = size - 1 - n
                if n == m:
                    batch.extend(combinations_with_replacement(shapes[n], 2))
                else:
                    batch.extend((a, b) for a in shapes[n] for b in shapes[m])
            shapes[size] = batch
        for shape in shapes[size]:
            adj = []

            def visit(node, ancestor):
                vertex = len(adj)
                adj.append(0)
                if ancestor >= 0:
                    adj[ancestor] |= 1 << vertex
                    adj[vertex] |= 1 << ancestor
                for child in node:
                    visit(child, vertex)

            visit(shape, -1)
            assert len(adj) == size
            counts = [0, 0, 0]
            full = (1 << size) - 1
            for mask in range(full + 1):
                covered = mask
                for vertex, neighbors in enumerate(adj):
                    if mask & (1 << vertex):
                        if mask & neighbors:
                            break
                        covered |= neighbors
                else:
                    if covered == full:
                        counts[0 if mask & 1 else 1] += 1
                    elif covered == full - 1:
                        counts[2] += 1
            assert State(size, *counts) == classify(shape), shape

            def side(vertex, ancestor):
                return parent(*(side(w, vertex) for w in range(size)
                                if w != ancestor and adj[vertex] & (1 << w)))

            for v, neighbors in enumerate(adj):
                for w in range(v):
                    if neighbors & (1 << w):
                        assert join(side(v, w), side(w, v)) == sum(counts[:2])
                        cuts += 1
    print(f"Subset enumeration: {sum(map(len, shapes.values()))} rooted shapes, {cuts} edge cuts")


TABLE = (
    (), (0,), (1, 1), (2,), (3,), (2, 2), (4, 4), (6,), (7,),
    (4, 8), (6, 6), (8, 8), (6, 10), (10, 12), (12, 12), (10, 14),
    (14, 14), (6, 16), (14, 16), (18, 18), (10, 19), (18, 19),
    (19, 19), (14, 22), (14, 23), (14, 21), (14, 25),
)


def build_table():
    shapes = []
    for recipe in TABLE:
        shapes.append(tuple(shapes[i] for i in recipe))
    duplicate = lambda t: (t, t)
    a = ((duplicate(((),)),),)
    b = duplicate(a)
    d = (b, duplicate(b))
    e = duplicate(d)
    g = (e, duplicate(e))
    h = duplicate(g)
    assert [a, b, d, e, g, h, (g, h), duplicate(h)] == [
        shapes[i] for i in (4, 6, 12, 14, 18, 19, 21, 22)]
    return list(map(classify, shapes))


SCALE = 2 ** 60


def bracket(e):
    # Find consecutive dyadic bounds independently. Evaluate the determinant
    # of r*Id - F(.,v(E)) at r=(p/SCALE)^96, clearing denominators.
    a, s, t = e.ast()
    den = SCALE ** (e.size + 1)

    def sign_polynomial(p):
        r = p ** (e.size + 1)
        return r * ((r - a * den) * r - s * t * den ** 2) - (s-a) * s * t * den ** 3

    lo, hi = SCALE, 2 * SCALE
    assert sign_polynomial(lo) < 0 < sign_polynomial(hi)
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if sign_polynomial(mid) < 0:
            lo = mid
        else:
            hi = mid
    assert sign_polynomial(lo) < 0 < sign_polynomial(hi)
    assert 1331058509485776 * SCALE < lo * 10**15
    assert hi * 10**15 < 1331058509485777 * SCALE
    return lo, hi


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def cross(u, v):
    a, b, c = u
    x, y, z = v
    return b*z-c*y, c*x-a*z, a*y-b*x


def support_planes(points):
    # A nonnegative target is dominated by conv(points) iff every nonnegative
    # normal supports it below max(dot(normal,p)). Normalize normals to sum
    # to one. In the polygon where p maximizes, each vertex has two active
    # independent bounds from normal >= 0 and dot(normal,p-q) >= 0.
    planes = {}
    for p in points:
        constraints = [(1, 0, 0), (0, 1, 0), (0, 0, 1)]
        constraints.extend(tuple(a-b for a, b in zip(p, q)) for q in points if q != p)
        for u, v in combinations(constraints, 2):
            normal = cross(u, v)
            if max(normal) <= 0:
                normal = tuple(-x for x in normal)
            divisor = gcd(*normal)
            if not divisor or min(normal) < 0:
                continue
            normal = tuple(x // divisor for x in normal)
            if normal in planes:
                continue
            if all(dot(normal, bound) >= 0 for bound in constraints):
                planes[normal] = dot(normal, p)
    assert all(axis in planes for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    return planes


def check_uniform_error(states, lower, upper):
    # Certify a single h for *both* variable ends. Every entry of
    # B_Q M^h satisfies (1), so its entire tail including the limit lies
    # between the extrema at h,h+1,h+2. Use outward-rounded integer bounds.
    h = 64
    a, s, t = lower[14]
    A, S, T = upper[14]
    low_matrix = ((0, 0, t), (s-A, a, t), (0, s, 0))
    high_matrix = ((0, 0, T), (S-a, A, T), (0, S, 0))
    assert s >= A
    bilinear = ((1, -1, 1), (-1, 1, 0), (1, 0, 0))
    coordinate_max = [max(col) for col in zip(*upper)]
    total_width = 0
    for j in range(3):
        low = high = [SCALE * int(i == j) for i in range(3)]
        lower_tail, upper_tail = [], []
        for step in range(h + 3):
            if step >= h:
                lower_tail.append([sum(c * (x if c >= 0 else y)
                                       for c, x, y in zip(row, low, high)) for row in bilinear])
                upper_tail.append([sum(c * (y if c >= 0 else x)
                                       for c, x, y in zip(row, low, high)) for row in bilinear])
            low = [dot(row, low) // SCALE for row in low_matrix]
            high = [(dot(row, high) + SCALE - 1) // SCALE for row in high_matrix]
        for i in range(3):
            width = max(v[i] for v in upper_tail) - min(v[i] for v in lower_tail)
            total_width += coordinate_max[j] * coordinate_max[i] * width

    # C is the limit for two I ends. Its lower bound follows from the
    # minimum of the initial triple for those ends. Here lambda < 4/3 would
    # give a very coarse bound, so use the dyadic upper endpoint itself.
    _, lambda_hi = bracket(states[14])
    left = right = states[22]
    for _ in range(3):
        exponent = left.size + right.size + 2
        assert 10 * join(left, right) * SCALE**exponent > lambda_hi**exponent
        left = parent(left, states[14])
    # C > 1/10 and gamma-theta > 10^-7 from the strict lower bound on beta.
    assert total_width * 10**8 < SCALE**3
    print(f"Uniform error below 10^-8 for every h >= {h}, with C > 1/10")


def check_bounds(states):
    lo, hi = bracket(states[14])

    @cache
    def denominators(n):
        return hi**n, lo**n

    def enclose(state, upper=False):
        n = state.size + 1
        den = denominators(n)[upper]
        # Return integer lower/upper endpoints for SCALE * z.
        return tuple(((v << (60 * (n + 1))) + (den - 1 if upper else 0)) // den
                     for v in state.ast())

    lower = [enclose(st) for st in states]
    upper = [enclose(st, True) for st in states]
    amin, smin, _ = lower[14]
    amax, smax, _ = upper[14]
    assert smin > amax and SCALE > amax
    minrow = (smin*(smin-amax), SCALE*smin, SCALE*(SCALE-amax))
    maxrow = (smax*(smax-amin), SCALE*smax, SCALE*(SCALE-amin))
    low = [dot(minrow, v) for v in lower]
    high = [dot(maxrow, v) for v in upper]
    assert 10**6 * max(high[:21]) < 999974 * low[22]
    assert 10**7 * low[21] > 9999912 * high[22]
    assert 10**7 * high[21] < 9999913 * low[22]
    assert 9999913**2 < 999991 * 10**8

    exceptions = set(TABLE) | {(14, 24), (14, 26)}
    assert {q for q in exceptions if q and max(q) >= 21} == {
        (14, i) for i in (21, 22, 23, 24, 25, 26)}
    planes = support_planes(lower)
    counts = [0, 0]
    for arity in (1, 2):
        for children in combinations_with_replacement(range(len(states)), arity):
            if children in exceptions:
                continue
            target = enclose(parent(*(states[i] for i in children)), True)
            for normal, height in planes.items():
                assert 10**6 * dot(normal, target) <= 999991 * height, (children, normal)
            counts[arity - 1] += 1
    assert counts == [22, 355]
    print(f"Strict transitions: {counts}, using {len(planes)} exact supporting planes")
    print("Dyadic root bracket, functional gaps and exception transitions verified")
    check_uniform_error(states, lower, upper)


def check_paths(states):
    e, i, j = (states[t] for t in (14, 22, 21))
    assert (e.size, i.size, j.size) == (95, 1151, 863)

    def path(left, right, steps, k):
        ends = []
        for root in (left, right):
            extensions = [root]
            for _ in range(steps):
                extensions.append(parent(e, extensions[-1]))
            ends.append(extensions)
        counts = set()
        for a, b in zip(ends[0], reversed(ends[1])):
            assert a.size + b.size == 96*k + 2302
            counts.add(join(a, b))
        assert len(counts) == 1
        return counts.pop()

    for k in range(17):
        a = path(i, i, k, k)
        b = path(i, j, k+3, k)
        c = path(j, j, k+6, k)
        assert (b > c > a) if k == 0 else (a > b > c), k
    print("Candidate orders, all spine cuts and strict rankings verified for k=0,...,16")


if __name__ == "__main__":
    check_small_trees(10)
    states = build_table()
    check_bounds(states)
    check_paths(states)
