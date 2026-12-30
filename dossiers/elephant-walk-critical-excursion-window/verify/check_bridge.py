"""Independent checks for Sections 6 and 7. Uses only the standard library."""

from math import exp, expm1, fsum, isclose, log, pi, sqrt


def clock(lam, t):
    return -expm1(-lam * t) / lam if lam else t


def radial_density(v, x):
    return sqrt(2 / pi) * x**2 * exp(-x**2 / (2 * v)) / v**1.5


def radial_transition(v, x, y):
    # Spherical integral of the three-dimensional Gaussian transition.
    return (y / x * exp(-(y - x)**2 / (2 * v))
            * -expm1(-2 * x * y / v) / sqrt(2 * pi * v))


def check_two_times(lam, t, r):
    """Compare the two weightings in (9) with Gaussian bridge moments."""
    s, v, total = (clock(lam, q) for q in (t, r, 1))
    u = total - v
    norm = sqrt(2 / pi) / total**1.5
    # Component variances and covariance of the unscaled Gaussian bridge.
    a, b, c = s * (1 - s / total), v * (1 - v / total), s * u / total
    n = 160
    dx, dy = 12 * sqrt(a) / n, 12 * sqrt(b) / n
    mass, cross = [], []
    for i in range(n):
        x = (i + 0.5) * dx
        start = radial_density(s, x)
        for j in range(n):
            y = (j + 0.5) * dy
            end = radial_density(u, y)
            forward = start * radial_transition(v - s, x, y) * (end / y**2)
            reverse = end * radial_transition(v - s, y, x) * (start / x**2)
            assert isclose(forward, reverse, rel_tol=2e-13, abs_tol=1e-250)
            weight = dx * dy * forward / norm
            mass.append(weight)
            cross.append(weight * x**2 * y**2 * exp(lam * (t + r)))
    # Wick's formula, with the deterministic scaling from Z to W.
    expected = (9 * a * b + 6 * c**2) * exp(lam * (t + r))
    assert isclose(fsum(mass), 1, rel_tol=1e-12)
    assert isclose(fsum(cross), expected, rel_tol=1e-12)


def check_interpolation(lam, n):
    length = log(n)
    a = 0.5 + lam / (2 * length)
    # One excursion with a long ascent, then a long descent.
    path = [min(j, n - j) for j in range(1, n + 1)]
    z = [x / (j**a * sqrt(length)) for j, x in enumerate(path, 1)]
    w = [x / sqrt(j * length) for j, x in enumerate(path, 1)]
    times = [log(j) / length for j in range(1, n + 1)]
    bound = abs(lam) / 2 * max(1, exp(lam / 2)) * log(2) / length * max(z)
    for i in range(n - 1):
        for p in (0, 0.125, 0.5, 0.9, 1):
            t = (1 - p) * times[i] + p * times[i + 1]
            actual = (1 - p) * w[i] + p * w[i + 1]
            product = exp(lam * t / 2) * ((1 - p) * z[i] + p * z[i + 1])
            error = abs(actual - product)
            tolerance = 1e-13 * max(1, actual)
            assert error <= bound + tolerance
            if p in (0, 1):
                assert error <= tolerance


if __name__ == "__main__":
    for parameter in (-4, -1e-9, 0, 1e-9, 4):
        for times in ((0.1, 0.8), (0.32, 0.55), (0.75, 0.95)):
            check_two_times(parameter, *times)
    print("Both bridge weightings, total mass and mixed fourth moments passed.")
    for size in (4, 42, 2048):
        for parameter in (-0.2 * log(size), 0, 0.2 * log(size)):
            check_interpolation(parameter, size)
    print("Grid identities and interpolation bounds passed.")
