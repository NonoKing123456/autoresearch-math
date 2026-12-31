"""Exact finite checks for PROOF_NOTE.md. Uses only Python's standard library."""

from fractions import Fraction as Q
from math import comb, factorial, isqrt, prod


def degree_bounds():
    print("k, product bound, maximizing m, ceiling(1000 * ratio)")
    for k in range(3, 13):
        h = k - 1
        L = Q(h**h, k**k)
        if k <= 4:
            M = Q(k - 2, k)**k
        else:
            bounds = []
            for i in range(2, k // 2 + 1):
                t = min(Q(1, 2), Q(i, k + 1 - i))
                b = t**i * (1 - t)**(k + 1 - 2*i)
                if (k, i) == (6, 3):
                    b = max(Q(1, 32), Q(1, 256))
                bounds.append(b)
            M = max(bounds)
        A, m = max((comb(m, k) * Q(k - 2, m)**(2*k), m)
                   for m in range(k, 2*k + 1))
        ratio = M**(k - 2) * A / L**k
        assert M < L and ratio < Q(1, 2)
        print(k, M, m, -(-1000 * ratio // 1))
    e_hi = Q(11, 4)
    assert 13 * e_hi * Q(4, 5) / 12**2 < Q(1, 5)
    assert (13 * e_hi)**2 / 2**15 < Q(1, 25)
    assert 13 * e_hi**14 / 5**12 < 1


def split_bounds():
    assert 24*Q(2, 5)**3 + 24*Q(2, 5)**7 < 3
    assert Q(3, 2)**10 < Q(2, 3)**2 * Q(27, 10)**5
    for h in range(4, 8):
        R = Q(4 * (h - 1)**(h - 1), h**h)
        upper = [188, 53, 14, 200][h-4]
        assert Q(comb(2*h, h+1), h) * R**(h+1) < Q(upper, 1000)
    assert R < Q(1, 4)
    lam = 6 * Q(3, 7)**5
    variance_bound = 5 * lam * (1 + lam) / (1 - lam)**3
    assert variance_bound == Q(2237883142950, 3616098553549)
    assert variance_bound < Q(619, 1000) < Q(4, 5)
    print("Uniform bound on d Var(I):", variance_bound)
    for h in range(2, 30):
        d = h + 1
        for j in range(2, h + 1):
            for i in range(1, j):
                assert comb(h, j)*comb(d*j, d*i) > comb(h, i)*comb(h, j-i)


def coefficients(h, d, s):
    return [comb(h, i)*prod(s-i-j for j in range(d*i)) // factorial(d)**i
            for i in range(h+1)]


def value(h, d, n, s):
    a = coefficients(h, d, s)
    b = coefficients(h, d, n-s)
    return sum(a[i]*b[h+1-i] for i in range(1, h+1))


def derivative(h, d, n, s):
    """Evaluate Q_n'(s) exactly by the product rule, including zero factors."""
    total = 0
    for i in range(1, h+1):
        j = h+1-i
        term, slope = comb(h, i)*comb(h, j), 0
        for start, count, sign in ((s-i, d*i, 1), (n-s-j, d*j, -1)):
            for a in range(count):
                slope = slope*(start-a) + sign*term
                term *= start-a
        total += slope
    return total


def regular_splits():
    n = 4000
    for h, d in [(2, 4), (3, 4), (4, 5), (5, 6), (6, 9), (8, 9), (12, 13)]:
        # Locate a derivative sign change near the predicted maximum.
        lo = n // (2*(h+1))
        hi = n//2-1 if h < 4 else 3*n//(2*(h+1))
        assert derivative(h, d, n, lo) > 0 > derivative(h, d, n, hi)
        while hi-lo > 1:
            mid = (hi+lo)//2
            if derivative(h, d, n, mid) > 0:
                lo = mid
            else:
                hi = mid
        values = {s: value(h, d, n, s) for s in range(h, n//2+1)}
        best = max(values.values())
        winners = {s for s, v in values.items() if v == best}
        assert winners <= {lo, hi}
        print((h, d), "at n =", n, "bracket =", (lo, hi), "winners =", winners)


def exact_splits():
    # Check the two highest coefficients in the special case by interpolation
    # in the scaling variable m along several rational rays (s,n)=(am,bm).
    for a, b in [(1, 2), (1, 3), (2, 5), (3, 10), (4, 11)]:
        row = [108 * value(2, 3, b*m, a*m) for m in range(2, 12)]
        for _ in range(8):
            row = [y-x for x, y in zip(row, row[1:])]
        c9 = Q(row[1]-row[0], factorial(9))
        c8 = Q(row[0], factorial(8)) - 9*(2+4)*c9
        t = Q(a*(b-a), b*b)
        assert c9 == b**9*t**3*(1-3*t)
        assert c8 == b**8*(-6*t**2-3*t**3+42*t**4)
    for n in (100, 501, 1000, 10001, 100000):
        best = max((value(2, 3, n, s), s) for s in range(2, n//2+1))
        gaps = [n-2*s for s in range(2, n//2+1) if value(2, 3, n, s) == best[0]]
        print("n =", n, "maximizing imbalances =", gaps, "floor(sqrt(5n)) =", isqrt(5*n))
        assert all(abs(g-isqrt(5*n)) <= 2 for g in gaps)


if __name__ == "__main__":
    degree_bounds()
    split_bounds()
    regular_splits()
    exact_splits()
