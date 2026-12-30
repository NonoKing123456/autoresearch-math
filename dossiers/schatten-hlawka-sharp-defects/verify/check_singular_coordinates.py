"""Independent finite tests for Sections 10.5, 11.3 and 11.4 of MASTER_PROOF.md.

Run python -X utf8 verify/check_singular_coordinates.py with NumPy installed.
The diagnostics check identities and specific examples, without estimating
universal comparison constants.
"""
import numpy as np


def norm(s, p):
    return s[0]*np.exp(np.log1p((s[1]/s[0])**p)/p)


def loss_split(Y, Z, p):
    r, q = 1/p, p/(p-1)
    A, y, BH = np.linalg.svd(Y, full_matrices=False)
    C, z, DH = np.linalg.svd(Z, full_matrices=False)
    V = A @ BH
    T = np.outer(A[:, 0], BH[0])
    first = np.outer(C[:, 0], DH[0])
    alpha, delta = z
    den = norm(z, q)
    m, n = (delta/den)**q, y[1]**p
    b = lambda x: r*(x-1)-np.expm1(r*np.log(x))
    scalar = den*(m*b(n/m)+(1-m)*b((1-n)/(1-m)))
    vector = np.sum(abs(V @ DH.conj().T-C)**2, axis=0)
    error = np.linalg.norm(T-first)**2
    angle = alpha-np.vdot(Z, T).real
    assert (alpha-delta)*error/2-2e-14 <= angle <= (alpha+delta)*error/2+2e-14
    split = scalar + y[1]*(z @ vector)/2 + (y[0]-y[1])*angle
    actual = den-np.vdot(Z, Y).real
    assert abs(split-actual) < 3e-14
    assert abs(scalar-(den-z @ y)) < 3e-14
    assert scalar >= -1e-14
    return n, vector, error, actual


def random_frames(rng, rows):
    return np.linalg.qr(rng.standard_normal((rows, 2)) +
                        1j*rng.standard_normal((rows, 2)))[0]


def check_splittings():
    rng = np.random.default_rng(20261230)
    for k in range(600):
        p = rng.uniform(10., 2000.)
        rows = 2+k % 5
        n = 10.**rng.uniform(-7., -.31)
        y = np.array([1-n, n])**(1/p)
        Y = (random_frames(rng, rows)*y) @ random_frames(rng, 2).conj().T
        z = np.array([1.5, 10.**rng.uniform(-6., 0.)])
        Z = (random_frames(rng, rows)*z) @ random_frames(rng, 2).conj().T
        loss_split(Y, Z, p)
    print("600 rectangular scalar, polar and rank-one loss decompositions passed")


def witness(p, conjugate):
    l = np.log(p)
    t = 1/(2*p)
    d = 1-(l-np.log(1.5))/p
    a, b, c = 1-(1+d)*t, (1+d)*np.sqrt(t*(1-t)), d-(1+d)*t
    unit = norm([1., d], p)
    Y = []
    for z in np.exp((1-2*conjugate)*2j*np.pi*np.arange(3)/3):
        Y.append(np.array([[a, -b*z.conjugate()], [b*z.conjugate(), c*z],
                           [0, 0], [0, 0], [0, 0], [0, 0]])/unit)
    L = 1-a/unit
    u, v, R = [], [], []
    D, pair_error = 2., 0.
    for i in range(3):
        left, s, right = np.linalg.svd((Y[i-1]+Y[i-2])/3, full_matrices=False)
        D -= norm(s, p)
        pair_error += norm(s, p)-s[0]
        x, y = left[:, 0], right[0].conj()
        phase = np.exp(-1j*np.angle(np.vdot(v[0], y))) if v else 1.
        u.append(phase*x)
        v.append(phase*y)
        R.append(np.outer(x, y.conj()))
    vector_cost, scalar_cost, intrinsic = 0., 0., 0.
    e = []
    for i in range(3):
        j, k = (i+1) % 3, (i+2) % 3
        n, vector, error, _ = loss_split(Y[i], R[j]+R[k], p)
        intrinsic += ((p*n-1.5)**2 + (l/L)*error +
                      (p/L)*vector[0] + p*vector[1])
        g, h = np.vdot(v[j], v[k]), np.vdot(u[j], u[k])
        e.append((g-h)/L)
        H = (1-abs(g))/2
        dual = 1-norm([1-H, H], p/(p-2))
        Q = sum(1-np.linalg.norm(Y[i] @ v[m])**2 for m in (j, k))/2
        assert Q >= dual-2e-14
        mean = (np.outer(v[j], v[j].conj()) + np.outer(v[k], v[k].conj()))/2
        _, frame = np.linalg.eigh(mean)
        _, y, bh = np.linalg.svd(Y[i], full_matrices=False)
        sine2 = abs(bh[0] @ frame[:, 0])**2
        rhs = ((1-H)*(1-y[0]**2)+H*(1-y[1]**2)
               +(1-2*H)*(y[0]**2-y[1]**2)*sine2)
        assert abs(rhs-Q) < 3e-14
        scalar_cost += Q/3
        vector_cost += sum(np.linalg.norm(Y[i] @ v[m]-u[m])**2
                           for m in (j, k))/6
    assert abs(D-vector_cost-scalar_cost+pair_error) < 1e-14
    phase_error = min(np.linalg.norm(np.array(e)-sgn*2j*np.sqrt(3))
                      for sgn in (1, -1))
    vec = vector_cost/L**2
    assert abs(vec-3) < 30*l**2/p
    assert phase_error < 100*l/p
    assert intrinsic < 100*l**2/p
    return vec, phase_error, intrinsic, np.imag(sum(e))



def prescribed_losses():
    from decimal import Decimal as D, localcontext
    with localcontext() as ctx:
        ctx.prec = 180
        for p in (D('1e6'), D('1e12'), D('1e24'), D('1e40')):
            l = p.ln()
            scales = (1/l, l.sqrt(), (-l.sqrt()).exp(), D(1))
            for scale in scales:
                L = scale/p
                gamma = -L.ln()/p
                d = 1-gamma
                unit = (1+d**p)**(1/p)
                s = (unit*L-(unit-1))/(1+d)
                assert 0 < s < 1
                a, b2, c = 1-(1+d)*s, (1+d)**2*s*(1-s), d-(1+d)*s
                gap = ((2*a-c)**2+4*b2).sqrt()
                high, low = (2*a+c+gap)/2, (2*a+c-gap)/2
                assert 0 < low < high*D('.75')
                pair = high*(1+(low/high)**p)**(1/p)
                J = p*(2-pair/unit)/(3*L)
                assert abs(1-a/unit-L) < D('1e-160')
                assert abs(J/l-1) < 3/l.sqrt()
                # Exact two-by-two Taylor prediction including the scale term.
                assert abs(J-(gamma*p+scale+D(2)/3)) < 100*l**2/p
    print("16 prescribed-loss tests passed, including pL tending to zero and infinity")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    check_splittings()
    prescribed_losses()
    for p in (512.5, 2048, 32768, 524288):
        plus, minus = witness(p, False), witness(p, True)
        assert np.allclose(plus[:3], minus[:3]) and plus[3]*minus[3] < 0
        print(f"p={p} vector cost/L^2={plus[0]:.9f}, phase error={plus[1]:.6g}, "
              f"sum of (1.11)={plus[2]:.6g}")
