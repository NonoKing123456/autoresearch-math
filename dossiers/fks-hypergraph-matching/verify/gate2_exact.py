"""Independent Gate 2 checks from PROOF_NOTE.md, using the standard library."""

from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, groupby, permutations, product
from math import lcm


ZERO = Fraction(0)
ONE = Fraction(1)
H = {size: Fraction(size, size * size - size + 1) for size in range(1, 6)}


def require(condition, evidence):
    if not condition:
        print(f"FAILED {evidence}")
        raise SystemExit(1)


def mask_subsets(size):
    for bits in range(1 << size):
        yield tuple(index for index in range(size) if bits & (1 << index))


def extend_clique_measure(law, clique, marginals, total):
    """Glue two measures along the matching on their common clique."""
    known = frozenset().union(*law)
    overlap = known & clique
    new_law = {frozenset((edge,)): marginals[edge] for edge in clique}
    new_law[frozenset()] = total - sum(new_law.values(), ZERO)
    overlap_mass = defaultdict(Fraction)
    for outcome, mass in new_law.items():
        require(mass >= 0, ("negative clique mass", clique, outcome, mass))
        overlap_mass[outcome & overlap] += mass

    previous_overlap_mass = defaultdict(Fraction)
    for outcome, mass in law.items():
        previous_overlap_mass[outcome & overlap] += mass
    require(previous_overlap_mass == overlap_mass, ("incompatible clique measures", overlap))

    result = defaultdict(Fraction)
    for earlier, earlier_mass in law.items():
        common = earlier & overlap
        for later, later_mass in new_law.items():
            if later & overlap == common and earlier_mass and later_mass:
                result[earlier | later] += earlier_mass * later_mass / overlap_mass[common]
    # Keep zero-mass nodes in the structural bookkeeping, even at u=0.
    for edge in known | clique:
        result.setdefault(frozenset((edge,)), ZERO)
    return result


