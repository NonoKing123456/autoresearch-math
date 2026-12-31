"""Exact independent angle bounds and regular polygon allocation checks."""

from fractions import Fraction as Q
from math import cos, factorial, isclose, pi, sin, sqrt


def atan_sum(x, terms):
    return sum((-1)**i * x**(2*i+1) / (2*i+1) for i in range(terms))


def sine_sum(x, degree):
    return sum((-1)**i * x**(2*i+1) / factorial(2*i+1)
               for i in range((degree+1)//2))


def angle():
    # atan(1/2) + atan(1/3) = pi/4. Even term counts underestimate.
    lo, hi = Q("3.14159265358"), Q("3.14159265360")
    for terms in (18, 19):
        assert lo < 4*sum(atan_sum(Q(1, j), terms) for j in (2, 3)) < hi
    left = Q("30.0006048") * hi / 360
    right = Q("30.0006049") * lo / 360
    q1, q2 = Q("0.0669899371"), Q("0.0669899375")
    assert 0 < left < right < 1
    assert sine_sum(left, 9)**2 < q1
    assert sine_sum(right, 11)**2 > q2

    # Compare D(q) with margin by moving 1/2+margin to the right,
    # then squaring twice. Both sides are positive at each step.
    for q, margin, sign in [(q1, Q(7, 10**10), 1), (q2, -Q(8, 10**10), -1)]:
        a = Q(1, 2) + margin
        u = 4/(1+15*q) - 1/(1+3*q) - a*a
        assert a > 0 and u > 0
        assert sign * (u*u - 4*a*a/(1+3*q)) > 0
    print("Independent sine and signed rational bounds certify the transition bracket")


def polygon_allocations():
    checks = 0
    for d in range(3, 21):
        # Dynamic programming over all nonnegative counts, allowing empty arcs.
        # At fixed sum M the only allocation-dependent term is sum m_e^2.
        limit = 5*d - 1
        best = [m*m for m in range(limit+1)]
        for _ in range(1, d):
            best = [min(best[m-j] + j*j for j in range(m+1))
                    for m in range(limit+1)]
        for total, value in enumerate(best):
            n = total + d
            s = n % d
            # Compare the quadratic polynomials in R at three distinct values.
            for r in (Q(1, 2), Q(2, 3), Q(3, 4)):
                a = Q(n, d) - 2*r
                four_b = d*(d*a*a - 2*a*total + value)
                assert four_b == (d*(2*r-1))**2 + s*(d-s)
            checks += 1
    print(f"Exact regular polygon allocation minima passed for {checks} pairs (d, n)")


def polygon_normalization():
    # Numerical comparison with arXiv:2008.02681, Proposition 2.3.
    for d in range(3, 101):
        x = pi/d
        c = cos(2*x)
        r = 1/sqrt(1+3*cos(x)**2)
        for t in (2, 3, 10, 1000):
            published = (2*sin(x)**2*(3*c+5)
                         / (3*((t-1)*sqrt(6*c+10)+4)**2))
            normalized = published / (2*d*sin(x))**2
            predicted = 1/(12*(d*t+d*(2*r-1))**2)
            assert isclose(normalized, predicted, rel_tol=3e-15)
    print("Regular polygon normalization passed for d = 3 through 100")


if __name__ == "__main__":
    angle()
    polygon_allocations()
    polygon_normalization()
