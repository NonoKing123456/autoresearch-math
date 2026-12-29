"""Enumerate fractional matching vertices and test their marginal laws.

Pad the ground set to six vertices. Singletons can be restored by insertion
at their vertex since the target marginals give a total vertex load <= 1.
Every positive basic point with m nonsingleton edges has m independent
tight incidence rows. Since we enumerate all supports, relabeling puts
those rows first. Relabel within the tight and remaining rows so the smallest
support edge mask equals the smallest representative of its edge type, where
types are the pair of counts in the two groups of rows. To see this, pick the
type occurring in the support with the smallest representative and send one
edge of that type to its representative. Every other edge stays in its type,
so its mask is at least as large. Feasibility on the unused rows is checked.
By convexity and restriction to positive support, this covers all fractional
matchings on the stated ground set, including points that are not extreme.

After removing singletons, a matching has at most three edges. For the law
restricted to sizes zero through two, use the following cut test. Set C =
sum(y) and build the bipartite double cover of the disjointness
graph, with source and sink capacities y on the left and right copies and
unlimited middle arcs between disjoint edges. If N(S) is the union of the
neighbors of S, a cut retaining left set S has minimum capacity
C-y(S)+y(N(S)). A flow with value F gives pair-outcome mass F/2 by halving the
sum of the two directed flows for each pair. Its incident pair mass at each
edge is at most y there. The remaining marginal goes to single-edge outcomes.
Conversely, every law gives such a flow by putting its pair mass in both
directions. Thus y is feasible exactly when the maximum flow is at least
2(C-1), equivalently C+max_S(y(S)-y(N(S))) <= 2. For a residual probability
budget b, replace the right-hand side of the latter inequality with 2*b.

Give each three-edge matching T a variable t_T for its probability. Apply
the cut test to marginals remaining after these outcomes are allocated, with
budget 1-sum(t_T). This makes the inequality for left set S linear, with
coefficient 1+|T intersect S|-|T intersect N(S)| on t_T when written as a
lower bound. Include nonnegative variables, residual marginals and budget.
Eliminate the variables by combining all lower/upper bound pairs exactly.

On a six-vertex ground set the disjoint pair and 4-edge of a bridge form a
perfect matching. A positive basic point with all bridge edges would have a
nonzero direction given by the perfect matching's incidence vector minus
the fractional point. The direction vanishes on all tight rows, and small
perturbations of either sign stay feasible since the direction is supported
on positive edges. Thus no basic instance contains a bridge. The convex
decomposition still covers fractional points with bridges in their support.
"""

from fractions import Fraction
from itertools import combinations


