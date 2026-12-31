"""Cold audit of the macroscopic tail. Exact hook checks use standard Python.

Counts actual first-column hook sets. Independently shoots the unit-mass
oscillator in physical time. Tests the mixed local limit by extracting
the exact count coefficient of a complex Poisson-binomial polynomial.
"""

from math import ceil, comb, exp, gcd, isclose, log, pi, sqrt

try:
    import numpy as np
    from numpy.polynomial.legendre import leggauss
    from scipy.integrate import solve_ivp
    from scipy.special import expit, xlogy
except ModuleNotFoundError as error:
    if error.name not in {"numpy", "scipy"}:
        raise
    have_scipy = False
else:
    have_scipy = True


def core_histogram(s, t):
    """Enumerate positive first-column hooks by initial segments modulo s."""
    assert gcd(s, t) == 1
    maximum = (s*s - 1) * (t*t - 1) // 24
    hist = [0] * (maximum + 1)

    def visit(i, previous_depth, count, hook_sum):
        if i == s:
            size = hook_sum - count*(count - 1)//2
            assert 0 <= size <= maximum
            hist[size] += 1
            return
        # A hook in class it can be present only if its positive
        # predecessor under subtraction of t is in class (i-1)t.
        carry = i*t//s - (i-1)*t//s
        residue = i*t % s
        for depth in range(previous_depth + carry + 1):
            visit(i+1, depth, count+depth, hook_sum)
            hook_sum += residue + s*depth

    visit(1, 0, 0, 0)
    assert hist[0] == hist[-1] == 1
    total = sum(hist)
    n = s+t
    assert total*n == comb(n, s)
    mean_times_24 = (s-1)*(t-1)*(n+1)
    variance_times_1440 = s*t*(s-1)*(t-1)*n*(n+1)
    assert sum(24*k*v for k, v in enumerate(hist)) == total*mean_times_24
    centered = sum((24*k-mean_times_24)**2*v for k, v in enumerate(hist))
    assert 1440*centered == total*24**2*variance_times_1440
    return hist


def shoot(p, energy):
    """Return one orbit, its period, normalized radius and mean entropy."""
    log_odds = log(p / (1-p))

    def rhs(time, state):
        u, speed, _, _ = state
        r = expit(log_odds + u)
        entropy = xlogy(r, r/p) + xlogy(1-r, (1-r)/(1-p))
        return speed, p-r, speed*speed, entropy

    def upcrossing(time, state):
        return state[0]

    upcrossing.direction = 1
    final_time = 4*pi/sqrt(p*(1-p)) + 6*sqrt(2*energy)/(p*(1-p))
    solution = solve_ivp(rhs, (0, final_time), (0, sqrt(2*energy), 0, 0),
                         events=upcrossing, method="DOP853", dense_output=True,
                         atol=4e-13, rtol=2e-12, max_step=0.25)
    assert solution.success and len(solution.t_events[0]) >= 2
    period = solution.t_events[0][1]
    _, speed, square_integral, entropy_integral = solution.y_events[0][1]
    assert isclose(speed, sqrt(2*energy), rel_tol=2e-10)
    return solution.sol, period, square_integral/period**3, entropy_integral/period


def orbit_constants(p, energy):
    _, period, radius, rate = shoot(p, energy)
    delta = 0.0001 * energy
    _, earlier, rlo, ilo = shoot(p, energy-delta)
    _, later, rhi, ihi = shoot(p, energy+delta)
    assert earlier < period < later and rlo < radius < rhi
    assert isclose((ihi-ilo)/(rhi-rlo), period**2/2, rel_tol=3e-7)
    derivative = (rhi-rlo)/(2*delta)
    return 12*radius/(p*(1-p))**2, rate, sqrt(p*(1-p)/derivative)/pi


