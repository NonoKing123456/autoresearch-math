"""Independent exact checks for the finite products and the one-factor bound."""

from random import Random


def coefficients(r, n, limit):
    """Solve qP' = P * (qP'/P) over the integers, truncated at limit."""
    kernel = [0] * (limit + 1)
    for k in range(1, min(n, limit) + 1):
        for i in range(k, limit + 1, k):
            kernel[i] += k
        for i in range(r * k, limit + 1, r * k):
            kernel[i] -= r * k

    a = [0] * (limit + 1)
    a[0] = 1
    sums = [0] * (limit + 1)

    def solve(start, stop):
        if stop - start <= 40:
            for i in range(start, stop):
                if i:
                    a[i], rem = divmod(sums[i], i)
                    assert rem == 0 and a[i] >= 0, (r, n, i)
                for j in range(i + 1, stop):
                    sums[j] += a[i] * kernel[j - i]
            return

        mid = (start + stop) // 2
        solve(start, mid)
        # Add each known coefficient's contribution to each right-half sum.
        # Shift the signed kernel so ordinary integer multiplication performs
        # a carry-free convolution. Every target uses the entire left half.
        left = a[start:mid]
        weights = kernel[:stop - start]
        offset = -min(weights)
        shifted = [w + offset for w in weights]
        total = sum(left)
        largest_weight = max(shifted)
        slot_bound = max(total * largest_weight, largest_weight, max(left))
        width = max(1, (slot_bound.bit_length() + 7) // 8)

        def pack(values):
            return int.from_bytes(b''.join(v.to_bytes(width, 'little') for v in values),
                                  'little')

        product = pack(left) * pack(shifted)
        raw = product.to_bytes(width * (len(left) + len(shifted)), 'little')
        for j in range(mid, stop):
            pos = width * (j - start)
            sums[j] += int.from_bytes(raw[pos:pos + width], 'little') - offset * total
        solve(mid, stop)

    solve(0, limit + 1)
    return a


def determinant(a, j):
    return a[j] ** 2 - a[j - 1] * a[j + 1]


def check_coefficients():
    for n, j, expected in [(20, 59, -181090), (58, 57, -29106)]:
        degree = n * (n + 1)
        a = coefficients(3, n, degree)
        assert determinant(a, j) == determinant(a, degree - j) == expected

    rng = Random(2400)
    pairs = {(2, 21), (2, 22), (3, 21), (3, 58)}
    pairs.update((rng.randrange(2, 9), rng.randrange(21, 47)) for _ in range(20))
    count = 0
    for r, n in sorted(pairs):
        degree = (r - 1) * n * (n + 1) // 2
        a = coefficients(r, n, degree)
        assert a == a[::-1] and sum(a) == r ** n
        for j in range(58, degree - 57):
            assert determinant(a, j) > 0, (r, n, j)
            count += 1

    # Cross the finite/analytic cutoffs and the monotonic-extension seams.
    cases = [(2, 1199), (2, 1200), (2, 1201), (3, 800), (8, 299), (8, 300),
             (8, 3601), (9, 267), (114, 21), (115, 21), (1199, 1401),
             (1200, 1400), (1201, 1401), (3900, 100), (3901, 101)]
    for r, n in cases:
        cutoff = 16500 if r <= 8 else 5940
        a = coefficients(r, n, cutoff + 3)
        for j in range(58, cutoff + 3):
            assert determinant(a, j) > 0, (r, n, j)
            count += 1
    return count


def check_modulus():
    """Test (4) by direct digit sums at rational tilts and unit-circle points."""
    count = 0
    for r in (2, 3, 4, 5, 8, 9, 21, 57, 115):
        for top, bottom in [(1, 1), (999, 1000), (9, 10), (1, 2), (1, 1000)]:
            weights = [top ** b * bottom ** (r - 1 - b) for b in range(r)]
            mass = sum(weights)
            first = sum(b * w for b, w in enumerate(weights))
            second = sum(b * b * w for b, w in enumerate(weights))
            variance_num = second * mass - first * first
            for p, q in [(0, 1), (1, 10000), (1, r), (3, r), (1, 2),
                         (1, 1), (2, 1), (10000, 1), (1, 0)]:
                # z = (re + i*im)/den, with |z|=1 including both real endpoints.
                re, im, den = q*q - p*p, 2*p*q, q*q + p*p
                real = imag = 0
                scale = 1
                for weight in reversed(weights):
                    real, imag = (real * re - imag * im + weight * scale,
                                  real * im + imag * re)
                    scale *= den
                norm_den = mass * (scale // den)
                lhs = (real*real + imag*imag) * (den * mass**2
                                                  + 2 * variance_num * (den - re))
                rhs = norm_den**2 * den * mass**2
                assert lhs <= rhs, (r, top, bottom, p, q)
                count += 1
    return count


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    print('Positive determinant checks:', check_coefficients())
    print('Both sharpness determinants and their reflections verified')
    print('Exact one-factor modulus checks:', check_modulus())
