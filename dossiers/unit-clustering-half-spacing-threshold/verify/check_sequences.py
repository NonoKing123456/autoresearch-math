"""Exercise the certified choices on concrete sites. One original unit is 4 ticks."""
from functools import cache
from itertools import permutations
from random import Random

from check_main import accept, at, empty, fill, moves


@cache
def choose(A, B, g, h):
    for trial, (attach, dest) in moves(A, B, g, h):
        z = accept(trial)
        if z:
            return z, attach, dest
    raise AssertionError("no move")


def offline(points):
    bound = None
    n = 0
    for p in points:
        if bound is None or p > bound:
            n += 1
            bound = p + 4
    return n


def play(stream):
    # Component records contain the certificate row and the two pending gaps.
    components = {}
    rules = {}
    owner = {}
    clusters = []
    for p in stream:
        X = max((x for x in components if x[1] < p), default=None)
        Y = min((x for x in components if x[0] > p), default=None)
        inside = [x for x in components if x[0] < p < x[1]]
        cluster = None
        if inside:
            span, = inside
            z, pending = components[span]
            gap = (p-2, p+2)
            if gap in pending:
                side = pending.index(gap)
                cluster = owner[span[side]]
                z = accept(fill(z, side))
                pending[side] = None
            else:
                rule = rules.pop(gap)
                if rule[1]:
                    cluster = rule[0]
                    rule[1] -= 1
        else:
            if X and p-X[1] > 4:
                X = None
            if Y and Y[0]-p > 4:
                Y = None
            sides = X, Y
            span = X[0] if X else p, Y[1] if Y else p
            data = [components.pop(x) if x else (empty,[None,None]) for x in sides]
            endpoints = [X[1] if X else None, Y[0] if Y else None]
            codes = [0 if x is None else 1 if abs(x-p)==2 else 2 for x in endpoints]
            inner = [data[i][0][2-i] for i in (0,1)]
            z, a, dest = choose(data[0][0], data[1][0], *codes)
            if a != 2:
                cluster = owner[endpoints[a]]
            current = len(clusters) if cluster is None else cluster
            # Reconstruct the lists of holes using actual coordinates.
            ids = [owner.get(x) for x in endpoints] + [current]
            room = [(0,1,2,2,1)[t] for t in inner] + [2]
            if a != 2:
                room[2] = int(room[a]==2 and codes[a]==1)
                room[a] = 0
            lists = [[],[],[]]
            pending = [None,None]
            for i in (0,1):
                old = data[i][1][1-i]
                if old:
                    lists[2 if a==i else i].append(old)
                if codes[i]==2:
                    gap = tuple(sorted((p,endpoints[i])))
                    if a==i:
                        rules[gap] = [current,1]
                    elif dest[i]==-1:
                        rules[gap] = [None,0]
                    else:
                        lists[dest[i]].append(gap)
            for i in (0,1):
                if data[i][0][0]==3:
                    pending[i] = data[i][1][i]
                elif z[1+i]>=3:
                    slot = 2 if not sides[i] or a==i else i
                    pending[i], = lists[slot]
                    lists[slot] = []
            for i in range(3):
                rule = [ids[i], room[i]]
                for gap in lists[i]:
                    rules[gap] = rule
        if cluster is None:
            cluster = len(clusters)
            clusters.append([])
        owner[p] = cluster
        clusters[cluster].append(p)
        assert max(clusters[cluster])-min(clusters[cluster]) <= 4
        for i in (0,1):
            if pending[i] and z[i+1]<3:
                rules[pending[i]] = [owner[span[i]],1]
                pending[i] = None
            assert bool(pending[i]) == (z[i+1]>=3)
        components[span] = z, pending
        W = sorted(x for x in owner if span[0]<=x<=span[1])
        used = len({owner[x] for x in W})
        assert 2*used <= 3*offline(W)
        for i in range(3):
            for j in range(3):
                if i+j>len(W) or i==2 and W[1]-W[0]!=2 or j==2 and W[-1]-W[-2]!=2:
                    continue
                assert at(z,0,0)[3*i+j] <= 3*offline(W[i:len(W)-j])-2*used
        assert 2*len(clusters) <= 3*offline(sorted(owner))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    for seq in permutations(range(0,14,2)):
        play(seq)
    rng = Random(1977)
    for k in range(1000):
        seq = [0]
        for _ in range(59):
            seq.append(seq[-1]+(2 if k%2 else rng.choice([2,2,2,3,4,5])))
        rng.shuffle(seq)
        play(seq)
    print("All prefixes passed for 5040 grid permutations and 1000 shuffled 60-site inputs.")
