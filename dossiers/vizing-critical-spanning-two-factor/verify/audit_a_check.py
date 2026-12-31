"""Audit the five-contact degree-four reduction and the earlier finite cases.

Run with Python 3.10+ and its standard library. No input from check_main.py is used.
"""

from collections import Counter
from itertools import combinations, permutations, product
from random import Random


def components(n, edges):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    remaining = set(range(n))
    while remaining:
        stack = [remaining.pop()]
        block = set(stack)
        while stack:
            new = adj[stack.pop()] & remaining
            remaining -= new
            block.update(new)
            stack.extend(new)
        yield block


def graph_representatives():
    """Add one vertex in all ways, merging isomorphic graphs after each step.

    Sorting by degree fixes the order of degree classes. Maximize the tuple
    of adjacency rows over all permutations within those classes. This
    considers every labeling in sorted degree order, so the key is exact.
    """
    level = {(): ()}
    for n, expected in enumerate((1, 2, 4, 11, 34, 156, 1044), 1):
        next_level = {}
        for old in level.values():
            for mask in range(1 << (n - 1)):
                edges = old + tuple((u, n-1) for u in range(n-1) if mask >> u & 1)
                adj = [set() for _ in range(n)]
                for u, v in edges:
                    adj[u].add(v)
                    adj[v].add(u)
                groups = [[] for _ in range(n)]
                for u in range(n):
                    groups[len(adj[u])].append(u)
                key = ()
                for order in product(*(permutations(g) for g in groups if g)):
                    p = sum(order, ())
                    rows = tuple(sum(1 << j for j, v in enumerate(p) if v in adj[u])
                                 for u in p)
                    key = max(key, rows)
                next_level.setdefault(key, edges)
        assert len(next_level) == expected
        level = next_level
    return level.values()


def has_coloring(edges, palette, prescribed=()):
    """Exact edge-coloring search with optional colors fixed on initial edges."""
    used = Counter()
    full_mask = (1 << palette) - 1
    for (u, v), color in zip(edges, prescribed):
        bit = 1 << color
        if (used[u] | used[v]) & bit:
            return False
        used[u] |= bit
        used[v] |= bit

    def extend(remaining):
        if not remaining:
            return True
        index = max(range(len(remaining)), key=lambda j:
                    (used[remaining[j][0]] | used[remaining[j][1]]).bit_count())
        u, v = remaining[index]
        rest = remaining[:index] + remaining[index + 1:]
        choices = full_mask & ~(used[u] | used[v])
        while choices:
            bit = choices & -choices
            choices ^= bit
            used[u] |= bit
            used[v] |= bit
            ok = extend(rest)
            used[u] ^= bit
            used[v] ^= bit
            if ok:
                return True
        return False

    return extend(edges[len(prescribed):])


def balanced_witness(ordinary, marks, degree, palette):
    """Find an isolated full balanced component with opposite unmatched ports."""
    for block in components(6, ordinary):
        if sum(v < 3 for v in block) * 2 != len(block):
            continue
        if any(degree[v] != palette for v in block):
            continue
        for first, second in (marks, marks[::-1]):
            if (first[0] in block and first[1] not in block
                    and second[0] not in block and second[1] in block):
                return True
    return False


def audit_marked_edges():
    cells = list(product(range(3), range(3, 6)))
    # Up to relabeling and exchanging sides these cover the three endpoint types.
    cases = forced = 0
    for counts in product(range(3), repeat=len(cells)):
        ordinary = tuple(edge for edge, count in zip(cells, counts)
                         for _ in range(count))
        for marks in (((0, 3), (1, 4)), ((0, 3), (0, 4)), ((0, 3), (0, 3))):
            edges = marks + ordinary
            degree = Counter(v for edge in edges for v in edge)
            for palette in range(max(2, max(degree.values())), 5):
                equal_forced = not has_coloring(edges, palette, (0, 1))
                witness = balanced_witness(ordinary, marks, degree, palette)
                assert equal_forced == witness, (edges, palette)
                if equal_forced:
                    assert has_coloring(edges, palette, (0, 0))
                    crossed = ((marks[0][0], marks[1][1]),
                               (marks[1][0], marks[0][1]))
                    assert has_coloring(crossed + ordinary, palette, (0, 1))
                    forced += 1
                cases += 1
    assert (cases, forced) == (12024, 108)
    print(f"Marked bipartite instances: {cases}, forced equalities: {forced}")


