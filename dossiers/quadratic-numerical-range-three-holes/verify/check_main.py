"""Independent checks for PROOF_NOTE.md using only Python's standard library.

The planar grid is a diagnostic. Its adjacency counts need not equal the
topological count even when every individual membership test is exact.
"""

from fractions import Fraction as F
from itertools import product


def in_example(i, j, n):
    """Test membership exactly for the point with coordinates (i/n, j/n)."""
    # Solve 2 z w + conjugate(w)/2 = -z^2. The real determinant is
    # Delta=4|z|^2-1/4 and the Cramer numerator is -2|z|^2 z + conj(z)^2/2.
    # At Delta=0 a zero numerator is precisely consistency (rank one).
    # In that case the nonzero singular value is 1 and the shortest
    # solution has norm |z|^2=1/16, so the same inequality still works.
    r2 = i * i + j * j
    re = n * (i * i - j * j) - 4 * r2 * i
    im = -2 * n * i * j - 4 * r2 * j
    return 4 * (re * re + im * im) <= n * n * (16 * r2 - n * n) ** 2


def bounded_sizes(points, extent, diagonals):
    steps = [(a, b) for a, b in product((-1, 0, 1), repeat=2)
             if 0 < a*a + b*b <= (2 if diagonals else 1)]
    unseen = set(points)
    sizes = []
    exterior = 0
    while unseen:
        queue = [unseen.pop()]
        touches_border = False
        for i, j in queue:
            if abs(i) == extent or abs(j) == extent:
                touches_border = True
            for a, b in steps:
                nxt = (i+a, j+b)
                if nxt in unseen:
                    unseen.remove(nxt)
                    queue.append(nxt)
        if touches_border:
            exterior += 1
        else:
            sizes.append(len(queue))
    assert exterior == 1
    return sorted(sizes, reverse=True)


def check_example():
    assert in_example(0, 0, 4)
    assert in_example(1, 0, 4) and not in_example(-1, 0, 4)
    assert not in_example(0, 1, 4)
    for r in (F(1, 5), F(3, 10)):
        assert r*r < abs(2*r - F(1, 2))
    for n in (24, 48, 80):
        # All roots obey |z|^2 <= 2|z|+1/2, hence |z|<3.
        extent = 3*n
        outside = {(i, j) for i in range(-extent, extent+1)
                   for j in range(-extent, extent+1) if not in_example(i, j, n)}
        four = bounded_sizes(outside, extent, False)
        eight = bounded_sizes(outside, extent, True)
        print(f"1/{n} grid, bounded sample sizes, 4-neighbor {four}, 8-neighbor {eight}")
        assert len(eight) == 3


def check_conics():
    # A test of Lemma 2 for s=x+iy, beta=conj(s)/2 + t/16 + 2i*k.
    # The imaginary equation is X*Y=k with X=x+1/4 and Y=y.
    # A negative value of M places the lifted point inside the sphere.
    def M(X, Y):
        x = X - F(1, 4)
        t = 16 * (x*x - Y*Y - x/2)
        return x*x + Y*Y + t*t - 1

    assert M(0, 0) > 0
    # At k=0 the axes meet outside the ball. Both axes have two pieces.
    for a, b in ((F(1, 4), F(3, 4)), (-F(3, 7), F(3, 7))):
        horizontal = a > 0
        samples = [-2, a, (a+b)/2, b, 2]
        vals = [M(x, 0) if horizontal else M(0, x) for x in samples]
        assert all((-1)**i * v > 0 for i, v in enumerate(vals))

    # For a nonsplit hyperbola check eight alternating sign changes in
    # the cleared polynomial. These exhaust its degree, certifying four
    # pieces for this test case. Both signs of k are included.
    for k in (F(1, 1000), -F(1, 1000)):
        a = abs(k)*F(7, 3)
        xs = [-2, -a, 0, a, F(1, 100), F(1, 4), F(1, 2), F(3, 4), 2]
        # Here the leading term of t at X=0 is -16*k^2/X^2.
        vals = [x**4*M(x, k/x) if x else 256*k**4 for x in xs]
        assert xs == sorted(xs)
        assert all((-1)**i * v > 0 for i, v in enumerate(vals))
    print("Exact conic checks passed for k = 0 and k = +/-1/1000")


if __name__ == "__main__":
    check_conics()
    check_example()
