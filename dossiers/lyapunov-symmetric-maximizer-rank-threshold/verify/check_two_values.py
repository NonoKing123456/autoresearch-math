"""Exact realifications of the Theorem 1e kernel, plus optional norm tests."""
from fractions import Fraction as F
from importlib.util import find_spec


def multiply(left, right):
    return [[sum(a*b for a, b in zip(row, col)) for col in zip(*right)]
            for row in left]


def rotation(x, y):
    # Realification of diag(1, x + iy).
    return [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, x, -y], [0, 0, y, x]]


def check_pencil(block, a, b, x, y, u, v):
    # Multiply the transformed inverse by B + z D_0 using rational entries.
    transformed = multiply(rotation(x, -y), multiply(block, rotation(u, v)))
    re, im = x*u+y*v, y*u-x*v  # (x+iy) * conjugate(u+iv)
    c, s = -b*(1+re), -b*im
    pencil = [[2*a, 0, c, -s], [0, 2*a, s, c],
              [c, -s, 2*a*re, -2*a*im], [s, c, 2*a*im, 2*a*re]]
    assert multiply(transformed, pencil) == rotation(1, 0)
    if (x, y, u, v) == (1, 0, 0, 1):
        assert (re, im) == (0, -1)
        assert pencil[3][2] == -2*a


def check_psd(a):
    assert a == [list(row) for row in zip(*a)]
    n = len(a)
    rank = 0
    for i in range(n):
        p = a[i][i]
        assert p >= 0
        if not p:
            assert not any(a[i][i:])
            continue
        rank += 1
        for j in range(i+1, n):
            for k in range(i+1, n):
                a[j][k] -= a[j][i]*a[i][k]/p
    return rank


def exact_kernel(phases, a, b):
    # Represent a complex number by its rational real and imaginary parts.
    # Check the summed series against the inverse, including off-diagonals.
    r = len(phases)
    matrix = [[F(0)]*(4*r) for _ in range(4*r)]
    for j, (x, y) in enumerate(phases):
        assert x*x+y*y == 1
        for k, (u, v) in enumerate(phases):
            det = 4*a*a-b*b*((x+u)**2+(y+v)**2)
            assert det != 0
            c, s = b*(x+u)/det, b*(y+v)/det
            h = 2*a/det
            if 0 < b < a:
                # The tested parameters are a=1+t, b=2 sqrt(t).
                t = a-1
                assert 0 < t < 1 and b*b == 4*t
                series = (1-t*t)/(1-2*t*(x*u+y*v)+t*t)
                value = 2*a*t/(b*b*(1-t*t))*series
                assert (h, c, s) == (value, value*b*(x+u)/(2*a), value*b*(y+v)/(2*a))
            block = [[h, 0, c, s], [0, h, -s, c],
                     [c, -s, h, 0], [s, c, 0, h]]
            check_pencil(block, a, b, x, y, u, v)
            if a < b:
                # The two real directions for each complex isotropic line.
                def line(x, y):
                    assert a == 5 and b == 13
                    re, im = (-5*x-12*y)/13, (12*x-5*y)/13
                    return [[1, 0, re, im], [0, 1, -im, re]]
                for left in line(x, y):
                    for right in line(u, v):
                        assert sum(left[i]*block[i][l]*right[l]
                                   for i in range(4) for l in range(4)) == 0
            for row, vals in enumerate(block):
                matrix[4*j+row][4*k:4*k+4] = vals
    if b < a:
        rank = check_psd(matrix)
        assert rank == 4*(len(set(phases)) if b else 1)


def exact():
    phases = [(F(1), F(0)), (F(-1), F(0)), (F(3,5), F(4,5)),
              (F(3,5), F(-4,5)), (F(-5,13), F(12,13)), (F(-5,13), F(-12,13))]
    quarter_turn = [phases[0], (F(0), F(1)), (F(0), F(-1))]
    for root in (F(0), F(1,4), F(3,5), F(99,100)):
        for sample in (phases, phases[:3]+phases[:1], quarter_turn):
            exact_kernel(sample, 1+root*root, 2*root)
    exact_kernel(quarter_turn, F(5), F(13))
    exact_kernel(phases[:4], F(5), F(13))
    exact_kernel(phases[:3]+phases[:1], F(5), F(13))
    print("Exact inverse pencil and kernel checks passed, including 1 vs i, repeats and b=0.")


def check_two_by_two(rng):
    import numpy as np

    def random_matrix(n):
        return rng.normal(size=(n, n)) + 1j*rng.normal(size=(n, n))

    for rank in (0, 1, 2):
        for _ in range(10):
            t = random_matrix(4)
            t = t-t.T
            cross = random_matrix(2)[:, :rank] @ random_matrix(2)[:rank, :]
            t[:2, 2:], t[2:, :2] = cross, -cross.T
            left, _, right_h = np.linalg.svd(cross)
            w = np.zeros_like(t)
            w[:2, :2], w[2:, 2:] = left, right_h.T
            s = t @ w.conj() @ np.diag([1, -1, -1, 1]) @ w.T
            np.testing.assert_allclose(s, s.T, atol=1e-12)
            for group in (slice(2), slice(2, 4)):
                a, b = s[:, group], t[:, group]
                np.testing.assert_allclose(a @ a.conj().T, b @ b.conj().T,
                                           atol=1e-12)
    print("Complex two-by-two group replacements passed for all three cross-block ranks.")