def audit_order_seven():
    counts = Counter()
    vertices = set(range(7))
    for edges in graph_representatives():
        if next(components(7, edges)) != vertices:
            continue
        degree = Counter(v for edge in edges for v in edge)
        if min(degree.values()) < 2:
            continue
        arcs = set(edges) | {(v, u) for u, v in edges}
        d = max(degree.values())
        # Overfull graphs need no initial coloring search.
        if len(edges) <= 3*d and has_coloring(edges, d):
            continue
        if len(edges) - 1 > 3*d:
            continue
        if any(not has_coloring(edges[:j]+edges[j+1:], d) for j in range(len(edges))):
            continue
        # Seven vertices can be covered by one cycle or by a triangle and a square.
        def spanning_cycle(nodes):
            root = min(nodes)
            return any(all(edge in arcs for edge in zip((root,) + p, p + (root,)))
                       for p in permutations(nodes - {root}))

        assert spanning_cycle(vertices) or any(
            spanning_cycle(set(triple)) and spanning_cycle(vertices - set(triple))
            for triple in combinations(vertices, 3)), edges
        counts[d, 7*d - 2*len(edges)] += 1
    assert sum(counts.values()) == 22
    print(f"Order-seven critical graphs by (d, D): {dict(sorted(counts.items()))}")


def reversed_exteriors(q_size, real_ports, fourth, palette, rng):
    """All four-by-two and three-by-one exteriors; sample five-by-three ones."""
    p_size = q_size + 2
    degree_q = tuple(int(j < real_ports) for j in range(q_size))
    rows = []
    for p in range(p_size):
        extra = int(p in (0, 1)) + int(p == fourth)
        rows.append([row for row in product(range(palette + 1), repeat=q_size)
                     if 2 <= sum(row) + extra <= palette])

    def build(p, totals, edges):
        if p == p_size:
            if min(totals) >= 2:
                yield edges
            return
        feasible = []
        for row in rows[p]:
            next_totals = tuple(a + b for a, b in zip(totals, row))
            if max(next_totals) <= palette:
                feasible.append((row, next_totals))
        if q_size == 3:
            feasible = rng.sample(feasible, min(len(feasible), 3))
        for row, next_totals in feasible:
            new_edges = tuple((p, p_size + j) for j, count in enumerate(row)
                              for _ in range(count))
            yield from build(p + 1, next_totals, edges + new_edges)

    yield from build(0, degree_q, ((0, 1),))


def exterior_accepts(edges, ends, word, palette, deleted):
    """Contract equal port colors and color the resulting conflict graph."""
    at_vertex = {}
    port_groups = {}
    conflicts = []

    def new_group():
        conflicts.append(set())
        return len(conflicts) - 1

    def attach(v, group):
        neighbors = at_vertex.setdefault(v, [])
        if group in neighbors:
            return False
        for other in neighbors:
            conflicts[other].add(group)
            conflicts[group].add(other)
        neighbors.append(group)
        return True

    for label, (u, v) in enumerate(edges):
        if label != deleted:
            group = new_group()
            attach(u, group)
            attach(v, group)
    for i, v in enumerate(ends):
        if len(edges) + i == deleted:
            continue
        name = word[i]
        if name not in port_groups:
            port_groups[name] = new_group()
        if not attach(v, port_groups[name]):
            return False
    assignments = {group: name for name, group in port_groups.items()}
    if any(assignments.get(t) == c for g, c in assignments.items() for t in conflicts[g]):
        return False

    def search():
        if len(assignments) == len(conflicts):
            return True
        palettes = [(set(range(palette)) - {assignments.get(t) for t in ns}, g)
                    for g, ns in enumerate(conflicts) if g not in assignments]
        available, group = min(palettes, key=lambda pair: len(pair[0]))
        for color in available:
            assignments[group] = color
            if search():
                return True
            del assignments[group]
        return False

    return search()


