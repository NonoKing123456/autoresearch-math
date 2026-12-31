"""Run with python -S verify/check_main.py. Uses only the standard library."""
from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from math import factorial


def mul(p, q):
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i+j] += a*b
    return out


def inv(p, n):
    """Reciprocal power series through degree n."""
    out = [F(1)/p[0]]
    for i in range(1, n+1):
        out.append(-sum(p[j]*out[i-j] for j in range(1, min(i+1, len(p))))/p[0])
    return out


def mean(p):
    """Integral on 0 <= v <= 1 of a polynomial in c = v*(1-v)."""
    return sum(a*F(factorial(i)**2, factorial(2*i+1)) for i, a in enumerate(p))


def smooth_terms():
    # Normal moments from the folded Gaussian. All per-ray results here
    # are in units of a_i/(4*pi). The integrated A'' is -1 and b is -1/2.
    i30 = [-F(1, 2), 0, 3]
    i50 = [-1, 0, 0, 20]
    i32 = [-1, 3, 0, 2]
    bulk = mean([0, 0, 0, 1])
    a2 = 12*bulk - 6*mean([0]+i30) - F(1, 20)
    b = 120*bulk - 2 - 6*mean(i50)
    shift = -(-2 - 6*mean(i32))/2 + F(1, 20)
    assert (a2, b, shift) == (F(57, 140), 4, -F(57, 140))
    normal = -a2 - b/2
    polar = normal - shift
    # Both rays, now in units of sin(alpha)/pi.
    assert 2*normal == -F(337, 70) and 2*polar == -4
    return 2*polar, 2*normal


def exp_series(q):
    # u/(exp(q*u)-1)
    return inv([q**i/F(factorial(i)) for i in range(1, 8)], 6)


def exact_checks():
    polar, normal = smooth_terms()
    # x = acosh(1+z)^2 = z*X(z). Check composition by cosh.
    X = [F(2), -F(1, 3), F(4, 45), -F(1, 35)]
    power = [F(1)]
    comp = [F(0)]*5
    for i in range(1, 5):
        power = mul(power, [0]+X)
        for j in range(5):
            comp[j] += power[j]/factorial(2*i)
    assert comp == [0, 1, 0, 0, 0]
    # Nonconstant analytic coefficients of log(u) = log(z*X(z))/2.
    l1 = X[1]/(2*X[0])
    l2 = X[2]/(2*X[0])-l1**2
    assert (l1, l2) == (-F(1, 12), F(11, 720))
    cosech = inv([F(1, factorial(2*i+1)) for i in range(4)], 3)
    cosech_half = inv([F(1, 4**i*factorial(2*i+1)) for i in range(4)], 3)
    # After multiplication by q these comparisons are polynomial of
    # degree at most six. Include both singular test angles by extension.
    for q in map(F, ['1/2','8/15','2/3','3/4','1','7/6','3/2','2','3','11/2']):
        d1, d2, d3 = (q**(2*i-1)-1/q for i in [1, 2, 3])
        A = d3/5040 + d2/1440 + d1/360
        B = d3/30240 + d2/2880 + d1/360
        S = exp_series(q)[::2]
        diff = [a-b/q for a, b in zip(S, exp_series(F(1))[::2])]
        sphere = mul(diff, cosech_half)
        assert sphere[1]/32 - sphere[2]/2 + 12*sphere[3] == 2*A
        moments = []
        logs = []
        for m in [0, 1, 2]:
            # Solve (F-S)''-m^2(F-S)=m^2*S recursively for powers
            # u^(2j+1) times log(u) and the analytic odd correction.
            log, reg = F(0), F(0)
            G = S[:]
            for j in range(3):
                k = 2*j+1
                log = m*m/q if j == 0 else m*m*log/(k*(k-1))
                if j:
                    reg = (m*m*(S[j]+reg)-(2*k-1)*log)/(k*(k-1))
                G[j+1] += reg
            # G(x) is u times the regular odd part. Divide by sinh(u).
            g = mul(G, cosech)
            analytic = 4*(g[0]*inv(X, 3)[3] + g[2]*X[1] + g[3]*X[0]**2)
            ratio = mul([F(m**(2*i+2), factorial(2*i+1))/q for i in range(3)], cosech)
            assert ratio[1]*X[1]+ratio[2]*X[0]**2 == 0  # no z^2 log z
            logs.append(4*(ratio[0]*l2+ratio[1]*X[0]*l1))
            moments.append(analytic+logs[-1])
        radial, first, second = moments
        assert radial == 16*B
        assert first == q**5/1890 + q**3/225 + 3733/(9450*q)
        assert second == q**5/1890 + q**3/900 - 60511/(18900*q)
        assert logs[1:] == [11/(180*q), -49/(45*q)]
        assert q*(logs[1]-logs[2]/4) == F(1, 3)
        anis = q*(first-second/4)
        polynomial = 2*q**6+21*q**4
        assert 5040*anis == polynomial+6025
        assert 30240*(-4*anis-polar)/(-24) == polynomial+985
        assert 30240*(-4*anis-normal)/(-24) == polynomial-41
    print('PASS: exact lune, logarithmic moments and both smooth subtractions.')


def numerical_checks():
    # Independent evaluation of the damped Bessel sum, with no ODE.
    # Lagrange interpolation of w^6 times the sum at z=w^2.
    with localcontext() as ctx:
        ctx.prec = 68
        step = D('0.004')
        nodes = range(1, 19)
        weights = []
        for i in nodes:
            p = [F(1)]
            for j in nodes:
                if i != j:
                    p = mul(p, [-F(j, i-j), F(1, i-j)])
            weights.append(D(p[6].numerator)/D(p[6].denominator)/step**6)
        for number in ['0.61', '0.7', '1.7', '2', '3', '4']:
            q = D(number)
            radial = q == 2
            # For anisotropy divide out sin(alpha)/alpha.
            if radial:
                expected = 16*sum((q**(2*j-1)-1/q)/den for j, den in
                                  [(1, 360), (2, 2880), (3, 30240)])
            else:
                expected = (2*q**6+21*q**4+6025)/(5040*q)
            estimate = D(0)
            for i, coeff in zip(nodes, weights):
                w = step*i
                h = 1+w*w
                r = (h*h-1).sqrt()
                u = (h+r).ln()
                decay = (-q*u).exp()
                term = D(1)
                value = D(0)
                for n in range(1, int(115/(q*u))+2):
                    term *= decay
                    v = q*n
                    x = v*v
                    weight = 1 if radial else x/(x-1)-x/(4*(x-4))
                    value += weight*term*((x-1)*r*r+3*v*h*r+3*h*h)
                estimate += coeff*2*w**6*value/r**5
            err = abs(estimate-expected)
            print('q =', number, 'radial' if radial else 'anisotropic',
                  'scaled moment error =', format(err, '.3E'))
            assert err < D('1e-8')


if __name__ == '__main__':
    exact_checks()
    numerical_checks()
