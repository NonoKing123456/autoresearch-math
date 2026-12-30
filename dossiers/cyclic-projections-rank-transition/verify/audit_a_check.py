"""Cold audit. The four-line problem uses plain Python. --sdp adds SciPy and CVXPY checks."""

import argparse
from math import log, sqrt


def maximize_concave_score(score, lo, hi, corners=()):
    """Include endpoints and supplied nondifferentiable points in the search."""
    candidates = [lo, hi, *(x for x in corners if lo <= x <= hi)]
    for _ in range(72):
        x, y = (2 * lo + hi) / 3, (lo + 2 * hi) / 3
        if score(x) < score(y):
            lo = x
        else:
            hi = y
    return max(score(x) for x in [*candidates, (lo + hi) / 2])


def four_lines(alpha):
    # Averaging a positive-edge matrix with its reversal increases its product.
    # In the reversal eigenspaces the two blocks have diagonals (1+-w,1+-y)
    # and off-diagonals x+-z. The objective is x*x*y. For given w,y the two
    # off-diagonals can attain their separate upper bounds simultaneously.
    cap = 4 * alpha
    width = min(1., cap - 1)

    def product(y):
        def score(w):
            def bound(sign):
                a, b = 1 + sign * w, 1 + sign * y
                return sqrt(max(0., min(a * b, (cap - a) * (cap - b))))

            x = (bound(1) + bound(-1)) / 2
            return y * x * x

        # Each bound is a minimum of concave geometric means. For y>0
        # the log score is jointly concave, and stays concave after maximizing
        # over w. Thus both univariate searches apply even at a cap switch.
        switches = (cap - 2 - y, 2 - cap - y)
        return maximize_concave_score(score, -width, width, switches)

    return maximize_concave_score(product, 0., width)


def check_four_lines():
    # At cap=2 the second row of (G-I) has norm at most one, so x*x+y*y<=1.
    # Taking z=0,w=-y attains this bound. The optimum has y=1/sqrt(3).
    value = four_lines(.5)
    assert abs(value - 2 / (3 * sqrt(3))) < 3e-15
    # In the even two-dimensional block of (5), the two eigenvalues at
    # this matrix are 8 sqrt(3) and 8 sqrt(3)-24. Test BOTH one-sided slopes.
    d = 2.e-6
    right = -4 * log(four_lines(.5 + d) / value) / d
    left = -4 * log(value / four_lines(.5 - d)) / d
    assert abs(right + 8 * sqrt(3)) < .001
    assert abs(left - (8 * sqrt(3) - 48)) < .001
    # Complementing the Gram matrix maps the cap to cap/(cap-1); signs
    # on alternate rows recover positive edges. This tests far from the kink.
    for cap in (1.34, 1.6, 2., 2.4, 3.8):
        dual_cap = cap / (cap - 1)
        assert abs(four_lines(cap / 4) - (cap - 1)**3 * four_lines(dual_cap / 4)) < 1e-12
    print(f"n=4 full-block secants, left {left:.7f}, right {right:.7f}")


def continuum():
    import numpy as np
    from scipy.integrate import solve_bvp
    from scipy.linalg import eigvalsh
    from scipy.special import roots_legendre

    # Collocate the nonlinear boundary and integral conditions simultaneously.
    def field(x, y, parameter):
        angle, speed, _ = y
        return np.array([speed, -parameter[0] * np.sin(2 * angle), np.cos(angle)**2])

    def residual(left, right, parameter):
        return np.array([left[1], right[1], left[2], right[2] - .5])

    x = np.linspace(0, 1, 41)
    guess = [-np.cos(np.pi * x), np.pi * np.sin(np.pi * x), x / 2]
    profile = solve_bvp(field, residual, x, guess, p=[10.], tol=2e-10, max_nodes=12000)
    assert profile.success, profile.message
    lam = profile.p[0]
    nodes, weights = roots_legendre(180)
    grid, weights = (1 + nodes) / 2, weights / 2
    angle, speed, _ = profile.sol(grid)
    assert np.min(speed) > 0 and np.max(np.abs(angle + angle[::-1])) < 2e-10
    acceleration = -lam * np.sin(2 * angle)
    A = weights @ (speed**2 / 2)
    B = weights @ (speed**4 / 12 - acceleration**2 / 24)
    potential = speed**2 / 2 + lam * np.cos(angle)**2

    # Rayleigh-Ritz in the full Neumann cosine basis, with both parities.
    def leading(count):
        freq = np.pi * np.arange(count)
        basis = np.cos(np.outer(freq, grid))
        basis[1:] *= sqrt(2)
        H = (basis * (weights * potential)) @ basis.T - np.diag(freq**2 / 2)
        return eigvalsh(H)[-3:][::-1]

    spectrum = leading(32)
    assert max(abs(leading(16) - spectrum)) < 2e-9
    mu = spectrum[2]
    np.testing.assert_allclose(spectrum[:2], [lam, 0.], atol=2e-9, rtol=0.)
    np.testing.assert_allclose([A, B, lam, -2*mu],
                               [3.5137378044, 4.1154511194, 10.7745437218, 22.899948],
                               atol=1e-8, rtol=0.)
    print(f"Collocation and cosine Ritz: A={A:.10f} B={B:.10f} jump={-2*mu:.10f}")
    return A, B, lam, mu