def audit_reversed_four_ports():
    """Color each labeled pattern, then try every single deletion on obstructions."""
    rng = Random(727)
    words = ((0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0))
    families = [mask for mask in range(16) if mask.bit_count() >= 2]
    instances = relations = obstructed = 0
    for palette in (3, 4):
        for q_size in (1, 2, 3):
            p_size = q_size + 2
            for real_ports in range(1, q_size + 1):
                for fourth in (0, 2):  # On or off the internal edge.
                    ends = (fourth,) + tuple(range(p_size, p_size + real_ports))
                    for edges in reversed_exteriors(q_size, real_ports, fourth, palette, rng):
                        def patterns_after(removed):
                            return sum(1 << j for j, word in enumerate(words)
                                       if exterior_accepts(edges, ends, word, palette, removed))

                        instances += 1
                        whole = patterns_after(None)
                        failures = [family for family in families if not family & whole]
                        relations += len(families)
                        obstructed += len(failures)
                        if failures:
                            # Every critical obstruction would survive this filter.
                            for edge in range(len(edges) + len(ends)):
                                possible = patterns_after(edge)
                                failures = [f for f in failures if f & possible]
                                if not failures:
                                    break
                            assert not failures, (palette, ends, edges, failures)
    assert obstructed > 0
    print(f"Reversed four-port exteriors: {instances}, pattern families: {relations}, "
          f"uncolorable: {obstructed}, critical obstructions: 0")


def audit_five_contacts_degree_four():
    """Test A.5's (5,6) exception without assuming its cut inequality.

    The ordinary multigraph has two labeled rows and five labeled columns.
    All columns have one contact. The sixth position is free or at row zero
    (row symmetry covers row one). Compute the actual contact floors after
    every simultaneous removal of rows and a nonempty set of columns.
    For surviving instances, precolor the six positions and solve the
    ordinary edge coloring directly, without invoking Hall or its corollaries.
    """
    columns = range(5)
    column_subsets = [set(subset) for size in range(1, 6)
                      for subset in combinations(columns, size)]
    row_types = {degree: [row for row in product(range(4), repeat=5)
                          if sum(row) == degree] for degree in (3, 4)}

    def respects_minimality(rows, sixth_real):
        for moved_rows in ((), (0,), (1,), (0, 1)):
            for moved_cols in column_subsets:
                # All moved columns touch K. An isolated moved row makes
                # its own component, whose floor must be taken separately.
                merged_contacts = 5 - len(moved_cols)
                separate_floors = 0
                for p in moved_rows:
                    surviving = sum(rows[p][q] for q in columns if q not in moved_cols)
                    if (sixth_real and p == 0) or any(rows[p][q] for q in moved_cols):
                        merged_contacts += surviving
                    else:
                        separate_floors += surviving // 2
                floors = merged_contacts // 2 + separate_floors
                if 2 - len(moved_rows) - (5 - len(moved_cols)) + floors < 0:
                    return False
        return True

    def can_color(rows, red_columns, sixth_real):
        row_masks = [int(sixth_real), 0]
        singleton_colors = iter((1, 2, 3))
        col_masks = [1 if q in red_columns else 1 << next(singleton_colors)
                     for q in columns]
        edges = [(p, q) for p in (0, 1) for q in columns for _ in range(rows[p][q])]

        def extend(pending):
            if not pending:
                return True
            p, q = min(pending, key=lambda edge: (
                15 & ~(row_masks[edge[0]] | col_masks[edge[1]])).bit_count())
            remaining = pending.copy()
            remaining.remove((p, q))
            available = 15 & ~(row_masks[p] | col_masks[q])
            while available:
                bit = available & -available
                row_masks[p] |= bit
                col_masks[q] |= bit
                if extend(remaining):
                    return True
                row_masks[p] ^= bit
                col_masks[q] ^= bit
                available ^= bit
            return False

        return extend(edges)

    for sixth_real in (False, True):
        eligible = minima = prescriptions = 0
        for rows in product(row_types[4 - int(sixth_real)], row_types[4]):
            if not all(1 <= rows[0][q] + rows[1][q] <= 3 for q in columns):
                continue
            eligible += 1
            if not respects_minimality(rows, sixth_real):
                continue
            minima += 1
            for red_columns in combinations(columns, 2):
                assert can_color(rows, red_columns, sixth_real), (rows, red_columns, sixth_real)
                prescriptions += 1
        assert 0 < minima < eligible
        print(f"Degree-four five-contact audit, sixth real={sixth_real}: "
              f"{minima}/{eligible} pass the barrier moves, "
              f"{prescriptions} prescribed exterior colorings verified")


