"""Cold audit. Recover exact obstruction coefficients by scalar evaluation and interpolation."""
from fractions import Fraction as Q
from itertools import combinations
from math import comb, prod


def interpolate(values):
    """Power coefficients from values at 0,1,... using Newton forward differences."""
    remaining = list(values)
    result = [Q(0)] * len(remaining)
    basis = [Q(1)]
    while remaining:
        for i, coefficient in enumerate(basis):
            result[i] += remaining[0] * coefficient
        remaining = [b - a for a, b in zip(remaining, remaining[1:])]
        degree = len(basis) - 1
        # binom(x,d+1) = binom(x,d) * (x-d)/(d+1)
        basis = [(a - degree*b)/(degree+1)
                 for a, b in zip([Q(0)] + basis, basis + [Q(0)])]
    return result


def resultant(f, g):
    """Sylvester determinant over Q. Input uses descending, fixed-degree vectors."""
    m, n = len(f)-1, len(g)-1
    rows = []
    for coefficients, count in ((f, n), (g, m)):
        for i in range(count):
            rows.append(list(map(Q, [0]*i + coefficients + [0]*(count-1-i))))
    sign = 1
    size = m+n
    for j in range(size):
        pivot = next((i for i in range(j, size) if rows[i][j]), None)
        if pivot is None:
            return Q(0)
        if pivot != j:
            rows[j], rows[pivot] = rows[pivot], rows[j]
            sign = -sign
        for i in range(j+1, size):
            if rows[i][j]:
                ratio = rows[i][j]/rows[j][j]
                for k in range(j+1, size):
                    rows[i][k] -= ratio*rows[j][k]
                rows[i][j] = 0
    return sign*prod(rows[i][i] for i in range(size))


def spectra():
    """Feasible ordered spectra, including h=0, collapsed gaps and tiny positive h."""
    small = Q(1, 10**30)
    for r in (Q(1, 2), Q(3, 4), 1-small, Q(1)):
        for s in (Q(0), r/3, r-small, r):
            for scale in (-1, -1+small, Q(-1, 3), 0, Q(1, 3), 1-small, 1):
                v = scale*(r-s)/2
                roots = (v+r, -v+s, -v-s, v-r)
                assert list(roots) == sorted(roots, reverse=True)
                h = 2+sum(prod(pair) for pair in combinations(roots, 2))
                c = -sum(prod(triple) for triple in combinations(roots, 3))
                d = prod(roots)+h-1
                assert h >= 2*(1-r*r)+(r-s)*r/2
                assert abs(v) <= 2*h and h+6*v*v <= 2
                assert abs(c) <= 36*h*h
                value = 4*v**3+2*h*v+c
                assert c*value <= 0 and value == 4*(1-r*r)*v
                loss = 2*(1-r)
                # The slope 2h controls displacement even at very small h.
                assert abs(value) <= 16*h*loss
                assert abs(d-3*v**4-(h-4)*v*v) <= 10*loss
                if h == 0:
                    assert v == c == d == 0
    print("Centering inequalities passed at repeated eigenvalues and near h=0.")


def height_resultant(L, t, b, e, z, height):
    cubic = [2, Q(3, 2)*t*z, 1+b*z*z, -e*z**3]
    height_equation = [3*L, 2*L*t*z, L-4+L*b*z*z, -2*t*z, -height]
    return resultant(cubic, height_equation)


