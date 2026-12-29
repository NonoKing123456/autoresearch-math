"""Use direct subsets, a two-suffix DAG, and exact integer polynomials."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product
from math import comb, factorial
from random import Random


def require(condition, message):
    if not condition:
        print(message)
        raise SystemExit(1)


def words(n):
    return tuple(map("".join, product("01", repeat=n)))


def subsets(word, retained):
    return {"".join(word[i] for i in choice)
            for choice in combinations(range(len(word)), retained)}


def next_positions(word):
    rows = [(len(word), len(word))]
    for i in range(len(word) - 1, -1, -1):
        row = list(rows[-1])
        row[int(word[i])] = i
        rows.append(tuple(row))
    return rows[::-1]


def greedy_profile(x, y, cap):
    left, right = next_positions(x), next_positions(y)
    n = len(x)

    @cache
    def count(i, j, remaining):
        if remaining == 0:
            return 1
        if remaining > min(n - i, n - j):
            return 0
        return sum(count(a + 1, b + 1, remaining - 1)
                   for a, b in zip(left[i], right[j]) if a < n and b < n)

    return tuple(count(0, 0, n - s) for s in range(cap + 1))


def scan_profile(x, y, cap):
    """Carry the actual greedy positions and the total skip count."""
    n = len(x)
    states = {(0, 0, 0): 1}
    for q, bit in enumerate(x):
        successors = defaultdict(int)
        for (i, j, cost), count in states.items():
            if q - i < cap and cost < cap:
                successors[i, j, cost + 1] += count
            if x.find(bit, i, q) >= 0:
                continue
            match = y.find(bit, j, j + cap + 1)
            if match >= 0 and abs(match - q) <= cap:
                successors[q + 1, match + 1, cost] += count
        states = successors
    profile = [0] * (cap + 1)
    for (_, _, cost), count in states.items():
        profile[cost] += count
    return tuple(profile)


def multiply(x, y):
    return tuple(sum(x[j] * y[i - j] for j in range(i + 1)) for i in range(len(x)))


def lam(cap):
    # Catalan closed form from the formal binomial expansion of sqrt(1+4z).
    return (1,) + tuple((-1) ** (k - 1) * (comb(2 * k - 2, k - 1) // k)
                        for k in range(1, cap + 1))


def direct_scan_check():
    cases = 0
    for n in range(2, 8):
        cap = min(4, n - 1)
        balls = {x: tuple(subsets(x, n - s) for s in range(cap + 1)) for x in words(n)}
        for x, y in product(balls, repeat=2):
            expected = tuple(len(a & b) for a, b in zip(balls[x], balls[y]))
            require(greedy_profile(x, y, cap) == scan_profile(x, y, cap) == expected,
                    f"Common-output count failed: {x}, {y}, expected {expected}")
            cases += 1
    print(f"Direct subsets, two-suffix DAG and position scan agree on {cases} ordered pairs "
          "at n=2..7 through min(4,n-1)")


def checked_pair(lengths, start, marks):
    column = start
    columns = []
    for index, length in enumerate(lengths):
        if index:
            column ^= marks[index - 1]
        columns.append(column)
        for _ in range(1, length):
            column ^= 3
            columns.append(column)
    x = "".join(str(value >> 1) for value in columns)
    y = "".join(str(value & 1) for value in columns)
    return x, y


def family_check():
    rng = Random(77213)
    family_count = profile_count = 0
    for cap in range(1, 7):
        threshold = 2 * (2 * cap + 3) + cap + 1

        def test(lengths, start, marks):
            nonlocal profile_count
            x, y = checked_pair(lengths, start, marks)
            by_suffix = greedy_profile(x, y, cap)
            require(scan_profile(x, y, cap) == by_suffix,
                    f"Position scan disagrees with suffix DAG: {cap,lengths,start,marks}")
            profile_count += 1
            return by_suffix

        factor = lam(cap)
        for trial in range(24):
            count = 2 + trial % 4
            start = rng.randrange(4)
            marks = [rng.randrange(3) for _ in range(count - 1)]
            long_indices = sorted(rng.sample(range(count), 1 + trial % count))
            lengths = [rng.randint(threshold, threshold + 3) if i in long_indices
                       else rng.randint(1, threshold - 1) for i in range(count)]
            base = test(lengths, start, marks)
            expected = base
            for extra in range(1, 3):
                expected = multiply(expected, factor)
                for index in sorted({long_indices[0], long_indices[-1]}):
                    modified = lengths.copy()
                    modified[index] += extra
                    require(test(modified, start, marks) == expected,
                            f"Length transfer failed: {cap,lengths,start,marks,index,extra}")
            family_count += 1

        # Force adjacency of long intervals, endpoints, and a phase flip across
        # each kind of marked edge, including short intervals at their maximum.
        for lengths in ([threshold], [threshold, threshold],
                        [threshold, 1, threshold],
                        [threshold - 1, threshold, threshold, threshold - 1]):
            for start in range(4):
                for marks in product(range(3), repeat=len(lengths) - 1):
                    base = test(lengths, start, marks)
                    for index, length in enumerate(lengths):
                        if length == threshold:
                            modified = lengths.copy()
                            modified[index] += 1
                            require(test(modified, start, marks) == multiply(base, factor),
                                    f"Boundary transfer failed: {cap,lengths,start,marks,index}")
                    family_count += 1
    print(f"Alternating transfer at T=1..6: {family_count} families, {profile_count} profiles, "
          "including adjacent long intervals and phase changes")


def maximal_and_seed_check():
    maximal_pairs = 0
    for n in range(6):
        for m in range(6):
            left = {x: tuple(subsets(x, r) for r in range(n + 1)) for x in words(n)}
            right = {y: tuple(subsets(y, r) for r in range(m + 1)) for y in words(m)}
            for x, y in product(left, right):
                common = [left[x][r] & right[y][r] for r in range(min(n, m) + 1)]
                for r, layer in enumerate(common):
                    ancestors = common[r + 1] if r + 1 < len(common) else ()
                    covered = {w[:i] + w[i + 1:] for w in ancestors for i in range(r + 1)}
                    require(len(layer - covered) <= comb(n + m - 2 * r, n - r),
                            f"Maximal layer bound failed: {x,y,r}")
                maximal_pairs += 1
    print(f"Direct maximal-layer bound verified for {maximal_pairs} unequal-or-equal pairs "
          "with both lengths in 0..5")

    extended_cases = 0
    for ell in range(1, 9):
        x = "10" * (2 * ell - 1)
        y = "01" + "1001" * (ell - 1)
        for tail_length in range(9):
            tail = ("01" * tail_length)[:tail_length]
            cap = ell + min(3, tail_length // 2)
            profile = greedy_profile(x + tail, y + tail, cap)
            capacity = comb(2 * ell, ell)
            require(profile[:ell + 1] == (0,) * ell + (capacity,),
                    f"Seed saturation failed: {ell,tail_length,profile}")
            for d in range(1, cap - ell + 1):
                require(profile[ell + d] >= capacity * comb(tail_length - d, d),
                        f"Alternating tail lower bound failed: {ell,tail_length,d,profile}")
            extended_cases += 1

    cutoffs = 0
    for ell in range(1, 9):
        for d in range(1, 9):
            a = 4 * ell - 2 + 2 * d - 1
            capacity = comb(2 * ell, ell)
            higher = sum(comb(2 * j, j) for j in range(ell + 1, ell + d + 1))
            numerator = capacity * (d * a + d * (d - 1) * 2 ** (d - 1)) + factorial(d) * higher
            k = (numerator + capacity - 1) // capacity
            for n in (a + 1, a + 7, max(a + 1, k + 1), k + a + 23):
                # If an offending R >= 1 exists, the upper bound is largest
                # at the greatest offending value n-k-1.
                runs = n - k - 1
                if runs < 1:
                    continue
                lower = capacity * comb(n - (4 * ell - 2) - d, d)
                upper = capacity * comb(runs + d - 1, d)
                upper += sum(comb(2 * j, j) * comb(n - j, ell + d - j)
                             for j in range(ell + 1, ell + d + 1))
                require(lower > upper, f"Run cutoff failed: {ell,d,n,k}")
                cutoffs += 1
    print(f"Seed and tail lower bounds checked on {extended_cases} cases at ell=1..8; "
          f"run cutoff checked at {cutoffs} offending run-count boundaries")


def cycle_coefficients(m, cap):
    return (1,) + tuple(comb(m - j, j) + comb(m - j - 1, j - 1)
                       for j in range(1, cap + 1))


def power(series, exponent):
    result = (1,) + (0,) * (len(series) - 1)
    while exponent:
        if exponent % 2:
            result = multiply(result, series)
        series = multiply(series, series)
        exponent //= 2
    return result


def algebra_check():
    for m in range(4, 13):
        cap = m // 2
        by_subsets = tuple(sum(all((i + 1) % m not in subset for i in subset)
                              for subset in combinations(range(m), j))
                           for j in range(cap + 1))
        require(by_subsets == cycle_coefficients(m, cap) == power(lam(cap), m),
                f"Cycle formula mismatch at {m}")

    dominance_count = 0
    for cap in range(1, 7):
        factor = lam(cap)
        square = multiply(factor, factor)
        require(square == (1, 2) + factor[2:], f"lambda quadratic failed at cap {cap}")
        for bound in (1, 2, 4, 27):
            for m in (8 * cap * (bound + 1), 8 * cap * (bound + 1) + 1):
                coefficients = cycle_coefficients(m, cap)
                require(coefficients == power(factor, m), f"Cycle/power mismatch: {cap,m}")
                for j in range(cap + 1):
                    require(coefficients[j] > bound * sum(coefficients[:j]),
                            f"Lexicographic dominance failed: {cap,bound,m,j}")
                    if j:
                        require(8 * cap * coefficients[j] >= m * coefficients[j - 1],
                                f"Coefficient ratio failed: {cap,bound,m,j}")
                    dominance_count += 1

    # For n sufficiently large the independently checked cycle expression is
    # polynomial in n. Extract the two leading coefficients of d! [z^d]lambda^n.
    for d in range(2, 21):
        leading = 1
        next_leading = -sum(range(d, 2 * d)) + d
        require(leading == 1 and 2 * next_leading == -3 * d * (d - 1),
                f"Wrong second coefficient in lambda power at degree {d}")
        # Scale the coefficient of n^(d-1) by (d-1)! and use C_3=20, C_4=-166.
        require((20 * next_leading) % d == 0 and
                (20 * next_leading) // d - 166 == -(30 * (d + 3) + 46),
                f"Wrong corollary coefficient at radius {d + 3}")
    print(f"Cycle counts checked at m=4..12, exact cutoff dominance in {dominance_count} cases, "
          "second asymptotic coefficient checked at t=5..23")


def main():
    direct_scan_check()
    family_check()
    maximal_and_seed_check()
    algebra_check()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
