"""Numerical checks of Section 12.9. No exponent threshold is inferred."""

from pathlib import Path
import sys

import mpmath as mp
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from round_3.route_b.verify_b import model, stationary


def norm_derivatives(X, p):
    """Differentiate the trace power of the Gram matrix by divided differences."""
    size = X.size
    increments = np.eye(size).reshape((size,) + X.shape)
    increments = np.concatenate((increments, 1j * increments))
    left, s, right = np.linalg.svd(X, full_matrices=False)
    columns = increments @ right.conj().T
    top = s[0]
    d = s / top
    a = d * d
    assert a[0] - a[1] > 1e-7
    m = p / 2 - 1
    f = a ** m
    loewner = np.diag(m * a ** (m - 1))
    loewner[0, 1] = loewner[1, 0] = (f[0] - f[1]) / (a[0] - a[1])
    H = (left * d).conj().T @ columns
    H += H.conj().transpose(0, 2, 1).copy()
    power = (a * f).sum()
    value = power ** (1 / p)
    factor = value / power
    grad = factor * (H.diagonal(axis1=1, axis2=2).real @ f) / 2
    hess = np.einsum("iab,jab,ab->ij", columns.conj(), columns,
                     np.broadcast_to(f, X.shape)).real
    hess += np.einsum("iab,jab,ab->ij", H.conj(), H, loewner).real / 2
    hess = factor * hess - (p - 1) * np.outer(grad, grad) / value
    return top * value, grad, hess / top


def check_kernel(model_triple, ratio, p, rows):
    matrices = np.pad(model_triple, ((0, 0), (0, rows - 2), (0, 0)))
    size = 4 * rows
    gradient = np.zeros(3 * size)
    hessian = np.zeros((3 * size, 3 * size))
    for mask in range(1, 8):
        indicators = np.array([(mask >> i) & 1 for i in range(3)])
        total = np.einsum("i,ijk->jk", indicators, matrices)
        coefficient = (0, 2 - ratio, -1, ratio)[sum(indicators)]
        _, grad, hess = norm_derivatives(total, p)
        gradient += coefficient * np.kron(indicators, grad)
        hessian += coefficient * np.kron(np.outer(indicators, indicators), hess)
    # This is the Hessian of D - ratio * L at ratio = D/L.
    # At a stationary point it differs from the Hessian of J by a positive factor.
    assert np.linalg.norm(gradient) < 1e-9
    eig = np.linalg.eigvalsh((hessian + hessian.T) / 2)
    assert abs(eig[:size]).max() < 1e-9
    assert eig[size] > 1e-8
    rng = np.random.default_rng(rows)
    for _ in range(6):
        def skew(n):
            A = rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))
            return A - A.conj().T

        Z = skew(rows) @ matrices - matrices @ skew(2) + rng.normal() * matrices
        tangent = np.concatenate([Z.real, Z.imag], axis=1).ravel()
        assert np.linalg.norm(hessian @ tangent) < 1e-9 * np.linalg.norm(tangent)
    print(f"p={p:g}, {rows} rows, {size} null, {2*size} positive, "
          f"least positive {eig[size]:.6g}")


def check_weights(model_triple, p, jstar):
    def norm(X):
        s = np.linalg.svd(X, compute_uv=False)
        return s[0] * np.exp(np.log1p((s[1] / s[0])**p) / p)

    Y = model_triple / norm(model_triple[0])
    for e in (0.25, 1/np.log(p), 0.02/np.log(p)):
        weights = np.array([1/3 + e, 1/3 - e, 1/3])
        X = weights[:, None, None] * Y
        L = 1 - norm(X.sum(axis=0))
        D = 2 - sum(norm(X[i] + X[i-1]) for i in range(3))
        J = p * D / (3*L)
        gap = (J - jstar) / J
        # All entries in every normalized maximizer have the same HS norm.
        # For this perturbation the aligned model realizes the reverse triangle bound.
        distance = np.linalg.norm(X - Y/3)**2
        assert np.isclose(distance, 2*e**2 * np.linalg.norm(Y[0])**2)
        assert 0 < gap < 1
        print(f"  weight shift {e:.6g}, excess {J-jstar:.7g}, "
              f"squared distance / relative shortfall {distance/gap:.7g}")


def main():
    if not __debug__:
        raise RuntimeError("Enable assertions")
    for p in (512.5, 2048., 8192.25):
        exponent = mp.mpf(str(p))
        sig, mass = stationary(exponent)
        assert abs(sig - 1) < 0.1 and abs(mass - 1.5) < 0.1
        value, A, B, C, _, _ = model(exponent, sig, mass)
        roots = np.exp(2j * np.pi * np.arange(3) / 3)
        T = np.array([[[float(A), -float(B)*z.conjugate()],
                       [float(B)*z.conjugate(), float(C)*z]] for z in roots])
        for rows in (2, 3, 6, 9):
            check_kernel(T, float(3 * value / exponent), p, rows)
        check_weights(T, p, float(value))


if __name__ == "__main__":
    main()
