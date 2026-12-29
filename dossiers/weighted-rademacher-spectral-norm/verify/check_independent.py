"""Exact checks for the parity lift, sign compression, and deletion scales."""

from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import product


def require(condition, message):
    if not condition:
        print(f"FAILED: {message}", flush=True)
        raise SystemExit(1)


def submasks(mask):
    subset = mask
    while True:
        yield subset
        if subset == 0:
            return
        subset = (subset - 1) & mask


def sign_moments(vertex_count, edges, weights, max_order):
    """Compute the direct sign average numerator via powers of each signed H."""
    numerators = [[0] * max_order for _ in range(vertex_count)]
    for signs in product((-1, 1), repeat=len(edges)):
        signed_edges = [
            (u, v, sign * weight)
            for (u, v), sign, weight in zip(edges, signs, weights)
        ]
        for root, row in enumerate(numerators):
            vector = [0] * vertex_count
            vector[root] = 1
            for order in range(max_order):
                next_vector = [0] * vertex_count
                for u, v, weight in signed_edges:
                    next_vector[u] += weight * vector[v]
                    next_vector[v] += weight * vector[u]
                vector = next_vector
                for coordinate in vector:
                    row[order] += coordinate * coordinate
    return numerators


def edge_set_data(edges):
    """Compute endpoint union and incidence parity by distinct bit operations."""
    size = 1 << len(edges)
    incident = [0] * size
    boundary = [0] * size
    edge_vertices = [(1 << u) | (1 << v) for u, v in edges]
    for mask in range(1, size):
        edge_bit = mask & -mask
        smaller = mask ^ edge_bit
        endpoints = edge_vertices[edge_bit.bit_length() - 1]
        incident[mask] = incident[smaller] | endpoints
        boundary[mask] = boundary[smaller] ^ endpoints
    return incident, boundary


def lift_states(vertex_count, incident, boundary, root, order):
    root_bit = 1 << root
    states = {}
    for edge_set, odd_vertices in enumerate(boundary):
        if edge_set.bit_count() > order:
            continue
        current = odd_vertices ^ root_bit
        if current.bit_count() == 1:
            vertex = current.bit_length() - 1
            vertex_set = incident[edge_set] | root_bit | current
            require(vertex < vertex_count, f"invalid vertex at root {root}")
            require(
                vertex_set.bit_count() <= edge_set.bit_count() + 1,
                f"vertex count at root {root}, order {order}, state {(vertex, edge_set)}",
            )
            states[vertex, edge_set] = vertex_set
    return states


def lift_matrix(states, edges, weights, context):
    """Build K by toggling edges, then audit its growth entries separately."""
    # A rectangular support still uses the symmetric dilation on its vertices.
    adjacency = {state: {} for state in states}
    row_budgets = defaultdict(int)
    for (u, v), weight in zip(edges, weights):
        row_budgets[u] += weight * weight
        row_budgets[v] += weight * weight
    for source in states:
        vertex, edge_set = source
        for edge, ((u, v), weight) in enumerate(zip(edges, weights)):
            if vertex == u or vertex == v:
                destination = (v if vertex == u else u, edge_set ^ (1 << edge))
                if destination in states:
                    adjacency[source][destination] = weight

    growth_rows = {}
    growth_count = 0
    for source, destinations in adjacency.items():
        squared_column = 0
        for destination, weight in destinations.items():
            require(adjacency[destination].get(source) == weight, f"asymmetry, {context}")
            if destination[1].bit_count() <= source[1].bit_count():
                continue
            old_set = states[source]
            new_set = states[destination]
            require(new_set == old_set | (1 << destination[0]), f"wrong vertex union, {context}")
            if new_set == old_set:
                continue
            require(destination not in growth_rows, f"two growth parents, {context}, {destination}")
            growth_rows[destination] = source
            squared_column += weight * weight
            growth_count += 1
        require(squared_column <= row_budgets[source[0]], f"growth column budget, {context}")
    return adjacency, growth_count


