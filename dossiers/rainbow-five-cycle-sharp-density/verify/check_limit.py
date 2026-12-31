"""Local checks for Sections 8-11. Standard library only.

Losses are measured in half units. A state (k,f,d,t) records the total
incidences, external incidences, D deductions and T deductions at one
vertex. Neither the finite models nor their cutoffs enter the proof.
"""
from itertools import combinations, product
from collections import Counter


def accounts():
    for k, l in product(range(40), repeat=2):
        supply = 10*k + 5*l - 18
        if k+l >= 10:
            assert supply >= 8*k
        if k >= 2:
            if (k,l) == (2,0):
                assert supply == 2
            else:
                assert 2*supply >= 7*k
                assert supply >= 4*(k-1)
                if supply < 4*k:
                    assert (k,l) == (2,1)


def states(k, indirect):
    for f in range(k+1):
        yield k, f, 0, 0
        if k-f >= 2:
            yield k, f, 2, 0
        for t in range(1, min(k-f, 2 if indirect else 1)+1):
            yield k, f, 0, t


def check_triples(indirect):
    # True tests the length-two argument in Section 11. False checks
    # an additional variant giving a full unit to one T incidence when
    # each losing vertex itself has an external incidence.
    accepted = Counter()
    minimum = {}
    for i, j, h in product(range(1, 11), range(11), range(1, 11)):
        k = i+j+h
        if j == 1 or not 4 <= k <= 10:
            continue
        for left, center, right in product(*(states(r, indirect) for r in (i,j,h))):
            tree = left, center, right
            f = sum(v[1] for v in tree)
            d = sum(v[2] for v in tree)
            t = sum(v[3] for v in tree)
            if not d+t or not f:
                continue
            if any(v[2]+v[3] and not v[1] and
                   not (indirect and any(w[1] for j0, w in enumerate(tree)
                                         if abs(i0-j0) == 1))
                   for i0, v in enumerate(tree)):
                continue
            if left[2] or right[2]:
                if center[2]+center[3] or j < 2:
                    continue
                if k < (7 if left[2] and right[2] else 6):
                    continue
            if center[2] and j < 3:
                continue
            if indirect and center[2]+center[3] and sum(center[1:]) == j:
                # Every singly incident losing leaf would need to have
                # the same source as the center. A T source has two choices.
                singles = sum(v[0] == 1 and v[3] > 0 for v in (left, right))
                if singles and (center[2] or singles+center[3] > 2):
                    continue
            total = 2*(k+f) - 2*d - (1 if indirect else 2)*t
            assert total >= 8, (tree, total)
            cls = 'D-center' if center[2] else 'D-leaf' if d else 'T only'
            accepted[cls] += 1
            minimum[cls] = min(total, minimum.get(cls, total))
    print('Indirect marks' if indirect else 'Direct marks', dict(accepted),
          'minima in half units', minimum)


def rooted_cliques():
    # Verify both root conditions and (R) literally on four joined cliques.
    graph = {0: {}}

    def edge(a, b, color):
        graph.setdefault(a, {})[b] = graph.setdefault(b, {})[a] = color

    for offset, size in enumerate((3,4,3,4)):
        start = len(graph)
        for i in range(size):
            edge(0, start+i, 10*offset + i + 1)
        for i,j in combinations(range(size), 2):
            edge(start+i, start+j, 10*offset + 4 + (i ^ j))

    def routes(a, b, length):
        def extend(u, visited, colors):
            if u == b or len(colors) == length:
                if u == b and len(colors) == length:
                    yield colors
                return
            for v, c in graph[u].items():
                if v not in visited and c not in colors:
                    yield from extend(v, visited | {v}, colors | {c})
        return list(extend(a, {a}, set()))

    for v in graph[0]:
        two = routes(v, 0, 2)
        assert two and not set.intersection(*two)
    for a,b in combinations(graph, 2):
        options = routes(a, b, 4)
        if b in graph[a]:
            assert all(graph[a][b] in cs for cs in options)
        else:
            assert options and not set.intersection(*options)
    print('Joined padding cliques:', len(graph), 'vertices, passed')


def cross_cases():
    # A vertex has sets of possible root-path lengths before and after
    # one color is forbidden. Enumerate every abstract pattern consistent
    # with Section 8, with the forbidden color on the first side only.
    lengths = [set(j+1 for j in range(3) if i & (1 << j)) for i in range(8)]
    count = 0
    for before, after, other in product(lengths, repeat=3):
        if not after <= before or 2 not in before or 2 not in other:
            continue
        if not (other & {1,3}):
            continue
        if 1 in before:
            if not (after & {2,3}) or (1 not in after and 2 not in after):
                continue
        elif 3 not in before or 2 not in after:
            continue
        assert any(p+q == 4 for p in after for q in other)
        count += 1
    print('Abstract cross-pair patterns:', count)


def path_checks():
    # Local proof for a singly incident leaf with a different source
    # at its center. v may be single or double. Ordinary vertices at s
    # connect outside the source and outside the receiving triple.
    cases = 0
    for extra in ('', 'vd di', 'vd dz', 'wd di', 'wd dz'):
        for y in 'iz':
            edges = ('va aw vx ax wx vb bt tx st sz sx zx wc c'+y+
                     ' ix sj jk kx mA An mx Ax nx '+extra).split()
            g = {}
            for a,b in edges:
                g.setdefault(a,set()).add(b)
                g.setdefault(b,set()).add(a)

            def paths(a,b,omit):
                banned = {frozenset(e) for e in omit.split()}
                def step(path):
                    if len(path)==5:
                        if path[-1]==b:
                            yield path
                        return
                    for v in g[path[-1]]:
                        if v not in path and frozenset((v,path[-1])) not in banned:
                            yield from step(path+v)
                return set(step(a))
            assert paths('t','a','ts') == {'tbvxa'}
            assert paths('t','A','ts') == {'tbvxA'}
            assert paths('w','b','ax tx') == {'wxstb'}
            assert not paths('b','z','bv sx')
            cases += 1
    print('Distinct-source route cases:', cases)


if __name__ == '__main__':
    accounts()
    check_triples(True)
    check_triples(False)
    rooted_cliques()
    cross_cases()
    path_checks()
