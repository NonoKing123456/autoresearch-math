"""Reproduce the rational certificate and run supplementary numerical checks.

Run with Python 3.9+ using only the standard library. NumPy, if available,
adds larger matrix samples. Only the integer enclosure is a certificate.
"""
from decimal import Decimal as D, localcontext
from math import hypot, isqrt, log
from random import Random


def iroot(x, k):
    lo, hi = 0, 1 << ((x.bit_length() + k - 1) // k)
    while hi - lo > 1:
        m = (lo + hi) // 2
        if m**k <= x:
            lo = m
        else:
            hi = m
    assert lo**k <= x < (lo + 1)**k
    return lo


def certificate():
    S = 10**25

    def norm(a, b, c):
        d = isqrt(S**2 * ((a - c)**2 + 4*b*b))
        values = [abs(S*(a+c) + sign*d)//2 for sign in (-1, 1)]
        assert min(values) >= 2
        def endpoint(upper):
            L = sum(iroot((v + (2 if upper else -2))**5 // S, 4)
                    + int(upper) for v in values)
            return iroot(S*L**4, 5) + int(upper)
        return endpoint(False), endpoint(True)

    x, z, q, m = [norm(*args) for args in
                  [(800,291,106), (96,0,-212), (1600,0,212), (896,291,-106)]]
    num = [2*x[i]+z[i]-1696*S for i in (0,1)]
    den = [4*x[i]+2*z[i]-q[1-i]-2*m[1-i] for i in (0,1)]
    print("scaled numerator", num, "denominator", den)
    assert 3887108556627690720812614597 <= num[0] <= num[1] <= 3887108556627690720812614621
    assert 3268707359891430429833106999 <= den[0] <= den[1] <= 3268707359891430429833107057
    assert 118918830248*den[1] < 10**11*num[0]
    assert 10**11*num[1] < 118918830249*den[0]


def large_p():
    with localcontext() as ctx:
        ctx.prec = 70
        ell = D(2).ln()
        constant = ((4*ell/3).ln()-1)/2
        for exponent in [32, 100, 1000, 10000, 10**6, 10**9]:
            p = D(exponent)
            theta = 1/(p-1)
            t = ell*theta
            a = t**theta
            v = (2+a**p)**(1/p)
            pair = 2*(1+2*((1-a)/2)**p)**(1/p)
            L = 3*v-(2-a)*D(3)**(1/p)
            ratio = L/(3*(2*v-pair))
            remainder = 3*ell*ratio-p+p.ln()/2-constant
            print(f"p={exponent:10d}  expansion error {remainder:.9g}")
            assert abs(remainder) < 3*p.ln()**2/p
            inverse_error = 1/ratio - 3*ell/p - 3*ell*(p.ln()/2-constant)/p**2
            assert abs(inverse_error) < 12*ell*p.ln()**2/p**3
            assert abs(2-2/v+t*(1-a/v)-(2+t-(2+t**(1+theta))**(1/(1+theta)))) < D("1e-60")
        assert abs(remainder) < D("1e-6")


def small_matrices():
    """Test (25), (31) and the pairing identities without an eigensolver.

    Represent a Hermitian 2 by 2 matrix as c I + v dot Pauli. The two
    eigenvalues are c +/- |v|, and tr(AB) is twice the four-vector dot product.
    """
    rng = Random(20261229)

    def add(*matrices):
        return tuple(map(sum, zip(*matrices)))

    def scale(a, matrix):
        return tuple(a*x for x in matrix)

    def dot(a, b):
        return sum(x*y for x, y in zip(a, b))

    def spectrum(matrix):
        c, *v = matrix
        r = hypot(*v)
        axis = scale(1/r, v) if r else (0., 0., 1.)
        return (c+r, c-r), axis

    def mapped(matrix, f):
        (x, y), axis = spectrum(matrix)
        a, b = f(x), f(y)
        return ((a+b)/2, *scale((a-b)/2, axis))

    def positive_power(matrix, q):
        return mapped(matrix, lambda x: x**q if x > 1e-13 else 0.)

    def norm(matrix, p):
        x, y = spectrum(matrix)[0]
        return (abs(x)**p + abs(y)**p)**(1/p)

    def overlap(a, b, q):
        x, u = spectrum(a)
        y, v = spectrum(b)
        c = min(1., max(-1., dot(u, v)))
        return sum(max(0., min(x[i], y[j]))**q * (1+(c if i == j else -c))/2
                   for i in range(2) for j in range(2))

    def sample():
        return tuple(rng.uniform(-1, 1) for _ in range(4))

    for k in range(256):
        q = rng.uniform(1.00001, 1.5)
        P, U, V = [positive_power(sample(), 1) for _ in range(3)]
        if k % 4 == 0:
            # Nearly parallel rank-one ranges. The small eigenvalue of U+V
            # points along the second coordinate, the support of P.
            h = 2.**(-1-k % 15)
            U = ((1+h*h)/2, h, 0., (1-h*h)/2)
            V = (U[0], -h, 0., U[3])
            P = (h*h, 0., 0., -h*h)
        left = overlap(P, add(U, V), q)
        for R in (2, 4, 16, 128):
            rhs = R**2*(overlap(P, U, q)+overlap(P, V, q))+R**(-q)*overlap(U, V, q)
            assert left <= 128*rhs+1e-12

        p = (6, 12, 24, 48)[k % 4]
        theta = 1/(p-1)
        q, t = 1+theta, log(2)*theta
        X = [sample() for _ in range(3)]
        total_norm = sum(norm(x, p) for x in X)
        X = [scale(1/total_norm, a) for a in X]
        w = [norm(x, p) for x in X]
        Y = [scale(1/b, x) for b, x in zip(w, X)]
        pairs = [add(X[i-1], X[i-2]) for i in range(3)]
        H = [mapped(scale(1/norm(x, p), x), lambda z: z*abs(z)**(p-2)) for x in pairs]
        Dtotal = 2-sum(norm(x, p) for x in pairs)
        e = sum(b*(1+2*dot(y, h)) for b, y, h in zip(w, Y, H))
        assert abs(2*dot(add(*X), add(*H))-(1+e-Dtotal)) < 1e-10
        total = 0.
        for i in range(3):
            T = add(H[i-1], H[i-2], scale(-t, H[i]))
            total += 2*w[i]*dot(Y[i], T)
            signs = (-1, 1)
            M = {s: positive_power(scale(s, H[i]), 1) for s in signs}
            Z = {s: positive_power(scale(s, Y[i]), 1) for s in signs}
            A = {s: add(positive_power(scale(s, H[i-1]), 1),
                        positive_power(scale(s, H[i-2]), 1), scale(t, M[-s]))
                 for s in signs}
            n = sum(norm(a, q)**q for a in A.values())**(1/q)
            lower = 0.
            for s in signs:
                F = add(Z[-s], scale(-1, positive_power(scale(1/n, A[-s]), theta)))
                square = mapped(F, lambda z: z*z)
                lower += 2*((1-1/p)*(n/t)**theta*dot(positive_power(M[s], 2-q), square)
                            +dot(M[s], Z[s]))
            assert (n-2*dot(Y[i], T))/t >= lower-2e-8
        assert abs(Dtotal+t*e-(2+t-total)) < 1e-10
    print("256 overlap and signed contact trials passed (standard library)")


def matrix_checks(np):
    rng = np.random.default_rng(20261229)
    def eig(A):
        x, U = np.linalg.eigh(A)
        return x.clip(min=0), U
    def overlap(P, Q, q):
        x, U = eig(P)
        y, V = eig(Q)
        return np.sum(np.minimum(x[:,None], y)**q * abs(U.conj().T @ V)**2)
    def psd(n):
        U = np.linalg.qr(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))[0]
        x = 2.**rng.uniform(-32,0,n)
        x[rng.random(n)<0.35] = 0
        return (U*x) @ U.conj().T
    largest = 0.
    for k in range(250):
        n = int(rng.integers(2, 11))
        P, U, V = [psd(n) for _ in range(3)]
        if k % 5 == 0:
            h = 2.**(-1-k%15)
            u, v = np.array([1., h]), np.array([1., -h])
            U, V, P = np.outer(u,u), np.outer(v,v), np.diag([0.,2*h*h])
        q = rng.uniform(1.00001, 1.5)
        left = overlap(P,U+V,q)
        for R in [2, 4, 16, 128]:
            rhs = R**2*(overlap(P,U,q)+overlap(P,V,q))+R**(-q)*overlap(U,V,q)
            largest = max(largest, left/(rhs+1e-14))
            assert left <= 128*rhs+1e-12
        # Exact two-basis upper estimate for the positive trace power.
        x,A = eig(U)
        y,B = eig(V)
        upper = np.sum((x[:,None]+y)**q * abs(A.conj().T@B)**2)
        assert np.sum(eig(U+V)[0]**q) <= upper+1e-12
    print(f"largest sampled ratio in (25) before absolute constant {largest:.6g}")


def signed_tests(np):
    """Check signs, weights and normalizations in (20), (31), (34), (35)."""
    rng = np.random.default_rng(20261230)
    tr = lambda A: np.trace(A).real

    def power(P, exponent):
        x, U = np.linalg.eigh(P)
        # Numerical projection of exact kernels before small positive powers.
        return (U * np.where(x > 1e-13, x, 0.)**exponent) @ U.conj().T

    def norm(P, exponent):
        x = np.abs(np.linalg.eigvalsh(P))
        return x.max() * np.sum((x/x.max())**exponent)**(1/exponent)

    def contact(P, p):
        x, U = np.linalg.eigh(P)
        return (U * (np.sign(x)*(np.abs(x)/norm(P,p))**(p-1))) @ U.conj().T

    for p in (6, 12, 24, 48):
        theta = 1/(p-1)
        q = 1+theta
        t = np.log(2)*theta
        for case in range(32):
            X = []
            for i in range(3):
                B = rng.normal(size=(3,3))+1j*rng.normal(size=(3,3))
                A = np.eye(3)
                A[i,i] = -t**theta
                X.append(A + (B+B.conj().T)*10.**(-5+case/6))
            w = np.array([norm(A,p) for A in X])
            Y = [A/b for A,b in zip(X,w)]
            H = [contact(sum(X)-A,p) for A in X]
            w /= w.sum()
            U = sum(b*A for A,b in zip(Y,w))
            Dtotal = sum(w[i]+w[j]-norm(w[i]*Y[i]+w[j]*Y[j],p)
                         for i,j in [(0,1),(0,2),(1,2)])
            e = sum(w[i]*(1+tr(Y[i]@H[i])) for i in range(3))
            assert abs(tr(U@sum(H))-(1+e-Dtotal)) < 1e-10
            total = 0.
            for i in range(3):
                j, k = (i+1)%3, (i+2)%3
                T = H[j]+H[k]-t*H[i]
                total += w[i]*tr(Y[i]@T)
                signs = (-1, 1)
                M = {s: power(s*H[i],1) for s in signs}
                V = {s: power(s*Y[i],1) for s in signs}
                P = {s: power(s*H[j],1)+power(s*H[k],1) for s in signs}
                A = {s: P[s]+t*M[-s] for s in signs}
                n = sum(tr(power(A[s],q)) for s in signs)**(1/q)
                lower = 0.
                for s in signs:
                    F = V[-s]-power(A[-s]/n,theta)
                    lower += ((1-1/p)*(n/t)**theta*tr(power(M[s],2-q)@F@F)
                              +tr(M[s]@V[s]))
                assert (n-tr(Y[i]@T))/t >= lower-2e-8
                # Direct Jensen bound used to derive (20).
                scalar_sum = 0.
                for s in signs:
                    x,B = np.linalg.eigh(power(s*H[j],1))
                    y,C = np.linalg.eigh(power(s*H[k],1))
                    scalar_sum += np.sum(((x[:,None]+y).clip(min=0)/2)**q
                                         *abs(B.conj().T@C)**2)
                assert sum(tr(power(P[s]/2,q)) for s in signs) <= scalar_sum+1e-10
            assert abs(Dtotal+t*e-(2+t-total)) < 1e-10
    print("128 complex triples passed the signed contact checks")


if __name__ == "__main__":
    certificate()
    large_p()
    small_matrices()
    try:
        import numpy as np
    except ModuleNotFoundError as exc:
        if exc.name != "numpy":
            raise
        print("NumPy unavailable. Optional larger-matrix samples omitted.")
    else:
        matrix_checks(np)
        signed_tests(np)
