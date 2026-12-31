"""Independent C5 audit. Run with python verify/audit_a_check.py."""

from itertools import combinations, pairwise, product


def edge(u, v):
    return tuple(sorted((u, v)))


class Graph:
    def __init__(self):
        self.adj = {}

    def add(self, u, v):
        assert u != v
        self.adj.setdefault(u, set()).add(v)
        self.adj.setdefault(v, set()).add(u)

    def walk(self, *vertices):
        for u, v in pairwise(vertices):
            self.add(u, v)

    def link(self, u, v, name):
        self.walk(u, name, v)

    def paths(self, u, v, length):
        def extend(path):
            if path[-1] == v:
                if len(path) == length + 1:
                    yield tuple(edge(a, b) for a, b in pairwise(path))
            elif len(path) <= length:
                for w in self.adj[path[-1]].difference(path):
                    yield from extend((*path, w))
        return list(extend((u,)))

    def edges(self):
        return {edge(u, v) for u, neighbors in self.adj.items() for v in neighbors}


def feasible(paths, colors, forbidden=None):
    """Unassigned edges get fresh distinct colors. None denotes a fresh prescription."""
    for path in paths:
        palette = {colors.get(e, e) for e in path}
        if len(palette) == len(path) and forbidden not in palette:
            return True
    return False


def check_constructions():
    # Test the universal color quantifier directly by intersecting the palettes
    # of all existing simple four-edge paths, including paths through the root.
    total = 0
    table = []
    for family, residue in [('split', r) for r in range(5)] + [('ring', r) for r in range(4, 16)]:
        g = Graph()
        root = 'root'
        if family == 'split':
            for j, k in enumerate([4, 4 + residue]):
                a, b, *leaves = [f'{j}.{i}' for i in range(k + 1)]
                g.add(a, b)
                for leaf in [root, *leaves]:
                    g.walk(a, leaf, b)
            assert len(g.edges()) == (9 * (len(g.adj) - 1) + 4) // 5
        else:
            for j in range(2):
                ring = [f'{j}.{i}' for i in range(12)]
                for i, u in enumerate(ring):
                    g.add(u, ring[(i + 1) % 12])
                    if i % 4 != 3:
                        g.add(u, root)
            for u, v in combinations([root, *(f'k{i}' for i in range(residue))], 2):
                g.add(u, v)
            assert len(g.edges()) == 42 + (residue + 1) * residue // 2
            if residue == 4:
                for i in (0, 1, 3):
                    table.append([len(g.paths(f'0.{i}', f'0.{(i+d)%12}', 4)) for d in range(2, 11)])
        for u, v in combinations(g.adj, 2):
            paths = g.paths(u, v, 4)
            if v in g.adj[u]:
                if family == 'split':
                    assert not paths, (u, v)
            else:
                assert paths and not set.intersection(*(set(p) for p in paths)), (family, residue, u, v)
                total += 1
    assert table == [[2,4,6,4,5,4,6,4,3], [4,4,5,4,6,4,5,4,4], [4,4,5,4,6,4,5,4,4]]
    return total


def check_exceptional_fours():
    # Two four-vertex exceptions sharing (x,h). Test each possible equality on
    # the proposed rainbow cycle with all remaining edges as favorably colored
    # as possible. Permit shared connectors, shared endpoints, and two links.
    count = 0
    for first, second, shared in product(range(1, 3), range(1, 3), (False, True)):
        g = Graph()
        for u, v in combinations(('x', 'h', 'j', 'k'), 2):
            g.add(u, v)
        for tag in ('', '2'):
            v, a, d, w = [s + tag for s in 'vadw']
            g.walk(v, a, d, w)
            g.add(v, 'h')
            for u in (a, d, w):
                g.add(u, 'x')
        for u in ('o', 'p'):
            g.add(u, 'x')
        g.add('o', 'p')
        for i in range(min(first, second) if shared else 0):
            g.link('w', 'w2', 'shared' + str(i))
        for w, size in [('w', first), ('w2', second)]:
            start = min(first, second) if shared else 0
            for i in range(start, size):
                g.link(w, ('o','p')[i], w + 'b' + str(i))
        cycle = [edge(a,b) for a,b in pairwise('xhvadx')]
        tests = [(g.paths(u, v, 4), edge(p, q)) for u, v, p, q in
                 [('w','a','a','x'), ('v','x','v','h'), ('v','w','v','h'),
                  ('a','d2','a','d'), ('a2','d','a2','d2')]]
        tests.extend((g.paths('a', b, 4), edge('a','x')) for b in g.adj['w'] - {'d','x'})
        assert all(feasible(paths, {}, ban) for paths, ban in tests)
        for e, f in combinations(cycle, 2):
            colors = {e: 0, f: 0}
            assert any(not feasible(paths, colors, colors.get(ban, ban)) for paths, ban in tests), (e, f)
            count += 1
    return count


