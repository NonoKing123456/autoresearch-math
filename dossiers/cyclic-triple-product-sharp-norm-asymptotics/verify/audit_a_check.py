"""Cold audit. Run with Python 3. NumPy enables the matrix perturbation tests."""

from decimal import Decimal, localcontext


def multiply(left, right):
    return tuple(tuple(sum(a * b for a, b in zip(row, col)) for col in zip(*right))
                 for row in left)


def planar_norm(k, x):
    # Three positive 2-by-2 matrices with sum I. Evaluate the original word
    # directly, including at the endpoints where its rank drops to zero.
    half = Decimal("0.5")
    off = (half * (half - x)).sqrt()
    a = ((half - x, off), (off, half))
    b = ((2 * x, 0), (0, 0))
    c = ((half - x, -off), (-off, half))
    word = multiply(multiply(a, b), c)
    power = tuple(tuple(27 * entry for entry in row) for row in word)
    result = ((1, 0), (0, 1))
    while k:
        if k % 2:
            result = multiply(result, power)
        k //= 2
        if k:
            power = multiply(power, power)
    # Rank <= 1, so the Frobenius norm is its largest singular value.
    return sum(entry**2 for row in result for entry in row).sqrt()


def check_planar_family():
    with localcontext() as ctx:
        ctx.prec = 75
        half = Decimal("0.5")
        for k in (1, 17, 1000, 10**8):
            assert planar_norm(k, 0) == planar_norm(k, half) == 0
            # Search in h = k(1/3 - x). Only the sampled witness is needed.
            def value(h):
                return planar_norm(k, 1 / Decimal(3) - h / k)

            lo, hi = Decimal(0), Decimal("0.25")
            for _ in range(100):
                left, right = (2 * lo + hi) / 3, (lo + 2 * hi) / 3
                if value(left) < value(right):
                    lo = left
                else:
                    hi = right
            h = (lo + hi) / 2
            norm = value(h)
            correction = k * (norm - 2)
            if k == 1:
                assert abs(norm - 3 * Decimal(3).sqrt() / 2) < Decimal("1e-28")
            if k >= 1000:
                assert abs(correction - Decimal(3) / 8) < Decimal(1) / k
                assert abs(h - Decimal(1) / 12) < Decimal(1) / k
            print(f"k={k}: planar search h={h:.10f}, k*(norm-2)={correction:.10f}")


def check_vertex_perturbations(np):
    # In a decomposition into three vertex spaces, H is Hermitian with zero
    # diagonal blocks. U=(I+H/n)^(1/2) is isometric on each individual space,
    # so P_i=I-U Pi_i U are projections. Then S=2I-H/n and T=-U D U,
    # where D acts on each space by the corresponding cube root of unity.
    rng = np.random.default_rng(95483)
    omega = complex(-0.5, 3**0.5 / 2)
    largest = float("-inf")
    cases = 0
    for ranks in ((1, 1, 1), (2, 1, 0), (2, 3, 1), (4, 4, 4)):
        index = np.repeat(np.arange(3), ranks)
        d = np.diag(np.array([1, omega, omega.conjugate()])[index])
        d2 = d @ d
        ident = np.eye(len(index))
        for trial in range(9):
            planted = trial == 1 and ranks == (1, 1, 1)
            if trial == 0:
                h = 0 * ident
            elif planted:
                h = 0.75 * (np.ones_like(ident) - ident)
            else:
                a = rng.normal(size=ident.shape) + 1j * rng.normal(size=ident.shape)
                h = a + a.conj().T
                h[index[:, None] == index] = 0
                h *= (trial / 3) / np.linalg.norm(h, 2)

            # Independent first-order prediction. Expand U D U = D+eJ+e^2 K,
            # with e=1/n. Its cube has zero linear term and quadratic term V.
            # Use n=3(k-1)+2 to retain V/3 after taking the power. The norm
            # derivative at a unitary is the largest eigenvalue of its rotated
            # Hermitian perturbation, including when that eigenvalue repeats.
            h2 = h @ h
            j = (h @ d + d @ h) / 2
            k2 = h @ d @ h / 4 - (h2 @ d + d @ h2) / 8
            v = d2 @ k2 + d @ k2 @ d + k2 @ d2 + d @ j @ j + j @ d @ j + j @ j @ d
            slope_matrix = 2 * (v @ d2 / 3 + d @ j + j @ d - (h @ d2 + d2 @ h) / 4)
            rotated = d2.conj().T @ slope_matrix
            slope = np.linalg.eigvalsh((rotated + rotated.conj().T) / 2)[-1]
            assert slope <= 9 / 8 + 1e-11, (ranks, trial, slope)
            if planted:
                assert abs(slope - 9 / 8) < 1e-12

            # Direct powers, both parities, formed independently from P_i.
            eigenvalues, basis = np.linalg.eigh(h)
            for n in (6146, 24575):
                u = (basis * np.sqrt(1 + eigenvalues / n)) @ basis.conj().T
                effects = [ident - u[:, index == i] @ u[:, index == i].conj().T
                           for i in range(3)]
                t = effects[0] + omega * effects[1] + omega.conjugate() * effects[2]
                weights, axes = np.linalg.eigh(sum(effects))
                endpoint = (axes * np.sqrt(weights)) @ axes.conj().T
                matrix = endpoint @ np.linalg.matrix_power(t, n) @ endpoint
                observed = n * (np.linalg.norm(matrix, 2) - 2)
                assert abs(observed - slope) < 100 / n, (ranks, trial, n, observed, slope)
            largest = max(largest, slope)
            cases += 1
    print(f"{cases} projection perturbations: largest first-order coefficient {largest:.10f}")


if __name__ == "__main__":
    check_planar_family()
    try:
        import numpy as np
    except ModuleNotFoundError as exc:
        if exc.name != "numpy":
            raise
        print("NumPy unavailable. Skipped the higher-rank tests.")
    else:
        check_vertex_perturbations(np)
