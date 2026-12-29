from fractions import Fraction
from itertools import combinations, product
from math import comb

from sympy import Poly, cancel, diff, expand, series, sqrt, symbols


def require(condition, label):
    if not condition:
        print("FAIL", label, flush=True)
        raise SystemExit(1)


def identity(actual, expected, label):
    difference = expand(actual - expected)
    require(difference == 0, (label, difference))


def root_arithmetic():
    q, n, h, d, e = symbols("q n h d e")
    v = 1 + n * (q - 1) + n * (n - 1) * (q - 1) ** 2 / 2
    # At level h the coordinate substitutions have h eigenvalues -1
    # and n-h eigenvalues q-1. Count unordered pairs by type.
    sphere = (1 + (n - h) * (q - 1) - h
              + (n - h) * (n - h - 1) * (q - 1) ** 2 / 2
              - h * (n - h) * (q - 1) + h * (h - 1) / 2)
    sum_num = 2 * (q - 1) * (n - 2) + 3 * q
    identity(2 * sphere, 2 * v - q * sum_num * h + q ** 2 * h ** 2, "sphere eigenvalue")
    identity(sum_num ** 2 - 8 * v, q ** 2 + 4 * (q - 1) * (n - 2), "discriminant")
    identity(2 * sum_num - 6 * q, 4 * (q - 1) * (n - 2), "sum and discriminant")
    root_sum = 3 + q * (d * d - 1) / 2
    lo = (root_sum - d) / 2
    hi = (root_sum + d) / 2
    identity(lo.subs(q, 6), d * (3 * d - 1) / 2, "q=6 lower root")
    identity(hi.subs(q, 6), d * (3 * d + 1) / 2, "q=6 upper root")
    identity(4 * lo - 8 * d - 2 * d * (3 * d - 5), (q - 6) * (d * d - 1), "root ratio")
    require(lo.subs({q: 22, d: 8}) == 344 and 344 == 8 * 43, "exception q=22")
    for t, min_d, expected in [(1, 9, [19]), (2, 9, []), (3, 9, []), (4, 9, []),
                                (2, 2, [8]), (4, 2, [])]:
        found = [k for k in range(min_d, abs(25 - t * t) + 1) if (25 - t * t) % (5 + t * k) == 0]
        require(found == expected, ("gap divides root cases", t, min_d, found))
    z = symbols("z")
    # Strict inequalities for d>=5 follow from positive coefficients in z=d-5.
    for expr in (d * d - 1 - 2 * d,
                 (d + 1) ** 4 - ((d * d + 3) * (d * d - 1) + 24 + 8 * d),
                 385 * (d * d - 5) + 6 - 2 * d):
        coefficients = Poly(expr.subs(d, z + 5), z).all_coeffs()
        require(all(c > 0 for c in coefficients), ("positive expansion at d=5", coefficients))
    odd_root = (q * (e * e - 1) + 6 - 2 * e) / 4
    half_root = (q * (e * e - 1) + 6 + 2 * e) / 8
    identity(2 * half_root - odd_root, e, "signed gap")
    identity(4 * (odd_root - 1), (e - 1) * (q * (e + 1) - 2), "odd-root order modulus")
    identity(8 * (half_root - 1), (e - 1) * (q * (e + 1) + 2), "half-root order modulus")
    print("Root arithmetic: Lloyd eigenvalue, discriminant, signed roots, exceptional residues and order factors agree.")


def logarithm_algebra():
    p, t, u, two, a, b, c, alpha, beta, gamma = symbols("p t u two a b c alpha beta gamma")
    log_ratio = two + b * t - a * p
    log_w = alpha * p + beta * t + (gamma + 2 * c) * u
    identity(a * (3 * two + b * t - log_w) - alpha * log_ratio,
             (3 * a - alpha) * two + (b * (a - alpha) - a * beta) * t - a * (gamma + 2 * c) * u,
             "omit P")
    identity(b * (2 * two + a * p - log_w) + beta * log_ratio,
             (2 * b + beta) * two + (a * (b - beta) - b * alpha) * p - b * (gamma + 2 * c) * u,
             "omit T")
    require(243 * 30 ** 6 < 2 ** 38, "Matveev constant majorant")
    require(Fraction(1, 5) + Fraction(16, 5 * 385) < Fraction(1, 2), "root-to-log bound")
    require(Fraction(5, 2) ** 8 > 384 and 1 + Fraction(3, 4) + Fraction(9, 32) > 2,
            "logarithmic tightening thresholds")
    l, k = symbols("l k")
    margin = Poly((32 * k * l - (7 + 2 * l + k * (12 + 4 * l))).subs({k: k + 1, l: l + 1}), k, l)
    require(all(c > 0 for c in margin.coeffs()) and margin.nth(0, 0) > 0, "initial cutoff margin")
    print("Logarithmic elimination: coefficient vectors, constant majorant and cutoff margins agree.")


