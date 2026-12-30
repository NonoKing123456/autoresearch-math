"""Direct heat-bath checks for PROOF_NOTE.md using only Python's standard library."""

import math


def dot(x, y):
    return math.fsum(a * b for a, b in zip(x, y))


def apply(rows, vector):
    return [sum(p * vector[j] for j, p in row) for row in rows]


def evolve(rows, vector, mean):
    """Average powers of a one-update kernel (or its transpose) over Poisson(nt)."""
    # On this test grid mean <= 40. Bound the omitted Poisson mass by
    # a geometric series once successive probabilities start decreasing.
    weight = math.exp(-mean)
    result = [weight * x for x in vector]
    j = 0
    while True:
        j += 1
        weight *= mean / j
        ratio = mean / (j + 1)
        if ratio < 1 and weight / (1 - ratio) < 1e-20:
            return result
        vector = apply(rows, vector)
        result = [x + weight * y for x, y in zip(result, vector)]


def check(n, gamma):
    beta = math.atanh(gamma) / 2
    rho = math.tanh(beta)
    states = range(1 << n)
    sites = range(n)
    spins = [[1 - 2 * ((x >> i) & 1) for i in sites] for x in states]
    a = sum(1 << i for i in range(1, n, 2))
    opposite = (2**n - 1) ^ a
    point = [float(x == a) for x in states]

    # K resamples a uniformly chosen site from its conditional Gibbs law.
    # L = n(K-I). K acts on functions and its transpose acts on column laws.
    kernel = []
    transpose = [[] for _ in states]
    for x, spin in enumerate(spins):
        row = []
        for i in sites:
            field = spin[i - 1] + spin[(i + 1) % n]
            flip = 1 / (1 + math.exp(2 * beta * spin[i] * field))
            row.append((x ^ (1 << i), flip / n))
        row.append((x, 1 - math.fsum(p for _, p in row)))
        kernel.append(row)
        for y, p in row:
            transpose[y].append((x, p))

    pairs = [[sum(s[i] * s[(i + r) % n] for i in sites) for s in spins]
             for r in range(1, n)]
    weights = [math.exp(beta * e) for e in pairs[0]]
    total = math.fsum(weights)
    pi = [w / total for w in weights]
    centered = []
    for values in pairs:
        avg = dot(pi, values)
        centered.append([v - avg for v in values])

    err = 0.0

    def close(label, actual, expected):
        nonlocal err
        scaled = abs(actual - expected) / (1 + abs(expected))
        if not scaled <= 2e-10:
            raise AssertionError((label, n, gamma, actual, expected))
        err = max(err, scaled)

    plus = [m * math.pi / n for m in range(1, n, 2)]
    minus = [m * math.pi / n for m in range(2, n, 2)]
    eps = [1 - gamma * math.cos(k) for k in plus]
    variances = [n**2 * (1 - gamma**2) / e**2 for e in eps]
    modes = []
    for j, (k, e) in enumerate(zip(plus, eps)):
        sine = [math.sin(r * k) for r in range(1, n)]
        mode = [dot(sine, values) for values in zip(*centered)]
        modes.append(mode)
        close("alternating mode", mode[a], -n * (1 + gamma) * math.tan(k / 2) / e)
        for v, kv in zip(mode, apply(kernel, mode)):
            close("generator", n * (kv - v), -2 * e * v)
        weighted = [p * v for p, v in zip(pi, mode)]
        for i, other in enumerate(modes):
            close("Gram matrix", dot(weighted, other), variances[j] if i == j else 0)

    ratio = n * math.exp(2 * beta) * (1 + rho**n) / (1 - rho**n)
    h = [(1 - gamma) * (1 + math.cos(k)) / (2 * e) for k, e in zip(plus, eps)]
    for t in (0.0, 0.13, 1.0, 4.0):
        mu = evolve(transpose, point, n * t)
        later = evolve(transpose, mu, n * t)
        close("mass", math.fsum(mu), 1)

        def factor(k):
            return (math.exp(4 * beta - 4 * t * (1 - gamma * math.cos(k)))
                    * math.tan(k / 2)**2)

        d = [factor(k) for k in plus]
        even = math.prod(1 + v for v in d)
        odd = (ratio * math.exp(-2 * t * (1 + gamma))
               * math.prod(1 + factor(k) for k in minus))
        close("even return", (later[a] + later[opposite]) / (2 * pi[a]), even)
        close("odd return", (later[a] - later[opposite]) / (2 * pi[a]), odd)
        close("second moment", math.fsum(p*p/q for p, q in zip(mu, pi)), even + odd)
        for mode, var, target in zip(modes, variances, d):
            close("mode contribution", dot(mu, mode)**2 / var, target)
        x = [-v / 4 for v in evolve(kernel, centered[0], n * t)]
        close("stationary mean", dot(pi, x), 0)
        close("evolving mean", dot(mu, x), dot(h, d))
        close("stationary variance", dot(pi, [v*v for v in x]), dot([w*w for w in h], d))
    return err


if __name__ == "__main__":
    for size in (4, 6, 8, 10):
        errors = [check(size, gamma) for gamma in (0, 1/3, 0.34, 0.65, 0.9)]
        print(f"n={size}, maximum scaled error {max(errors):.3g}")
