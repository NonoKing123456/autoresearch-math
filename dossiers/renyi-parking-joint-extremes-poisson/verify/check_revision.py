"""Exact small checks for the finite-wall argument and threshold conventions."""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import prod


def determinant(rows):
    n = len(rows)
    assert all(len(row) == n for row in rows)
    total = 0
    for perm in permutations(range(n)):
        inversions = sum(a > b for a, b in combinations(perm, 2))
        total += (-1)**inversions * prod(row[j] for row, j in zip(rows, perm))
    return total


def check_coordinates():
    # Labels in increasing spatial order. Two distinct edges span 3 or 4
    # vertices. Either extreme can be fixed at its corresponding wall.
    counts = {}
    for n in (3, 4):
        vertices = set(range(n))
        for e, f in permutations(combinations(range(n), 2), 2):
            if set(e + f) != vertices:
                continue
            shared = set(e) & set(f)
            components = [vertices] if shared else [set(e), set(f)]
            for walls in (set(), {0}, {n - 1}, {0, n - 1}):
                if any(len(c & walls) > 1 for c in components):
                    continue
                free = sorted(vertices - walls)
                # Differentiate both distances and all free root positions
                # with respect to the real proposal coordinates.
                rows = [[(j == q) - (j == p) for j in free] for p, q in (e, f)]
                for c in components:
                    if not c & walls:
                        root = min(shared or c)
                        rows.append([int(j == root) for j in free])
                assert abs(determinant(rows)) == 1, (e, f, walls, rows)
                key = (n, len(walls))
                counts[key] = counts.get(key, 0) + 1
    assert set(counts) == {(3, 0), (3, 1), (4, 0), (4, 1), (4, 2)}
    print("Jacobian checks by (vertices, walls)", counts)


def check_gaps():
    # Synthetic saturated packings in quarter units. Deliberately test
    # equalities at both mark cutoffs, including a tie for largest gap.
    checked = 0
    for n in (6, 7, 8):
        for gaps in product((1, 2, 3), repeat=n + 1):
            length = Fraction(4 * n + sum(gaps), 4)
            if length < 10:
                continue
            starts = [4*k + sum(gaps[:k]) for k in range(n + 1)]
            cells = [y // 2 for y in starts]
            for k, l in combinations(range(n + 1), 2):
                assert 4 <= starts[l] - starts[k] < 8 * (l - k)
                assert 0 < cells[l] - cells[k] <= 4 * (l - k) + 1
            assert length < 2*n + 1 and length <= 3*n
            neg = [length * (g - 4) / 4 for g in gaps]
            times = [Fraction(k, 3) for k in range(1, n + 1)]
            pos = [length / t for t in times]
            s = length * (4 - max(gaps)) / 4
            z = length / max(times)
            for a, b in product((s/2, s, 2*s), (z/2, z, 2*z)):
                assert (s > a and z > b) == all(
                    mark < -a or mark > b for mark in neg + pos
                )
                checked += 1
    assert checked > 0
    print("Exact joint vacancy checks", checked)


if __name__ == "__main__":
    check_coordinates()
    check_gaps()
