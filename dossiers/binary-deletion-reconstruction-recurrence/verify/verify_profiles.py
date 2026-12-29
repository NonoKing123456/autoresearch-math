"""Independent exact checks for the binary deletion profile and recurrence."""

from fractions import Fraction
from itertools import combinations, product
from math import comb, factorial
from pathlib import Path
from random import Random
import subprocess
import sys


def require(condition, description):
    if not condition:
        print(f"FAIL {description}", flush=True)
        raise SystemExit(1)


def binary_words(n):
    return tuple("".join(bits) for bits in product("01", repeat=n))


def deletion_sets(word):
    return tuple(
        {"".join(word[i] for i in indices) for indices in combinations(range(len(word)), length)}
        for length in range(len(word) + 1)
    )


def next_positions(word):
    """Return suffix-start indices strictly after the first occurrence of each bit."""
    table = [None] * (len(word) + 1)
    table[-1] = (None, None)
    for i in range(len(word) - 1, -1, -1):
        row = list(table[i + 1])
        row[int(word[i])] = i + 1
        table[i] = tuple(row)
    return table


def prefix_profile(x, y, cap):
    """Count prefixes by output length, merging only equal endpoint pairs."""
    n = len(x)
    require(n == len(y) and 0 <= cap <= n, (x, y, cap))
    next_x = next_positions(x)
    next_y = next_positions(y)
    counts = [0] * (cap + 1)
    layer = {(0, 0): 1}
    for length in range(n + 1):
        if n - length <= cap:
            counts[n - length] = sum(layer.values())
        if length == n or not layer:
            break
        next_layer = {}
        latest = length + 1 + cap
        for (i, j), multiplicity in layer.items():
            for a, b in zip(next_x[i], next_y[j]):
                if a is not None and b is not None and max(a, b) <= latest:
                    next_layer[a, b] = next_layer.get((a, b), 0) + multiplicity
        layer = next_layer
    return tuple(counts)


def scan_profile(x, y, cap):
    """Implement the specified cut-state scan for comparison with prefix counts."""
    n = len(x)
    states = {(0, 0, 0): 1}
    for q, bit in enumerate(x):
        updated = {}
        for (pending, offset, skipped), multiplicity in states.items():
            i = q - pending
            j = i + offset
            if skipped < cap:
                state = pending + 1, offset, skipped + 1
                updated[state] = updated.get(state, 0) + multiplicity
            if bit in x[i:q]:
                continue
            match = y.find(bit, j, min(n, j + cap + 1))
            if match >= 0 and abs(match - q) <= cap:
                state = 0, match - q, skipped
                updated[state] = updated.get(state, 0) + multiplicity
        states = updated
    counts = [0] * (cap + 1)
    for (_, _, skipped), multiplicity in states.items():
        counts[skipped] += multiplicity
    return tuple(counts)


def multiply(a, b):
    return tuple(sum(a[j] * b[k - j] for j in range(k + 1)) for k in range(len(a)))


def lambda_series(cap):
    # Coefficients of (1 + sqrt(1+4z))/2 by the generalized binomial theorem.
    coeff = Fraction(1)
    values = [1]
    for k in range(1, cap + 1):
        coeff *= 4 * (Fraction(1, 2) - (k - 1)) / k
        root_coefficient = coeff / 2
        require(root_coefficient.denominator == 1, (k, root_coefficient))
        values.append(root_coefficient.numerator)
    return tuple(values)


def cycle_coefficient(m, j):
    if j == 0:
        return 1
    if 2 * j > m:
        return 0
    numerator = m * comb(m - j, j)
    result, remainder = divmod(numerator, m - j)
    require(remainder == 0, (m, j, numerator))
    return result


