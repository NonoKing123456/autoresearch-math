"""Sanity checks for PROOF_NOTE.md. Run with Python 3.

The exact rational checks and rank-one matrix witnesses use the standard
library. NumPy enables additional numerical witnesses of higher rank.
"""
from fractions import Fraction as F
from math import cos, pi, sqrt
from functools import reduce
from operator import matmul

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    np = None
else:
    from numpy.linalg import eigh, eigvalsh, norm, svd


def reflect(x):
    return x / (x - 1)


def bracket(k, x):
    """Return (x,x) for admissible x or the gap endpoints."""
    if x > k - 2:
        lo, hi = bracket(k, k - x)
        return k - hi, k - lo
    if x >= 2 or x.denominator == 1:
        return x, x
    if x < 1:
        return F(0), F(1)
    if x < F(k, k - 1):
        return F(1), F(k, k - 1)
    lo, hi = bracket(k, reflect(x))
    return reflect(hi), reflect(lo)


def split(k, n, r):
    x = F(n, r)
    if x >= k:
        return [(F(k), r)]
    u, v = bracket(k, x)
    if u == v:
        assert u == x and r % u.denominator == 0
        return [(u, r // u.denominator)]
    p, q, a, b = u.numerator, u.denominator, v.numerator, v.denominator
    assert u < x < v and a*q - p*b == 1
    m, j = a*r - b*n, q*n - p*r
    assert m > 0 and j > 0 and m*p + j*a == n and m*q + j*b == r
    return [(u, m), (v, j)]


def exact_checks():
    count = 0
    for k in range(4, 13):
        for r in range(1, 49):
            for n in range(max(k, r), k*r + 4):
                parts = split(k, n, r)
                for x, _ in parts:
                    assert bracket(k, x) == (x, x)
                if k == 4:
                    # Independent floor from {2} union {2 +/- 2/j}.
                    x = F(n, r)
                    if x < 2:
                        expected = 2 - F(2, (2*r)//(2*r-n))
                    elif x == 2:
                        expected = F(2)
                    else:
                        expected = 2 + F(2, -((-2*r)//(n-2*r)))
                    assert parts[0][0] == expected
                count += 1
    print("Exact rational checks:", count)


def rank_one_witnesses():
    """Check P - d*T is strictly upper triangular and T is orthogonal."""
    for k in range(4, 33):
        d = 0.5 / cos(pi / (k + 2))
        mass = [0.0]
        for _ in range(k):
            mass.append(d*d / (1 - mass[-1]))
        assert abs(mass[-1] - 1) < 1e-10
        mass[-1] = 1.0
        v = [sqrt(b - a) for a, b in zip(mass, mass[1:])]
        assert abs(sum(x*x for x in v) - 1) < 1e-12
        # Complete the lower triangle of vv^T/d with one superdiagonal.
        columns = []
        for j in range(k):
            col = [0.0]*j + [x*v[j]/d for x in v[j:]]
            if j:
                col[j-1] = -sqrt(mass[j] / mass[j+1])
            assert all(abs(v[i]*v[j] - d*col[i]) < 1e-12 for i in range(j, k))
            assert abs(sum(x*x for x in col) - 1) < 1e-10
            for other in columns:
                assert abs(sum(x*y for x, y in zip(other, col))) < 1e-10
            columns.append(col)
    print("Rank-one matrix witnesses verified for 4 <= k <= 32.")


def adj(a):
    return a.conj().T


def projections(k, x):
    """Construct k projections realizing x in its reduced denominator."""
    q = x.denominator
    eye = np.eye(q)
    if q == 1:
        result = [eye * int(j < x) for j in range(k)]
    elif x > k - 2:
        result = [eye - a for a in projections(k, k - x)]
    elif x < 2:
        y = reflect(x)
        blocks = []
        for a in projections(k, y):
            w, v = eigh(a)
            blocks.append(v[:, w > 0.5])
        # Orthonormal rows spanning the null space of the sum map.
        L = np.hstack(blocks)
        rows = svd(L, full_matrices=True)[2][L.shape[0]:]
        result = []
        start = 0
        for block in blocks:
            stop = start + block.shape[1]
            b = rows[:, start:stop]
            result.append(float(x) * b @ adj(b))
            start = stop
    else:
        vectors = []
        carry = F(0)
        for i in range(q):
            w = x - carry
            assert w >= 0
            vectors.extend([eye[i]] * int(w))
            h = w - int(w)
            carry = F(0)
            if h:
                carry = 2 - h
                for sign in (-1, 1):
                    vectors.append(sqrt(h/2)*eye[i] + sign*sqrt(1-h/2)*eye[i+1])
        assert len(vectors) == x.numerator
        result = [np.zeros((q, q)) for _ in range(k)]
        last = [-1]*k
        for v in vectors:
            indices = np.flatnonzero(v)
            j = next(j for j in range(k) if last[j] < indices[0])
            result[j] += np.outer(v, v)
            last[j] = indices[-1]
    assert norm(sum(result) - float(x)*eye) < 1e-10
    for a in result:
        assert norm(a @ a - a) + norm(adj(a) - a) < 1e-10
    return result


def unitary(h, t):
    w, v = eigh(h)
    return (v * np.exp(1j*t*w)) @ adj(v)


def real_vector(a):
    return np.concatenate([a.real.ravel(), a.imag.ravel()])


def deform(projs, x, t):
    """Continue a tuple of projections by Newton steps on its unitary orbits."""
    q = x.denominator
    eye = np.eye(q, dtype=complex)
    basis = []
    for i in range(q):
        for j in range(i+1):
            e = np.outer(eye[i], eye[j])
            basis.append((e + e.T)/2)
            if i != j:
                basis.append(1j*(e - e.T)/2)
    for s in np.linspace(t/12, t, 12):
        target = np.exp(1j*s*float(x))*eye
        for _ in range(15):
            factors = [eye + np.expm1(1j*s)*p for p in projs]
            err = target - reduce(matmul, factors)
            if norm(err) < 2e-13:
                break
            cols = []
            left = eye
            for j, v in enumerate(factors):
                right = reduce(matmul, factors[j+1:], eye)
                for h in basis:
                    cols.append(real_vector(1j*left @ (h @ v - v @ h) @ right))
                left = left @ v
            step = np.linalg.lstsq(np.array(cols).T, real_vector(err), rcond=1e-10)[0]
            for j, coefs in enumerate(step.reshape(len(projs), -1)):
                u = unitary(sum(a*h for a, h in zip(coefs, basis)), 1)
                projs[j] = u @ projs[j] @ adj(u)
        else:
            raise AssertionError(("continuation failed", x, s, norm(err)))
    return factors


def square_root(a):
    w, v = eigh(a)
    assert w.min() > -1e-8
    return (v * np.sqrt(w.clip(0))) @ adj(v)


def witness(k, x, a):
    """One block of rank x.denominator at the threshold D(a)."""
    r, n = x.denominator, x.numerator
    eye = np.eye(r, dtype=complex)
    theta = pi / (2 + float(a))
    t = 2*theta
    d = 0.5 / cos(theta)
    factors = deform(projections(k, x), x, t*float(a/x))
    u, prev = np.exp(1j*t)*eye, np.zeros_like(eye)
    rows = []
    for v in factors:
        u = u @ v
        c = 1j*(u + eye) @ np.linalg.inv(u - eye)
        cur = (eye - np.tan(theta)*c)/2
        assert norm(cur - adj(cur)) < 1e-9
        cur = (cur + adj(cur))/2
        assert norm(square_root(eye-prev) @ square_root(cur), 2) <= d + 1e-8
        w, vec = eigh(cur - prev)
        assert w.min() > -1e-9
        keep = w > 1e-8
        assert keep.sum() == np.linalg.matrix_rank(v - eye, tol=1e-8)
        rows.append(np.sqrt(w[keep])[:, None] * adj(vec[:, keep]))
        prev = cur
    assert norm(prev - eye) < 1e-9
    W = np.vstack(rows)
    assert W.shape == (n, r)
    P = W @ adj(W)
    assert norm(P @ P - P) < 1e-9 and abs(np.trace(P)-r) < 1e-9
    # Complete the lower block triangle as in Lemma 1.
    T = np.zeros_like(P)
    stop = n
    for row in reversed(rows):
        start = stop - len(row)
        if stop > start:
            L = square_root(np.eye(n) - adj(T) @ T)
            T[start:stop] = (P[start:stop, :stop]/d) @ np.linalg.pinv(
                L[:, :stop], rcond=1e-6) @ L
        stop = start
    return P, P-d*T


def direct_sum(blocks, n):
    result = np.zeros((n, n), dtype=complex)
    i = 0
    for b in blocks:
        result[i:i+len(b), i:i+len(b)] = b
        i += len(b)
    assert i <= n
    return result


def matrix_check(k, n, r):
    parts = split(k, n, r)
    a = parts[0][0]
    pairs = []
    for x, copies in parts:
        pairs.extend([witness(k, x, a)]*copies)
    P, N = (direct_sum(bs, n) for bs in zip(*pairs))
    assert np.count_nonzero(eigvalsh(P) > 0.5) == r
    residual = norm(np.linalg.matrix_power(N, k), 2)
    error = norm(P - N, 2)
    expected = 0.5 / cos(pi/(2+float(a)))
    print(f"k={k} n={n:2} r={r:2} a={str(a):>4} error={error:.10f} "
          f"delta={abs(error-expected):.2e} norm(N^k)={residual:.2e}")
    assert residual < 1e-7 and abs(error - expected) < 1e-7


if __name__ == "__main__":
    exact_checks()
    rank_one_witnesses()
    if np is None:
        print("NumPy absent. Skipping optional numerical continuation checks.")
        raise SystemExit(0)
    for case in [(4, 4, 4), (4, 9, 1), (4, 7, 6), (4, 8, 5), (4, 11, 7),
                 (4, 12, 5), (4, 17, 7), (5, 7, 5), (5, 11, 5), (5, 13, 5),
                 (5, 18, 5), (6, 11, 3), (6, 19, 4)]:
        matrix_check(*case)
