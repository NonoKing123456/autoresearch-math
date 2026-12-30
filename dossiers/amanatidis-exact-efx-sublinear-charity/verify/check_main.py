"""Run with python verify/check_main.py. Integer row scalings, no dependencies."""

from itertools import product
from math import isqrt


def check(w, initial, full, pool):
    goods = set().union(*full.values())
    assert set(initial) == set(w) == set(full)
    assert all(set(row) <= goods for row in w.values())
    for allocation, missing in [(initial, pool), (full, set())]:
        assigned = set().union(*allocation.values())
        assert assigned == goods - missing
        assert len(assigned) == sum(map(len, allocation.values()))
        for i, row in w.items():
            u = sum(row.get(x, 0) for x in allocation[i])
            assert u > 0
            for j, bundle in allocation.items():
                values = [row.get(x, 0) for x in bundle]
                assert sum(values) - min(values, default=0) <= u, (i, j, bundle)
    return goods


def sparse(L, extra=0, zeros=0):
    w, initial, full = {}, {}, {}
    pool = {('P', i) for i in range(L - 1)}
    for i in range(L):
        a, b, c = ('A', i), ('B', i), ('C', i)
        nxt = ('A', (i + 1) % L)
        w['s', i] = {a: 1, b: 1, c: 4}
        w['t', i] = {c: 10*L, nxt: 10*L-1, **dict.fromkeys(pool, 2)}
        initial['s', i], initial['t', i] = {a, b}, {c}
        full['s', i], full['t', i] = {c}, {nxt}
    for j in range(extra):
        x = ('X', j)
        w[x] = {x: 1}
        w['s', 0][x] = 10
        initial[x], full[x] = {x}, {x}
    for j in range(zeros):
        initial['s', 0].add(('Z', j))
        full['t', 0].add(('Z', j))
    full['t', 0].update(pool, [('B', i) for i in range(L)])
    goods = check(w, initial, full, pool)
    assert (len(w), len(goods)) == (2*L + extra, 4*L-1 + extra + zeros)
    return w, initial, goods


