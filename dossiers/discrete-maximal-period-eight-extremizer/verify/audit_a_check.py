"""Independent exact tests for the period-eight extremizer. Uses the standard library."""
from fractions import Fraction
from itertools import accumulate, product
from math import factorial, lcm

W = (1, 1, 1, 0, 0, 1, 0, 0)
ORDERS = (1, 32, 64, 96)


def periodic_max(word):
    # Enumerate even intervals wrapping around the circle several times.
    p = len(word)
    prefix = list(accumulate(word * 5, initial=0))
    profile = []
    for n in range(p, 2 * p):
        best_num, best_den = 0, 1
        for start in range(n - p + 1, n + 1):
            # For a fixed start residue, shifting a more distant start by p
            # yields a convex combination with the mean. The mean is available.
            for stop in range(n + 1, n + 3 * p + 1):
                count = prefix[stop] - prefix[start]
                length = stop - start
                if count * best_den > best_num * length:
                    best_num, best_den = count, length
        profile.append(Fraction(best_num, best_den))
    return profile


def differences(values, periodic):
    return [b - a for a, b in zip(values, values[1:] + (values[:1] if periodic else []))]


def energies(values, periodic, orders):
    # Use a common scale so every repeated difference is an integer.
    scale = lcm(*(v.denominator for v in values))
    current = [int(v * scale) for v in values]
    result = {}
    for order in range(1, max(orders) + 1):
        current = differences(current, periodic)
        if order in orders:
            result[order] = Fraction(sum(x * x for x in current), scale * scale)
    return result


def periodic_ratios(word):
    num = energies(periodic_max(word), True, ORDERS)
    den = energies(word, True, ORDERS)
    return {k: num[k] / den[k] for k in ORDERS}


def check_cited_lower_bound():
    # Work with 12*Mw to remove the 1/144 from the squared comparison.
    output = [12 * x for x in periodic_max(W)]
    assert sum(output[::2]) - sum(output[1::2]) == -2
    assert sum(W[::2]) == sum(W[1::2])
    # At frequencies 3 and 5, z^4 = -1 and z^2 is purely imaginary.
    pair_mass = []
    for values in (W, output):
        a, b, c, d = (values[i] - values[i + 4] for i in range(4))
        assert b == d == 0
        pair_mass.append(2 * (a*a + c*c))
    assert pair_mass == [4, 64]
    remainder = 8 * sum(x*x for x in W) - sum(W)**2 - pair_mass[0]
    assert remainder == 12
    # Set A=R^2=2+sqrt(2). After multiplying the input energy by (4/A)^k,
    # its top pair contributes 4*4^k, exactly paid by the output alternating
    # coefficient. Its remainder is <= 12*(8/A)^k, paid by the output pair
    # 64*A^k since A^2 > 9 > 8. This certifies the cited bound for every k>=1.


def check_competitors(reference):
    counts = dict.fromkeys(ORDERS, 0)
    tested = 0
    for p in range(2, 14):
        for word in product((0, 1), repeat=p):
            # Exactly one representative up to translation and primitive period.
            if any(word >= word[i:] + word[:i] for i in range(1, p)):
                continue
            ratios = periodic_ratios(word)
            for k in ORDERS:
                counts[k] += ratios[k] > reference[k]
                if k >= 32:
                    assert ratios[k] <= reference[k], (word, k, ratios[k], reference[k])
            tested += 1
    assert counts[1] > 0
    print(f"Checked {tested} nonconstant primitive necklaces through period 13.")
    print(f"Strict improvements over the benchmark by order: {counts}")


def finite_max(n, points):
    # Every interval with positive mass has a first and last occupied site.
    # Shorten it to the hull of those sites and n. Conversely each such hull
    # contains at least the counted sites, so maximizing these quotients is exact.
    if n <= points[0]:
        return max(Fraction(i + 1, v - n + 1) for i, v in enumerate(points))
    if n >= points[-1]:
        return max(Fraction(len(points) - i, n - v + 1) for i, v in enumerate(points))
    if n in points:
        return Fraction(1)
    return max(Fraction(j - i + 1, max(n, b) - min(n, a) + 1)
               for i, a in enumerate(points) for j, b in enumerate(points) if j >= i)


def finite_energy_check(points, reference):
    orders = ORDERS[1:]
    m = points[-1]
    mass = len(points)
    # At distance d from the hull, the full-set interval beats every
    # competitor missing a point if d+1 >= (mass-1)*m.
    radius = max((mass - 1) * m, 2 * max(orders), 1)
    box = range(-radius - max(orders), m + radius + max(orders) + 1)
    out = energies([finite_max(n, points) for n in box], False, orders)
    den = energies([int(n in points) for n in box], False, orders)
    z = m + radius + 1
    for k in orders:
        # Every omitted stencil is on a reciprocal tail. In order from the
        # nearest site to the farthest, the absolute difference is
        # mass*k!/(v*(v+1)*...*(v+k)) for some v >= z. Bound the square sum
        # on each side by its first term plus the decreasing-function integral.
        exponent = 2 * k + 2
        tail = 2 * (mass * factorial(k)) ** 2 * (
            Fraction(1, z**exponent) + Fraction(1, (exponent - 1) * z**(exponent - 1)))
        assert out[k] + tail < reference[k] * den[k], (points, k)


def main():
    check_cited_lower_bound()
    reference = periodic_ratios(W)
    check_competitors(reference)
    finite_energy_check((0,), reference)
    tested = 1
    for width in range(1, 10):
        for inside in product((0, 1), repeat=width - 1):
            points = (0,) + tuple(i for i, x in enumerate(inside, 1) if x) + (width,)
            finite_energy_check(points, reference)
            tested += 1
    print(f"Certified full-line comparisons for {tested} finite sets at orders {ORDERS[1:]}.")


if __name__ == "__main__":
    main()
