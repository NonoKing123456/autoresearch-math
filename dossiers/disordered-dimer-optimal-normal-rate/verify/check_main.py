"""Finite checks for PROOF_NOTE.md. Run with python verify/check_main.py."""

from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations
from math import comb, exp, log, log1p, prod


def exact_graph(edges):
    """Enumerate disorder, matchings, and every hybrid on two-point disorder."""
    m = len(edges)
    bits = [1 << i for i in range(m)]
    states = range(1 << m)
    full = states.stop - 1
    valid = []
    for mask in states:
        used = [v for i, e in enumerate(edges) if mask & bits[i] for v in e]
        if len(set(used)) == len(used):
            valid.append(mask)
    incident = {v: sum(b for b, e in zip(bits, edges) if v in e)
                for e in edges for v in e}
    values = []
    negative = 0
    for w in states:
        a = [Q(50) if b & w else Q(1, 7) for b in bits]
        weights = {s: prod(x for b, x in zip(bits, a) if b & s) for s in valid}

        @lru_cache(None)
        def direct(mask):
            z, t, u = Q(0), Q(0), Q(0)
            for s, weight in weights.items():
                if s & ~mask:
                    continue
                size = s.bit_count()
                z += weight
                t += weight * size
                u += weight * size**2
            return z, t / z, u / z - (t / z)**2

        @lru_cache(None)
        def message(mask, v):
            sub = mask & ~incident[v]
            mass, deriv = Q(0), Q(0)
            for b, e, activity in zip(bits, edges, a):
                if b & mask and v in e:
                    x, d = message(sub, sum(e) - v)
                    mass += activity * x
                    deriv += activity * x * (1 - d)
            x, d = 1 / (1 + mass), deriv / (1 + mass)
            assert x == direct(sub)[0] / direct(mask)[0]
            assert d == direct(mask)[1] - direct(sub)[1]
            assert 0 <= d <= 1
            return x, d

        _, f, thermal = direct(full)
        values.append(f)
        response = Q(0)
        for b, (u, v), activity in zip(bits, edges, a):
            sub = full ^ b
            x1, d1 = message(sub, u)
            x2, d2 = message(sub & ~incident[u], v)
            odds = activity * x1 * x2
            p = odds / (1 + odds)
            B = 1 - d1 - d2
            negative += B < 0
            assert f == direct(sub)[1] + p * B
            response += p * (1 - p) * B
        assert thermal == response

    n = len(states)
    mean = sum(values) / n
    var = sum((x - mean)**2 for x in values) / n
    assert var > 0
    i1 = i2 = Q(0)
    h, hstar = [], []
    row_squared = [Q(0)] * m
    threshold = values[n // 2]
    cross = Q(0)
    for x in states:
        t = ts = Q(0)
        for y in states:
            diff = x ^ y
            for i, b in enumerate(bits):
                xi = x ^ (diff & b)
                di = values[x] - values[xi]
                assert abs(di) <= 1
                if not di and x == xi:
                    continue
                i1 += di**2
                row = Q(0)
                for c in bits:
                    if b == c:
                        continue
                    mixed = di - values[x ^ (diff & c)] + values[xi ^ (diff & c)]
                    row += abs(mixed)
                    i2 += mixed**2
                row_squared[i] += row**2
                for subset in states:
                    if subset & b:
                        continue
                    base = x ^ (diff & subset)
                    hybrid = values[base] - values[base ^ (diff & b)]
                    kappa = Q(1, m * comb(m-1, subset.bit_count()))
                    t += kappa * di * hybrid / 2
                    ts += kappa * di * abs(hybrid) / 2
                    if (values[x] > threshold) != (values[xi] > threshold):
                        cross += kappa * abs(di * hybrid) / 2
        h.append(t / n)
        hstar.append(ts / n)
    assert sum(h) / n == var
    assert sum(hstar) == 0
    assert cross / n**2 == 2 * sum(t for t, f in zip(hstar, values)
                                   if f > threshold) / n
    i1 /= 2 * n**2
    i2 /= 4 * n**2
    assert var <= i1 and i1**2 <= var * (i1 + i2)
    for arr in (h, hstar):
        avg = sum(arr) / n
        # (1+A)^2/2 <= 1+A^2, allowing a rational comparison.
        assert sum((u-avg)**2 for u in arr) / n <= m*(1+max(row_squared)/n**2)
    print(f"m={m}, exact identities passed, negative B cases={negative}")
    return negative


def perturbation_check():
    """Test (8) and the per-edge propagation in (7) for distant changes."""
    edges = [(i, i+1) for i in range(36)] + [(0, 3), (12, 16), (21, 25)]
    adj = [[] for _ in range(37)]
    for j, (u, v) in enumerate(edges):
        adj[u].append((v, j))
        adj[v].append((u, j))
    a = [1.0] * len(edges)
    for j in (2, 18, 19, 34):
        a[j] = 1e100
    good = [all(a[j] <= 1 for _, j in row) for row in adj]
    eps, eta = 0.1, 0.03
    k = 1
    while log(4) * 0.75**(k-1) > eps:
        k += 1
    lam = (1 + eta) * exp(2 * eps)

    def exceptional(v, seen, left):
        result = {j for _, j in adj[v]}
        if left > 0:
            for u, _ in adj[v]:
                if u not in seen:
                    result.update(exceptional(u, seen | {u}, left - int(good[u])))
        return result

    @lru_cache(None)
    def messages(v, seen, changed, replacement):
        children = [(u, j) for u, j in adj[v] if u not in seen]
        data = [messages(u, seen | {u}, changed, replacement) for u, _ in children]
        num = [(replacement if j == changed else a[j]) * exp(y)
               for (_, j), (y, _, _) in zip(children, data)]
        y = -log1p(sum(num))
        p = [z * exp(y) for z in num]
        d = sum(b * (1 - item[1]) for b, item in zip(p, data))
        return y, d, p

    def cost(old, new):
        return min(1, abs(old[0]-new[0])) + eta * abs(old[1]-new[1])

    tests = nonzero = 0
    for v in (0, 6, 12, 18, 25, 32, 36):
        root = frozenset([v])
        # The root is excluded from the count of internal good vertices.
        exceptions = {j for _, j in adj[v]}
        for u, _ in adj[v]:
            exceptions.update(exceptional(u, root | {u}, k - int(good[u])))
        old = messages(v, root, -1, 1)
        for j in set(range(len(edges))) - exceptions:
            for replacement in (1e-150, 1e150):
                new = messages(v, root, j, replacement)
                rhs = 0.0
                for p, (u, _) in zip(old[2], adj[v]):
                    before = messages(u, root | {u}, -1, 1)
                    after = messages(u, root | {u}, j, replacement)
                    assert abs(before[0]-after[0]) <= eps + 1e-12
                    rhs += p * cost(before, after)
                assert cost(old, new) <= lam * rhs + 1e-12
                nonzero += cost(old, new) > 1e-12
                tests += 1
        messages.cache_clear()
    assert nonzero
    print(f"perturbation tests passed={tests}, changes above tolerance={nonzero}")


if __name__ == "__main__":
    graphs = [[(0, 1)], [(0, 1), (2, 3)], [(i, i+1) for i in range(3)],
              list(combinations(range(3), 2)), list(combinations(range(4), 2))[:-1]]
    assert sum(exact_graph(g) for g in graphs) > 0
    perturbation_check()
