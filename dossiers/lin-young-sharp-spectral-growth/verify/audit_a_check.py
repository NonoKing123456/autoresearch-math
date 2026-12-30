"""Cold audit. Exact rational checks run with Python alone.

With mpmath installed, also check the original fractional-power quotient
at 240 decimal digits, including rank-deficient and noncommuting examples.
"""
from fractions import Fraction as F
from itertools import permutations
from random import Random


def product(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)]
            for row in a]


def det(a):
    total = 0
    for cols in permutations(range(len(a))):
        term = 1
        for i, col in enumerate(cols):
            term *= (-1)**sum(k > col for k in cols[:i]) * a[i][col]
        total += term
    return total


def exact_checks():
    # Propagate the gap equations starting at alpha_0=0, without using
    # the proposed formula for any intermediate endpoint.
    for j in (1, 2, 3, 5, 15, 80, 512):
        k = F(3**(j-1)-1, 3**j-1)
        endpoint = F(0)
        for _ in range(j):
            previous = endpoint
            endpoint = 1-k+previous/3
            assert previous < endpoint
        assert endpoint == 1 and previous/3 == k
    assert F(2, 39)-F(1, 24) == F(1, 104)
    assert F(1, 18)-F(1, 24) == F(1, 72)

    # Test the least singular value in the original coordinates by
    # Sylvester's criterion, independently of the triangularization by K.
    for t in map(F, (1, F(10001, 10000), 2, 7, 10**30)):
        h, k, n = t**9, t**12, t**13
        w = [[1, 0, 0], [0, 1, 0], [1/h, 1/k, 1]]
        a = product(product(w, [[t**12, 0, 0], [0, t**16, 0], [0, 0, 1]]),
                    list(zip(*w)))
        v = [[1/h, 1/k, -1], [0, 1/k, -1], [0, 0, -1]]
        triple = product([[n/3, 0, 0], [0, n/3, 0], [0, 0, F(1, 3)]],
                         product(list(zip(*v)), product(v, a)))
        gram = product(list(zip(*triple)), triple)
        for i in range(3):
            gram[i][i] -= (t**4 / 729)**2
        for size in (1, 2, 3):
            assert det([row[:size] for row in gram[:size]]) > 0


def power(mp, matrix, p):
    eig, basis = mp.eighe((matrix + matrix.H)/2)
    noise = max(1, max(abs(x) for x in eig)) * mp.mpf("1e-215")
    assert min(eig) >= -noise
    return basis * mp.diag([x**p if x > noise else 0 for x in eig]) * basis.H


def complex_gaps(mp):
    # Prescribe S itself so its repeated eigenvalues and nullspace are exact.
    rng = Random(1071)
    for spectrum in ([1], [1, 1, 0], [2**36, 1, 1, 0],
                     [3**18, 30, 30, 1, 1], [2**30, 2**15, 8, 1]):
        n = len(spectrum)
        effects = []
        for offset in (0, 1):
            raw = mp.matrix([[mp.mpc(rng.randint(-8, 8), rng.randint(-8, 8))
                              for _ in spectrum] for _ in spectrum])
            unitary, _ = mp.qr(raw)
            weights = [mp.mpf((i+offset) % 4)/6 for i in range(n)]
            effects.append(unitary * mp.diag(weights) * unitary.H)
        effects.append(mp.eye(n)-effects[0]-effects[1])
        root = mp.diag([mp.sqrt(x) for x in spectrum])
        for j, lam in enumerate(spectrum, start=1):
            if not lam:
                continue
            x, y, z = [root*e*root/lam for e in effects]
            m = power(mp, y, mp.mpf(1)/6)
            q = mp.diag([int(i >= j-1) for i in range(n)])
            assert min(mp.eighe(m-m*q*m, eigvals_only=True)) >= -mp.mpf("1e-90")
            t = power(mp, z, mp.mpf(1)/6)*m*power(mp, x, mp.mpf(2)/3)
            sj = mp.svd(t, compute_uv=False)[j-1]
            budget = mp.root(mp.mpf(spectrum[0])/lam, 6)
            roots = [mp.sqrt(max(0, v)) for v in mp.eighe(x, eigvals_only=True)]
            assert sum(v > 1+mp.mpf("1e-90") for v in roots) < j
            cuts = [2 * budget**(mp.mpf(3**j-3**(j-i))/(3**j-1))
                    for i in range(j+1)]
            gaps = [(a,b) for a,b in zip(cuts, cuts[1:])
                    if all(not a < v < b for v in roots)]
            assert gaps
            for a,b in gaps:
                assert sj <= 6*mp.root(a, 3)*(1+2*budget/b)


def restricted(mp):
    # Choose l on, or strictly inside, the Schur-complement boundary.
    # Independently normalize (9), then recover the powers from X,Y,Z.
    for boundary in (False, True):
        g = mp.matrix(["0.5", "-0.4"])
        b = mp.matrix([["0.5", "0.125"], ["0.125", "0.4"]])
        u = mp.matrix([1, 0])
        ell = u * ((u.T*g)[0]/(u.T*(b**-1)*u)[0])
        if not boundary:
            ell /= 2
        v, w = mp.matrix([1, 2]), mp.matrix([2, -3])
        H, C = v*v.T/11, w*w.T/17
        if not boundary:
            H += mp.eye(2)/7
            C += mp.eye(2)/9
        scale = max(mp.eigsy(g*g.T + b**6 + H + C, eigvals_only=True))
        g, b = g/mp.sqrt(scale), b/mp.root(scale, 6)
        ell, H, C = ell/mp.root(scale, 3)**2, H/scale, C/scale
        a1 = mp.norm(power(mp, C, mp.mpf(1)/6)*(b*g-ell))
        a2 = mp.norm(power(mp, H, mp.mpf(2)/3)*ell)
        r, rho = (a2/a1)**mp.mpf("0.75"), mp.mpf("0.9375")
        target = rho*r**(mp.mpf(1)/3)*a1
        for N in map(mp.mpf, ("1e8", "1e16")):
            h = r*N**mp.mpf("0.75")
            e1 = mp.matrix([1, 0, 0])
            e = mp.matrix([1, g[0]/h, g[1]/h])
            e /= mp.norm(e)
            w = e1+e
            frame = (2*w*w.T/mp.norm(w)**2-mp.eye(3))*mp.diag([1,-1,-1])
            E = frame[:, 1:]
            X = h**2 * e*e.T + E*H*E.T
            M, Z = mp.zeros(3), mp.zeros(3)
            M[0,0], M[0,1:], M[1:,0], M[1:,1:] = (ell.T*g)[0]/h**2, -ell.T/h, -ell/h, b
            Z[0,0], Z[1:,1:] = (rho*N)**6, C
            Y = M**6
            eig = mp.eigsy(X+Y+Z, eigvals_only=True)
            assert 0 < eig[1] and eig[2] <= N**6*eig[1]
            # Use the product as stated in the question, recomputing all roots.
            T = power(mp, X, mp.mpf(2)/3)*power(mp, Y, mp.mpf(1)/6)*power(mp, Z, mp.mpf(1)/6)
            actual = mp.svd(T, compute_uv=False)[1]/(eig[1]*mp.root(N, 4))
            assert abs(actual/target-1) <= 3/mp.root(N, 4)


if __name__ == "__main__":
    exact_checks()
    print("PASS: exact gap exponents and least-singular-value certificates")
    try:
        import mpmath as mp
    except ImportError:
        print("Optional high-precision tests need mpmath.")
    else:
        with mp.workdps(240):
            complex_gaps(mp)
            restricted(mp)
        print("PASS: complex gap tests and original restricted quotient at 240 digits")