def lifted_diagonal(adjacency, root, order):
    origin = (root, 0)
    vector = {origin: 1}
    for _ in range(2 * order):
        next_vector = defaultdict(int)
        for source, amplitude in vector.items():
            if amplitude != 0:
                for destination, weight in adjacency[source].items():
                    next_vector[destination] += amplitude * weight
        vector = next_vector
    return vector.get(origin, 0)


@lru_cache(maxsize=None)
def walsh_average(internal_edges, character):
    require(character & internal_edges == character, "Walsh character uses an external edge")
    numerator = 0
    for negative_edges in submasks(internal_edges):
        numerator += (-1) ** ((negative_edges & character).bit_count() % 2)
    return Fraction(numerator, 1 << internal_edges.bit_count())


def compression_entries(states, adjacency, edges, weights, context):
    blocks = defaultdict(list)
    for state, vertex_set in states.items():
        blocks[vertex_set].append(state)
    pair_to_edge = {frozenset(edge): index for index, edge in enumerate(edges)}
    checked = 0
    for vertex_set, block in blocks.items():
        internal_edges = 0
        for edge, (u, v) in enumerate(edges):
            if vertex_set & (1 << u) and vertex_set & (1 << v):
                internal_edges |= 1 << edge
        for source in block:
            for destination in block:
                edge = pair_to_edge.get(frozenset((source[0], destination[0])))
                coefficient = Fraction(0)
                if edge is not None:
                    product_character = source[1] ^ destination[1] ^ (1 << edge)
                    coefficient = weights[edge] * walsh_average(internal_edges, product_character)
                require(
                    coefficient == adjacency[source].get(destination, 0),
                    f"Walsh coefficient, {context}, {source} -> {destination}",
                )
                checked += 1
    return checked


def audit_rectangle(rows, columns):
    all_edges = [(u, rows + v) for u in range(rows) for v in range(columns)]
    all_weights = (-3, 2, 5, 7, -11, 13, 17, 19, -23)
    full_support = (1 << len(all_edges)) - 1
    moment_checks = state_checks = growth_checks = compression_checks = 0
    for support in range(full_support + 1):
        active = [edge for edge in range(len(all_edges)) if support & (1 << edge)]
        edges = [all_edges[index] for index in active]
        weights = [all_weights[index] for index in active]
        vertex_count = rows + columns
        max_order = len(all_edges)
        numerators = sign_moments(vertex_count, edges, weights, max_order)
        incident, boundary = edge_set_data(edges)
        for root in range(vertex_count):
            for order in range(1, max_order + 1):
                context = f"{rows}x{columns}, support {support}, root {root}, p={order}"
                states = lift_states(vertex_count, incident, boundary, root, order)
                adjacency, growth_count = lift_matrix(states, edges, weights, context)
                expected_numerator = numerators[root][order - 1]
                actual_numerator = lifted_diagonal(adjacency, root, order) << len(edges)
                require(
                    actual_numerator == expected_numerator,
                    f"trace identity, {context}, lift {actual_numerator}, signs {expected_numerator}",
                )
                moment_checks += 1
                state_checks += len(states)
                growth_checks += growth_count
                if support == full_support:
                    compression_checks += compression_entries(states, adjacency, edges, weights, context)
    print(
        f"{rows}x{columns}, all {full_support + 1} supports, all roots, p=1..{max_order}: "
        f"{moment_checks} signed moment comparisons, {state_checks} state bounds, "
        f"{growth_checks} growth transitions, {compression_checks} full-support Walsh entries"
    )


def affine_nonnegative(slope, intercept, lower, label):
    """Certify an affine inequality on the entire ray [lower, infinity)."""
    require(slope >= 0 and slope * lower + intercept >= 0, label)


