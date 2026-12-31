"""Independent exact checks of the order-four theorem. Requires SymPy."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import prod
from random import Random

from sympy.polys.domains import ZZ_I


INDICES = range(4)
EDGES = tuple(combinations(INDICES, 2))
SUBSETS = tuple(((-1) ** len(s), s) for n in range(1, 5)
                for s in combinations(INDICES, n))
SIGNED_PERMUTATIONS = tuple(
    ((-1) ** sum(p[i] > p[j] for i, j in EDGES), p)
    for p in permutations(INDICES)
)


def permanent(matrix):
    # Ryser inclusion-exclusion avoids using the proof's cycle expansion.
    return sum(sign * prod(sum(row[j] for j in subset) for row in matrix)
               for sign, subset in SUBSETS)


def determinant(matrix):
    return sum(sign * prod(matrix[i][p[i]] for i in INDICES)
               for sign, p in SIGNED_PERMUTATIONS)


def squared_norm(value):
    return int(value.x) ** 2 + int(value.y) ** 2


def check_symmetric():
    """All labelled symmetric matrices with entries 0, 1, 2, including zeros."""
    counts = Counter()
    for weights in product(range(3), repeat=6):
        matrix = [[0] * 4 for _ in INDICES]
        for (i, j), weight in zip(EDGES, weights):
            matrix[i][j] = matrix[j][i] = weight
        edge_sum = sum(w*w for w in weights)
        triangles = [prod(matrix[i][j] for i, j in EDGES if k not in (i, j))
                     for k in INDICES]
        for diagonal in product(range(3), repeat=4):
            for i, entry in enumerate(diagonal):
                matrix[i][i] = entry
            diag_sum = sum(v*v for v in diagonal)
            # Multiply the excess over (A^2+3B^2)^2 by 16 before squaring.
            residual = 16 * permanent(matrix) - (diag_sum + 2 * edge_sum) ** 2
            if residual > 0 and 27 * residual**2 > 512 * diag_sum * edge_sum**3:
                raise AssertionError(("symmetric", diagonal, weights))
            counts["total"] += 1
            if not (diag_sum and edge_sum):
                counts["boundary"] += 1
            triangle_sum = sum(x*y for x, y in zip(diagonal, triangles))
            if 54 * triangle_sum**2 > diag_sum * edge_sum**3:
                counts["U > 4"] += 1
    if not counts["U > 4"] or not counts["boundary"]:
        raise AssertionError(counts)
    return counts


def candidate(ratio):
    """Squared determinant and permanent at r=b/a, both rational for rational r."""
    k, n = ratio.numerator, ratio.denominator
    denominator = (n*n + 3*k*k) ** 2
    det = Fraction((n-k)**3 * (n+3*k), denominator)
    per = 1 + Fraction(8*n*k**3, denominator)
    return det**2, per**2


def normalized_values(matrix, by_rows):
    norms = [sum(map(squared_norm, row)) for row in matrix]
    if by_rows:
        scale = Fraction(1, prod(norms))
    else:
        scale = Fraction(4**4, sum(norms)**4)
    return scale * squared_norm(determinant(matrix)), scale * squared_norm(permanent(matrix))


def check_at_unknown_ratio(det, per):
    if not 0 <= det <= 1:
        raise AssertionError(("det out of range", det))
    if det in (0, 1):
        if per > (1 if det == 1 else Fraction(9, 4)):
            raise AssertionError(("endpoint", det, per))
        return
    # Candidate determinant decreases and permanent increases in r. A rational
    # midpoint separating the two target levels certifies the comparison.
    low, high = Fraction(0), Fraction(1)
    for _ in range(512):
        midpoint = (low + high) / 2
        test_det, test_per = candidate(midpoint)
        if det <= test_det and per <= test_per:
            return
        if det >= test_det and per > test_per:
            raise AssertionError(("envelope", det, per, midpoint))
        if det > test_det:
            high = midpoint
        else:
            low = midpoint
    raise AssertionError(("could not certify", det, per))


def check_random_complex():
    rng = Random(934125)
    counts = Counter()
    for _ in range(256):
        matrix = [[ZZ_I(rng.randrange(-3, 4), rng.randrange(-3, 4))
                   for _ in INDICES] for _ in INDICES]
        if any(all(not entry for entry in row) for row in matrix):
            continue
        for by_rows in (False, True):
            det, per = normalized_values(matrix, by_rows)
            check_at_unknown_ratio(det, per)
            counts["cases"] += 1
    return counts["cases"]


def check_extremizers_and_rotations():
    # r, phases and permutations give exact extremizers including ones within
    # 10^-24 of either endpoint in r. Clear the common normalization via scale.
    ratios = [Fraction(1, 5), Fraction(3, 7), Fraction(100, 101)]
    for n in (10**4, 10**12, 10**24):
        ratios.extend((Fraction(1, n), Fraction(n-1, n)))
    phases = [ZZ_I(1, 0), ZZ_I(0, 1), ZZ_I(-1, 0), ZZ_I(0, -1)]
    equal = strict = 0
    for r in ratios:
        det, per = candidate(r)
        for shift in INDICES:
            matrix = [
                [phases[i] * phases[(2*j+shift) % 4] *
                 (r.denominator if (i+shift) % 4 == (3*j+1) % 4 else r.numerator)
                 for j in INDICES] for i in INDICES
            ]
            for by_rows in (False, True):
                if normalized_values(matrix, by_rows) != (det, per):
                    raise AssertionError(("extremizer", r, shift, by_rows))
                equal += 1
            for k in (2, 9, 10**8):
                # Apply a rational orthogonal, nonmonomial row rotation with
                # cos=(k^2-1)/(k^2+1), sin=2k/(k^2+1), clearing the denominator.
                c, s, h = k*k-1, 2*k, k*k+1
                rotated = [[c*x+s*y for x, y in zip(*matrix[:2])],
                           [c*y-s*x for x, y in zip(*matrix[:2])],
                           *[[h*x for x in row] for row in matrix[2:]]]
                observed_det, observed_per = normalized_values(rotated, False)
                if observed_det != det or observed_per >= per:
                    raise AssertionError(("fixed determinant rotation", r, shift, k))
                strict += 1
    return equal, strict


if __name__ == "__main__":
    sym = check_symmetric()
    general = check_random_complex()
    equalities, rotations = check_extremizers_and_rotations()
    print(f"PASS: {sym['total']} exact symmetric bounds "
          f"({sym['boundary']} zero diagonal/off-diagonal blocks, {sym['U > 4']} with U > 4), "
          f"{general} exact complex bounds, {equalities} exact extremizer checks, "
          f"{rotations} strict fixed-determinant rotations.")
