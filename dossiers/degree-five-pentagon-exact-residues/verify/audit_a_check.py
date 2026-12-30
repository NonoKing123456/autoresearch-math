"""Cold audit. Standalone Python 3, with assertions enabled.

Exhaust small rooted balls without pruning by cycle count, and independently
find small-order maxima without using rooted balls or their pruning bounds.
Cycle masks represent edge sets, so chords never suppress a cycle.
"""

from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb


RESIDUES = (0, 0, 16, 20, 38, 46, 72, 80)


def bound(n):
    q, r = divmod(n, 8)
    return 106 * q + RESIDUES[r]


def edge(i, j):
    assert i != j
    i, j = sorted((i, j))
    return 1 << (j * (j - 1) // 2 + i)


def graph(edges):
    result = 0
    for i, j in edges:
        bit = edge(i, j)
        assert not result & bit
        result |= bit
    return result


@cache
def pentagons(n):
    # Of the 24 orders after fixing the smallest vertex, keep one per reversal.
    masks = []
    for first, *others in combinations(range(n), 5):
        for a, b, c, d in permutations(others):
            if a < d:
                mask = graph(((first, a), (a, b), (b, c), (c, d), (d, first)))
                masks.append((mask, (first, *others)))
    assert len({mask for mask, _ in masks}) == len(masks) == 12 * comb(n, 5)
    return masks


def incidences(n, g):
    counts = [0] * n
    for mask, vertices in pentagons(n):
        if mask & g == mask:
            for v in vertices:
                counts[v] += 1
    return counts


def degree(n, g, i):
    return sum(bool(g & edge(i, j)) for j in range(n) if j != i)


def saturated(n):
    """Cover every edge-maximal graph up to relabeling. Repetitions are fine."""
    if n <= 6:
        yield graph(combinations(range(n), 2))
        return

    def finish(i, target, neighbors, mask):
        if i == n:
            yield mask
            return
        need = target[i] - len(neighbors[i])
        available = [j for j in range(i + 1, n)
                     if j not in neighbors[i] and len(neighbors[j]) < target[j]]
        if not 0 <= need <= len(available):
            return
        # Equally targeted future vertices with identical neighbors in the
        # partial graph are interchangeable. Any subset in a class can be
        # carried to its initial segment without changing an earlier choice.
        last = {}
        prior_twin = {}
        for j in available:
            key = (target[j], frozenset(neighbors[j]))
            if key in last:
                prior_twin[j] = last[key]
            last[key] = j
        for chosen in combinations(available, need):
            selected = set(chosen)
            if any(j in prior_twin and prior_twin[j] not in selected for j in chosen):
                continue
            next_mask = mask
            for j in chosen:
                neighbors[i].add(j)
                neighbors[j].add(i)
                next_mask |= edge(i, j)
            yield from finish(i + 1, target, neighbors, next_mask)
            for j in chosen:
                neighbors[i].remove(j)
                neighbors[j].remove(i)

    # The k vertices of degree below five form a clique, so k <= 5.
    # Relabel them first in order of degree. All others must have degree five.
    for k in range(min(5, n) + 1):
        for degrees in combinations_with_replacement(range(max(0, k - 1), 5), k):
            target = degrees + (5,) * (n - k)
            if sum(target) % 2:
                continue
            neighbors = [set(range(k)) - {i} if i < k else set() for i in range(n)]
            yield from finish(0, target, neighbors, graph(combinations(range(k), 2)))


def small_maxima():
    for n, expected in enumerate((0, 0, 0, 0, 0, 12, 72, 80, 106, 106, 122, 126)):
        masks = [mask for mask, _ in pentagons(n)]
        all_cycles = (1 << len(masks)) - 1
        # Index the cycles avoiding each possible edge. Intersect these
        # bitsets for all absent edges to count surviving cycles in bulk.
        avoid = {}
        for i, j in combinations(range(n), 2):
            bit = edge(i, j)
            avoid[bit] = sum(1 << k for k, mask in enumerate(masks) if not mask & bit)
        largest = -1
        records = 0
        for g in saturated(n):
            records += 1
            surviving = all_cycles
            for bit, allowed in avoid.items():
                if not g & bit:
                    surviving &= allowed
            cycles = surviving.bit_count()
            assert cycles <= expected, (n, g, cycles)
            largest = max(largest, cycles)
        assert largest == expected <= bound(n)
        print(f"order {n}: {records} saturation records, F = {largest}")


def witnesses():
    def complete(n):
        return graph(combinations(range(n), 2))

    rows = ("12345", "678A", "3468", "567", "79A", "89A", "9A", "89", "9", "", "")
    cycle5 = graph((3 + i, 3 + (i + 1) % 5) for i in range(5))
    join = graph((i, j) for i in range(3) for j in range(3, 8))
    cases = {
        1: (0, [0]),
        6: (complete(6), [60] * 6),
        7: (complete(7) ^ graph(((0, 1), (0, 2), (3, 4), (5, 6))),
            [48, 56, 56, 60, 60, 60, 60]),
        8: (join | cycle5, [65] * 3 + [67] * 5),
        10: (graph((i, j) for i, j in combinations(range(10), 2)
                   if min(j - i, 10 - (j - i)) in (1, 2, 5)), [61] * 10),
        11: (graph((i, int(j, 16)) for i, row in enumerate(rows) for j in row),
             [57, 59, 59, 59, 60, 60, 59, 59, 59, 57, 42]),
    }
    for n, (g, expected) in cases.items():
        assert all(degree(n, g, v) <= 5 for v in range(n))
        assert incidences(n, g) == expected
        assert sum(expected) == 5 * bound(n)

    for length, expected in ((4, 60), (8, 65)):
        missing = graph((base + i, base + (i + 1) % length)
                        for base in range(0, 8, length) for i in range(length))
        assert incidences(8, complete(8) ^ missing) == [expected] * 8


def arithmetic():
    matrix = (
        (0, 0, 0, 0, 0, 0, 0, 0), (0, 16, 4, 18, 8, 26, 8, 26),
        (0, 4, 6, 10, 18, 18, 18, 10), (0, 18, 10, 32, 22, 40, 14, 22),
        (0, 8, 18, 22, 30, 22, 12, 8), (0, 26, 18, 40, 22, 30, 8, 18),
        (0, 8, 18, 14, 12, 8, 0, 0), (0, 26, 10, 22, 8, 18, 0, 18),
    )
    for i, row in enumerate(matrix):
        assert 4 * bound(i) <= 53 * i
        for j, entry in enumerate(row):
            assert bound(i + j) - bound(i) - bound(j) == entry >= 0
    for n in range(6, 14):
        loss_bound = 12 * n - 6 * (n % 2)
        assert (60 * n - 28 * (n % 2)) // 5 == loss_bound <= bound(n)
        assert bound(n + 8) - bound(n) - 12 * 8 == 10
    for r, parts in enumerate(((), (1,), (10,), (11,), (6, 6), (6, 7), (6,), (7,))):
        copies, rem = divmod(8 + r - sum(parts), 8)
        assert copies >= 0 and rem == 0
        assert copies * 106 + sum(map(bound, parts)) == bound(8 + r)


def local_pentagons(rows, neighbors):
    """rows is the adjacency list in bit form after deleting the root.

    A cycle through the root chooses two neighbors a < b and a simple
    three-edge path a-i-j-b. There is one contribution for each allowed j.
    """
    count = 0
    for a, b in combinations(neighbors, 2):
        middle = rows[a] & ~(1 << b)
        last = rows[b] & ~(1 << a)
        while middle:
            bit = middle & -middle
            count += (rows[bit.bit_length() - 1] & last).bit_count()
            middle ^= bit
    return count


def all_internal_graphs(size):
    pairs = list(combinations(range(size), 2))
    for code in range(1 << len(pairs)):
        rows = [0] * size
        for index, (i, j) in enumerate(pairs):
            if code & (1 << index):
                rows[i] |= 1 << j
                rows[j] |= 1 << i
        yield rows


def small_balls():
    # Exhaust both layer graphs independently. Select the neighbors in X
    # for each vertex of U directly. The only relabeling used puts the
    # internal degrees in U in sorted order, with all possible marks tried.
    # No upper estimate for the root incidence is used to skip candidates.
    expected = {
        ('A', 8, 0): (65, 67, 106), ('A', 9, 1): (61, 61, 103),
        ('B', 7, 0): (48, 48, 80),
        ('C', 7, 0): (60, 60, 80), ('C', 9, 0): (58, 60, 103),
    }
    found = {}
    examined = 0
    high = 0
    for case, d, threshold in [('A', 5, 61), ('B', 4, 45), ('C', 5, 58)]:
        for inner in all_internal_graphs(d):
            degrees = [row.bit_count() for row in inner]
            if degrees != sorted(degrees):
                continue
            for mark in range(d) if case == 'C' else [-1]:
                demand = [4 - deg - (i == mark) for i, deg in enumerate(degrees)]
                for k in range(4):
                    if min(demand) < 0 or max(demand) > k:
                        continue
                    options = [list(combinations(range(k), r)) for r in demand]
                    outer_graphs = list(all_internal_graphs(k))
                    for attachments in product(*options):
                        incidence = [0] * k
                        rows = inner.copy()
                        for i, vertices in enumerate(attachments):
                            for j in vertices:
                                rows[i] |= 1 << (d + j)
                                incidence[j] |= 1 << i
                        if not all(incidence):
                            continue
                        for outer in outer_graphs:
                            second = [s | (edges << d) for s, edges in zip(incidence, outer)]
                            slack = [5 - row.bit_count() for row in second]
                            if any(h < 0 for h in slack):
                                continue
                            examined += 1
                            rootless = rows + second
                            p = local_pentagons(rootless, range(d))
                            if p < threshold:
                                continue
                            high += 1
                            assert sum(h > 0 for h in slack) <= 1
                            root = d + k
                            g = graph((i, j) for i, row in enumerate(rootless)
                                      for j in range(i) if row & (1 << j))
                            g |= graph((i, root) for i in range(d))
                            counts = incidences(root + 1, g)
                            assert counts[root] == p and sum(counts) % 5 == 0
                            cycles = sum(counts) // 5
                            key = (case, root + 1, sum(slack))
                            lo, hi, best = found.get(key, (p, p, cycles))
                            found[key] = (min(lo, p), max(hi, p), max(best, cycles))
    assert found == expected, (found, expected)
    print(f"Unpruned small-ball check: {examined} legal balls, "
          f"{high} threshold hits, all {len(found)} table rows agree.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run with assertions enabled.")
    witnesses()
    arithmetic()
    small_balls()
    small_maxima()
