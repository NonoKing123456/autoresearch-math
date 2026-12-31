"""Independent exact tests for the unicyclic mean-distance audit (standard library)."""

from collections import Counter, deque
from fractions import Fraction as F
from itertools import product
from math import ceil, factorial
from random import Random


def require(condition, witness):
    if not condition:
        raise ArithmeticError(witness)


def scalar_test(c, t, cycle):
    """Minimize the original (10) directly, allowing the full range from (7)."""
    mass = cycle * c / (1 - c)
    if t > mass:
        return "outside"
    delta = max(0, cycle / 4 + (
        1 - cycle / 4 - c * t + 2 * c * (1 - c) * t**2 / (3 * cycle)
    ) / c**2)
    if delta > cycle / 4:
        return "outside"
    strength = cycle * mass * (2 - t) / (1 - t)
    h_upper = F(22, 7)**2 * (16 - cycle**2) / 4
    r_lower = F(314, 100)**2 * cycle**2 / 48 - 1
    shift = delta / (2 * cycle)
    leading = strength - h_upper
    slope = 2 * strength * shift - h_upper / 2
    constant = strength * shift**2 + r_lower
    require(leading > 0, ("Z <= upper bound for H", c, t, cycle))
    minimum_at = max(0, -slope / (2 * leading))
    require(constant + minimum_at * (slope + leading * minimum_at) >= 0,
            ("negative quadratic lower bound", c, t, cycle, delta, minimum_at))
    return "positive minimizer" if minimum_at else "zero minimizer"


def scalar_checks(rng):
    counts = Counter()
    tiny = F(1, 2**64)
    cs = [F(1, 32) + offset * tiny for offset in (-1, 0, 1)]
    for exponent in (1, 4, 16, 32, 64):
        e = F(1, 2**exponent)
        cs.extend((e, 1 - e))
    for c in cs:
        for t in (tiny, c, (1+c)/2, 1-tiny):
            for loss in (tiny, F(1, 3), F(2, 3), 1-tiny):
                counts[scalar_test(c, t, 4 * (1 - c*t*loss))] += 1
            at_mass_boundary = t * (1-c) / c
            if at_mass_boundary < 4:
                counts[scalar_test(c, t, at_mass_boundary)] += 1
    for _ in range(10000):
        c, t, loss = (F(rng.randrange(1, 10000), 10000) for _ in range(3))
        counts[scalar_test(c, t, 4 * (1 - c*t*loss))] += 1
    require(min(counts[tag] for tag in ("positive minimizer", "zero minimizer")) > 0,
            counts)
    return dict(counts)


def vertex_distances(neighbors, start):
    distance = {start: 0}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        for u in neighbors[v]:
            if u not in distance:
                distance[u] = distance[v] + 1
                queue.append(u)
    return distance


def exact_mean(edges, neighbors):
    """Integrate over ordered pairs of unit edges on an even cycle with trees."""
    distances = [vertex_distances(neighbors, v) for v in range(len(neighbors))]
    # Each edge paired with itself contributes 1/3. For two distinct
    # edges the four endpoint distances change by exactly one across an
    # endpoint flip, by bipartiteness. A single closest corner yields
    # mean m+1. Two opposite closest corners yield m+E[min(S,2-S)]
    # = m+2/3, with S the sum of two independent uniform coordinates.
    thirds = len(edges)
    for i, (a, b) in enumerate(edges):
        for u, v in edges[:i]:
            corners = [distances[a][u], distances[a][v],
                       distances[b][u], distances[b][v]]
            m = min(corners)
            thirds += 2 * (3*m + (3 if corners.count(m) == 1 else 2))
    return F(thirds, 3 * len(edges)**2)


def cosine_upper(rho):
    # 3.14159 < pi follows by summing the arctan series through n=9
    # for 1/2 and 1/3. Taylor through degree 16 bounds cos from above
    # on [0,pi] by the alternating tail. Round up to an odd dyadic.
    angle = F(314159, 100000) / (2 * rho)
    upper = sum((-1)**j * angle**(2*j) / factorial(2*j) for j in range(9))
    return F(2 * ceil(upper * 2**35) + 1, 2**36)


def has_two_negative_pivots(neighbors, level):
    # Exact symmetric elimination on level*D - A. A negative scalar
    # pivot adds one negative eigenvalue by congruence with its Schur
    # complement. A zero pivot is an audit error, never a successful test.
    rows = []
    for v, adjacent in enumerate(neighbors):
        row = {u: -F(mult) for u, mult in adjacent.items()}
        row[v] = level * sum(adjacent.values())
        rows.append(row)
    negatives = 0
    for v in reversed(range(len(rows))):
        pivot = rows[v][v]
        require(pivot != 0, ("zero inertia pivot", v, level))
        negatives += pivot < 0
        if negatives >= 2:
            return True
        prior = [(u, val) for u, val in rows[v].items() if u < v and val]
        for u, a in prior:
            for w, b in prior:
                rows[u][w] = rows[u].get(w, 0) - a * b / pivot
    return False


def graph_test(cycle, parents):
    # A 2-cycle has two parallel unit edges. Every even cycle is
    # bipartite, so subdivision includes loops and rational length ratios.
    edges = [(v, (v+1) % cycle) for v in range(cycle)]
    edges.extend((parent, v) for v, parent in enumerate(parents, cycle))
    neighbors = [Counter() for _ in edges]
    for a, b in edges:
        neighbors[a][b] += 1
        neighbors[b][a] += 1
    rho = exact_mean(edges, neighbors)
    if not parents:
        require(rho == F(cycle, 4), ("circle mean", cycle, rho))
        return "circle"
    # For 0<k<pi, sine interpolation from vertex data solves all
    # vertex conditions exactly when A u = cos(k) D u. Two eigenvalues
    # above cos(pi/(2*rho)), one of them the simple eigenvalue 1,
    # give the required nonconstant mode. With at least three vertices
    # a connected bipartite graph also has an eigenvalue in (-1,1).
    if rho > F(1, 2):
        require(has_two_negative_pivots(neighbors, cosine_upper(rho)),
                ("spectral inequality not certified", cycle, parents, rho))
    return "with attachments"


def graph_checks(rng):
    counts = Counter()
    for cycle in (2, 4, 6):
        for n in range(cycle, 8):
            for parents in product(*(range(v) for v in range(cycle, n))):
                counts[graph_test(cycle, parents)] += 1
    for _ in range(150):
        cycle = 2*rng.randrange(1, 10)
        n = rng.randrange(cycle, cycle+20)
        counts[graph_test(cycle, [rng.randrange(v) for v in range(cycle, n)])] += 1
    for cycle in (2, 32, 96):
        for parents in ([], [0], [0, cycle//2], [0]*35 + [cycle//2],
                        [0] + list(range(cycle, cycle+35))):
            counts[graph_test(cycle, parents)] += 1
    return dict(counts)


if __name__ == "__main__":
    rng = Random(20261229)
    print("Rational scalar checks:", scalar_checks(rng))
    print("Exact metric graph checks:", graph_checks(rng))
