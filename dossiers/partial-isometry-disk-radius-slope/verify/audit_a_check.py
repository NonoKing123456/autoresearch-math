"""Standalone adversarial tests for PROOF_NOTE.md, using only the standard library."""

from fractions import Fraction
from random import Random


def det(matrix):
    """Expand by the sparsest row, without division or a nonsingular-pivot assumption."""
    if len(matrix) == 1:
        return matrix[0][0]
    row = min(range(len(matrix)), key=lambda i: sum(bool(x) for x in matrix[i]))
    rest = matrix[:row] + matrix[row + 1:]
    return sum((-1)**(row + j) * x * det([r[:j] + r[j + 1:] for r in rest])
               for j, x in enumerate(matrix[row]) if x)


def transpose(matrix):
    return [list(row) for row in zip(*matrix)]


def blocks(table):
    return [[x for block in row for x in block[i]] for row in table for i in range(2)]


def adj(matrix):
    return [[x.conjugate() for x in row] for row in transpose(matrix)]


def mixed_det(left, right):
    return det([left[0], right[1]]) + det([right[0], left[1]])


def check_complex():
    rng = Random(301)
    zero = [[0, 0], [0, 0]]
    for trial in range(40):
        b, x, u, y, h, a, f = [
            [[complex(rng.randrange(-2, 3), rng.randrange(-2, 3)) for _ in range(2)]
             for _ in range(2)] for _ in range(7)
        ]
        if trial == 0:
            b[1] = b[0][:]  # The off-circle polynomial factorization includes rank loss.
        v = blocks([[zero, b, zero], [zero, x, u], [zero, y, h]])

        def pencil(m, t):
            return [[vij + t*m[j][i].conjugate() for j, vij in enumerate(row)]
                    for i, row in enumerate(m)]

        for t in (0, -1, 2j, 2-1j):
            assert det(pencil(v, t)) == t*t*det(b)*det(b).conjugate()*det(pencil(h, t))

        c = 8*(trial % 5 - 2)
        first = c*(a[0][0]+a[1][1]) + mixed_det(f, adj(a))
        second = det(a) + c*(f[0][0]+f[1][1])
        positive = [first, second, mixed_det(f, a), det(f)]
        constant = c*c + mixed_det(a, adj(a)) + mixed_det(f, adj(f))
        # z^4 det Q(z) has degree at most eight. Nine integer nodes certify
        # all coefficients on each trial; these Gaussian integers fit in binary64.
        for z in range(-4, 5):
            poly = [[f[i][j]*z**4 + a[i][j]*z**3 + (c if i == j else 0)*z*z
                     + a[j][i].conjugate()*z + f[j][i].conjugate()
                     for j in range(2)] for i in range(2)]
            predicted = constant*z**4 + sum(val*z**(4+k) + val.conjugate()*z**(4-k)
                                              for k, val in enumerate(positive, 1))
            assert det(poly) == predicted


def limiting_jacobian():
    # Exact rational derivative of (14)-(15), with b = sqrt(2)*beta.
    rows = []
    for q in range(1, 6):
        delta = Fraction(q*q+2*q-1, 2)
        rows.append([-2*q*q*delta, -2*delta, -2*q**3, -2*q, -4*q*q, 0, 0])
    rows.extend([[-32, -16, 0, 0, 0, -32, 192], [0, 16, 0, 0, 0, 0, 64]])
    assert det(rows) == -9437184
    return rows