def length_algebra():
    x, k, m, p, t, u = symbols("x k m p t u")
    # Solve the quadratic for the branch finite at x=0 and extract its series.
    delta = series(2 * (1 - 3 * x - sqrt(1 - 6 * x + x ** 2)) / x ** 2, x, 0, 4).removeO()
    identity(delta, 8 + 24 * x + 88 * x ** 2 + 360 * x ** 3, "length numerator series")
    quotient = series(delta / (x - 1), x, 0, 4).removeO()
    identity(quotient, -8 - 32 * x - 120 * x ** 2 - 480 * x ** 3, "length quotient series")
    e_series = 3 + x * delta / 2
    identity(Poly(e_series, x).nth(3), 44, "fifth-power congruence coefficient")
    at_gap = series(1 / (1 - x), x, 0, 4).removeO()
    poly = Poly((k - quotient) * (k - at_gap), x)
    expected = [(k + 8) * (k - 1), 31 * k - 40, 119 * k - 160, 479 * k - 640]
    for order, coef in enumerate(expected):
        identity(poly.nth(order), coef, ("combined congruence", order))
    require([(160 - 119 * base, 640 - 479 * base) for base in (-8, 1)] == [(1112, 4472), (41, 161)],
            "combined congruence residues")
    for residue, base, linear in [(41, 1, 1071 * (m - 119)), (1112, -8, -1071 * (m + 3808))]:
        form = 119 ** 2 * (expected[0] + x * expected[1] - residue * x ** 2)
        form = Poly(form.subs(k, base + m * x / 119), x)
        identity(form.nth(0), 0, ("exception constant", residue))
        identity(form.nth(1), linear, ("exception linear", residue))
    identity((expected[0] + x * expected[1]).subs(k, x + 1), 32 * x ** 2, "special k=q+1")
    identity(Poly((p ** 2 - u) ** 2 * u + 9 * m ** 2 + 33 * p * m * (p ** 2 - u), p).rem(Poly(p ** 2, p)).as_expr(),
             u ** 3 + 9 * m ** 2 - 33 * p * m * u, "fourth-order elimination")
    identity(1 + (p * t - 1) * (1 + p * t + t * t * u), t * t * (p * p + (p * t - 1) * u),
             "gap-valuation identity")
    checks = [
        385 > Fraction(160, 9) ** 2,
        Fraction(1, 4) * (1 + Fraction(3, 25)) < Fraction(3, 5) ** 2,
        Fraction(16, 5) ** 2 < 385 * Fraction(1, 5) ** 2,
        Fraction(9, 2560) * (1 - Fraction(1, 385)) > Fraction(1, 300),
        Fraction(35, 32) * (1 - Fraction(1, 385)) > 1,
        Fraction(1113, 31) < 36,
        119 * (36 + Fraction(8, 385)) < 4300,
        1071 * (4300 + 3808) < 10 ** 7 < 2 ** 32,
        1112 < 2 ** 15,
        Fraction(16, 256) == Fraction(1, 16),
        2 ** 40 > 40 * 100 ** 2,
        119 * 128 - Fraction(160, 2 ** 32) > 4472,
        Fraction(14400, 1 - Fraction(1, 2 ** 32)) < 14401,
        Fraction(14401, 1024 ** 4) + Fraction(9 * 14401, 1024 * 2 ** 16) < 1,
        Fraction(33 * 14401, 1024 ** 2) < 1,
        all(Fraction(j ** 3 + 9, 33 * j) < 3 for j in (1, 3, 9)),
        Fraction(81, 409600) > Fraction(1, 6000),
        2 ** 16 > 8 * 6000,
        20480 < 2 ** 15,
        2 ** 16 // (2 ** 9) == 128,
    ]
    for index, passed in enumerate(checks, start=1):
        require(passed, ("length rational inequality", index))
    print("Length bounds: quadratic series, congruence coefficients, both exceptional substitutions and 20 exact inequalities agree.")


