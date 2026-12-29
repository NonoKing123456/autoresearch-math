"""Exact finite checks accompanying independent_derivation.txt."""

from functools import reduce
from itertools import combinations, permutations
from operator import or_


def require(condition, claim, case):
    if not condition:
        print(f"FAILED {claim} | {case}")
        raise SystemExit(1)


def edge(u, v):
    return tuple(sorted((u, v)))


def clique(vertices):
    return set(combinations(sorted(vertices), 2))


def adjacency(n, edges):
    neighbors = [set() for _ in range(n)]
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    return neighbors


def subsets_of_edges(pairs):
    for mask in range(1 << len(pairs)):
        yield {pair for i, pair in enumerate(pairs) if mask & (1 << i)}


def components(vertices, edges):
    remaining = set(vertices)
    neighbors = adjacency(max(remaining, default=-1) + 1, edges)
    while remaining:
        start = remaining.pop()
        reached = {start}
        pending = [start]
        while pending:
            new = neighbors[pending.pop()] & remaining
            remaining.difference_update(new)
            reached.update(new)
            pending.extend(new)
        yield reached


def covers(vertices, edges):
    for size in range(len(vertices) + 1):
        for candidate in combinations(vertices, size):
            cover = set(candidate)
            if all(u in cover or v in cover for u, v in edges):
                yield cover


def has_embedding(order, pattern, host_order, host, pinned=None):
    pattern_neighbors = adjacency(order, pattern)
    host_neighbors = adjacency(host_order, host)
    mapping = dict(pinned or {})
    used = set(mapping.values())
    if len(used) != len(mapping):
        return False
    if any(u in mapping and v in mapping and edge(mapping[u], mapping[v]) not in host
           for u, v in pattern):
        return False

    def extend():
        if len(mapping) == order:
            return True
        vertex = max((v for v in range(order) if v not in mapping),
                     key=lambda v: (len(pattern_neighbors[v] & mapping.keys()),
                                    len(pattern_neighbors[v])))
        choices = set(range(host_order)) - used
        for v in pattern_neighbors[vertex] & mapping.keys():
            choices.intersection_update(host_neighbors[mapping[v]])
        for candidate in choices:
            if len(host_neighbors[candidate]) < len(pattern_neighbors[vertex]):
                continue
            mapping[vertex] = candidate
            used.add(candidate)
            if extend():
                return True
            used.remove(candidate)
            del mapping[vertex]
        return False

    return extend()


def check_bridges():
    cases = 0
    disconnected = 0
    for order in range(2, 6):
        for pattern in subsets_of_edges(sorted(clique(range(order)))):
            original = list(components(range(order), pattern))
            for bridge in sorted(pattern):
                u, v = bridge
                component = next(part for part in original if u in part)
                remaining_edges = {e for e in pattern - {bridge} if set(e) <= component}
                pieces = list(components(component, remaining_edges))
                if len(pieces) != 2:
                    continue
                k = max(map(len, pieces))
                large = [part for part in original if part != component and len(part) > k]
                small = [part for part in original if part != component and len(part) <= k]
                reserve_vertices = sorted(set().union(*large))
                mapping = {w: i for i, w in enumerate(reserve_vertices)}
                host = {edge(mapping[a], mapping[b]) for a, b in pattern
                        if a in mapping and b in mapping}
                for index, part in enumerate(pieces + small):
                    start = len(reserve_vertices) + index * k
                    host.update(clique(range(start, start + k)))
                    mapping.update(zip(sorted(part), range(start, start + len(part))))
                host_order = len(reserve_vertices) + k * (2 + len(small))
                added = edge(mapping[u], mapping[v])
                case = (order, sorted(pattern), bridge)
                require(not has_embedding(order, pattern, host_order, host), "bridge base", case)
                require(added not in host and has_embedding(order, pattern, host_order,
                                                            host | {added}, mapping),
                        "bridge closure", case)
                cases += 1
                disconnected += len(original) > 1
    print(f"T1 bridge cases={cases}, disconnected cases={disconnected}, exact embeddings passed")


def split_block(first, a, leaves):
    core = range(first, first + a)
    ordinary = range(first + a, first + a + leaves)
    return clique(core) | {edge(u, v) for u in core for v in ordinary}


