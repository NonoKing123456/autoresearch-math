"""Independent adversarial tests for the partial-trace norm proof (stdlib only)."""

from cmath import rect
from decimal import Decimal, localcontext
from fractions import Fraction
from math import atan2, ceil, cos, fsum, pi, prod, sin
from random import Random


def characteristic(matrix):
    """Integer coefficients from Newton identities, including multiplicities."""
    n = len(matrix)
    power = [[int(i == j) for j in range(n)] for i in range(n)]
    traces = []
    coeff = [1]
    for k in range(1, n + 1):
        power = [[sum(x*y for x, y in zip(row, column))
                  for column in zip(*matrix)] for row in power]
        traces.append(sum(power[i][i] for i in range(n)))
        numerator = -sum(c*s for c, s in zip(coeff, reversed(traces)))
        assert numerator % k == 0
        coeff.append(numerator // k)
    return coeff


def upper_test(coeff, value):
    """All roots are real. P(value+t) has no positive root iff all coefficients >= 0."""
    shifted = [coeff[0]]
    for c in coeff[1:]:
        shifted = [shifted[0]] + [v + value*u for u, v in zip(shifted, shifted[1:])] + [
            c + value*shifted[-1]]
    return all(v >= 0 for v in shifted)


def check_three_by_three():
    # X=[H,Z; Z^T,-H]. Real circulants Z are normal even when nonsymmetric.
    # Dividing X by alpha=-min eig X makes M=(I+X/alpha)/2 a PSD completion.
    rng = Random(704980)
    for case in range(78):
        scale = [1, 64, 2**18][case % 3]
        kernel = [0, 4*scale, 0]
        h = [[scale*[6, 0, -6][i] if i == j else 0 for j in range(3)]
             for i in range(3)]
        if case >= 3:
            kernel = [k + rng.randrange(-8, 9) for k in kernel]
            for i in range(3):
                for j in range(i + 1):
                    h[i][j] = h[j][i] = h[i][j] + rng.randrange(-8, 9)
        z = [[kernel[(i-j) % 3] for j in range(3)] for i in range(3)]
        matrix = [h[i] + z[i] for i in range(3)]
        matrix += [[z[j][i] for j in range(3)] + [-x for x in h[i]] for i in range(3)]
        coeff = characteristic(matrix)
        assert coeff[1] == coeff[3] == 0
        reflected = [(-1)**i*c for i, c in enumerate(coeff)]
        if case < 3:
            for poly, root in ((coeff, 10*scale), (reflected, 8*scale)):
                assert upper_test(poly, root) and not upper_test(poly, root-1)
                assert sum(c*root**(6-i) for i, c in enumerate(poly)) == 0
            continue
        lo = Fraction(0)
        hi = Fraction(max(sum(map(abs, row)) for row in matrix))
        for _ in range(72):
            mid = (lo+hi)/2
            if upper_test(reflected, mid):
                hi = mid
            else:
                lo = mid
            # lo <= alpha, so this proves the desired inequality exactly.
            if upper_test(coeff, 5*lo/4):
                break
        else:
            raise AssertionError(("could not certify cubic bound", case))


def check_product_functional():
    # Evaluate the functional independently by positive boundary quadrature.
    # tau(t)(1+B)/(1-B) has real-part measure on B=1, with weights
    # tau(t)/|B'| from the simple poles. No decomposition of R is used.
    rng = Random(181911)
    for n in (2, 3, 9, 27, 28, 36):
        for case in range(4):
            radii = [rng.uniform(.03, .92) for _ in range(n)]
            angles = [rng.uniform(.04, 2*pi-.04) for _ in range(n)]
            if case == 1:
                radii[0] = 1e-10
                radii[-1] = .998
            if case == 2:
                angles[:] = [angles[0]]*n
                radii[:n//2+1] = [radii[0]]*(n//2+1)
            if case == 3:
                radii[:] = [.99]*n
                angles[:] = [angles[0]]*n
            points = [rect(q, a) for q, a in zip(radii, angles)]
            t = prod(radii)
            tau = (1-t)/(1+t)

            def argument(theta):
                return n*pi + 2*fsum(atan2((1+q)*sin((theta-a)/2),
                                           (1-q)*cos((theta-a)/2))
                                     for q, a in zip(radii, angles))

            start = ceil(argument(0)/(2*pi))
            nodes, weights = [], []
            for k in range(start, start+n):
                lo, hi = 0., 2*pi
                for _ in range(56):
                    mid = (lo+hi)/2
                    if argument(mid) < 2*pi*k:
                        lo = mid
                    else:
                        hi = mid
                z = rect(1, (lo+hi)/2)
                blaschke = prod((q-z*rect(1, -a))/(1-z*p.conjugate())
                                for q, a, p in zip(radii, angles, points))
                assert abs(blaschke-1) < 2e-10
                nodes.append(z)
                weights.append(tau/fsum((1-q*q)/abs(z-p)**2
                                        for q, p in zip(radii, points)))
            assert min(weights) > 0 and abs(fsum(weights)-1) < 2e-11
            for p in points:
                value = sum(w*(z+p)/(z-p) for z, w in zip(nodes, weights))
                assert abs(value-tau) < 2e-10, (n, case, p, value)


def check_peak_gain():
    # Resolve the loss at r and the much smaller increase from moving the peak.
    with localcontext() as ctx:
        ctx.prec = 200
        one = Decimal(1)
        r = Decimal(2).sqrt()-1
        limit = (one+Decimal(2).sqrt())/2
        curvature = 2*limit/(1+r*r)
        for n in (28, 29, 64, 128, 180):
            def defect(q):
                return (limit*(q-r)**2/(1+q*q)
                        + (1-q*q)*q**(n-1)/((1+q*q)*(1+q**(n-1))))

            def slope(q):
                # Logarithmic derivative of F_n.
                return (1/(1+q)-2*q/(1+q*q) + n*q**(n-1)/(1+q**n)
                        - (n-1)*q**(n-2)/(1+q**(n-1)))

            lo, hi = Decimal('.41420'), r
            assert slope(lo) > 0 > slope(hi)
            for _ in range(430):
                mid = (lo+hi)/2
                if slope(mid) > 0:
                    lo = mid
                else:
                    hi = mid
            at_peak = defect((lo+hi)/2)
            leading = limit*(1-r)*r**(n-1)
            assert abs(at_peak/leading-1) < Decimal('2e-7')
            gain = defect(r)-at_peak
            derivative_at_r = (limit-defect(r))*slope(r)
            predicted_gain = derivative_at_r**2/(2*curvature)
            assert abs(gain/predicted_gain-1) < Decimal('2e-6'), n


if __name__ == "__main__":
    check_three_by_three()
    print("Exact characteristic-polynomial tests passed for 78 order-three completions.")
    check_product_functional()
    print("Positive quadrature reproduced the product functional, including repeated points.")
    check_peak_gain()
    print("High-precision stationary-point and asymptotic tests passed through n=180.")
