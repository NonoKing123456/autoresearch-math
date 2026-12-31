"""Cold audit of the order-five threshold. Run with python -B -S, without -O.

The only certificate inputs are the ten integer seed files. Recover Bernstein
targets by interpolation, check the trace identities and their printed error
bounds, then challenge the endpoint with rational positive definite matrices.
"""
from collections import Counter, defaultdict
from fractions import Fraction as QQ
from itertools import combinations, combinations_with_replacement, permutations
from math import ceil, comb, prod
from pathlib import Path
from random import Random

if not __debug__:
    raise RuntimeError("Run without -O")


# Rational polynomials in ascending degree order, with () representing zero.
def trim(p):
    p = list(p)
    while p and not p[-1]:
        p.pop()
    return tuple(p)


def add(a, b):
    c = list(a) + [QQ(0)]*max(0, len(b)-len(a))
    for i, x in enumerate(b):
        c[i] += x
    return trim(c)


def multiply(a, b):
    c = [QQ(0)]*(len(a)+len(b)-1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i+j] += x*y
    return trim(c)


def divide(a, b):
    assert b
    q = [QQ(0)]*(len(a)-len(b)+1)
    while len(a) >= len(b):
        i = len(a)-len(b)
        q[i] = a[-1]/b[-1]
        a = add(a, (QQ(0),)*i + tuple(-q[i]*v for v in b))
    return trim(q), a


modulus = tuple(map(QQ, (3, 0, 0, -12, -28, 0, 12)))


class Element:
    """Arithmetic modulo f, using polynomial long division and extended Euclid."""
    def __init__(self, value):
        if isinstance(value, Element):
            self.p = value.p
        elif isinstance(value, tuple):
            self.p = divide(trim(map(QQ, value)), modulus)[1]
        else:
            self.p = trim([QQ(value)])

    def __bool__(self):
        return bool(self.p)

    def __eq__(self, other):
        return self.p == Element(other).p

    def __neg__(self):
        return Element(tuple(-x for x in self.p))

    def __add__(self, other):
        return Element(add(self.p, Element(other).p))

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return (-self) + other

    def __mul__(self, other):
        return Element(multiply(self.p, Element(other).p))

    __rmul__ = __mul__

    def __pow__(self, n):
        assert n >= 0
        return prod([self]*n, start=Element(1))

    def __truediv__(self, other):
        # Track the coefficient of 'other' in each successive remainder.
        a, b = modulus, Element(other).p
        u, v = Element(0), Element(1)
        while b:
            q, r = divide(a, b)
            a, b, u, v = b, r, v, u - Element(q)*v
        assert len(a) == 1
        inverse = u * (1/a[0])
        assert inverse*other == 1
        return self*inverse


low = QQ(170044505966849, 10**14)
high = low + QQ(1, 10**14)
# The defining left side divided by t^2 is increasing, and on t >= 1
# its sign equals that of the squared equation below.
def squared(t):
    return (6*t**3-3)**2 - 84*t**4


rho = Element((0, 1))
assert 1 < low < high and squared(low) < 0 < squared(high) and not squared(rho)
z = Element(2) / (1 + 2*rho**3)
h = (1-z)/2
vertices = range(5)
edges = list(combinations(vertices, 2))
special_edges = (1, 3, 8)
# Base-six exponent vectors. Every polynomial has total degree at most five,
# so integer addition multiplies monomials without carrying between digits.
powers = [6**e for e in range(10)]
labels = {(a, b): powers[e] for e, (a, b) in enumerate(edges)}


def label(i, j):
    return 0 if i == j else labels[min(i, j), max(i, j)]


def permutation_terms():
    """Recover inversion counts as the number of adjacent sorting swaps."""
    terms = Counter()
    histogram = Counter()
    for word in permutations(vertices):
        monomial = sum(label(row, col) for row, col in enumerate(word))
        ordered = list(word)
        swaps = 0
        for i in range(1, len(ordered)):
            while i and ordered[i] < ordered[i-1]:
                ordered[i], ordered[i-1] = ordered[i-1], ordered[i]
                swaps += 1
                i -= 1
        assert ordered == list(vertices)
        terms[swaps, monomial] += 1
        histogram[swaps] += 1
    assert [histogram[i] for i in range(11)] == [1,4,9,15,20,22,20,15,9,4,1]
    return terms


