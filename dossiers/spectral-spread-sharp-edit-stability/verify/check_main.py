"""Exact checks for PROOF_NOTE.md using only the Python 3 standard library."""

from fractions import Fraction as F
from itertools import combinations, product

P = ((1, 1, 0), (1, 0, 1), (0, 1, 0))


def check_row_forms():
    # Multiply both forms by M = 2/sqrt(3) to work over the rationals.
    weights = (F(2, 3), F(1, 3))
    trace = weights[0]
    gap_sq = trace**2 + 4*weights[0]*weights[1]
    assert gap_sq == F(4, 3)

    # M times the difference of the spectral projections is 2T - tr(T)I.
    # Compose with T to obtain M times the bilinear form underlying H.
    two = range(2)
    K = [[2*P[i][j] - (i == j)*trace/weights[i] for j in two] for i in two]
    H = [[sum(P[i][k]*weights[k]*K[k][j] for k in two)
          for j in two] for i in two]

    def form(matrix, u, v):
        return sum(u[i]*matrix[i][j]*v[j] for i, j in product(two, repeat=2))

    # Coordinates of U1, U2, U3 in the basis U1, U2.
    vectors = ((1, 0), (0, 1), (1, -1))
    expected = ((1, 2, -1), (2, -2, 4), (-1, 4, -5))
    for i, j in product(range(3), repeat=2):
        value = form(K, vectors[i], vectors[j])
        assert value == expected[i][j] and (value > 0) == P[i][j]
    # The two squares and their sum determine the mixed coefficient.
    for p, q in ((1, 0), (0, 1), (1, 1)):
        u = (q, p-q)
        assert form(H, u, u) == gap_sq*(p*p - p*q + q*q)
    print("Row response and all nine bilinear signs verified.")


def coefficients(values):
    """Interpolate f(0),...,f(d) in the Newton basis, returning power coefficients."""
    differences = list(values)
    result = [F(0)]*len(differences)
    basis = [F(1)]
    for k in range(len(result)):
        # Add Delta^k f(0) times binomial(h, k).
        for i, coefficient in enumerate(basis):
            result[i] += differences[0]*coefficient
        differences = [v-u for u, v in zip(differences, differences[1:])]
        # Multiply the current basis polynomial by (h-k)/(k+1).
        basis = [(a-k*b)/(k+1) for a, b in zip([0]+basis, basis+[0])]
    return result


def characteristic(x, y, z, r):
    # Direct determinant of rI - P diag(x,y,z).
    weights = (x, y, z)
    (a, b, c), (d, e, f), (g, h, i) = [
        [r*(j == k) - P[j][k]*weights[k] for k in range(3)]
        for j in range(3)
    ]
    return a*(e*i-f*h) - b*(d*i-f*g) + c*(d*h-e*g)


def scaled_terms(b, z):
    """Return Q/sqrt(3), C/sqrt(3) from (8) for rational arguments."""
    return F(1, 4)*(3*b*b + 10*z*z), -F(3, 2)*z*z*(3*b + 14*z)


def check_series():
    # Degree at most three in each variable, so this grid determines the polynomial.
    for x, y, z, r in product(range(4), repeat=4):
        assert characteristic(x, y, z, r) == r**3-x*r**2-y*(x+z)*r+x*y*z

    # Along b = slope*h, z = h each coefficient of h^k has degree <= k
    # in slope. Four distinct slopes determine all terms through order three.
    for slope in (-2, -1, 0, 1):
        residuals, derivatives, spread_errors = [], [], []
        # The degree in h after plugging a cubic into the determinant is <= 9.
        for h in map(F, range(10)):
            b, z = slope*h, h
            x, y = F(2, 3)-b-z, F(1, 3)+b
            assert characteristic(x, y, z, z) == -z*z+2*z**3
            shifted = coefficients(characteristic(x, y, z, z+j) for j in range(4))
            derivatives.append(shifted[1])
            m = z - F(9, 2)*z*z + F(9, 4)*z*z*(3*b + 16*z)
            residuals.append(characteristic(x, y, z, m))
            trace_sq = sum(P[i][j]*P[j][i]*u*v
                           for i, u in enumerate((x, y, z))
                           for j, v in enumerate((x, y, z)))
            spread_sq = 2*trace_sq - 2*m*m - (x-m)**2
            q, cubic = scaled_terms(b, z)
            spread_errors.append(spread_sq - 3*(F(2, 3)-q-cubic)**2)
        assert coefficients(derivatives)[:2] == [F(-2, 9), F(-slope-4, 3)]
        assert coefficients(residuals)[:4] == [0]*4
        assert coefficients(spread_errors)[:4] == [0]*4
    print("Characteristic polynomial, small root and spread series verified.")


def check_profile():
    # Solve the linearized stationarity equations for sqrt(3)*w'(0).
    linear = (F(2, 3), F(4, 3))
    q1, q2 = scaled_terms(1, 0)[0], scaled_terms(0, 1)[0]
    assert scaled_terms(1, 1)[0] == q1+q2
    slope = (linear[0]/(2*q1), linear[1]/(2*q2))
    assert slope == (F(4, 9), F(4, 15))
    speed = sum(a*b for a, b in zip(linear, slope))
    assert speed == F(88, 135)
    b, z = (u/speed for u in slope)
    assert (b, z) == (F(15, 22), F(9, 22))
    quadratic, cubic = scaled_terms(b, z)
    assert (q1*b, q2*z) == tuple(quadratic*u for u in linear)
    cubic -= 2*quadratic*(b*b - 2*b*z - z*z)
    assert quadratic == F(135, 176)
    assert cubic == F(-4131, 2662)
    print("Profile coefficients divided by sqrt(3):", quadratic, cubic)


def check_edits():
    count = 0
    for n in range(3, 241, 3):
        c = n//3
        radius = n//30
        for b in range(-radius, radius+1):
            for z in range(radius-abs(b)+1):
                x, y = 2*c-b-z, c+b
                overlap = max(v*v+2*(c-v-w)*w+w*w
                              for w in range(z+1)
                              for v in range(min(c-w, y)+1)
                              if c-v-w <= x)
                actual = y*y + 2*x*z + z*z + c*c - 2*overlap
                linear = 2*c*abs(b) + 4*c*z
                if b >= 0:
                    correction = b*b-2*b*z-z*z
                elif -b >= z:
                    correction = -b*b+2*b*z+z*z
                else:
                    correction = -3*b*b-2*b*z-z*z
                assert actual == linear + correction
                count += 1
    print("Exact distance checked on", count, "integer triples.")

    # Direct entry-by-entry checks, including diagonal and empty classes.
    for x, y, z in [(8, 4, 0), (7, 4, 1), (6, 5, 1), (8, 3, 1),
                    (7, 3, 2), (9, 2, 1), (0, 6, 0), (0, 0, 6)]:
        labels = [0]*x + [1]*y + [2]*z
        indices = range(len(labels))
        for S in combinations(indices, len(labels)//3):
            cost = sum(abs(P[labels[i]][labels[j]] - (1 - (i in S and j in S)))
                       for i in indices for j in indices)
            u, v, w = [sum(labels[i] == k for i in S) for k in range(3)]
            assert cost == y*y+2*x*z+z*z+len(S)**2-2*(v*v+2*u*w+w*w)
    print("Entrywise subset checks passed.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O so that verification assertions are enabled.")
    check_row_forms()
    check_series()
    check_profile()
    check_edits()
