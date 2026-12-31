"""Reproduce the missing-pair comparison and Li's route test, standard library only."""
from collections import Counter
from functools import cache
from itertools import combinations, product
from math import factorial, prod


def cross(xs, ys):
    return {tuple(sorted((x, y))) for x in xs for y in ys}


# One-based positions. Each four-digit deletion concatenates two missing pairs.
A = set("12 23 34 45 15".split())
B = set("13 14 24 25 35".split())
K = A | B
P = cross(A, A) | {()}
rows = [
    ("I",    "34 45", "1414 1424 1435 2424 2435", 25),
    ("II",   "34 45", "1435 2435", 28),
    ("III",  "45",    "1435 2424 3535", 32),
    ("IV",   "45",    "1414 1435 3535", 32),
    ("V",    "45",    "1435 3535", 33),
    ("VI",   "45",    "1435 2424", 33),
    ("VII",  "45",    "1435", 34),
    ("VIII", "",      "1414 1424 2424 3535", 36),
    ("IX",   "",      "1414 1424 2424", 37),
    ("X",    "",      "2424 3535", 38),
    ("XI",   "",      "3535", 39),
    ("XII",  "",      "", 40),
]


def columns(kind):
    result = [31 ^ sum(1 << (int(i)-1) for i in pair) for pair in kind] or [31]
    for j in range(5):
        result.extend([1 << j] * (2 - sum(c >> j & 1 for c in result)))
    assert len(result) == 6
    return tuple(sorted(result))


slots = list(combinations(range(6), 2))
preserve = [[h for h, q in enumerate(slots) if p == q or set(p).isdisjoint(q)]
            for p in slots]


def pairings(mask):
    if not mask:
        yield ()
        return
    a = mask & -mask
    for b in (1, 2, 4, 8, 16):
        if a < b and b & mask:
            for tail in pairings(mask ^ a ^ b):
                yield (a+b,) + tail


@cache
def transition(s, k, block):
    t = list(s)
    for i in slots[k]:
        t[i] ^= block
    # Carry every preserved pair through the same stable sorting permutation.
    order = sorted(range(6), key=t.__getitem__)
    mapping = [slots.index(tuple(sorted(order.index(i) for i in slots[h])))
               for h in preserve[k]]
    return tuple(t[i] for i in order), tuple(mapping)


def route_test(relation):
    states = {columns(kind) for kind in relation}
    assert len(states) == len(relation)
    weight = {s: 720 // prod(factorial(n) for n in Counter(s).values()) for s in states}
    live = {}
    for s in states:
        options = []
        for k, (i, j) in enumerate(slots):
            options.append([p for p in pairings(s[i] ^ s[j])
                            if all(transition(s, k, block)[0] in states for block in p)])
        live[s] = set(product(*options))

    def supported(s, routes, available):
        for k, path_pairs in enumerate(routes):
            for block in path_pairs:
                target, mapping = transition(s, k, block)
                key = (target, mapping)
                if key not in available:
                    available[key] = {tuple(other[j] for j in mapping) for other in live[target]}
                if tuple(routes[i] for i in preserve[k]) not in available[key]:
                    return False
        return True

    sizes = []
    while True:
        sizes.append(sum(weight[s] * len(live[s]) for s in states))
        available = {}
        new = {s: {r for r in live[s] if supported(s, r, available)} for s in states}
        if new == live:
            if len(states) in (26, 30) and all(live.values()):
                assert len(sizes) == 1 and all(len(r) == 1 for r in live.values())
            return sizes, sum(bool(routes) for routes in live.values())
        live = new


def main():
    from check_main import (A as cycle, boundaries, caps, mask, orbit, pent, search2)
    index = {s:i for i, s in enumerate(boundaries(5))}
    candidates = set()
    cases = {}
    for name, excluded, removed, size in rows:
        left = cross(B, K - set(excluded.split())) - {(z[:2], z[2:]) for z in removed.split()}
        assert len(left) == size and not left & P
        cases[name] = left
        images = set(orbit(mask(index[columns(k)] for k in left)))
        assert not images & candidates
        assert len(images) == (10 if name in {'III','V','VI'} else 1 if name == 'XII' else 5)
        candidates.update(images)
    assert len(candidates) == 71
    assert candidates == {x for x, _ in search2(5, sorted(caps(5)), False, pent(cycle))}
    # Translate one-based i to i-1, with one additional rotation for IV.
    for name, F in [('IV', '13 23 24'), ('IX', '03 13'), ('XI', '24'), ('XII', '')]:
        offset = 2 if name == 'IV' else 1
        def move(pair):
            return ''.join(sorted(str((int(i)-offset) % 5) for i in pair))
        assert {tuple(sorted(map(move, k))) for k in cases[name]} == cross(
            set(map(move, B)), set(map(move, K)) - set(F.split()))
    U = (B - {'25'}) | {'45'}
    V = K - U
    from pathlib import Path
    lines = Path(__file__).with_name('xiii.txt').read_text(encoding='ascii').splitlines()
    assert lines[0]=='R' and lines[7]=='L' and len(lines)==18
    def read_rows(rows):
        return [() if z=='*' else tuple(sorted((z[:2],z[2:])))
                for line in rows for z in line.split()]
    right=read_rows(lines[1:7])
    left=read_rows(lines[8:])
    assert len(right)==26 and set(right)==cross(U,V)|{()}
    assert len(left)==30 and set(left[:15])==cross(U,U) and set(left[15:])==cross(A,A)
    assert Counter({k:v for k,v in Counter(left).items() if v>1})=={('45','45'):2}
    cases['XIII-L'] = set(left)
    cases['XIII-R'] = set(right)
    assert cases['XIII-L'] & cases['XIII-R'] == cross({'45'}, A - {'45'})
    assert (len(cases['XIII-L']), len(cases['XIII-R'])) == (29, 26)
    cases['pentagon'] = P
    cases['Y30'] = cross(B, B) | cross(A, A)
    cases['Y26'] = cross(B, A) | {()}
    assert ('13', '45') in cases['Y26'] - cases['XIII-R']
    expected = [24,24,24,32,32,24,32,24,37,32,39,40,10,12,16,30,26]
    assert len(cases)==len(expected)
    for (name, relation), goal in zip(cases.items(),expected):
        counts, surviving = route_test(relation)
        assert surviving==goal
        print(name, len(relation), counts, surviving, flush=True)
        if name == 'Y30':
            assert counts == [11700]
        if name == 'Y26':
            assert counts == [11520]
        assert (surviving == len(relation)) == (name in
            {'IV', 'IX', 'XI', 'XII', 'pentagon', 'Y30', 'Y26'})


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    main()