def check_eight_edges():
    spokes = tuple(f"d{index}" for index in range(1, 6))
    edges = {edge: frozenset(("c", index)) for index, edge in enumerate(spokes, 1)}
    edges.update(a=frozenset((1, 2, 3)), b=frozenset((4, 5, "v")),
                 f=frozenset(("v", 6, 7, 8)))

    conflicts = {
        frozenset((first, second))
        for first, second in combinations(edges, 2)
        if edges[first] & edges[second]
    }
    names = tuple(edges)
    candidates = [
        frozenset(names[index] for index in subset)
        for subset in mask_subsets(len(names))
        if subset and all(frozenset((names[i], names[j])) in conflicts
                          for i, j in combinations(subset, 2))
    ]
    maximal = {clique for clique in candidates if not any(clique < other for other in candidates)}
    # Build the tree starting with the central clique of spokes.
    cliques = (
        frozenset(spokes),
        frozenset((*spokes[:3], "a")),
        frozenset((*spokes[3:], "b")),
        frozenset(("b", "f")),
    )
    require(set(cliques) == maximal, ("maximal cliques", maximal))
    known = frozenset()
    earlier = []
    for clique in cliques:
        require(not earlier or any((known & clique) <= parent for parent in earlier),
                ("running intersection", clique))
        earlier.append(clique)
        known |= clique
    require(all(any(conflict <= clique for clique in cliques) for conflict in conflicts),
            "clique tree covers every intersecting pair")

    def fractional_masses(u):
        return {edge: ONE - u if edge in {"a", "b"} else u for edge in edges}

    def target(u):
        masses = fractional_masses(u)
        return {edge: H[len(vertices)] * masses[edge] for edge, vertices in edges.items()}

    def verify_measure(law, marginals, total):
        require(sum(law.values(), ZERO) == total, ("law total", total))
        for outcome, probability in law.items():
            require(probability >= 0 and all(not (conflict <= outcome) for conflict in conflicts),
                    ("invalid matching outcome", outcome, probability))
        for edge, mass in marginals.items():
            actual = sum((value for outcome, value in law.items() if edge in outcome), ZERO)
            require(actual == mass, ("marginal", edge, actual, mass))

    vertices = frozenset().union(*edges.values())
    laws = []
    end = Fraction(1, 5)
    for u in (ZERO, end):
        masses = fractional_masses(u)
        require(min(masses.values()) >= 0, ("support mass", u))
        for vertex in vertices:
            require(sum((masses[e] for e in edges if vertex in edges[e]), ZERO) <= ONE,
                    ("vertex capacity", u, vertex))
        marginals = target(u)
        total = (3 + 11 * u) / 7
        loads = [sum((marginals[edge] for edge in clique), ZERO) for clique in cliques]
        require(loads[1] == max(loads) == total, ("clique maximum", u, loads, total))
        law = {frozenset(): total}
        for clique in cliques:
            law = extend_clique_measure(law, clique, marginals, total)
        verify_measure(law, marginals, total)
        laws.append(law)

    # Vertex loads, clique loads, total mass, and unscaled marginals are affine
    # in u. Convex interpolation of the endpoint measures therefore gives the
    # required measure throughout the interval. Normalize by its total mass.
    cutoff = Fraction(12, 61)
    samples = (Fraction(1, 100), cutoff, end)
    for u in samples:
        total = (3 + 11 * u) / 7
        support = laws[0].keys() | laws[1].keys()
        interpolated = {
            outcome: ((1 - u / end) * laws[0].get(outcome, ZERO)
                      + u / end * laws[1].get(outcome, ZERO)) / total
            for outcome in support
        }
        verify_measure(interpolated, {edge: mass / total for edge, mass in target(u).items()}, ONE)
    print("T3 ratio: 4 maximal cliques and exact endpoint laws certify rho = 7/(3+11u) on (0,1/5].")

    fixed_outcomes = (frozenset(("a", "b")), frozenset(("f",)), frozenset())
    available = []
    for outcome in fixed_outcomes:
        available.append({spoke for spoke in spokes
                          if all(frozenset((spoke, edge)) not in conflicts for edge in outcome)})
    require(available == [set(), set(spokes), set(spokes)], ("availability", available))

    def fixed_gap(u):
        marginals = target(u)
        masses = (marginals["a"], marginals["f"], 1 - marginals["a"] - marginals["f"])
        verify_measure(dict(zip(fixed_outcomes, masses)), {edge: marginals[edge] for edge in ("a", "b", "f")}, ONE)
        free_mass = sum((mass for mass, free in zip(masses, available) if free), ZERO)
        demand = sum((marginals[spoke] for spoke in spokes), ZERO)
        return free_mass - demand

    # At most one spoke can be inserted. All spokes are available on exactly
    # the same outcomes, so the total demand test is also sufficient.
    require(fixed_gap(ZERO) == Fraction(4, 7) and fixed_gap(cutoff) == ZERO
            and fixed_gap(end) == -Fraction(1, 105), "affine fixed-law cutoff")
    print("T3 fixed law: affine slack is 4/7 at u=0, 0 at u=12/61, and -1/105 at u=1/5.")


def check_star_extension():
    # The capacitated Hall condition for a set of q positive spokes of total
    # fractional mass D is P(at least one is available) >= h_2 D. Here D is
    # in [0,1]. The probability of a covered center is at most h_3(1-D).
    p, r = H[3], H[4]

    def budget(demand):
        return 1 - H[2] * demand - p * (1 - demand)

    def slack(count, demand, cost):
        # On the event B that the center is free and all selected leaves are
        # covered, the sum over those leaves of inverse discounts is >= cost.
        # The expected sum is <= count - demand by vertex capacities.
        return cost * budget(demand) - (count - demand)

    small_margins = []
    for count in range(1, 5):
        small_margins.extend(slack(count, demand, count / p) for demand in (ZERO, ONE))
    require(min(small_margins) >= 0, ("Hall bound for at most four leaves", small_margins))

    def large_margin(count, demand):
        # At most four selected leaves are covered by triples on B, and the
        # rest by four-edges. The cost is minimized at four triple leaves.
        return slack(count, demand, 4 / p + (count - 4) / r)

    large_margins = []
    for demand in (ZERO, ONE):
        base = large_margin(5, demand)
        slope = large_margin(6, demand) - base
        require(base >= 0 and slope >= 0, ("affine Hall bound", demand, base, slope))
        large_margins.append((str(base), str(slope)))
    print(f"T2(4) leaf extension: exact Hall bounds for q <= 4 and every q >= 5. "
          f"Large-q base and slope at D=0,1 are {large_margins}.")

    # With at most seven edges and both bigger sizes present, q >= 5 forces
    # exactly five spokes, one triple and one four-edge. B then requires the
    # four-edge, so P(B) <= h_4. Star components use disjoint vertex sets,
    # allowing their conditional spoke insertions to be combined.
    minimum = min(budget(demand) - r for demand in (ZERO, ONE))
    require(minimum == Fraction(1, 39), ("minimum eight edges", minimum))
    print("T3 minimality: any fixed larger-edge law extends on at most seven edges. "
          "The five-spoke Hall bound has slack at least 1/39.")