def check_split_fixture(order, left, y_set, pattern):
    a = len(next(covers(range(order), pattern))) - 1
    a_edges = {e for e in pattern if e[1] < left}
    b_edges = {e for e in pattern if e[0] >= left}
    a_covers = [cover for cover in covers(range(left), a_edges) if len(cover) <= a]
    b_covers = [cover for cover in covers(range(left, order), b_edges) if len(cover) <= a]
    if not (any(0 in cover for cover in a_covers) and any(0 not in cover for cover in a_covers)
            and any(not (cover & y_set) for cover in b_covers)):
        return False
    size = a + order + 1
    first = split_block(0, a, order + 1)
    base = first | split_block(size, a, order + 1)
    case = (order, left, sorted(y_set), sorted(pattern))
    require(not has_embedding(order, pattern, size, first), "split block freeness", case)
    for source in (0, a):
        pinned = {0: source, **{v: size + a + i for i, v in enumerate(sorted(y_set))}}
        crossings = {edge(source, pinned[y]) for y in y_set}
        require(has_embedding(order, pattern, 2 * size, base | crossings, pinned),
                "pinned cross-block threshold", (case, source))
    leaf_star = {edge(a, u) for u in range(a + 1, size)}
    require(has_embedding(order, pattern, size, first | leaf_star), "leaf-star threshold", case)
    return True


def check_covers():
    cases = 0
    for order in range(3, 7):
        for left in range(1, order):
            inside = sorted(clique(range(left)) | clique(range(left, order)))
            for count in range(1, order - left + 1):
                y_set = set(range(left, left + count))
                crossing = {edge(0, v) for v in y_set}
                for internal in subsets_of_edges(inside):
                    pattern = internal | crossing
                    if len(list(components(range(order), pattern))) == 1:
                        cases += check_split_fixture(order, left, y_set, pattern)
    diamond = clique(range(3, 7)) - {(3, 4)}
    example = clique(range(3)) | diamond | {(0, 3), (0, 4)}
    require(check_split_fixture(7, 3, {3, 4}, example), "triangle-diamond cover assumptions", 7)
    a = len(next(covers(range(7), example))) - 1
    require(has_embedding(7, example, 7 + a, clique(range(7 + a))), "clique-seed control", 7)
    print(f"T2 eligible labelled cut instances={cases}, plus triangle-diamond and clique-seed control passed")


def find_cliques(neighbors, size):
    def visit(prefix, candidates):
        remaining = size - len(prefix)
        if remaining == 0:
            yield prefix
        else:
            for i in range(len(candidates) - remaining + 1):
                v = candidates[i]
                new = [u for u in candidates[i + 1:] if u in neighbors[v]]
                yield from visit(prefix + (v,), new)
    return list(visit((), list(range(len(neighbors)))))


def contains_join(n, host, size, matching_size, required=()):
    cliques = find_cliques(adjacency(n, host), size)
    required = set(required)
    for left, right in combinations(cliques, 2):
        if not set(left).isdisjoint(right):
            continue
        needed = required - clique(left) - clique(right)
        for starts in combinations(left, matching_size):
            for ends in permutations(right, matching_size):
                crossing = {edge(u, v) for u, v in zip(starts, ends)}
                if needed <= crossing <= host:
                    return True
    return False


def check_barbells():
    cases = cross_cases = exchanges = 0
    for t in range(3, 9):
        for r in range(t):
            n = 2 * t + r
            left = set(range(t))
            right = set(range(r, t + r))
            outside = range(t + r, n)
            base = clique(left) | clique(right) | clique(outside)
            target = ((t - 1) * n + r * (t - r)) // 2
            require(2 * len(base) == (t - 1) * n + r * (t - r), "barbell edge count", (t, r))
            require(not contains_join(n, base, t, 1), "barbell base freeness", (t, r))
            for u in range(t + r):
                for v in outside:
                    added = edge(u, v)
                    require(contains_join(n, base | {added}, t, 1, [added]), "strong closure", (t, r, added))
                    cross_cases += 1
            for removed in clique(right) - clique(left):
                for y in left & right:
                    for u in outside:
                        bridge = edge(y, u)
                        first = (base - {removed}) | {bridge}
                        require(len(base - {removed}) == target - 1 and
                                contains_join(n, first, t, 1, [bridge]), "first exchange", (t, r, removed, bridge))
                        require(contains_join(n, first | {removed}, t, 1, [removed, bridge]),
                                "second exchange", (t, r, removed, bridge))
                        exchanges += 1
            cases += 1
    print(f"T3 residue cases={cases}, cross-block additions={cross_cases}, two-step exchanges={exchanges} passed")


