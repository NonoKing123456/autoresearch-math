"""Independent checks for PROOF_NOTE.md. Run with standard Python 3.

Checks (1) against a first-column hook enumeration and tests the determinant
and radial inverse by elimination. If NumPy and SciPy are present, also
diagonalize the covariance and sample tail ratios using a rotation mixture.
The sampling check is statistical only.
"""
import math
from collections import Counter
from itertools import combinations

try:
    import numpy as np
    from scipy.integrate import solve_ivp
    from scipy.optimize import brentq
    from scipy.special import expit, logsumexp
except ModuleNotFoundError as exc:
    if exc.name not in ("numpy", "scipy"):
        raise
    scientific = False
else:
    scientific = True


def hook_sizes(s, t):
    # Positive first-column hooks form a set closed under subtraction of
    # s and t when positive, avoiding their multiples. All must lie in the
    # gaps of the numerical semigroup. Each residue mod s has a representative
    # j*t with j < s, so no gap reaches s*t.
    reachable = {0}
    gaps = []
    for i in range(1, s * t):
        if i - s in reachable or i - t in reachable:
            reachable.add(i)
        else:
            gaps.append(i)
    sizes = Counter()
    chosen = set()

    def visit(i, size):
        if i == len(gaps):
            sizes[size] += 1
            return
        visit(i + 1, size)
        v = gaps[i]
        if all(v < m or v - m in chosen for m in (s, t)):
            new_size = size + v - len(chosen)
            chosen.add(v)
            visit(i + 1, new_size)
            chosen.remove(v)

    visit(0, 0)
    return sizes


def check_words():
    for s, t in [(1, 4), (2, 5), (3, 7), (4, 7), (5, 8), (7, 9), (8, 9)]:
        n = s + t
        sizes = Counter()
        for positions in combinations(range(n), s):
            steps = [-s] * n
            for i in positions:
                steps[i] += n
            h = hsum = hsq = 0
            for step in steps:
                hsum += h
                hsq += h * h
                h += step
            # 24*n^2 times the size using the vertex formula.
            numerator = 12 * (n * hsq - hsum**2) - n**2 * (n**2 - 1)
            size, rem = divmod(numerator, 24 * n**2)
            assert rem == 0
            sizes[size] += 1
        exact = hook_sizes(s, t)
        assert sizes == Counter({k: n * v for k, v in exact.items()})
        assert max(sizes) == (s**2 - 1) * (t**2 - 1) // 24
        rate_scale = (s - 1) * (t - 1) * (n + 1)
        assert sum(24 * k * v for k, v in exact.items()) == rate_scale * sum(exact.values())
        print(f"({s},{t})  {sum(exact.values())} cores, max={max(sizes)}")


def quadrature(p, energy, cells=128):
    """Midpoint rule between turning points after a cosine substitution."""
    def potential(u):
        return math.log1p(p * math.expm1(u)) - p * u

    def root(sign):
        lo, hi = 0., 1.
        while potential(sign * hi) < energy:
            hi *= 2
        for _ in range(60):
            mid = (lo + hi) / 2
            if potential(sign * mid) < energy:
                lo = mid
            else:
                hi = mid
        return sign * (lo + hi) / 2

    left, right = root(-1), root(1)
    width = (right - left) / 2
    a = b = 0.
    for j in range(cells):
        theta = math.pi * (j + 0.5) / cells
        u = left + width * (1 - math.cos(theta))
        weight = width * math.sin(theta) * math.pi / cells
        rad = math.sqrt(energy - potential(u))
        a += weight * rad
        b += weight / rad
    return b, a / b**3, right


