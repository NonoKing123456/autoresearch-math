"""Independent finite checks for the constructions in PROOF_NOTE.md."""

from argparse import ArgumentParser
from itertools import combinations, product


def require(condition, detail):
    if not condition:
        print(f"FAILED {detail}", flush=True)
        raise SystemExit(1)


def edge(u, v):
    return frozenset((u, v))


class Graph:
    def __init__(self):
        self.neighbors = {}

    def vertices(self, *vertices):
        for vertex in vertices:
            self.neighbors.setdefault(vertex, set())

    def add(self, u, v):
        self.vertices(u, v)
        self.neighbors[u].add(v)
        self.neighbors[v].add(u)

    def remove(self, u, v):
        self.neighbors[u].remove(v)
        self.neighbors[v].remove(u)

    def clique(self, vertices):
        self.vertices(*vertices)
        for u, v in combinations(vertices, 2):
            self.add(u, v)

    def cliques(self, size):
        def extend(prefix, available):
            if len(prefix) == size:
                yield prefix
                return
            for index, vertex in enumerate(available):
                later = [v for v in available[index + 1 :] if v in self.neighbors[vertex]]
                if len(later) + len(prefix) + 1 >= size:
                    yield from extend(prefix + (vertex,), later)

        return list(extend((), list(self.neighbors)))

    def contains_double_clique(self, size, matching_size, required=()):
        cliques = self.cliques(size)
        required_edges = set(required)
        for first, second in combinations(cliques, 2):
            if not set(first).isdisjoint(second):
                continue
            if any(not e <= set(first + second) for e in required_edges):
                continue
            crossing = {
                (u, v) for u in first for v in second if v in self.neighbors[u]
            }
            if len(crossing) < matching_size:
                continue
            crossing_required = {
                e for e in required_edges if e & set(first) and e & set(second)
            }
            for matching in combinations(crossing, matching_size):
                if (
                    len({u for u, _ in matching}) == matching_size
                    and len({v for _, v in matching}) == matching_size
                    and crossing_required <= {edge(u, v) for u, v in matching}
                ):
                    return True
        return False

    def check_additions(self, size, matching_size, *added):
        for u, v in added:
            require(v not in self.neighbors[u], ("edge already present", u, v))
            self.add(u, v)
        require(
            self.contains_double_clique(size, matching_size, [edge(*e) for e in added]),
            ("closure", size, matching_size, added),
        )
        for u, v in added:
            self.remove(u, v)


def all_graphs(vertices, possible_edges):
    for mask in range(1 << len(possible_edges)):
        chosen = [pair for i, pair in enumerate(possible_edges) if mask & (1 << i)]
        graph = Graph()
        graph.vertices(*vertices)
        for u, v in chosen:
            graph.add(u, v)
        yield graph, chosen


def components(graph):
    unseen = set(graph.neighbors)
    pieces = []
    while unseen:
        root = min(unseen)
        unseen.remove(root)
        piece = [root]
        for u in piece:
            new = sorted(graph.neighbors[u] & unseen)
            unseen.difference_update(new)
            piece.extend(new)
        pieces.append(piece)
    return pieces


def covers(vertices, edges):
    for size in range(len(vertices) + 1):
        for chosen in combinations(vertices, size):
            if all(u in chosen or v in chosen for u, v in edges):
                yield chosen


def check_embedding(graph, mapping, edges, description):
    require(len(set(mapping.values())) == len(mapping), (description, "injectivity"))
    require(all(mapping[v] in graph.neighbors[mapping[u]] for u, v in edges), description)


def check_bridge():
    tested = 0
    for order in range(2, 6):
        vertices = range(order)
        for graph, edges in all_graphs(vertices, list(combinations(vertices, 2))):
            if len(components(graph)) != 1:
                continue
            for u, v in edges:
                graph.remove(u, v)
                pieces = components(graph)
                graph.add(u, v)
                if len(pieces) != 2:
                    continue
                size = max(map(len, pieces))
                host = Graph()
                mapping = {}
                for group, piece in enumerate(pieces):
                    clique = [(group, index) for index in range(size)]
                    host.clique(clique)
                    mapping.update(zip(piece, clique))
                host.add(mapping[u], mapping[v])
                check_embedding(host, mapping, edges, ("bridge", order, edges, u, v))
                tested += 1
    print(f"T1 rooted bridge embeddings = {tested} (connected graphs through order 5)")


def joined_core(host, group, core_size, leaf_count):
    core = [(group, "core", i) for i in range(core_size)]
    leaves = [(group, "leaf", i) for i in range(leaf_count)]
    host.clique(core)
    for u, v in product(core, leaves):
        host.add(u, v)
    return core, leaves


