"""Independent numerical audit of PROOF_NOTE.md. Run with Python, NumPy and SciPy."""

import numpy as np
from numpy.testing import assert_allclose
from scipy.special import beta, roots_jacobi


def below(observed, bound, label, tol=4e-10):
    observed, bound = np.broadcast_arrays(observed, bound)
    slack = bound - observed + tol * (1 + np.abs(bound) + np.abs(observed))
    if not np.all(slack >= 0):
        raise AssertionError(f"{label}: largest excess {np.max(observed - bound)}")


def mask(n):
    return np.tri(n)


def svd_data(x, y, p):
    w = np.sqrt(x[:, None] * y) * mask(len(x))
    left, singular, right = np.linalg.svd(w, full_matrices=False)
    powers = singular**p
    return powers.sum(), left**2 @ powers, right.T**2 @ powers


def penalty(z, p):
    return 1 + p * (z - 1) - z**p


def check_hermitian(rng):
    count = 0
    for n in (1, 2, 5, 11):
        a = rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n))
        unitary = np.linalg.qr(a)[0]
        for spectrum in (np.ones(n), np.geomspace(0.25, 16, n)):
            for p in (0.25, 0.45, 0.5, 0.55, 0.9):
                diag = abs(unitary)**2 @ spectrum**p
                sqrt_b = (unitary * np.sqrt(spectrum)) @ unitary.conj().T
                for z in (np.zeros(n), np.ones(n), np.eye(n)[-1] * n,
                          rng.choice([0.0, 0.01, 1.0, 60.0], n),
                          np.exp(rng.uniform(-7, 7, n))):
                    # Delete exactly zero rows before taking the singular values.
                    active = z > 0
                    factor = np.sqrt(z[active, None]) * sqrt_b[active]
                    lhs = (np.linalg.svd(factor, compute_uv=False)**(2*p)).sum()
                    rhs = diag.sum() + p * diag @ (z-1)
                    rhs -= spectrum.min()**p * penalty(z, p).sum()
                    below(lhs, rhs, "Hermitian penalty")
                    count += 1
    return count


def jacobi_kernel(n, p):
    # t=v/(1-v) in (16). The normalized measure is Beta(q,1-q).
    d = np.eye(n) - np.eye(n, k=-1)
    q = p / 2
    # For alpha+beta=-1 SciPy evaluates an unused 0/0 recurrence branch.
    with np.errstate(invalid="ignore"):
        nodes, weights = roots_jacobi(160, -q, q-1)
    if not (np.all(np.isfinite(nodes)) and np.all(weights > 0)):
        raise ArithmeticError("invalid quadrature rule")
    out = np.zeros((n, n))
    for v, weight in zip((nodes+1)/2, weights/weights.sum()):
        inverse = np.linalg.inv((1-v)*np.eye(n) + v*(d.T @ d))
        out += weight * ((1-v)*inverse.T**2 + v*(d @ inverse).T**2)
    return out


def check_derivatives(rng):
    count = 0
    for n in (1, 2, 7, 12):
        one = np.ones(n)
        for p in (0.45, 0.5, 0.55):
            ker = jacobi_kernel(n, p)
            trace, g, _ = svd_data(one, one, p)
            assert_allclose(ker.sum(axis=1), g, atol=3e-10, rtol=2e-10)
            spec = np.linalg.svd(mask(n), compute_uv=False)**p
            assert_allclose(np.sum((g-trace/n)**2), np.var(spec)*n/(2*n+1),
                            atol=1e-12)
            # Test the full Jacobian with coordinate directions, as well as
            # highly oscillatory, constant, and asymmetric finite perturbations.
            directions = [*np.eye(n), one, -one, (-1.)**np.arange(n),
                          *rng.uniform(-1, 1, (5, n))]
            for direction in directions:
                u = 0.25 * direction

                def grad(s):
                    x = one + s*u
                    return svd_data(x, one-s*u, p)[1]/x

                step = 1e-4
                assert_allclose((grad(-step)-grad(step))/(2*step), ker @ u,
                                atol=1e-9, rtol=2e-8)
                for s in (0.125, 0.5, 1.0):
                    remainder = grad(s) - g + s*(ker @ u)
                    below(abs(remainder), (8/3)*s*s*(ker @ u**2), "remainder")
                    count += 1
    return count


