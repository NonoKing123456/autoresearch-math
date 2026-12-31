"""Independent finite Hardy audit. Run with Python 3 (standard library)."""

from math import ceil, exp, expm1, fsum, log, log1p, pi, sqrt
from random import Random


def logadd(x, y):
    return max(x, y) + log1p(exp(-abs(x - y)))


def norm_bracket(q, n):
    """Bound the optimum from a positive vector, independently of shooting."""
    m = q - 1
    # v_j = log(a_j^(p-1)). Keeping these logs avoids underflow near p=1.
    v = [0.0] * n
    for _ in range(500):
        prefix = float("-inf")
        terms = []
        for k, entry in enumerate(v, 1):
            prefix = logadd(prefix, m * entry)
            terms.append((prefix - log(k)) / m - log(k))
        tail = float("-inf")
        updated = [0.0] * n
        for j in reversed(range(n)):
            tail = logadd(tail, terms[j])
            updated[j] = tail
        # R_j = [H^T (Ha)^(p-1)]_j / a_j^(p-1), with H the Hardy matrix.
        # The quotient at a is a weighted mean of R_j. Weighted Jensen in
        # each row, with weights H_ij a_j/(Ha)_i, gives d_N <= max R_j.
        ratios = [exp(new - old) for new, old in zip(updated, v)]
        low, high = min(ratios), max(ratios)
        if high - low <= 2e-13 * low:
            return low, high
        v = [entry - updated[0] for entry in updated]
    raise ArithmeticError("Norm bracket failed to contract")


def terminal_residual(q, n, lam):
    z = 1.0
    for k in range(1, n + 1):
        w = z - lam / k
        if w <= 0 or k == n:
            return k, w
        z = w * ((k + 1) / (k + w ** (q - 1))) ** (1 / (q - 1))


def check_optima():
    rng = Random(839025)
    cases = [(3, 1), (2, 2), (1000.25, 16), (3, 64)]
    cases.extend((rng.uniform(2, 35), rng.randint(2, 55)) for _ in range(24))
    for q, n in cases:
        low, high = norm_bracket(q, n)
        k, w = terminal_residual(q, n, (1 - 2e-9) / high)
        assert k == n and w > 0, (q, n, low, high, k, w)
        k, w = terminal_residual(q, n, (1 + 2e-9) / low)
        assert k <= n and w < 0, (q, n, low, high, k, w)
    print(f"{len(cases)} independent variational brackets passed")


# Positive nodes and weights for 8-point Gauss-Legendre on [-1,1].
RULE = ((0.1834346424956498, 0.3626837833783620),
        (0.5255324099163290, 0.3137066458778873),
        (0.7966664774136267, 0.2223810344533745),
        (0.9602898564975363, 0.1012285362903763))


def integral(fun, left, right, mesh=0.25):
    def composite(n):
        half = (right - left) / (2 * n)
        def panel(i):
            mid = left + (2 * i + 1) * half
            return fsum(w * (fun(mid - t * half) + fun(mid + t * half))
                        for t, w in RULE)
        return half * fsum(panel(i) for i in range(n))

    n = max(1, ceil(abs(right - left) / mesh))
    coarse, fine = composite(n), composite(2 * n)
    assert abs(fine - coarse) < 1e-12 * (1 + abs(fine)), (left, right, fine, coarse)
    return fine


def limiting_profile(s):
    def g(u):
        return expm1(u) - u + s
    # Past -64 the affine tail integrates exactly after renormalization.
    # For the tested s the omitted exponential tails are below 1e-22.
    # Geometric panels resolve the O(sqrt(s)) bottleneck at small s.
    edges = [0.0, min(1.0, sqrt(s))]
    while edges[-1] < 64:
        edges.append(min(64, 2 * edges[-1]))
    points = [-t for t in reversed(edges[1:])] + edges
    def central(fun):
        return fsum(integral(fun, a, b, mesh=min(0.25, (b - a) / 4))
                    for a, b in zip(points, points[1:]))
    phi = central(lambda u: 1 / g(u)) - log(63 + s)
    j = central(lambda u: u*u * exp(u) / (2 * g(u)**2))
    return phi, j


