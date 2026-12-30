"""Independent finite checks for PROOF_NOTE.md. Uses only the standard library."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import exp, fsum, log1p, pi, prod


# For the finite identities choose a rational mixture of step probabilities.
# These identities hold for arbitrary T, even discrete laws away from zero.
LAW = [(Q(1, 3), Q(1, 2)), (Q(2, 3), Q(1, 3))]  # mass, exp(-T)


@cache
def stay(n, x):
    """Solve the first-step equations on 1..n with zero exterior values."""
    s = 2 * x / (1 + x * x)
    # Eliminate from the left to get u[k] = a[k] + b[k] u[k+1].
    a, b = [Q(0)], [Q(0)]
    for k in range(1, n + 1):
        den = 1 - s * b[-1] / 2
        a.append((1 - s + s * a[-1] / 2) / den)
        b.append(s / (2 * den))
    u = [Q(0)] * (n + 2)
    for k in range(n, 0, -1):
        u[k] = a[k] + b[k] * u[k + 1]
        assert u[k] == 1 - (x**k + x**(n + 1 - k)) / (1 + x**(n + 1))
    return u


@cache
def g(i, j):
    if min(i, j) <= 0:
        return Q(0)
    return sum(mass * stay(i + j - 1, x)[i] for mass, x in LAW)


def ranges(site, n):
    """Probabilities of all exact ranges contained in a box of n sites."""
    for lo in range(site + 1):
        for hi in range(site, n):
            i, j = site - lo + 1, hi - site + 1
            prob = g(i, j) - g(i - 1, j) - g(i, j - 1) + g(i - 1, j - 1)
            assert prob > 0
            yield lo, hi, prob


def fills(env, left, right):
    while True:
        seen = env[left:right + 1]
        bounds = min(item[0] for item in seen), max(item[1] for item in seen)
        if bounds == (left, right):
            return bounds == (0, len(env) - 1)
        left, right = bounds


def exact_counts(limit=5):
    # M = n requires a closed n-site box. Enumerate its possible environments.
    # Moving the seed inside the box sums over all positions of that final box.
    mass = {}
    checked = 0
    for n in range(1, limit + 1):
        prefix = [Q(1)]
        for i in range(1, n + 1):
            prefix.append(prefix[-1] * g(i, n + 1 - i))
        A = prefix[n]
        B = {m: sum(prefix[a] * prefix[n - m - a] for a in range(n - m + 1))
             for m in range(1, n + 1)}
        seeds = [(left, right) for left in range(n) for right in range(left, n)]
        full = {seed: Q(0) for seed in seeds}
        total = Q(0)
        for env in product(*(ranges(i, n) for i in range(n))):
            prob = prod(item[2] for item in env)
            total += prob
            for seed in seeds:
                if fills(env, *seed):
                    full[seed] += prob
        assert total == A
        for N in range(1, n + 1):
            mass[N, n] = sum(full[i, i + N - 1] for i in range(n - N + 1))
            # Check (10) = (12) separately for each length, before weighting.
            conditional = sum(mass[N, m] * B[m] for m in range(N, n + 1))
            assert conditional == (n - N + 1) * A, (N, n)
            checked += 1
    print(f"Passed {checked} exact count identities and the first-step checks.")


def h_part(i, d, c):
    """For T exponential of rate c, integrate x^(d+i) / (1+x^d), x=exp(-T)."""
    # Substitute y=x^d. Expand 1/(1+y) in powers of (1-y)/2 and
    # integrate each term by the beta integral. Term ratios are below 1/2.
    alpha = (d + i + c) / d
    term = result = c / (2 * d * alpha)
    k = 0
    while term > 1e-16 * result:
        k += 1
        term *= k / (2 * (alpha + k))
        result += term
    return result


def closure_ratio(n, c):
    d = n + 1
    h = [0.0] + [h_part(i, d, c) for i in range(1, d)]
    logs = []
    for i in range(1, d):
        j = d - i
        p, q = c / (c + i), c / (c + j)
        logs.append(log1p((h[i] + h[j] - p * q) / ((1 - p) * (1 - q))))
    return exp(fsum(logs))


def check_limits():
    for c in (0.5, 1.0, 1.5):
        target = (pi / 2)**(2 * c)
        for n in (64, 1024, 32768):
            value = closure_ratio(n, c)
            print(f"c={c} n={n:5} A_n/q_n^2={value:.8f} limit={target:.8f}")
        assert abs(value / target - 1) < 0.002


if __name__ == "__main__":
    exact_counts()
    check_limits()
