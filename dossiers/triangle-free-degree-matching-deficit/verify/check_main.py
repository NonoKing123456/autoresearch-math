"""Independent finite sanity checks for PROOF_NOTE.md. Python 3, no dependencies."""
from itertools import product


def threshold(d):
    return 5 * (d + d % 2) // 4


def check_graph(d, m, edges, bonus):
    n = 2 * m + 1
    adj = [0] * n
    for a, b in edges:
        assert 0 <= a < b < n
        adj[a] |= 1 << b
        adj[b] |= 1 << a
    assert all(x.bit_count() <= d for x in adj)
    assert all(not (adj[a] & adj[b]) for a, b in edges)
    assert len(edges) == d * m + bonus


def middle_graph(d, t):
    m = d + t
    edges = {(a, m+b) for a in range(m) for b in range(m)}
    for a in range(d-1):
        for shift in range(t):
            edges.remove((a, m + (a + shift) % (d-1)))
    for a in range(d-1, m):
        for b in range(d-1, m):
            edges.remove((a, m+b))
        edges.update({(a, 2*m), (m+a, 2*m)})
    check_graph(d, m, edges, t+1)


def pair(a, b):
    return min(a, b), max(a, b)


def pentagon(sizes):
    parts = []
    start = 0
    for size in sizes:
        parts.append(list(range(start, start+size)))
        start += size
    edges = {pair(a, b) for i in range(5) for a in parts[i-1] for b in parts[i]}
    return parts, edges


def threshold_graph(d):
    k = (d + 1) // 2
    a = k // 2
    if k % 2:
        sizes = [k] * 5
        mult = [a, a+1, a, a+1, a]
    else:
        sizes = [k+1, k+1, k, k-1, k]
        mult = [a, a+1, a-1, a, a]
    parts, edges = pentagon(sizes)
    if k % 2 == 0:
        for i in range(k+1):
            edges.remove(pair(parts[0][i], parts[1][i]))
    if d % 2:
        x = parts[0][-1]
        matched = set()
        for i, count in enumerate(mult):
            for j in range(count):
                u = parts[i][j]
                v = parts[(i+1) % 5][mult[(i+1) % 5] + j]
                assert u not in matched and v not in matched
                edges.remove(pair(u, v))
                matched.update([u, v])
        assert matched == set(range(2*threshold(d)+1)) - {x}
        edges.remove(pair(x, parts[4][0]))
    check_graph(d, threshold(d), edges, d//2)


def packing(d):
    z = threshold(d)
    opt = [0]
    for m in range(1, 5*z+1):
        val = opt[-1]
        for i in range(d, min(m, z)+1):
            val = max(val, opt[m-i] + (i-d+1 if i < z else d//2))
        k, r = divmod(m, z)
        assert val == k*(d//2) + max(0, r-d+1)
        opt.append(val)


def integer_cases():
    # Enumerate small offsets in the class sizes. Count each omitted edge
    # at most once on an independent set of labels.
    checked = 0
    independent = [(i,) for i in range(5)] + [(i, (i+2)%5) for i in range(5)]
    for d, h in [(100, -2), (103, -1), (101, 1), (103, 3)]:
        n = (5*d+h)//2
        assert n % 2 and (n-1)//2 == threshold(d)-1-(h == -1)
        target = d-2 if h == -2 else (d-h)//2-1
        for head in product(range(d//2-6, d//2+7), repeat=4):
            r = head + (n-sum(head),)
            if abs(r[4]-d//2) > 6:
                continue
            s = [r[i-1]+r[(i+1)%5]-d for i in range(5)]
            assert sum(s) == h
            for i in range(5):
                assert r[i] == (d+h)//2 - s[i-2] - s[(i+2)%5]
            weights = [x*y for x, y in zip(r, s)]
            lower = sum(max(0, -w) for w in weights)
            miss = max(sum(max(0, weights[i]) for i in I) for I in independent)
            assert max(lower, 2*miss-sum(weights)) >= target
            if h > 0 and s[0] >= 1:
                assert r[0]-s[1]-s[4]-2 >= target
            checked += 1
    return checked


def single_exception():
    checked = 0
    for h in (1, 3):
        d = 101 if h == 1 else 103
        n = (5*d+h)//2
        for b2, b3 in product(range(-5, 6), repeat=2):
            # b2+b3 counts all vertices of G-x outside class 0, minus 2d.
            r0 = n-1-2*d-b2-b3
            for u, v in product(range(1, 51), repeat=2):
                cost = u*max(0, v-1-b2) + v*max(0, u-1-b3)
                assert d-r0-u-v+cost >= (d-h)//2-1
                checked += 1
    return checked


if __name__ == "__main__":
    for d in range(12, 101):
        threshold_graph(d)
        for t in range(threshold(d)-d):
            middle_graph(d, t)
        if d % 4 == 0:
            k = d//2
            _, edges = pentagon([k-1, k-1, k+1, k+1, k-1])
            check_graph(d, threshold(d)-1, edges, 1)
    print("Graph constructions passed for d = 12..100")
    for d in range(12, 401):
        packing(d)
    print("Packing DP passed for d = 12..400 through 5Z")
    print("Class-size vectors checked:", integer_cases())
    print("Single-vertex cases checked:", single_exception())
