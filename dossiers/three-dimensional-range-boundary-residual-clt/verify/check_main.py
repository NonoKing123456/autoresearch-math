"""Finite checks for the identities and local modifications in PROOF_NOTE.md."""
from collections import Counter
from itertools import product


ZERO = (0, 0, 0)
N = tuple(tuple(sign if i == j else 0 for i in range(3))
          for j in range(3) for sign in (-1, 1))


def add(x, y):
    return tuple(a + b for a, b in zip(x, y))


def neighbors(x):
    return {add(x, e) for e in N}


def boundary(sites):
    return {x for x in sites if neighbors(x) - sites}


def walks(n):
    for steps in product(N, repeat=n):
        path = [ZERO]
        for e in steps:
            path.append(add(path[-1], e))
        yield path


def sausage(path, target):
    return {add(x, tuple(-i for i in u)) for x in path for u in target}


def check_last_exit(target):
    # Work in counts of increment words, so all equalities are exact.
    endpoints = []
    escapes = []
    for n in range(5):
        paths = list(walks(n))
        endpoints.append(Counter(path[-1] for path in paths))
        escapes.append({u: sum(all(add(u, x) not in target for x in path[1:])
                               for path in paths) for u in target})
        direct = Counter(x for path in paths for x in sausage(path, target))
        by_exit = Counter()
        for i in range(n + 1):
            for y, count in endpoints[i].items():
                for u in target:
                    by_exit[add(y, tuple(-z for z in u))] += count * escapes[n-i][u]
        assert direct == by_exit


def check_mixed_intersection(a, b):
    def samples(n):
        return [(sausage(path, a), sausage(path, b)) for path in walks(n)]

    def joint_hits(pairs):
        return Counter(xy for s, t in pairs for xy in product(s, t))

    first, second = samples(2), samples(3)
    lhs = sum(len(s & u) * len(t & v) for s, t in first for u, v in second)
    q, r = joint_hits(first), joint_hits(second)
    assert lhs == sum(count * r[xy] for xy, count in q.items())


def check_inclusion_exclusion():
    for center, mask in product(range(2), range(64)):
        rhs = 0
        for u in range(1, 64):
            diff = int(bool(center or (u & mask))) - int(bool(u & mask))
            rhs += (-1)**(u.bit_count() + 1) * diff
        assert rhs == int(center and mask != 63)


def in_order(path, *targets):
    # A hit at one time may satisfy several successive targets.
    i = 0
    for x in path:
        while i < len(targets) and x in targets[i]:
            i += 1
        if i == len(targets):
            return True
    return False


def check_crossings():
    a = {ZERO, (1, 0, 0)}
    for path in walks(5):
        for b in ({(1, 0, 0), (2, 0, 0)}, {(0, 1, 0)}, {(0, 1, 0), ZERO}):
            for x, y in ((a, b), (b, a)):
                for segment in (path, path[1:]):
                    ab, ba = in_order(segment, x, y), in_order(segment, y, x)
                    both = bool(set(segment) & x and set(segment) & y)
                    assert (ab or ba) == both
                    assert (ab and ba) == (in_order(segment, x, y, x)
                                           or in_order(segment, y, x, y))


def tour(vertices, root):
    seen = {root}
    path = [root]
    stack = [root]
    while stack:
        unused = (neighbors(stack[-1]) & vertices) - seen
        if unused:
            v = min(unused)
            stack.append(v)
            seen.add(v)
        else:
            stack.pop()
        if stack:
            path.append(stack[-1])
    assert set(path) == vertices and path[0] == path[-1] == root
    assert len(path) == 2 * len(vertices) - 1
    assert all(v in neighbors(u) for u, v in zip(path, path[1:]))
    return path


def check_switch():
    cube = set(product(range(-4, 5), repeat=3))
    root = (-4, 0, 0)
    holes = {(1, 0, 0), (2, 1, 0)}
    paths = [tour(cube - {ZERO, hole}, root) for hole in sorted(holes)]
    assert len(paths[0]) == len(paths[1]) == 1453
    exterior = set(product(range(-5, 6), repeat=3)) - cube
    for extra in (set(), exterior, {x for x in exterior if x[1] > 0}):
        first, second = [set(p) | extra for p in paths]
        assert len(first) == len(second)
        assert len(boundary(second)) - len(boundary(first)) == 2
    # Exactly the translates whose cubes contain at least one potential hole.
    shifts = {add(x, y) for x in holes | {ZERO} for y in cube}  # Q = -Q
    away_from_root = cube - {root}
    for shift in shifts:
        for path in paths:
            assert any(add(x, shift) in away_from_root for x in path)


if __name__ == "__main__":
    check_inclusion_exclusion()
    targets = [{ZERO}, {ZERO, (1, 0, 0)}, set(N), set(N) | {ZERO}]
    for a in targets:
        check_last_exit(a)
        for b in targets:
            check_mixed_intersection(a, b)
    check_crossings()
    check_switch()
    print("Inclusion-exclusion, last exits, mixed intersections, ordered hits,"
          " tours and switch checks passed.")