def check_full_pencil(prime, jacobian):
    # Set a=p and work modulo p^8. A single high-precision integer residue
    # then records whether each unscaled determinant is divisible by p^6 or
    # p^2, its scaled limit mod p, and the next digit. Shifting a parameter
    # by p extracts its partial derivative from that next digit.
    modulus = prime**8
    s = next(i for i in range(prime) if (i*i-2) % prime == 0)
    for _ in range(3):
        s = (s - (s*s-2)*pow(2*s, -1, modulus)) % modulus
    assert (s*s-2) % modulus == 0
    eye = [[1, 0], [0, 1]]
    zero = [[0, 0], [0, 0]]

    def plus(left, right, factor=1):
        return [[(x + factor*y) % modulus for x, y in zip(l, r)]
                for l, r in zip(left, right)]

    def product(left, right):
        return [[sum(x*y for x, y in zip(row, col)) % modulus for col in zip(*right)]
                for row in left]

    def root(gram):
        # For G divisible by p^2, the binomial series of sqrt(I-G) stops
        # after G^3 modulo p^8. This selects the branch taking I at a=0.
        assert all(x % prime**2 == 0 for row in gram for x in row)
        square = product(gram, gram)
        value = plus(eye, gram, -pow(2, -1, modulus))
        value = plus(value, square, -pow(8, -1, modulus))
        value = plus(value, product(gram, square), -pow(16, -1, modulus))
        assert product(value, value) == plus(eye, gram, -1)
        return value

    def scaled_values(params):
        h, g, m, ell, n, beta, d = params
        a = prime
        z = [[a*h, a*s*beta], [0, a*g]]
        y = [[a*a*m, 4*a], [a**3*n, a*a*ell]]
        u = root(product(transpose(z), z))
        inv_det = pow(det(u), -1, modulus)
        minus_inverse = [[-u[1][1]*inv_det, u[0][1]*inv_det],
                         [u[1][0]*inv_det, -u[0][0]*inv_det]]
        x = product(minus_inverse, product(transpose(z), y))
        b = root(plus(product(transpose(x), x), product(transpose(y), y)))
        v = blocks([[zero, b, zero], [zero, x, u], [zero, y, z]])
        values = []
        nodes = [(a*i*pow(s, -1, modulus) % modulus, 6) for i in range(5)]
        for node, order in nodes + [(1, 2), (-1, 2)]:
            scalar = a*(1+node*node) + (s+2*a*d)*node
            full = [[((scalar if i == j else 0) - v[i][j] - node**2*v[j][i]) % modulus
                     for j in range(6)] for i in range(6)]
            value = det(full) % modulus
            assert value % a**order == 0
            values.append(value // a**order)
        return values

    base = [4, 0, -5, -1, 1, 4, 1]
    reference = scaled_values(base)
    assert all(v % prime == 0 for v in reference)
    for j in range(7):
        shifted = base[:]
        shifted[j] += prime
        for i, (new, old) in enumerate(zip(scaled_values(shifted), reference)):
            change = new-old
            expected = Fraction(jacobian[i][j])
            assert (change*expected.denominator - prime*expected.numerator) % prime**2 == 0

    # Break the limiting equations deliberately and test their values away
    # from the common root, including the case n=b=d=0.
    rng = Random(prime)
    trials = [[1, 3, 5, 7, 0, 0, 0]] + [
        [rng.randrange(-7, 8) for _ in base] for _ in range(12)
    ]
    half = pow(2, -1, prime)
    for params in trials:
        h, g, m, ell, n, beta, d = params
        predicted = []
        for q in range(1, 6):
            delta = half*(q*q+2*q-1)
            w = q*(2*q-1)
            predicted.append((w-delta*h-q*m)*(w-delta*g-q*ell) - 4*q*q*n)
        for t in (1, -1):
            predicted.append((8*d+2*t*(4-h))*(8*d+2*t*(4-g)) - 2*(t*beta+4)**2)
        assert all((v-e) % prime == 0 for v, e in zip(scaled_values(params), predicted))


def check_support():
    # Remove sqrt(2) by diagonal similarity. Clear Laurent denominators to get
    # a polynomial of degree at most eight for det Q and at most four for trace.
    for z in map(Fraction, (-4, -3, -2, -1, 1, 2, 3, 4, 5)):
        q = [[8, -4*z*(1+z)], [-8*(1+1/z)/z, 8+4*(z+1/z)]]
        assert det(q) == 0
        assert q[0][0] + q[1][1] == 16+4*(z+1/z)
        if z == -1:
            assert q == [[8, 0], [0, 0]]


if __name__ == "__main__":
    check_complex()
    print("Off-circle block factorization and all Fourier coefficients passed on 40 complex trials.")
    rows = limiting_jacobian()
    for prime in (1009, 2017):
        check_full_pencil(prime, rows)
    print("Full 6x6 pencils verified the scaling and all 49 Jacobian entries modulo 1009 and 2017.")
    print("Exact Jacobian determinant in b/sqrt(2) coordinates:", det(rows))
    check_support()
    print("Limiting determinant vanishes identically; minimum limiting trace is 8.")
