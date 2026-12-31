"""Exact checks for PROOF_NOTE.md using only the Python standard library."""
from fractions import Fraction
from itertools import combinations, product
from math import ceil

P = ((1, 1, 0), (1, 0, 1), (0, 1, 0))


def quadratic_product(left, right):
    """Multiply a + b sqrt(3) and c + d sqrt(3)."""
    a, b = left
    c, d = right
    return a*c + 3*b*d, a*d + b*c


def check_row_comparison():
    # Check the X and Y eigenvalue equations and the normalization.
    # Conjugation takes alpha to -beta and f_i*f_j to g_i*g_j.
    three_alpha = (1, 1)
    ratios = [(1, 0), (-1, 1), (2, -1)]  # f_i/f_X on X,Y,Z
    a, b = ratios[1]
    assert (2+a, b) == three_alpha
    assert quadratic_product(three_alpha, ratios[1]) == (2, 0)
    four_fx2 = (3, 1)
    c, d = quadratic_product(ratios[1], ratios[1])
    assert quadratic_product(four_fx2, (2+c, d)) == (12, 0)
    scores = ((1, 2, -1), (2, -2, 4), (-1, 4, -5))
    for i, j in product(range(3), repeat=2):
        pair = quadratic_product(ratios[i], ratios[j])
        four_ff = quadratic_product(four_fx2, pair)
        # Subtracting the conjugate doubles the sqrt(3) coefficient.
        assert four_ff[1] == scores[i][j]
        if i and j:
            # The Y,Z energy matrix is K times [[1,-1/2],[-1/2,1]].
            twelve_alpha_ff = quadratic_product(three_alpha, four_ff)
            assert twelve_alpha_ff[1] == (4 if i == j else -2)

    # Substitute m = theta*t. After clearing the norm, the two expressions
    # have degrees <= (2,4,4,1,1) in (eps,h,t,loop,theta). A grid with one
    # more point on each axis proves equality by repeated interpolation.
    grid = (range(3), range(-2, 3), range(-2, 3), range(2), (-1, 1))
    for eps, h, t, loop, theta in product(*grid):
        m = theta*t
        norm2 = 1 + eps*(t**2-h**2)
        numerator = (theta + 2*eps*(t*m-theta*h**2)
                     + eps**2*(loop*h**2+t**2))
        slope = Fraction(m**2, theta) - theta*h**2
        remainder = loop*h**2 + t**2 - slope*(t**2-h**2)
        assert numerator == norm2*(theta+eps*slope) + eps**2*remainder
    print("Split scores, row energy and exact row-replacement remainder passed.")


def charpoly(matrix):
    """Integer characteristic coefficients in descending order by Newton sums."""
    n = len(matrix)
    power = matrix
    columns = list(zip(*matrix))
    traces = [n]
    coeff = [1]
    for k in range(1, n+1):
        traces.append(sum(power[i][i] for i in range(n)))
        num = -sum(coeff[k-j]*traces[j] for j in range(1, k+1))
        term, remainder = divmod(num, k)
        assert remainder == 0
        coeff.append(term)
        if k < n:
            power = [[sum(a*b for a, b in zip(row, col)) for col in columns]
                     for row in power]
    return coeff


def check_quotient():
    # Work before dividing both matrices by n. Test multiplicities even when
    # an empty part adds a zero to the quotient or a block has repeated rows.
    cases = 0
    for n in (3, 6, 9):
        for y in range(n+1):
            for z in range(n-y+1):
                x = n-y-z
                labels = [0]*x + [1]*y + [2]*z
                A = [[P[i][j] for j in labels] for i in labels]
                # DPD and PD^2 have identical characteristic polynomials
                # by det(I-UV) = det(I-VU), even with zero counts.
                quotient = [[a*w for a, w in zip(row, (x, y, z))] for row in P]
                coeff = charpoly(quotient)
                assert coeff == [1, -x, -y*(n-y), x*y*z]
                assert charpoly(A) == coeff + [0]*(n-3), (n, x, y, z)
                if (x, y, z) == (2, 1, 0):
                    assert all(row[0] == row[1] for row in A)
                cases += 1
    print("Full characteristic polynomials agree with padded quotients for", cases, "triples.")


