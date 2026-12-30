"""Deterministic checks for PROOF_NOTE.md. Run with Python 3, standard library only."""
from fractions import Fraction as F
from itertools import accumulate, permutations, product
from math import hypot, isclose
from decimal import Decimal


def hull_length(xs, sign):
    # Upper hull of the signed walk. Keep strictly decreasing slopes.
    stack = []
    for dx in xs:
        stack.append((1, sign * dx))
        while len(stack) >= 2:
            a, b = stack[-2]
            c, d = stack[-1]
            if b * c > a * d:
                break
            stack[-2:] = [(a + c, b + d)]
    return sum(hypot(a, b) for a, b in stack)


def support_integral(xs, sign):
    # Partition by ALL positive line intersections, independently of the hull.
    y = [sign * s for s in accumulate(xs, initial=0)]
    cuts = sorted({0} | {F(y[j] - y[i], j - i) for j in range(len(y))
                         for i in range(j) if y[j] > y[i]})
    total = 0.0
    for lo, hi in zip(cuts, cuts[1:]):
        mid = (lo + hi) / 2
        k = max(range(len(y)), key=lambda i: y[i] - mid * i)
        # Primitive of (y[k]-a*k)/(1+a*a)**1.5
        total += (y[k] * hi + k) / hypot(1, hi) - (y[k] * lo + k) / hypot(1, lo)
    return total  # after the last intersection H=0


def check_paths():
    count = 0
    for n in range(1, 7):
        for xs in product((-3, 0, 2), repeat=n):
            for sign in (-1, 1):
                expected = hull_length(xs, sign)
                got = n + support_integral(xs, sign) + support_integral(xs[::-1], -sign)
                assert abs(got - expected) < 1e-11, (xs, sign, got, expected)
            count += 1
    print("Both support identities passed for", count, "paths.")


def cycles_length(xs, perm):
    remaining = set(range(len(xs)))
    total = 0.0
    while remaining:
        i = min(remaining)
        width = height = 0
        while i in remaining:
            remaining.remove(i)
            width += 1
            height += xs[i]
            i = perm[i]
        total += hypot(width, height)
    return total


def check_cycles():
    for xs in ((0,), (1, 1, 1), (-2, -2, 0, 0, 2, 2), (-11, -4, 1, 2, 6, 9, 17)):
        lengths = sorted(cycles_length(xs, p) for p in permutations(range(len(xs))))
        for sign in (-1, 1):
            values = sorted(hull_length(p, sign) for p in permutations(xs))
            assert all(isclose(v, w, rel_tol=1e-13) for v, w in zip(lengths, values))
    print("Cycle and hull length multisets agree for both signs.")


def check_images():
    # Extract the coefficients directly from the bridge density ratio.
    for a in map(F, ("1/101", "1/2", "1", "3/2", "99")):
        def exponent(x, y, j, reflected):
            ell = x + y
            time = ell / (1 + a)
            z = a * time
            shift = z + (y if reflected else -y) + 2 * j * ell
            return (shift**2 - (z - y)**2) / (4 * time)

        def integrated(j, reflected):
            c = exponent(1, 0, j, reflected)
            d = exponent(0, 1, j, reflected)
            assert exponent(3, 7, j, reflected) == 3*c + 7*d
            assert c > 0 and d > 0
            return 1 / (c * d)

        assert exponent(3, 7, 0, False) == 0
        assert exponent(3, 7, 0, True) == 7*a
        assert exponent(3, 7, -1, True) == 3
        first = integrated(1, False) + integrated(-1, False) - 1/a
        assert first == 1/(2+a) - 2/(1+2*a)
        for k in range(2, 41):
            assert integrated(k, False) == 1/(k*k*(k+(k+1)*a)*(k-1+k*a))
            assert integrated(-k, False) == 1/(k*k*(k+(k-1)*a)*(k+1+k*a))
            assert integrated(k-1, True) == 1/(k*(k-1)*(k-1+k*a)**2)
            assert integrated(-k, True) == 1/(k*(k-1)*(k+(k-1)*a)**2)
    print("Bridge exponents, cancellation and rational functions passed.")


SCALE = 10**24


def log_bounds(q):
    # Log(q/(q-1)), u = 1/(2q-1). Endpoints in units of 1/SCALE.
    d = 2*q - 1
    power = d
    low = 0
    for i in range(20):
        low += (2*SCALE) // ((2*i+1)*power)
        power *= d*d
    rem_den = 41*power*(d*d-1)
    rem_upper = (2*SCALE*d*d + rem_den - 1) // rem_den
    return low, low + 20 + rem_upper


def check_coefficient():
    n = 10000
    low, high = log_bounds(2)
    low, high = 3*SCALE//2 - high, 3*SCALE//2 - low
    for k in range(2, n+1):
        q = k*k
        l, h = log_bounds(q)
        den = q*(k-1)**2
        low += l//q - (SCALE + den - 1)//den
        high += (h + q - 1)//q - SCALE//den
    # All omitted summands are negative with absolute tail <= 4/(3*n**3).
    low -= (4*SCALE + 3*n**3 - 1)//(3*n**3)
    assert F("0.60964943550") < F(low, SCALE) < F(high, SCALE) < F("0.60964943552")
    print("Perimeter coefficient in", Decimal(low)/SCALE, "to", Decimal(high)/SCALE)


if __name__ == "__main__":
    check_paths()
    check_cycles()
    check_images()
    check_coefficient()