def interpolate(samples):
    """Ordinary coefficients from values at consecutive nonnegative integers."""
    result = [Element(0) for _ in samples]
    basis = [QQ(1)]  # binomial(u, degree), in ascending powers of u
    differences = samples
    for degree in range(len(samples)):
        for j, b in enumerate(basis):
            result[j] += b*differences[0]
        differences = [b-a for a, b in zip(differences, differences[1:])]
        factor = QQ(1, degree+1)
        basis = [factor*(left-degree*right)
                 for left, right in zip([0]+basis, basis+[0])]
    return result


def certificate_targets(terms):
    # Put t=u/(1+u). The coefficient of u^l after multiplication by
    # (1+u)^9 is binomial(9,l) times the Bernstein coefficient.
    # Compute it from function values, independently of (2).
    targets = [defaultdict(lambda: Element(0)) for _ in range(10)]
    for k in range(1, 11):
        def homogeneous(u):
            return k*(1+u)**(10-k)*(1+rho*u)**(k-1)

        coefficients = interpolate([homogeneous(u) for u in range(10)])
        assert sum(b*(-2)**i for i, b in enumerate(coefficients)) == homogeneous(-2)
        for level, coefficient in enumerate(coefficients):
            weight = coefficient * QQ(1, comb(9, level))
            for (inversions, m), count in terms.items():
                if inversions == k:
                    targets[level][m] += count*weight
    return targets