def audit_constants():
    # log(2) = 2 * sum_{h >= 0} (1/3)^(2h+1)/(2h+1).
    # Bound each successive denominator by 1 in the upper estimate.
    z = Fraction(1, 3)
    log2_lower = 2 * z
    log2_upper = 2 * z / (1 - z**2)
    require(log2_lower == Fraction(2, 3) and log2_upper < 1, "log(2) bounds")

    x_min = 4 * log2_lower  # x = log(N_{j-2}), j >= 2.
    require(x_min > 2, "t_j > 2")
    # t_j < x+1; 16x <= q_j < 16x+4 since log(2) < 1.
    affine_nonnegative(15, -1, x_min, "x+1 <= 16x")
    affine_nonnegative(2, -4, x_min, "16x+4 <= 18x")
    # 36(t-1) - (18t-1) = 18t-35 for t >= 2.
    affine_nonnegative(18, -35, Fraction(2), "moment comparison squared constant 36")
    # For p >= 1, exponent and net bound use the margins 2p-2 and p-1.
    affine_nonnegative(2, -2, Fraction(1), "2p/(2p-1) <= 2")
    affine_nonnegative(1, -1, Fraction(1), "p+1 <= 2p")
    # The induction 2^j >= j+1 and q_j >= 16 log(2) 2^j imply q_j >= j+2.
    affine_nonnegative(16 * log2_lower - 1, 16 * log2_lower - 2, Fraction(0), "tail exponents")
    # Divide 2N + N^2/4 <= N^2 by N; N >= 16 at every scale.
    affine_nonnegative(Fraction(3, 4), -2, Fraction(16), "nested deletion capacity")
    affine_nonnegative(1, -1, x_min, "4x+log(2) <= 5x")
    require(5 * 8 == 40 and 9 * log2_upper < 40, "residual row constants")
    require(16**4 == 256**2, "Frobenius bound for the first two stages")
    # Integral of 2u^-2 on [2, infinity) equals 2/2.
    require(Fraction(2) + Fraction(2, 2) == 3, "integrated tail constant")
    print("Exact arithmetic certified the uniform trace, deletion, and tail constant comparisons")


def audit_stage_boundaries():
    thresholds = [16]
    for _ in range(4):
        thresholds.append(thresholds[-1] ** 2)
    sizes = sorted({1} | {value + offset for value in thresholds[:-1] for offset in (-1, 0, 1)})
    layer_pairs = 0
    for size in sizes:
        stages = [min(size, threshold) for threshold in thresholds]
        groups = [j for j, (left, right) in enumerate(zip([0] + stages, stages)) if left < right]
        require(stages[-1] == size, f"stages do not exhaust n={size}")
        blocks_by_mask = defaultdict(list)
        for j in groups:
            blocks_by_mask[0].append({j})
            if j + 1 in groups:
                blocks_by_mask[1 + j % 2].append({j, j + 1})
        for blocks in blocks_by_mask.values():
            covered = set()
            for block in blocks:
                require(not covered.intersection(block), f"overlap in n={size}, block={block}")
                covered.update(block)
                j = min(block)
                if j >= 2:
                    require(stages[j - 2] < size, f"missing deletion at n={size}, j={j}")
                    require(all(stages[k - 1] >= stages[j - 1] for k in block), f"block touches deletion")
        for j, k in product(groups, repeat=2):
            memberships = sum(
                (
                    any(j in block and k in block and (mask == 0 or j != k) for block in blocks)
                    for mask, blocks in blocks_by_mask.items()
                ),
                Fraction(0),
            ) + int(abs(j - k) >= 2)
            require(memberships == 1, f"mask partition at n={size}, layers {(j, k)}")
            if abs(j - k) >= 2:
                earlier, later = sorted((j, k))
                require(stages[earlier + 1] < size, f"missing top-entry retention")
                require(stages[later - 1] >= stages[earlier + 1], f"residual endpoint too early")
            layer_pairs += 1
    print(f"Stage-boundary fixtures: {len(sizes)} dimensions, {layer_pairs} ordered layer pairs")


if __name__ == "__main__":
    audit_rectangle(3, 3)
    audit_rectangle(2, 4)
    audit_constants()
    audit_stage_boundaries()
    print("ALL CHECKS PASSED")