def check_covers():
    cuts = embeddings = 0
    for order in range(2, 6):
        vertices = tuple(range(order))
        for size in range(1, order):
            left, right = vertices[:size], vertices[size:]
            possible = list(combinations(left, 2)) + list(combinations(right, 2))
            possible += [(0, v) for v in right]
            for graph, edges in all_graphs(vertices, possible):
                if len(components(graph)) != 1:
                    continue
                targets = graph.neighbors[0].intersection(right)
                if not targets:
                    continue
                cover = next(covers(vertices, edges))
                width = len(cover) - 1
                left_edges = [e for e in edges if e[1] in left]
                right_edges = [e for e in edges if e[0] in right]
                left_covers = [c for c in covers(left, left_edges) if len(c) <= width]
                right_cover = next(
                    (c for c in covers(right, right_edges)
                     if len(c) <= width and targets.isdisjoint(c)), None
                )
                if right_cover is None or {0 in c for c in left_covers} != {False, True}:
                    continue
                cuts += 1
                for left_cover in left_covers:
                    host = Graph()
                    mapping = {}
                    for group, part, part_cover in ((0, left, left_cover), (1, right, right_cover)):
                        core, leaves = joined_core(host, group, width, order)
                        mapping.update(zip(part_cover, core))
                        mapping.update(zip((v for v in part if v not in part_cover), leaves))
                    for v in targets:
                        host.add(mapping[0], mapping[v])
                    check_embedding(host, mapping, edges, ("cross-block quota", edges, left_cover))
                    embeddings += 1
                host = Graph()
                core, leaves = joined_core(host, 0, width, order + 1)
                for leaf in leaves[1:]:
                    host.add(leaves[0], leaf)
                mapping = {cover[0]: leaves[0]}
                mapping.update(zip(cover[1:], core))
                mapping.update(zip((v for v in vertices if v not in cover), leaves[1:]))
                check_embedding(host, mapping, edges, ("within-block quota", edges))
                embeddings += 1
    require(cuts > 0, "no admissible cuts exercised")
    print(f"T2 cover quotas = {embeddings} embeddings over {cuts} admissible cuts through order 5")


def check_split_seed():
    left = (0, 1, 2)
    right = (3, 4, 5, 6)
    targets = {3, 4}
    left_edges = list(combinations(left, 2))
    right_edges = [pair for pair in combinations(right, 2) if set(pair) != targets]
    crossing = [(0, v) for v in sorted(targets)]
    pattern_edges = left_edges + right_edges + crossing
    pattern = Graph()
    for u, v in pattern_edges:
        pattern.add(u, v)
    require(len(components(pattern)) == 1, "counterexample to the base claim must be connected")
    for u, v in pattern_edges:
        pattern.remove(u, v)
        require(len(components(pattern)) == 1, ("counterexample must be bridgeless", u, v))
        pattern.add(u, v)
    order = len(pattern.neighbors)
    cover_number = len(next(covers(left + right, pattern_edges)))
    width = cover_number - 1
    left_covers = [c for c in covers(left, left_edges) if len(c) <= width]
    require({0 in c for c in left_covers} == {True, False}, "left cover hypotheses")
    require(any(len(c) <= width and targets.isdisjoint(c) for c in covers(right, right_edges)),
            "right cover hypothesis")

    core = tuple(range(width))
    leaves = tuple(range(width, width + order))
    split_seed = Graph()
    split_seed.clique(core)
    for u, v in product(core, leaves):
        split_seed.add(u, v)
    # The preimage of the core under any embedding would cover the pattern.
    require(
        all(u in core or v in core for u, adjacent in split_seed.neighbors.items() for v in adjacent)
        and len(core) < cover_number,
        "the split seed must exclude the pattern by its cover number",
    )
    print(f"T2 split seed: cover at most {width} < tau(F)={cover_number}")

    untrimmed_seed = Graph()
    untrimmed_seed.clique(core + leaves)
    require(
        all(v in untrimmed_seed.neighbors[u] for u, v in pattern_edges),
        "the untrimmed seed must contain F as a negative control for freeness",
    )
    print("T2 untrimmed seed contains F (expected negative control)")


def check_barbell():
    states = 0
    for size in range(3, 41):
        for a, b in product(range(size), repeat=2):
            def surplus(batch):
                return batch * (size - batch) - 2 * (batch > 0)

            require(surplus(a) + surplus(b) >= surplus((a + b) % size), ("batch merge", size, a, b))
            states += 1
    cross_checks = exchanges = 0
    for size in range(3, 8):
        for residue in range(size):
            host = Graph()
            outside = tuple(range(size))
            host.clique(outside)
            first = tuple(range(size, 2 * size))
            host.clique(first)
            block = first
            if residue:
                second = first[residue:] + tuple(range(2 * size, 2 * size + residue))
                host.clique(second)
                block = tuple(dict.fromkeys(first + second))
            order = len(host.neighbors)
            twice_edges = sum(map(len, host.neighbors.values()))
            require(twice_edges == (size - 1) * order + residue * (size - residue), ("edge count", size, residue))
            require(not host.contains_double_clique(size, 1), ("barbell freeness", size, residue))
            for pair in product(outside, block):
                host.check_additions(size, 1, pair)
                cross_checks += 1
            if residue:
                shared = set(first).intersection(second)
                for y, pair in product(shared, combinations(second, 2)):
                    if set(pair) <= set(first):
                        continue
                    host.remove(*pair)
                    host.check_additions(size, 1, (outside[0], y))
                    host.add(outside[0], y)
                    host.check_additions(size, 1, pair)
                    host.remove(outside[0], y)
                    host.add(*pair)
                    exchanges += 1
    print(f"T3 barbell = {states} residue merges, {cross_checks} cross edges, {exchanges} exchanges")


