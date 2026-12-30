"""Numerical cross-checks for PROOF_NOTE.md using only the standard library.

The checks sample finite parameters and are independent of the proof.
"""
from math import cosh, exp, fsum, lgamma, log, log1p, pi, sqrt


def coordinate_log_mass(tau, j):
    """Difference of two Poisson(tau/2) variables, summed about the mode."""
    j = abs(j)
    m = tau / 2
    mode = int((sqrt(j * j + tau * tau) - j) / 2)
    leading = -tau + (2 * mode + j) * log(m) - lgamma(mode + 1) - lgamma(mode + j + 1)
    terms = [1.0]
    value = 1.0
    for i in range(mode, 0, -1):
        value *= i * (i + j) / (m * m)
        terms.append(value)
        if value < 1e-18:
            break
    value = 1.0
    i = mode
    while value >= 1e-18:
        i += 1
        value *= m * m / (i * (i + j))
        terms.append(value)
    return leading + log(fsum(terms))


def lattice_check():
    for d in (3, 5, 8):
        errors = []
        for n in (101, 200, 401, 800):
            tau = n * n / (d * log(n))
            # Half-lattice rounding, signed offsets, and a more distant image.
            sites = (0, n // 2, -(n // 2 + 1), 3 * n // 2)
            errors.append(max(abs(coordinate_log_mass(tau, j) +
                                  0.5 * log(2 * pi * tau) + j * j / (2 * tau))
                              for j in sites))
        print(f"d={d} maximum coordinate log errors", errors)
        assert all(a > b for a, b in zip(errors, errors[1:]))
        assert errors[-1] < 0.06


def spatial_bound_check():
    for d in (3, 4, 9):
        for u in (d / 64, d / 500, d / 10000):
            for i in range(501):
                r = i / 1000
                t = d * r / (2 * u)
                # Compare the log factor in (6) to log(1+t^2/32).
                log_factor = (1 - r) * t + log1p(exp(-2 * t)) - log(2)
                assert log_factor + 1e-14 >= log1p(t * t / 32)


def integrated_log_mass(L, beta, d, g, s, r):
    """Log of scaled continuum occupation with the nearest images.

    Simpson quadrature in v=A*(1/u-1/s) on [0,48] avoids the sharp
    boundary layer. The input r is a tuple of nonzero displacements.
    """
    A = d * d / 8
    log_prefactor = (beta * L - A / s + d * log(2) + (d / 2) * log(d / (2 * pi))
                     + (2 - d / 2) * log(s) - log(A * g))
    step = 1 / 64
    intervals = 48 * 64

    def term(i):
        v = i * step
        inverse_u = 1 / s + v / A
        exponent = -v + (d / 2 - 2) * log1p(s * v / A)
        for offset in r:
            t = d * offset * inverse_u / 2
            exponent += log(cosh(t)) - offset * t
        weight = 1 if i in (0, intervals) else (4 if i % 2 else 2)
        return weight * exp(exponent)

    return log_prefactor + log(step * fsum(term(i) for i in range(intervals + 1)) / 3)


def profile_error(d, beta, L):
    # A test constant is sufficient. The leading slopes hold for every fixed g>0.
    g = 1.5
    h = (8 * beta * beta / d) * L ** 3
    D = d * L - (d / 2) * log(h / pi)
    approx = d * d / (8 * beta * L)
    lo, hi = approx / 2, 2 * approx
    for _ in range(56):
        s = (lo + hi) / 2
        if integrated_log_mass(L, beta, d, g, s, ()) < log(D):
            lo = s
        else:
            hi = s
    errors = []
    for z, y in ((-1.0, ()), (0.0, (1.0,)), (0.8, (1.2, -0.5)), (0.0, ())):
        r = tuple(offset / sqrt(h) for offset in y)
        mass = exp(integrated_log_mass(L, beta, d, g, s + z / h, r))
        errors.append(abs(mass - D - z - sum(offset ** 2 for offset in y)))
    return max(errors)


if __name__ == "__main__":
    lattice_check()
    spatial_bound_check()
    for dimension, exponent in ((3, 0.25), (4, 1.0), (8, 3.0)):
        errors = [profile_error(dimension, exponent, L) for L in (1000, 10000, 100000)]
        print(f"d={dimension} beta={exponent} maximum profile errors", errors)
        assert errors[0] > errors[1] > errors[2]
        assert errors[2] < 0.005
    print("All checks passed.")