def numerical():
    import numpy as np
    rng = np.random.default_rng(116)
    check_two_by_two(np.random.default_rng(212))
    def orth(r):
        return np.linalg.qr(rng.standard_normal((r, r)))[0]

    def norms(c, d):
        r = len(d)
        n = 2*r
        w, v = np.linalg.eigh(np.eye(r)-c.T@c)
        assert w[0] > -1.e-12
        w[abs(w) < 1.e-13] = 0
        frame = np.vstack((c, (v*np.sqrt(w))@v.T))
        a = (np.eye(n)[:, :r]*d)@frame.T
        out = []
        for sign in (1, -1):
            i, j = np.triu_indices(n, int(sign < 0))
            x = np.zeros((len(i), n, n))
            x[np.arange(len(i)), i, j] = 1
            x += sign*x.transpose(0, 2, 1).copy()
            x /= np.linalg.norm(x, axis=(1, 2), keepdims=True)
            image = a@x+x@a.T
            out.append(np.linalg.norm(image.reshape(len(i), -1), 2))
        assert out[1] <= out[0]+1.e-11
        return out, r+np.count_nonzero(w)

    for r in range(2, 7):
        d = np.array([1.23]+[1.]*(r-1))
        for _ in range(8):
            o = orth(r)
            eig, l = np.linalg.eig(o)
            for rho in [0., .45, .95, 1.]:
                (s, k), order = norms(rho*o, d)
                norms(rho*o, np.array([.78]+[1.]*(r-1)))
                if rho and np.linalg.matrix_rank(np.column_stack(
                        [np.linalg.matrix_power(o, j)[:, 0] for j in range(r)])) == r:
                    assert s > k
                assert order == (r if rho == 1 else 2*r)
            # Directly compare the common cost and exceptional correction
            # after simultaneous unitary congruence for a real skew pair.
            assert np.allclose(l.conj().T@l, np.eye(r))
            rho = .71
            m = np.block([[np.zeros_like(o), rho*o.T], [rho*o, np.zeros_like(o)]])
            for eps in (1, -1):
                p, q = rng.normal(size=(2, r, r))
                p, q = p+eps*p.T, q+eps*q.T
                w = np.vstack((p, q))
                x, y = l.conj().T@p@l.conj(), l.conj().T@q@l.conj()
                t = d*.47
                def weight(di):
                    return (1-di**2)*np.linalg.inv(np.eye(2*r)+di*m)-.5*np.eye(2*r)
                direct = sum(z@weight(di)@z for z, di in zip(w.T, t))
                def common(di, x, y):
                    scale = (1-di**2)/(1-di**2*rho**2)
                    return ((scale-.5)*(np.vdot(x, x)+np.vdot(y, y))
                            -2*scale*di*rho*np.vdot(y, eig[:, None]*x).real)
                v = l.T[:, :1]
                split = common(t[1], x, y)+common(t[0], x@v, y@v)-common(t[1], x@v, y@v)
                assert abs(direct-split) < 1.e-10
        for size in {1, r//2}:
            for eps in (1, -1):
                raw = rng.standard_normal((r, r))
                a = raw+eps*raw.T
                if r == 4 and size == 2:
                    assert np.linalg.matrix_rank(a[:2, 2:]) == 2
                else:
                    a[:size, size:] = np.outer(rng.normal(size=size), rng.normal(size=r-size))
                    a[size:, :size] = eps*a[:size, size:].T
                a /= np.linalg.norm(a, 2)
                for flip in [-1, 1]:
                    q = np.array([1]*size+[flip]*(r-size))
                    for rho in [.8, 1.]:
                        d = np.array([1.]*size+[1.2]*(r-size))
                        _, order = norms(rho*q[:, None]*a, d)
                        if r == 4 and eps == 1:
                            assert order == (8 if rho < 1 else 7)
    print("Both conditions, congruences, strict cases and effective orders 7 and 8 passed.")

    for r in (3, 4, 5, 6):
        d = np.linspace(.21, .66, r)
        signs = np.where(np.arange(r) % 2, 1., -1.)
        for _ in range(5):
            u = orth(r)
            p = np.outer(u[:, 0], u[:, 0])
            cases = [(.3*np.eye(r)+.7*p, 1, 2*r-1),
                     (-.6*np.eye(r), 1, 2*r)]
            if r == 4:
                skew = np.kron(np.eye(2), np.array([[0., 1.], [-1., 0.]]))
                cases.extend([(.8*u@skew@u.T, 1j, 8),
                              (.9*u[:, :2]@u[:, :2].T-.5*np.eye(4), 1, 8)])
            for qc, gamma, expected_order in cases:
                c = signs[:, None]*qc
                _, order = norms(c, d)
                assert order == expected_order
                theta, l = np.linalg.eigh(gamma*qc)
                for eps in (1, -1):
                    raw = rng.normal(size=(r, r))+1j*rng.normal(size=(r, r))
                    t = raw+eps*raw.T
                    x = l.conj().T@t@l.conj()
                    for branch in (1, -1):
                        direct = 0.
                        for i, di in enumerate(d):
                            z = np.eye(r)+branch*di*signs[i]*gamma*qc
                            h = (1-di**2)*np.linalg.inv(z)-.5*np.eye(r)
                            direct += np.vdot(t[:, i], h@t[:, i])
                        exchanged = 0.
                        for j, eig in enumerate(theta):
                            f = (1-d*d)/(1+branch*d*signs*eig)-.5
                            exchanged += f @ abs(l@x[:, j])**2
                        np.testing.assert_allclose(direct, exchanged, atol=1e-11, rtol=1e-12)
    print("Theorem 1f passed with distinct singular values, both signs and complex congruences.")


if __name__ == "__main__":
    exact()
    if find_spec("numpy") is not None:
        numerical()