def check_profile_ends():
    parameters = [1e-6, 1e-4, 0.1, 1.0, 10.0, 1e4, 1e6]
    values = [limiting_profile(s)[0] for s in parameters]
    assert all(x > y for x, y in zip(values, values[1:]))
    left = [abs(sqrt(s) * phi - pi * sqrt(2))
            for s, phi in zip(parameters[:2], values[:2])]
    right = [abs(phi + log(s)) for s, phi in zip(parameters[-2:], values[-2:])]
    assert left[0] < min(0.01, left[1] / 5), left
    assert right[-1] < min(2e-5, right[0] / 10), right
    print("Both endpoint normalizations and profile ordering passed")


def discrete_constant(end):
    b = 1.0
    for k in range(1, end):
        h = 1 / k
        b += b * expm1(h - log1p(h)) + 1 / (k + 1)
    # log(alpha_k) <= 1/(2k^2), so all partial products are < e,
    # b_k <= e(1+log k), and |b_(k+1)-b_k-log(1+1/k)| <= (b_k+1)/k^2.
    # Integrate the decreasing majorant from end-1 to infinity.
    radius = (exp(1) * (2 + log(end - 1)) + 1) / (end - 1)
    return b - log(end), radius


def passage(q, s, upper):
    """Integral in (11) up to upper, using t=log(1-u) on the negative side."""
    def inv(u):
        return 1 / (expm1(q * log1p(u / q)) - u + s)
    left = integral(lambda t: exp(t) * inv(-expm1(t)),
                    log1p(max(0, -upper)), log1p(q))
    return left + integral(inv, 0, max(0, upper))


def prefix(q, s, end):
    # Evolve x=m(1-z), starting at zero. Form increments before adding
    # them to x so that tiny late steps do not subtract nearly equal z's.
    m = q - 1
    star = exp(-log(q) / m)
    speed = star * (m + s) / q
    x = 0.0
    for k in range(1, end):
        h = 1 / k
        loss = speed * h
        frac = (x + loss) / m
        assert 0 < frac < 1
        wm = exp(m * log1p(-frac))
        gain = (m - x - loss) * expm1((log1p(h) - log1p(h * wm)) / m)
        x += loss - gain
    return q * expm1(log(q) / m) - (q / m) * x / star


def check_tail_bound():
    count = 0
    for q, s in [(3, 2), (5.125, 3.75), (8.5, 7.5)]:
        m = q - 1
        star = exp(-log(q) / m)
        lam = star * (1 + s / m) / q
        c0 = 3 * q / (s * star)
        # Compute every state here, including the actual stopping index.
        states = [1.0]
        for k in range(1, 200001):
            w = states[-1] - lam / k
            if w <= 0:
                break
            states.append(w * ((k + 1) / (k + w**m)) ** (1 / m))
        else:
            raise AssertionError((q, s, "no stop within test budget"))
        n = len(states)
        for r in sorted({max(4, ceil(c0)), n // 2, n - 1, n}):
            assert max(4, c0) <= r <= n
            z = states[r - 1]
            remaining = integral(lambda t: 1 / (lam - (t - t**q) / m), 0, z,
                                 mesh=0.02)
            assert abs(remaining - log(n / r)) <= (c0 + 12) / (r - 1), (q, s, r)
            count += 1
    print(f"{count} direct checks of (17), including r=n, passed")


def check_crossover():
    b, b_radius = discrete_constant(200001)
    for s in (0.375, 1.0, 7.5):
        phi, j = limiting_profile(s)
        for q in (384.5, 3072.125):
            m = q - 1
            star = exp(-log(q) / m)
            r = 2**21
            c0 = 3 * q / (s * star)
            assert s <= m and r >= max(4, c0)
            upper = prefix(q, s, r)
            tau = log(r) / m + passage(q, s, upper) - log(q)
            residual = q * (tau - phi) - (s - 1 + j - b)
            radius = b_radius + (q / m) * (c0 + 12) / (r - 1)
            print(f"Q={q:8.3f} s={s:5.3f} scaled residual {residual:+.6f}, "
                  f"analytic truncation radius {radius:.6f}")
            assert abs(residual) + radius < (0.15 if q < 1000 else 0.025)
    print("All checks passed")


if __name__ == "__main__":
    check_optima()
    check_tail_bound()
    check_profile_ends()
    check_crossover()