def gram_bracket(n, alpha):
    import cvxpy as cp
    import numpy as np

    cap = n * alpha
    gram = cp.Variable((n, n), symmetric=True)
    diag = cp.diag(gram) == 1
    problem = cp.Problem(cp.Maximize(cp.sum(cp.log(cp.diag(gram, k=1)))),
                         [diag, gram >> 0, cap * np.eye(n) - gram >> 0])
    problem.solve(solver="SCS", eps=8e-11, max_iters=100000)
    assert problem.status == cp.OPTIMAL, (n, alpha, problem.status)
    g = gram.value.copy()
    np.fill_diagonal(g, 1.)
    eig = np.linalg.eigvalsh(g)
    masses = np.clip(n - cap * np.arange(n), 0., cap)
    np.testing.assert_allclose(eig[::-1], masses, atol=6e-7, rtol=0.)

    # Move towards I just enough to satisfy both box inequalities with a
    # small floating-point margin. This produces the upper energy estimate.
    mix = (1 - 2e-13) / max(1., 1 - eig[0], (eig[-1] - 1) / (cap - 1))
    edges = np.diag(g, k=1) * mix
    assert min(edges) > 0
    upper = -n * np.log(edges).sum()

    # For any diagonal multipliers y, tangent majorization of sum(log)
    # yields a box support function for W-diag(y). With trace fixed at n,
    # its maximum is the dot product of sorted eigenvalues and masses.
    y = diag.dual_value
    upper_band = np.diag(.5 / edges, k=1)
    adjusted = upper_band + upper_band.T - np.diag(y)
    support = np.linalg.eigvalsh(adjusted)[::-1] @ masses
    lower = upper - n * (support + sum(y) - (n - 1))
    assert -1e-10 <= upper - lower < 8e-6, (n, alpha, lower, upper)
    return lower, upper


def check_sdp():
    A, B, lam, mu = continuum()
    # Test the strict domain ends for n=2 and additional rank thresholds.
    for n, alpha in [(2, .505), (2, .997), (5, .25), (7, 1/3 - .002), (7, 1/3 + .002),
                     (4, .49), (4, .5), (4, .51)]:
        lo, hi = gram_bracket(n, alpha)
        if n in (2, 4):
            exact = -n * log(2 * alpha - 1 if n == 2 else four_lines(alpha))
            assert lo - 1e-9 <= exact <= hi + 1e-9, (n, alpha, lo, exact, hi)

    for n in (11, 16, 21):
        worst = 0.
        for tau in (-.6, 0., .4):
            lo, hi = gram_bracket(n, .5 + tau / n**2)
            predicted = A + (B - lam*tau + 2*mu*min(tau, 0.)) / n**2
            worst = max(worst, n**4 * max(abs(lo - predicted), abs(hi - predicted)))
        assert worst < 120, (n, worst)
        print(f"n={n}  max scaled error over both bracket endpoints={worst:.5f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdp", action="store_true", help="also run collocation, Ritz and full Gram checks")
    args = parser.parse_args()
    check_four_lines()
    if args.sdp:
        check_sdp()
    print("Independent audit checks passed.")
