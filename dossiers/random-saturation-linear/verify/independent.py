from collections import Counter
from fractions import Fraction
from itertools import combinations, product
from math import comb


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def graph(order, edges=()):
    neighbors = [set() for _ in range(order)]
    for left, right in edges:
        neighbors[left].add(right)
        neighbors[right].add(left)
    return neighbors


def has_copy(target, host):
    def extend(placed, used):
        if len(placed) == len(target):
            return True
        choices = []
        for vertex in range(len(target)):
            if vertex in placed:
                continue
            candidates = {
                point for point in range(len(host)) if len(host[point]) >= len(target[vertex])
            } - used
            for neighbor in target[vertex] & placed.keys():
                candidates &= host[placed[neighbor]]
            choices.append((len(candidates), vertex, candidates))
        _, vertex, candidates = min(choices)
        for point in sorted(candidates):
            if extend(placed | {vertex: point}, used | {point}):
                return True
        return False

    return extend({}, set())


def match_rows(rows, free):
    if not rows:
        return True
    options = rows[0] & free
    while options:
        bit = options & -options
        if match_rows(rows[1:], free ^ bit):
            return True
        options ^= bit
    return False


def check_packing():
    total = 0
    for size in range(1, 5):
        full = (1 << size) - 1
        small = [mask for mask in range(1, full + 1) if mask.bit_count() <= (size + 1) // 2]
        rows_in = [[i for i in range(size) if mask >> i & 1] for mask in small]
        failures_by_edges = Counter()
        for rows in product(range(full + 1), repeat=size):
            total += 1
            if match_rows(rows, full):
                continue
            failures_by_edges[sum(row.bit_count() for row in rows)] += 1
            left_witness = any(
                sum(any(rows[i] >> j & 1 for i in subset) for j in range(size)) < len(subset)
                for subset in rows_in
            )
            right_witness = any(sum(bool(row & subset) for row in rows) < subset.bit_count() for subset in small)
            require(left_witness or right_witness, ("small Hall witness", size, rows))
        for q in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
            actual = sum(
                (count * q**edges * (1 - q)**(size * size - edges)
                 for edges, count in failures_by_edges.items()),
                Fraction(0),
            )
            bound = 2 * sum(
                (comb(size, h) * comb(size, h - 1) * (1 - q)**(h * (size - h + 1))
                 for h in range(1, (size + 1) // 2 + 1)),
                Fraction(0),
            )
            require(actual <= bound, ("Hall failure bound", size, q, actual, bound))
    print(f"PACKING {total} balanced bipartite graphs, 12 exact rational probability comparisons")


def connected_vertices(neighbors, start, ignored_edge=frozenset()):
    reached = {start}
    pending = [start]
    while pending:
        vertex = pending.pop()
        for other in neighbors[vertex] - reached:
            if {vertex, other} != ignored_edge:
                reached.add(other)
                pending.append(other)
    return reached


def connected_graphs(max_order):
    for order in range(2, max_order + 1):
        pairs = list(combinations(range(order), 2))
        for mask in range(1 << len(pairs)):
            edges = [pair for index, pair in enumerate(pairs) if mask >> index & 1]
            neighbors = graph(order, edges)
            if len(connected_vertices(neighbors, 0)) == order:
                yield order, edges, neighbors


def check_bridge():
    count = 0
    for order, edges, target in connected_graphs(5):
        for left, right in edges:
            left_side = connected_vertices(target, left, frozenset((left, right)))
            if right in left_side:
                continue
            size = max(len(left_side), order - len(left_side))
            base = [*combinations(range(size), 2), *combinations(range(size, 2 * size), 2)]
            require(not has_copy(target, graph(2 * size, base)), ("bridge base", order, edges))
            require(has_copy(target, graph(2 * size, [*base, (0, size)])), ("bridge addition", order, edges))
            count += 1
    require(count > 0, "empty bridge enumeration")
    print(f"THEOREM 1 {count} labelled bridge cases verified by injective subgraph search")


def covers(vertices, edges):
    for size in range(len(vertices) + 1):
        for subset in combinations(sorted(vertices), size):
            chosen = set(subset)
            if all(left in chosen or right in chosen for left, right in edges):
                yield chosen


def block_edges(offset, cover_size, leaf_count):
    core = range(offset, offset + cover_size)
    leaves = range(offset + cover_size, offset + cover_size + leaf_count)
    return [*combinations(core, 2), *product(core, leaves)]


def check_star_cut():
    bridgeless_edges = [
        (0, 1), (0, 2), (1, 2), (0, 3), (0, 4),
        (3, 5), (3, 6), (4, 5), (4, 6), (5, 6),
    ]
    bridgeless = graph(7, bridgeless_edges)
    for left, right in bridgeless_edges:
        require(len(connected_vertices(bridgeless, left, frozenset((left, right)))) == 7,
                ("bridge in seven-vertex example", left, right))
    examples = [*connected_graphs(5), (7, bridgeless_edges, bridgeless)]
    count = 0
    bridgeless_count = 0
    for order, edges, target in examples:
        vertices = set(range(order))
        cover_size = len(next(covers(vertices, edges))) - 1
        if order == 7:
            require(cover_size == 3, ("seven-vertex cover number", cover_size + 1))
        if cover_size < 1:
            continue
        block_order = cover_size + order
        base = block_edges(0, cover_size, order) + block_edges(block_order, cover_size, order)
        tested_base = False
        for mask in range(1, (1 << order) - 1):
            side_a = {vertex for vertex in vertices if mask >> vertex & 1}
            side_b = vertices - side_a
            internal_a = [edge for edge in edges if set(edge) <= side_a]
            internal_b = [edge for edge in edges if set(edge) <= side_b]
            crossing = edges_between(side_a, side_b, target)
            if len({left for left, _ in crossing}) != 1:
                continue
            root = crossing[0][0]
            targets = {right for _, right in crossing}
            covers_a = [subset for subset in covers(side_a, internal_a) if len(subset) <= cover_size]
            if not any(root in subset for subset in covers_a) or not any(root not in subset for subset in covers_a):
                continue
            if not any(len(subset) <= cover_size and subset.isdisjoint(targets)
                       for subset in covers(side_b, internal_b)):
                continue
            context = (order, edges, sorted(side_a), root)
            if not tested_base:
                require(not has_copy(target, graph(2 * block_order, base)), ("star cut base", context))
                leaf_star = [(cover_size, leaf) for leaf in range(cover_size + 1, cover_size + order + 1)]
                star_host = block_edges(0, cover_size, order + 1) + leaf_star
                require(has_copy(target, graph(block_order + 1, star_host)), ("leaf star", context))
                tested_base = True
            for outside_vertex in (0, cover_size):
                first_leaf = block_order + cover_size
                spokes = [(outside_vertex, leaf) for leaf in range(first_leaf, first_leaf + len(targets))]
                require(has_copy(target, graph(2 * block_order, base + spokes)), ("cross-block star", context, outside_vertex))
            count += 1
            bridgeless_count += order == 7
    require(count > 0 and bridgeless_count > 0, "empty star-cut enumeration")
    print(f"THEOREM 2 {count} admissible cuts with both root locations and leaf-star checks, including {bridgeless_count} on the seven-vertex example")


def edges_between(left_side, right_side, neighbors):
    return [(left, right) for left in sorted(left_side) for right in sorted(neighbors[left] & right_side)]


def choose_two(value):
    return value * (value - 1) // 2


def residue_cost(size, residue):
    return residue * (size - residue)


def check_quadratic_identity(dimensions, difference, name):
    # A polynomial of degree at most two in each variable is fixed by this grid.
    for point in product(range(3), repeat=dimensions):
        require(difference(*point) == 0, (name, point, difference(*point)))


def check_barbell():
    def no_carry(x, y, remainder):
        t = x + y + remainder
        g = lambda z: residue_cost(t, z)
        return g(x) + g(y) - g(x + y) - 2 * x * y

    def carry(left_gap, right_gap, excess):
        t = left_gap + right_gap + excess
        x, y = t - left_gap, t - right_gap
        g = lambda z: residue_cost(t, z)
        return g(x) + g(y) - g(excess) - 2 * left_gap * right_gap

    check_quadratic_identity(3, no_carry, "residue without carry")
    check_quadratic_identity(3, carry, "residue with carry")
    check_quadratic_identity(
        2, lambda t, b: 2 * (choose_two(t) - choose_two(t - b)) - (t - 1) * b - residue_cost(t, b),
        "new clique edges",
    )
    check_quadratic_identity(
        2, lambda t, r: 2 * (2 * choose_two(t) - choose_two(t - r)) - (t - 1) * (t + r) - residue_cost(t, r),
        "reserve edge count",
    )
    states = 0
    for t in range(3, 65):
        costs = [0]
        for order in range(1, 3 * t + 1):
            costs.append(min(costs[order - b] + choose_two(t) - choose_two(t - b)
                             for b in range(1, min(order, t) + 1)))
            require(2 * costs[order] == (t - 1) * order + residue_cost(t, order % t), ("clique dynamic program", t, order))
            states += 1
    print(f"THEOREM 3 four quadratic identities on determining grids, {states} exact clique-cost states")


CENTER = ("center", 0, 0)
ANCHOR = ("anchor", 0, 0)
DESIGNATED = (("designated", 0, 0), ("designated", 0, 1))
LATE_ANCHOR = ("L", 0, 0)
ORDINARY = (("ordinary", 0, 0), ("ordinary", 0, 1))


def anchor(early):
    return ANCHOR if early else LATE_ANCHOR


def roles(early, positive_types):
    if early:
        return [CENTER, ANCHOR, *DESIGNATED, *ORDINARY]
    return [CENTER, *ORDINARY, *product(("L", "R"), (0, *positive_types), range(2))]


def guaranteed_edge(first, second, early):
    group, left = first
    other_group, right = second
    if group != other_group:
        if group > other_group:
            return guaranteed_edge(second, first, early)
        return left == CENTER and (
            (early[other_group] and right == ANCHOR)
            or (not early[other_group] and right[0] in ("L", "R") and right[1] == group)
        )
    root = anchor(early[group])
    if early[group]:
        clique = {CENTER, root, *DESIGNATED}
        return (left in clique and right in clique) or (
            (left in (CENTER, root) and right[0] == "ordinary")
            or (right in (CENTER, root) and left[0] == "ordinary")
        )
    return left == CENTER or right == CENTER or (
        (left == root and right[0] == "ordinary") or (right == root and left[0] == "ordinary")
    )


def allowed_auxiliary_pair(first, second):
    return {first[0], second[0]} == {"L", "R"} and (first[1] != second[1] or first[1] == 0)


def possible_edge(first, second, early):
    if guaranteed_edge(first, second, early):
        return True
    group, left = first
    other_group, right = second
    if group != other_group or early[group]:
        return False
    return allowed_auxiliary_pair(left, right) or (
        (left[0] == "ordinary" and right[0] == "L" and right[1] > 0)
        or (right[0] == "ordinary" and left[0] == "L" and left[1] > 0)
    )


def triangles(neighbors):
    for first in range(len(neighbors)):
        for second in sorted(point for point in neighbors[first] if point > first):
            for third in sorted(point for point in neighbors[first] & neighbors[second] if point > second):
                yield frozenset((first, second, third))


def copy_of_m(neighbors, added=None):
    triples = list(triangles(neighbors))
    for left, right in combinations(triples, 2):
        if not left.isdisjoint(right):
            continue
        if added is not None and not set(added) <= left | right:
            continue
        for first, second in combinations(edges_between(left, right, neighbors), 2):
            if first[0] == second[0] or first[1] == second[1]:
                continue
            if added is None or set(added) <= left or set(added) <= right or tuple(added) in (
                first, first[::-1], second, second[::-1]
            ):
                return left, right, first, second
    return None


def check_m_absence():
    total_triangles = 0
    for early_prefix in range(4):
        early = {group: group <= early_prefix for group in range(1, 4)}
        points = [(group, role) for group in early
                  for role in roles(early[group], (*range(1, group), 4, 5))]
        edges = [(i, j) for i, j in combinations(range(len(points)), 2)
                 if possible_edge(points[i], points[j], early)]
        host = graph(len(points), edges)
        for triangle in triangles(host):
            total_triangles += 1
            groups = {points[index][0] for index in triangle}
            require(len(groups) == 1, ("cross-group triangle", early, [points[i] for i in triangle]))
            group = next(iter(groups))
            if not early[group]:
                require((group, CENTER) in {points[index] for index in triangle}, ("late triangle without center", early, triangle))
        require(copy_of_m(host) is None, ("M in maximal representative graph", early))
    print(f"THEOREM 4 FREEDOM four maximal group patterns, {total_triangles} triangles, zero copies of M")


def is_ordinary(role):
    return role[0] == "ordinary"


def is_designated(role):
    return role[0] == "designated"


def needs_closure(first, second, early):
    left_group, left = first
    right_group, right = second
    if is_ordinary(left) and is_ordinary(right):
        return True
    if left_group == right_group:
        return False
    return (
        (early[left_group] and is_ordinary(left))
        or (early[right_group] and is_ordinary(right))
        or (is_designated(left) and (is_ordinary(right) or is_designated(right)))
        or (is_designated(right) and (is_ordinary(left) or is_designated(left)))
    )


def within_budget(first, second, early):
    group, left = first
    other_group, right = second
    if not is_ordinary(left) and not is_ordinary(right):
        return True
    if group == other_group and (is_designated(left) or is_designated(right)):
        return True
    return ((is_ordinary(left) and not early[group] and not is_ordinary(right))
            or (is_ordinary(right) and not early[other_group] and not is_ordinary(left)))


def sparse_witness(first, second, early):
    points = {first, second}
    promised_edges = set()
    for group, is_early in early.items():
        points.update({(group, CENTER), (group, anchor(is_early))})
        if is_early:
            points.update((group, role) for role in DESIGNATED)

    def fresh_auxiliary(group, side, kind):
        for slot in range(2):
            candidate = (group, (side, kind, slot))
            if candidate not in points:
                points.add(candidate)
                return candidate
        require(False, ("fresh auxiliary requires more than two available vertices", group, side, kind))

    def fresh_neighbor(source, side, kind):
        target = fresh_auxiliary(source[0], side, kind)
        require(allowed_auxiliary_pair(source[1], target[1]), ("forbidden auxiliary pair", source, target))
        promised_edges.add(frozenset((source, target)))
        return target

    left_group, _ = first
    right_group, right = second
    if left_group == right_group and not early[left_group]:
        opposite = fresh_neighbor((left_group, LATE_ANCHOR), "R", 0)
        fresh_neighbor(opposite, "L", 0)
    if left_group != right_group and not early[right_group]:
        if is_ordinary(right):
            chosen = fresh_auxiliary(right_group, "L", left_group)
            promised_edges.add(frozenset((second, chosen)))
        elif right == CENTER:
            support = fresh_auxiliary(right_group, "L", left_group)
            fresh_neighbor(support, "R", 0)
        elif right[1] == left_group:
            support = fresh_auxiliary(right_group, right[0], left_group)
            fresh_neighbor(support, "R" if right[0] == "L" else "L", 0)
        else:
            fresh_neighbor(second, "R" if right[0] == "L" else "L", left_group)

    ordered = sorted(points)
    edges = [(i, j) for i, j in combinations(range(len(ordered)), 2)
             if guaranteed_edge(ordered[i], ordered[j], early)
             or frozenset((ordered[i], ordered[j])) in promised_edges]
    added = (ordered.index(first), ordered.index(second))
    return graph(len(ordered), [*edges, added]), added


def check_m_additions():
    counts = Counter()
    budgets = 0
    patterns = [
        {3: True}, {3: False}, {1: True, 3: True},
        {1: True, 3: False}, {1: False, 3: False},
    ]
    for early in patterns:
        points = [(group, role) for group in early
                  for role in roles(early[group], (1, 2) if group == 3 else (4,))]
        for first, second in combinations(points, 2):
            if len(early) == 2 and first[0] == second[0]:
                continue
            if guaranteed_edge(first, second, early):
                continue
            if not needs_closure(first, second, early):
                require(within_budget(first, second, early), ("unclassified missing pair", first, second, early))
                budgets += 1
                continue
            witness, added = sparse_witness(first, second, early)
            require(copy_of_m(witness, added) is not None, ("M addition", first, second, early))
            counts[tuple(early.values())] += 1
    require(all(counts[tuple(pattern.values())] > 0 for pattern in patterns), ("empty M pattern", counts))
    print(f"THEOREM 4 CLOSURE {sum(counts.values())} sparse representative additions across five group patterns, {budgets} remaining pairs covered by the budget")


def main():
    check_packing()
    check_bridge()
    check_star_cut()
    check_barbell()
    check_m_absence()
    check_m_additions()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