def check_reduced(p, energy, n=192):
    """Check (7), (22) by adding the translation projection to I-lambda*G."""
    b, radius, right = quadrature(p, energy)
    lam = 2 * b**2
    step = energy * 0.0003
    bm, rm, _ = quadrature(p, energy - step)
    bp, rp, _ = quadrature(p, energy + step)
    db, dr = (bp - bm) / (2 * step), (rp - rm) / (2 * step)
    assert db > 0 and dr > 0

    def slope(u):
        return p / (p + (1 - p) * math.exp(-u)) - p

    # RK4 with two steps per cell, sampling vertices and edge midpoints.
    h, u, dt = 0., right, 0.5 / n
    heights, tangent, prefix = [], [], [0.]
    for j in range(2 * n):
        if j % 2:
            r = p + slope(u)
            prefix.append(prefix[-1] + r * (1 - r) / n)
        else:
            heights.append(h)
            tangent.append(slope(u))
        k1, l1 = slope(u), -lam * h
        k2, l2 = slope(u + dt*l1/2), -lam * (h + dt*k1/2)
        k3, l3 = slope(u + dt*l2/2), -lam * (h + dt*k2/2)
        k4, l4 = slope(u + dt*l3), -lam * (h + dt*k3)
        h += dt * (k1 + 2*k2 + 2*k3 + k4) / 6
        u += dt * (l1 + 2*l2 + 2*l3 + l4) / 6
    assert abs(u - right) + abs(h) < 1e-6
    assert math.isclose(sum(x*x for x in heights)/n, radius, rel_tol=1e-6)
    mass = prefix.pop()
    d2 = sum(v*v for v in tangent) / n
    # Center the bridge covariance min(x,y)-xy/mass in both indices.
    bridge = [[min(x, y) - x*y/mass for y in prefix] for x in prefix]
    means = [sum(row)/n for row in bridge]
    overall = sum(means)/n
    # Cholesky factorization, solving the lower system on h in parallel.
    lower, sol = [], []
    det = 1.
    for i, row in enumerate(bridge):
        current = []
        for j in range(i + 1):
            cov = row[j] - means[i] - means[j] + overall
            entry = (i == j) + (tangent[i]*tangent[j]/d2 - lam*cov)/n
            other = lower[j] if j < i else current
            pivot = entry - sum(x*y for x, y in zip(current, other))
            if j < i:
                current.append(pivot / other[j])
            else:
                assert pivot > 0
                det *= pivot
                current.append(math.sqrt(pivot))
        lower.append(current)
        sol.append((heights[i] - sum(x*y for x, y in zip(current, sol))) / current[i])
    radial = (sum(x*x for x in sol)/n - radius) / lam
    err_d = abs(det / (d2 * db / (mass*b)) - 1)
    err_m = abs(radial / (dr / (8*b*db)) - 1)
    print(f"p={p:g} E={energy:g} relative errors D={err_d:.3g} m={err_m:.3g}")
    assert max(err_d, err_m) < 0.008


def orbit(p, energy):
    """Regularized quadrature in signed square-root coordinates."""
    q = 1 - p
    lp, lq = math.log(p), math.log(q)
    logit = lp - lq

    def potential(u):
        return np.logaddexp(lq - p * u, lp + q * u)

    def inverse(w):
        level = w * w / 2
        outer = (level - lp) / q + 1 if w > 0 else (lq - level) / p - 1
        return brentq(lambda u: potential(u) - level, min(0, outer), max(0, outer),
                      xtol=2e-14)

    z, weights = np.polynomial.legendre.leggauss(112)
    angle = z * math.pi / 2
    radius = math.sqrt(2 * energy)
    w = radius * np.sin(angle)
    u = np.array([inverse(x) for x in w])
    r = expit(logit + u)
    g = r - p
    du = w / g
    ddu = (1 - r * (1 - r) * du**2) / g
    weights = weights * (math.pi / math.sqrt(2))
    b = weights @ du
    bp = weights @ (ddu * np.sin(angle) / radius)
    a = energy * (weights @ (du * np.cos(angle)**2))
    norm = a / b**3
    rp = (b**2 / 2 - 3 * a * bp) / b**4
    lam = 2 * b**2
    x = 12 * norm / (p * q)**2
    rate = 3 * a / b - energy
    pref = math.sqrt(p * q / rp) / math.pi
    assert 0 < x < 1 and rate > 0 and bp > 0 and rp > 0

    sol = solve_ivp(lambda _, y: [expit(logit + y[1]) - p, -lam * y[0]],
                    (0, 1), [0, inverse(radius)], method="DOP853",
                    atol=2e-14, rtol=2e-13, dense_output=True)
    assert sol.success
    np.testing.assert_allclose(sol.y[:, 0], sol.y[:, -1], atol=2e-9)
    return x, rate, pref, b, bp, norm, rp, sol.sol


