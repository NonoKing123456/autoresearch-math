"""Numerical checks for PROOF_NOTE.md. Run with Python 3, standard library only."""

from math import ceil, exp, expm1, fsum, log, log1p, sqrt


def integrate(fun, left, right, density=512):
    """Composite Simpson rule with an even number of subintervals."""
    n = 2 * ceil((right - left) * density / 2)
    step = (right - left) / n
    interior = fsum((4 if i % 2 else 2) * fun(left + i * step)
                    for i in range(1, n))
    return step * (fun(left) + fun(right) + interior) / 3


def finite_check(q, n):
    """Find the shooting root and recover the vector directly from w_k."""
    m = q - 1
    p = q / m

    def shoot(lam, vector=None):
        z = 1.0
        total = 1.0
        for k in range(1, n + 1):
            w = z - lam / k
            if w <= 0 or k == n:
                return k, w
            ratio = w**m
            if vector is not None:
                entry = total * ratio / k
                vector.append(entry)
                total += entry
            z = w * ((k + 1) / (k + ratio)) ** (1 / m)

    lo, hi = 0.0, 1.0
    for _ in range(64):
        mid = (lo + hi) / 2
        if shoot(mid)[1] > 0:
            lo = mid
        else:
            hi = mid
    vector = [1.0]
    k, residual = shoot(hi, vector)
    assert k == n and abs(residual) < 1e-10
    total = numerator = 0.0
    for k, entry in enumerate(vector, 1):
        total += entry
        numerator += (total / k) ** p
    quotient = numerator / fsum(entry**p for entry in vector)
    assert abs(hi * quotient - 1) < 1e-10
    if q == 2 and n == 2:
        # Largest eigenvalue of [[5/4, 1/4], [1/4, 1/4]].
        assert abs(quotient - (3 + sqrt(5)) / 4) < 1e-12


def profile(s, density):
    # Replace the negative tail past -50 by its affine denominator.
    # All discarded exponential tails are negligible at these s values.
    def g(u):
        return expm1(u) - u + s

    phi = integrate(lambda u: 1 / g(u), -50, 50, density) - log(49 + s)
    j = integrate(lambda u: u*u * exp(u) / (2 * g(u)**2), -50, 50, density)
    return phi, j


def integral_residual(q, s, phi, j):
    """Q times the remainder in (12), using an analytic left tail."""
    upper = q * expm1(log(q) / (q - 1))

    def integrand(u):
        return 1 / (expm1(q * log1p(u / q)) - u + s)

    assert q > 50
    center = integrate(integrand, -50, upper, 1024)
    normalized = center - log(49 + s) + log1p((s - 1) / q)
    return q * (normalized - phi) - (s - 2 + j)


def approximate_b(steps):
    b = 1.0
    for k in range(1, steps + 1):
        b = (k * exp(1 / k) * b + 1) / (k + 1)
    return b - log(steps + 1)


def partial_discrepancy(q, s, steps):
    """Sum P_k - ell_k through a finite prefix by one integral in y."""
    m = q - 1
    lam = exp(-log(q) / m) * (1 + s / m) / q
    y = 1.0
    for k in range(1, steps + 1):
        z = y ** (-1 / m)
        assert z > lam / k
        y = (y * exp(-m * log1p(-lam / (k * z))) + 1 / k) / (1 + 1 / k)

    def integrand(v):
        return 1 / (1 + v * (m * lam * v ** (1 / m) - 1))

    return integrate(integrand, 1, y) - log(steps + 1)


def stopping_check(q, s):
    """Run through the last step and integrate in the original z variable."""
    m = q - 1
    lam = exp(-log(q) / m) * (1 + s / m) / q
    z = 1.0
    for k in range(1, 100001):
        w = z - lam / k
        if w <= 0:
            break
        z = w * ((k + 1) / (k + w**m)) ** (1 / m)
    else:
        raise AssertionError("Unexpectedly long shooting run")

    def integrand(t):
        return 1 / (lam - (t - t**q) / m)

    last = integrate(integrand, 0, z, 1024)
    assert 0 < last <= 2 / k
    return k, integrate(integrand, 0, 1, 16384) - log(k)


def main():
    for q in (2, 3.5, 8, 21.25):
        for n in (1, 2, 37, 1000):
            finite_check(q, n)
    print("16 finite shooting and quotient checks passed")
    steps = 50000
    prefix_b = approximate_b(steps)
    longer_b = approximate_b(10 * steps)
    print(f"b_(k+1) - log(k+1) at k={steps} and {10 * steps}: "
          f"{prefix_b:.9f}, {longer_b:.9f}")
    assert abs(prefix_b - longer_b) < 0.0002
    for q, s in ((4, 2), (5.25, 3), (7.5, 4), (8, 6), (10, 9)):
        n, discrepancy = stopping_check(q, s)
        print(f"Q={q:5.2f} s={s} stop={n:5d} full discrepancy={discrepancy:.8f}")
        # Empirical tolerance for these five cases only.
        assert abs(discrepancy - (longer_b - 1)) < 0.02
    print("      s           Q    scaled integral error    prefix error vs b")
    for s in (0.125, 1.0, 6.0):
        phi, j = profile(s, 1024)
        coarse_phi, coarse_j = profile(s, 512)
        assert abs(phi - coarse_phi) + abs(j - coarse_j) < 1e-11
        errors = []
        for q in (100.25, 1000.25, 100000.25):
            integral = integral_residual(q, s, phi, j)
            discrete = partial_discrepancy(q, s, steps) - (prefix_b - 1)
            print(f"{s:7.3f} {q:11.2f} {integral:24.9g} {discrete:20.9g}")
            errors.append(abs(integral) + abs(discrete))
        assert errors[-1] < 0.002 and errors[-1] < errors[0] / 10
    print("All checks passed. Prefix tests do not estimate the full stopping time.")


if __name__ == "__main__":
    main()