def audit_published_boundary_examples():
    """Independent exact searches on simple graphs at two theorem boundaries.

    Figure 3 in Bej--Steffen (p. 45) draws G4 with two copies of 10--16.
    Replace vertex 10 with K(4,3), retaining the two edge identities. This
    gives a simple graph of even order at D = 2d-2. The odd-order control
    is the Petersen graph minus a vertex, at d = D = 3.
    """
    cycle = [(v, v % 16 + 1) for v in range(1, 17)]
    chords = [(1, 3), (1, 15), (3, 5), (4, 11), (4, 12), (5, 7),
              (6, 14), (6, 15), (7, 9), (9, 11), (12, 14), (10, 16), (10, 16)]
    large = [10, 17, 18, 19]
    replacement = iter(large)
    expanded = [(next(replacement), v if u == 10 else u) if 10 in (u, v)
                else (u, v) for u, v in cycle + chords]
    expanded.extend(product(large, (20, 21, 22)))
    petersen = [(v, (v + 1) % 5) for v in range(5)]
    petersen.extend((5 + v, 5 + (v + 2) % 5) for v in range(5))
    petersen.extend((v, 5 + v) for v in range(5))
    punctured = [e for e in petersen if 0 not in e]

    def edge_coloring_exists(edges, d):
        # Color the line graph. Fix one star to remove palette symmetries.
        stars = {}
        for i, edge in enumerate(edges):
            for v in edge:
                stars.setdefault(v, []).append(i)
        neighbors = [set(stars[u] + stars[v]) - {i} for i, (u, v) in enumerate(edges)]
        domains = [(1 << d) - 1] * len(edges)
        for color, i in enumerate(max(stars.values(), key=len)):
            domains[i] = 1 << color

        def solve(remaining, masks):
            if not remaining:
                return True
            i = min(remaining, key=lambda j: (masks[j].bit_count(),
                                              -len(neighbors[j] & remaining)))
            choices = masks[i]
            rest = remaining - {i}
            while choices:
                bit = choices & -choices
                choices ^= bit
                reduced = masks.copy()
                for j in neighbors[i] & rest:
                    reduced[j] &= ~bit
                    if not reduced[j]:
                        break
                else:
                    if solve(rest, reduced):
                        return True
            return False

        return solve(set(range(len(edges))), domains)

    def spanning_cycle(adj):
        root = min(adj, key=lambda v: len(adj[v]))
        def extend(path, unseen):
            if not unseen:
                return path if root in adj[path[-1]] else None
            for v in sorted(adj[path[-1]] & unseen):
                result = extend(path + [v], unseen - {v})
                if result:
                    return result
            return None
        return extend([root], set(adj) - {root})

    for name, edges, parameters in (
        ("Petersen minus one vertex", punctured, (9, 3, 3)),
        ("Expanded G4", expanded, (22, 4, 6)),
    ):
        normalized = {tuple(sorted(edge)) for edge in edges}
        assert len(normalized) == len(edges) and all(u != v for u, v in edges)
        adj = {}
        for u, v in edges:
            adj.setdefault(u, set()).add(v)
            adj.setdefault(v, set()).add(u)
        n, d = len(adj), max(map(len, adj.values()))
        deficiency = n * d - 2 * len(edges)
        assert (n, d, deficiency) == parameters
        assert not edge_coloring_exists(edges, d), name
        for i in range(len(edges)):
            assert edge_coloring_exists(edges[:i] + edges[i + 1:], d), (name, edges[i])
        witness = spanning_cycle(adj)
        assert witness and len(set(witness)) == len(witness) == n
        assert all(tuple(sorted(pair)) in normalized
                   for pair in zip(witness, witness[1:] + witness[:1]))
        print(f"{name}: n={n}, d={d}, D={deficiency}, all {len(edges)} "
              "single-edge deletions colorable, verified Hamiltonian cycle")


if __name__ == "__main__":
    audit_published_boundary_examples()
    audit_five_contacts_degree_four()
    audit_marked_edges()
    audit_order_seven()
    audit_reversed_four_ports()
