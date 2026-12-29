"""Exact polynomial and interval utilities for the independent audit."""

from fractions import Fraction
from math import comb, lcm


def require(condition, detail):
    if not condition:
        print("FAILED", detail, flush=True)
        raise SystemExit(1)


def combine(*terms):
    result = {}
    for scale, poly in terms:
        for key, value in poly.items():
            result[key] = result.get(key, 0) + scale * value
    return {key: value for key, value in result.items() if value}


def multiply(left, right):
    result = {}
    for (i, j), a in left.items():
        for (k, h), b in right.items():
            key = (i + k, j + h)
            result[key] = result.get(key, 0) + a * b
    return {key: value for key, value in result.items() if value}


def laplacian(poly, a):
    # A monomial u^i v^j is x^(2i) y^(2j) / a^(2i).
    horizontal = {
        (i - 1, j): Fraction(2 * i * (2 * i - 1)) * coefficient / a**2
        for (i, j), coefficient in poly.items() if i
    }
    vertical = {
        (i, j - 1): 2 * j * (2 * j - 1) * coefficient
        for (i, j), coefficient in poly.items() if j
    }
    return combine((1, horizontal), (1, vertical))


def evaluate(poly, u, v):
    return sum((coefficient * u**i * v**j
                for (i, j), coefficient in poly.items()), Fraction(0))


def atan_bounds(reciprocal, pairs):
    terms = [Fraction((-1)**k, (2*k + 1) * reciprocal**(2*k + 1))
             for k in range(2 * pairs)]
    lower = sum(terms, Fraction(0))
    upper = lower + Fraction(1, (4*pairs + 1) * reciprocal**(4*pairs + 1))
    return lower, upper


def pi_interval():
    # Machin's identity follows by tangent addition, with the angle in (0, pi/2).
    a_lower, a_upper = atan_bounds(5, 5)
    b_lower, b_upper = atan_bounds(239, 2)
    lower = 16*a_lower - 4*b_upper
    upper = 16*a_upper - 4*b_lower
    simple_lower = Fraction(314159, 100000)
    simple_upper = Fraction(22, 7)
    require(simple_lower < lower < upper < simple_upper, "Machin pi bounds")
    return simple_lower, simple_upper


def decimal_bound(value, places=9, upward=False):
    """Print a directed decimal using integer division."""
    scale = 10**places
    scaled = Fraction(value) * scale
    integer = -((-scaled.numerator) // scaled.denominator) if upward else (
        scaled.numerator // scaled.denominator
    )
    whole, fractional = divmod(abs(integer), scale)
    sign = "-" if integer < 0 else ""
    return f"{sign}{whole}.{fractional:0{places}d}"


def endpoint_substitution(poly, u_of_z, h_of_z):
    """Substitute u=u(z), v=w*h(z), preserving exact power coefficients."""
    u_degree = max(i for i, _ in poly)
    v_degree = max(j for _, j in poly)
    u_powers = [{(0, 0): 1}]
    h_powers = [{(0, 0): 1}]
    for _ in range(u_degree):
        u_powers.append(multiply(u_powers[-1], u_of_z))
    for _ in range(v_degree):
        h_powers.append(multiply(h_powers[-1], h_of_z))
    columns = [{} for _ in range(v_degree + 1)]
    for (i, j), coefficient in poly.items():
        target = columns[j]
        for key, value in u_powers[i].items():
            target[key] = target.get(key, 0) + coefficient * value
    return {(i, j): value
            for j, column in enumerate(columns)
            for (i, _), value in multiply(column, h_powers[j]).items()}


def bernstein_integer_grid(poly):
    """Tensor Bernstein control values with a shared integer denominator."""
    if not poly:
        return [[0]], 1
    n = max(i for i, _ in poly)
    m = max(j for _, j in poly)
    denominators = [Fraction(value).denominator for value in poly.values()]
    coefficient_scale = lcm(*denominators)
    x_scale = lcm(*(comb(n, i) for i in range(n+1)))
    y_scale = lcm(*(comb(m, j) for j in range(m+1)))
    powers = {}
    for (i, j), value in poly.items():
        coefficient = int(value * coefficient_scale)
        powers[i, j] = coefficient * (x_scale // comb(n, i)) * (y_scale // comb(m, j))
    x_pass = [
        [sum(powers.get((i, j), 0) * comb(k, i) for i in range(k+1))
         for j in range(m+1)]
        for k in range(n+1)
    ]
    grid = [
        [sum(row[j] * comb(k, j) for j in range(k+1)) for k in range(m+1)]
        for row in x_pass
    ]
    return grid, coefficient_scale * x_scale * y_scale


def bisect_line(line):
    """de Casteljau at 1/2 with one shared factor of 2^degree."""
    degree = len(line) - 1
    left = [line[0] << degree]
    right = [line[-1] << degree]
    for depth in range(1, degree+1):
        line = [a+b for a, b in zip(line, line[1:])]
        left.append(line[0] << (degree-depth))
        right.append(line[-1] << (degree-depth))
    return left, list(reversed(right))


def split_grid(grid, denominator, axis):
    if axis == 0:
        grid = list(zip(*grid))
    degree = len(grid[0])-1
    left, right = zip(*(bisect_line(row) for row in grid))
    if axis == 0:
        left, right = list(zip(*left)), list(zip(*right))
    return left, right, denominator << degree


def certify_box(poly, lower, upper, label):
    """Certify box bounds with adaptive exact midpoint subdivision."""
    grid, denominator = bernstein_integer_grid(poly)
    pending = [(grid, denominator, 0)]
    minimum = None
    maximum = None
    leaves = 0
    while pending:
        grid, denominator, depth = pending.pop()
        low = min(min(row) for row in grid)
        high = max(max(row) for row in grid)
        if ((lower is None or low >= lower * denominator)
                and (upper is None or high <= upper * denominator)):
            low = Fraction(low, denominator)
            high = Fraction(high, denominator)
            minimum = low if minimum is None else min(minimum, low)
            maximum = high if maximum is None else max(maximum, high)
            leaves += 1
            continue
        corners = (grid[0][0], grid[0][-1], grid[-1][0], grid[-1][-1])
        require(lower is None or min(corners) >= lower * denominator,
                f"{label}: lower bound violated at a sub-box corner")
        require(upper is None or max(corners) <= upper * denominator,
                f"{label}: upper bound violated at a sub-box corner")
        require(depth < 24, f"{label}: subdivision limit")
        left, right, denominator = split_grid(grid, denominator, depth % 2)
        pending.append((left, denominator, depth+1))
        pending.append((right, denominator, depth+1))
    return minimum, maximum, leaves
