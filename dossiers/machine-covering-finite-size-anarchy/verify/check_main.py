"""Independent sanity checks for PROOF_NOTE.md. Only the standard library is needed."""
from collections import Counter
from fractions import Fraction as F
from math import fsum, log
from random import Random

P = log(10, 4)
R = 0.01
TOL = 3e-14


def check_family(level):
    m = 2 * (10**level - 1)
    n = [2 * (4**i - 1) // 3 for i in range(level + 1)]
    delta = F(1, 30 * n[-1])
    target = F(17, 10) - delta
    jobs, equilibrium, covering = Counter(), Counter(), Counter()
    jobs[1] = m
    equilibrium[(1, 1)] = m // 2
    for i in range(1, level + 1):
        h = 6 * 10**(level - i)
        a = F(1, 2) + (n[i] - 1) * delta
        b = F(1, 2) - (n[i] - 1) * delta
        c = F(1, 5) + 4 * n[i-1] * delta
        d = F(1, 5) - n[i] * delta
        for x, count in [(a, h), (b, 2*h), (c, 2*h), (d, h)]:
            jobs[x] += count
        equilibrium[(a, b, b)] += h
        if i == 1:
            equilibrium[(c,) * 6] += 2*h // 6
        else:
            equilibrium[(c,) + (prev_d,) * 5] += 2*h
        prev_d = d
        covering[(1, a, d)] += h
        covering[(1, b, c)] += 2*h
    equilibrium[(d,) * 6] += 1
    for assignment in (equilibrium, covering):
        assert sum(assignment.values()) == m
        used = Counter()
        for row, count in assignment.items():
            for x in row:
                used[x] += count
        assert used == jobs and min(used) > 0
    assert min(map(sum, equilibrium)) == 1
    assert max(sum(row) - min(row) for row in equilibrium) <= 1
    assert all(sum(row) == target for row in covering)


def G(a, b, t):
    s = min(t, (b/(a*P)) ** (1/(P-1)))
    return a*s**P + b*(t-s)


def modified(K, e):
    def U(t):
        return min(t/(1.5*(1.5-t)), G(K, 0.47, t+2*e))

    def V(t):
        return min(t/(1.2*(1.2-t)), G(2*K, 0.94, t+e))

    def W(t):
        return min(t/(1.2*(1.2+t)), G(K, 0.72, t+3*e))

    def w(x):
        if x > 1:
            return 1
        if 0.49 <= x <= 0.51:
            return 1/3 + (2*U(x-0.5) if x >= 0.5 else -U(0.5-x))
        if 0.19 <= x <= 0.21:
            return 1/6 + (W(x-0.2) if x >= 0.2 else -V(0.2-x))
        base = x/(1+x) if x <= 0.5 else min(x/(2-x), 0.5)
        return min(base, (1-1/K)*x)

    return U, V, W, w


def check_weights(K, e, rng):
    U, V, W, w = modified(K, e)
    error = 4000*K*e**P
    grid = [0.0, R] + [10**(-2-i/80) for i in range(961)]
    for a, b in [(K, 0.47), (2*K, 0.94), (K, 0.72), (2*K, 0.64)]:
        split = (b/(a*P))**(1/(P-1))
        grid.extend(split*f for f in (0.99999, 1, 1.00001))
    for t in grid:
        assert abs(5*G(2*K, 0.64, t/4)-G(K, 0.8, t)) <= TOL
        assert V(t) + TOL >= G(2*K, 0.64, t+e) - 2*K*(17*e)**P
        if t+e <= R:
            assert V(t+e) <= 2*U(t)+2*K*(6*e)**P+TOL
            assert U(t+e) <= W(t)+K*(5*e)**P+TOL
        for x in (t, 0.2-t, 0.2+t, 0.5-t, 0.5+t, 1-t):
            assert x/2-TOL <= w(x) <= min(0.5, (1-1/K)*x)+TOL
        # Boundary configurations of (1)
        for group in ([0.5+t, 0.5-t, 0.5-t], [0.2+t]+[0.2-t/4]*5):
            assert fsum(map(w, group)) <= 1+error+TOL
        for a in (-t, t):
            pair = [0.5+a, 0.2-a-e]
            assert fsum(map(w, pair)) >= 0.5-error-TOL

    for _ in range(3000):
        # Split S among k positives. Add a common shift to the n deficits
        # to make their sum after deleting the largest equal to S.
        k = rng.randint(1, 4)
        n = 6-k
        S = 10**rng.uniform(-13, -2.35)
        pos = [rng.random()**3 for _ in range(k)]
        neg = [rng.random()*S/n for _ in range(n)]
        shift = (S-sum(neg)+max(neg))/(n-1)
        group = [0.2+S*x/sum(pos) for x in pos]+[0.2-y-shift for y in neg]
        assert abs(fsum(group)-min(group)-1) <= TOL
        assert fsum(map(w, group)) <= 1+error+TOL
        # Split some load off the fifth into tiny pieces.
        a = rng.choice((-S, S))
        z = S*rng.random()
        parts = rng.randint(1, 10)
        group = [1, 0.5+a, 0.2-e-a-z] + [z/parts]*parts
        assert abs(fsum(group)-(1.7-e)) <= TOL
        assert fsum(map(w, group)) >= 1-error-TOL


if __name__ == "__main__":
    for level in range(1, 26):
        check_family(level)
    print("Exact rational construction checks passed for levels 1 through 25.")
    rng = Random(1977)
    for K in (400, 2000, 100000):
        for e in (0, 1e-12, 1e-10, 1e-8, 1e-6, 1/K):
            check_weights(K, e, rng)
    print("Weight checks passed for 18 parameter pairs, including zero tolerance.")
