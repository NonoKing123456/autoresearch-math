"""Numerical checks for PROOF_NOTE.md. Python 3 standard library only.

The checks use floating point and are independent of the proof. Run with
    python verify/check_main.py
"""

from math import cos, exp, expm1, fsum, lgamma, log, pi, sin, sqrt


def tail(s, m):
    """Approximate sum k^(-s) for k >= m >= 32 by Euler-Maclaurin."""
    coeffs = (1/12, -1/720, 1/30240, -1/1209600, 1/47900160,
              -691/1307674368000)
    total = m/(s-1) + 0.5
    factor = s/m
    for j, b in enumerate(coeffs, 1):
        total += b*factor
        factor *= (s + 2*j - 1)*(s + 2*j)/(m*m)
    return m**(-s) * total


def zeta(s):
    return sum(k**(-s) for k in range(1, 32)) + tail(s, 32)


def constants(p):
    """Compute B_p and D_p from their exact beta integrals."""
    a = sqrt(pi*p/2)
    b = a/sqrt(pi) * exp(lgamma((p+1)/2) - lgamma((p+2)/2))
    d = a*sqrt(2/pi) * exp(lgamma(p+1) - lgamma(p+1.5))
    return a, b, d


def lower(p, b, d):
    """Sum the scalar minima in (10) directly using a zeta value."""
    q = p+0.5
    scale = (b/(pi*pi*q*d))**(1/(q-1))
    return b*(4/3 - 2/pi**2 * (1-1/q)*scale*zeta(2+2/(q-1)))


def check_scalar(p, b, d):
    q = p+0.5
    for n in (1, 2, 20, 10**6, 10**60):
        w = 2/(pi*pi*n*n)
        u = log(2*d*q/(b*w))/(q-1)
        star = -expm1(-u)

        def cost(deficit):
            return b*w*deficit + 2*d*abs(1-deficit)**q

        for x in (0, star/2, star*1.1, 1, 1.5, 2):
            assert cost(x) >= cost(star)*(1-2e-12), (p, n, x)


def trial_cell(p, n):
    """Evaluate (13) divided by (-1)^n s_n without using (14).

    Isolate the pole at n. Expand the infinite tail starting at m in
    x^2/k^2 <= 1/4 and sum its first 24 terms by Euler-Maclaurin.
    """
    alpha = 2/p
    lam = (pi*pi*p)**(-1/p)
    m = max(32, 2*n+2)
    samples = [1.0] + [lam*k**(-alpha) for k in range(1, m)]
    others = [(samples[k], n-k, n+k) for k in range(1, m) if k != n]
    coeff = [lam*tail(alpha+2+2*j, m) for j in range(24)]

    def ratio(t):
        if t == 0:
            return 1.0
        x = n+t
        series = 0.0
        for value in reversed(coeff):
            series = value + x*x*series
        reg = 2*x*(fsum(s/((lo+t)*(hi+t)) for s, lo, hi in others)
                   - series)
        if n:
            reg += 1/x + samples[n]/(2*n+t)
        return sin(pi*t)/(pi*t) + sin(pi*t)/pi*reg/samples[n]

    return ratio


def mass(ratio, p, a):
    """Simpson quadrature over the whole cell."""
    steps = 2*max(160, int(10*sqrt(p)))
    return a*fsum((1 if j in (0, steps) else 4 if j % 2 else 2)
                  * abs(ratio(j/steps-0.5))**p
                  for j in range(steps+1))/(3*steps)


def main():
    assert abs(zeta(2) - pi*pi/6) < 2e-15
    # Complex step derivative of zeta at 2.
    zp = zeta(2+1e-18j).imag/1e-18
    kappa = 1/12 + log(pi*pi)/3 - 4*zp/pi**2
    print(f"kappa = {kappa:.12f}")
    print("p       p(H_p-1)-log(p)/3    scaled central error   max scaled R   max scaled cell error")
    for p in (4, 8.5, 32, 127.25, 512, 2048, 8192):
        a, b, d = constants(p)
        check_scalar(p, b, d)
        h = lower(p, b, d)
        inferred = p*(h-1)-log(p)/3
        assert abs(inferred-kappa)*p/log(p)**2 < 5
        assert abs(b-1+1/(4*p))*p*p < 0.1
        assert abs(d-1+3/(8*p))*p*p < 0.4
        assert abs(mass(lambda t: cos(pi*t), p, a)-b) < 1e-9
        linear = b*(1+1/3-2/pi**2*(pi*pi*p)**(-1/p)*zeta(2+2/p))
        central = mass(trial_cell(p, 0), p, a)
        central_error = (central-linear)*p**2/log(p)**2
        assert -1e-5 <= central_error <= 10
        max_r = max_cell = 0
        for n in (1, 2, 3, 10, 64, 1024, 4096):
            ratio = trial_cell(p, n)
            for t in (-0.5, -0.22, -0.001, 0.001, 0.22, 0.5):
                r = (ratio(t)-cos(pi*t))*pi/sin(pi*t)
                max_r = max(max_r, abs(r)*p/log(p))
            if n <= 64:
                diff = mass(ratio, p, a)-b
                max_cell = max(max_cell, abs(diff)*p/log(p)**2)
        assert max_r < 20 and max_cell < 20
        print(f"{p:<8g}{inferred:18.10f}{central_error:23.6f}"
              f"{max_r:16.6f}{max_cell:20.6f}")
    print("All checks passed.")


if __name__ == "__main__":
    main()
