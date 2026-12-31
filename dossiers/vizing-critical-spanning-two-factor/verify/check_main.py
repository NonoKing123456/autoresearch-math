"""Independent finite sanity checks for Parts A-C. Standard Python 3 only."""

from itertools import combinations, product
from fractions import Fraction


def colorable(n, edges, d):
    """Backtracking for edge coloring with a palette of d colors."""
    used = [0] * n
    pool = list(edges)

    def search():
        if not pool:
            return True
        edge = max(pool, key=lambda e: (used[e[0]] | used[e[1]]).bit_count())
        x, y = edge
        pool.remove(edge)
        mask = ((1 << d) - 1) & ~(used[x] | used[y])
        while mask:
            c = mask & -mask
            used[x] |= c
            used[y] |= c
            if search():
                return True
            used[x] ^= c
            used[y] ^= c
            mask ^= c
        pool.append(edge)
        return False

    return search()


def factor(n, edges):
    for sub in combinations(edges, n):
        degree = [0] * n
        for u, v in sub:
            degree[u] += 1
            degree[v] += 1
        if all(x == 2 for x in degree):
            return True
    return False


def check_barriers(n, edges, degrees, d):
    """Enumerate independent and nonindependent candidates, smallest T first."""
    V = set(range(n))
    adj = [{y for y in V if (min(x, y), max(x, y)) in edges} for x in V]
    for size in range(1, n + 1):
        found = False
        for tv in combinations(V, size):
            T = set(tv)
            internal = sum(len(adj[x] & T) for x in T) // 2
            for s in range(size - internal):
                for sv in combinations(V - T, s):
                    S = set(sv)
                    U = V - S - T
                    parts = []
                    while U:
                        C = {U.pop()}
                        queue = list(C)
                        while queue:
                            new = adj[queue.pop()] & U
                            U -= new
                            C |= new
                            queue.extend(new)
                        k = sum(len(adj[x] & T) for x in C)
                        c = sum(d - len(adj[x] & C) for x in C)
                        parts.append((C, k, c))
                    b = sum(k // 2 for C, k, c in parts)
                    value = s - size + internal + b
                    if value >= 0:
                        continue
                    found = True
                    assert value == -1 and internal == 0
                    assert all((not k or k % 2) and all(len(adj[x] & C) <= 1 for x in T)
                               for C, k, c in parts)
                    D = n * d - 2 * len(edges)
                    assert D == (d * (size - s) + sum(len(adj[x] & S) for x in S)
                                 + 2 * sum(d - degrees[x] for x in S)
                                 + sum(c - 2*k for C, k, c in parts))
        if found:
            return
    raise AssertionError((n, edges))


def small_graphs():
    total = critical = no_factor = 0
    for n in range(3, 7):
        pairs = list(combinations(range(n), 2))
        for count in range(n, len(pairs) + 1):
            for edges in combinations(pairs, count):
                degrees = [0] * n
                for u, v in edges:
                    degrees[u] += 1
                    degrees[v] += 1
                if min(degrees) < 2:
                    continue
                total += 1
                d = max(degrees)
                ok = factor(n, edges)
                if not ok:
                    no_factor += 1
                    check_barriers(n, edges, degrees, d)
                if colorable(n, edges, d):
                    continue
                if all(colorable(n, edges[:i] + edges[i+1:], d) for i in range(count)):
                    critical += 1
                    assert ok, (n, edges)
    assert critical and no_factor
    print("labeled graphs, minimum degree >=2:", total, "critical:", critical,
          "factor failures checked against barriers:", no_factor)


def budgets(d):
    """Possible even-order lists up to 2d. Omit links and charge e(S)+D_S separately."""
    choices = []
    for k in [0] + list(range(1, 2*d + 2, 2)):
        for odd in (0, 1):
            low = max(k, 2, odd*d)
            high = d + 2*k - d*(k//2)
            for c in range(low, high+1):
                if (c-d*odd) % 2 or (k, c) == (1, 2):
                    continue
                cost = d*(k//2) + c - 2*k
                assert cost > 0
                choices.append((cost, k, c, odd))

    flip_cost = min(cost for cost,k,c,odd in choices if (k//2 + odd) % 2)

    def rec(start, left, b, parity, blocks):
        if (1+b-parity) % 2 and left < flip_cost:
            return
        if (1+b-parity) % 2 == 0:
            for extra in range(0, left+1, 2):
                yield (2*d-left+extra, b, extra, blocks)
        for i in range(start, len(choices)):
            cost, k, c, odd = choices[i]
            if cost <= left:
                yield from rec(i, left-cost, b+k//2, parity+odd, blocks+((k,c,odd),))

    return set(rec(0, d, 0, 0, ()))


def check_budgets():
    for d in range(4, 101):
        odd = (1, d, 1)
        even = (3, 4, 0)
        expected = set()
        for b, block in enumerate((odd, even)):
            k, c, parity = block
            expected.add((2*d-2, b, 0, (block,)))
            expected.add((2*d, b, 2, (block,)))
            expected.add((2*d, b, 0, ((k,c+2,parity),)))
            for other in ((0,2,0), (1,4,0)):
                expected.add((2*d, b, 0, tuple(sorted((block,other)))))
        expected.add((2*d, 0, 0, ((0,d,1),)))
        if d == 4:
            expected.add((8, 1, 0, ((1,4,1), (3,4,1))))
            expected.add((8, 2, 0, ((3,4,0), (3,4,1))))
            expected.add((8, 2, 0, ((5,6,1),)))
        if d == 5:
            expected.add((10, 2, 0, ((5,5,1),)))
        actual = budgets(d)
        assert actual == expected, (d, expected ^ actual)
    print("even-order budgets agree for d = 4..100")


def pairings(items):
    if not items:
        yield ()
        return
    for j in range(1, len(items)):
        for rest in pairings(items[1:j]+items[j+1:]):
            yield ((items[0],items[j]),) + rest


def canonical(word):
    names = {}
    return tuple(names.setdefault(x,len(names)) for x in word)


def kind(w):
    l, r = w[:3], w[3:]
    if len(set(w)) == 1:
        return "A"
    if len(set(w)) == 2:
        return "C" if len(set(r)) == 1 else "D" if len(set(l)) == 1 else "B"
    return "F" if len(set(l)) == 3 else "E"


def switch_check():
    words = {canonical(w) for w in product(range(3), repeat=6)
             if all(w.count(c)%2 == 0 for c in range(3))}
    assert [sum(kind(w) == k for w in words) for k in "ABCDEF"] == [1,9,3,3,9,6]
    # Largest family avoiding B and odd rainbow permutations under path switches.
    # With all B forbidden, A,C,D must disappear. Even F forces the matching E.
    def even(w):
        p = [w[3:].index(i) for i in w[:3]]
        return sum(x > y for x,y in combinations(p,2)) % 2 == 0

    family = {w for w in words if kind(w) != "B" and (kind(w) != "F" or even(w))}
    def witnesses(w, a, b):
        active = tuple(i for i, t in enumerate(w) if t in (a,b))
        for parts in pairings(active):
            orbit = set()
            for mask in range(1 << len(parts)):
                v = list(w)
                for j, pair in enumerate(parts):
                    if mask & (1 << j):
                        for i in pair:
                            v[i] = a+b-v[i]
                orbit.add(canonical(v))
            if orbit <= family:
                yield orbit
    while True:
        ok = {w for w in family if all(any(witnesses(w,a,b))
                                      for a,b in combinations(range(4),2))}
        if ok == family:
            break
        family = ok
    assert len(family) == 12 and {kind(w) for w in family} == {"E","F"}
    for w in family:
        if kind(w) == "F":
            for a,b in combinations(range(3),2):
                for orbit in witnesses(w,a,b):
                    assert {kind(v) for v in orbit} == {"E","F"}
    print("six-position types and residual switch family checked")


def thresholds():
    for d in range(4, 101):
        for f in range(4):
            if f == 3:
                # All ports deficient cannot receive a nonport assignment.
                assert 2*d-f > 0
                continue
            k = (2*d-f + (3-f)-1)//(3-f)
            assert (k == 3) == (d == 4 and f == 0)
            assert k >= 3
            extra = d-1 - (2*k)//(k-1)
            assert extra >= (0 if k == 3 else d-3)
            lower = 2*(2*d*(d-1)-f+extra) + 2 + max(6, d+1)
            assert lower >= 4*d*d-d-7
            if k == 3:
                assert lower == 56
    print("port counts and first order bound checked for d = 4..100")
    for d in range(4, 101):
        for s in range(3, 32, 2):
            block = 2*sum((d-3)**j for j in range(s+1))
            link = 2*sum((d-2)**j for j in range(s+1))
            leaves = (d-2)*(d-3)**(s-1)
            assert link-2 >= 2*leaves
            girth_bound = 4*d*d-4*d-2 + block + 2*leaves
            if s == 3:
                print_bound = 4*d*d-4*d-2 + 2*(1+(d-3)+(d-3)**2+(2*d-5)*(d-3)**2)
                assert girth_bound == print_bound
    print("girth bounds checked for d = 4..100, odd s = 3..31")
    for d in range(8, 10001):
        k0 = (2*d+2)//3
        F = Fraction(k0*(d-3)**3-(d-1)**3,k0-1)
        assert F > 0
        assert d*(d*(d-1)-4-d) >= 6*(d-1)**2
        for f in range(3):
            k = (2*d-f+2-f)//(3-f)
            assert k >= k0
            assert (k-1)*F <= k*(d-3)**3-(d-1)**3
        if d <= 100:
            for lam in range(1, d+1):
                block = 1 + Fraction(d*(d-1)-12, lam)
                link = 1 + Fraction(d*(d-1)-4, lam)
                bound = 4*d*d-4*d-1 + (d*(d-1)-12 + 2*F/d)/lam
                for links in (0, 1, 3):
                    m = (F - 3*links*(d-1)**2)/(d*lam)
                    P = 2*d*(d-1) - 2 - links + m
                    assert 2*P+2+block+links*link >= bound
        if d in (8, 16, 32, 64):
            bound = 4*d*d-4*d-1 + d*(d-1)-12 + 2*F/d
            print("d =",d,"C4-free threshold",bound,"general threshold",4*d*d-d-7)


if __name__ == "__main__":
    small_graphs()
    check_budgets()
    switch_check()
    thresholds()
