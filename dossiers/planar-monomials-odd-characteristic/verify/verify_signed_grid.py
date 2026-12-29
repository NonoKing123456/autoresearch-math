"""Verify bounded degree-five signed witnesses and both transfer margins."""
from fractions import Fraction
from itertools import product


def require(condition, detail):
    if not condition:
        print(detail, flush=True)
        raise SystemExit(1)


def cyclic_product(b, t):
    values = [0] * len(b)
    for i, left in enumerate(b):
        for j, right in enumerate(t):
            values[(i + j) % len(b)] += left * right
    return values


def find_witness(b):
    for offset in range(1, 5):
        column = b[-offset:] + b[:-offset]
        for first in range(1, 32):
            part = [2 + (first - 1) * entry for entry in b]
            for second in range(1, 32):
                residues = [(x + (second - 1) * y) % 32 for x, y in zip(part, column)]
                if all(residues) and sum(residues) - (3 + first + second) > 80:
                    t = [1] * 5
                    t[0], t[offset] = first, second
                    return t
    return None


def main():
    minimum_p_minus_one = 30000
    smallest_gain = 160
    largest_error_twice = 0
    vectors = 0
    fixed_vectors = [0] * 10
    for prefix in product(range(-10, 11), repeat=4):
        last = 2 - sum(prefix)
        b = prefix + (last,)
        if abs(last) > 10 or min(b) >= 0:
            continue
        t = find_witness(b)
        require(t is not None, f"Missing denominator-32 witness for {b}")
        require(all(1 <= value <= 31 for value in t), f"Bad multiplier for {b}")
        quotients, residues = zip(*(divmod(raw, 32) for raw in cyclic_product(b, t)))
        gain = sum(residues) - sum(t)
        require(min(residues) > 0 and gain > 80, f"Invalid witness for {b}: {t}")
        rounding_bound_twice = sum(map(abs, b))
        carry_jump = max(abs(quotients[i] - quotients[i - 1]) for i in range(5))
        error_twice = rounding_bound_twice + 2 * carry_jump
        # The modulus P is free to vary. All right hand sides are monotone in P.
        require(min(min(residues), 32 - max(residues)) * minimum_p_minus_one > 16 * error_twice,
                f"Output rounding too large for {b}: {t}")
        require((gain - 80) * minimum_p_minus_one > 80, f"Gain rounding too large for {b}: {t}")
        require(minimum_p_minus_one > 16, "An input digit might round to a boundary")
        for index, (direction, shift) in enumerate(product((-1, 1), range(5))):
            if all(b[i] == b[(shift + direction * i) % 5] for i in range(5)):
                fixed_vectors[index] += 1
        vectors += 1
        smallest_gain = min(smallest_gain, gain)
        largest_error_twice = max(largest_error_twice, error_twice)

    # Independent count of all bounded signed vectors including symmetric ones.
    counts = {0: 1}
    for _ in range(5):
        next_counts = {}
        for subtotal, count in counts.items():
            for digit in range(-10, 11):
                next_counts[subtotal + digit] = next_counts.get(subtotal + digit, 0) + count
        counts = next_counts
    require(vectors == counts[2] - 15, f"Unexpected signed vector count {vectors}")
    orbit_count, remainder = divmod(sum(fixed_vectors), 10)
    require(remainder == 0 and orbit_count == 11647,
            f"Unexpected orbit count from fixed points: {orbit_count}, remainder {remainder}")
    print(f"Dihedral orbits={orbit_count} by fixed-point counting")
    print(f"Signed vectors={vectors}, missing=0, smallest unrounded gain={smallest_gain}/32")
    print(f"Uniform transfer checked for P >= {minimum_p_minus_one}, "
          f"largest digit error bound={Fraction(largest_error_twice, 2)}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()