def small_enumerations():
    balls = {w: deletion_sets(w) for n in range(9) for w in binary_words(n)}
    maxima_rows = []
    ordered_count = 0
    for n in range(1, 9):
        words = binary_words(n)
        maxima = [[0] * (n + 1) for _ in range(n + 1)]
        for x in words:
            for y in words:
                expected = tuple(len(a & b) for a, b in zip(reversed(balls[x]), reversed(balls[y])))
                cap = n - 1
                require(prefix_profile(x, y, n) == expected, ("prefix", x, y, expected))
                require(scan_profile(x, y, cap) == expected[:n], ("scan", x, y, expected))
                distance = next(i for i, value in enumerate(expected) if value)
                for ell in range(1, distance + 1):
                    maxima[ell] = [max(a, b) for a, b in zip(maxima[ell], expected)]
                ordered_count += 1
        for ell in range(1, n + 1):
            require(maxima[ell][ell] <= comb(2 * ell, ell), ("diagonal upper", n, ell, maxima[ell]))
            if n >= 4 * ell - 2:
                require(maxima[ell][ell] == comb(2 * ell, ell), ("diagonal equality", n, ell))
        maxima_rows.append(maxima)

    words = tuple(w for w in balls if len(w) <= 6)
    primitive_count = 0
    for x in words:
        if x:
            runs = 1 + sum(a != b for a, b in zip(x, x[1:]))
            for length, ball in enumerate(balls[x]):
                d = len(x) - length
                require(len(ball) <= comb(runs + d - 1, d), ("run bound", x, d))
        for y in words:
            common = [a & b for a, b in zip(balls[x], balls[y])]
            for length, outputs in enumerate(common):
                parents = common[length + 1] if length + 1 < len(common) else ()
                covered = {w[:i] + w[i + 1:] for w in parents for i in range(len(w))}
                a, b = len(x) - length, len(y) - length
                require(len(outputs - covered) <= comb(a + b, a), ("maximal", x, y, length))
                primitive_count += 1
            n = len(x)
            if n == len(y) and n >= 2:
                distance = n - max(i for i, outputs in enumerate(common) if outputs)
                if distance < 1:
                    continue
                rx = 1 + sum(a != b for a, b in zip(x, x[1:]))
                ry = 1 + sum(a != b for a, b in zip(y, y[1:]))
                for ell in range(1, distance + 1):
                    for s in range(ell + 1, n):
                        d = s - ell
                        upper = comb(2 * ell, ell) * comb(min(rx, ry) + d - 1, d)
                        upper += sum(comb(2 * j, j) * comb(n - j, s - j) for j in range(ell + 1, s + 1))
                        require(len(common[n - s]) <= upper, ("union", x, y, ell, s))
    require(maxima_rows[1][1][1] == 2, "two-bit elementary case")
    print(f"PASS explicit deletion balls and scan/prefix profiles: {ordered_count} ordered pairs, n=1..8")
    print(f"PASS run counts, primitive-layer and union bounds: {primitive_count} pair/length cases, lengths 0..6")


