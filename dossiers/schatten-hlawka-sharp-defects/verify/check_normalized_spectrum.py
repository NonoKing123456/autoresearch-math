"""Check (1.4) by high-precision differences in the original matrix entries."""

from itertools import combinations
from pathlib import Path
import sys

from mpmath import mp

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from round_5.attack.attack_check import gram_norm, template


def spectrum(p):
    rows = 3
    size = 4 * rows
    dim = 3 * size
    step = mp.mpf("1e-78")

    def norm(x):
        return gram_norm(x.H * x, p)

    def objective(sigma, mass):
        x = template(p, sigma, mass)
        total = sum(norm(y) for y in x)
        loss = total - norm(sum(x, mp.zeros(2)))
        deficit = 2 * total - sum(norm(a + b) for a, b in combinations(x, 2))
        return p * deficit / (3 * loss)

    sigma, mass = mp.findroot(
        lambda s, m: (mp.diff(objective, (s, m), (1, 0)),
                      mp.diff(objective, (s, m), (0, 1))),
        (1, mp.mpf("1.5")), tol=mp.mpf("1e-122"))
    x = []
    for matrix in template(p, sigma, mass):
        y = mp.zeros(rows, 2)
        y[:2, :] = matrix / (3 * norm(matrix))
        x.append(y)
    loss = 1 - norm(sum(x, mp.zeros(rows, 2)))
    ratio = 3 * objective(sigma, mass) / p
    basis = []
    for axis in (1, 1j):
        for i in range(rows):
            for j in range(2):
                entry = mp.zeros(rows, 2)
                entry[i, j] = step * axis
                basis.append(entry)

    # At a stationary point Hess J = p/(3L) Hess(D - (D/L)_* L).
    # Assemble the seven norm Hessians without using frame coordinates.
    hess = mp.zeros(dim)
    normal = mp.zeros(dim, 1)
    stationary = mp.zeros(dim, 1)
    for count, coeff in enumerate((0, 2 - ratio, -1, ratio)):
        if not count:
            continue
        for indices in combinations(range(3), count):
            total = sum((x[i] for i in indices), mp.zeros(rows, 2))
            grad = [(norm(total + a) - norm(total - a)) / (2 * step) for a in basis]
            local = mp.zeros(size)
            for i, a in enumerate(basis):
                for j, b in enumerate(basis[:i+1]):
                    val = (norm(total + a + b) - norm(total - a + b)
                           - norm(total + a - b) + norm(total - a - b))
                    local[i, j] = local[j, i] = val / (4 * step**2)
            for first in indices:
                sl = slice(size * first, size * (first + 1))
                if count == 1:
                    normal[sl, :] = mp.matrix(grad)
                stationary[sl, :] = stationary[sl, :] + coeff * mp.matrix(grad)
                for second in indices:
                    sr = slice(size * second, size * (second + 1))
                    hess[sl, sr] = hess[sl, sr] + coeff * local
    assert mp.norm(stationary) * p / (3 * loss) < mp.mpf("1e-40")
    # Compress to the normalization tangent, retaining a zero on the normal.
    proj = mp.eye(dim) - normal * normal.T / mp.norm(normal)**2
    compressed = (proj * hess * proj) * (p / (3 * loss * mp.log(p)))
    values = list(mp.eigsy(compressed, eigvals_only=True))
    assert max(map(abs, values[:size])) < mp.mpf("1e-22")
    # Multiplicities are 2, 2*(rows-2), 2 and 6*rows.
    low = values[size:size + 2 * rows]
    assert len(values) - size - len(low) == 6 * rows
    high = values[size + len(low)]
    assert high > max(low) > min(low) > 0
    print("p =", p, "normalized low spectrum", [mp.nstr(v, 10) for v in low],
          "next", mp.nstr(high, 8))
    return [abs(v-k) for v, k in zip(low, (3, 3, 6, 6, 12, 12), strict=True)], high


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions for this diagnostic")
    mp.dps = 240
    first, high1 = spectrum(mp.mpf("1e9") + mp.mpf(".5"))
    second, high2 = spectrum(mp.mpf("1e24") + mp.mpf(".25"))
    assert all(v < u for u, v in zip(first, second))
    assert max(second) < 1 and high2 > 10**8 * high1
