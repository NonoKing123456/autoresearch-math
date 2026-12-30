"""Finite diagnostics for the full inverse chart and (18.5)–(18.6).

Use three complex rows, so the common transverse component and the three
intersection residuals can all be nonzero. No route code is imported.
"""
import mpmath as mp


cyclic = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]


def rotation(v):
    b = 1 / mp.sqrt(1 + mp.norm(v)**2)
    U = mp.eye(v.rows + 1)
    U[0, 0] = b
    U[1:, 0] = b*v
    U[0, 1:] = -b*v.H
    U[1:, 1:] -= b*b*v*v.H/(1+b)
    return U


def norm_and_lines(X, p):
    G = X.H*X
    a, d = G[0, 0].real, G[1, 1].real
    top = (a+d+mp.sqrt((a-d)**2+4*abs(G[1, 0])**2))/2
    bottom = a+d-top
    assert 0 < bottom < top
    v = mp.matrix([top-d, G[1, 0]])
    v /= mp.norm(v)
    u = X*v/mp.sqrt(top)
    value = mp.sqrt(top)*mp.exp(mp.log1p((bottom/top)**(p/2))/p)
    return value, v, u


def observations(lines):
    sides = [1-abs(mp.fdot(lines[j], lines[k], conjugate=True))**2 for _, j, k in cyclic]
    assert min(sides) > 0
    return mp.matrix(sides)/sum(sides)