def build_two_matching(choice):
    host = Graph()
    early = 2
    group_count = 4
    ordinary = {j: [(j, "ordinary", x) for x in range(2)] for j in range(group_count)}
    centers = {j: (j, "center") for j in range(group_count)}
    anchors = {j: (j, "anchor") if j < early else (j, "left", -1, 0) for j in range(group_count)}
    designated = {j: [(j, "designated", x) for x in range(2)] for j in range(early)}
    for j in range(group_count):
        c, u = centers[j], anchors[j]
        if j < early:
            host.clique([c, u] + designated[j])
            for i in range(j):
                host.add(centers[i], u)
        else:
            for side, kind, number in product(("left", "right"), range(-1, j), range(3)):
                vertex = (j, side, kind, number)
                host.add(c, vertex)
                if kind >= 0:
                    host.add(centers[kind], vertex)
            for left, right in product(range(-1, j), repeat=2):
                if left == right and left >= 0:
                    continue
                for a, b in product(range(3), repeat=2):
                    if a != (b + choice) % 3:
                        host.add((j, "left", left, a), (j, "right", right, b))
        for number, v in enumerate(ordinary[j]):
            host.add(v, c)
            host.add(v, u)
            if j >= early:
                for i in range(j):
                    host.add(v, (j, "left", i, (number + choice + i) % 3))
    return host, early, ordinary, designated


def check_two_matching():
    closure_count = 0
    for choice in range(3):
        host, early, ordinary, designated = build_two_matching(choice)
        require(not host.contains_double_clique(3, 2), ("M freeness", choice))
        all_ordinary = [v for group in ordinary.values() for v in group]
        for u, v in combinations(all_ordinary, 2):
            host.check_additions(3, 2, (u, v))
            closure_count += 1
        for v in all_ordinary:
            for z in host.neighbors:
                if v[0] == z[0] or z[1] == "ordinary":
                    continue
                closed = (
                    v[0] < early
                    or z[0] in designated and z in designated[z[0]]
                )
                if closed:
                    host.check_additions(3, 2, (v, z))
                    closure_count += 1
    print(f"T4 two matching edges = 3 free bases, {closure_count} single-edge closures")


def build_prism(choice):
    host = Graph()
    early = 2
    group_count = 5
    ordinary = {j: [(j, "ordinary", x) for x in range(2)] for j in range(group_count)}
    for j in range(group_count):
        triangle = [(j, "triangle", color) for color in (1, 2, 3)]
        base_pair = [(j, "base pair", color) for color in (1, 2)]
        host.clique(triangle)
        host.clique(base_pair)
        for v, z in product(ordinary[j] + [(j, "d")], triangle + base_pair):
            host.add(v, z)
        for z in triangle[:2] + base_pair:
            for i in range(min(early, j)):
                host.add((i, "triangle", 3 - z[-1]), z)
        for i, number in product(range(early, j), range(2)):
            pair = [(j, "extra pair", i, number, color) for color in (1, 2)]
            host.clique(pair)
            for z in pair:
                for earlier in [*range(early), i]:
                    host.add((earlier, "triangle", 3 - z[-1]), z)
                for x, v in enumerate(ordinary[j]):
                    if number == (x + choice) % 2:
                        host.add(v, z)
    return host, early, ordinary


def check_prism():
    closure_count = quota_count = 0
    for choice in range(2):
        host, early, ordinary = build_prism(choice)
        require(not host.contains_double_clique(3, 3), ("prism freeness", choice))
        all_ordinary = [v for group in ordinary.values() for v in group]
        for u, v in combinations(all_ordinary, 2):
            host.check_additions(3, 3, (u, v))
            closure_count += 1
        for i in range(early):
            for z in host.neighbors:
                if z[0] <= i or z[1] == "ordinary":
                    continue
                if z[1] == "d" or z[-1] == 3:
                    for v in ordinary[i]:
                        host.check_additions(3, 3, (v, z))
                        closure_count += 1
                else:
                    host.check_additions(3, 3, *((v, z) for v in ordinary[i]))
                    quota_count += 1
    print(f"T5 prism = 2 free bases, {closure_count} single-edge closures, {quota_count} two-edge quotas")


def main():
    checks = {
        "bridge": check_bridge,
        "cover-quotas": check_covers,
        "barbell": check_barbell,
        "two-matching": check_two_matching,
        "prism": check_prism,
        "split-seed": check_split_seed,
        "starting-clique": check_split_seed,
    }
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("check", choices=tuple(checks), nargs="?")
    selected = parser.parse_args().check
    if selected is None:
        for check in dict.fromkeys(checks.values()):
            check()
        print("ALL CHECKS PASSED")
    else:
        checks[selected]()


if __name__ == "__main__":
    main()
