"""Search two finite families of rooted templates on 15 and 20 vertices.

Python standard library only. Ordinary vertices are represented by a
multiset of pairs of distinct A endpoints. Vertex 0 is the root.
"""
from collections import Counter
from itertools import combinations, combinations_with_replacement, permutations


def pairings(stubs):
    if not stubs:
        yield ()
        return
    a = stubs[0]
    for i, b in enumerate(stubs[1:], 1):
        if a == b or b == stubs[i-1]:
            continue
        for rest in pairings(stubs[1:i]+stubs[i+1:]):
            yield ((a, b),)+rest


def profiles(shape, bound):
    # Leaf counts are positive. Reflect a path or permute a star's leaves.
    for total in range(2, bound+1):
        if shape == 'star':
            for a,b,c in combinations_with_replacement(range(1, total+1), 3):
                if a+b+c <= total:
                    yield (total-a-b-c,a,b,c)
        else:
            for a in range(1, total):
                for b in range(a, total-a+1):
                    rem = total-a-b
                    if shape == 'three':
                        if rem != 1:
                            yield (a,rem,b)
                    else:
                        for k in range(rem+1):
                            yield (a,k,rem-k,b)


def profiles_by_budget(shapes, budget):
    if not shapes:
        if budget == 0:
            yield ()
        return
    for first in profiles(shapes[0], budget-2*(len(shapes)-1)):
        for remaining in profiles_by_budget(shapes[1:], budget-sum(first)):
            if remaining and shapes[0] == shapes[1] and first > remaining[0]:
                continue
            yield (first,)+remaining


def candidates(shapes, stats):
    n = 5*len(shapes)
    n_a = sum(3 if s == 'three' else 4 for s in shapes)
    budget = 2*(n-1-n_a)
    for counts in profiles_by_budget(shapes,budget):
        base = [(0,i) for i in range(1,n_a+1)]
        sources = []
        stubs = []
        pos = 1
        for shape, degrees in zip(shapes,counts):
            stubs.extend(pos+i for i,k in enumerate(degrees) for _ in range(k))
            for i in range(1,len(degrees)):
                base.append((pos if shape=='star' else pos+i-1, pos+i))
            if shape == 'three' and sum(degrees) <= 3:
                sources.append((pos, degrees))
            pos += len(degrees)
        if not sources:
            continue
        forbidden = {u for i,ds in sources for u in (i,i+2)}
        available = set(stubs)-forbidden
        if not available:
            continue
        for links in {tuple(sorted(ps)) for ps in pairings(tuple(stubs))}:
            stats['templates'] += 1
            neighbors = {i: [] for i in range(1,n_a+1)}
            for b,(i,j) in enumerate(links,n_a+1):
                neighbors[i].append(j)
                neighbors[j].append(i)
            merges = []
            for i,degrees in sources:
                # Equation (1) at the single leaf. Both leaves of a D
                # path must connect to the same vertex by Section 5.
                t = neighbors[i][0]
                if i+2 in neighbors[i] or (degrees[2] == 1 and neighbors[i+2][0] != t):
                    break
                # Section 4 excludes choices at double leaves or leaves
                # of D into F. Only singly incident T leaves may pair up.
                if not available.intersection(neighbors[i+2]):
                    break
                if t in forbidden and not any(t == j and ds[2]==2 for j,ds in sources):
                    break
                merges.append(((0,i+1),(0,t)))
            else:
                if len({f for e,f in merges}) != len(merges):
                    continue
                edges = base.copy()
                for b,(i,j) in enumerate(links,n_a+1):
                    edges.extend([(i,b),(j,b)])
                assert len(edges) == 9*len(shapes)-2
                stats['after_choices'] += 1
                yield edges, merges