def errors(p, weights, step):
    raw = [weights[0]+step, weights[1]-step, mp.mpf(weights[2])]
    w = mp.matrix(raw)/sum(raw)
    sides = mp.matrix([5+step, 4, 3-2*step])
    a = sides/mp.fdot(w, sides)
    H = sum(a)**2-2*mp.fdot(a, a)
    s = sum(1/u for u in w)
    V = sum(ai/wi for ai, wi in zip(a, w))
    gamma = (s-3+2*mp.sqrt(s))/12
    b = (2+mp.j-step)/5
    t = 1-abs(b)**2
    d = [(1+mp.j+step)/9, -mp.j/7, (2-mp.j)/12]
    residual = [(1-mp.j)/3, (step+mp.j)/5, (2+mp.j)/4]
    r = [v/mp.sqrt(p) for v in residual]
    phase = [0, mp.mpf(1)/5, -mp.mpf(1)/4+step]
    x0 = 2*s/(t*t*H)
    x = x0*(mp.mpf(7)/5+step)
    h = mp.sqrt(x/p)
    m = [a[0]/3, a[1]/7, a[2]*(1+step)/5]

    z = [0, mp.sqrt(a[2]), (a[1]+a[2]-a[0]+mp.j*mp.sqrt(H))/(2*mp.sqrt(a[2]))]
    center = z[1]/2+mp.j*(a[1]-z[1]*z[2].real)/(2*z[2].imag)
    radius = abs(center)
    shift = (z[1]+z[2])/2+d[0]
    z = [u-shift for u in z]
    center -= shift
    B = [(z[j]+z[k])/2+d[i] for i, j, k in cyclic]
    assert abs(B[0]) < mp.mpf("1e-150")

    def columns(res):
        transverse = [b, b, b+sum(res)/(z[1]-z[0])]
        xi = mp.j*(abs(b)**2-abs(transverse[2])**2)/(2*(z[2]-z[0]).imag)
        linear = t-2*(mp.conj(xi)*(z[0]-center)).real
        g = (linear+mp.sqrt(linear**2-4*radius**2*abs(xi)**2))/(2*radius**2)
        c = [mp.matrix([mp.sqrt(g)*(u-center)+xi/mp.sqrt(g), v])
             for u, v in zip(z, transverse)]
        diff = [mp.matrix([0, res[i]])-z[i]*(c[j]-c[k]) for i, j, k in cyclic]
        C = [mp.matrix(2, 1), -diff[2], diff[1]]
        for i, j, k in cyclic:
            assert abs(mp.norm(c[i])-1) < mp.mpf("1e-150")
            assert mp.norm(C[j]-C[k]-diff[i]) < mp.mpf("1e-150")
        return c, C

    c0, C0 = columns([0, 0, 0])

    def imag_coeff(j, i):
        A = C0[j]+B[j]*c0[j]
        # The manuscript takes the inner product linear in its second entry.
        return (mp.conj(B[j])*z[i]-(A.H*c0[j])[0]*(z[i]-B[j])).imag

    delta = [imag_coeff(j, i)-imag_coeff(k, i) for i, j, k in cyclic]
    assert abs(sum(delta)-t*mp.sqrt(H)) < mp.mpf("1e-150")
    changes = [t*mp.sqrt(H)/(2*s)*(1/w[j]+1/w[k])-delta[i] for i, j, k in cyclic]
    chi = [0, -changes[2], changes[1]]
    c, C = columns(r)
    X = []
    for i in range(3):
        n = h*h*m[i]
        angle = h*(h*chi[i]+phase[i]/mp.sqrt(p))
        S = mp.matrix(3, 2)
        S[0, 0] = mp.exp(mp.log1p(-n)/p+mp.j*angle)
        S[1:, 1] = mp.exp(mp.log(n)/p)*c[i]
        Y = rotation(h*(C[i]+B[i]*c[i]))*S*rotation(mp.matrix([h*B[i]])).H
        X.append(w[i]*Y)
    singles = sum(norm_and_lines(Y, p)[0] for Y in X)
    pairs = [norm_and_lines(X[j]+X[k], p) for _, j, k in cyclic]
    total = norm_and_lines(X[0]+X[1]+X[2], p)[0]
    L = singles-total
    D = 2*singles-sum(pair[0] for pair in pairs)
    assert abs(singles-1) < mp.mpf("1e-150") and L > 0 and D > 0
    actual = p*D/(3*L)

    L0 = t*H/(2*V)
    P = V/(3*H*t)
    psi = lambda u: u-1-mp.log(u)
    T = mp.log(p)+2-mp.log(s/(2*H))-sum(wi*ai*mp.log(ai) for wi, ai in zip(w, a))
    prediction = P*(T+2*mp.log(t)+psi(x/x0))
    for i, j, k in cyclic:
        prediction += w[j]*w[k]/(w[j]+w[k]) * (
            (phase[j]-phase[k])**2+abs(residual[i])**2)/(6*L0)
        prediction += 2*w[i]*abs(d[i])**2*mp.log(p/(x*m[i]))/(3*L0)
        prediction += P*w[i]*a[i]*psi(4*m[i]/a[i])
    # Compare both normalizations of the shape, without reference to the frames.
    q = a/sum(a)
    Wq = mp.fdot(w, q)
    Hq = 1-2*mp.fdot(q, q)
    Vq = sum(q[i]/w[i] for i in range(3))
    R = Wq*Vq/(3*Hq)
    offset = 2-sum(w[i]*q[i]*mp.log(s*q[i]*Wq/(2*Hq)) for i in range(3))/Wq
    assert abs(R*(mp.log(p)+offset)-P*t*T) < mp.mpf("1e-145")
    assert R >= gamma
    return mp.matrix([actual-prediction, L/h**2-L0] + [
        e for side in (1, 2) for e in observations([pair[side] for pair in pairs])-q])


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    mp.mp.dps = 210
    p = mp.mpf("1e48")+mp.mpf("0.25")
    step = mp.mpf("1e-14")
    for weights in ((5, 3, 2), (120, 12, 1), (10000, 50, 1)):
        left, mid, right = (errors(p, weights, z) for z in (-step, 0, step))
        checks = [mid, (right-left)/(2*step), (right+left-2*mid)/step**2]
        norms = [mp.norm(x, mp.inf) for x in checks]
        print(weights, "value, first and second difference errors", *map(lambda x: mp.nstr(x, 6), norms))
        assert max(norms) < mp.mpf("1e-12")
