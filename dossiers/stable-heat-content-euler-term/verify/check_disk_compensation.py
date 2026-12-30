"""Check (15) on disks by integrating the exact two-disk loss.

The common radial prefactor 2*pi*c_alpha cancels from the comparison.
Run with Python 3, using only the standard library.
"""

from math import asin, exp, fsum, gamma, log, pi, sqrt


def residual(diameter, distance):
    """Linear term minus the area lost from one of two congruent disks."""
    x = distance / diameter
    if x >= 1:
        return diameter * distance - pi * diameter**2 / 4
    if x < 0.01:
        # Avoid cancellation in the lens formula by integrating
        # 1 - sqrt(1-x*x) term by term near zero.
        u = x*x
        return diameter**2 * x**3 * (1/6 + u*(1/40 + u*(1/112 + u*5/1152)))
    return diameter**2 * (x - (asin(x) + x*sqrt(1-x*x))/2)


def integral(diameter, alpha, eps):
    # Integrate f(eps*r) r^(-1-alpha) dr in the variable s=log r.
    # Above r=diameter/eps the disks are disjoint, giving an exact tail.
    split = diameter / eps
    low, high = -40, log(split)
    n = 120000
    step = (high-low) / n

    def integrand(k):
        s = low + k*step
        return residual(diameter, eps*exp(s))*exp(-alpha*s)

    body = step/3 * fsum((1 if k in (0, n) else 4 if k % 2 else 2)*integrand(k)
                         for k in range(n+1))
    tail = (diameter*eps*split**(1-alpha)/(alpha-1)
            - pi*diameter**2*split**(-alpha)/(4*alpha))
    return body + tail


def predicted(diameter, alpha, eps):
    # Two integrations by parts at unit scale give the integral of
    # r^(1-alpha) f''(r) divided by alpha*(alpha-1). The second derivative
    # is r/sqrt(diameter^2-r^2) below the diameter and zero above it.
    p = (3-alpha)/2
    beta = gamma(p)*gamma(0.5)/gamma(p+0.5)
    return eps**alpha * diameter**(2-alpha) * beta / (2*alpha*(alpha-1))


if __name__ == "__main__":
    worst = 0
    for diameter in (0.25, 5.0):
        for alpha in (1.01, 1.5, 1.99):
            for eps in (0.0001, 0.2, 1.0, 3.0):
                actual = integral(diameter, alpha, eps)
                expected = predicted(diameter, alpha, eps)
                error = abs(actual/expected-1)
                assert error < 1e-8, (diameter, alpha, eps, actual, expected)
                worst = max(worst, error)
    print(f"Disk compensation, maximum relative error = {worst:.3g}")
