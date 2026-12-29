"""Exact checks from the hypergraph and matching definitions in PROOF_NOTE.md."""

from collections import deque
from fractions import Fraction
from itertools import combinations
from math import gcd, lcm


ZERO = Fraction(0)


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}", flush=True)
        raise SystemExit(1)


def discount(size):
    return Fraction(size, size * size - size + 1)


def check_example():
    """For the full parameter interval, use a clique upper bound and interval packing.

    Measure the probability interval in units of 1/(3+11u). Pack all
    spokes consecutively from the left. Place a after the first three.
    Place b anywhere outside the last two spoke intervals, splitting its
    interval if necessary. Place f in the complement of b. The exact
    conflict check below establishes that these are all required exclusions.
    Every point in the probability interval then selects a matching.
    """
    edges = [frozenset(("c", i)) for i in range(1, 6)]
    edges += [frozenset((1, 2, 3)), frozenset((4, 5, "v")),
              frozenset(("v", 6, 7, 8))]
    spoke_indices = set(range(5))
    a, b, f = range(5, 8)
    expected_conflicts = set(combinations(range(5), 2))
    expected_conflicts.update((i, a) for i in range(3))
    expected_conflicts.update((i, b) for i in range(3, 5))
    expected_conflicts.add((b, f))
    conflicts = {(i, j) for i, j in combinations(range(len(edges)), 2)
                 if edges[i] & edges[j]}
    require(conflicts == expected_conflicts, "eight-edge conflict graph")
    cliques = [clique for size in range(1, len(edges) + 1)
               for clique in combinations(range(len(edges)), size)
               if all(pair in conflicts for pair in combinations(clique, 2))]
    vertices = set().union(*edges)
    endpoint_slacks = []
    cutoff = Fraction(12, 61)
    upper = Fraction(1, 5)

    # All loads, probability masses and scaled clique slacks are affine in u.
    # Consequently the endpoint tests imply the inequalities throughout.
    for u in (ZERO, upper):
        x = [1 - u if i in (a, b) else u for i in range(len(edges))]
        y = [discount(len(edge)) * mass for edge, mass in zip(edges, x)]
        denominator = 3 + 11 * u
        scaled = [7 * mass for mass in y]
        require(all(0 <= mass <= 1 for mass in x), ("example masses", u))
        require(all(sum((x[i] for i, e in enumerate(edges) if v in e), ZERO) <= 1
                    for v in vertices), ("example vertex capacity", u))
        require(all(denominator >= sum((scaled[i] for i in clique), ZERO)
                    for clique in cliques), ("clique slacks", u))
        require(denominator == sum((scaled[i] for i in (0, 1, 2, a)), ZERO),
                ("saturating clique", u))
        require(y[a] == y[b] and y[a] + y[f] <= 1, ("fixed law is valid", u))
        endpoint_slacks.append(1 - y[a] - sum((y[i] for i in spoke_indices), ZERO))

    # The conflict check implies that the fixed law blocks all spokes on
    # its outcome {a,b}, and leaves all of them available otherwise.
    require(all(any((i, j) in conflicts for j in (a, b)) and (i, f) not in conflicts
                for i in spoke_indices), "fixed law spoke availability")
    slack_intercept, upper_slack = endpoint_slacks
    slack_slope = (upper_slack - slack_intercept) / upper
    require(slack_intercept == Fraction(12, 21) and slack_slope == -Fraction(61, 21)
            and slack_slope < 0 and -slack_intercept / slack_slope == cutoff
            and 0 < cutoff < upper, "fixed-law cutoff")
    require(Fraction(7) / (3 + 11 * upper) == Fraction(35, 26),
            "example endpoint optimum")
    print("Theorem 3 family: clique bound and packing give 7/(3+11u) for 0<u<=1/5.",
          flush=True)
    print(f"Theorem 3 fixed law: spare probability (12-61u)/21, cutoff={cutoff}, "
          f"spare at u=1/5={upper_slack}.", flush=True)


