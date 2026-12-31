"""Exact arithmetic checks for PROOF_NOTE.md. Requires only Python 3."""
from fractions import Fraction as F


def crossing_sum(x, n):
    a = (3 - x) / 4
    term, total = F(1), -x
    for j in range(1, n + 1):
        term *= x * (j - 1 + a) / (j * j)
        total += (2 * j - x) * term
    return total, (2 * n - x) * term


def radial_energy(m, terms):
    # Coefficients in x at energy x(x-1), from integrating monomials.
    c0 = c1 = c2 = F(0)
    for p, u in terms.items():
        for q, v in terms.items():
            c0 += u * v * F(p * q + m * m, p + q)
            c1 += u * v * F(1 - 2 * m, p + q + 2)
            c2 += u * v * (F(1, p + q + 4) - F(1, p + q + 2))
    return c0, c1, c2


def main():
    lo, hi = F(192, 100), F(193, 100)
    left, _ = crossing_sum(lo, 10)
    right, last = crossing_sum(hi, 10)
    assert left > F(49, 10000)
    assert right < -F(83, 10000) and 0 < last < F(2, 10000)
    assert F(2, 11) * (1 + F(2, 18)) < F(1, 4)
    print("S10 at endpoints and last upper term:", float(left), float(right), float(last))
    # For 1 < x < 2 the positive tail beyond j >= 10 is below last/3.
    b_lo, b_hi = F("3.847538710015"), F("3.847538710017")
    lower_sum, _ = crossing_sum(b_lo/2, 24)
    upper_sum, upper_term = crossing_sum(b_hi/2, 24)
    assert lower_sum > 0 and upper_sum + upper_term/3 < 0
    print(float(b_lo), "< beta_0 <", float(b_hi))

    c0, c1, c2 = radial_energy(3, {3: 2, 5: -1})
    assert (c0, c1, c2) == (F(17, 5), -F(11, 12), -F(19, 420))
    assert c0 + lo * c1 + lo**2 * c2 < F(149, 100)
    assert 1 + hi / 2 + hi**2 / 6 - lo * (lo - 1) / 4 < F(11, 5)
    assert -lo + hi / 5 + hi**2 / 12 - lo * (lo - 1) / 10 < -F(13, 10)
    assert hi + hi**2 / 8 < 3
    for p in range(1, 101):
        for m in (-p, p):
            assert radial_energy(m, {p: 1}) == (
                p, F(1 - 2 * m, 2 * p + 2), F(1, 2 * p + 4) - F(1, 2 * p + 2)
            )
    for k in range(2, 1001):
        bp = F(149, 100) if k == 2 else k - F(3, 10)
        bm = F(11, 5) if k == 2 else F(k + 2)
        margin = (lo - 1) / 2 * ((k + 1)**2 / bp + (k - 1)**2 / bm) - (1 + hi)
        assert margin > F(1, 20)
        assert (lo - 1) * margin > 2 * F("0.023")
        if k <= 4:
            print("k =", k, "lower bound on bracket in (7) divided by a =", margin)
    print("All checks passed.")


if __name__ == "__main__":
    main()
