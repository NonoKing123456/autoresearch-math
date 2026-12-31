"""Regression checks for the shared ordinary vertex and the new 8+4 split.

Run with Python 3, using only the standard library. The path checks use
uncolored necessary conditions, with specified edges removed when forbidden.
"""
from itertools import product, permutations


def graph(edges):
    g = {}
    for u, v in edges:
        g.setdefault(u, set()).add(v)
        g.setdefault(v, set()).add(u)
    return g


def routes(g, u, v, omit=""):
    excluded = {frozenset(e) for e in omit.split()}

    def extend(path):
        if len(path) == 5:
            if path[-1] == v:
                yield path
            return
        if path[-1] != v:
            for y in g[path[-1]]:
                if y not in path and frozenset((path[-1], y)) not in excluded:
                    yield from extend(path + y)

    return set(extend(u))


def check_shared():
    g = graph("va aw ts sz vx ax wx tx sx zx vb bt wd dz wc cp ze eq px qx".split())
    assert "vxzst" in routes(g, "v", "t", "ax tx")
    # A chosen vertex meeting another path must meet a leaf with
    # doubly incident opposite leaf by (2). A single incidence chooses back.
    counts = [(1, 1), (1, 2), (2, 1)]
    surviving = []
    for left, right in product(counts, repeat=2):
        if right[1] == 1 or (right[0] == 1 and left[1] == 1):
            continue
        surviving.append((left, right))
        shared = [6 if side == (1, 2) else 8 if side == (2, 1) else 10
                  for side in [left, right]]
        assert sum(shared) == 12
        for value in shared:
            assert value + 8 + 6 == 20
    assert surviving == [((1, 2), (1, 2))]
    print("Shared choices:", surviving)


def check_leaf():
    base = "va aw vx ax wx vb wc cu ux sx zx us sz xp xq pq si ip zj jp".split()
    # v's unique ordinary neighbor cannot meet s by (1) or meet u
    # by its incidence count. w's spare connector can meet either s or z.
    # Include external endpoints p,q, also allowing coincident ends.
    cases = 0
    for t, y, k in product("zpq", "szpq", range(3)):
        g = graph(base + ["b"+t, "wd", "d"+y] +
                  [e for h in "fg"[:k] for e in ("s"+h, h+"z")])
        assert routes(g, "u", "a", "us") == {"ucwxa"}
        assert routes(g, "v", "c", "ax ux") == {"vxsuc"}
        assert routes(g, "c", "z", "sx wc") == {"cus"+h+"z" for h in "fg"[:k]}
        cases += 1
    # Normalize the four different colors of uc, cw, wx, us.
    L, Y, W, R = range(4)
    possible = {S for S in range(5) if S != W and len({S, R, L}) == 3
                and len({S, R, L, Y, W}) < 5}
    assert possible == {Y}
    print("Single leaf route cases:", cases, "forced S = Y")


def check_payments():
    # A state is a sorted tuple of ordinary payments at a vertex.
    states = []
    for k in range(1, 16):
        states.extend([(6,)*k, (4,) + (6,)*(k-1)])
        if k >= 2:
            states.append((2, 2) + (6,)*(k-2))
    totals = [[], [], []]
    for u, z in product(states, repeat=2):
        if len(u+z) > 15:
            continue
        if len(u+z) >= 4 and 2 not in u+z:
            totals[0].append(sum(u+z))
        for s in states:
            if len(s) < 2 or s == (2, 2) or len(u+s+z) > 15:
                continue
            if min(s) == 6:
                totals[1].append(sum(u+s+z))
            elif 2 not in u+z:
                if any(a == (4,) and 6 not in b for a, b in permutations((u, z))):
                    continue
                totals[2].append(sum(u+s+z))
    assert list(map(min, totals)) == [20, 20, 20]
    # Any underpaid tree of order four has just one occupied vertex or none.
    assert min(map(sum, states)) == 4
    assert {p for p in states if sum(p) < 8} == {(4,), (6,), (2, 2)}
    print("Triples by center (bare, unreduced, reduced):", list(map(len, totals)))
    print("Minimum receipts:", list(map(min, totals)))


if __name__ == "__main__":
    check_shared()
    check_leaf()
    check_payments()
