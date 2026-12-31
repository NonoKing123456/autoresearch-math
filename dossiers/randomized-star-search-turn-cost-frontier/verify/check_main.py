"""Numerical checks for PROOF_NOTE.md. Run with Python 3, standard library only."""

from functools import cache
from math import exp, expm1, floor, fsum, isclose


def check_close(x, y, tol=2e-9):
    assert isclose(x, y, rel_tol=tol, abs_tol=tol), (x, y)


def parameters(m, L):
    powers = [exp(j * L) for j in range(m)]
    return fsum(powers), fsum(j * v for j, v in enumerate(powers))


def critical_log(m):
    low, high = 0.0, 2.0
    for _ in range(70):
        mid = (low + high) / 2
        P, A = parameters(m, mid)
        if mid * A < P:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def check_phase(m, L):
    # Split the phase at the only point where the first eligible step
    # changes. Simulate until a hit for each possible position of the ray.
    P, _ = parameters(m, L)
    for t in (1e-8, 0.35, 1, 1.125, m, m + 2.75, 4 * m + 0.99999):
        split = t - floor(t)
        total = 0.0
        for left, right in ((0.0, split), (split, 1.0)):
            if left == right:
                continue
            u = (left + right) / 2
            phase_integral = exp(L * left) * expm1(L * (right - left)) / L
            for ray in range(m):
                i = 0
                while i % m != ray or i + u < t:
                    total += exp(L * i) * phase_integral
                    i += 1
        check_close(total / m, (P * exp(L * t) - m) / (m * L))


def distribution_grid(m, L, last):
    """Return radius, survival and integral from 0 at half-integer log steps.

    On log_r(y) = n + t, 0 <= t < 1, solve (6) by writing S as
    c_n + exp(-k*t) p_n(t), k=L/P. The delayed terms use earlier
    intervals at the same t. Integrate the resulting function separately
    by Simpson quadrature and check the original equation (3).
    """
    P, _ = parameters(m, L)
    k = L / P
    pieces = [(1.0, []) for _ in range(m - 1)]
    value = 1 - m / P
    radius, survival, area = [0.0, 1.0], [1.0, value], [0.0, 1.0]
    for n in range(last):
        previous = pieces[-(m - 1):]
        c = -fsum(v for v, _ in previous)
        coeff = [value - c]
        for degree in range(n):
            term = fsum(p[degree] for _, p in previous if degree < len(p))
            coeff.append(-k * term / (degree + 1))
        pieces.append((c, coeff))

        def evaluate(t):
            return c + exp(-k * t) * fsum(v * t**i for i, v in enumerate(coeff))

        for start in (0.0, 0.5):
            count = 128
            dt = 0.5 / count
            terms = []
            for i in range(count + 1):
                t = start + i * dt
                w = 1 if i in (0, count) else (4 if i % 2 else 2)
                terms.append(w * evaluate(t) * L * exp(L * (n + t)))
            area.append(area[-1] + dt * fsum(terms) / 3)
            value = evaluate(start + 0.5)
            survival.append(value)
            radius.append(exp(L * (n + start + 0.5)))

    for i in range(1, len(radius)):
        rhs = 0.0
        for j in range(1, m):
            lower = area[i - 2*j] if i - 2*j >= 1 else radius[i] / exp(j * L)
            rhs += exp(j * L) * (area[i] - lower)
        check_close(P * radius[i] * survival[i], rhs)
        assert 0 < survival[i] < survival[i-1]
    slopes = [(survival[i+1] - survival[i]) / (radius[i+1] - radius[i])
              for i in range(1, len(radius) - 1)]
    assert all(x <= y + 1e-12 for x, y in zip(slopes, slopes[1:]))
    return radius, survival, area


def check_prefixes(m, L):
    P, A = parameters(m, L)
    M = m / (P - L * A)
    assert M > 1
    check_close(A * M / m - P * (M - 1) / (m * L), (P - m) / (m * L))
    radius, survival, area = distribution_grid(m, L, m + 2)

    @cache
    def best(state):
        # A sorted tuple identifies states only up to ray relabeling.
        # Any ray can be the last one visited. Its previous frontier can
        # be any strictly smaller grid entry, including the unvisited 0.
        if state[-1] == 0:
            return 0.0
        cost_factor = fsum(survival[i] for i in state)
        answer = float("inf")
        for pos, index in enumerate(state):
            if pos and index == state[pos-1]:
                continue
            others = state[:pos] + state[pos+1:]
            for prev in range(index):
                parent = tuple(sorted(others + (prev,)))
                answer = min(answer, best(parent) + radius[index] * cost_factor)
        return answer

    # A geometric prefix reaches each of these states with equality in
    # the potential bound. A cheaper prefix in ANY order could be joined
    # to the geometric continuation, contradicting the theorem.
    weights = [0.0]
    for j in reversed(range(1, m)):
        weights.append(weights[-1] + exp(j * L))
    check_close(fsum(weights), A)
    for offset in (0, 1):
        for length in range(1, m + 3):
            visited = tuple(1 + offset + 2*i for i in range(length))
            goal = ((0,) * m + visited)[-m:]
            drop = fsum(w * (area[i] - radius[i] * survival[i])
                        for w, i in zip(weights, goal))
            check_close(best(goal), drop)
    return best.cache_info().currsize


if __name__ == "__main__":
    for m in (2, 3, 4, 5, 8, 20):
        critical = critical_log(m)
        P, A = parameters(m, critical)
        check_close(critical * A, P, 1e-13)
        states = 0
        for fraction in (0.03, 0.6, 0.9999, 1.0):
            L = fraction * critical
            check_phase(m, L)
            if m <= 5 and fraction < 1:
                states += check_prefixes(m, L)
        print(f"m={m:2d} r_m={exp(critical):.9f} phase checks passed",
              f"DP states checked={states}" if states else "")
    print("All checks passed.")