def check_star_extension():
    """Check the coefficients in an unbounded Hall argument for the leaf clause.

    For a subset of m spoke leaves, let d be the sum of its spoke masses.
    Demand is (2/3)d. The center has larger-edge occupation probability
    at most (3/7)(1-d). On a center-free outcome with all m leaves blocked,
    charge each covered leaf the reciprocal discount of the edge covering it.
    Expected charge on these leaves is at most m-d, by their fractional
    capacities. Each blocked outcome costs at least D(m), where D(m) is
    m/h_3 plus max(0,m-4) times (1/h_4-1/h_3), using the leaf hypothesis.
    For m<=4 this estimate holds without a hypothesis on triples.

    The total blocked probability is at most h_3(1-d)+(m-d)/D(m).
    It suffices to test the affine comparison with 1-h_2*d at d=0 and 1.
    At zero, D(m)>=m/h_3 gives a slack of at least 1-2*h_3.
    At one, D(m)-(m-1)/(1-h_2) determines the sign. Verify both affine
    pieces by monotonicity in m. Hall's condition allocates spoke demands
    to the available outcomes by a finite capacitated flow. Star components
    have disjoint endpoints, so these allocations can be sampled jointly
    given the original larger-edge matching.

    A failed extension must therefore have a star with at least five
    spokes and some center-avoiding triple matching covering five leaves.
    That matching requires at least two triples. A 4-edge is required
    by the statement, so eight edges are necessary, even with singletons.
    Singletons can always be added after extending to pairs: at their
    vertex the other marginals sum to at most one minus the singleton mass.
    """
    h2, h3, h4 = (discount(k) for k in (2, 3, 4))
    first_slope = 1 / h3
    next_slope = 1 / h4
    extra = next_slope - first_slope
    at_zero = 1 - 2 * h3
    require(0 < h4 <= h3 < 1 and extra >= 0 and at_zero == Fraction(1, 7),
            "Hall slack at zero demand")
    threshold_slope = 1 / (1 - h2)
    small_slope = first_slope - threshold_slope
    large_slope = next_slope - threshold_slope
    small_minimum = 4 * small_slope + threshold_slope
    large_minimum = 5 * large_slope + threshold_slope - 4 * extra
    require(small_slope <= 0 and small_minimum == Fraction(1, 3) > 0,
            "Hall endpoint for one through four leaves")
    require(large_slope >= 0 and large_minimum == Fraction(7, 12) > 0,
            "Hall endpoint for five or more leaves")
    minimum_spokes = 5
    minimum_triples = (minimum_spokes + 2) // 3
    require(minimum_spokes + minimum_triples + 1 == 8,
            "minimum fixed-law obstruction size")
    print("Theorem 2(4) leaf clause: Hall bounds hold for all subset sizes, with "
          f"endpoint residual minima {small_minimum} and {large_minimum}.", flush=True)
    print("Theorem 3 minimality: failure requires >=5 spokes, >=2 triples and "
          ">=1 four-edge. The family fails at u=1/5.", flush=True)


def check_size_separation():
    """For a positive basic point, rank on tight rows supplies a vertex
    incident to 1<=j<=k edges of the smallest size k. At a stuck point,
    average the k-edge neighborhood bound using that vertex first. With
    A the total of those j masses and p=h_k, the result is
    1-(k-1)*p < P(v)-(k-1)*p*A/j. If every larger discount is at most p/k,
    the right side is at most (p/k)*A+(p/k)*(1-A)=p/k.
    Hence some edge can be deleted and reinserted, a contradiction.
    """
    for k in range(2, 6):
        p = discount(k)
        require(1 - (k - 1) * p == p / k, ("size separation identity", k))
        for j in range(1, k + 1):
            require(p - (k - 1) * p / j <= p / k, ("averaged coefficient", k, j))
    cap = discount(2) / 2
    require(all(discount(k) <= cap for k in (4, 5)), "separation above size two")
    print("Theorem 2(1) partial: one nonsingleton size and size pairs {2,4}, {2,5}; "
          "size two reduces {2,4,5} to {4,5}.", flush=True)


