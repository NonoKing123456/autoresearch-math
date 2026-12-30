"""Finite combinatorial checks of Appendix C.2 and C.4. Use Python 3."""
from collections import defaultdict
from fractions import Fraction
from itertools import product


def require(condition, data):
    if not condition:
        raise AssertionError(data)


# Use (x, y, z) order throughout the polygon check.
def mixed_paths(path, limit):
    x = path[-1][0]
    if x == max(p[0] for p in path):
        yield path
    if len(path) <= limit:
        for axis, step in product(range(3), (-1, 1)):
            p = list(path[-1])
            p[axis] += step
            p = tuple(p)
            if p[1] >= 0 and p not in path:
                yield from mixed_paths(path + (p,), limit)


def polygon_check():
    groups = defaultdict(list)
    for path in mixed_paths(((0, 0, 0),), 3):
        u = path[-1][0]
        groups[path[-1]].append(tuple((x-u, y, z) for x, y, z in path))
    count = 0
    by_arcs = {}
    for displacement, paths in groups.items():
        seen = set()
        for p, q, r, s in product(paths, repeat=4):
            cycle = (p + tuple((1-x, y, z) for x, y, z in reversed(q))
                     + tuple((1-x, -1-y, z) for x, y, z in r)
                     + tuple((x, -1-y, z) for x, y, z in reversed(s)))
            require(len(set(cycle)) == len(cycle), cycle)
            edges = tuple(zip(cycle, cycle[1:] + cycle[:1]))
            require(all(sum(abs(a-b) for a, b in zip(i, j)) == 1
                        for i, j in edges), cycle)
            key = frozenset(frozenset(e) for e in edges)
            require(key not in seen, (displacement, cycle))
            seen.add(key)
            # Compare unoriented edge sets modulo translation against pairs
            # of padded x-bridge step strings.
            origin = min(cycle)
            normalized = tuple(tuple(a-b for a, b in zip(i, origin))
                               for i in cycle)
            start = normalized.index((0, 0, 0))
            v = normalized[start:] + normalized[:start]
            stop = v.index(max(v))
            arcs = (v[:stop+1], (v[0],) + v[stop:][::-1])
            padded = []
            for arc in arcs:
                x, y, z = arc[-1]
                a = ((-1, 0, 0),) + arc + ((x+1, y, z),)
                require(all(-1 < i[0] <= x+1 for i in a[1:]), a)
                padded.append(tuple(tuple(j-k for j, k in zip(b, c))
                                    for c, b in zip(a, a[1:])))
            pair = tuple(sorted(padded))
            polygon = frozenset(frozenset(e) for e in zip(v, v[1:] + v[:1]))
            require(by_arcs.setdefault(pair, polygon) == polygon, pair)
            count += 1
    print("mixed quadruples checked", count, "polygon classes", len(by_arcs))


def boundary_check():
    # Even include x-coordinate strings with no self-avoiding realization.
    # r=8 and a single turn step give test endpoints 1 and 5 within B.
    total = positive = 0
    for steps in product((-1, 0, 1), repeat=9):
        levels = [0]
        for step in steps:
            levels.append(levels[-1]+step)
        if min(levels[1:]) <= 0 or max(levels) != levels[-1]:
            continue
        cuts = [v for v in range(1, 9) if max(levels[:v+1]) == levels[v]
                and min(levels[v+1:]) > levels[v]]
        for i in (0, 1, 2):
            j = i+4
            if any(2 <= v < 4 for v in cuts):
                require(levels[j] > levels[i], (levels, i, cuts))
                positive += 1
            total += 1
    require(0 < positive < total, "need examples with and without a renewal")
    print("bridge segments checked", total, "forced positive", positive)


def renewal_check():
    # Compute avoidance of [a,2a) directly by conditioning on each next
    # length. Include exact landings at a and 2a and lengths just above a.
    cases = 0
    for r in (8, 64, 512):
        a = r//4
        for support in ((1,), (a,), (2*a,), (1, a, a+1, 2*a, 2*a+1)):
            law = [(n, Fraction(1, len(support))) for n in support]
            def cap(t):
                return sum(p*min(t, n) for n, p in law)
            avoid = [Fraction(int(t >= 2*a)) for t in range(4*a+2)]
            for t in reversed(range(a)):
                avoid[t] = sum(p*avoid[t+n] for n, p in law)
            tail = sum(p for n, p in law if n > a)
            bound = 2*a*tail / cap(a)
            require(avoid[0] <= bound <= 4*(cap(a)-cap(a//2))/cap(a),
                    (r, law, avoid[0], bound))
            if support in ((a,), (2*a,)):
                require(avoid[0] == int(support == (2*a,)), support)
            cases += 1
    print("forward renewal windows checked", cases)


def grid_check():
    # Scores scaled by 4 per scale give exact integer arithmetic.
    checked = 0
    for steps in ((1,), (-1,), (0,), (0, 1, -1, 1, -1, 0, 1, 1, 1)):
        levels = [0]
        for i in range(151):
            levels.append(levels[-1] + steps[i % len(steps)])
        for shift in range(64):
            scores = {}
            for s in range(shift-64, 193, 64):
                for l in range(s, s+64):
                    score = 1
                    for r in (8, 64):
                        offset = (l-shift) % r
                        i, j = l-offset+r//4, l-offset+3*r//4
                        sign = 0
                        if 0 <= i and j < len(levels):
                            sign = (levels[j] > levels[i]) - (levels[j] < levels[i])
                        bonus = int(offset < r//8) - int(offset >= 7*r//8)
                        factor = 4 + sign * bonus
                        # Reflection of A pairs opposite signs in the last eighth.
                        require(factor * (4 - sign * bonus) >= 15, (sign, bonus))
                        score *= factor
                    scores[l] = score
                require(sum(scores[l] for l in range(s, s+64)) == 16*64, (s, steps))
            partial = 0
            for d in range(193):
                partial += scores[d]
                require(partial <= 16*(d+1+2*64), (steps, shift, d))
                checked += 1
    print("shifted prefix bounds checked", checked)


if __name__ == "__main__":
    polygon_check()
    boundary_check()
    renewal_check()
    grid_check()
    print("ALL CHECKS PASSED")