def trial(n, p):
    one = np.ones(n)
    base, g, _ = svd_data(one, one, p)
    mu = base/n
    u = np.clip((g-g[::-1])/(2*mu), -0.10, 0.10)
    a, b = 1+u, 1-u
    val, left, right = svd_data(a, b, p)
    assert_allclose(right, left[::-1], atol=1e-12)
    return a, b, val, left-mu*a, right-mu*b, (0.45)**p


def check_global(rng):
    count = 0
    for n in (2, 3, 5, 9):
        for p in (0.45, 0.5, 0.55):
            a, b, ref, e, f, c = trial(n, p)
            targets = np.vstack([np.ones(n), n*np.eye(n),
                                 n*rng.dirichlet(np.full(n, 0.18), 6)])
            for x in targets:
                for y in targets:
                    z, w = x/a, y/b
                    rhs = p*(e @ (z-1) + f @ (w-1))
                    rhs -= c*(penalty(z,p).sum() + penalty(w,p).sum())
                    observed = svd_data(x, y, p)[0]
                    below(2*(observed-ref), rhs, "global comparison")
                    count += 1
    return count


def check_two_by_two():
    # Independent trace from determinant and Frobenius norm. Each row or
    # column weight ranges separately over the entire two-dimensional grid.
    grid = np.linspace(0, 2, 401)
    x, y = grid[:, None], grid[None, :]
    frob_sq = x*y + (2-x)*y + (2-x)*(2-y)
    det = np.sqrt(x*(2-x)*y*(2-y))
    largest = (np.sqrt(np.maximum(0, frob_sq-2*det)) + np.sqrt(frob_sq+2*det))/2
    smallest = np.divide(det, largest, out=np.zeros_like(det), where=largest>0)
    for p in (0.45, 0.50, 0.55):
        _, _, ref, e, f, c = trial(2, p)
        coeff = np.concatenate((e, f))
        if np.max(coeff) >= c:
            raise AssertionError("unbounded scalar comparison at the trial")
        maximizing_z = (1-coeff/c)**(-1/(1-p))
        extra = (p*coeff @ (maximizing_z-1) - c*penalty(maximizing_z, p).sum())/2
        grid_max = np.max(largest**p + smallest**p)
        below(grid_max, ref+extra, "n=2 full grid")
        # Also compare the analytic trace to SVD away from the maximizer.
        for i, j in ((0, 0), (400, 0), (400, 400), (1, 399), (223, 75)):
            direct = svd_data(np.array([grid[i], 2-grid[i]]),
                              np.array([grid[j], 2-grid[j]]), p)[0]
            assert_allclose(largest[i,j]**p + smallest[i,j]**p, direct, atol=1e-12)
    return 3*len(grid)**2


def check_window():
    # A from the beta integral. Evaluate the spectral proxy at fixed lambda
    # on both sides and at zero. Report finite-size errors as diagnostics.
    A = beta(0.25, 0.5)/(np.sqrt(2)*np.pi)
    errors = []
    for n in (1024, 16384, 262144):
        log_n = np.log(n)
        angles = np.pi*(np.arange(n)+0.5)/(2*n+1)
        singular = 1/(2*np.sin(angles))
        for lam in (-0.30, -0.10, -1e-9, 0, 1e-9, 0.10, 0.30):
            p = 0.5 + lam/log_n
            f = singular**p
            proxy = (p/(2*f.mean()))*(n/(2*n+1))*np.var(f)
            profile = np.expm1(2*lam)/(2*lam) if lam else 1.0
            errors.append(abs(proxy - log_n*profile/(8*np.pi*A)))
    return max(errors)


if __name__ == "__main__":
    rng = np.random.default_rng(349016)
    print(f"Hermitian penalty comparisons: {check_hermitian(rng)}")
    print(f"Path remainder comparisons: {check_derivatives(rng)}")
    print(f"Global comparisons: {check_global(rng)}")
    print(f"Two-by-two grid evaluations: {check_two_by_two()}")
    print(f"Largest sampled absolute window proxy error: {check_window():.8f}")