def check_exact_tails():
    for pair in [(1, 1), (1, 9), (3, 5), (5, 7), (7, 9)]:
        assert core_histogram(*pair) == core_histogram(*reversed(pair))
    for s, t in [(8, 9), (11, 12), (14, 15), (6, 23)]:
        n = s+t
        hist = core_histogram(s, t)
        if not have_scipy:
            print(f"N={n:2d} s={s:2d} checked mass, extrema and moments of "
                  f"{sum(hist)} cores")
            continue
        p = s/n
        for energy in (0.18, 0.45):
            x, rate, prefactor = orbit_constants(p, energy)
            maximum = len(hist)-1
            tail = sum(hist[ceil(x*maximum):])
            ratio = tail / sum(hist) * exp(n*rate) / prefactor
            print(f"N={n:2d} s={s:2d} x={x:.4f} exact={tail}/{sum(hist)} "
                  f"tail/asymptotic={ratio:.5f}")
            # Finite-size diagnostic, with a deliberately loose tolerance.
            assert 0.55 < ratio < 1.45


def local_transform(n, s, energy, phase, frequency_nodes):
    p = s/n
    orbit, period, _, _ = shoot(p, energy)
    nodes, weights = leggauss(6)
    times = (np.arange(n)[:, None] + (nodes+1)/2) / n
    u = orbit(((times-phase) % 1).ravel()*period)[0].reshape(times.shape)
    slope = expit(log(p/(1-p))+u) - p
    variance = (p+slope)*(1-p-slope)
    # K*f for a centered second Fourier harmonic of the path.
    kernel = 4*(np.sin(0.2) - np.sin(4*pi*times + 0.2))
    cell_weights = weights/2
    ubar, kbar = u @ cell_weights, kernel @ cell_weights
    probs = expit(log(p/(1-p)) + ubar)
    target_w = p*ubar.sum() + ((u*slope) @ cell_weights).sum()
    target_y = (p*kbar.sum() + ((kernel*slope) @ cell_weights).sum())/sqrt(n)

    # Limiting joint normal density at (0,0) times the conditional
    # characteristic function of the selected path coordinate.
    design = np.array([np.ones_like(u), u, kernel]).reshape(3, -1)
    cov = (design * (variance*cell_weights/n).ravel()) @ design.T
    main = cov[:2, :2]
    residual = cov[2, 2] - cov[2, :2] @ np.linalg.solve(main, cov[:2, 2])
    assert residual > 0 and np.linalg.det(main) > 0
    prediction = exp(-residual/2)/(2*pi*sqrt(np.linalg.det(main)))

    # Invert a compactly supported C^3 Fourier test of W-0.37 with
    # Fourier transform one at zero. Coefficient s enforces Z=0 exactly.
    nodes, weights = leggauss(frequency_nodes)
    bandwidth = 1.5
    beta = bandwidth*nodes
    table = np.zeros((len(beta), s+1), dtype=complex)
    table[:, 0] = 1
    for i, r in enumerate(probs):
        multiplier = r*np.exp(1j*(beta*ubar[i]+kbar[i]/sqrt(n)))
        table[:, 1:] = (1-r)*table[:, 1:] + multiplier[:, None]*table[:, :-1]
        table[:, 0] *= 1-r
    center = np.exp(-1j*(beta*(target_w+0.37)+target_y))
    observed = n*bandwidth/(2*pi) * (weights @ (
        (1-nodes**2)**4 * center * table[:, s]))
    return observed/prediction


def check_local_limit():
    for fraction, energy, phase in [(0.23, 0.36, 0.317), (0.50, 0.5, 0.0)]:
        errors = []
        for n in (71, 211, 433):
            s = round(n*fraction)
            ratio = local_transform(n, s, energy, phase, 112)
            refined = local_transform(n, s, energy, phase, 160)
            assert abs(refined-ratio) < 2e-7
            errors.append(abs(refined-1))
            print(f"N={n:3d} s={s:3d} phase={phase:g} "
                  f"mixed transform / limit={refined:.6f}")
        assert errors[-1] < 0.07 and errors[-1] < errors[0]/2


if __name__ == "__main__":
    check_exact_tails()
    if have_scipy:
        check_local_limit()
    else:
        print("Install NumPy and SciPy for the oscillator and mixed local limit tests.")