def coordinate_identity():
    z, q, n, r, s, i, g, h, v, qr, qs, q0, proj, derivative = symbols("z q n r s i g h v qr qs q0 proj derivative")
    # proj represents (1+qz)^i. The derivative is encoded by the
    # identity (1+qz)proj'=qi*proj on a fixed prescribed-coordinate level.
    length_eigen_r = n * (q - 1) - q * (r - i)
    length_eigen_s = n * (q - 1) - q * (s - i)
    independent_r = (h - length_eigen_s * g) / (length_eigen_r - length_eigen_s)
    independent_s = g - independent_r
    independent = proj * (qr * independent_r + qs * independent_s)
    first_difference = (qr - qs) / (q * (s - r))
    compressed = qs * proj * g + first_difference * (
        proj * (h - (n * (q - 1) - q * s) * g) - derivative * g)
    identity(cancel(independent - compressed.subs(derivative, q * i * proj)), 0, "slice eigenspace identity")
    constant = (q0 - qs - q * s * first_difference) / v
    constant_independent = (q0 - qs) / v - (qr - qs) * (n * (q - 1) - length_eigen_s.subs(i, 0)) / (
        v * (length_eigen_r - length_eigen_s))
    identity(cancel(constant - constant_independent), 0, "constant level correction")
    # Check the universal square-free coordinate factor by its two eigenvalues.
    unit = symbols("unit")
    identity(1 + z * (q - unit) - (unit / q + (1 + q * z) * (1 - unit / q)),
             0, "slice eigenprojector factor")
    print("Coordinate formula: the two-level solve, constant correction and coordinate factor agree as rational identities.")


def choose(a, b):
    return comb(a, b) if 0 <= b <= a else 0


def divided_differences():
    checked = 0
    for q in range(2, 26):
        for r, s in combinations(range(1, 24), 2):
            d = s - r
            volume = Fraction(q * q * r * s, 2)
            if volume.denominator != 1 or pow(q, 200, volume.numerator) != 0:
                continue
            w = [Fraction(q ** (j - 1) * choose(d, j), d) for j in range(1, d + 1)]
            support = pow(q, d - 1, d) == 0
            require(all(x.denominator == 1 for x in w) == support, ("first divided difference", q, r, s))
            if not support:
                continue
            for j in range(2, s + 1):
                coefficient = q ** j * (choose(s, j) - Fraction(s, d) * choose(d, j)) / volume
                require(coefficient.denominator == 1, ("second divided difference", q, r, s, j))
            checked += 1
    require(checked > 0, "divided difference range is nonempty")
    print(f"Divided differences: integral coefficients in {checked} packing-supported synthetic parameter sets.")


def coordinate_example():
    words = list(product(range(2), repeat=5))
    code = (words[0], words[-1])
    dist = lambda x, y: sum(a != b for a, b in zip(x, y))
    require(all(sum(dist(word, c) <= 2 for c in code) == 1 for word in words), "binary tiling")
    z = symbols("z")
    zq = 1 + 2 * z
    checked = 0
    for fixed in ((),) + tuple((j,) for j in range(5)):
        free = tuple(j for j in range(5) if j not in fixed)
        groups = list(product(range(2), repeat=len(fixed)))
        for base in product(range(2), repeat=len(free)):
            direct = []
            g, h = [], []
            for y in groups:
                distances = [dist(base, tuple(c[j] for j in free)) for c in code
                             if tuple(c[j] for j in fixed) == y]
                direct.append(sum((z ** n for n in distances), Fraction(0)))
                g.append(distances.count(0))
                h.append(distances.count(1))
            for y, expected in enumerate(direct):
                identity(example_formula(g, h, y, len(free), z, zq), expected, ("binary slice", fixed, base, y))
                checked += 1
    g, h = [2, -3], [5, -1]
    for y, coefficients in enumerate(((2, 5, -2, -1, -3), (-3, -1, -2, 5, 2))):
        expected = sum((c * z ** j for j, c in enumerate(coefficients)), Fraction(0))
        identity(example_formula(g, h, y, 4, z, zq), expected, "arbitrary integer tables")
    print(f"Binary repetition code: unique coverage on 32 words, {checked} direct slice counts, two signed-table polynomials.")


def example_formula(g, h, y, n, z, zq):
    qs, qr, q0 = zq ** (n - 4), zq ** (n - 2), zq ** n
    w = (qr - qs) / 4
    constant = (q0 - qs - 8 * w) / 16

    def operator(table):
        if len(table) == 1:
            return table[y]
        return table[y] + z * (2 * table[y] - sum(table))

    pg = operator(g)
    adjusted_h = operator([hi - (n - 8) * gi for gi, hi in zip(g, h)])
    transformed = Poly(qs * pg + w * (adjusted_h - zq * diff(pg, z)) + constant, z)
    return sum((c * z ** i * (1 - z) ** (n - i) for (i,), c in transformed.terms()), Fraction(0))


def main():
    root_arithmetic()
    logarithm_algebra()
    length_algebra()
    coordinate_identity()
    divided_differences()
    coordinate_example()


if __name__ == "__main__":
    main()
