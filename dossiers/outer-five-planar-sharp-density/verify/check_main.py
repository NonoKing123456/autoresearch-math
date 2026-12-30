"""Verify the finite potential certificate and the dodecagon using Python 3."""
from itertools import product, combinations
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compositions(s):
    if s == 0:
        yield ()
    for i in range(1, s + 1):
        for t in compositions(s - i):
            yield (i,) + t


def read_table():
    table = {}
    for line in Path(__file__).with_name("potential.txt").read_text().splitlines():
        key, *data = line.split()
        shape = () if key == "-" else tuple(map(int, key))
        require(shape not in table, "duplicate shape")
        v = list(map(int, data))
        require(len(v) == 6 ** len(shape), "wrong table length")
        for j in range(len(shape)):
            step = 6 ** j
            for i, x in enumerate(v):
                if (i // step) % 6:
                    require(v[i - step] <= x, "nonmonotone entry")
        table[shape] = v
    shapes = {t for s in range(6) for t in compositions(s)}
    require(set(table) == shapes and table[()] == [0], "shape or root error")
    print(len(table), "shapes,", sum(map(len, table.values())), "entries")
    return table


def cross(e, f):
    a, b = e
    c, d = f
    return a < c < b < d or c < a < d < b


def check_block():
    diagonals = [(0, 7), (0, 8), (0, 9), (0, 10),
                 (1, 3), (1, 6), (1, 7), (1, 8), (1, 9), (1, 10), (1, 11),
                 (2, 4), (2, 5), (2, 6), (2, 7), (2, 8),
                 (3, 5), (3, 6), (3, 7), (4, 6), (4, 7), (5, 7),
                 (7, 9), (8, 10), (8, 11), (9, 11)]
    require(len(set(diagonals)) == len(diagonals) == 26, "wrong block size")
    for a, b in diagonals:
        require(0 <= a < b < 12 and 1 < b - a < 11, "bad diagonal")
    counts = [sum(cross(e, f) for f in diagonals) for e in diagonals]
    require(max(counts) <= 5, "invalid block")
    print("Block crossings", counts)


def bases(L, R):
    # Positions 0 (a), 1..m-1, m (split), m+1..k-1, k (b).
    m = len(L) + 1
    k = m + len(R) + 1

    def matrices(i, columns, edges, unused):
        if i == m:
            yield edges, unused + (0,) + columns + (0,)
            return
        available = [j for j, v in enumerate(columns) if v]
        for t in range(min(L[i-1], len(available)) + 1):
            for row in combinations(available, t):
                cols = list(columns)
                for j in row:
                    cols[j] -= 1
                new = tuple((i, m + 1 + j) for j in row)
                yield from matrices(i + 1, tuple(cols), edges + new,
                                    unused + (L[i-1] - t,))

    for E, unused in matrices(1, R, (), (0,)):
        active = [i for i, v in enumerate(unused) if v]
        s = sum(unused)
        for t in range(max(0, s - 5), len(active) + 1):
            for subset in combinations(active, t):
                rem = list(unused)
                for i in subset:
                    rem[i] -= 1
                F = E + tuple((i, k) if i < m else (0, i) for i in subset)
                yield F, rem, 5 - s + t


def index(digits):
    a = 0
    for d in reversed(digits):
        a = 6 * a + d
    return a


def branch(left, right, parent, m, k, limits, hi, step, gain, lower):
    # Fix loads in order, updating only right caps from the left choices.
    links = [[] for _ in range(m)]
    for i, j, b in limits:
        if i and j < k:
            links[i].append((j, b))

    def test(i, caps, p):
        while i < k and (not caps[i] or
                         (not step[i] and (i >= m or not links[i]))):
            i += 1
        require(i < k, ("failed inequality", m, k, limits, caps, step, gain, p))
        for d in range(caps[i] + 1):
            sub = caps.copy()
            sub[i] = d
            if i < m:
                for j, b in links[i]:
                    sub[j] = min(sub[j], b - d)
            child = left[index(sub[1:m])] + right[index(sub[m+1:k])]
            if child + gain > parent[p + d * step[i]]:
                test(i + 1, sub, p + d * step[i])

    test(1, hi, lower)


def check_base(table, left, right, m, edges, rem, max_middle):
    # Without ab or middle copies, compute the edge budgets and increments.
    k = len(rem) - 1
    inc = [0] * (k + 1)
    budgets = []
    for i, j in edges:
        b = 5 - sum(rem[i+1:j])
        for x, y in edges:
            if (i < x and j < y) or (x < i and y < j):
                b -= 1
        if b < 0:
            return 0
        max_middle = min(max_middle, b)
        budgets.append((i, j, b))
        for v in range(i+1, j):
            inc[v] += 1

    if len(edges) > 5:
        max_middle = 0
    valid = 0
    for middle in range(max_middle + 1):
        rem[m] = middle
        active = [v for v in range(1, k) if rem[v]]
        parent = table[tuple(rem[v] for v in active)]
        limits = [(i, j, b - middle) for i, j, b in budgets]
        caps = [5] * (k + 1)
        caps[0] = caps[m] = caps[k] = 0
        for i, j, b in limits:
            if caps[i] > b:
                caps[i] = b
            if caps[j] > b:
                caps[j] = b
        step = [0] * (k + 1)
        for t, v in enumerate(active):
            step[v] = 6 ** t
        for outer in (0, 1):
            hi = caps.copy()
            lower = 0
            for v in active:
                h = inc[v] + outer
                if h > 5:
                    break
                lower += h * step[v]
                if hi[v] > 5 - h:
                    hi[v] = 5 - h
            else:
                valid += 1
                gain = 10 * (len(edges) + outer) - 27
                child = left[index(hi[1:m])] + right[index(hi[m+1:k])]
                if child + gain > parent[lower]:
                    branch(left, right, parent, m, k, limits, hi, step, gain, lower)
    return valid


def main():
    check_block()
    table = read_table()
    for T, values in table.items():
        mirror = table[T[::-1]]
        for D in product(range(6), repeat=len(T)):
            require(values[index(D)] == mirror[index(D[::-1])], "reflection")
    total = valid = 0
    for L, R in product(table, repeat=2):
        if L > R[::-1]:
            continue
        weight = 1 if L == R[::-1] else 2
        for edges, rem, bound in bases(L, R):
            total += weight * 2 * (bound + 1)
            valid += weight * check_base(table, table[L], table[R], len(L) + 1,
                                         edges, rem, bound)
    print(total, "patterns,", valid, "feasible at zero loads")
    require((total, valid) == (5793060, 2142173), "unexpected counts")
    print("All potential inequalities verified.")


if __name__ == "__main__":
    main()
