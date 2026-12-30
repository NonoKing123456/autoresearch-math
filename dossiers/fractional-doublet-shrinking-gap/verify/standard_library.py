"""Small symmetric spectral problems and Gauss-Jacobi rules without packages."""
from math import copysign, gamma, pi, sqrt


def _ordered(diagonal, off, indices):
    """Zero-based eigenvalues of a symmetric tridiagonal by Sturm counts."""
    radius = max(map(abs, diagonal)) + 2 * max(map(abs, off), default=0) + 1
    squares = [v*v for v in off]
    answer = []
    for index in indices:
        lo, hi = -radius, radius
        for _ in range(80):
            x = (lo + hi) / 2
            if x == lo or x == hi:
                break
            pivot = diagonal[0] - x
            count = int(pivot <= 0)
            for j, square in enumerate(squares, 1):
                pivot = diagonal[j] - x - square / (pivot or -1e-250)
                count += pivot <= 0
            if count > index:
                hi = x
            else:
                lo = x
        answer.append((lo + hi) / 2)
    return answer


def eigenvalues(matrix, indices):
    """Householder reduction of a real symmetric matrix, then bisection."""
    a = [list(row) for row in matrix]
    n = len(a)
    off = []
    for i in range(1, n):
        v = a[i-1][i:]
        length = sqrt(sum(t*t for t in v))
        edge = -copysign(length, v[0])
        off.append(edge)
        if length == 0:
            continue
        v[0] -= edge
        scale = sqrt(-edge * v[0])
        v = [t / scale for t in v]  # reflection I - v v^T
        w = [sum(t*u for t, u in zip(row[i:], v)) for row in a[i:]]
        half = sum(t*u for t, u in zip(w, v)) / 2
        w = [t - half*u for t, u in zip(w, v)]
        for j, row in enumerate(a[i:]):
            for k in range(j+1):
                row[i+k] -= v[j]*w[k] + w[j]*v[k]
                a[i+k][i+j] = row[i+k]
    return _ordered([a[j][j] for j in range(n)], off, indices)


def polynomials(x, s, count):
    """Orthonormal for (1-x^2)^s on (-1,1)."""
    mass = sqrt(pi) * gamma(1+s) / gamma(1.5+s)
    values = [1 / sqrt(mass)]
    previous = 0.0
    for k in range(1, count):
        coeff = sqrt(k*(k+2*s) / ((2*k+2*s)**2-1))
        values.append((x*values[-1] - previous) / coeff)
        previous = coeff * values[-2]
    return values


def quadrature(s, count):
    """Nodes from the recurrence matrix and weights from the reproducing kernel."""
    off = [sqrt(k*(k+2*s) / ((2*k+2*s)**2-1)) for k in range(1, count)]
    for x in _ordered([0.0]*count, off, range(count)):
        yield x, 1 / sum(v*v for v in polynomials(x, s, count))