def seed_checks():
    for ell in range(1, 25):
        x = "10" * (2 * ell - 1)
        y = "01" + "1001" * (ell - 1)
        h = comb(2 * ell, ell)
        p = prefix_profile(x, y, ell)
        require(p == (0,) * ell + (h,), ("seed", ell, p, h))
        if ell <= 8:
            positions = [i for i in range(len(y)) if i % 4 < 2]
            outputs = set()
            for deleted in combinations(positions, ell):
                removed = set(deleted)
                output = "".join(bit for i, bit in enumerate(y) if i not in removed)
                cursor = iter(x)
                require(all(bit in cursor for bit in output), ("seed embedding", ell, deleted))
                outputs.add(output)
            require(len(outputs) == h, ("seed injection", ell, len(outputs), h))
        for tail_length in (0, 3, 8, 15):
            tail = ("01" * ((tail_length + 1) // 2))[:tail_length]
            max_d = min(5, tail_length // 2)
            p = prefix_profile(x + tail, y + tail, ell + max_d)
            require(p[:ell] == (0,) * ell, ("tail admissibility", ell, tail_length, p))
            for d in range(max_d + 1):
                require(p[ell + d] >= h * comb(tail_length - d, d), ("tail lower bound", ell, tail_length, d, p))
    print("PASS seed admissibility and H outputs: ell=1..24; explicit seed deletion choices ell=1..8; tail lengths 0,3,8,15")


def run_cutoff_checks():
    cases = 0
    for ell in range(1, 21):
        seed_length = 4 * ell - 2
        h = comb(2 * ell, ell)
        for d in range(1, 13):
            s = ell + d
            minimum_n = max(seed_length + 2 * d, s + 1)
            primitive_sum = sum(comb(2 * j, j) for j in range(ell + 1, s + 1))
            limit = d * (seed_length + 2 * d - 1) + d * (d - 1) * 2 ** (d - 1)
            limit += Fraction(factorial(d) * primitive_sum, h)
            k = -(-limit.numerator // limit.denominator)
            for n in {minimum_n, minimum_n + 1, k + minimum_n, 2 * (k + minimum_n)}:
                too_few_runs = n - k - 1
                if too_few_runs < 1:
                    continue
                lower = h * comb(n - seed_length - d, d)
                upper = h * comb(too_few_runs + d - 1, d)
                upper += sum(comb(2 * j, j) * comb(n - j, s - j) for j in range(ell + 1, s + 1))
                require(lower > upper, ("run cutoff", ell, d, k, n, lower, upper))
                cases += 1
    print(f"PASS explicit run cutoff comparison: {cases} nonvacuous cases, ell=1..20, s-ell=1..12")


def realization(initial, edges, lengths):
    x, y = [], []
    column = initial
    for interval, length in enumerate(lengths):
        if interval:
            column ^= edges[interval - 1]
        for i in range(length):
            if i:
                column ^= 3
            x.append(str(column >> 1))
            y.append(str(column & 1))
    return "".join(x), "".join(y)


def family_checks():
    rng = Random(174381)
    families = 0
    comparisons = 0
    for cap in range(1, 9):
        threshold = 5 * cap + 7
        lam = lambda_series(cap)
        cases = [
            (initial, (edge,), lengths)
            for initial, edge in product(range(4), range(3))
            for lengths in [(threshold, threshold), (threshold, 1), (1, threshold),
                            (threshold, threshold - 1), (threshold - 1, threshold)]
        ]
        for trial in range(36):
            count = 1 + trial % 6
            lengths = [rng.randrange(1, threshold) for _ in range(count)]
            for index in rng.sample(range(count), 1 + (trial // 6) % count):
                lengths[index] = threshold + rng.randrange(5)
            cases.append((rng.randrange(4), tuple(rng.randrange(3) for _ in range(count - 1)), tuple(lengths)))
        for initial, edges, lengths in cases:
            x, y = realization(initial, edges, lengths)
            base = prefix_profile(x, y, cap)
            require(base == scan_profile(x, y, cap), ("base scan", cap, initial, edges, lengths))
            step = multiply(lam, base)
            expected = (step, multiply(lam, step))
            for i, length in enumerate(lengths):
                if length < threshold:
                    continue
                for change, target in enumerate(expected, start=1):
                    shifted = lengths[:i] + (length + change,) + lengths[i + 1:]
                    x, y = realization(initial, edges, shifted)
                    actual = prefix_profile(x, y, cap)
                    label = cap, initial, edges, lengths, i, change
                    require(actual == scan_profile(x, y, cap), ("extended scan", label, actual))
                    require(actual == target, ("lambda growth", label, actual, target))
                    comparisons += 1
            shifted_base = (0,) + base[:-1]
            require(expected[1] == tuple(a + b for a, b in zip(step, shifted_base)), ("recurrence", cap, lengths))
            families += 1
    print(f"PASS scan and interval growth: {families} families, {comparisons} extensions, T=1..8, seed=174381")


def eventual_lower_witness():
    # The exhaustive n=13 run found this pair. Extend each center alternately.
    x, y = "0110011001010", "1010101010101"
    tail_start = max(i for i in range(1, len(x)) if x[i] == x[i - 1] or y[i] == y[i - 1])
    common_tail = len(x) - tail_start
    threshold = 5 * 4 + 7
    base_length = len(x) + threshold - common_tail
    for n in range(len(x), base_length + 2):
        left = (x + "10" * n)[:n]
        right = (y + "01" * n)[:n]
        expected = (0, 0, 0, 20, 20 * n - 166)
        require(prefix_profile(left, right, 4) == expected, ("radius four lower witness", n))
        require(scan_profile(left, right, 4) == expected, ("radius four lower witness scan", n))
    print(f"PASS radius-four lower witness: n=13..{base_length + 1}, stable interval base n={base_length}, profile (0,0,0,20,20n-166)")


def coefficient_checks():
    for m in range(3, 17):
        for j in range(m // 2 + 1):
            count = 0
            for indices in combinations(range(m), j):
                chosen = set(indices)
                count += all((i + 1) % m not in chosen for i in chosen)
            require(count == cycle_coefficient(m, j), ("cyclic subset count", m, j, count))

    for cap in range(1, 25):
        lam = lambda_series(cap)
        one = (1,) + (0,) * cap
        z = (0, 1) + (0,) * (cap - 1)
        require(multiply(lam, lam) == tuple(a + b for a, b in zip(lam, z)), ("characteristic equation", cap))
        zero = (0,) * (cap + 1)
        matrix = ((one, z), (one, zero))
        power = ((one, zero), (zero, one))
        scalar = one
        for k in range(1, 4 * cap + 5):
            next_power = tuple(
                (tuple(a + b for a, b in zip(left, right)), multiply(left, z))
                for left, right in power
            )
            if k >= cap + 2:
                require(next_power == tuple(tuple(multiply(lam, v) for v in row) for row in power), ("matrix stabilization", cap, k))
            power = next_power
            scalar = multiply(scalar, lam)
            if k >= cap + 1:
                trace = tuple(a + b for a, b in zip(power[0][0], power[1][1]))
                require(trace == scalar, ("trace", cap, k))
            if k >= 4 * cap:
                require(scalar == tuple(cycle_coefficient(k, j) for j in range(cap + 1)), ("lambda cycle formula", cap, k))
            if k == 1:
                require(power == matrix, ("transfer matrix first power", cap))

        for bound in (1, 2, 4, 11 ** cap):
            cutoff = 8 * cap * (bound + 1)
            for m in (4 * cap, cutoff, cutoff + 1):
                p = tuple(cycle_coefficient(m, j) for j in range(cap + 1))
                for j in range(1, cap + 1):
                    require(8 * cap * p[j] >= m * p[j - 1], ("ratio", cap, bound, m, j))
                if m >= cutoff:
                    for j in range(cap + 1):
                        require(p[j] > bound * sum(p[:j]), ("strict dominance", cap, bound, m, j))
    print("PASS cyclic subset enumeration m=3..16, transfer powers, exact coefficient ratios and worst-case dominance T=1..24")


def cycle_polynomial(j):
    if j == 0:
        return [Fraction(1)]
    result = [Fraction(0), Fraction(1, factorial(j))]
    for root in range(j + 1, 2 * j):
        terms = [Fraction(0)] * (len(result) + 1)
        for k, coefficient in enumerate(result):
            terms[k] -= root * coefficient
            terms[k + 1] += coefficient
        result = terms
    return result


def second_coefficient_checks():
    for t in range(5, 41):
        d = t - 3
        leading = cycle_polynomial(d)
        next_term = cycle_polynomial(d - 1)
        for j, terms in ((d, leading), (d - 1, next_term)):
            for n in (4 * t, 4 * t + 1, 9 * t):
                value = sum((coefficient * n ** k for k, coefficient in enumerate(terms)), Fraction(0))
                require(value == cycle_coefficient(n, j), ("cycle polynomial", t, n, j, value))
        require(20 * leading[d] == Fraction(20, factorial(d)), ("leading term", t))
        second = 20 * leading[d - 1] - 166 * next_term[d - 1]
        require(second == Fraction(-(30 * t + 46), factorial(d - 1)), ("second term", t, second))
    print("PASS exact asymptotic coefficient algebra from C3=20 and C4=-166, t=5..40")


def main():
    require(len(sys.argv) == 2, "usage: python verify_profiles.py PATH_TO_RADIUS_FOUR_EXECUTABLE")
    small_enumerations()
    seed_checks()
    run_cutoff_checks()
    family_checks()
    coefficient_checks()
    second_coefficient_checks()
    sys.stdout.flush()
    radius_four = subprocess.run([str(Path(sys.argv[1]).resolve())], check=False)
    require(radius_four.returncode == 0, ("radius-four executable", radius_four.returncode))
    eventual_lower_witness()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
