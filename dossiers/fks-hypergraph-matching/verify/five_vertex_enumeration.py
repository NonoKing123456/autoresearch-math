"""Certify exact marginals for all hypergraphs on at most five vertices.

Pad the ground set to five vertices and take every possible nonsingleton
edge. Every extreme point has a support of size at most five with that many
independent tight vertex rows. Enumerate those square bases and solve them
over the rationals. Extending a subhypergraph's point by zero gives a face
of the full polytope. Convexity gives the marginal law for every feasible
point from the extreme points. Singleton marginals can be inserted on free
vertices because the fractional matching constraints leave enough free mass.

On five vertices, a matching of nonsingletons has at most two edges. To
obtain the maximum probability assigned to two-edge outcomes, pair up the
marginal demands by a capacitated flow between two copies of the edges.
An arc joins two distinct edges when they are disjoint. A feasible flow
of value F yields paired probability F/2 by averaging it with its reverse.
Conversely, each paired outcome sends its probability in both directions.
Max-flow min-cut gives the minimum cut capacity by ranging over subsets of
the left copy. Unpaired demand is served by single-edge outcomes. Thus
total marginal demand minus half the min-cut value is the minimum total
nonempty probability, before assigning any remaining mass to the empty set.
"""

from fractions import Fraction
from itertools import combinations


ZERO = Fraction(0)
ONE = Fraction(1)
VERTICES = tuple(1 << index for index in range(5))
EDGES = tuple(mask for mask in range(1 << len(VERTICES)) if mask.bit_count() >= 2)


def require(condition, detail):
    if not condition:
        print(f"FAIL: {detail}")
        raise SystemExit(1)


def solve_basis(support, rows):
    """Return the unique rational solution or None for a singular basis."""
    size = len(support)
    matrix = [[int(bool(vertex & edge)) for edge in support] + [1] for vertex in rows]
    for column in range(size):
        pivot = next((index for index in range(column, size) if matrix[index][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        pivot_row = matrix[column]
        for index in range(column + 1, size):
            row = matrix[index]
            if row[column]:
                matrix[index] = [pivot_row[column] * entry - row[column] * pivot_entry
                                 for entry, pivot_entry in zip(row, pivot_row)]

    solution = [ZERO] * size
    for column in reversed(range(size)):
        row = matrix[column]
        residual = row[-1] - sum((row[index] * solution[index]
                                 for index in range(column + 1, size)), ZERO)
        solution[column] = residual / row[column]
        if solution[column] <= ZERO:
            return None
    return tuple(solution)


def check_extreme_point(support, masses):
    demands = []
    for edge, mass in zip(support, masses):
        size = edge.bit_count()
        demands.append(Fraction(size, size * size - size + 1) * mass)

    total = sum(demands, ZERO)
    if total <= ONE:
        return False
    min_cut = total
    indices = tuple(range(len(support)))
    adjacent = [{index for index, other in enumerate(support) if edge & other == 0}
                for edge in support]
    for size in range(1, len(support) + 1):
        for left in combinations(indices, size):
            right = set().union(*(adjacent[index] for index in left))
            cut = sum((demands[index] for index in indices if index not in left), ZERO)
            cut += sum((demands[index] for index in right), ZERO)
            min_cut = min(min_cut, cut)
    needed = total - min_cut / 2
    require(needed <= ONE,
            f"extreme point requires nonempty probability {needed}, "
            f"edge masks and masses: {list(zip(support, masses))}")
    return True


def check_profile_dominance():
    tau = Fraction(198789, 200000)
    h3 = Fraction(3, 7)
    h4 = Fraction(4, 13)
    require(ZERO < tau <= ONE and ZERO < Fraction(39, 100) <= h3,
            "invalid rational coefficients for Theorem 1")
    # (16 + sqrt(87))/84 <= h4 iff sqrt(87) <= 84 h4 - 16.
    root_bound = 84 * h4 - 16
    require(root_bound >= ZERO and root_bound**2 >= 87,
            "irrational profile coefficient exceeds the exact coefficient")
    print(f"All three Theorem 1 profiles follow on this range by thinning; "
          f"sqrt(87) <= {root_bound} by squaring.")


def main():
    system_count = 0
    seen = set()
    pairings_needed = 0
    for size in range(1, len(VERTICES) + 1):
        for rows in combinations(VERTICES, size):
            row_mask = sum(rows)
            for support in combinations(EDGES, size):
                projections = {edge & row_mask for edge in support}
                if 0 in projections or len(projections) != size:
                    continue
                system_count += 1
                masses = solve_basis(support, rows)
                if masses is None:
                    continue
                if any(sum((mass for edge, mass in zip(support, masses) if edge & vertex), ZERO) > ONE
                       for vertex in VERTICES):
                    continue
                if (support, masses) not in seen:
                    seen.add((support, masses))
                    pairings_needed += int(check_extreme_point(support, masses))

    # The empty vector is a separate extreme point; test it explicitly.
    check_extreme_point((), ())
    print(f"Solved {system_count} candidate tight-row systems over {len(EDGES)} nonsingleton edges.")
    print(f"Verified all {len(seen) + 1} extreme points including the empty point; "
          f"{pairings_needed} required disjoint-pair outcomes.")
    check_profile_dominance()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