def check_weak_lower_bound():
    merges = 0
    for t in range(3, 65):
        cost = [0] + [s * (t - s) - 2 for s in range(1, t)]
        for s in range(t):
            for u in range(t):
                require(cost[s] + cost[u] >= cost[(s + u) % t], "residue merge", (t, s, u))
                merges += 1
    seeds = 0
    for n in (6, 7):
        pairs = sorted(clique(range(n)))
        bits = {pair: 1 << i for i, pair in enumerate(pairs)}
        rules = set()
        for left, right in combinations(combinations(range(n), 3), 2):
            if not set(left).isdisjoint(right):
                continue
            internal = clique(left) | clique(right)
            for u in left:
                for v in right:
                    pattern = internal | {edge(u, v)}
                    full = reduce(or_, (bits[e] for e in pattern), 0)
                    rules.update((full ^ bits[e], bits[e]) for e in pattern)
        for seed in combinations(bits.values(), n - 1):
            present = reduce(or_, seed, 0)
            while True:
                updated = present
                for prerequisite, missing in rules:
                    if prerequisite & present == prerequisite:
                        updated |= missing
                if updated == present:
                    break
                present = updated
            require(present != (1 << len(pairs)) - 1, "complete-host lower bound", (n, seed))
            seeds += 1
    print(f"T3 weak lower bound residue merges={merges}, sub-bound K6/K7 seeds={seeds} passed")


def grouped_fixture(prism):
    early = 2
    groups = []
    host = set()
    n = 0
    for j in range(5):
        core_size = 6 if prism else 5
        base = list(range(n, n + core_size))
        n += core_size
        ordinary = list(range(n, n + 3))
        n += len(ordinary)
        extra = {}
        for i in range(early, j):
            width = 2 if prism else 1
            extra[i] = [list(range(n + m * width, n + (m + 1) * width)) for m in range(2)]
            n += 2 * width
        groups.append((base, ordinary, extra))
        if prism:
            c1, c2, c3, b1, b2, dummy = base
            host.update(clique((c1, c2, c3)) | {(b1, b2)})
            host.update(edge(v, u) for v in ordinary + [dummy] for u in base[:5])
            color_core = [(c1, c2), (b1, b2)]
        else:
            center, b1, b2, d1, d2 = base
            host.update(clique((center, b1, d1)) | clique((center, b2, d2)))
            host.update(edge(v, u) for v in ordinary for u in (center, b1, b2))
            color_core = [(b1, b2)]
        for i, copies in extra.items():
            for pair in copies:
                previous = groups[i][0]
                if prism:
                    host.update({edge(*pair), edge(previous[1], pair[0]), edge(previous[0], pair[1])})
                    color_core.append(tuple(pair))
                else:
                    host.update({edge(center, pair[0]), edge(previous[0], pair[0])})
                    color_core.append((pair[0],))
            for index, v in enumerate(ordinary):
                host.update(edge(v, u) for u in copies[index % len(copies)])
        for i in range(min(j, early)):
            previous = groups[i][0]
            for targets in color_core:
                if prism:
                    host.update({edge(previous[1], targets[0]), edge(previous[0], targets[1])})
                else:
                    host.update(edge(previous[0], target) for target in targets)
    return n, host, groups, early


def check_grouped(prism):
    n, host, groups, early = grouped_fixture(prism)
    matching_size = 3 if prism else 2
    tag = "T5" if prism else "T4"
    require(not contains_join(n, host, 3, matching_size), f"{tag} base freeness", n)
    owner = {}
    for j, (base, ordinary, extra) in enumerate(groups):
        for v in base + ordinary + [v for copies in extra.values() for pair in copies for v in pair]:
            owner[v] = j
    triangles = find_cliques(adjacency(n, host), 3)
    require(all(len({owner[v] for v in triangle}) == 1 for triangle in triangles),
            f"{tag} triangle locality", n)
    within = across = reserved = quotas = 0
    for j, (base, ordinary, extra) in enumerate(groups):
        for pair in combinations(ordinary, 2):
            require(contains_join(n, host | {pair}, 3, matching_size, [pair]), f"{tag} ordinary within", pair)
            within += 1
        for i in range(j):
            earlier = groups[i][1]
            for v in earlier:
                for w in ordinary:
                    added = edge(v, w)
                    require(contains_join(n, host | {added}, 3, matching_size, [added]),
                            f"{tag} ordinary across", added)
                    across += 1
            if i >= early:
                continue
            extras = [z for copies in extra.values() for pair in copies for z in pair]
            closable = [base[2], base[5]] if prism else base + extras
            for z in closable:
                for v in earlier:
                    added = edge(v, z)
                    require(contains_join(n, host | {added}, 3, matching_size, [added]),
                            f"{tag} early-to-reserve closure", added)
                    reserved += 1
            if prism:
                for z in [base[0], base[1], base[3], base[4]] + extras:
                    for v, w in combinations(earlier, 2):
                        added = {edge(v, z), edge(w, z)}
                        require(contains_join(n, host | added, 3, matching_size, added), f"{tag} quota", (v, w, z))
                        quotas += 1
    print(f"{tag} local triangles={len(triangles)}, within={within}, across={across}, reserved={reserved}, quotas={quotas} passed")


def main():
    check_bridges()
    check_covers()
    check_barbells()
    check_weak_lower_bound()
    check_grouped(prism=False)
    check_grouped(prism=True)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
