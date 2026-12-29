"""Independent checks from the statements in PROOF_NOTE.md."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import gcd, lcm


ZERO = Fraction(0)
ONE = Fraction(1)


def require(condition, message):
    if not condition:
        print(f"FAIL {message}")
        raise SystemExit(1)


def discount(size):
    return Fraction(size, size * size - size + 1)


def matching_masks(edges):
    for mask in range(1 << len(edges)):
        used = set()
        for index, edge in enumerate(edges):
            if mask & (1 << index):
                if used.intersection(edge):
                    break
                used.update(edge)
        else:
            yield mask


def check_law(edges, law, total, marginals):
    allowed = set(matching_masks(edges))
    require(all(mask in allowed and mass >= 0 for mask, mass in law.items()),
            "law contains an invalid outcome or negative mass")
    require(sum(law.values(), ZERO) == total, "law has incorrect total mass")
    for index, target in enumerate(marginals):
        actual = sum((mass for mask, mass in law.items() if mask & (1 << index)), ZERO)
        require(actual == target, f"edge {index} has mass {actual}, expected {target}")


def elimination_law(edges, targets, total):
    """Build a finite measure by reversing simplicial vertex elimination."""
    remaining = set(range(len(edges)))
    order = []
    while remaining:
        for index in sorted(remaining):
            neighbors = {j for j in remaining - {index} if edges[j] & edges[index]}
            if all(edges[a] & edges[b] for a, b in combinations(neighbors, 2)):
                order.append((index, sum(1 << j for j in neighbors)))
                remaining.remove(index)
                break
        else:
            require(False, "could not find a simplicial edge in the example")

    law = {0: total}
    for index, conflicts in reversed(order):
        needed = targets[index]
        for mask, mass in tuple(law.items()):
            if not mask & conflicts:
                transfer = min(needed, mass)
                law[mask] -= transfer
                law[mask | (1 << index)] = transfer
                needed -= transfer
        require(needed == 0, f"elimination could not place edge {index}")
    return law


def check_example():
    edges = tuple(frozenset((0, leaf)) for leaf in range(1, 6)) + (
        frozenset((1, 2, 3)), frozenset((4, 5, 9)), frozenset((9, 6, 7, 8)),
    )
    matchings = tuple(matching_masks(edges))
    maximum_u = Fraction(1, 5)
    upper_clique = 0b00100111
    fixed_law_masks = (0b01100000, 0b10000000, 0)
    spoke_mask = 0b00011111
    require(max((mask & upper_clique).bit_count() for mask in matchings) == 1,
            "the claimed upper-bound clique inequality fails")

    endpoints = []
    for u in (ZERO, maximum_u):
        x = (u,) * 5 + (ONE - u, ONE - u, u)
        for vertex in set().union(*edges):
            load = sum((mass for edge, mass in zip(edges, x) if vertex in edge), ZERO)
            require(load <= ONE, f"fractional vertex load {load} exceeds one at u={u}")
        require(min(x) >= ZERO, "fractional matching has a negative coordinate")
        y = tuple(discount(len(edge)) * mass for edge, mass in zip(edges, x))
        total = Fraction(3, 7) + Fraction(11, 7) * u
        clique_mass = sum((y[i] for i in range(len(edges)) if upper_clique & (1 << i)), ZERO)
        require(clique_mass == total, f"clique mass differs from the denominator at u={u}")
        law = elimination_law(edges, y, total)
        check_law(edges, law, total, y)

        fixed_law = dict(zip(fixed_law_masks, (y[5], y[7], ONE - y[5] - y[7])))
        check_law(edges, fixed_law, ONE, (ZERO,) * 5 + y[5:])
        availability = ZERO
        for outcome, probability in fixed_law.items():
            extensions = tuple(mask & spoke_mask for mask in matchings
                               if mask & ~spoke_mask == outcome)
            has_spoke = any(extensions)
            expected = {0} | ({1 << i for i in range(5)} if has_spoke else set())
            require(set(extensions) == expected, "fixed law does not have all-or-none availability")
            if has_spoke:
                availability += probability
        demand = sum(y[:5], ZERO)
        endpoints.append((availability, demand, total, sum(p > 0 for p in law.values())))

    # Vertex loads, edge targets, total measure and fixed-law probabilities are affine.
    # Interpolating the two finite measures certifies every u before normalization.
    total_at_maximum = endpoints[1][2]
    require(ONE / total_at_maximum == Fraction(35, 26), "wrong endpoint ratio")
    gap_at_zero = endpoints[0][0] - endpoints[0][1]
    gap_at_maximum = endpoints[1][0] - endpoints[1][1]
    slope = (gap_at_maximum - gap_at_zero) / maximum_u
    require(gap_at_zero > 0 and gap_at_maximum < 0 and slope < 0,
            "the fixed-law gap has no strict sign change")
    cutoff = -gap_at_zero / slope
    require(cutoff == Fraction(12, 61), "fixed-law cutoff is incorrect")
    # When availability covers demand, give each free outcome the same conditional
    # probability y_i/availability for spoke i. These two laws interpolate over
    # the entire extension range because the fixed law and targets are affine.
    for u in (ZERO, cutoff):
        pair = discount(2) * u
        triple = discount(3) * (ONE - u)
        quad = discount(4) * u
        fixed = {fixed_law_masks[0]: triple, fixed_law_masks[1]: quad, 0: ONE - triple - quad}
        extension = {fixed_law_masks[0]: triple}
        for outcome in (fixed_law_masks[1], 0):
            allocated = fixed[outcome] * pair / (ONE - triple)
            for i in range(5):
                extension[outcome | (1 << i)] = allocated
            extension[outcome] = fixed[outcome] - 5 * allocated
        check_law(edges, extension, ONE, (pair,) * 5 + (triple, triple, quad))
        for outcome, mass in fixed.items():
            actual = sum((p for mask, p in extension.items() if mask & ~spoke_mask == outcome), ZERO)
            require(actual == mass, f"extension changes the fixed law at u={u}")
    print(f"Example ratio PASS matchings={len(matchings)} clique_mass=(3+11*u)/7 "
          f"endpoint_law_sizes={endpoints[0][3]},{endpoints[1][3]} rho_at_1/5={ONE / total_at_maximum}")
    print(f"Fixed-law cutoff PASS gap={gap_at_zero}+({slope})*u cutoff={cutoff} "
          f"availability_at_1/5={endpoints[1][0]} demand_at_1/5={endpoints[1][1]}")


def check_star_bounds():
    """Check all subset capacities using affine endpoints and weighted leaf incidence.

    Let m be the number of selected leaves and t their spoke mass. The fixed
    larger-edge law covers the center with probability at most h3*(1-t).
    For m <= 4 the probability of covering all selected leaves is at most
    h3*(m-t)/m. A matching of larger edges covers a leaf at most once.

    For m >= 5 under the leaf hypothesis, a center-free outcome covering all
    selected leaves has at least m-4 leaves on 4-edges. Charge each covered leaf
    the reciprocal of its covering edge's discount. The expected charge is at
    most m-t, and each such outcome costs at least m/h4-4*(1/h4-1/h3).

    A subset of >= 5 spokes in a support of <= 7 edges with all three sizes
    leaves room for just one triple and one 4-edge. All-leaf coverage must use
    the 4-edge and has probability at most h4.

    The subset inequalities are the minimum-cut conditions in the network
    from spokes with demand h2*x_i to available outcomes with capacity p_M.
    A flow gives the conditional insertion law for one star. Different stars
    have disjoint vertices, so all star choices can be made on the same outcome.
    Singleton insertions can then split the mass where their vertex is free.
    """
    h2, h3, h4 = (discount(size) for size in (2, 3, 4))
    small_gaps = []
    for m, t in product(range(1, 5), (ZERO, ONE)):
        gap = ONE - h3 * (ONE - t) - h3 * (m - t) / m - h2 * t
        require(gap >= ZERO, f"subset with m={m}, t={t} fails its capacity bound")
        small_gaps.append(gap)

    # An affine function of m is nonnegative for all m >= 5 if both its
    # value at 5 and its slope are nonnegative.
    charge_slope = ONE / h4
    charge_offset = -4 * (ONE / h4 - ONE / h3)
    require(charge_slope >= ZERO and 5 * charge_slope + charge_offset > ZERO,
            "weighted incidence charge is not positive for m >= 5")
    weighted_bounds = []
    seven_edge_gaps = []
    for t in (ZERO, ONE):
        budget = ONE - h3 * (ONE - t) - h2 * t
        numerator_slope = budget * charge_slope - ONE
        numerator_offset = budget * charge_offset + t
        numerator_at_five = 5 * numerator_slope + numerator_offset
        require(numerator_slope >= ZERO and numerator_at_five >= ZERO,
                f"weighted incidence bound fails for endpoint t={t}")
        weighted_bounds.append((numerator_at_five, numerator_slope))
        gap = budget - h4
        require(gap >= ZERO, f"seven-edge bound fails for endpoint t={t}")
        seven_edge_gaps.append(gap)

    print(f"Star leaf condition PASS m<=4 minimum_slack={min(small_gaps)} "
          f"m>=5 numerator_value_at_5_and_slope={weighted_bounds[0]},{weighted_bounds[1]}")
    print(f"Minimum failing support PASS supports_with_at_most_7_edges "
          f"m>=5 minimum_slack={min(seven_edge_gaps)} eight_edge_witness_u=1/5")


def solve_columns(columns, rhs):
    """Solve a square binary system with integral right-hand side exactly."""
    dimension = len(rhs)
    rows = [[(column >> row) & 1 for column in columns] + [rhs[row]]
            for row in range(dimension)]
    for pivot in range(dimension):
        for candidate in range(pivot, dimension):
            if rows[candidate][pivot]:
                rows[pivot], rows[candidate] = rows[candidate], rows[pivot]
                break
        else:
            return None
        for row in range(pivot + 1, dimension):
            if rows[row][pivot]:
                coefficient = rows[row][pivot]
                pivot_coefficient = rows[pivot][pivot]
                for col in range(pivot, dimension + 1):
                    rows[row][col] = (rows[row][col] * pivot_coefficient
                                      - rows[pivot][col] * coefficient)
                divisor = gcd(*rows[row])
                if divisor > 1:
                    rows[row] = [entry // divisor for entry in rows[row]]

    result = [ZERO] * dimension
    for index in reversed(range(dimension)):
        residual = rows[index][-1] - sum(
            (result[col] * rows[index][col] for col in range(index + 1, dimension)), ZERO)
        result[index] = residual / rows[index][index]
    return result


def solve_tight_rows(columns):
    point = solve_columns(columns, (1,) * len(columns))
    if point is None or any(x <= ZERO for x in point):
        return None
    return point


@cache
def feasible_by_bases(outcomes, marginal):
    """Check the matching marginal equations by enumerating possible bases."""
    # Append the total-mass row as the low bit of each matching column.
    columns = tuple((mask << 1) | 1 for mask in outcomes)
    scale = lcm(*(value.denominator for value in marginal))
    rhs = (scale,) + tuple(int(value * scale) for value in marginal)
    for basis in combinations(columns, len(rhs)):
        solution = solve_columns(basis, rhs)
        if solution is not None and min(solution) >= ZERO:
            return True
    return False


def feasible_on_five(edges, marginal):
    """Exact feasibility via fractional pairing over disjoint edge pairs.

    With at most five vertices, a matching of edges of size >= 2 has size at
    most two. Pairing mass reduces the mass needed for singleton outcomes.
    The maximum fractional pairing equals half the maximum flow on the
    bipartite double cover, by sending each undirected pairing in both
    directions and averaging a directed solution with its transpose.
    """
    total = sum(marginal, ZERO)
    if total <= ONE:
        return True
    n = len(edges)
    source, sink = 2 * n, 2 * n + 1
    residual = [[ZERO] * (2 * n + 2) for _ in range(2 * n + 2)]
    for i, target in enumerate(marginal):
        residual[source][i] = residual[n + i][sink] = target
        for j, edge in enumerate(edges):
            if not edges[i] & edge:
                residual[i][n + j] = total
    flow = ZERO
    while flow < 2 * (total - ONE):
        queue = [source]
        parent = {source: -1}
        for vertex in queue:
            for neighbor, cap in enumerate(residual[vertex]):
                if cap > ZERO and neighbor not in parent:
                    parent[neighbor] = vertex
                    queue.append(neighbor)
            if sink in parent:
                break
        if sink not in parent:
            return False
        path = []
        vertex = sink
        while vertex != source:
            path.append((parent[vertex], vertex))
            vertex = parent[vertex]
        increment = min(residual[a][b] for a, b in path)
        for a, b in path:
            residual[a][b] -= increment
            residual[b][a] += increment
        flow += increment
    return True


def check_five_vertices():
    """Enumerate basic points on up to five vertices, up to tight-row relabeling.

    Every positive extreme point on m edges has m independent tight vertex
    rows. Relabel those vertices to the first m, solve their tight equations,
    then test every edge extension and the remaining vertex constraints.
    Convex combination extends the resulting check to all fractional points.
    Singletons can be restored after a law for the other edges by splitting
    each vertex's free outcomes to the required singleton probability.
    """
    vertices = 5
    edges = tuple(edge for edge in range(1 << vertices) if 2 <= edge.bit_count() <= 4)
    checked = Counter()
    systems = 0
    for size in range(1, vertices + 1):
        tight_mask = (1 << size) - 1
        extensions = {}
        for edge in edges:
            projected = edge & tight_mask
            if projected:
                extensions.setdefault(projected, []).append(edge)
        for columns in combinations(sorted(extensions), size):
            systems += 1
            point = solve_tight_rows(columns)
            if point is None:
                continue
            for support in product(*(extensions[column] for column in columns)):
                if any(sum((x for edge, x in zip(support, point) if edge & (1 << v)), ZERO) > ONE
                       for v in range(size, vertices)):
                    continue
                checked[size] += 1
                y = tuple(x * discount(edge.bit_count()) for edge, x in zip(support, point))
                require(feasible_on_five(support, y),
                        f"exact marginal counterexample on five vertices, edges={support}, x={point}")
    require(sum(checked.values(), 0) > 0, "enumeration checked no positive basic points")

    h = tuple(discount(size) for size in range(1, 5))
    tau = Fraction(198789, 200000)
    require(ZERO < tau <= ONE and Fraction(39, 100) <= h[2],
            "a rational profile is not dominated by the exact profile")
    radical_limit = 84 * h[3] - 16
    require(radical_limit >= ZERO and radical_limit ** 2 >= 87,
            "the square-root profile is not dominated by the exact profile")
    # Independent thinning preserves the matching property and realizes each
    # coordinatewise smaller nonnegative profile.
    print(f"Five-vertex range PASS systems={systems} positive_basic_representations={sum(checked.values(), 0)} "
          f"by_support_size={tuple(checked[size] for size in range(1, vertices + 1))} "
          "matching_flow=feasible all_three_profiles_dominated=yes")


def support_extensions(columns, allowed_rows, next_vertex, start=0):
    """Add the remaining incidence rows as a multiset, omitting isolated vertices."""
    sizes = tuple(edge.bit_count() for edge in columns)
    if min(sizes) >= 2:
        yield columns
    for index in range(start, len(allowed_rows)):
        incident_edges = allowed_rows[index]
        if all(sizes[i] < 4 for i in incident_edges):
            extension = list(columns)
            for i in incident_edges:
                extension[i] |= 1 << next_vertex
            yield from support_extensions(extension, allowed_rows, next_vertex + 1, index)


def check_small_supports(max_edges):
    """Enumerate all tight-row bases and compatible rank-four extensions."""
    checked = Counter()
    systems = 0
    for size in range(1, max_edges + 1):
        possible_rows = range(1, 1 << size)
        for rows in combinations(possible_rows, size):
            systems += 1
            columns = tuple(sum(1 << j for j, row in enumerate(rows) if row & (1 << i))
                            for i in range(size))
            point = solve_tight_rows(columns)
            if point is None:
                continue
            allowed_rows = []
            for row in possible_rows:
                positions = tuple(i for i in range(size) if row & (1 << i))
                if sum((point[i] for i in positions), ZERO) <= ONE:
                    allowed_rows.append(positions)
            for support in support_extensions(columns, allowed_rows, size):
                checked[size] += 1
                y = tuple(x * discount(edge.bit_count()) for edge, x in zip(support, point))
                edges = tuple(frozenset(i for i in range(edge.bit_length()) if edge & (1 << i))
                              for edge in support)
                outcomes = tuple(matching_masks(edges))
                require(feasible_by_bases(outcomes, y),
                        f"exact marginal counterexample with at most {max_edges} edges, edges={support}, x={point}")
    require(all(checked[size] > 0 for size in range(1, max_edges + 1)), "an edge count has no basic points")
    print(f"Small-support range PASS max_edges={max_edges} systems={systems} "
          f"positive_basic_representations={sum(checked.values(), 0)} "
          f"by_support_size={tuple(checked[size] for size in range(1, max_edges + 1))} "
          f"distinct_basis_problems={feasible_by_bases.cache_info().currsize}")


def check_separated_sizes():
    """Certify the local deletion argument for separated sizes in rank five.

    At a basic point choose independent tight rows for the minimum-size
    columns. Their total incidence is at most k times their number, so one
    such row sees 1 <= j <= k size-k edges. For each of those edges, count
    intersecting neighbors first at this row and then at its other vertices.
    If all larger discounts are <= h_k/k, the average neighborhood load is
    at most h_k*A + (h_k/k)*(1-A) + (k-1)*h_k*(1-A/j), where A is the
    size-k load at the row. The constant is one and the coefficient of A
    is nonpositive for j <= k. A singleton is always deletable.
    """
    applicable = []
    for k in range(2, 6):
        h = discount(k)
        require(h / k + (k - 1) * h == ONE, f"incorrect local constant at size {k}")
        for j in range(1, k + 1):
            require(h - h / k - (k - 1) * h / j <= ZERO,
                    f"positive local load coefficient at k={k}, j={j}")
        applicable.extend((k, size) for size in range(k + 1, 6) if discount(size) <= h / k)
    require(applicable == [(2, 4), (2, 5)], f"unexpected separated two-size coverage {applicable}")
    print(f"Separated sizes PASS uniform_sizes=1,2,3,4,5 covered_two_size_pairs={applicable} "
          "size_two_deletable_if_only_larger_sizes_4_or_5=yes")


def main():
    check_example()
    check_star_bounds()
    check_separated_sizes()
    check_five_vertices()
    check_small_supports(5)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