def solve(edges, merges, stats):
    n = max(max(e) for e in edges) + 1
    adj = [dict() for _ in range(n)]
    for i, (u, v) in enumerate(edges):
        adj[u][v] = adj[v][u] = i

    def merge(colors, a, b):
        low, high = sorted((colors[a], colors[b]))
        return tuple(low if c == high else c for c in colors)

    initial = tuple(range(1, len(edges) + 1))
    for (u, v), (s, t) in merges:
        initial = merge(initial, adj[u][v], adj[s][t])

    def four(u, v):
        # Join the endpoint edges u-p and q-v at a common neighbor r.
        # Excluding u, v and p=q is sufficient because there are no loops.
        return [(up, adj[p][r], adj[q][r], qv)
                for p, up in adj[u].items() if p != v
                for q, qv in adj[v].items() if q != u and q != p
                for r in adj[p].keys() & adj[q].keys() if r != u and r != v]

    def passes(colors, paths, avoid):
        # None requires an empty intersection over a nonempty family of
        # rainbow paths. -1 asks only for existence. An edge index asks
        # for a rainbow path avoiding the color of that edge.
        common = None
        for path in paths:
            seen = {colors[e] for e in path}
            if len(seen) != len(path):
                continue
            if avoid is not None:
                if avoid == -1 or colors[avoid] not in seen:
                    return True
            else:
                common = seen if common is None else common & seen
                if not common:
                    return True
        return False

    # Color identifications cannot repair a failed path test. Check each
    # nonedge as soon as its paths are available, starting with the ordinary
    # vertices (last in the labeling). Defer cycles until all tests pass.
    stats['nodes'] += 1
    tests = []
    for u in range(n - 1, 0, -1):
        for v in range(u):
            if v in adj[u]:
                continue
            paths = four(u, v)
            if not passes(initial, paths, None):
                return None
            tests.append((paths, None))

        two = [(up, adj[p][0]) for p, up in adj[u].items() if 0 in adj[p]]
        three = [(up, adj[p][q], qx)
                 for p, up in adj[u].items() if p != 0
                 for q, qx in adj[0].items() if q != u and q in adj[p]]
        if 0 in adj[u]:
            root_tests = [(two, adj[u][0]), (two + three, None)]
        else:
            root_tests = [(two, None), (three, -1)]
        for paths, avoid in root_tests:
            if not passes(initial, paths, avoid):
                return None
            tests.append((paths, avoid))

    cycles = set()
    for i, (u, v) in enumerate(edges):
        for path in four(u, v):
            cycles.add(tuple(sorted((*path, i))))
    tests.sort(key=lambda t: len(t[0]))

    def explore(colors, pending):
        # The current coloring has already passed every path test.
        alive = [p for p in pending if len({colors[e] for e in p}) == 5]
        if not alive:
            return dict(zip(edges, colors))
        # Every solution must identify two colors on the first rainbow
        # cycle. A cycle already killed stays nonrainbow in every branch.
        for a, b in combinations(alive[0], 2):
            child = merge(colors, a, b)
            stats['nodes'] += 1
            if all(passes(child, paths, avoid) for paths, avoid in tests):
                found = explore(child, alive[1:])
                if found:
                    return found
        return None

    return explore(initial, sorted(cycles))


def check_solver():
    # Two K4s joined at the root have nonedges across the cliques.
    edges = list(combinations(range(4), 2)) + list(combinations([0, 4, 5, 6], 2))
    assert solve(edges, [], Counter()) is not None
    # Making every root edge in the first clique the same color prevents
    # a path from 1 to 4 avoiding that color.
    forced = [((0, 1), (0, 2)), ((0, 1), (0, 3))]
    assert solve(edges, forced, Counter()) is None

    # K5 forces branching. Check all cycles independently on the result.
    coloring = solve(list(combinations(range(5), 2)), [], Counter())
    assert coloring is not None
    for order in permutations(range(1, 5)):
        walk = (0, *order, 0)
        assert len({coloring[min(u, v), max(u, v)]
                    for u, v in zip(walk, walk[1:])}) < 5


if __name__ == '__main__':
    check_solver()
    expected = {3: (1775, 99, 469), 4: (318900, 12199, 63079)}
    for length in (3,4):
        stats = Counter()
        for shapes in combinations_with_replacement(['three','four','star'], length):
            for edges,merges in candidates(shapes,stats):
                result = solve(edges,merges,stats)
                if result is not None:
                    raise AssertionError((shapes,result))
        observed = (stats['templates'], stats['after_choices'], stats['nodes'])
        assert observed == expected[length], (length, observed)
        print(5*length,dict(stats),flush=True)