def check(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def discount(size):
    return Fraction(size, size * size - size + 1)


def spread_bits(edge, spacing, vertex_count):
    result = 0
    for vertex in range(vertex_count):
        result |= ((edge >> vertex) & 1) << (vertex * spacing)
    return result


def incidence_rows(edges, vertex_count, columns):
    edge_count = len(edges)
    packed = 0
    for index, edge in enumerate(edges):
        packed |= columns[edge] << index
    mask = (1 << edge_count) - 1
    return tuple((packed >> (vertex * edge_count)) & mask for vertex in range(vertex_count))


def supports(all_edges, tight_count):
    tight = (1 << tight_count) - 1
    representatives = {}
    for edge in all_edges:
        edge_type = ((edge & tight).bit_count(), (edge & ~tight).bit_count())
        representatives.setdefault(edge_type, edge)
    for first in representatives.values():
        later = tuple(edge for edge in all_edges if edge > first)
        for tail in combinations(later, tight_count - 1):
            yield (first,) + tail


def solve_tight_rows(rows):
    size = len(rows)
    # Distinct tight rows at a positive point cannot contain each other.
    for first, second in combinations(rows, 2):
        if (first & second) in (first, second):
            return None
    matrix = [[Fraction((mask >> column) & 1) for column in range(size)] + [Fraction(1)]
              for mask in rows]
    for column in range(size):
        pivot = next((row for row in range(column, size) if matrix[row][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        row = matrix[column]
        divisor = row[column]
        matrix[column] = [value / divisor for value in row]
        for other in range(size):
            if other != column and matrix[other][column]:
                multiplier = matrix[other][column]
                matrix[other] = [current - multiplier * pivot_value
                                 for current, pivot_value in zip(matrix[other], matrix[column])]
    return tuple(row[-1] for row in matrix)


def subset_neighbors(edges):
    edge_neighbors = []
    for edge in edges:
        neighbors = 0
        for index, other in enumerate(edges):
            if edge & other == 0:
                neighbors |= 1 << index
        edge_neighbors.append(neighbors)
    unions = [0] * (1 << len(edges))
    for subset in range(1, len(unions)):
        bit = subset & -subset
        unions[subset] = unions[subset ^ bit] | edge_neighbors[bit.bit_length() - 1]
    return unions


def subset_masses(marginals):
    masses = [Fraction(0)] * (1 << len(marginals))
    for subset in range(1, len(masses)):
        bit = subset & -subset
        masses[subset] = masses[subset ^ bit] + marginals[bit.bit_length() - 1]
    return masses


def feasible_linear_bounds(bounds, variable_count):
    for _ in range(variable_count):
        best = {}
        for coefficients, rhs in bounds:
            if coefficients not in best or rhs > best[coefficients]:
                best[coefficients] = rhs
        lower = [(a, b) for a, b in best.items() if a[-1] > 0]
        upper = [(a, b) for a, b in best.items() if a[-1] < 0]
        bounds = [(a[:-1], b) for a, b in best.items() if a[-1] == 0]
        for lower_coeffs, lower_rhs in lower:
            for upper_coeffs, upper_rhs in upper:
                coefficients = tuple(lower_coeffs[-1] * high - upper_coeffs[-1] * low
                                     for low, high in zip(lower_coeffs[:-1], upper_coeffs[:-1]))
                rhs = lower_coeffs[-1] * upper_rhs - upper_coeffs[-1] * lower_rhs
                bounds.append((coefficients, rhs))
    return all(rhs <= 0 for _, rhs in bounds)


def feasible_with_three_edge_outcomes(marginals, masses, neighbors, triples):
    bounds = []
    for index in range(len(triples)):
        bounds.append((tuple(int(other == index) for other in range(len(triples))), Fraction(0)))
    bounds.append(((-1,) * len(triples), Fraction(-1)))
    for index, value in enumerate(marginals):
        bounds.append((tuple(-int(bool(triple & (1 << index))) for triple in triples), -value))
    for subset, neighbor_set in enumerate(neighbors):
        coefficients = tuple(1 + (triple & subset).bit_count() - (triple & neighbor_set).bit_count()
                             for triple in triples)
        bounds.append((coefficients, masses[-1] + masses[subset] - masses[neighbor_set] - 2))
    return feasible_linear_bounds(bounds, len(triples))


def three_edge_matchings(edges):
    return tuple((1 << i) | (1 << j) | (1 << k)
                 for i, j, k in combinations(range(len(edges)), 3)
                 if ((edges[i] & edges[j]) | (edges[i] & edges[k]) | (edges[j] & edges[k])) == 0)


def has_bridge(edges):
    return any(pair & quadruple == 0 and triple & pair and triple & quadruple
               for pair in edges if pair.bit_count() == 2
               for triple in edges if triple.bit_count() == 3
               for quadruple in edges if quadruple.bit_count() == 4)


def check_small_ground_sets():
    vertex_count = 6
    all_edges = tuple(mask for mask in range(1 << vertex_count) if 2 <= mask.bit_count() <= 5)
    exact = {size: discount(size) for size in range(1, 6)}
    tau = Fraction(198789, 200000)
    upper_root = Fraction(932738, 100000)
    check(upper_root > 0 and upper_root ** 2 > 87, "positive rational upper bound on sqrt(87)")
    profiles = {
        "exact": exact,
        "Theorem 1 row 1": {1: Fraction(1), 2: exact[2], 3: tau * exact[3], 4: tau * exact[4]},
        "Theorem 1 row 2 upper bound": {1: Fraction(1), 2: exact[2], 3: exact[3],
                                        4: (16 + upper_root) / 84},
        "Theorem 1 row 3": {1: Fraction(1), 2: exact[2], 3: Fraction(39, 100), 4: exact[4]},
    }
    check(all(0 < factor <= 1 for profile in profiles.values() for factor in profile.values()),
          "profile range and singleton insertion")
    trials = dict.fromkeys(profiles, 0)
    bridge_trials = dict.fromkeys(profiles, 0)
    three_edge_trials = dict.fromkeys(profiles, 0)
    enumerated = 0
    for edge_count in range(1, vertex_count + 1):
        columns = {edge: spread_bits(edge, edge_count, vertex_count) for edge in all_edges}
        for edges in supports(all_edges, edge_count):
            enumerated += 1
            rows = incidence_rows(edges, vertex_count, columns)
            point = solve_tight_rows(rows[:edge_count])
            if point is None or min(point) <= 0:
                continue
            for row in rows[:edge_count]:
                load = sum((value for index, value in enumerate(point) if row & (1 << index)),
                           Fraction(0))
                check(load == 1, ("tight row solution", edges, point, row, load))
            if any(sum((value for index, value in enumerate(point) if row & (1 << index)),
                       Fraction(0)) > 1 for row in rows[edge_count:]):
                continue

            neighbors = subset_neighbors(edges)
            sizes = tuple(edge.bit_count() for edge in edges)
            triples = three_edge_matchings(edges)
            bridge = has_bridge(edges)
            for name, profile in profiles.items():
                if any(size not in profile for size in sizes):
                    continue
                marginals = tuple(profile[size] * value for size, value in zip(sizes, point))
                masses = subset_masses(marginals)
                if triples:
                    check(feasible_with_three_edge_outcomes(marginals, masses, neighbors, triples),
                          (name, "edge masks", edges, "fractional point", point, "linear bounds"))
                    three_edge_trials[name] += 1
                else:
                    deficit, cut = max((masses[subset] - masses[neighbor_set], subset)
                                       for subset, neighbor_set in enumerate(neighbors))
                    required = (masses[-1] + deficit) / 2
                    check(required <= 1, (name, "edge masks", edges, "fractional point", point,
                                          "cut mask", cut, "required probability", required))
                trials[name] += 1
                bridge_trials[name] += int(bridge)

    print(f"Ground set <=6 vertices: considered {enumerated} support/tight-row pairs by relabeling.")
    for name in profiles:
        print(f"{name}: {trials[name]} feasible positive basic instances, "
              f"{three_edge_trials[name]} admitting three-edge outcomes, "
              f"{bridge_trials[name]} with a bridge.")
        check(trials[name] > 0 and three_edge_trials[name] > 0 and bridge_trials[name] == 0,
              ("basic instance coverage", name, trials[name], three_edge_trials[name], bridge_trials[name]))
    print(f"Row 2 upper bound uses sqrt(87) < {upper_root}.")


if __name__ == "__main__":
    check_small_ground_sets()
    print("ALL CHECKS PASSED")
