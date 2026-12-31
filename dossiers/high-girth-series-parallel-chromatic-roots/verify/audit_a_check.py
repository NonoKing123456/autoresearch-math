"""Independent, deterministic adversarial checks for PROOF_NOTE.md (standard library)."""
from collections import deque
from dataclasses import dataclass
from functools import cache
from itertools import combinations, product
from math import isqrt
from random import Random


# Closed dyadic intervals, rounded outwards at every operation.
UNIT = 1 << 768


def ceil_div(a, b):
    return -(-a // b)


@dataclass(frozen=True)
class Box:
    lo: int
    hi: int

    def __add__(a, b):
        return Box(a.lo + b.lo, a.hi + b.hi)

    def __sub__(a, b):
        return Box(a.lo - b.hi, a.hi - b.lo)

    def __mul__(a, b):
        assert min(a.lo, b.lo) >= 0
        return Box(a.lo * b.lo // UNIT, ceil_div(a.hi * b.hi, UNIT))

    def __truediv__(a, b):
        assert a.lo >= 0 and b.lo > 0
        return Box(a.lo * UNIT // b.hi, ceil_div(a.hi * UNIT, b.lo))

    def __pow__(a, exponent):
        assert exponent >= 0
        result = num(1)
        while exponent:
            if exponent % 2:
                result = result * a
            exponent //= 2
            if exponent:
                a = a * a
        return result

    def sqrt(a):
        lower = isqrt(a.lo * UNIT)
        upper = isqrt(a.hi * UNIT)
        return Box(lower, upper + (upper**2 < a.hi * UNIT))


def num(a, b=1):
    return Box(a * UNIT // b, ceil_div(a * UNIT, b))


ONE, ZERO = num(1), num(0)


def induction(k, m, side):
    # g is specified by delta, avoiding rational approximations to log(k).
    # At side=0 the cutoff is exactly 2m. The other cases straddle it.
    delta = num((1 << 20) + side, (1 << 20) * k ** (m // 2))
    r = ONE / num(k).sqrt()
    L = 1000 * k**4
    h = ONE + num(L) * delta
    rho = r / (ONE + num(11 * k * L) * delta)

    # d < g/2 iff k^d * delta^4 < 1 (exact integer comparison).
    den = (1 << 20) * k ** (m // 2)
    top = (1 << 20) + side

    @cache
    def bound(d, a, b):
        error = delta * num(a * b).sqrt() * h ** (a + b)
        if k**d * top**4 >= den**4:
            return error
        return error + r ** (d - 1) * h ** (2 * k * (d - 1) + a + b - 2)

    rng = Random(4001 * k + side)
    margin = 2 * m
    cases = 0
    for _ in range(2600):
        d = rng.choice([1, 2, 3, 4, margin - 1, margin, margin + 1,
                        rng.randint(1, margin + 2)])
        e = rng.choice([1, 3, 4, max(1, margin - d + rng.randint(-1, 1)),
                        margin, margin + 1])
        a, b = rng.randint(1, k), rng.randint(1, k)
        c = rng.choice([1, k, rng.randint(1, k)])
        v = rng.choice([1, k + 1 - c])
        lhs = rho * bound(d, a, c) * bound(e, v, b)
        assert lhs.hi <= bound(d + e, a, b).lo, (k, side, d, e, a, c, v, b)
        cases += 1

        # Straddle d+e=g as well as equality at min(d,e)=g/2.
        e = 2 * margin - d + rng.choice([-1, 0, 1, margin])
        if e < 1 or k ** (d + e) * top**8 < den**8:
            continue
        a, b = rng.randint(1, k - 1), rng.randint(1, k - 1)
        c, v = rng.randint(1, k - a), rng.randint(1, k - b)
        first, second = bound(d, a, b), bound(e, c, v)
        prod = first * second
        lhs = (first + second + (ONE + rho) * prod) / (ONE - rho * prod)
        assert lhs.hi <= bound(min(d, e), a + c, b + v).lo
        cases += 1
    return cases


def real_map(k, m, x, z):
    # Independent evaluation by multiplying equal/distinct colour ratios.
    # Work in y only between nodes. No use of the binary p_x recurrence.
    u = ONE / (x * x)

    def odds(a):
        return (ONE + x * a) / (ONE - a)

    def recover(t):
        return (t - ONE) / (t + x)

    orbit = [z]
    for _ in range(m - 1):
        orbit.append(recover(odds(u * orbit[-1]) ** k))
    trunk = ONE
    for branch in reversed(orbit):
        trunk = recover(odds(u * trunk) * odds(u * branch) ** (k - 1))
    return trunk


def lower(k, m):
    root, eps = num(k).sqrt(), num(1, k ** (m // 2))
    X = root + ONE
    gamma = (root - ONE) / num(2)
    sigma = num(1, 128) / (ONE + X) ** k
    eta = sigma / num(4)
    J = 1
    while num(1, k**J).hi > eta.lo:
        J += 1
    beta = gamma * num((k - 1) * k, 2) / X**8
    near = root + eps / num(1 << 26)
    far = root + num(11 * k * 1000 * k**4) * root * eps
    count = 0
    for x in [root, near, far, X]:
        u = ONE / (x * x)
        ratio = num(k) * u**2
        B = num(k - 1) * u * (ONE - ratio ** (m - J)) / (ONE - ratio)
        for z in [ZERO, eps**2, eps / num(2), eps, num(2) * eps, eta / num(8), eta]:
            actual = real_map(k, m, x, z)
            if z == ZERO:
                expected = u**m
                assert max(expected.lo, actual.lo) <= min(expected.hi, actual.hi)
            else:
                predicted = u**m + B * z + beta * z**2
                assert actual.lo >= predicted.hi, (k, m, z)
            if x == near:
                assert actual.lo >= (z + eps**2 / num(4)).hi
            if x == far and z == eta:
                assert actual.lo > z.hi
            if x == far and z == eps:
                assert actual.hi < z.lo
            count += 1
    return count


def colour_partitions(n, edges):
    """Count partitions into independent blocks by size and terminal relation."""
    back = [[] for _ in range(n)]
    for s, t in edges:
        back[max(s, t)].append(min(s, t))
    counts = [[0] * (n + 1) for _ in range(2)]
    labels = []

    def assign(blocks):
        v = len(labels)
        if v == n:
            counts[labels[0] == labels[1]][blocks] += 1
            return
        excluded = {labels[i] for i in back[v]}
        for label in range(blocks + 1):
            if label not in excluded:
                labels.append(label)
                assign(max(blocks, label + 1))
                labels.pop()

    assign(0)
    return counts


def evaluate(counts, q):
    total, falling = 0, 1
    for i, count in enumerate(counts):
        total += count * falling
        falling *= q - i
    return total


def closures():
    edges = list(combinations(range(4), 2))
    count = 0
    for mask in range(1 << len(edges)):
        graph = [edge for i, edge in enumerate(edges) if mask >> i & 1]
        different, equal = colour_partitions(4, graph)
        for length in [2, 4]:
            path = [0, *range(4, 4 + length - 1), 1]
            n = 4 + length - 1
            a, b = colour_partitions(n, graph + list(zip(path, path[1:])))
            # The cleared identity has degree <= n+1. Include q=0,1,2.
            for q in range(-2, n + 1):
                same = evaluate(equal, q)
                base = same + evaluate(different, q)
                closed = evaluate(a, q) + evaluate(b, q)
                assert q * closed == base * ((q - 1)**length - 1) + q * same
            count += 1
    return count


def graph_checks(k, m, n):
    # In H_m a detour after i spine steps has i further F levels.
    # Construct both trees by their leaf addresses, independently of H_j.
    graph = [set(), set()]

    def vertex():
        graph.append(set())
        return len(graph) - 1

    def edge(a, b):
        assert a != b and b not in graph[a]
        graph[a].add(b)
        graph[b].add(a)

    def path(a, b, length):
        for _ in range(length - 1):
            v = vertex()
            edge(a, v)
            a = v
        edge(a, b)

    def build(a, b, level):
        if level == 0:
            path(a, b, 2 * m)
            return
        spine = (0,) * m
        tips = [spine]
        for i in range(m):
            tips.extend((0,) * i + (branch,) + suffix
                        for branch in range(1, k)
                        for suffix in product(range(k), repeat=i))
        pairs = {(): (a, b)}
        for tip in tips:
            for d in range(1, len(tip) + 1):
                prefix = tip[:d]
                if prefix in pairs:
                    continue
                left, right = pairs[prefix[:-1]]
                p = vertex()
                q = p if prefix == spine else vertex()
                edge(left, p)
                edge(right, q)
                pairs[prefix] = (p, q)
            if tip != spine:
                build(*pairs[tip], level - 1)

    def distance(a, b, skip_edge=False):
        queue = deque([(a, 0)])
        seen = {a}
        while queue:
            v, d = queue.popleft()
            for w in graph[v] - seen:
                if skip_edge and (v, w) == (a, b):
                    continue
                if w == b:
                    return d + 1
                seen.add(w)
                queue.append((w, d + 1))
        return float('inf')

    build(0, 1, n)
    assert distance(0, 1) == 2 * m
    assert len(graph[0]) == len(graph[1]) == (k if n else 1)
    # Closing by a shortest permitted path forces equality in the girth
    # bound. Any short cycle already present would survive the closure.
    path(0, 1, 2 * m)
    assert max(map(len, graph)) <= k + 1
    assert min(distance(v, w, True) + 1 for v, row in enumerate(graph)
               for w in row if v < w) == 4 * m


if __name__ == '__main__':
    graphs = [(k, m, n) for k in (2, 3) for m in (1, 2, 3) for n in (0, 1, 2)]
    for params in graphs:
        graph_checks(*params)
    print(f'{len(graphs)} leaf-pair constructions and closures at exact girth')
    print(f'{closures()} exact closure polynomial identities')
    cases = sum(induction(k, m, side) for k, m in [(2, 192), (3, 140), (7, 96)]
                for side in [-1, 0, 1])
    print(f'{cases} outward-rounded upper induction comparisons at three cutoff positions')
    cases = sum(lower(k, m) for k, m in [(2, 160), (3, 120), (7, 100)])
    print(f'{cases} real-map checks by equal/distinct colour ratios, including endpoint signs')
