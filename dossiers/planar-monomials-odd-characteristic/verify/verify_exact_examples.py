"""Exact cross-checks for the prime-field reduction and inverse-column audit."""
from fractions import Fraction as F
from itertools import product
from math import gcd


def require(condition, detail):
    if not condition:
        print(detail, flush=True)
        raise SystemExit(1)


def prime(n):
    factor = 2
    while factor * factor <= n:
        if n % factor == 0:
            return False
        factor += 1
    return n > 1


def verify_prime_fields():
    fields = 0
    quadratic_collisions = 0
    tested = 0
    for p in range(5, 67):
        if not prime(p):
            continue
        planar = []
        for d in range(1, p):
            powers = [pow(x, d, p) for x in range(p)]
            image = {(powers[(x + 1) % p] - powers[x]) % p for x in range(p)}
            if len(image) == p:
                planar.append(d)
            tested += 1
        require(planar == [2], f"Unexpected prime-field exponents at {p}: {planar}")
        if p % 4 == 3:
            squares = {x * x % p for x in range(1, p)}
            consecutive = sum((x + 1) % p in squares for x in squares)
            require(4 * consecutive == p - 3, f"Consecutive squares count failed at {p}")
            quadratic_collisions += 1
        fields += 1
    print(f"Prime-field exhaustion: {fields} fields, {tested} exponents, only exponent 2 planar")
    print(f"Consecutive nonzero square count checked at {quadratic_collisions} primes")


def convolution(a, b):
    n = len(a)
    return tuple(sum((a[j] * b[(i - j) % n] for j in range(n)), F(0)) for i in range(n))


def frac(t):
    return t % 1


def verify_examples():
    b = (-2, 2, 0, -1, 2, -1, 0, 2, -2, 1, 1)
    a = tuple(F(entry, 2) for entry in (-1, -1, -1, -1, 1, 1, 1, -1, 1, 1, 1))
    n = len(b)
    require(convolution(b, a) == (1,) + (0,) * (n - 1), "Incorrect inverse convolution")
    profiles = (
        ((3, 3, 1, 1, 3, 1, 1, 1, 1, 1, 1), F(1, 32), F(0), F(367, 64)),
        (tuple(F(101 if i in {0, 4, 8, 9, 10} else 1, 100) for i in range(n)),
         F(21, 100), F(1, 2), F(119269, 20000)),
    )
    for v, t, shift, expected in profiles:
        x = tuple(frac(shift - t * entry) for entry in convolution(a, v))
        image = tuple(map(frac, convolution(b, x)))
        require(all(0 < entry < 1 for entry in x + image), f"Boundary witness: {x}, {image}")
        gain = sum(image, F(0)) - sum(x, F(0))
        require(gain == expected and gain > F(n, 2), f"Unexpected gain {gain}")
        print(f"Exact degree-{n} circulant witness gain={gain}")


def verify_comparisons():
    for n in (3, 5, 7):
        for denominator in (2, 4):
            half = denominator // 2
            full = proper = pairs = 0
            for prefix in product(range(-half, half + 1), repeat=n - 1):
                last = half - sum(prefix)
                if abs(last) > half:
                    continue
                numerators = prefix + (last,)
                negative = {i for i, entry in enumerate(numerators) if entry == -half}
                positive = {i for i, entry in enumerate(numerators) if entry == half}
                if not negative or len(negative) >= len(positive):
                    continue
                shifts = [{(i + k) % n for i in negative} for k in range(n)]
                complementary = [k for k in range(1, n) if shifts[k] <= positive]
                if not complementary:
                    continue
                boundary = positive | negative
                if len(boundary) == n:
                    for k in complementary:
                        shifted_sum = [entry + numerators[(i - k) % n]
                                       for i, entry in enumerate(numerators)]
                        require(sorted(shifted_sum) == [0] * (n - 1) + [denominator],
                                f"Invalid summed columns for {numerators}, {k}")
                    full += 1
                    continue

                proper += 1
                permitted = {k for k in range(n) if shifts[k] <= boundary}
                offenders = [(h, k) for h in permitted for k in permitted
                             if (h - k) % n not in permitted]
                require(bool(offenders), f"No pair violating closure for {numerators}")
                # Select a rational perturbation smaller than the minimum grid spacing.
                eta = F(1, 4 * denominator)
                for h, k in offenders:
                    row_values = [F(numerators[(i - h) % n], denominator)
                                  + (1 + eta) * F(numerators[(i - k) % n], denominator)
                                  + eta / 4 for i in boundary]
                    require(sum(entry < 0 for entry in row_values) > len(negative),
                            f"Sign comparison failed for {numerators}, {h}, {k}")
                    pairs += 1
            print(f"n={n}, denominator={denominator}, full={full}, proper={proper}, pairs={pairs}")


def verify_cyclic_criterion():
    cases = 0
    for p, n in ((5, 1), (5, 2), (5, 3), (5, 4), (5, 5), (7, 2), (7, 3), (7, 4)):
        order = p ** n - 1
        for k in range(n):
            solutions = sum(((p ** k - 1) * j) % order == order // 2 for j in range(order))
            expected = n // gcd(n, k) % 2 == 0
            require((solutions > 0) == expected, f"Cyclic congruence failed at {(p, n, k)}")
            cases += 1
    print(f"Two-term kernel congruence exhausted in {cases} cases")


if __name__ == "__main__":
    verify_prime_fields()
    verify_cyclic_criterion()
    verify_examples()
    verify_comparisons()
    print("ALL CHECKS PASSED")


