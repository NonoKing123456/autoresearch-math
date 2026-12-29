"""Exhaustively verify the rank-four exact profile through six vertices."""

from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product
from math import gcd


def check(condition, description):
    if not condition:
        print(description)
        raise SystemExit(1)


def h(size):
    return F(size, size * size - size + 1)


def tight_solution(columns):
    """Solve A*x=1 with integer row operations followed by rational substitution."""
    n = len(columns)
    covered = repeated = 0
    for edge in columns:
        repeated |= covered & edge
        covered |= edge
    if repeated != (1 << n) - 1:
        return None
    rows = [[(edge >> vertex) & 1 for edge in columns] + [1] for vertex in range(n)]
    if len({tuple(row) for row in rows}) < n:
        return None
    for j in range(n):
        pivot = next((i for i in range(j, n) if rows[i][j]), None)
        if pivot is None:
            return None
        rows[j], rows[pivot] = rows[pivot], rows[j]
        for i in range(j + 1, n):
            if rows[i][j] == 0:
                continue
            row = [rows[j][j] * value - rows[i][j] * pivot_value
                   for value, pivot_value in zip(rows[i], rows[j])]
            divisor = gcd(*row)
            rows[i] = [value // divisor for value in row] if divisor else row

    values = [F(0)] * n
    for i in reversed(range(n)):
        residual = rows[i][-1] - sum((rows[i][j] * values[j] for j in range(i + 1, n)), F(0))
        values[i] = residual / rows[i][i]
        if not 0 < values[i] < 1:
            return None
    return tuple(values)


def maximal_matchings(edges):
    match_masks = []
    for subset in range(1, 1 << len(edges)):
        occupied = 0
        for i, edge in enumerate(edges):
            if subset & (1 << i):
                if occupied & edge:
                    break
                occupied |= edge
        else:
            if all(edge & occupied for edge in edges):
                match_masks.append(subset)
    return tuple(match_masks)


@lru_cache(maxsize=None)
def maximum_separator(target, match_masks):
    """Maximize target·z subject to z>=0 and sum(z on each matching)<=1.

    This is the dual of covering the requested marginals by matching masses
    of minimum total weight. Covering with total <=1 is sufficient because
    one can add empty probability, then thin each edge to its target marginal.
    """
    n, m = len(target), len(match_masks)
    rows = [[F((mask >> j) & 1) for j in range(n)]
            + [F(i == j) for j in range(m)] + [F(1)]
            for i, mask in enumerate(match_masks)]
    rows.append([-value for value in target] + [F(0)] * (m + 1))
    basis = list(range(n, n + m))
    while True:
        # Bland's rule also handles degenerate pivots.
        entering = next((j for j, coefficient in enumerate(rows[-1][:-1]) if coefficient < 0), None)
        if entering is None:
            break
        ratios = [(row[-1] / row[entering], basis[i], i)
                  for i, row in enumerate(rows[:-1]) if row[entering] > 0]
        check(bool(ratios), ('separator unexpectedly unbounded', target, match_masks))
        _, _, leaving = min(ratios)
        basis[leaving] = entering
        divisor = rows[leaving][entering]
        rows[leaving] = [value / divisor for value in rows[leaving]]
        for i, row in enumerate(rows):
            if i != leaving and row[entering]:
                rows[i] = [left - row[entering] * right for left, right in zip(row, rows[leaving])]

    # Independently validate both optimum witnesses against the original LPs.
    separator = [F(0)] * n
    for i, variable in enumerate(basis):
        if variable < n:
            separator[variable] = rows[i][-1]
    cover = rows[-1][n:-1]
    value = sum((y * z for y, z in zip(target, separator)), F(0))
    check(all(z >= 0 for z in separator), ('negative separator', separator))
    check(all(sum((z for j, z in enumerate(separator) if mask & (1 << j)), F(0)) <= 1
              for mask in match_masks), ('infeasible separator', separator, match_masks))
    check(all(p >= 0 for p in cover), ('negative cover', cover))
    check(all(sum((p for mask, p in zip(match_masks, cover) if mask & (1 << j)), F(0)) >= y
              for j, y in enumerate(target)), ('infeasible cover', cover, match_masks, target))
    check(sum(cover, F(0)) == value, ('dual discrepancy', cover, value))
    return value


def tight_column_sets(n, vertices):
    # A tight submask of minimum population d can be moved to the lowest d
    # tight rows by a row permutation. It is then numerically least among
    # the columns. Iterate over all choices for the other columns with at
    # least d bits, with no need to test all row permutations.
    for degree in range(1 if n < vertices else 2, min(n, 4) + 1):
        first = (1 << degree) - 1
        candidates = (mask for mask in range(first + 1, 1 << n)
                      if degree <= mask.bit_count() <= 4)
        for rest in combinations(candidates, n - 1):
            yield (first, *rest)


def verify():
    vertices = 6
    matrix_count = 0
    placements = [0] * (vertices + 1)
    maximum = F(0)
    # Every positive basic support with n columns has n independent tight
    # rows. Relabel these as the first n rows and sort the nonzero column
    # masks. The other rows may be tight or slack. Their bits are enumerated
    # in extensions, which are checked against the original capacities.
    # Edges of mass one are disjoint from the other positive edges and can
    # be added independently to a solution for the remaining extreme point.
    # An empty support and an isolated mass-one edge are immediate.
    for n in range(2, vertices + 1):
        for columns in tight_column_sets(n, vertices):
            matrix_count += 1
            x = tight_solution(columns)
            if x is None:
                continue
            extensions = [tuple(mask | (tail << n) for tail in range(1 << (vertices - n))
                                if 2 <= (mask | (tail << n)).bit_count() <= 4)
                          for mask in columns]
            for edges in product(*extensions):
                loads = [sum((mass for edge, mass in zip(edges, x) if edge & (1 << v)), F(0))
                         for v in range(vertices)]
                check(all(load == 1 for load in loads[:n]), ('invalid tight solution', edges, x, loads))
                if any(load > 1 for load in loads[n:]):
                    continue
                target = tuple(h(edge.bit_count()) * mass for edge, mass in zip(edges, x))
                value = maximum_separator(target, maximal_matchings(edges))
                check(value <= 1, ('counterexample', edges, x, target, value))
                maximum = max(maximum, value)
                placements[n] += 1

    # Any nonextreme x is a convex combination of extreme points. Singletons
    # can be inserted at their vertices with the remaining free probability.
    # A five-edge on five vertices is unique and intersects everything. If
    # its mass is t<1, divide all other masses by 1-t and use their law with
    # probability 1-t. Give the five-edge probability h(5)*t and the leftover
    # probability to the empty matching. The case t=1 is immediate.
    check(all(F(0) < h(size) <= 1 for size in range(1, 6)), 'invalid exact profile')
    tau = F(198789, 200000)
    radical_threshold = 84 * h(4) - 16
    check(0 < tau <= 1 and F(39, 100) <= h(3)
          and radical_threshold > 0 and radical_threshold ** 2 >= 87, 'profile comparison')
    # An exact law can be thinned to each of Theorem 1's weaker targets.
    print(f'Six vertices, rank at most four: {matrix_count} tight matrices after row reduction, '
          f'{sum(placements)} feasible placements of masses below one')
    print(f'Placements by support size 2 through 6: {placements[2:]}')
    print(f'Maximum dual value among enumerated placements: {maximum}')
    print('Exact profile for rank at most four through six vertices and rank five through five vertices')
    print('All three Theorem 1 profiles through six vertices follow by thinning')
