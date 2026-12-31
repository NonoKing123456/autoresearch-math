"""Independent audit of the planar endpoint. Run with python -I -S.

For the finite-amplitude tests we propagate ordinary input monomials, cube
the field, integrate the resulting polynomial in space, and take the square
root before integrating in time. No Taylor coefficients enter that calculation.
"""
from collections import defaultdict
from fractions import Fraction
from math import comb, cos, expm1, factorial, fsum, log1p, pi, sin, sqrt
from random import Random


def require_close(actual, expected, tolerance):
    if not abs(actual - expected) <= tolerance:
        raise AssertionError((actual, expected, tolerance))


def mode(p, q):
    # Unnormalized circular oscillator via repeated applications of z - d/dzbar.
    terms = {(0, q): 1}
    for _ in range(p):
        raised = defaultdict(int)
        for (a, b), c in terms.items():
            raised[a + 1, b] += c
            if b:
                raised[a, b - 1] -= b * c
        terms = raised
    return terms


def spectrum_check():
    null = set()
    positives = []
    for n in range(1, 8):
        for p in range(n + 1):
            q = n - p
            terms = mode(p, q)
            norm2 = factorial(p) * factorial(q)
            moment = lambda k: Fraction(factorial(k), 3 ** k)
            mean = sum(c * moment(a) for (a, b), c in terms.items() if a == b)
            energy = sum(c * e * moment(a + j)
                         for (a, b), c in terms.items()
                         for (i, j), e in terms.items() if a + j == b + i)
            value = Fraction(3, 2) - Fraction(9, 4 * norm2) * (2 * energy - mean**2)
            if value == 0:
                null.add((p, q))
            else:
                positives.append((value, (p, q)))
    assert null == {(1, 0), (0, 1), (1, 1), (2, 1), (1, 2)}
    assert min(positives) == (Fraction(1, 9), (2, 2))
    # Integrate (5 + 4 cos t)^4 / 3^8 independently, using cosine moments.
    tail = sum(Fraction(comb(4, k) * 5**(4-k) * 4**k * comb(k, k//2),
                        3**8 * 2**k) for k in (0, 2, 4))
    assert tail == Fraction(1921, 6561)
    assert Fraction(3, 2) - Fraction(9, 2) * tail > Fraction(1, 9)


def propagated_mode(p, q):
    """Each key is (time frequency, z power, zbar power) after dividing by Ug.

    The free Gaussian kernel shifts z to eta*z, eta=exp(-i theta).
    A contraction of z and zbar contributes 2it/(1+it) = 1-eta^2.
    Expand the contraction factor as a polynomial before integrating.
    """
    output = defaultdict(int)
    for (a, b), c in mode(p, q).items():
        for j in range(min(a, b) + 1):
            pairs = comb(a, j) * comb(b, j) * factorial(j)
            for k in range(j + 1):
                output[a+b-2*j+2*k, a-j, b-j] += c * pairs * (-1)**k * comb(j, k)
    norm = sqrt(factorial(p) * factorial(q))
    return {key: c / norm for key, c in output.items() if c}


def multiply(left, right):
    out = defaultdict(complex)
    for (n, a, b), c in left.items():
        for (m, i, j), e in right.items():
            out[n+m, a+i, b+j] += c * e
    return out


def time_series(data):
    field = {(0, 0, 0): 1.0}
    for (p, q), c in data.items():
        for key, e in propagated_mode(p, q).items():
            field[key] = field.get(key, 0) + c * e
    cube = multiply(multiply(field, field), field)
    # Angular orthogonality followed by exact radial moments of the cube's norm.
    blocks = defaultdict(list)
    for (n, a, b), c in cube.items():
        if c:
            blocks[a-b].append((n, a, b, c))
    coeffs = defaultdict(list)
    for terms in blocks.values():
        for n, a, b, c in terms:
            for m, i, j, e in terms:
                if n >= m:
                    coeffs[n-m].append(c * e.conjugate() * (factorial(a+j) / 3**(a+j)))
    # Constant 1 is removed before summing to retain small norm changes.
    coeffs[0].append(-1)
    return {k: complex(fsum(z.real for z in values), fsum(z.imag for z in values))
            for k, values in coeffs.items()}


def quotient(data, samples=128):
    coeffs = time_series(data)
    const = coeffs.pop(0)
    require_close(const.imag, 0, 1e-12)
    increments = []
    for j in range(samples):
        theta = 2*pi*j / samples
        u = const.real + 2 * fsum(c.real*cos(k*theta) + c.imag*sin(k*theta)
                                  for k, c in coeffs.items())
        increments.append(u / (1 + sqrt(1 + u)))
    delta2 = fsum(abs(c)**2 for c in data.values())
    excess_mass = expm1(1.5 * log1p(delta2))
    return (excess_mass - fsum(increments)/samples) * sqrt(1 + delta2) / delta2**2


def family(s, alpha, beta, residual):
    # Input and prediction are specified here only. quotient() sees mode data.
    correction = {(4, 2): 11*sqrt(3)*alpha**2/19,
                  (2, 4): 11*sqrt(3)*beta**2/19, (3, 3): 7*alpha*beta/5}
    for k, c in residual.items():
        correction[k] = correction.get(k, 0) + c
    data = {k: s*s*c for k, c in correction.items() if c}
    data.update({(2, 1): s*alpha, (1, 2): s*beta})
    return data


def audit_families():
    rng = Random(411782)
    directions = [(1, 0), (0, 1j), (1/sqrt(2), 1j/sqrt(2))]
    for _ in range(4):
        a, b = [complex(rng.gauss(0, 1), rng.gauss(0, 1)) for _ in range(2)]
        length = sqrt(abs(a)**2 + abs(b)**2)
        directions.append((a/length, b/length))
    eigenvalues = {(2, 2): 1/9, (3, 3): 5/27, (2, 4): 19/27,
                   (4, 2): 19/27, (0, 3): 4/3, (8, 0): 1.5 - 4.5/3**8}
    errors = []
    for index, (a, b) in enumerate(directions):
        residual = {} if index < 3 else {
            k: complex(rng.uniform(-.35, .35), rng.uniform(-.35, .35))
            for k in eigenvalues}
        expected = 43/342 + (1844/2565)*abs(a*b)**2
        expected += sum(eigenvalues[k]*abs(c)**2 for k, c in residual.items())
        observations = []
        for s in (1/32, 1/64, 1/128):
            positive = family(s, a, b, residual)
            plus = quotient(positive)
            require_close(plus, quotient(positive, 257), 2e-9)
            minus = quotient(family(-s, a, b, residual))
            observations.append((plus + minus)/2)
        # Eliminate the O(s^2) and O(s^4) biases of the even part.
        coarse, fine = [(4*y-x)/3 for x,y in zip(observations, observations[1:])]
        estimate = (16*fine - coarse)/15
        require_close(estimate, expected, 4e-7)
        errors.append(abs(estimate - expected))

    # Pure transverse, pure kernel, and a transverse component larger than s^2.
    for t in (1/64, 1/128):
        require_close(t**2 * quotient({(2, 2): 1j*t}), 1/9, 2*t**2)
        require_close(quotient({(2, 1): t}), 5/6, 3*t**2)
        # Along r=s the quotient diverges as (1/9)/(4*s^2).
        require_close(t**2 * quotient({(2, 1): t, (2, 2): t}), 1/36, 2*t**2)
    return max(errors)


if __name__ == '__main__':
    spectrum_check()
    error = audit_families()
    print("Exact low-degree Hessian and tail bound verified. Seven finite-amplitude")
    print(f"families and three boundary paths passed. Max quartic error {error:.2g}.")