def check_transfer_reversal():
    # Use maximal permitted attachments on two bare-centered paths. All separate
    # link vertices remain available; their far ends may coincide at any leaf.
    g = Graph()
    for leaves, center in [('vw','a'), ('tz','s')]:
        for u in leaves:
            g.walk('x', u, center)
        g.add(center, 'x')
    for u, v in combinations('xHJoP', 2):
        g.add(u, v)
    for i, (u, v) in enumerate([*combinations('vwtz', 2), *product('vwtz', 'HJoP')]):
        for j in range(2):
            g.link(u, v, f'link{i}-{j}')
    g.link('z', 'v', 'prior')
    g.link('v', 't', 'next')
    forced = {edge('v','x'): 0, edge('s','x'): 0, edge('t','x'): 1, edge('a','x'): 1}
    paths = g.paths('t', 'prior', 4)
    assert feasible(paths, {}, edge('s','x'))
    assert paths and not feasible(paths, forced, forbidden=0)
    return len(paths)


def check_root_composition():
    # Generate every coloring, up to renaming, on K4. Compose rooted members
    # with different (possibly intersecting within-side) two-path palettes.
    g = Graph()
    for u, v in combinations('xabc', 2):
        g.add(u, v)
    edges = sorted(g.edges())
    routes = {(u,k):g.paths(u,'x',k) for u in 'abc' for k in (1,2,3)}
    types = set()
    valid = 0

    def colorings(prefix=()):
        if len(prefix) == len(edges):
            yield dict(zip(edges, prefix))
        else:
            for c in range(max(prefix, default=-1) + 2):
                yield from colorings((*prefix, c))

    for colors in colorings():
        prescribed = {None, *colors.values()}
        if not all(feasible(routes[u,2], colors, colors[edge(u,'x')])
                   and all(any(feasible(routes[u,k], colors, c) for k in (2,3)) for c in prescribed)
                   for u in 'abc'):
            continue
        valid += 1
        for u in 'abc':
            clean = frozenset(k for k in (1,2,3) if feasible(routes[u,k], colors))
            for c in prescribed:
                avoid = frozenset(k for k in (1,2,3) if feasible(routes[u,k], colors, c))
                types.add((clean, avoid))
    assert valid > 0
    for (_, avoid), (clean, _) in product(types, repeat=2):
        assert any(4-k in clean for k in avoid)
    return valid, len(types)


def check_small_minima():
    # For five vertices every length-four path spans the graph. Precompute
    # its edge set once in each labeled graph. Color partitions of the
    # present edges are then exhaustive, including every repeated-color case.
    results = []
    for n in range(1, 6):
        complete = set(combinations(range(n), 2))
        semi = sat = None
        for size in range(len(complete) + 1):
            for edges in combinations(sorted(complete), size):
                g = Graph()
                for v in range(n):
                    g.adj[v] = set()
                for u, v in edges:
                    g.add(u, v)
                families = [g.paths(u, v, 4) for u, v in complete.difference(edges)]
                if any(not paths or set.intersection(*(set(p) for p in paths)) for paths in families):
                    continue
                if semi is None:
                    semi = size
                cycles = {frozenset((*p, (u,v))) for u,v in edges for p in g.paths(u,v,4)}

                def admits(colors, largest):
                    if len(colors) == size:
                        if any(len({colors[e] for e in cycle}) == 5 for cycle in cycles):
                            return False
                        return all(all(feasible(paths, colors, c) for c in range(largest + 1))
                                   for paths in families)
                    e = edges[len(colors)]
                    for c in range(largest + 2):
                        colors[e] = c
                        if admits(colors, max(c, largest)):
                            return True
                        del colors[e]
                    return False

                if admits({}, -1):
                    sat = size
                    break
            if sat is not None:
                break
        results.append((semi, sat))
    assert results == [(0,0), (1,1), (3,3), (6,6), (8,9)]
    return results


if __name__ == '__main__':
    print('Construction nonedges checked:', check_constructions())
    print('Four-vertex exception color equalities excluded:', check_exceptional_fours())
    print('Potential reversal paths tested:', check_transfer_reversal())
    print('Admissible K4 palettes and root route types:', check_root_composition())
    print('Exact (rssat, rsat), orders 1 through 5:', check_small_minima())
