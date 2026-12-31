"""Independent checks for the level-set and compactness arguments. Python 3.9+."""

from math import cos, fsum, isclose, pi, sin, sqrt
from random import Random


def simpson(function, subdivisions):
    """Composite Simpson rule on [0, pi/2], including both endpoints."""
    step = (pi / 2) / subdivisions
    odd = fsum(function(i * step) for i in range(1, subdivisions, 2))
    even = fsum(function(i * step) for i in range(2, subdivisions, 2))
    return step * (function(0) + function(pi / 2) + 4 * odd + 2 * even) / 3


def bisect_root(function, left, right):
    left_is_positive = function(left) > 0
    assert left_is_positive != (function(right) > 0)
    for _ in range(64):
        mid = (left + right) / 2
        if (function(mid) > 0) == left_is_positive:
            left = mid
        else:
            right = mid
    return (left + right) / 2


def triangle_profile(t, subdivisions):
    # The equilateral triangle has 0<x<1, 3y^2<(1-x)^2, area 1/sqrt(3).
    # Its torsion function is x*((1-x)^2-3y^2)/4. Integrate the vertical
    # chords of {u>t} to get area, excess torsion, and the coarea density.
    def polynomial(x):
        return x * (1 - x)**2 - 4 * t

    left = bisect_root(polynomial, 0, 1 / 3)
    right = bisect_root(polynomial, 1 / 3, 1)
    third = bisect_root(polynomial, 1, 2)
    span = right - left

    def chord(theta):
        x = left + span * sin(theta)**2
        product_root = span * sin(theta) * cos(theta)
        shape = sqrt((third - x) / x)
        # dx/dtheta = 2*product_root. Factor the cubic to cancel both
        # endpoint singularities in the density before numerical integration.
        volume = 4 * product_root**2 * shape
        excess = volume * product_root**2 * (third - x) / 6
        density = 8 / (x * shape)
        return volume, excess, density

    return tuple(simpson(lambda theta: chord(theta)[i], subdivisions)
                 for i in range(3))


def check_triangle():
    mean_torsion = 1 / 60
    maximum = 1 / 27
    levels = sorted({1e-5, .001, .01, .99, .99999, *(i / 40 for i in range(1, 40))})
    previous_ratio = mean_torsion
    for fraction in levels:
        t = fraction * maximum
        # Near t=0 the coarea integrand peaks at x of order t.
        subdivisions = max(2048, int(32 / sqrt(fraction)) // 2 * 2)
        coarse = triangle_profile(t, subdivisions)
        fine = triangle_profile(t, 2 * subdivisions)
        assert all(isclose(a, b, rel_tol=2e-8) for a, b in zip(coarse, fine))
        volume, excess, density = fine
        assert volume**2 < 3 * excess * density
        ratio = excess / volume**3
        assert ratio > previous_ratio
        previous_ratio = ratio
    # Check the distribution normalization independently by integrating on
    # vertical chords of the entire triangle, including its corners.
    area = simpson(lambda angle: 4 * sin(angle) * cos(angle)**3, 1024)
    torsion = simpson(lambda angle: (2 / 3) * sin(angle)**3 * cos(angle)**7, 1024)
    assert isclose(area, 1, rel_tol=1e-9)
    assert isclose(torsion, mean_torsion, rel_tol=1e-9)
    print(f"{len(levels)} triangle superlevels passed strict coarea and monotonicity checks")


def ball_eigenvalue(k):
    if k == 1:
        return pi**2 / 4
    if k == 3:
        return pi**2
    assert k == 2

    def bessel_j0(x):
        terms = [1.0]
        for j in range(1, 24):
            terms.append(terms[-1] * (-(x / (2 * j))**2))
        return fsum(terms)

    return bisect_root(bessel_j0, 2, 2.5)**2


def check_slices():
    # Physical domain: xi_i = x_i/l_i, |xi|^2 + |y-C xi|^2 < 1.
    # The sections in y are shifted k-balls, shrinking to points at the rim.
    # The full ellipsoid u=(1-Q)/(2 tr Q) provides an independent exact T/V.
    rng = Random(93811)
    tests = 0
    for m in (1, 2, 4, 8):
        for k in (1, 2, 3):
            n = k + m
            eigenvalue = ball_eigenvalue(k)
            for shear in (0, 1, 3):
                columns = [[shear * rng.uniform(-1, 1) for _ in range(k)]
                           for _ in range(m)]
                norms_sq = [fsum(v*v for v in column) for column in columns]
                shear_bound = sqrt(fsum(norms_sq))
                # Base polar coordinate |xi|=sin(theta), section radius=cos(theta).
                def weight(theta):
                    return sin(theta)**(m - 1) * cos(theta)**(k + 1)

                volume = simpson(weight, 1024)
                integrated = simpson(lambda t: weight(t) * cos(t)**2, 1024)
                sliced_torsion = integrated / (volume * k * (k + 2))
                assert isclose(sliced_torsion, 1 / (k * (n + 2)), rel_tol=1e-10)
                assert eigenvalue * sliced_torsion < pi**2 / 12
                previous_width = float("inf")
                for scale in (256, 4096, 65536, 1048576):
                    lengths = [scale**(i + 1) for i in range(m)]
                    trace = k + fsum((1 + sq) / length**2
                                     for sq, length in zip(norms_sq, lengths))
                    true_torsion = 1 / ((n + 2) * trace)
                    assert true_torsion < sliced_torsion * (1 + 1e-10)
                    # In |xi_i|<q/sqrt(m), all sections contain the same
                    # centered ball of radius h. The product trial gives an
                    # upper bound, while Poincare on each fiber gives the lower.
                    q = 1 / sqrt(scale)
                    h = sqrt(1 - q*q) - shear_bound*q
                    assert h > 0
                    upper = eigenvalue / h**2 + (pi**2 / 4) * m / q**2 * fsum(
                        1 / length**2 for length in lengths)
                    width = upper - eigenvalue
                    assert 0 < width < previous_width
                    previous_width = width
                    tests += 1
                assert width / eigenvalue < .04
                assert upper * true_torsion < pi**2 / 12
    print(f"{tests} sheared ellipsoid spectral brackets and torsion slicing checks passed")


if __name__ == "__main__":
    check_triangle()
    check_slices()
