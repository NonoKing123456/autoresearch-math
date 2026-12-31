"""Cold audit. Run with Python 3.10+ and the standard library."""

from fractions import Fraction as Q
from itertools import permutations, product, zip_longest
from math import ceil, comb, erf, factorial, log, log1p, pi, sqrt
from random import Random


def subtract(left, right):
    return [x - y for x, y in zip_longest(left, right, fillvalue=0)]


def multiply(*factors):
    coefficients = [1]
    for factor in factors:
        result = [0] * (len(coefficients) + len(factor) - 1)
        for i, x in enumerate(coefficients):
            for j, y in enumerate(factor):
                result[i + j] += x * y
        coefficients = result
    return coefficients


def binomial(slope, exponent):
    return [comb(exponent, j) * slope**j for j in range(exponent + 1)]


def cap_coefficients(columns, a, axis_only=False):
    """Integrate over U after eliminating every W coordinate separately.

    Expand 2^X as a sum over subsets of required U peaks. Each W label
    has a ceiling equal to its largest neighbour label, reduced further
    by each adjacent required peak. Clip these ceilings at t. To obtain
    the density for a specified v, fix its coordinate at t and omit
    its factor t whenever its unclipped ceiling exceeds t.

    With h of the a ordered U labels below t, the monomial volume is
    t^(h+b) u^(a-h) times a rational coefficient. For a density the
    t exponent drops by one. Setting w=u/t leaves plain polynomials
    after factoring out t^n or t^(n-1), respectively.
    """
    b = len(columns)
    cutoff = [Q(0)] * (a + 1)
    density = [[Q(0)] * (a + 1) for _ in columns]
    for order in permutations(range(a)):
        rank = {vertex: i for i, vertex in enumerate(order)}
        ordered = [sorted(col, key=rank.__getitem__) for col in columns]
        for mask in range(1 << a):
            ceilings = [
                rank[next((x for x in col if mask & (1 << x)), col[-1])]
                for col in ordered
            ]
            # On the ordered simplex the W factors are a monomial in
            # the U labels. Iterated integration gives one denominator
            # i + cumulative exponent for each of the h lower labels.
            counts = [0] * a
            for i in ceilings:
                counts[i] += 1
            denominator = 1
            cumulative = 0
            for h in range(a + 1):
                if h:
                    cumulative += counts[h - 1]
                    denominator *= h + cumulative
                if axis_only and h != a:
                    continue
                j = a - h
                volume = Q(1, denominator * factorial(j))
                cutoff[j] += volume
                if not axis_only:
                    for v, ceiling in enumerate(ceilings):
                        if ceiling >= h:
                            density[v][j] += volume
    return cutoff, density


def certify_cutoffs(columns, a):
    b = len(columns)
    degrees = [sum(x in col for col in columns) for x in range(a)]
    d = min(*degrees, *map(len, columns))
    cutoff, densities = cap_coefficients(columns, a)
    n = a + b
    # Integrate each density monomial u^j t^(n-1-j) exactly.
    mass = sum(c * Q(factorial(j) * factorial(n - 1 - j), factorial(n))
               for density in densities for j, c in enumerate(density))
    assert mass == cutoff[0], (columns, mass, cutoff[0])

    # In w=u/t, rho=1/(1+slope*w) and r=1/(1+2*w).
    slope = Q(2 * (d + 1), d + 2)
    total_degree = sum(map(len, columns))
    beta_numerators = [
        subtract(binomial(slope, len(col)), [Q(1, len(col) + 1)])
        for col in columns
    ]
    # R=U maximizes each RHS: the cancelled factors for neighbours
    # of the pinned vertex disappear regardless of their membership.
    for v in [None, *range(b)]:
        fixed = set() if v is None else columns[v]
        gains = [[1 if x in fixed else 1 + Q(1, degrees[x] + 1), 2]
                 for x in range(a)]
        rhs = multiply(*gains, *beta_numerators)
        exact = cutoff if v is None else densities[v]
        power = total_degree
        if v is not None:
            k = len(fixed)
            power += k
            rhs = multiply(rhs, subtract(binomial(slope, k), [1]))
        lhs = multiply(exact, binomial(slope, power))
        # A sufficient exact positivity certificate on the whole half-line.
        difference = subtract(lhs, rhs)
        assert min(difference) >= 0, (a, columns, v, difference)


def check_graphs():
    cases = 0
    for a, b in product(range(1, 4), repeat=2):
        for masks in product(range(1, 1 << a), repeat=b):
            columns = [{x for x in range(a) if mask & (1 << x)} for mask in masks]
            if len(set.union(*columns)) == a:
                certify_cutoffs(columns, a)
                cases += 1
    rng = Random(86521)
    for a, b in [(1, 11), (4, 2), (4, 4), (5, 3), (3, 8)]:
        for density in [0.2, 0.6, 0.9]:
            cols = [{(y % a)} for y in range(b)]
            for x in range(a):
                cols[x % b].add(x)
                for col in cols:
                    if rng.random() < density:
                        col.add(x)
            certify_cutoffs(cols, a)
            cases += 1
    print(f"Exact all-cutoff and specified-maximum certificates on {cases} graphs.")


def check_construction():
    for d, m, ell in [(1, 1, 1), (1, 3, 2), (2, 2, 1), (2, 3, 1),
                      (2, 4, 2), (3, 3, 1), (3, 4, 1)]:
        columns = [set(range(m)) for _ in range(m)]
        for i in range(ell):
            block = set(range(d * i, d * (i + 1)))
            columns.append(block)
            for y in block:
                columns[y].add(m + i)
        axis = cap_coefficients(columns, m + ell, axis_only=True)[0][0]
        # Direct integration of the piecewise-linear CDF gives
        # 2(d+1)(1+u)^d(1-p) = (1+u)^(d+1) + (1-u)^(d+1).
        numerator = [2 * (d + 1) * c for c in binomial(1, d)]
        for sign in (-1, 1):
            numerator = subtract(numerator, binomial(sign, d + 1))
        integrand = multiply(binomial(-1, m - 1), binomial(1, m - d * ell),
                             *([[d + 2, d], numerator] * ell))
        integral = (Q(m, (2 * (d + 1)**2)**ell)
                    * sum(Q(c, j + 1) for j, c in enumerate(integrand)))
        assert 0 < axis <= integral, (d, m, ell, axis, integral)
    print("Exact rational comparison with (9) passed for seven attached cores.")


def check_threshold():
    for d in (10**6, 2 * 10**6, 4 * 10**6):
        shift = 0.25
        center = 4 * log(d) + log(log(d)) + log(8 * pi)
        ell = ceil(d**2 * (center + shift))
        m = 2 * d**2 * ell
        upper = (log(pi * m) + log1p(1 / (m - 1))
                 - 2 * ell / (d + 1)**2 + (2 * ell + 1)**2 / (2 * (m - 1)))
        # Use the worst losses allowed by Lemma 3, including truncation.
        for x in (1 / 128, 1, center - shift):
            n = 4 * d**4 * x
            t_fraction = 32 * ceil(20 * d**2 * log(d)) / d**4
            balance_factor = (1 - 2 * t_fraction)**2 - 4 / d
            eta = n * (d**-8 + 1024 * d**-5 + 2 * d**-9)
            lower = (log(pi * n / 2) - x + 2 * log(erf(sqrt(x / 8)))
                     + log(balance_factor) + 2 * log1p(-d**-9) - eta)
            assert lower > 0 > upper, (d, x, lower, upper)
    print("Finite lower and upper Gaussian bounds have the required signs.")


if __name__ == "__main__":
    check_graphs()
    check_construction()
    check_threshold()
