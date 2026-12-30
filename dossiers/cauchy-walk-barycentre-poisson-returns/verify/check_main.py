"""Numerical checks of the local estimate in PROOF_NOTE.md, standard library only.

Use the integer law with characteristic function (1-|t|)_+ on [-pi,pi],
extended periodically. Its Fourier coefficients are 1/(2*pi) at zero and
(1-cos(k))/(pi*k^2) at nonzero integers k, all nonnegative. It has a_n=n.
We integrate the exact lattice inversion formula for the marked window
and compare it with the limiting Fourier transform. These finite numerical
checks are independent of the proof.
"""

from math import ceil, cos, exp, floor, fsum, pi, sin, sqrt


def midpoint(func, radius, subdivisions):
    step = 2 * radius / subdivisions
    return step * fsum(func(-radius + (i + 0.5) * step)
                       for i in range(subdivisions))


def limiting_transform(v):
    """Twice L(v) because the spatial window [-1,1] has length two."""
    def integrand(u):
        end = v + u
        if v * end >= 0:
            area = (abs(v) + abs(end)) / 2
        else:
            area = (v * v + end * end) / (2 * abs(u))
        return exp(-area)

    return midpoint(integrand, 72.0, 144000) / pi


def marked_window(n, v, targets, subdivisions=14400):
    """Return n H_n E[1{|H_n(G_n-x)|<=1} exp(i v S_n/n)] at each x."""
    assert abs(v) < n
    harmonic = fsum(1 / k for k in range(1, n + 1))
    # n G_n has the law of sum_j j X_j jointly with S_n.
    ranges = [(ceil(n * x - n / harmonic), floor(n * x + n / harmonic))
              for x in targets]
    # Inversion frequency t for n G_n belongs to [-pi,pi]. For a nonzero
    # product all j*t+v/n must stay in [-1,1], since the gap between
    # successive support intervals is 2*pi-2 > pi and |v/n| < 1.
    # At u=n^2*t the product is at most exp(-|u|/2+|v|). Each window
    # contributes a factor bounded by its number of lattice sites.
    radius = min(pi * n * n, n + abs(v), 72.0)
    if radius == 72.0:
        largest = max(hi - lo + 1 for lo, hi in ranges)
        assert harmonic / (2*pi*n) * largest * 4*exp(abs(v)-36) < 1e-10
    step = 2 * radius / subdivisions
    totals = [0j] * len(targets)
    for i in range(subdivisions):
        u = -radius + (i + 0.5) * step
        t = u / (n * n)
        product = 1.0
        for j in range(1, n + 1):
            factor = 1 - abs(j * t + v / n)
            if factor <= 0:
                product = 0.0
                break
            product *= factor
        for index, (lo, hi) in enumerate(ranges):
            size = hi - lo + 1
            ratio = size if t == 0 else sin(size * t / 2) / sin(t / 2)
            phase = (lo + hi) * t / 2
            totals[index] += product * ratio * complex(cos(phase), -sin(phase))
    return [total * step * harmonic / (2*pi*n) for total in totals]


def main():
    exact_one = 1 / (2*pi) + 2 * (1 - cos(1)) / pi
    assert abs(marked_window(1, 0, [0])[0] - exact_one) < 1e-7
    assert abs(limiting_transform(0) - 4/pi) < 1e-7
    targets = [0, sqrt(2)]
    for v in (0.0, 1.5, 4.0):
        limit = limiting_transform(v)
        print(f"v={v:g}  limiting transform={limit:.8f}")
        for n in (32, 128, 512):
            values = marked_window(n, v, targets)
            errors = [abs(val - limit) for val in values]
            print(f"  n={n:3}  x=0 {values[0]:.7f}  "
                  f"x=sqrt(2) {values[1]:.7f}  max error {max(errors):.5g}")
            if v == 0:
                assert all(val.real >= 0 and abs(val.imag) < 1e-10
                           for val in values)
            if n == 512:
                assert max(errors) < 0.03
                coarse = marked_window(n, v, targets, subdivisions=7200)
                assert max(abs(a - b) for a, b in zip(coarse, values)) < 1e-4
    print("All checks passed.")


if __name__ == "__main__":
    main()
