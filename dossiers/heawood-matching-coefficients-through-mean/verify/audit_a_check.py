"""Independent exact audit. Run with python verify/audit_a_check.py."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations
from math import comb, gcd


P = (1, 21, 168, 644, 1218, 1050, 336, 24)


def graph(order, edges):
    adj = [set() for _ in range(order)]
    for x, y in edges:
        assert x != y and y not in adj[x]
        adj[x].add(y)
        adj[y].add(x)
    assert all(len(row) == 3 for row in adj)
    return tuple(tuple(sorted(row)) for row in adj)


def edges_of(adj):
    return [(x, y) for x, row in enumerate(adj) for y in row if x < y]


def heawood():
    # Point i is a nonzero binary vector. Lines are nonzero linear forms.
    return graph(14, ((i - 1, 6 + j) for i in range(1, 8) for j in range(1, 8)
                      if (i & j).bit_count() % 2 == 0))


def petersen():
    pairs = list(combinations(range(5), 2))
    return graph(10, ((i, j) for i, j in combinations(range(10), 2)
                      if set(pairs[i]).isdisjoint(pairs[j])))


def two_lifts(adj):
    # Relabel fibers to remove all switches on a spanning tree. The remaining
    # bits are independent. Distinct masks can still give isomorphic graphs.
    tree = set()
    seen = {0}
    stack = [0]
    while stack:
        x = stack.pop()
        for y in adj[x]:
            if y not in seen:
                seen.add(y)
                tree.add(tuple(sorted((x, y))))
                stack.append(y)
    edges = edges_of(adj)
    index = {e: i for i, e in enumerate(e for e in edges if e not in tree)}
    for mask in range(1 << len(index)):
        lifted = []
        for x, y in edges:
            twist = (mask >> index[x, y]) & 1 if (x, y) in index else 0
            for sheet in (0, 1):
                lifted.append((2*x + sheet, 2*y + (sheet ^ twist)))
        yield mask, graph(2 * len(adj), lifted)


def matchings(adj):
    # Evaluate at a power of two greater than the number of ALL edge subsets.
    # Each digit of the integer result is then an exact coefficient.
    n = len(adj)
    width = 3*n//2 + 1
    neighbors = [sum(1 << y for y in row) for row in adj]

    @cache
    def at(mask):
        if not mask:
            return 1
        x = mask & -mask
        rest = mask ^ x
        partners = neighbors[x.bit_length() - 1] & rest
        paired = 0
        while partners:
            y = partners & -partners
            partners ^= y
            paired += at(rest ^ y)
        return at(rest) + (paired << width)

    value = at((1 << n) - 1)
    at.cache_clear()
    digit = (1 << width) - 1
    return tuple((value >> (width*k)) & digit for k in range(n//2 + 1))


def paths_and_cycles(adj):
    cycles = Counter()
    paths = defaultdict(list)
    for start in range(len(adj)):
        def walk(v, occupied, length):
            for y in adj[v]:
                if y == start and length >= 2:
                    cycles[length + 1] += 1
                if length == 5 or occupied & (1 << y):
                    continue
                if y > start:
                    paths[start, y].append((length + 1, occupied ^ (1 << start)))
                walk(y, occupied | (1 << y), length + 1)
        walk(start, 1 << start, 0)
    assert all(count % (2*j) == 0 for j, count in cycles.items())
    return paths, {j: cycles[j] // (2*j) for j in range(3, 7)}


def check_bipartite_counts(adj, paths, c6, defect):
    counts = Counter()
    for routes in paths.values():
        for i, (a, first) in enumerate(routes):
            for j in range(i):
                b, second = routes[j]
                if first & second:
                    continue
                if a == b and a in (4, 5):
                    counts[2*a] += 1
                used = first | second
                for c, third in routes[:j]:
                    if a + b + c <= 11 and not (used & third):
                        counts[tuple(sorted((a, b, c)))] += 1
    # Each cycle of length 2h has h unordered opposite endpoint pairs.
    assert counts[8] % 4 == counts[10] % 5 == 0
    c8, c10 = counts[8]//4, counts[10]//5
    n = len(adj)
    assert 16*c8 <= 96*n - 36*c6 and 20*c10 <= 384*n - 72*c6
    t333, t244, t155, t335 = (counts[k] for k in
                              ((3, 3, 3), (2, 4, 4), (1, 5, 5), (3, 3, 5)))
    assert t333 <= 2*n and t244 >= 6*c6 - 6*n
    assert t155 <= 12*n and t335 <= 6*c6
    if defect:
        assert t335 <= 10*n
    return [1, 0, 0, 0, 0, 0, c6, 0, c8, 4*t333,
            c10 - 4*t244, 4*(t155 + t335)]


def transformed(m, n, k):
    # Coefficient by direct binomial substitution in the matching polynomial.
    return sum(m[i]*comb(n - 2*i, j)*(-2)**j*comb(n//2, k-i-j)
               for i in range(min(k+1, len(m)))
               for j in range(max(0, k-i-n//2), min(n-2*i, k-i)+1))


def multiply(f, g):
    out = [0]*(len(f) + len(g) - 1)
    for i, x in enumerate(f):
        for j, y in enumerate(g):
            out[i+j] += x*y
    return out


def power(f, q, kmax):
    # (f^q)' f = q f' f^q. Check divisions to catch truncation mistakes.
    assert f[0] == 1
    result = [1]
    for k in range(1, min(q*(len(f)-1), kmax)+1):
        numerator = sum(((q+1)*j-k)*f[j]*result[k-j]
                        for j in range(1, min(k+1, len(f))))
        value, remainder = divmod(numerator, k)
        assert remainder == 0 and value >= 0
        result.append(value)
    return result


def stability_samples(m, n, defect):
    for t in (Fraction(1, 2**15), Fraction(1, 19), Fraction(1, 5),
              Fraction(255, 1024), Fraction(1, 4)):
        z = t / (1 - 2*t)**2
        reference = sum(a*z**i for i, a in enumerate(P))**n
        observed = sum(a*z**i for i, a in enumerate(m))**14
        if defect:
            x = 14*defect*t**6/100
            # 1/(1-x) >= exp(x), so this is a sufficient rational certificate.
            assert 0 < x < 1 and reference*(1-x) > observed
        else:
            assert reference == observed


def compare(n, defective_poly, shared, expect_strict):
    total = n + 14*shared
    cutoff = 695*total//2308
    reference = power(P, total//14, cutoff)
    common = power(P, shared, cutoff)
    for k in range(cutoff+1):
        actual = sum(defective_poly[i]*common[k-i]
                     for i in range(max(0, k-len(common)+1),
                                    min(k+1, len(defective_poly))))
        gap = reference[k] - actual
        if expect_strict and k >= 6:
            assert gap > 0, (total, k, gap)
        elif k <= 4 or not expect_strict:
            assert gap == 0, (total, k, gap)
        else:
            assert gap >= 0, (total, k, gap)
    return cutoff+1


def main():
    h, p = heawood(), petersen()
    assert matchings(h) == P and sum(P) == 3462
    assert Fraction(sum(i*a for i, a in enumerate(P)), 14*sum(P)) == Fraction(695, 2308)
    quarter = Fraction(1, 4)
    assert (Fraction(1, 3) - 3*quarter**2/4 - 76*quarter**4/5
            - 40*quarter**5 - Fraction(177, 1000)) == Fraction(529, 48000) > Fraction(1, 100)
    assert Fraction(8193, 12*4096) < Fraction(167, 1000)
    endpoint_polys = []
    comparisons = 0
    lift_count = 0
    for base in (h, p):
        strongest = None
        for mask, lift in two_lifts(base):
            lift_count += 1
            n = len(lift)
            defect = 0 if base is h and mask == 0 else n
            m = matchings(lift)
            paths, c = paths_and_cycles(lift)
            assert c[3] == c[4] == 0 and 3*(2*n - c[6]) >= defect
            terms = [1, 0, 0, 0, 0, -c[5], c[6]]
            if base is h:
                terms = check_bipartite_counts(lift, paths, c[6], defect)
            assert terms == [transformed(m, n, k) for k in range(len(terms))]
            stability_samples(m, n, defect)
            repeats = 14//gcd(14, n)
            size = repeats*n
            competitor = power(m, repeats, size//2)
            comparisons += compare(size, competitor, 3, bool(defect))
            if defect and (strongest is None or sum(competitor) > sum(strongest)):
                strongest = competitor
            if mask == 0:
                assert list(m) == multiply(matchings(base), matchings(base))
        endpoint_polys.append((size, strongest))
    assert lift_count == 256 + 64

    # Include the exact integer mean and the two neighboring admissible orders.
    order = 14*2308//gcd(14, 2308)
    assert (order, 695*order//2308, 695*order % 2308) == (16156, 4865, 0)
    for n, competitor in endpoint_polys:
        for total in (order - 14, order, order + 14):
            comparisons += compare(n, competitor, (total-n)//14, True)
    print(f"Passed {lift_count} two-sheeted lifts, {5*lift_count} rational stability checks, "
          f"and {comparisons} exact coefficient comparisons including n=16156, k=4865.")


if __name__ == "__main__":
    main()