def check_rounding():
    def T(y, z):
        return y*y + 2*(1-y-z)*z + z*z

    # Central differences are exact on quadratics. Each identity is affine.
    for y, z in product(range(2), repeat=2):
        assert T(y+1, z) - T(y-1, z) == 4*(y-z)
        assert T(y, z+1) - T(y, z-1) == 4*(1-y-z)
    # Include the boundaries y=1/3 and z=0 and grids not dividing n.
    k = Fraction(1, 3)
    cases = 0
    for den in (60, 101, 240):
        for i in range(den//12+1):
            for j in range(den//12+1):
                y, z = k + Fraction(i, den), Fraction(j, den)
                r = T(y, z) - k*k
                for n in (12, 21, 60, 303, 3000):
                    Y, Z = ceil(n*y), ceil(n*z)
                    X = n-Y-Z
                    assert X > 0 and Y >= n//3 > Z
                    distance = Fraction(Y*Y + 2*X*Z + Z*Z, n*n) - k*k
                    assert 0 <= distance-r < Fraction(4, n), (y, z, n)
                    cases += 1
    print("Upward rounding preserves feasibility for", cases, "exact rational cases.")


def cubic_terms(poly, degree):
    """Coefficients of t^0 through t^3 by exact Newton interpolation."""
    values = [poly(Fraction(i)) for i in range(degree+1)]
    result = [0]*4
    basis = [Fraction(1), 0, 0, 0]
    for k in range(degree+1):
        # Add the kth forward difference at 0 times binomial(t,k).
        result = [r + values[0]*b for r, b in zip(result, basis)]
        values = [b-a for a, b in zip(values, values[1:])]
        # Multiply the basis by (t-k)/(k+1), dropping powers above 3.
        basis = [Fraction(a-k*b, k+1) for a, b in zip([0]+basis, basis)]
    return result


def check_spectrum():
    # Each characteristic coefficient is polynomial of degree at most 3
    # in each of y,z. Check the full identity on a determining grid.
    for y, z in product(range(4), repeat=2):
        x = 1-y-z
        matrix = [[a*w for a, w in zip(row, (x, y, z))] for row in P]
        assert charpoly(matrix) == [1, -x, -y*(1-y), x*y*z]

    def expansion(b, z):
        return 3*b**2 + 10*z**2 - 18*b*z**2 - 84*z**3

    def residuals(b, z):
        y = Fraction(1, 3) + b
        x = 1-y-z
        m = z - 9*z**2/2 + 27*b*z**2/4 + 36*z**3
        p = m**3 - x*m**2 - y*(1-y)*m + x*y*z
        gap2 = x**2 + 4*y*(1-y) + 2*x*m - 3*m**2
        predicted = 3*(Fraction(2, 3)-expansion(b, z)/4)**2
        return p, gap2-predicted

    # For b=h*t, z=t the coefficient of t^j has degree at most j in h.
    # Four slopes therefore test every bivariate term of degree <= 3.
    for h in range(4):
        assert cubic_terms(lambda t: residuals(h*t, t)[0], 9) == [0]*4
        assert cubic_terms(lambda t: residuals(h*t, t)[1], 6) == [0]*4

    L = Fraction(22, 3)
    assert 165/(4*L**2) == Fraction(135, 176)
    for sign, value in [(1, -2448), (-1, 612)]:
        h = 5*sign
        d2 = h*h-6*h-9 if sign > 0 else -3*h*h-6*h-9+2*2**2

        def branch(t):
            scale = t - d2/L*t**2
            return expansion(h*scale, 3*scale)

        assert cubic_terms(branch, 6) == [0, 0, 165, value]
    print("Characteristic polynomial, cubic expansion and branch coefficients passed.")


def check_distance():
    count = 0
    for k in range(1, 6):
        n = 3*k
        for y in range((3*k+3)//4, n+1):
            for z in range(n-y+1):
                if y < k and 4*z > k:
                    continue
                x = n-y-z
                total = y*y + 2*x*z + z*z
                a = max(k-y, 0)
                inside = min(y, k)**2 + a*a - max(a-z, 0)**2
                predicted = total + k*k - 2*inside
                labels = [0]*x + [1]*y + [2]*z
                actual = min(total + k*k - 2*sum(
                    1-P[labels[i]][labels[j]] for i in S for j in S)
                    for S in combinations(range(n), k))
                assert predicted == actual, (x, y, z, predicted, actual)
                count += 1
    # Outside the local range y < k can favor an entirely different subset.
    # Retain this regression case to guard against globalizing the formula.
    k, x, y, z = 4, 7, 3, 2
    assert 2*k*z-z*z > y*y+(k-y)**2
    print("Direct subset enumeration passed for", count, "block triples.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so that verification assertions are active.")
    check_row_comparison()
    check_quotient()
    check_rounding()
    check_spectrum()
    check_distance()