def fourier():
    # Test the unrestricted sixth and eighth coefficients before tuning.
    for L, t, b, e in ((0, 3, 2, -1), (2, -2, 1, 3), (Q(1, 3), 0, -4, 2)):
        sixth = 2*t*b*e+(L-4)*e**2
        eighth = -2*t*b*b*e+3*t*t*e*e+(8-L)*b*e*e
        def residual(z):
            height = -2*t*e*z**4+sixth*z**6+eighth*z**8
            return height_resultant(L, t, b, e, z, height)
        # Each term in the determinant has four cubic rows and three quartic rows.
        coefficients = interpolate([residual(z) for z in range(4*3+3*8+1)])
        assert not any(coefficients[:9])

    # Clear the forced denominator by setting t=L-4. The determinant has
    # L-degree <= 4*2+3*3=17, so 18 distinct evaluations prove the identity.
    for L in range(18):
        t = L-4
        b = -Q(3, 4)*t**2
        e = Q(3, 2)*t**2
        base = interpolate([height_resultant(L, t, b, e, 0, y) for y in range(4)])
        slope = base[1]
        assert base[0] == 0 and slope == -(L+8)**2
        coefficients = interpolate([
            height_resultant(L, t, b, e, z, -2*t*e*z**4) for z in range(4*3+3*4+1)
        ])
        assert not any(coefficients[:10])
        predicted = Q(27, 16)*(L+20)*t**7
        assert coefficients[10] == -slope*predicted
    print("Scalar determinant interpolation confirmed the forced tenth coefficient for all L.")


def quartic(L, x):
    # Power coefficients in y, ascending.
    return [1-L+3*x*x*Q(1, 4)+2*x**4, x-2*L*x**3,
            L-2-3*x*x*Q(1, 4), -x, 1]


def shifted(f, shift):
    return [sum(f[j]*comb(j, k)*shift**(j-k) for j in range(k, len(f)))
            for k in range(len(f))]


def at_sharp_L(values):
    """Evaluate the interpolant at 2-sqrt(10)/2, reducing modulo L^2-4L+3/2."""
    constant = linear = Q(0)
    for coefficient in reversed(interpolate(values)):
        constant, linear = coefficient-Q(3, 2)*linear, constant+4*linear
    return constant, linear


def sharp_family():
    # For rational L recover the width equation directly from the original roots.
    # Each determinant term has degree <=32 in x, <=8 in L, and <=16 in w.
    residuals, slopes = [], []
    for L in range(10):
        def difference(x, w):
            f = quartic(L, x)
            return resultant(f[::-1], shifted(f, 2+w)[::-1])
        residuals.append(interpolate([difference(x, 0) for x in range(33)]))
        slopes.append(interpolate([difference(0, w) for w in range(17)])[1])
    for degree in range(10):
        assert at_sharp_L([row[degree] for row in residuals]) == (0, 0)
    # K*=(163-40L)/6 at the chosen quadratic irrational. The simple root
    # at w=0 moves by minus the residual divided by its w derivative.
    assert at_sharp_L(slopes) != (0, 0)
    assert at_sharp_L([6*L*row[10]-(163-40*L)*slopes[L]
                       for L, row in enumerate(residuals)]) == (0, 0)

    # Directly substitute +/-1+x^3, without computing the auxiliary midpoint.
    for endpoint in (-1, 1):
        for L in (0, 1):  # The quartic is affine in L.
            values = [shifted(quartic(L, x), endpoint+x**3)[0] for x in range(13)]
            assert not any(interpolate(values)[:5])

    # Enclose L between rationals, then bound the x-dependent terms over the
    # whole interval. A sign change in each strip isolates all four roots.
    low, high, radius = Q(418, 1000), Q(420, 1000), Q(1, 1000)
    assert (2-high)**2 < Q(5, 2) < (2-low)**2
    strips = [(-1005, -995), (-770, -750), (750, 770), (995, 1005)]
    for ends in strips:
        signs = []
        for y in (Q(end, 1000) for end in ends):
            values = [(y*y-1)*(y*y+L-1) for L in (low, high)]
            error = (abs(y*y-1)*(radius*abs(y)+3*radius**2/4)
                     + 2*high*radius**3*abs(y)+2*radius**4)
            assert min(values) > error or max(values) < -error
            signs.append(values[0] > 0)
        assert signs[0] != signs[1]
    assert all(strips[i+1][0]-strips[i][1] > 200 for i in (0, 2))
    print("Width loss and cubic midpoint confirmed directly from the quartic.")
    print("Both extreme gaps exceed 1/5 over the entire interval |x| <= 1/1000.")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable assertions.")
    spectra()
    fourier()
    sharp_family()
