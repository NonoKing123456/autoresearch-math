"""Audit the spectral measures in (1) and (6) using heat-bath updates on spins.

Run with Python 3 (standard library). Chebyshev moments probe the spectrum
without choosing observation times or diagonalizing the bit Hamiltonian.
"""

import math
import random


def heat_bath(n, beta):
    states = range(1 << n)
    energy = []
    for state in states:
        spin = [1 - 2 * ((state >> i) & 1) for i in range(n)]
        energy.append(sum(spin[i - 1] * spin[i] for i in range(n)))
    weights = [math.exp(beta * e) for e in energy]
    total = math.fsum(weights)
    pi = [v / total for v in weights]

    # M = 2(-L)/n - I. Compute the heat-bath probabilities from Gibbs
    # weights of the two allowed configurations, independently of gamma.
    rows = []
    for x in states:
        row = []
        for i in range(n):
            y = x ^ (1 << i)
            p = weights[y] / (weights[x] + weights[y])
            row.append((y, -2 * p / n))
        row.append((x, -1 - math.fsum(v for _, v in row)))
        rows.append(row)
    return rows, pi, energy


def chebyshev_actions(rows, values, order):
    prev = values
    yield prev
    curr = [math.fsum(w * prev[y] for y, w in row) for row in rows]
    yield curr
    for _ in range(2, order + 1):
        nxt = [2 * math.fsum(w * curr[y] for y, w in row) - old
               for old, row in zip(prev, rows)]
        prev, curr = curr, nxt
        yield curr


def predicted_atoms(n, gamma, beta, pi_a, sign):
    # Expand the product in (1) as the Laplace transform at time 2t.
    base_energy = 0 if sign == 1 else 1 + gamma
    mass = 2 * pi_a
    if sign == -1:
        rho_n = math.tanh(beta)**n
        mass *= n * math.exp(2 * beta) * (1 + rho_n) / (1 - rho_n)
    atoms = [(base_energy, mass)]
    mean_atoms, variance_atoms = [], []
    for j in range(1 if sign == 1 else 2, n, 2):
        k = math.pi * j / n
        eps = 1 - gamma * math.cos(k)
        odds = math.exp(4 * beta) * math.tan(k / 2)**2
        atoms += [(e + 2 * eps, p * odds) for e, p in atoms]
        w = (1 - gamma) * math.cos(k / 2)**2 / eps
        mean_atoms.append((2 * eps, w * odds))
        variance_atoms.append((2 * eps, w**2 * odds))
    return atoms, mean_atoms, variance_atoms


def moment(atoms, n, degree):
    # Evaluate T_degree(2e/n-1) trigonometrically, independently of
    # the three-term recurrence used for the configuration-space matrix.
    def value(e):
        x = 2 * e / n - 1
        if abs(x) > 1 + 1e-13:
            raise AssertionError(("energy outside [0,n]", e, n))
        return math.cos(degree * math.acos(max(-1, min(1, x))))
    return math.fsum(p * value(e) for e, p in atoms)


def check_spectrum(n, gamma):
    beta = math.atanh(gamma) / 2
    rows, pi, energy = heat_bath(n, beta)
    a = sum(1 << i for i in range(1, n, 2))
    opposite = (len(pi) - 1) ^ a
    order = 2 * (1 << (n // 2)) + 2
    worst = 0

    def check(label, degree, actual, atoms):
        nonlocal worst
        expected = moment(atoms, n, degree)
        error = abs(actual - expected) / (1 + abs(expected))
        if not error < 2e-10:
            raise AssertionError((label, n, gamma, degree, actual, expected))
        worst = max(worst, error)

    for sign in (1, -1):
        point = [0.0] * len(pi)
        point[a], point[opposite] = 1, sign
        atoms, means, variances = predicted_atoms(n, gamma, beta, pi[a], sign)
        for j, vector in enumerate(chebyshev_actions(rows, point, order)):
            check(f"sector {sign}", j, vector[a], atoms)
        if sign == 1:
            avg = math.fsum(p * e for p, e in zip(pi, energy))
            x0 = [(avg - e) / 4 for e in energy]
            weighted = [p * v for p, v in zip(pi, x0)]
            for j, vector in enumerate(chebyshev_actions(rows, x0, order)):
                # (P_{2t} X_0)(a) and <X_0,P_{2t} X_0>_pi in (6).
                check("alternating energy", j, vector[a], means)
                inner = math.fsum(v * u for v, u in zip(weighted, vector))
                check("equilibrium energy", j, inner, variances)
    return worst


def check_low_frequencies(gamma, s):
    # Independently integrate the low-k limiting contribution at log(n)=1e9.
    # y=sqrt(8*gamma*t)*sin(k/2) makes the exponential exactly exp(-y*y).
    log_n = 1e9
    theta = 1 - gamma
    t = (log_n - 1.5 * math.log(log_n)) / (4 * theta) + s
    scale = math.sqrt(8 * gamma * t)
    step = 1 / 256
    def integrand(y):
        return y*y * math.exp(-y*y) / (1 - (y / scale)**2)**1.5
    integral = step * math.fsum(integrand((j + 0.5) * step) for j in range(12 * 256))
    beta = math.atanh(gamma) / 2
    estimate = (log_n / scale**2)**1.5 * math.exp(4 * beta - 4 * theta * s) * integral / math.pi
    target = math.exp(4 * beta - 4 * theta * s) * (2 * theta / gamma)**1.5 / (32 * math.sqrt(math.pi))
    if abs(estimate / target - 1) > 2e-7:
        raise AssertionError(("Laplace constant", gamma, s, estimate, target))


if __name__ == "__main__":
    rng = random.Random(60837)
    cases = [(n, gamma) for n in (4, 6, 8)
             for gamma in (0, 1/3, math.nextafter(1/3, 1), 0.7, 0.999)]
    cases.extend((n, rng.uniform(0.34, 0.99)) for n in (4, 6, 8, 10))
    worst = max(check_spectrum(*case) for case in cases)
    print(f"{len(cases)} finite spectra passed in both sectors; worst scaled moment error {worst:.3g}")
    for gamma in (math.nextafter(1/3, 1), 0.7, 0.999):
        for s in (-3, 0, 2):
            check_low_frequencies(gamma, s)
    print("9 independent low-frequency constant checks passed")
