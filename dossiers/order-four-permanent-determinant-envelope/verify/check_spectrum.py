"""Exact finite checks of the product bound and equality in Lemma 5."""

from itertools import combinations_with_replacement
from math import prod


def check(values):
    # Homogeneity allows arbitrary positive spectra. Multiply each entry
    # by four so its mean m and variance D are both integers.
    a, b, c, d = sorted(values)
    m = sum(values)
    D = 4 * sum(x*x for x in values) - m*m
    assert a > 0 and D >= 0
    # For q^2 = D/3, three times (m-q)^3(m+3q) equals
    # 3m^4 - 6m^2 D - D^2 + 8mD sqrt(D/3).
    residual = 3 * 4**4 * prod(values) - 3*m**4 + 6*m*m*D + D*D
    gap = 64*m*m*D**3 - 3*residual**2
    if residual >= 0 and gap < 0:
        raise AssertionError(("product bound", values))
    equality = residual >= 0 and gap == 0
    # Include the zero-variance endpoint and distinguish a single
    # large eigenvalue from a single small one.
    if equality != (a == b == c):
        raise AssertionError(("equality criterion", values))
    return equality


def main():
    cases = equalities = 0
    for spectrum in combinations_with_replacement(range(1, 33), 4):
        equalities += check(spectrum)
        cases += 1
    for k in (10**12, 10**50, 10**100):
        for spectrum in combinations_with_replacement((1, k-1, k, k+1, k*k), 4):
            equalities += check(spectrum)
            cases += 1
    print(f"PASS: {cases} exact spectral checks, including {equalities} equalities.")


if __name__ == "__main__":
    main()
