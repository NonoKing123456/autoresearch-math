"""Exact finite checks of the block and jump identities in Sections 4, 8, 9."""

from collections import Counter
from functools import lru_cache
from itertools import product


ZERO = (0, 0, 0)
N = tuple(tuple(sign if axis == i else 0 for i in range(3))
          for axis in range(3) for sign in (-1, 1))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


@lru_cache(None)
def neighbors(x):
    return frozenset(add(x, e) for e in N)


def walk(word):
    path = [ZERO]
    for step in word:
        path.append(add(path[-1], step))
    return path


def boundary(sites):
    return {x for x in sites if neighbors(x) - sites}


def pair(sites):
    return len(sites), len(boundary(sites))


def check_jumps(path):
    sites = set()
    before = set()
    for x in path:
        sites.add(x)
        after = boundary(sites)
        assert (after ^ before) <= neighbors(x) | {x}
        assert abs(len(after) - len(before)) <= 7
        before = after


def check_intervals(path):
    # Compute each merge loss from the common sites and the newly interior
    # sites. This tests the signed boundary loss separately from telescoping.
    n = len(path) - 1
    prefixes = [set(path[:i+1]) for i in range(n+1)]
    values = [pair(s) for s in prefixes]

    @lru_cache(None)
    def contribution(u, v):
        left, right = prefixes[u], set(path[u:v+1])
        a, b = boundary(left), boundary(right)
        lost = len(a & b) + len((a | b) - boundary(prefixes[v]))
        return len(right) - len(left & right), len(b) - lost

    for start in range(n):
        for end in range(start+1, n+1):
            for k in range(1, end-start+1):
                cuts = [start + p*(end-start)//k for p in range(k+1)]
                terms = [contribution(u, v) for u, v in zip(cuts, cuts[1:])]
                for i in (0, 1):
                    assert sum(t[i] for t in terms) == values[end][i] - values[start][i]


def check_pairing(n, h):
    blocks = [(u, min(n, u+h)) for u in range(0, n, h)]
    d = h
    while len(blocks) > 1:
        assert len(blocks)//2 <= n//d
        assert all(v-u == d for u, v in blocks[:-1])
        assert 0 < blocks[-1][1] - blocks[-1][0] <= d
        next_round = []
        for i in range(0, len(blocks)-1, 2):
            u, middle = blocks[i]
            assert middle == blocks[i+1][0]
            next_round.append((u, blocks[i+1][1]))
        if len(blocks) % 2:
            next_round.append(blocks[-1])
        blocks = next_round
        d *= 2
    assert blocks == [(0, n)]


def check_fourth(left, right):
    # Five coefficients suffice to identify a polynomial of degree at most four.
    # Use a common denominator for both means to keep all arithmetic integral.
    for a in range(-2, 3):
        def centered(hist, other_size):
            size = sum(hist.values())
            total = sum((b-a*v)*n for (v, b), n in hist.items())
            return [(other_size*(size*(b-a*v)-total), n)
                    for (v, b), n in hist.items()]

        l, r = sum(left.values()), sum(right.values())
        x, y = centered(left, r), centered(right, l)
        joint = sum((s+t)**4*i*j for s, i in x for t, j in y)
        separate = r*sum(s**4*i for s, i in x) + l*sum(t**4*j for t, j in y)
        mixed = 6*sum(s*s*i for s, i in x)*sum(t*t*j for t, j in y)
        assert joint == separate + mixed


if __name__ == "__main__":
    for n in range(1, 514):
        for power in range(n.bit_length()):
            check_pairing(n, 2**power)

    laws = []
    for n in range(1, 6):
        hist = Counter()
        for word in product(N, repeat=n):
            path = walk(word)
            check_jumps(path)
            hist[pair(set(path))] += 1
            if n == 4:
                check_intervals(path)
        laws.append(hist)
    for n in range(2, 11):
        check_fourth(laws[n//2-1], laws[n-n//2-1])

    # Short walks have no interior. Include a tour surrounding the origin,
    # plus a product law with both boundary and volume varying.
    star = tuple(step for e in N for step in (e, tuple(-a for a in e)))
    straight = (N[0],)*12
    backtrack = (N[0], N[1])*6
    assert pair(set(walk(star))) == (7, 6)
    custom = Counter(pair(set(walk(w))) for w in (star, straight, backtrack))
    check_fourth(custom, custom)
    check_fourth(custom, laws[-1])
    for w in (star, star + straight[:3], backtrack[:3] + star):
        check_jumps(walk(w))
        check_intervals(walk(w))
    print("Passed dyadic pairing through n=513, sequential merges, jumps and fourth moments.")
