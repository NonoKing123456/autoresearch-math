"""Exact finite checks of the character and Euler factor identities in Appendix B."""

from collections import Counter
from fractions import Fraction
from math import comb, gcd


def characters(b, units):
    # Values are arguments in turns, so multiplication is addition modulo 1.
    table = [{1 % b: Fraction(0)}]
    for u in units:
        if u in table[0]:
            continue
        powers = [1 % b]
        while powers[-1] * u % b not in table[0]:
            powers.append(powers[-1] * u % b)
        r = len(powers)
        end = powers[-1] * u % b
        expanded = []
        for chi in table:
            for j in range(r):
                angle = (chi[end] + j) / r
                expanded.append({
                    v * power % b: (value + i * angle) % 1
                    for v, value in chi.items()
                    for i, power in enumerate(powers)
                })
        table = expanded
    return table


def check(b):
    units = [a for a in range(b) if gcd(a, b) == 1]
    h = len(units)
    table = characters(b, units)
    assert len({tuple(c[a] for a in units) for c in table}) == len(table) == h
    for a in units:
        f = next(j for j in range(1, h + 1) if pow(a, j, b) == 1 % b)
        assert h % f == 0
        assert Counter(c[a] for c in table) == {Fraction(j, f): h // f for j in range(f)}
        for c in table:
            assert all(c[a * v % b] == (c[a] + c[v]) % 1 for v in units)

        # If Z_p(X) is the local series, the coefficient of X^j in
        # X Z_p'(X)/Z_p(X) is h when a^j is the identity and zero otherwise.
        coeff = [1]
        for k in range(1, 2 * h + 1):
            total = h * sum(coeff[k - j] for j in range(1, k + 1)
                            if pow(a, j, b) == 1 % b)
            expected = comb(h // f + k // f - 1, k // f) if k % f == 0 else 0
            assert total == k * expected
            coeff.append(total // k)
        assert coeff[h] >= 1 and coeff[2 * h] >= 1


if __name__ == "__main__":
    for modulus in range(1, 33):
        check(modulus)
    print("Character tables and local series passed for all moduli 1 through 32.")