def check_spectrum(p, energy, n=384):
    x, rate, pref, b, bp, norm, rp, path = orbit(p, energy)
    mirror = orbit(1 - p, energy)
    np.testing.assert_allclose([x, rate, pref], mirror[:3], rtol=2e-8)
    lam = 2 * b**2
    h, u = path(np.arange(n) / n)
    logit = math.log(p / (1 - p))
    r = expit(logit + u)
    d2 = np.mean((r - p)**2)
    np.testing.assert_allclose(np.mean(h**2), norm, rtol=2e-9)
    # Construct the covariance of a centered primitive conditioned on
    # zero endpoint. Use edge midpoints for the variance weights.
    re = expit(logit + path((np.arange(n) + 0.5) / n)[1])
    a = re * (1 - re)
    k = np.tril(np.ones((n, n)), -1) / n
    k -= k.mean(axis=0)
    cov = (k * a) @ k.T - np.outer(k @ a, k @ a) / a.sum()
    vals, vecs = np.linalg.eigh(cov)
    det = np.prod(1 - lam * vals[:-1])
    coords = (vecs[:, :-1].T @ h) / math.sqrt(n)
    radial = np.sum(coords**2 * vals[:-1] / (1 - lam * vals[:-1]))
    numerical = [lam * vals[-1], det, radial]
    theory = [1, d2 * bp / (b * a.mean()), rp / (8 * b * bp)]
    err = np.max(np.abs(np.array(numerical) / theory - 1))
    print(f"p={p:.3f} E={energy:.3f} x={x:.5f} C={pref:.5f} "
          f"max spectrum relative error={err:.2g}")
    np.testing.assert_allclose(numerical, theory, rtol=0.004)


def tail_sample(s, n, energy, rng, samples=180000):
    """Estimate P(tail)*exp(nI)/C with the exact rotation mixture."""
    assert math.gcd(s, n) == 1
    p, q = s / n, 1 - s / n
    x, rate, pref, *_, path = orbit(p, energy)
    u = path((np.arange(n) + 0.5) / n)[1]
    probs = expit(math.log(p / q) + u)
    normalizer = np.logaddexp(math.log(q), math.log(p) + u).sum()
    spectrum = np.fft.rfft(u).conj()
    log_endpoint = math.log(math.comb(n, s)) + s * math.log(p) + (n - s) * math.log(q)
    maximum = (s**2 - 1) * ((n - s)**2 - 1) // 24
    total = squares = 0.
    hits = 0
    for start in range(0, samples, 2048):
        bits = rng.random((min(2048, samples - start), n)) < probs
        bits = bits[bits.sum(axis=1) == s]
        heights = np.cumsum(n * bits - s, axis=1)
        sizes = heights.var(axis=1) / 2 - (n * n - 1) / 24
        bits = bits[sizes >= x * maximum]
        if not len(bits):
            continue
        hits += len(bits)
        # Rotation-invariant integrands have the same expectation under
        # a single tilt and its uniform mixture over all n translations.
        scores = np.fft.irfft(np.fft.rfft(bits, axis=1) * spectrum, n=n, axis=1)
        log_lr = logsumexp(scores, axis=1) - math.log(n) - normalizer
        weights = np.exp(n * rate - math.log(pref) - log_endpoint - log_lr)
        total += weights.sum()
        squares += weights @ weights
    ratio = total / samples
    se = math.sqrt((squares / samples - ratio**2) / (samples - 1))
    print(f"N={n} s={s} x={x:.5f} hits={hits} "
          f"estimated tail / asymptotic={ratio:.4f}, MC standard error={se:.4f}")


if __name__ == "__main__":
    check_words()
    cases = [(0.5, 0.06), (0.25, 0.35), (0.75, 0.8), (0.1, 0.25)]
    for p0, e0 in cases:
        check_reduced(p0, e0)
    if not scientific:
        print("Standard checks passed. Optional NumPy/SciPy checks skipped.")
        raise SystemExit(0)
    for p0, e0 in cases:
        check_spectrum(p0, e0)
    generator = np.random.default_rng(20261229)
    for count, length in [(25, 101), (64, 257), (128, 257), (256, 513)]:
        tail_sample(count, length, 0.21, generator)

