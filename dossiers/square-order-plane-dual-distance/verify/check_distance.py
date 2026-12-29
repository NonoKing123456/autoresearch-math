"""Independent exact checks for the square-order projective plane."""

from fractions import Fraction
from itertools import combinations
from math import comb

from sympy import Function, Matrix, Poly, Rational, Symbol, cancel, diff, expand, symbols


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}")
        raise SystemExit(1)


def identity(left, right, label):
    require(cancel(left - right) == 0, label)


def positive_coefficients(expression, variable, label):
    coefficients = Poly(expand(expression), variable)
    require(
        coefficients.nth(0) > 0 and all(c >= 0 for c in coefficients.all_coeffs()),
        label,
    )


class QuadraticField:
    """Encode a + b*j as a + p*b, with j**2 a nonsquare in F_p."""

    def __init__(self, p):
        self.p = p
        self.q = p * p
        squares = {a * a % p for a in range(p)}
        nonsquare = next(a for a in range(1, p) if a not in squares)
        parts = [(a % p, a // p) for a in range(self.q)]
        self.add = [
            [(a + c) % p + p * ((b + d) % p) for c, d in parts]
            for a, b in parts
        ]
        self.mul = [
            [
                (a * c + nonsquare * b * d) % p + p * ((a * d + b * c) % p)
                for c, d in parts
            ]
            for a, b in parts
        ]
        self.powers = []
        for x in range(self.q):
            row = [1]
            for _ in range(self.q - 1):
                row.append(self.mul[row[-1]][x])
            self.powers.append(row)
            if x:
                require(self.mul[x][row[-2]] == 1, f"inverse of {x} at p={p}")
        self.neg = [(-a) % p + p * ((-b) % p) for a, b in parts]

    def total(self, values):
        result = 0
        for value in values:
            result = self.add[result][value]
        return result

    def in_subplane(self, point):
        denominator = next(x for x in point if x)
        inverse = self.powers[denominator][-2]
        return all(self.mul[x][inverse] < self.p for x in point)


def geometry_and_moments(p):
    field = QuadraticField(p)
    q = field.q
    elements = range(q)
    add, mul = field.add, field.mul
    vertical = (0, 1, 0)
    infinity = [vertical] + [(1, m, 0) for m in elements]
    points = [(x, y, 1) for x in elements for y in elements] + infinity
    baer = {point for point in points if field.in_subplane(point)}
    infinity_set = set(infinity)
    expected_size = q + p + 1
    require(len(baer) == expected_size, f"Baer point count at p={p}")
    support = baer ^ infinity_set
    require(len(support) == 2 * q - p, f"Baer word weight at p={p}")
    pencils = dict.fromkeys(points, 0)
    intersection_histogram = {1: 0, p + 1: 0}

    def check_line(line):
        size = sum((point in baer for point in line), 0)
        require(size in intersection_histogram, f"Baer intersection at p={p}")
        intersection_histogram[size] += 1
        symbol_sum = sum(
            (int(point in baer) - int(point in infinity_set) for point in line), 0
        )
        require(symbol_sum % p == 0, f"Baer word line sum at p={p}")
        for point in line:
            pencils[point] += 1

    check_line(infinity)
    for x in elements:
        check_line([(x, y, 1) for y in elements] + [vertical])
    for slope in elements:
        for intercept in elements:
            line = [
                (x, add[mul[slope][x]][intercept], 1) for x in elements
            ] + [(1, slope, 0)]
            check_line(line)
    require(all(n == q + 1 for n in pencils.values()), f"pencil sizes at p={p}")
    require(
        intersection_histogram == {1: q * q + q + 1 - expected_size, p + 1: expected_size},
        f"Baer secant histogram at p={p}",
    )
    print(f"PG(2,{q}): {len(points)} line sums vanish; Baer word weight {len(support)}")

    # Choose Y = j*X as the new infinity, with inverse coordinates
    # [x:y:1] -> [x:1+j*x:y]. The negative of the Baer word has row sum 1.
    slope = p
    require(
        sum(((x, mul[slope][x], 1) in support for x in elements), 0)
        + int((1, slope, 0) in support) == 2,
        f"2-secant chart at p={p}",
    )
    rows = []
    for x in elements:
        row = []
        for y in elements:
            old = (x, add[1][mul[slope][x]], y)
            weight = (int(y == 0) - int(field.in_subplane(old))) % p
            if weight:
                row.append((y, weight))
        require(sum((weight for _, weight in row), 0) % p == 1, f"row sum at p={p}")
        rows.append(row)
    require(sum(map(len, rows), 0) == len(support) - 2, f"affine weight at p={p}")

    power = field.powers
    for j in range(1, p):
        evaluated = [
            field.total(mul[weight][power[y][j]] for y, weight in row)
            for row in rows
        ]
        coefficients = [evaluated[0]]
        for d in range(1, q):
            moment = field.total(mul[evaluated[x]][power[x][q - 1 - d]] for x in elements)
            coefficients.append(field.neg[moment])
        polynomial = {}
        for d, coefficient in enumerate(coefficients):
            if coefficient:
                low, high = d % p, d // p
                exponent = p * low + high
                require(exponent <= j * p - 1, f"moment degree for p={p}, j={j}, d={d}")
                polynomial[exponent] = coefficient
        for x in elements:
            t = power[x][p]
            reconstructed = field.total(
                mul[coefficient][power[t][e]] for e, coefficient in polynomial.items()
            )
            require(reconstructed == evaluated[x], f"moment interpolation at p={p}, j={j}")
    print(f"PG(2,{q}): all {p - 1} nonconstant row moment orders obey the Frobenius degree bound")


def digit_and_alphabet_examples(p):
    q = p * p
    checked = 0
    for j in range(1, p):
        for i in range(q):
            low, high = i % p, i // p
            if low + j < p:
                require(
                    comb(i + j, i) % p == comb(low + j, low) % p != 0,
                    f"digit coefficient at p={p}, i={i}, j={j}",
                )
                require(i + j < q and (i + j < q - 1 or 0 < i < q - 1), "endpoint")
                checked += 1
            else:
                require(comb(i + j, i) % p == 0, f"carry case at p={p}, i={i}, j={j}")
            d = q - 1 - i
            require((low + j < p) == (d % p >= j), "complementary digit")
            if d % p < j:
                require(p * (d % p) + d // p <= j * p - 1, "Frobenius exponent")

    pair_sets = 0
    for a, b in combinations(range(1, (p + 1) // 2), 2):
        alphabet = {a, p - a, b, p - b}
        normalized = False
        for first in alphabet:
            scaled = {x * pow(first, -1, p) % p for x in alphabet}
            normalized |= scaled == {1, 2, p - 2, p - 1}
        triples_exist = any(
            (-first - second) % p in alphabet for first in alphabet for second in alphabet
        )
        require(normalized == triples_exist, f"four-symbol classification at p={p}")
        pair_sets += 1
    print(f"p={p}: {checked} no-carry binomial coefficients and {pair_sets} four-symbol sets checked")


def algebraic_identities():
    t, a, b, v, x, y = symbols("t a b v x y")
    left = Matrix(symbols("l0:3"))
    right = Matrix(symbols("r0:3"))
    perturbation = Matrix(3, 3, symbols("b0:9"))
    determinant = Poly(expand((left * right.T + t * perturbation).det()), t)
    require(determinant.nth(0) == 0 and determinant.nth(1) == 0, "singleton root multiplicity")
    other_left = Matrix(symbols("u0:3"))
    other_right = Matrix(symbols("v0:3"))
    identity((left * right.T + other_left * other_right.T).det(), 0, "two-point rank")
    identity(
        (a * x**2 + b * y**2 - (a * x + b * y)**2).subs(b, 1 - a),
        (a * b * (x - y)**2).subs(b, 1 - a),
        "two-point variance",
    )
    m1, m2, m3, u0, u1, u2, c0, c1 = symbols("m1 m2 m3 u0 u1 u2 c0 c1")
    recurrence = Matrix([[1, m1, m2], [m1, m2, m3], [u0, u1, u2]]).det()
    second = c0 + c1 * m1
    solved = {m2: second, m3: c0 * m1 + c1 * second}
    identity(
        recurrence.subs(solved),
        ((m2 - m1**2) * (u2 - c0 * u0 - c1 * u1)).subs(solved),
        "nonzero-variance recurrence",
    )
    d = Symbol("d")
    for index in range(3, 12):
        moments = {0: 1, index: a, index + 1: b}
        minor = Matrix([
            [moments.get(i + j, 0) for j in (0, index - 2, index - 1)]
            for i in (0, 1, 2)
        ])
        identity(minor.det(), -a**2, f"centered minor at order {index}")
    identity(sum((i + j for i in (0, 1, 2) for j in (0, d - 2, d - 1)), 0), 6 * d,
             "three times the centered minor index bound")
    print("Exact polynomial identities: double singleton roots, two-point variance, recurrence, centered minor")

    mu, error, extra_power, z = symbols("mu error extra_power z")
    identity(1 / (t - z), (-v / (1 - v * t)).subs(v, 1 / z), "local partial fraction")
    quadratic = t * (1 - mu * t) / a
    inverse = t * (1 - mu * t) / (a + extra_power * (1 - mu * t) * error)
    identity(
        inverse - quadratic,
        -t * extra_power * (1 - mu * t)**2 * error / (a * (a + extra_power * (1 - mu * t) * error)),
        "reciprocal error order",
    )
    identity(diff(quadratic, t, 3), 0, "reciprocal quadratic derivative")
    exponent = Symbol("exponent", integer=True)
    coefficient = 1
    for order in range(3):
        coefficient *= exponent - order
    identity(coefficient.subs(exponent, -d), -d * (d + 1) * (d + 2), "leading pole derivative")
    identity(coefficient, exponent * (exponent - 1) * (exponent - 2), "leading polynomial derivative")
    n = Function("N")(t)
    divisor = Function("D")(t)
    numerator = divisor
    for order in range(1, 4):
        numerator = expand(n * diff(numerator, t) - order * diff(n, t) * numerator)
        identity(numerator / n**(order + 1), diff(divisor / n, t, order), f"quotient derivative {order}")
    print("Exact polynomial identities: local reciprocal error and third-derivative leading terms")


def arithmetic_bounds():
    p, t = symbols("p t")
    q = p**2
    cap = 2 * q - p - 1
    minimum_delta = 2 * q + 3 - cap
    half = Rational(1, 2)
    k_max = half * (p - 3)
    k_moment = half * (p + 1)
    pencil, singles, excess = symbols("pencil singles excess")
    weight = 1 + 2 * pencil - singles + excess
    identity(singles, 2 * pencil + 1 - weight + excess, "pencil baseline")
    degree_d, degree_n = symbols("degree_d degree_n")
    degree = degree_d
    for _ in range(3):
        degree += degree_n - 1
    identity(degree, degree_d + 3 * degree_n - 3, "third derivative numerator degree")
    identity(degree.subs(degree_n, degree_d - 2), 4 * degree_d - 9, "numerator degree ceiling")
    identity(p - 1 - 2 * k_max, 2, "at least two full grid columns")
    positive = [
        (p * (p - 2) - p * (cap - 2 * (q - p + 1)), 7, "two-symbol lift balance"),
        (p * (p - 1) - p * k_max, 7, "two-symbol mixed-line budget"),
        (2 * p - (p + k_max), 7, "two-symbol pencil bound"),
        (2 * (3 * q + 4 - cap) - cap, 7, "four symbols without triples"),
        ((p + 1) * (4 * minimum_delta + 3 * q * (1 - 3 / k_moment) - cap), 11,
         "four-symbol weight bound"),
        (q + minimum_delta - 1 - p * (p + 1), 7, "moment minor root count"),
        (2 * (k_moment - 1) - (2 * p - minimum_delta), 7, "unique low-point long line"),
        (2 * p * k_moment - (q - p - 3), 7, "high pencil non-singleton bound"),
        (3 * (q - 2 * p + 2) - cap, 7, "at most two high symbols"),
        (2 * q - 2 * p + 5 - (p - 1) * (2 * p - 2), 7, "original final count"),
        (2 * q + 3 - 2 * p * (p - 1) - 2 * p, 7, "final count without external bound"),
    ]
    for expression, start, label in positive:
        positive_coefficients(cancel(expression).subs(p, start + t), t, label)
    j, s = symbols("j s")
    identity(j * (s - 3) - s * (j - 3), 3 * (s - j), "four-symbol ratio")
    for size in (5, 6):
        require((2 * size) // 7 <= Fraction(size - 3, 2), f"p=7 line size {size}")
    identity((s - 3) / 2 - 2 * s / 7, 3 * (s - 7) / 14, "p=7 large lines")
    require(4 * 11 + 84 == 128 > int(cap.subs(p, 7)), "p=7 four-symbol contradiction")
    count_at_seven = int((q - 2 * p + 2 + 5 * minimum_delta).subs(p, 7))
    require(count_at_seven == 92 > int(cap.subs(p, 7)), "p=7 high-point contradiction")
    for w in range(89, 91):
        require((w - 2 - 49) % 4 != 0, f"original p=7 high-pencil case, w={w}")
    positive_coefficients((5 * (s - 1) - (4 * s - 9)).subs(s, 4 + t), t, "long line for p>=11")
    for size in range(4, 7):
        require(3 * size > 4 * size - 9, f"p=7 derivative root count, size={size}")
    print("Universal arithmetic bounds verified by coefficient signs for p>=7 or p>=11")
    print("p=7: four symbols force w>=128; a high point with six symbols forces w>=92; cap is 90")
    print("Long-line derivative root bounds verified; no-long-line count forces Delta>=2p+3 and Delta<=2p")


def main():
    for p in (7, 11, 13):
        geometry_and_moments(p)
    for p in (7, 11, 13, 17):
        digit_and_alphabet_examples(p)
    algebraic_identities()
    arithmetic_bounds()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
