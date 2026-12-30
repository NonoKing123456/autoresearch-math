"""Exact arithmetic for the scalar bounds in PROOF_NOTE.md. Standard library only."""
from fractions import Fraction as Q


def check_rows():
    # Coefficients in increasing order for the row slack times 100(1+x^2)^2.
    h = [1, 0, 1]

    def product(a, b):
        c = [0] * (len(a) + len(b) - 1)
        for i, u in enumerate(a):
            for j, v in enumerate(b):
                c[i + j] += u * v
        return c

    p = [365 * a - 8 * b - 2 * c for a, b, c in zip(
        product(h, h), [28, 0, 53, 0, 0], product([1, 2, 1], [47, 0, 22]))]
    assert p == [47, -188, 168, -88, 321]
    assert 4 * (12*p[4]) * (2*p[2]-300) > (6*p[3])**2
    z = Q(2, 5)
    value = sum(a*z**i for i, a in enumerate(p))
    slope = sum(i*a*z**(i-1) for i, a in enumerate(p) if i)
    assert value == Q(791, 625) and slope == -Q(1708, 125)
    assert value > slope**2 / 600
    assert (3*Q(73, 20)+Q(9, 2)-12)**2 < 12


def check_intervals():
    # All entries in hundredths, including the strict upper bound.
    rows = [
        (9, 14, 100, 300, 773), (14, 19, 80, 250, 772),
        (19, 24, 55, 220, 771), (24, 30, 35, 195, 772),
        (30, 36, 19, 175, 772), (36, 42, 10, 160, 772),
        (42, 60, 0, 145, 773), (60, 88, 0, 125, 773),
    ]
    certificates = [
        (7727, 7705, 1260), (7711, 7698, 1107), (7708, 7700, 872),
        (7712, 7706, 671), (7715, 7708, 468), (7714, 7708, 338),
        (7727, 7694, 43), (7681, 7728, 4),
    ]
    previous = Q(9, 100)
    assert len(rows) == len(certificates)
    for row, (left, right, lower) in zip(rows, certificates):
        a, b, t, k, upper = [Q(n, 100) for n in row]
        assert a == previous and a < b and 0 <= t <= 1 and k > 0
        assert not t or b < Q(3, 5)
        assert 2 + k*(1+b) < 6
        g = 49*t/(6-10*b) if t else Q(0)
        K = 2+k
        for d, M in [(a, left), (b, right)]:
            s = Q(11, 40) if d == Q(88, 100) else Q(0)
            L = Q(3, 2)-d/2+3/(4*k)
            A = K/6 + k*(d/3-1) - g + k*(b+2*s)/6
            B = L+K*(d/3-1)+k*(d-d*d/3)+11*t/6+g*d-k*(2*b*s+s*s)/6
            C = 6-4*d+2*d*d+L+K*(d-d*d/3)-7*t*d/6+t*t/(6*K)+k*b*s*s/6
            # Compare at four distinct points to check the cubic expansion.
            for e in (Q(0), b/3, 2*b/3, b):
                Y = d-e-d*d/3+d*e/3+e*e/6
                F = (6-4*d+2*d*d+L*(1+e)+(K+k*e)*Y
                     + t*(11*e-7*d)/6+g*e*(d-e)+t*t/(6*K))
                assert C+B*e+A*e**2 == F+k*(b-e)*(e-s)**2/6
            assert -100*A > lower > 0
            bound = C-max(B, Q(0))**2/(4*A)
            assert bound < Q(M, 1000) <= upper and (upper-6)**2 < 3
            print(f"d = {float(d):.2f}, endpoint bound {float(bound):.9f} < {float(upper)}")
        previous = b
    assert previous == Q(22, 25)


def check_small():
    D = Q(9, 100)
    assert Q(52, 100)**2 > 3*D and Q(173, 100)**2 < 3
    assert (Q(202, 100) + Q(3, 2) + 49*D/(6-10*D)
            < (1-D)*(2+Q(173, 100)/Q(6, 10)))
    assert 1-4*D > 0 and (1-4*D)**2 > 3*D/(1-D)
    assert (2-4*D)**2 < 3


if __name__ == "__main__":
    check_rows()
    check_intervals()
    check_small()
    print("All rational inequalities passed.")