def mixed(q, t):
    L = q*q
    s = L + t
    k = s - 2*q - 2
    w, initial, full = {}, {}, {}
    pool = [('P', i) for i in range(k)]
    cls = [(-1, 0)] + [((i-1)//q, i % 2) for i in range(1, L)]
    assert len(set(cls)) == 2*q+1
    den = 1000*s
    big = 10**(L+1)
    for c in set(cls):
        w['d', c] = {('D', c): big}
        initial['d', c], full['d', c] = {('D', c)}, {('D', c)}
    for a in range(2):
        h = ('H', a)
        w['z', a] = {h: 1, **{('D', c): 2 for c in set(cls)}}
        initial['z', a], full['z', a] = {h}, {h}
    for i in range(s):
        a, nxt = ('A', i), ('A', (i+1) % s)
        if i < L:
            b1, b2 = ('B', i, 1), ('B', i, 2)
            w[i] = {a: den-20, nxt: den-15, b1: 10, b2: 10,
                    **dict.fromkeys(pool, 16)}
            eta = 10**(L-1-i)
            w['d', cls[i]].update({nxt: big-eta, b1: 2*eta, b2: 2*eta})
            initial[i], full[i] = {a, b1, b2}, {nxt}
        else:
            b, c = ('B', i), ('C', i)
            w['s', i] = {a: 1, b: 1, c: 4}
            w[i] = {c: den, nxt: den-15, **dict.fromkeys(pool, 16)}
            initial['s', i], initial[i] = {a, b}, {c}
            full['s', i], full[i] = {c}, {nxt}
    w[0].update({('H', a): 2*den for a in range(2)})
    for i in range(L):
        full[L-2 if i < 2 else 0].update([('B', i, 1), ('B', i, 2)])
    full[0].update(('B', i) for i in range(L, s))
    slots = [i for i in range(s) if i not in (0, L-2)]
    assert len(slots) >= k
    for i, x in zip(slots, pool):
        full[i].add(x)
    goods = check(w, initial, full, set(pool))
    assert (len(w), len(goods)) == (L+2*t+2*q+3, 4*s+1)
    for i in range(L):
        group = [h for h in range(L) if cls[h] == cls[i]]
        assert max(group)-min(group) < q and len(group) <= q
        for h in group:
            if h <= i:
                forced = h + sum(j not in group for j in range(i+1, s))
                assert forced > k


def best_extension(w, initial, goods):
    """Enumerate all partial assignments, pruning only by valid upper bounds."""
    names = list(w)
    n = len(w)
    goods = sorted(goods, key=lambda x: -max(row.get(x, 0) for row in w.values()))
    val = [[w[i].get(x, 0) for x in goods] for i in names]
    floors = [sum(w[i].get(x, 0) for x in initial[i]) for i in names]
    remaining = [[sum(row[j:]) for j in range(len(goods)+1)] for row in val]
    best = len(goods) - sum(map(len, initial.values()))
    bundles = [[] for _ in names]
    own = [0]*n

    def search(j, missing):
        nonlocal best
        if missing >= best:
            return
        if any(own[i]+remaining[i][j] < floors[i] for i in range(n)):
            return
        if j == len(goods):
            for i, row in enumerate(val):
                for bundle in bundles:
                    vals = [row[x] for x in bundle]
                    if sum(vals)-min(vals, default=0) > own[i]:
                        return
            best = missing
            return
        for i in range(n):
            bundles[i].append(j)
            own[i] += val[i][j]
            search(j+1, missing)
            own[i] -= val[i][j]
            bundles[i].pop()
        search(j+1, missing+1)

    search(0, 0)
    return best


def four_agents():
    # Enumerate all 4**10 complete assignments once for both pool weights.
    best = {12: 9, 15: 9}
    rows = [[(30, 20, 40, 1, 1, 1, 1, 1)[(j-2*i) % 8] for j in range(8)]
            for i in range(4)]
    for owners in product(range(4), repeat=8):
        moved = sum(owner != j//2 for j, owner in enumerate(owners))
        bundles = [[j for j in range(8) if owners[j] == i] for i in range(4)]
        base = [sum(rows[i][x] for x in bundles[i]) for i in range(4)]
        for a, b in product(range(4), repeat=2):
            for p in best:
                own = [base[i] + p*((a == i)+(b == i)) for i in range(4)]
                if min(own) < 50 or moved >= best[p]:
                    continue
                def passes(i, j):
                    values = [rows[i][x] for x in bundles[j]] + [p]*((a == j)+(b == j))
                    return sum(values)-min(values, default=0) <= own[i]
                if all(passes(i, j) for i in range(4) for j in range(4)):
                    best[p] = moved
    assert best == {12: 4, 15: 1}
    print("Minimum transfers in four-agent test", best)


def parameters():
    for n in range(1, 401):
        for m in range(4*n+3):
            S = min(n, max(0, (m-n)//2), m//4)
            D = max(0, 2*S-n)
            upper = max(0, min(n-2, (m-n-1)//2, (2*m-n-4)//6, (m-3)//4))
            lower = max(0, min(n//2-1, (m-n-1)//2))
            if m <= 2*n:
                assert lower == upper
            if D >= 36:
                q = isqrt(D)-2
                L = q*q
                t = (n-L-2*q-3)//2
                extra = n-(L+2*t+2*q+3)
                assert t >= 0 and 4*(L+t)+1+extra <= m
                lower = L+t-2*q-2
            assert lower <= upper <= S
            assert max(0, S-lower-2)**2 <= 36*D


if __name__ == "__main__":
    parameters()
    print("Parameter bounds passed through n=400 and m=4n+2")
    for L, extra, zeros in product(range(2, 10), range(3), range(3)):
        sparse(L, extra, zeros)
    for q, t in product(range(4, 10), (0, 1, 2, 9, 25)):
        mixed(q, t)
    print("72 sparse and 30 mixed instances passed both allocation checks")
    for args in [(2, 0, 0), (2, 1, 0), (2, 0, 1), (2, 1, 2), (3, 0, 0), (3, 1, 1)]:
        assert best_extension(*sparse(*args)) == args[0]-1
    print("Exhaustive floor-preserving search passed on six sparse instances")
    four_agents()
