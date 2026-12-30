"""Cold audit of the endpoint constants and the ordered sector eigenvalues.

Run with Python 3 for the half-line quadratures. NumPy and SciPy additionally
enable the lattice experiment. Its stencil is the infinite-lattice Fourier
multiplier (2-2*cos(theta))**(alpha/2), compressed AFTER taking the power.
No interval eigenfunctions, cross-kernel approximation, or resolvent
expansion from the proof enter the measured lattice eigenvalues.
"""
import math
import os


def log_q(s, alpha):
    log_s = math.log(s)
    if log_s == 0:
        return math.log(2 / alpha)
    return math.log(abs(math.expm1(2 * log_s) / math.expm1(alpha * log_s)))


def normalized_transform(z, alpha, angles):
    # W(z) = integral log q(z tan(theta)) dtheta / pi, 0 < theta < pi/2.
    integral = math.fsum(weight * (log_q(z*t, alpha) + log_q(z/t, alpha))
                         for t, weight in angles)
    return math.exp(integral) / (1 + z*z)


def profile_ratios(alpha, frequency_gap, resolution):
    # Test the two moments of the exact half-line profile in place of phi_n.
    # Integrating exp(-(s+t)*x) in x gives the Cauchy kernel 1/(s+t)
    # for the squared L2 norm. All integration variables here are scaled by g.
    angles = []
    for i in range(resolution):
        u = (i + 0.5) / resolution
        angles.append((math.tan(math.pi/4 * u**3), 0.75*u*u/resolution))
    start, stop = -32, math.log(60)
    step = (stop - start) / resolution
    points = []
    gamma = math.gamma(1 + alpha)
    for i in range(resolution):
        y = start + (i + 0.5) * step
        s = math.exp(y)
        weight = math.exp((1+alpha)*y - s) * step / gamma
        transform = normalized_transform(s/frequency_gap, alpha, angles)
        points.append((s, weight, transform))
    split = math.fsum(w * f**2 for _, w, f in points)
    midpoint = (1 + 2*alpha) * math.fsum(
        w*v*f*h/(s+t) for s, w, f in points for t, v, h in points)
    return split, midpoint


def lattice_ratios(alpha, n, cells, gap_cells):
    import numpy as np
    from scipy.linalg import eigh, toeplitz

    spacing = 2 / cells
    gap = spacing * gap_cells
    b = alpha / 2
    # Fourier coefficients t_j satisfy (j+b)t_j = (j-1-b)t_(j-1).
    distance = np.arange(1, 2*cells + gap_cells, dtype=float)
    diagonal = math.gamma(1+alpha) / math.gamma(1+b)**2 / spacing**alpha
    stencil = np.r_[diagonal, diagonal*np.cumprod((distance-1-b)/(distance+b))]
    single = toeplitz(stencil[:cells])
    indices = np.arange(cells)
    offdiag = stencil[gap_cells + 1 + indices[:, None] + indices]

    def nth(operator):
        vals, vectors = eigh(operator, subset_by_index=[n-1, n-1], check_finite=False)
        return vals[0], vectors[:, 0]

    base, v = nth(single)
    shifts = []
    for parity in (1, -1):
        eigenvalue, w = nth(single + parity*offdiag)
        overlap = v @ w
        assert abs(overlap) > 0.9, (alpha, n, overlap)
        shift = parity * ((offdiag @ v) @ w) / overlap
        assert abs(eigenvalue - base - shift) < 3e-12*diagonal
        shifts.append(shift)
    even, odd = shifts
    assert even < 0 < odd
    mu = n*math.pi/2 - (2-alpha)*math.pi/8
    c = math.gamma(1+alpha)*math.sin(math.pi*b)/math.pi
    predicted_split = alpha*c*mu**-2*gap**(-1-alpha)
    predicted_midpoint = alpha*c*c*mu**(-2-alpha)*gap**(-1-2*alpha)/(2*(1+2*alpha))
    return np.array([(odd-even)/predicted_split, (even+odd)/(2*predicted_midpoint)])


def main():
    for alpha in (0.25, 1, 1.95):
        for frequency_gap in (8, 1024, 1e12):
            coarse = profile_ratios(alpha, frequency_gap, 112)
            fine = profile_ratios(alpha, frequency_gap, 224)
            assert max(abs(c/f-1) for c, f in zip(coarse, fine)) < 0.001
            print(f"profile alpha={alpha:g} mu*g={frequency_gap:g} "
                  f"split={fine[0]:.7f} midpoint={fine[1]:.7f}")
            if frequency_gap == 1e12:
                assert max(abs(r-1) for r in fine) < 0.01

    for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[key] = "1"
    try:
        import numpy as np
        import scipy.linalg
    except ImportError:
        print("Profile tests passed. Sector tests require NumPy and SciPy.")
        return

    for alpha, n, target_gap in ((0.25, 31, math.log(31)/31),
                                 (1, 64, 0.125), (1, 128, 128**(-1/3)),
                                 (1.95, 63, 63**(-1/3))):
        cells = 12*n
        gap_cells = round(target_gap*cells/2)
        coarse = lattice_ratios(alpha, n, cells, gap_cells)
        fine = lattice_ratios(alpha, n, 2*cells, 2*gap_cells)
        change = np.max(np.abs(coarse/fine - 1))
        print(f"lattice alpha={alpha:g} n={n} ng={2*n*gap_cells/cells:.4f} "
              f"split={fine[0]:.7f} midpoint={fine[1]:.7f} mesh change={change:.3%}")
        assert np.all(fine > 0) and change < 0.06
        if alpha == 1 and n == 64:
            # Independent continuum Galerkin values from check_main.py.
            assert np.max(np.abs(fine / [1.2275620, 1.4032958]-1)) < 0.025
        if alpha == 1 and n == 128:
            assert np.max(np.abs(fine-1)) < 0.30


if __name__ == "__main__":
    main()
