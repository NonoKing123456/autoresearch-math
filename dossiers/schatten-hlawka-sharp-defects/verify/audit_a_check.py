"""Independent adversarial checks for the Schatten-Hlawka proof (standard library).

The main test evaluates genuinely noncommuting triples from their Gram spectra.
No test imports the proof author's code or assumes a sharp finite-p constant.
"""

from decimal import Decimal as D, localcontext
from itertools import product


def norm(eigenvalues, p):
    magnitudes = tuple(abs(D(x)) for x in eigenvalues)
    scale = max(magnitudes)
    if not scale:
        return D(0)
    return scale * sum((x / scale) ** p for x in magnitudes) ** (1 / p)


def projection_triple(p, k, twist):
    # X_i = I - (1+s)u_i u_i*. The Gram matrix has diagonal 1 and
    # off-diagonal moduli k/p. Its cycle product has phase 0 or pi/2.
    # The pair and full spectra follow from the nonzero Gram eigenvalues.
    c = k / p
    if twist:
        roots = (D(3).sqrt(), D(0), -D(3).sqrt())
    else:
        roots = (D(2), -D(1), -D(1))
    gram = tuple(1 + c * x for x in roots)
    assert min(gram) >= 0
    s = (D(2).ln() / (p - 1)) ** (1 / (p - 1))
    single = norm((1, 1, -s), p)
    pair = norm((2, 2-(1+s)*(1+c), 2-(1+s)*(1-c)), p)
    total = norm(tuple(3-(1+s)*g for g in gram), p)
    L = (3*single-total) / (3*single)
    d12 = (2*single-pair) / (3*single)
    return L / (3*d12), L, d12, roots


def constant_term():
    ell = D(2).ln()
    b = ((4*ell/3).ln()-1)/2
    for twist, k in product((False, True), map(D, ('0', '0.125', '1', '3'))):
        previous = None
        for base in (10**4, 10**6, 10**8):
            p = D(base) + D('0.625')
            ratio, L, pair, roots = projection_triple(p, k, twist)
            # Each eigenvalue of the sum is its diagonal-case value minus
            # (1+s) k root/p. Raising it to p leaves exp(-2 k root).
            correction = (sum((-2*k*x).exp() for x in roots)/3).ln()/2
            error = abs(3*ell*ratio - p + p.ln()/2 - b + correction)
            assert previous is None or error < previous, (p, k, twist, error)
            previous = error
        assert error < D('0.00002'), (twist, k, error)
        assert abs(L-D(2)/3) < D('0.000001')
        assert abs(p*pair-2*ell/3) < D('0.000001')
        print(f"cycle phase {'pi/2' if twist else '0'}, k={k}: "
              f"constant-term error {error:.3g}")


def spectral_overlap():
    # U,V are rank-one projections with |<u,v>|=1-z. P is y times
    # the projection onto the weak eigenline of U+V. Includes crossings
    # of the dyadic thresholds and rank collapse at z=0.
    count = 0
    worst = D(0)
    for n, q, R, offset in product((0, 1, 5, 23, 100),
                                    map(D, ('1.00001','1.25','1.5')),
                                    map(D, ('2','8','32','512')),
                                    map(D, ('0.99999','1','1.00001'))):
        z = D(0) if n == 0 else D(2) ** -n
        y = z * offset
        lhs = min(y, z)**q
        separate = min(y, D(1))**q * z
        mixed = (1-z)**2
        bound = R**2 * separate + R**(-q) * mixed
        assert lhs <= 128*bound
        worst = max(worst, lhs/bound)
        count += 1
    print(f"(25) weak eigenline: {count} cases, largest pre-factor ratio {worst:.5f}")


def leading_line_gap():
    # For rank-one H,K, eigenvalues of their mean are 1-z,z. Test
    # the tangent lower bound in Appendix D where the small eigenvalue
    # vanishes or closes at a rate depending on the exponent.
    for p in map(D, ('379.25','1024','1000000.5')):
        theta = 1/(p-1)
        q = 1+theta
        for z in (D(0), D('0.5'), D('1e-50'), 1/p, p**(-D('0.125'))):
            assert 0 <= z <= D('0.5')
            power_gap = 1-(1-z)**q-z**q
            tangent = q*((1-z)**theta-z**theta)*z
            delta = 2*(1-norm((1-z,z),q))
            tol = D('1e-100')
            assert -tol <= tangent <= power_gap+tol
            assert power_gap <= q*delta/2+tol
    print("Appendix D tangent and norm gaps passed, including rank collapse")


def exact_boundaries():
    # At p=1 positive rank-one inputs may be noncommuting and pairwise
    # nonproportional. Use three unit columns with equal Gram overlaps.
    for c in map(D, ('0','0.125','0.5','1')):
        pair = norm((1+c,1-c), D(1))
        total = norm((1+2*c,1-c,1-c), D(1))
        assert pair == 2 and abs(total-3) < D('1e-104')
    # One-dimensional inputs with either sign, zero sums and zero weights.
    for a,b,c in product(range(-4,5), repeat=3):
        L = abs(a)+abs(b)+abs(c)-abs(a+b+c)
        defects = 2*(abs(a)+abs(b)+abs(c))-abs(a+b)-abs(a+c)-abs(b+c)
        assert 0 <= L <= defects
        if not (a*b*c):
            assert L == defects
    print("trace-norm common contacts and 729 scalar boundary triples passed")


if __name__ == '__main__':
    with localcontext() as ctx:
        ctx.prec = 115
        constant_term()
        spectral_overlap()
        leading_line_gap()
        exact_boundaries()