def check_size_reductions():
    # For the smallest size k, a support of independent tight-row columns
    # has some vertex incident to j in [1,k] such columns. At that vertex
    # their total mass A is in [0,1]. Averaging the stuck inequalities there
    # requires h_k/k < h_k (1-(k-1)/j) A + q(1-A), with q bounding larger
    # discounts. The affine right side cannot exceed h_k/k when q <= h_k/k.
    for size in range(2, 6):
        for degree in range(1, size + 1):
            coefficient = H[size] * (1 - Fraction(size - 1, degree))
            require(coefficient <= H[size] / size, ("size reduction", size, degree))
    require(max(H[4], H[5]) <= H[2] / 2, "remove size two when larger sizes are four and five")
    print("T2(1) reductions: 14 degree coefficients checked. "
          "A lone size is exact, and size two deletes in the presence of only sizes four and five.")


@cache
def positive_basic_solution(rows):
    """Solve the square system of tight incidence rows, with unit loads."""
    width = len(rows)
    matrix = [[Fraction((row >> column) & 1) for column in range(width)] + [ONE]
              for row in rows]
    for column in range(width):
        pivot = next((i for i in range(column, width) if matrix[i][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        scale = matrix[column][column]
        matrix[column] = [value / scale for value in matrix[column]]
        for i, row in enumerate(matrix):
            if i != column and row[column]:
                factor = row[column]
                matrix[i] = [left - factor * right for left, right in zip(row, matrix[column])]
    solution = tuple(row[-1] for row in matrix)
    if min(solution) <= 0:
        return None
    denominator = lcm(*(value.denominator for value in solution))
    return tuple(int(value * denominator) for value in solution), denominator


def check_small_vertices():
    # Singleton insertion follows from the fractional vertex capacity and
    # the union bound. Remaining matchings on five vertices contain at most
    # two edges. To realize y, pair up marginal mass along the disjointness
    # graph with a capacitated bipartite double cover. If its max flow is F,
    # averaging opposing arcs gives pair mass F/2 and leaves singletons for
    # the remaining edge mass. The required probability mass is sum(y)-F/2.
    # A cut indexed by source-side left set S has minimum capacity
    # sum(y)-y(S)+y(N(S)). Checking all S is thus exact and sufficient.
    universe_size = 5
    universe = tuple(mask for mask in range(1 << universe_size) if mask.bit_count() >= 2)
    discount_scale = lcm(*(h.denominator for h in H.values()))
    edge_factor = {edge: int(discount_scale * H[edge.bit_count()]) for edge in universe}
    counts = []
    for size in range(1, universe_size + 1):
        support_count = point_count = nontrivial = 0
        subset_indices = tuple(mask_subsets(size))
        for support in combinations(universe, size):
            support_count += 1
            rows = incidence_rows(support, universe_size)
            solutions = set()
            for basis in combinations(sorted(set(rows) - {0}), size):
                candidate = positive_basic_solution(basis)
                if candidate is not None:
                    solutions.add(candidate)
            for masses, denominator in solutions:
                if any(sum(masses[i] for i in subset_indices[row]) > denominator for row in rows):
                    continue
                point_count += 1
                scaled = tuple(mass * edge_factor[edge] for mass, edge in zip(masses, support))
                total = sum(scaled)
                unit = denominator * discount_scale
                if total <= unit:
                    continue
                nontrivial += 1
                neighbors = tuple(sum(1 << j for j, other in enumerate(support) if not edge & other)
                                  for edge in support)
                subset_mass = [sum(scaled[i] for i in indices) for indices in subset_indices]
                for mask, indices in enumerate(subset_indices):
                    neighborhood = 0
                    for i in indices:
                        neighborhood |= neighbors[i]
                    require(total + subset_mass[mask] - subset_mass[neighborhood] <= 2 * unit,
                            ("disjointness flow cut", support, masses, denominator, mask))
        counts.append((support_count, point_count, nontrivial))
    require(Fraction(198789, 200000) <= ONE and Fraction(39, 100) <= H[3],
            "rational profiles dominated by exact profile")
    # sqrt(87) <= 128/13 is equivalent to (16+sqrt(87))/84 <= 4/13.
    require(128 ** 2 >= 87 * 13 ** 2 and 84 * H[4] - 16 == Fraction(128, 13),
            "irrational profile dominated by exact profile")
    print(f"T1/T2 finite coverage: all rank-at-most-five hypergraphs on at most five vertices. "
          f"By support size (supports, feasible basic points, nontrivial flow tests) {counts}.")


def incidence_rows(support, vertex_count):
    return tuple(sum(1 << index for index, edge in enumerate(support) if edge & (1 << vertex))
                 for vertex in range(vertex_count))


def support_signature(support, vertex_count):
    """Canonical incidence matrix, up to vertex and edge permutations."""
    def edge_key(edge):
        return (edge.bit_count(), tuple(sorted((other.bit_count(), (edge & other).bit_count())
                                               for other in support if other != edge)))

    # These invariant keys order the edge blocks. Within each block, consider
    # every permutation. For any such edge order, sorting rows quotients out
    # all vertex permutations, including permutations of unused vertices.
    blocks = [tuple(group) for _, group in groupby(sorted(support, key=edge_key), key=edge_key)]
    return min(tuple(sorted(incidence_rows(tuple(edge for block in order for edge in block),
                                          vertex_count)))
               for order in product(*(permutations(block) for block in blocks)))


def matching_savings(support, scaled):
    """Maximize probability saved by using outcomes with at least two edges."""
    matchings = [
        subset for subset in mask_subsets(len(support))
        if len(subset) >= 2 and all(not (support[i] & support[j]) for i, j in combinations(subset, 2))
    ]
    if not matchings:
        return ZERO
    edge_count = len(support)
    variable_count = len(matchings)
    objective = [len(subset) - 1 for subset in matchings]
    # Packing LP: outcome variables are nonnegative and the marginal mass
    # used at each edge is bounded by scaled[e]. The initial basis consists
    # of slack variables. Bland's pivot rule also handles degenerate bases.
    matrix = [
        [Fraction(i in subset) for subset in matchings]
        + [Fraction(i == j) for j in range(edge_count)] + [Fraction(scaled[i])]
        for i in range(edge_count)
    ]
    matrix.append([Fraction(-cost) for cost in objective] + [ZERO] * (edge_count + 1))
    basis = list(range(variable_count, variable_count + edge_count))
    while True:
        column = next((j for j, reduced_cost in enumerate(matrix[-1][:-1]) if reduced_cost < 0), None)
        if column is None:
            break
        ratios = [(row[-1] / row[column], basis[i], i) for i, row in enumerate(matrix[:-1])
                  if row[column] > 0]
        require(bool(ratios), ("unbounded matching packing", support, scaled))
        _, _, row = min(ratios)
        pivot = matrix[row][column]
        matrix[row] = [value / pivot for value in matrix[row]]
        for i, values in enumerate(matrix):
            if i != row and values[column]:
                scale = values[column]
                matrix[i] = [value - scale * pivot_value
                             for value, pivot_value in zip(values, matrix[row])]
        basis[row] = column

    amounts = [ZERO] * variable_count
    for variable, row in zip(basis, matrix):
        if variable < variable_count:
            amounts[variable] = row[-1]
    require(min(amounts) >= 0, ("negative matching amount", support, amounts))
    for i in range(edge_count):
        used = sum((amount for subset, amount in zip(matchings, amounts) if i in subset), ZERO)
        require(used <= scaled[i], ("marginal capacity exceeded", support, i, used))
    return sum((cost * amount for cost, amount in zip(objective, amounts)), ZERO)


def burnside_counts(universe, vertex_count, max_edges):
    """Count the support orbits independently of canonical augmentation."""
    fixed_totals = [0] * (max_edges + 1)
    permutation_count = 0
    for permutation in permutations(range(vertex_count)):
        permutation_count += 1
        image = [0] * (1 << vertex_count)
        for mask in range(1, 1 << vertex_count):
            bit = mask & -mask
            image[mask] = image[mask ^ bit] | (1 << permutation[bit.bit_length() - 1])
        seen = set()
        fixed = [1] + [0] * max_edges
        for edge in universe:
            if edge in seen:
                continue
            cursor = edge
            length = 0
            while cursor not in seen:
                seen.add(cursor)
                length += 1
                cursor = image[cursor]
            # An invariant support contains either the entire edge cycle or
            # none of it. Multiply by 1 + z**length, truncating at max_edges.
            for size in range(max_edges, length - 1, -1):
                fixed[size] += fixed[size - length]
        for size, count in enumerate(fixed):
            fixed_totals[size] += count
    require(all(total % permutation_count == 0 for total in fixed_totals), "Burnside divisibility")
    return [total // permutation_count for total in fixed_totals[1:]]


def check_vertex_orbits(vertex_count, max_edges):
    universe = tuple(mask for mask in range(1 << vertex_count) if 2 <= mask.bit_count() <= 5)
    discount_scale = lcm(*(h.denominator for h in H.values()))
    edge_factor = {edge: int(discount_scale * H[edge.bit_count()]) for edge in universe}
    parents = ((),)
    counts = []
    bridge_points = 0
    for size in range(1, max_edges + 1):
        # Any support of this size is obtained by adding an edge to a
        # smaller support. Relabeling that smaller support to its chosen
        # representative leaves the extra edge in the same universe.
        children = {tuple(sorted((*parent, edge))) for parent in parents
                    for edge in universe if edge not in parent}
        representatives = {}
        for support in sorted(children):
            representatives.setdefault(support_signature(support, vertex_count), support)
        parents = tuple(representatives.values())
        basic_count = packing_count = 0
        subset_indices = tuple(mask_subsets(size))
        for support in representatives.values():
            rows = incidence_rows(support, vertex_count)
            bases = combinations(sorted(set(rows) - {0}), size)
            solutions = {positive_basic_solution(basis) for basis in bases} - {None}
            has_bridge = any(not (pair & four) and triple & pair and triple & four
                             for pair in support if pair.bit_count() == 2
                             for triple in support if triple.bit_count() == 3
                             for four in support if four.bit_count() == 4)
            for masses, denominator in solutions:
                if any(sum(masses[i] for i in subset_indices[row]) > denominator for row in rows):
                    continue
                basic_count += 1
                bridge_points += int(has_bridge)
                scaled = tuple(mass * edge_factor[edge] for mass, edge in zip(masses, support))
                total = sum(scaled)
                unit = denominator * discount_scale
                if total <= unit:
                    continue
                packing_count += 1
                savings = matching_savings(support, scaled)
                require(total - savings <= unit,
                        ("matching measure", vertex_count, support, masses, denominator, savings))
        counts.append((len(parents), basic_count, packing_count))
    expected_counts = burnside_counts(universe, vertex_count, max_edges)
    require([count[0] for count in counts] == expected_counts,
            ("support orbit counts", vertex_count, counts, expected_counts))
    # On six vertices a disjoint pair and four-edge partition the vertices.
    # Assigning them both mass one solves the tight-row system, so uniqueness
    # excludes a positive basic solution containing them and a third edge.
    require((bridge_points > 0) == (vertex_count > 6),
            ("coverage of feasible basic bridge supports", vertex_count, bridge_points))
    print(f"T1/T2 finite coverage on {vertex_count} vertices through {max_edges} positive edges: "
          f"(support orbits, feasible basic points, packing tests) {counts}. "
          f"Orbit totals agree with Burnside. Basic points with a bridge: {bridge_points}.")


def main():
    check_eight_edges()
    check_star_extension()
    check_size_reductions()
    check_small_vertices()
    check_vertex_orbits(6, 6)
    check_vertex_orbits(7, 4)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
