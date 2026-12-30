"""Exact finite checks for PROOF_NOTE.md. Run with Python 3, no dependencies.

Compare two ways of computing joint depth and time statistics on fixed
multigraphs, and compare the backward ancestry law to explicit forward
sampling for short type sequences. All arithmetic is rational.
"""

from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations
from math import comb


def race_law(edges, include_internal):
    """Joint depth vector law weighted by exp(-sum_v (v+1)*T_v).

    The direct shortest-path race has one clock per crossing edge. The
    exploration also has two clocks per unexposed internal edge. Integrate
    each waiting time analytically, retaining both looping clocks.
    """
    n = 1 + max(max(edge) for edge in edges)

    @lru_cache(None)
    def visit(depth, unexposed):
        if -1 not in depth:
            return {depth: F(1)}
        moves = []
        for e in unexposed:
            a, b = edges[e]
            for u, v in ((a, b), (b, a)):
                if depth[u] >= 0 and (include_internal or depth[v] < 0):
                    moves.append((e, u, v))
        assert moves
        # The next holding time counts toward all remaining distances.
        rate = sum(v + 1 for v, k in enumerate(depth) if k == -1)
        factor = F(1, len(moves) + rate)
        result = defaultdict(F)
        for e, u, v in moves:
            nxt = list(depth)
            if depth[v] == -1:
                nxt[v] = depth[u] + 1
            rest = tuple(i for i in unexposed if i != e)
            for key, value in visit(tuple(nxt), rest).items():
                result[key] += factor * value
        return dict(result)

    return visit((0,) + (-1,) * (n - 1), tuple(range(len(edges))))


def check_races():
    graphs = [
        list(combinations(range(4), 2)),
        list(combinations(range(5), 2)),
        [(0, 0), (0, 1), (1, 2), (1, 3), (2, 3), (2, 3)],
        [(0, 1)] * 3,
        [(0, 0), (0, 1), (1, 1)],
        [(0, 1), (1, 2), (2, 3), (3, 0), (0, 1), (2, 3)],
    ]
    for edges in graphs:
        degrees = Counter(v for e in edges for v in e)
        assert len(set(degrees.values())) == 1
        assert race_law(edges, False) == race_law(edges, True), edges
    print(f"Clock races matched the crossing-edge law on {len(graphs)} graphs.")


def forward_step(states, d, discovery):
    """Enumerate all active removals, retaining the sorted multiset of depths."""
    output = defaultdict(F)
    for depths, mass in states.items():
        size = len(depths)
        if discovery:
            for i, depth in enumerate(depths):
                updated = depths[:i] + depths[i + 1:] + (depth + 1,) * (d - 1)
                output[tuple(sorted(updated))] += mass / size
        else:
            for i, j in combinations(range(size), 2):
                updated = depths[:i] + depths[i + 1:j] + depths[j + 1:]
                output[updated] += mass / comb(size, 2)
    return output


def forward_sample(states):
    single, pair = defaultdict(F), defaultdict(F)
    for depths, mass in states.items():
        counts = Counter(depths)
        size = len(depths)
        for x, nx in counts.items():
            single[x] += mass * nx / size
            if size > 1:
                for y, ny in counts.items():
                    multiplicity = nx * (ny - int(x == y))
                    if multiplicity:
                        pair[x, y] += mass * multiplicity / (size * (size - 1))
    return single, pair


def ancestry_step(single, pair, size, d, discovery):
    """Predict depth laws using the backward step and its merger outcome."""
    if not discovery:
        return single, pair if size - 2 >= 2 else {}
    u, s = d - 1, size - 1
    total = u + s
    den = total * (total - 1)
    one, two = defaultdict(F), defaultdict(F)
    for x, mass in single.items():
        if s:
            one[x] += mass * s / total
        one[x + 1] += mass * u / total
        two[x + 1, x + 1] += mass * u * (u - 1) / den
    for (x, y), mass in pair.items():
        if s >= 2:
            two[x, y] += mass * s * (s - 1) / den
        two[x + 1, y] += mass * u * s / den
        two[x, y + 1] += mass * u * s / den
    return one, two


def check_ancestry(d, steps):
    def visit(path, size, states, one, two):
        assert forward_sample(states) == (one, two), (d, path)
        assert sum(one.values()) == 1
        assert sum(two.values()) == int(size >= 2)
        count = 1
        if len(path) < steps:
            for discovery in (False, True):
                new_size = size + d * int(discovery) - 2
                if new_size < 1:
                    continue
                new_states = forward_step(states, d, discovery)
                predicted = ancestry_step(one, two, size, d, discovery)
                count += visit(path + ("D" if discovery else "C"),
                               new_size, new_states, *predicted)
        return count

    return visit("", d, {(0,) * d: F(1)}, {0: F(1)}, {(0, 0): F(1)})


if __name__ == "__main__":
    check_races()
    for degree, steps in ((3, 8), (4, 7), (5, 6), (8, 5)):
        count = check_ancestry(degree, steps)
        print(f"d={degree} matched single and pair depth laws for {count} histories.")
