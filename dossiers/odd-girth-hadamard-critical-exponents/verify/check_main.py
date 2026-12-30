"""Reproducible sanity checks for PROOF_NOTE.md. Only the standard library is needed."""

from itertools import product
from math import exp, fsum, isclose, log, log1p, sqrt
from random import Random

B = 4 * log(2)


def scalar_checks():
    # Work in log coordinates even when D would overflow a float.
    for L in (100, 500, 1000, 10000, 1e6, 1e8):
        e = B / (L - log(L) + 40)
        c = 4 - 40 / L
        log_c_max = log1p(-e) + e / (1 - e) * (log(e) + (L + log(L)) / 2)
        assert log_c_max < log(c)
        assert (16 * L) ** (e / 2) < 2
        assert exp((L + 2 * log(L)) * e / 2) < (1 + L**-0.5) * c
        assert 1 / L + c * (0.25 + 1 / L + L**-2) < 1 - exp(-L / 2) / sqrt(L)
        if L == 1e8:
            target = B * (log(B) - 21) + B**2 / 2
            assert abs(L * (log_c_max - log(4)) - target) < 0.001

    # Direct powered eigenvalue calculation with integer k and d.
    for digits in (10, 20, 40, 100, 200, 300):
        D = 10**digits
        L = log(D)
        num, den = L.as_integer_ratio()
        k = D * den // num
        d = 2 * ((D - k) // 2)
        R = k / d
        a = (1 - 1 / L) / (2 * sqrt(k * (1 + R)))
        b = R * a
        assert 2 * sqrt(k * a * a + d * b * b) + 2 * a < 1
        p = 2 - B / (L - log(L) - 10)
        gap = k * a**p - d * b**p
        assert gap > 1
        rhs = ((2 - p) * log(k) / 2 - p * log(2) + p * log1p(-1 / L)
               - p / 2 * log1p(R) + log1p(-R ** (p - 1)))
        assert isclose(log(gap), rhs, abs_tol=1e-12)
    print("Scalar envelope, active allocations and powered eigenvalue passed")


def inactive_checks():
    # The compactness argument is asymptotic. Include the corner x near M
    # where convergence of the upper estimate can be very slow.
    L = 1e14
    alpha = B / (2 * (L - log(L) + 40))
    q, eps = 1 - alpha, L**-0.5
    M = 1 - 1e-6
    worst = 0
    grid = [j / 400 for j in range(401)] + [M, M - 1e-8, M + 1e-8]
    for x, y in product(grid, repeat=2):
        s = x + y
        if s > 1 or (0.25 < s < 0.75 and x < 0.01):
            continue
        big = L**alpha * x * (1 - s + min(x, M) + L**-2)**q
        small = exp(L * alpha) * (y * (1 - s + 1 / L + L**-2))**q
        worst = max(worst, (1 + eps) * (big + small))
    assert worst < 1
    for j in range(6, 301):
        delta = 10.0**-j
        # Compare after dividing the slack estimate by delta.
        assert 30 * delta**0.35 < 0.9
        for H in (2, 3, 10, 100, 10**4, 10**12):
            assert min(delta + 1 / H, 2 * H * delta) <= 3 * sqrt(delta)
    print(f"Inactive grid and small deficits passed, largest grid bound {worst:.10f}")


def messages(edges, H):
    # Each edge is (i,j,w^2). Run the recursion on both orientations.
    w2 = {(u, v): a for i, j, a in edges for u, v in ((i, j), (j, i))}
    adj = {i: [j for k, j in w2 if k == i] for i, _ in w2}
    hist = [dict.fromkeys(w2, 0.0)]
    for _ in range(H):
        prev = hist[-1]
        cur = {(i, j): a / (1 - fsum(prev[j, k] for k in adj[j] if k != i))
               for (i, j), a in w2.items()}
        for i in adj:
            assert fsum(cur[i, j] for j in adj[i]) < 1
        hist.append(cur)
    r = {ij: fsum(h[ij] for h in hist[1:]) / H for ij in w2}
    a = {}
    for (i, j), val in w2.items():
        m = max(r[i, k] for k in adj[i])
        rem = 1 - fsum(r[i, k] for k in adj[i] if k != j)
        u = rem + fsum(hist[-1][i, k] for k in adj[i] if k != j) / H
        if m > 0.5 and r[i, j] != m:
            u = min(u, 2 * H * (1 - m))
            assert u <= 3 * sqrt(1 - m)
        assert rem <= u + 1e-15 and u <= min(1, rem + 1 / H) + 1e-15
        assert val <= r[j, i] * u + 1e-14
        a[i, j] = r[i, j] * u
    for (i, j), val in w2.items():
        assert val <= sqrt(a[i, j] * a[j, i]) + 1e-14


def message_checks():
    rng = Random(20261229)
    for H in (2, 3, 8, 41):
        for power in (1, 3, 6, 9, 12):
            delta = 10.0**-power
            messages([(0, 1, 1 - delta), (0, 2, delta / 3), (0, 3, delta / 4)], H)
            messages([(0, 1, 1 - delta), (1, 2, delta**2 / 2), (2, 3, 1 - delta)], H)
        for n in (4, 6, 8, 10):
            for _ in range(10):
                # Weighted even cycles have norm below 1 by the row sum bound.
                messages([(i, (i + 1) % n, rng.random() / 4) for i in range(n)], H)
    print("Finite message inequalities passed on stars, paths and even cycles")


def quadratic(edges, z):
    return sum(2 * w * z[i] * z[j] for i, j, w in edges)


def cover_checks():
    # A loop at each vertex and two parallel edges between them.
    base = [(0, 0, 2), (1, 1, 3), (0, 1, 5), (0, 1, 7)]
    count = 0
    for signs in product((-1, 1), repeat=len(base)):
        signed = [(i, j, w * sign) for (i, j, w), sign in zip(base, signs)]
        lifted = [(2*i + sheet, 2*j + (sheet ^ (sign < 0)), w)
                  for (i, j, w), sign in zip(base, signs) for sheet in (0, 1)]
        assert sum(i == j for i, j, _ in lifted) == 2 * signs[:2].count(1)
        pairs = [(i, j) for i, j, _ in lifted if i < 2 <= j]
        assert len(set(pairs)) == (4 if signs[2] != signs[3] else 2)
        for z in product((-1, 0, 1), repeat=4):
            even = [z[i] + z[i+1] for i in (0, 2)]
            odd = [z[i] - z[i+1] for i in (0, 2)]
            assert 2 * quadratic(lifted, z) == quadratic(base, even) + quadratic(signed, odd)
            count += 1
    print(f"Loop, parallel-edge and two-sheet quadratic form checks passed ({count} cases)")


if __name__ == "__main__":
    scalar_checks()
    inactive_checks()
    message_checks()
    cover_checks()
