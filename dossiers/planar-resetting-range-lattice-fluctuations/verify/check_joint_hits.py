"""Check the first-hit identities in Section 4 with exact integer walk counts.

Run with python -S verify/check_joint_hits.py. The coefficient of (q/4)^n
in a killed hitting probability counts ordinary paths first realizing the
event at step n. Check these series through degree DEGREE, including time
zero, without conditioning on a first-hit event or evaluating at a fixed q.
"""

from collections import defaultdict
from functools import lru_cache
from itertools import product


ORIGIN = (0, 0)
MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))
DEGREE = 14


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def multiply(a, b):
    return [sum(a[i] * b[n - i] for i in range(n + 1))
            for n in range(DEGREE + 1)]


@lru_cache(None)
def hits(target):
    """First visits to one target, by killing the paths that arrive."""
    live = {ORIGIN: 1}
    out = []
    for _ in range(DEGREE + 1):
        out.append(live.pop(target, 0))
        following = defaultdict(int)
        for (u, v), count in live.items():
            for dx, dy in MOVES:
                following[u + dx, v + dy] += count
        live = following
    return out


def direct(x, y):
    """Record discovery order directly, keeping paths until both hits."""
    first = {v: [0] * (DEGREE + 1) for v in (x, y)}
    both = {v: [0] * (DEGREE + 1) for v in (x, y)}
    live = {(ORIGIN, None): 1}
    for step in range(DEGREE + 1):
        following = defaultdict(int)
        for (position, seen), count in live.items():
            if position in first:
                if seen is None:
                    first[position][step] += count
                    seen = position
                    if x == y:
                        both[seen][step] += count
                        continue
                elif position != seen:
                    both[seen][step] += count
                    continue
            u, v = position
            for dx, dy in MOVES:
                following[((u + dx, v + dy), seen)] += count
        live = following
    return first, both


def check(x, y):
    first, both = direct(x, y)
    if x != y:
        for v, w in ((x, y), (y, x)):
            delta = (w[0] - v[0], w[1] - v[1])
            assert both[v] == multiply(first[v], hits(delta)), (v, w)
            if w == ORIGIN:
                assert not any(first[v]) and not any(both[v])
    union = [sum(counts) for counts in zip(*first.values())]
    joint = [sum(counts) for counts in zip(*both.values())]
    z = (y[0] - x[0], y[1] - x[1])
    assert joint == multiply(union, hits(z)), (x, y)
    assert add(union, joint) == add(hits(x), hits(y)), (x, y)


if __name__ == "__main__":
    sites = [v for v in product(range(-2, 3), repeat=2) if sum(map(abs, v)) <= 2]
    for x, y in product(sites, repeat=2):
        check(x, y)
    print(f"Exact agreement through degree {DEGREE} for {len(sites)**2} ordered "
          f"pairs, including {len(sites)} diagonal and {2*len(sites)-1} touching zero.")
