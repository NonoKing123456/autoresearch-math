"""Independent sanity checks for PROOF_NOTE.md. Only the standard library is used."""

from itertools import permutations, product
from math import exp, log, prod


def margins(n, eta):
    """Use D=2**n with 3 dividing n, so the floor in m is exact."""
    D, m = 1 << n, 1 << (2 * n // 3)
    L, c = n * log(2), log(16)
    k = m * (D // (n * m))
    d = (m - 1) * ((D - k) // (m - 1))
    N = k + d
    assert D - m < N <= D and d > k > 0
    gamma = 1 - 1 / L**2
    lx = log(gamma) + (log(d) - log(4 * k) - log(N)) / 2
    ly = lx + log(k) - log(d)
    assert log(k) + lx < log(m - 1)
    assert gamma**2 / 2 + 4 * exp(2 * lx) < 0.5
    center = c / L + c * (log(L) + 1 - log(c)) / L**2
    a = center + eta / L**2
    # Evaluate the powered layer difference directly in logarithms.
    layer = exp(log(k) + (2 - a) * lx) - exp(log(d) + (2 - a) * ly)
    a = center - eta / L**2
    llambda = log(8) + (log(c) - L - log(L)) / 2
    b = (1 - a) * exp(a * (log(a) - llambda) / (1 - a))
    offset = 16 * c / (L * (b + exp(-a * llambda)))
    # The affine bound in s=h-1 is closest to the diagonal at this h.
    slope = b + exp(llambda)
    h = (slope / (2 - a)) ** (1 / (1 - a))
    gap = h ** (2 - a) - slope * h + b - offset
    return L * gap, L * (layer - 1)


def determinant(matrix):
    result = 0
    for perm in permutations(range(len(matrix))):
        inversions = sum(x > y for i, x in enumerate(perm) for y in perm[i + 1:])
        result += (-1)**inversions * prod(matrix[i][j] for i, j in enumerate(perm))
    return result


def check_cycle_expansion():
    """Exact integer test of (10) with a 2-cycle, a triangle and free edges."""
    edges = [(0, 1, 2), (0, 1, 3), (2, 3, 1), (3, 4, 2), (4, 2, 3),
             (0, 1, 1), (1, 2, 3), (4, 0, 2), (2, 3, 2)]
    cycles = [({0, 1}, [0, 1]), ({2, 3, 4}, [2, 3, 4])]
    vertices = set(range(5))
    # Weights are scaled by 16, so t=16 represents t=1.
    S = max(sum(w*w for i, j, w in edges if v in (i, j)) for v in vertices)
    assert 2 * S + 4 * 3**2 < 16**2 / 2
    for sign2, sign3 in product((-1, 1), repeat=2):
        fixed = (1, sign2, sign3, 1, 1)
        for t in (16, 17, 24):
            def recurrence(X):
                if not X:
                    return 1
                v = min(X)
                previous = recurrence(X - {v})
                value = t * previous
                for i, j, w in edges:
                    if v in (i, j) and {i, j} <= X:
                        value -= w*w * recurrence(X - {i, j})
                for C, indices in cycles:
                    if v in C and C <= X:
                        weight = prod(fixed[j] * edges[j][2] for j in indices)
                        value += 2 * (-1)**(len(C)-1) * weight * recurrence(X - C)
                assert 2 * value > 16 * previous
                return value

            total = 0
            for free in product((-1, 1), repeat=len(edges)-len(fixed)):
                matrix = [[t * (i == j) for j in range(5)] for i in range(5)]
                for (i, j, w), sign in zip(edges, fixed + free):
                    matrix[i][j] += w * sign
                    matrix[j][i] += w * sign
                total += determinant(matrix)
            assert total == (1 << (len(edges)-len(fixed))) * recurrence(vertices)


def check_concentrated_edges():
    """Check (4) including the diagonal subtraction on a logarithmic grid."""
    for p, alpha in product((1.85, 1.99, 2.0), (1.00001, 1.001, 1.01)):
        delta = 2 * log(alpha) / log(1.25)
        q = p - 2 * delta
        for beta, cap in [(1, 1), (alpha, 0.8)]:
            for h in (1.1, 2, 100, 1e15, 1e100):
                for fraction in (1e-8, 0.2, 0.99999, 1):
                    z = fraction * (h - 1)
                    w = beta * (z * (1 + z))**0.5
                    hj = max(1 + z, (w / cap)**2 / h)
                    for lam in (0.001, 0.49):
                        lhs = (w**p - lam*w) * (h/hj)**delta
                        rhs = h**(2*delta) * (1 - lam*h**(1-p)) * (z*(1+z))**(q/2)
                        assert lhs <= rhs * (1 + 1e-12)


if __name__ == "__main__":
    check_cycle_expansion()
    check_concentrated_edges()
    print("Signed determinant and concentrated edge checks passed.")
    for eta in (0.5, 1.0, 2.0):
        print(f"eta={eta}, target scaled margins = {2*eta}, {eta/2}")
        for n in (600, 6000, 60000):
            row, layer = margins(n, eta)
            print(f"log2 D={n:5d}   row={row:.6f}  layer={layer:.6f}")
        assert abs(row - 2*eta) < 0.03 and abs(layer - eta/2) < 0.03