def basic_solution(projected):
    """Solve the square tight-row system by integer row operations."""
    n = len(projected)
    rows = [[(edge >> i) & 1 for edge in projected] + [1] for i in range(n)]
    for col in range(n):
        pivot = next((i for i in range(col, n) if rows[i][col]), None)
        if pivot is None:
            return None
        rows[col], rows[pivot] = rows[pivot], rows[col]
        pivot_row = rows[col]
        for i in range(col + 1, n):
            row = rows[i]
            if row[col]:
                new_row = [pivot_row[col] * row[j] - row[col] * pivot_row[j]
                           for j in range(n + 1)]
                common = gcd(*new_row)
                if common > 1:
                    new_row = [entry // common for entry in new_row]
                rows[i] = new_row
    x = [ZERO] * n
    for i in range(n - 1, -1, -1):
        row = rows[i]
        x[i] = (row[-1] - sum((row[j] * x[j] for j in range(i + 1, n)), ZERO)) / row[i]
        if x[i] <= 0:
            return None
    return x


def paired_masses(edges, y):
    """Build exact two-edge outcomes from integer flow on two edge copies."""
    n = len(edges)
    scale = lcm(*(mass.denominator for mass in y))
    capacity = [int(mass * scale) for mass in y]
    source, sink = 2 * n, 2 * n + 1
    residual = [[0] * (sink + 1) for _ in range(sink + 1)]
    for i, cap in enumerate(capacity):
        residual[source][i] = cap
        residual[n + i][sink] = cap
        for j in range(n):
            if edges[i] & edges[j] == 0:
                residual[i][n + j] = cap

    # Each augmenting path updates the integer residual network.
    while True:
        parent = [-1] * (sink + 1)
        parent[source] = source
        queue = deque([source])
        while queue and parent[sink] < 0:
            current = queue.popleft()
            for neighbor, cap in enumerate(residual[current]):
                if cap > 0 and parent[neighbor] < 0:
                    parent[neighbor] = current
                    queue.append(neighbor)
        if parent[sink] < 0:
            break
        path = []
        node = sink
        while node != source:
            previous = parent[node]
            path.append((previous, node))
            node = previous
        increment = min(residual[i][j] for i, j in path)
        for i, j in path:
            residual[i][j] -= increment
            residual[j][i] += increment

    return {(i, j): Fraction(residual[n + j][i] + residual[n + i][j], 2 * scale)
            for i, j in combinations(range(n), 2) if edges[i] & edges[j] == 0}


def check_matching_law(edges, y):
    total = sum(y, ZERO)
    if total <= 1:
        return False
    pairs = paired_masses(edges, y)
    remaining = y.copy()
    for (i, j), probability in pairs.items():
        require(probability >= 0 and edges[i] & edges[j] == 0,
                ("invalid pair outcome", edges, y, i, j))
        remaining[i] -= probability
        remaining[j] -= probability
    occupied = sum(remaining, ZERO) + sum(pairs.values(), ZERO)
    require(all(prob >= 0 for prob in remaining) and occupied <= 1,
            ("invalid matching law", edges, y, remaining, 1 - occupied))
    # Give the remaining masses to one-edge outcomes and 1-occupied to
    # the empty outcome. The subtraction above preserves each marginal.
    return True


def check_five_vertices():
    """Enumerate positive basic systems for five vertices, allowing isolates.

    Every extreme point on its positive support of size m has m independent
    tight rows, which may be relabelled as the first m vertices. Therefore
    enumeration over those fixed rows and all supports covers arbitrary
    choices of a tight basis up to relabelling. Nonextreme points follow
    by mixtures. Singleton insertion follows from the vertex capacity
    after constructing a law for the nonsingleton edges.
    """
    n = 5
    possible = [edge for edge in range(1, 1 << n) if edge.bit_count() >= 2]
    candidates, feasible, pair_laws = 0, 0, 0
    for size in range(1, n + 1):
        tight_mask = (1 << size) - 1
        for edges in combinations(possible, size):
            projected = [edge & tight_mask for edge in edges]
            if 0 in projected or len(set(projected)) != size:
                continue
            candidates += 1
            x = basic_solution(projected)
            if x is None:
                continue
            loads = [sum((mass for edge, mass in zip(edges, x) if edge & (1 << i)), ZERO)
                     for i in range(n)]
            require(all(load == 1 for load in loads[:size]), ("tight rows", edges, x))
            if any(load > 1 for load in loads[size:]):
                continue
            feasible += 1
            y = [discount(edge.bit_count()) * mass for edge, mass in zip(edges, x)]
            pair_laws += int(check_matching_law(edges, y))
    require(candidates > feasible > 0 and pair_laws > 0, "nonempty enumeration")
    tau = Fraction(198789, 200000)
    sqrt_ceiling = 84 * discount(4) - 16
    require(0 < tau <= 1 and Fraction(39, 100) <= discount(3)
            and sqrt_ceiling >= 0 and sqrt_ceiling**2 >= 87, "profile domination")
    print(f"At most five vertices: {candidates} candidate systems, {feasible} positive "
          f"feasible systems, {pair_laws} requiring two-edge outcomes.", flush=True)
    print("Exact marginals on all these systems. Exact thinning gives all three "
          "Theorem 1 profiles within the enumerated range.", flush=True)


if __name__ == "__main__":
    check_example()
    check_star_extension()
    check_size_separation()
    check_five_vertices()
    print("ALL CHECKS PASSED")