def vector_blocks(endpoint):
    groups = defaultdict(list)
    for length in (1, 2):
        for es in combinations_with_replacement(range(10), length):
            for i in vertices:
                odd = Counter([i])
                for e in es:
                    odd.update(edges[e])
                mask = sum(1 << v for v in vertices if odd[v] % 2)
                groups[mask].append((es, i))
    for mask in sorted(groups):
        raw = groups[mask]
        if endpoint:
            raw = sorted(raw, key=lambda item: item[1] == 2)
        basis, pivots = [], {}
        for es, i in raw:
            m = sum(powers[e] for e in es)
            vector = [(m, i, 1)]
            if endpoint and set(es).issubset(special_edges):
                # Substitute v3 = sqrt(h)*(v1+v5)/(1-z) at the extremizer.
                degree = es.count(1) + es.count(8) + (i == 2)
                scalar = (-z)**es.count(3) * h**(degree//2)
                if i == 2:
                    scalar /= 1-z
                elif i not in pivots:
                    pivots[i] = m, scalar, degree % 2
                    continue
                for axis in ((0, 4) if i == 2 else (i,)):
                    pivot_m, pivot_scalar, parity = pivots[axis]
                    assert parity == degree % 2
                    vector.append((pivot_m, axis, -scalar/pivot_scalar))
            basis.append(vector)
        yield basis


def columns(endpoint):
    sizes, result = [], []
    for basis in vector_blocks(endpoint):
        sizes.append(len(basis))
        for i, left in enumerate(basis):
            for j, right in enumerate(basis[:i+1]):
                entries = defaultdict(int)
                for m, a, x in left:
                    for n, b, y in right:
                        entries[m+n+label(a, b)] += (1+(i != j))*x*y
                result.append({k: v for k, v in entries.items() if v})
    for e, (a, b) in enumerate(edges):
        if endpoint and e in special_edges:
            continue
        result.append({2*label(a, b): 1, 4*label(a, b): -1})
        sizes.append(1)
    # Construct the 3x3 principal determinant by its Leibniz expansion.
    active = (0, 2, 4)
    for e in special_edges:
        determinant = Counter()
        for p in permutations(active):
            sign = (-1)**sum(a > b for a, b in combinations(p, 2))
            determinant[2*powers[e]+sum(label(i, j) for i, j in zip(active, p))] += sign
        result.append(determinant)
        sizes.append(1)
    return sizes, result


def check_seed_margin(sizes, seed):
    """Unpivoted rational LDL^T on each integer block minus 5,000,000 I."""
    entries = iter(seed)
    for size in sizes:
        lower, diagonal = [], []
        for i in range(size):
            row = []
            for j in range(i):
                value = next(entries) - sum(row[k]*diagonal[k]*lower[j][k] for k in range(j))
                row.append(value/diagonal[j])
            pivot = next(entries) - 5_000_000 - sum(a*a*d for a, d in zip(row, diagonal))
            assert pivot > 0
            lower.append(row)
            diagonal.append(QQ(pivot))
    assert next(entries, None) is None


def enclosure(element):
    """Interval Horner evaluation around the unique root in (low, high)."""
    left = right = QQ(0)
    for coefficient in reversed(element.p):
        products = (left*low, left*high, right*low, right*high)
        left, right = min(products)+coefficient, max(products)+coefficient
    return left, right


def solve_endpoint(rows):
    """Forward elimination and back substitution with three consistency checks."""
    for j in range(10):
        i = next(i for i in range(j, 13) if rows[i][j])
        rows[j], rows[i] = rows[i], rows[j]
        inv = Element(1)/rows[j][j]
        rows[j] = [v*inv for v in rows[j]]
        for i in range(j+1, 13):
            factor = rows[i][j]
            if factor:
                rows[i] = [x-factor*y for x, y in zip(rows[i], rows[j])]
    assert all(not any(row) for row in rows[10:])
    solution = [None]*10
    for i in reversed(range(10)):
        solution[i] = rows[i][-1]-sum(rows[i][j]*solution[j] for j in range(i+1, 10))
    return solution


def check_certificate(level, target, sizes, cols):
    seed = list(map(int, Path(__file__).with_name(f"seed{level}.txt").read_text().split()))
    assert len(seed) == len(cols)
    check_seed_margin(sizes, seed)
    pool = defaultdict(list)
    for j, poly in enumerate(cols):
        for m, coefficient in poly.items():
            pool[m].append((j, coefficient))
    assert set(target) <= pool.keys() and len(pool) == 202
    initial = [QQ(s, 10**8) for s in seed]
    residual = {m: target[m]-Element(sum(initial[j]*c for j, c in row))
                for m, row in pool.items()}
    # Match exact values regardless of whether a coefficient is stored as a
    # plain integer or as an algebraic number.
    marked = {}
    for j, poly in enumerate(cols):
        if len(poly) == 1:
            m, coefficient = next(iter(poly.items()))
            if coefficient in (1, 2):
                marked.setdefault(m, j)
    missing = sorted(pool.keys()-marked.keys())
    assert len(missing) == (13 if level == 9 else 0)
    if level == 0:
        # Test the concrete slot and the residual in the note, before correction.
        monomial = sum(powers[e] for e in (0, 3, 5, 9))
        assert marked[monomial] == 24 and cols[24] == {monomial: 2}
        assert residual[monomial] == QQ(10, 10**8)
        reversals = {label(i, j): label(4-i, 4-j) for i, j in edges}
        def reverse(m):
            return sum(((m//digit) % 6)*flip for digit, flip in reversals.items())
        assert all(reverse(m) in pool for m in pool)
        assert len({min(m, reverse(m)) for m in pool}) == 112
    correction = {}
    if missing:
        indices = [217, 2126, 2149, 2117, 178, 283, 3246, 73, 3244, 883]
        rows = [[Element(cols[j].get(m, 0)) for j in indices] + [residual[m]]
                for m in missing]
        for j, value in zip(indices, solve_endpoint(rows)):
            correction[j] = value
            for m, coefficient in cols[j].items():
                residual[m] -= coefficient*value
    for m, j in marked.items():
        assert j not in correction
        correction[j] = residual[m]/cols[j][m]
    error = max(abs(v) for d in correction.values() for v in enclosure(d))
    # Reproduce the stated table using exactly its coordinatewise enclosure.
    def printed_bound(d):
        endpoints = [(b*low**i, b*high**i) for i, b in enumerate(d.p)]
        return max(abs(sum(min(pair) for pair in endpoints)),
                   abs(sum(max(pair) for pair in endpoints)))
    maximum = max(map(printed_bound, correction.values()))
    assert ceil(10**9*maximum) == (50,43,33,52,61,38,37,47,73,51)[level]
    if level == 0:
        assert maximum == QQ(1, 20_000_000)
    assert error < QQ(1, 10**6)
    assert max(sizes)*error < QQ(1, 20)-QQ(49, 1000)
    final = [s + correction.get(j, 0) for j, s in enumerate(initial)]
    for m, row in pool.items():
        assert target[m] == Element(sum(final[j]*c for j, c in row))
    print(f"level {level}: {len(pool)} coefficients exact, certified margin > 49/1000")


def boundary_checks(terms):
    # Diagonally scale coordinate 3 by sqrt(h) to eliminate both radicals
    # in the Gram entries. The determinant of the active block is zero.
    def derivative(s, q, shrink, signs):
        middle = (1-s)/2
        values = [0]*10
        for e, value in zip(special_edges, (middle, -s, middle)):
            a, b = edges[e]
            values[e] = value*shrink*signs[a]*signs[b]
        result = 0
        for (k, m), count in terms.items():
            if not k:
                continue
            degrees = [(m//p) % 6 for p in powers]
            fixed_middle = all(degrees[e] == 0 for e, pair in enumerate(edges) if 2 in pair)
            term = prod(x**d for x, d in zip(values, degrees) if d)
            result += count*k*q**(k-1)*term*(middle if fixed_middle else 1)
        return result

    for mask in range(32):
        signs = [(-1)**((mask >> i) & 1) for i in vertices]
        assert not derivative(z, rho, 1, signs)
    for q, expected in ((low, 1), (high, -1), (QQ(2), -1)):
        a, b, c = 3*q**2, 7*q**6, 6*q**5
        s = (a+c)/(2*(b+c))
        assert 0 < s < 1
        # A convex mixture with a positive diagonal matrix is positive definite.
        value = derivative(s, q, 1-QQ(1, 10**20), [1]*5)
        assert value*expected > 0
    print("All 32 endpoint sign choices and three rational positive definite witnesses passed.")


def insertion_words():
    """Insert each new maximum. Its new inversions are the entries to its right."""
    words = [((), 0)]
    for maximum in vertices:
        words = [(word[:pos] + (maximum,) + word[pos:], k + maximum - pos)
                 for word, k in words for pos in range(maximum + 1)]
    assert len({word for word, k in words}) == 120
    return words


def full_derivative(matrix, words):
    """Return all ten power coefficients, retaining the actual diagonal entries."""
    coefficients = [0] * 10
    for word, k in words:
        if k:
            term = 1
            for i, j in enumerate(word):
                if not matrix[i][j]:
                    break
                term *= matrix[i][j]
            else:
                coefficients[k-1] += k * term
    return coefficients


def evaluate(coefficients, q):
    value = 0
    for coefficient in reversed(coefficients):
        value = value*q + coefficient
    return value


def relabeling_check(words):
    # Scale the central vector by sqrt(h) so all entries belong to Q[rho].
    matrix = [[int(i == j) for j in vertices] for i in vertices]
    matrix[2][2] = matrix[0][2] = matrix[2][0] = matrix[2][4] = matrix[4][2] = h
    matrix[0][4] = matrix[4][0] = -z
    zeros = 0
    for order, _ in words:
        permuted = [[matrix[i][j] for j in order] for i in order]
        value = evaluate(full_derivative(permuted, words), rho)
        preserves_case = order[2] == 2 and {order[0], order[4]} == {0, 4}
        if preserves_case:
            assert not value, order
            zeros += 1
        else:
            assert enclosure(value)[0] > 0, order
    assert zeros == 4
    print("All 120 relabelings checked at the algebraic endpoint: four zeros, 116 positive.")


def equality_vector_check():
    # Inspect the actual output list. These are the implications used in Section 7.
    basis = [v for block in vector_blocks(True) for v in block]
    inactive = set(range(10)) - set(special_edges)
    for e in inactive:
        assert [(powers[e], 1, 1)] in basis
    x, w, y = (powers[e] for e in special_edges)
    for monomial, pivot, ratio in ((2*y, 2*x, Element(1)),
                                   (2*w, 2*x, z**2/h),
                                   (x+y, w, -h/z)):
        assert [(monomial, 1, 1), (pivot, 1, -ratio)] in basis
    assert enclosure(z)[0] > 0 and enclosure(z)[1] < 1 and enclosure(h)[0] > 0
    print("Verified the seven inactive-edge constraints and three endpoint pivot relations.")


def gram_stress_check(words):
    rng = Random(50135)
    scaling = (-3, 5, -2, 1, 4)
    for rank in range(1, 6):
        for sample in range(10):
            # A unit lower triangular leading submatrix fixes the exact rank.
            rows = [[(1 if i == j else 0) if j >= i else rng.choice((-3, -1, 1, 3))
                     for j in range(rank)] for i in vertices]
            matrix = [[sum(a*b for a, b in zip(u, v)) for v in rows] for u in rows]
            coefficients = full_derivative(matrix, words)
            for q in (1, QQ(3, 2), low):
                assert evaluate(coefficients, q) > 0, (rank, sample, q)
            assert enclosure(evaluate(coefficients, rho))[0] > 0, (rank, sample)
            scaled = [[matrix[i][j]*scaling[i]*scaling[j] for j in vertices]
                      for i in vertices]
            assert full_derivative(scaled, words) == [prod(scaling)**2*c for c in coefficients]
            index = sample % 5
            for j in vertices:
                scaled[index][j] = scaled[j][index] = 0
            assert not any(full_derivative(scaled, words))
    for diagonal in ((0, 0, 0, 0, 0), (1, 1, 1, 1, 1), (1, 17, 3, 5, 2)):
        matrix = [[diagonal[i] * int(i == j) for j in vertices] for i in vertices]
        assert not any(full_derivative(matrix, words))
    print("50 dense or low-rank Gram tests across ranks 1-5, diagonal scaling and zero rows passed.")


def close_dense_witnesses(words):
    """Challenge the sign change extremely close to the root, with all edges free."""
    left, right = low, high
    while right-left >= QQ(1, 10**72):
        middle = (left+right)/2
        sign = squared(middle)
        assert sign
        if sign < 0:
            left = middle
        else:
            right = middle
    width = right-left
    for q, expected in ((left-width, 1), (right+width, -1)):
        a, b, c = 3*q**2, 7*q**6, 6*q**5
        s = (a+c)/(2*(b+c))
        assert 0 < s < 1
        # Replace v3 by v1+v5 to avoid square roots. The original
        # normalized derivative is multiplied by its squared norm.
        norm2 = 2*(1-s)
        matrix = [[QQ(i == j) for j in vertices] for i in vertices]
        matrix[2][2] = norm2
        matrix[0][2] = matrix[2][0] = matrix[2][4] = matrix[4][2] = 1-s
        matrix[0][4] = matrix[4][0] = -s
        value = evaluate(full_derivative(matrix, words), q)
        assert value == -norm2*q**4*squared(q)/(4*(b+c))
        assert expected*value > 0

        # Add width^2 (I+vv^T), activating the seven zero edges.
        v = (1, -2, 3, 5, -7)
        dense = [[matrix[i][j]+width**2*((i == j)+v[i]*v[j]) for j in vertices]
                 for i in vertices]
        assert all(dense[i][j] for i, j in edges)
        # Independent Sylvester test, directly expanding each leading determinant.
        for n in range(1, 6):
            det = sum((-1)**sum(x > y for x, y in combinations(p, 2)) *
                      prod(dense[i][j] for i, j in enumerate(p))
                      for p in permutations(range(n)))
            assert det > 0
        assert expected*evaluate(full_derivative(dense, words), q) > 0
    print("Opposite exact signs on dense rational SPD matrices within 2e-72 of rho.")


if __name__ == "__main__":
    terms = permutation_terms()
    targets = certificate_targets(terms)
    for end in (False, True):
        sizes, cols = columns(end)
        for level in ([9] if end else range(9)):
            check_certificate(level, targets[level], sizes, cols)
    boundary_checks(terms)
    words = insertion_words()
    relabeling_check(words)
    equality_vector_check()
    gram_stress_check(words)
    close_dense_witnesses(words)
