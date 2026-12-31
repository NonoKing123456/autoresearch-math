"""Independent finite sanity checks for PROOF_NOTE.md. Python standard library only."""
from collections import deque
from decimal import Decimal as D, getcontext
from functools import lru_cache
from itertools import product

# The fixed-colour product formula subtracts two numbers close to one.
# At z = eps**2, even the eps**4 gain must survive that cancellation.
getcontext().prec = 200


def graph(k, m, n, closure):
    """Expand N_n with a fresh pair of internal vertices for each wrap."""
    adj = [set(), set()]

    def vertex():
        adj.append(set())
        return len(adj) - 1

    def edge(a, b):
        assert a != b and b not in adj[a]
        adj[a].add(b)
        adj[b].add(a)

    def path(a, b, d):
        for _ in range(d - 1):
            v = vertex()
            edge(a, v)
            a = v
        edge(a, b)

    def wrap(a, b, build, *args):
        p, q = vertex(), vertex()
        edge(a, p)
        edge(b, q)
        build(p, q, *args)

    def iterate_f(a, b, power, level):
        if power == 0:
            network(a, b, level)
        else:
            for _ in range(k):
                wrap(a, b, iterate_f, power - 1, level)

    def layer(a, b, j, level):
        if j == 1:
            path(a, b, 2)
        else:
            wrap(a, b, layer, j - 1, level)
        for _ in range(k - 1):
            wrap(a, b, iterate_f, m - j, level)

    def network(a, b, level):
        if level == 0:
            path(a, b, 2 * m)
        else:
            layer(a, b, m, level - 1)

    network(0, 1, n)
    if closure:
        path(0, 1, closure)
    return adj


def distance(adj, a, b, omit_edge=False):
    queue = deque([(a, 0)])
    seen = {a}
    while queue:
        v, dist = queue.popleft()
        for w in adj[v]:
            if w in seen or (omit_edge and v == a and w == b):
                continue
            if w == b:
                return dist + 1
            seen.add(w)
            queue.append((w, dist + 1))
    return float("inf")


def check_graphs():
    count = 0
    for k, m, depth in [(2, 1, 3), (2, 2, 2), (2, 3, 2),
                        (3, 1, 2), (3, 2, 2), (4, 2, 1)]:
        for n in range(depth + 1):
            for closure in (0, 2 * m, 2 * m + 2):
                adj = graph(k, m, n, closure)
                assert max(map(len, adj)) <= k + 1
                assert len(adj[0]) == len(adj[1]) == (k if n else 1) + bool(closure)
                assert distance(adj, 0, 1) == 2 * m
                girth = min(1 + distance(adj, v, w, True)
                            for v, row in enumerate(adj) for w in row if v < w)
                assert girth >= 4 * m
                if closure == 2 * m:
                    assert girth == 4 * m
                count += 1
    print(f"{count} explicit graphs passed simplicity, degree, distance and girth checks")


def upper(k, g):
    r = 1 / D(k).sqrt()
    delta = D(k) ** (-D(g) / 8)
    L = 1000 * k**4
    h = 1 + L * delta
    rho = r / (1 + 11 * k * L * delta)
    assert rho <= r * h ** (-10 * k)
    assert h ** (2 * k * g + 10 * k) <= D("1.1")

    @lru_cache(None)
    def bound(d, a, b):
        error = delta * D(a * b).sqrt() * h ** (a + b)
        if 2 * d >= g:
            return error
        return error + r ** (d - 1) * h ** (2 * k * (d - 1) + a + b - 2)

    mid = g // 2
    lengths = [1, 2, 3, 4, mid // 2, *range(mid - 4, mid + 2), g]
    count = 0
    for a, c, e, b in product(range(1, k + 1), repeat=4):
        if c + e <= k + 1:
            for i, j in product(lengths, repeat=2):
                assert rho * bound(i, a, c) * bound(j, e, b) <= bound(i + j, a, b)
                count += 1
        if a + e <= k and c + b <= k:
            for i in lengths:
                j = max(i, g - i)
                s, t = bound(i, a, c), bound(j, e, b)
                assert s * t < 1
                assert (s + t + 2 * s * t) / (1 - s * t) <= bound(i, a + e, c + b)
                count += 1
    print(f"k={k}, g={g}: {count} series and parallel bounds passed")


def h_map(k, m, x, z):
    # Evaluate parallel composition via products of fixed-colour weights.
    def combine(a, b):
        same = (1 + x * a) * (1 + x * b) ** (k - 1)
        different = (1 - a) * (1 - b) ** (k - 1)
        return (same - different) / (same + x * different)

    u = x ** -2
    f = [z]
    for _ in range(m - 1):
        w = u * f[-1]
        f.append(combine(w, w))
    value = D(1)
    for w in reversed(f):
        value = combine(u * value, u * w)
    return value


def lower(k, m):
    x0 = D(k).sqrt()
    eps = x0 ** (-m)
    xmax = x0 + 1
    gamma = (x0 - 1) / 2
    tau = min(gamma / (2 * xmax), 1 / xmax.sqrt())
    eta = tau / (4 * (1 + xmax) ** k)
    J = 1
    while D(k) ** (-J) > eta:
        J += 1
    beta = gamma * (k - 1) * k / (2 * xmax ** 8)
    M = 1 + 2 * (k + 1) / ((k - 1) * x0)
    c = beta.sqrt() / (4 * M)
    U = 11 * k * 1000 * k**4 * x0
    assert m >= J + 2 and 2 * k * eps / x0 < eta
    assert M * U * eps + k**J * eps**2 < beta * eta
    for shift in (c, D(1), U):
        x = x0 + shift * eps
        u = x ** -2
        ratio = k * u**2
        B = (k - 1) * u * (1 - ratio ** (m - J)) / (1 - ratio)
        assert 1 - B <= M * shift * eps + k**J * eps**2
        for z in (eps**2, eps, eps / (2 * beta.sqrt()), eta / 2, eta):
            assert 0 < z <= eta
            h = h_map(k, m, x, z)
            assert h >= u**m + B * z + beta * z**2
            if shift == c:
                assert h - z >= eps**2 / 4
            if z == eta:
                assert h > z
            if shift == U and z == eps:
                assert h < z
    print(f"k={k}, m={m}, J={J}: lower comparison and endpoint signs passed")


if __name__ == "__main__":
    check_graphs()
    for degree_minus_one, large_m in ((2, 200), (3, 130), (5, 96)):
        for girth in (4 * large_m, 4 * large_m + 1):
            upper(degree_minus_one, girth)
        lower(degree_minus_one, large_m)
