"""Cold audit of the Fourier nodes, closed cells, and local curvature bounds.

Run with Python 3. No imports from the proposed proof or numerical libraries.
"""

from fractions import Fraction as Q
from itertools import product
from math import ceil, floor, isqrt


LINE = range(-2, 3)
CUTOFF = 192
SCALE = 2**48
FOURIER = Q("1558.54")


def require(condition, message):
    if not condition:
        raise ArithmeticError(message)


def cell_vertices():
    # Assign every closed unit tile by the band containing its midpoint.
    # The unassigned 2-by-2 block is covered by the local proof.
    cells = set()
    for i, j in product(range(16), range(40)):
        band = max(i, j)
        if band >= 2:
            side = min(8, 2 ** (band.bit_length() - 2))
            cells.add((i - i % side, j - j % side, side))

    nodes = {(0, 0)}
    for i, j, side in cells:
        require(i + side <= 16 and j + side <= 40, "cell beyond boundary")
        for dx, dy in product((0, side), repeat=2):
            nodes.add((i + dx, j + dy))

        # Bound the interpolation loss on the entire closed cell, including
        # cells straddling rho = 0.42, without splitting at that radius.
        rmin2 = Q(i*i + j*j, 64**2)
        upper_sq = (i + side)**2 + (j + side)**2
        rmax = Q(isqrt(256 * upper_sq) + 1, 1024)
        require(rmax < 1 and rmax**2 >= Q(upper_sq, 64**2), "radius enclosure")
        loss = Q(side, 64)**2 / rmin2 * (Q(895, 2) + Q(1295, 4)/(1-rmax)**2)
        require(loss < 368, ("interpolation loss", i, j, loss))

    require(len(cells) == 42 and len(nodes) == 63, "grid enumeration")
    return nodes


def line_inverse(weight):
    # Accumulate all finite moments as exact rationals. Off-diagonal terms
    # keep their signs. Round only once, after enclosing the infinite tail.
    # For |n| > CUTOFF, w >= 800 n^4. Summing the +/- majorants cancels
    # their off-diagonals and the integral test bounds the two diagonals.
    value = Q(2, 3 * 800 * CUTOFF**3)
    mixed = Q(0)
    derivative = Q(2, 800 * CUTOFF)
    for k in range(3, CUTOFF + 1):
        plus, minus = weight(k), weight(-k)
        require(min(plus, minus) > 0, "nonpositive exterior weight")
        pos, neg = 1/plus, 1/minus
        value += pos + neg
        mixed += k * (pos - neg)
        derivative += k*k * (pos + neg)

    # Each diagonal surplus is at least 1/SCALE. The off-diagonal error
    # is at most 1/(2*SCALE), so this is an upper bound in matrix order.
    a = ceil(SCALE * value) + 1
    b = round(SCALE * mixed)
    d = ceil(SCALE * derivative) + 1
    determinant = a*d - b*b
    require(a > 0 and determinant > 0, "indefinite Gram enclosure")
    return tuple(Q(SCALE * entry, determinant) for entry in (d, -b, a))


def check_positive(matrix):
    # Make a single dyadic lower enclosure of the entire assembled form.
    # The rounding error has absolute row sums <= n/2 in scaled units.
    n = len(matrix)
    work = [[Q(round(SCALE*m) - (n if i == j else 0))
             for j, m in enumerate(row)] for i, row in enumerate(matrix)]
    # Ordinary rational Schur complements in reverse mode order. Every
    # positive pivot splits off a positive square by congruence.
    while work:
        row = work.pop()
        pivot = row.pop()
        require(pivot > 0, ("nonpositive Schur pivot", len(work)))
        for i, remaining in enumerate(work):
            coefficient = remaining.pop() / pivot
            for j in range(len(remaining)):
                remaining[j] -= coefficient * row[j]


def certify_node(i, j):
    x, y = Q(i, 64), Q(j, 64)
    target = 1295 - 895*(x*x + y*y) if i or j else 1294
    # Test a slightly stronger target to detect marginal sign errors.
    target += Q(1, 1000)

    def weight(n, m):
        symbol = n*n + m*m + x*(n*n - m*m) + 2*y*n*m
        return FOURIER * symbol**2 - target

    modes = sorted(product(LINE, repeat=2), key=lambda mode: sum(t*t for t in mode))
    rows = {m: line_inverse(lambda n: weight(n, m)) for m in LINE}
    columns = {n: line_inverse(lambda m: weight(n, m)) for n in LINE}

    def entry(left, right):
        n, m = left
        k, ell = right
        result = weight(n, m) if left == right else Q(0)
        if m == ell:
            a, b, d = rows[m]
            result += a + b*(n + k) + d*n*k
        if n == k:
            a, b, d = columns[n]
            result += a + b*(m + ell) + d*m*ell
        return result

    check_positive([[entry(left, right) for right in modes] for left in modes])


def main():
    # Uniform tail bound for either running index. The off-diagonal
    # symbol contributes at worst -2.5 |n| for fixed indices in LINE.
    require(FOURIER*(Q(3, 4) - Q(5, 2*CUTOFF))**2
            - Q(1296, CUTOFF**4) > 800, "tail constant")
    require(FOURIER*Q("0.325")**2*81 > 1296, "discarded exterior modes")
    require(Q(8, 64**2) < Q("0.045")**2, "inner corner")
    # Both local coefficients are affine in lambda and C, so their minima
    # over the enclosing box occur at one of its four corners.
    margins = []
    for lam, c in product((1294, 1295), (97, Q("147.5"))):
        stretch = 2*lam - 4*c - 120 - 404/Q("0.74")
        shear = lam + 4*c - 120 - 16*(c-Q("66.5"))/Q("0.75")
        require(stretch > 1300 and shear >= 36, "local residual")
        margins.append(shear)
    require(min(margins) == 36, "local shear minimum")
    for point in sorted(cell_vertices()):
        try:
            certify_node(*point)
        except ArithmeticError as error:
            raise ArithmeticError(("node", point)) from error
    print("All 63 Fourier targets passed with 1/1000 extra margin.")
    print("Interpolation passed on all 42 closed cells. Local shear margin: 36.")


if __name__ == "__main__":
    main()
