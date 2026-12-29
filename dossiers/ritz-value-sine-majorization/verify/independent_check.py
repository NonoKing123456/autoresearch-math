from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import gcd, lcm
from random import Random


ZERO = Fraction(0)
ONE = Fraction(1)


def require(condition, *context):
    if not condition:
        print("FAIL", *context, flush=True)
        raise SystemExit(1)


def flag_checks():
    count = 0
    for k in range(1, 8):
        index_sets = [
            selected
            for m in range(1, k + 1)
            for selected in combinations(range(1, k + 1), m)
        ]
        for pivots in permutations(range(1, k + 1)):
            for selected in index_sets:
                chosen = set()
                for threshold in selected:
                    chosen.add(max(
                        (p for p in range(threshold) if p not in chosen),
                        key=pivots.__getitem__,
                    ))
                for j, threshold in enumerate(selected, start=1):
                    require(
                        sum(p < threshold for p in chosen) >= j
                        and sum(pivots[p] >= threshold for p in chosen)
                        >= len(selected) - j + 1,
                        "flag incidence", k, pivots, selected,
                    )
                count += 1
    print(f"FLAG INCIDENCE PASS | {count} permutation/index-set pairs | 1<=k<=7", flush=True)


def prefixes(values):
    total = ZERO
    for value in values:
        total += value
        yield total


def angle_lists(k, r):
    for angles in combinations_with_replacement(
        (Fraction(1, 5), Fraction(3, 5), ONE), r
    ):
        yield angles[::-1] + (ZERO,) * (k - r)


def spread_prefixes(spectrum, angles):
    spectrum = sorted(spectrum, reverse=True)
    d = len(spectrum)
    return list(prefixes(
        (spectrum[i] - spectrum[d - 1 - i]) * t if i < d // 2 else ZERO
        for i, t in enumerate(angles)
    ))


def commuting_and_sharpness_checks():
    cases = 0
    sharp_cases = 0
    for k in range(1, 5):
        for r in range(k + 1):
            for angles in angle_lists(k, r):
                for entries in product((-1, 0, 2), repeat=k + r):
                    ritz_x = sorted(entries[:k], reverse=True)
                    ritz_y = sorted((
                        (ONE - t) * entries[i] + t * entries[k + i]
                        if i < r else Fraction(entries[i])
                        for i, t in enumerate(angles)
                    ), reverse=True)
                    errors = sorted(
                        (abs(x - y) for x, y in zip(ritz_x, ritz_y)), reverse=True
                    )
                    require(all(
                        lhs <= rhs for lhs, rhs in zip(
                            prefixes(errors), spread_prefixes(entries, angles)
                        )
                    ), "commuting Ritz", k, r, angles, entries)
                    cases += 1
    for k in range(1, 7):
        for r in range(k + 1):
            for angles in angle_lists(k, r):
                for ascending in combinations_with_replacement((0, 1, 3), r):
                    prescribed = ascending[::-1]
                    entries = (0,) * k + tuple(-g for g in prescribed)
                    ordered = sorted(entries, reverse=True)
                    errors = sorted(
                        (-entries[k + i] * angles[i] for i in range(r)),
                        reverse=True,
                    ) + [ZERO] * (k - r)
                    require(
                        tuple(ordered[i] - ordered[k + r - 1 - i]
                              for i in range(r)) == prescribed
                        and list(prefixes(errors)) == spread_prefixes(entries, angles),
                        "sharpness", k, r, angles, prescribed,
                    )
                    sharp_cases += 1
    print(f"COMMUTING RITZ PASS | {cases} cases | 1<=k<=4 | all prefixes", flush=True)
    print(f"SHARPNESS PASS | {sharp_cases} cases | 1<=k<=6 | exact equality", flush=True)


def matrix(rows, cols, entry):
    return [[entry(i, j) for j in range(cols)] for i in range(rows)]


def transpose(a):
    return list(map(list, zip(*a)))


def multiply(a, b):
    columns = transpose(b)
    return [
        [sum((x * y for x, y in zip(row, col)), ZERO) for col in columns]
        for row in a
    ]


def combine(a, b, sign):
    return matrix(len(a), len(a[0]), lambda i, j: a[i][j] + sign * b[i][j])


def diagonal(entries):
    return matrix(len(entries), len(entries), lambda i, j: entries[i] if i == j else ZERO)


def trace(a):
    return sum((a[i][i] for i in range(len(a))), ZERO)


def inverse(a):
    n = len(a)
    identity = diagonal([ONE] * n)
    work = [list(row) + unit for row, unit in zip(a, identity)]
    for j in range(n):
        pivot = next((i for i in range(j, n) if work[i][j]), None)
        require(pivot is not None, "singular Gram matrix", a)
        work[j], work[pivot] = work[pivot], work[j]
        scale = work[j][j]
        work[j] = [entry / scale for entry in work[j]]
        for i in range(n):
            if i != j and work[i][j]:
                scale = work[i][j]
                work[i] = [x - scale * y for x, y in zip(work[i], work[j])]
    return [row[n:] for row in work]


def projection(columns, order):
    if not columns[0]:
        return diagonal([ZERO] * order)
    adjoint = transpose(columns)
    return multiply(multiply(columns, inverse(multiply(adjoint, columns))), adjoint)


def inertia(a, shift=ZERO):
    """Count negative, zero and positive eigenvalues after a rational shift."""
    shifted = matrix(len(a), len(a), lambda i, j: a[i][j] - shift if i == j else a[i][j])
    factor = lcm(*(value.denominator for row in shifted for value in row))
    work = [[value.numerator * (factor // value.denominator) for value in row]
            for row in shifted]
    negative = positive = nullity = 0
    while work:
        n = len(work)
        pivot = next((i for i in range(n) if work[i][i]), None)
        if pivot is not None:
            value = work[pivot][pivot]
            negative += value < 0
            positive += value > 0
            rest = [i for i in range(n) if i != pivot]
            updated = [
                [abs(value) * work[i][j]
                 - (1 if value > 0 else -1) * work[i][pivot] * work[j][pivot]
                 for j in rest] for i in rest
            ]
        else:
            pair = next(((i, j) for i in range(n) for j in range(i) if work[i][j]), None)
            if pair is None:
                nullity += n
                break
            p, q = pair
            value = work[p][q]
            negative += 1
            positive += 1
            rest = [i for i in range(n) if i not in pair]
            updated = [
                [abs(value) * work[i][j] - (1 if value > 0 else -1)
                 * (work[i][p] * work[j][q] + work[i][q] * work[j][p])
                 for j in rest] for i in rest
            ]
        divisor = gcd(*(value for row in updated for value in row))
        work = [[value // divisor for value in row] for row in updated] if divisor else updated
    return negative, nullity, positive


def eigen_intervals(a, repeat, targets=()):
    """Bracket the decreasing eigenvalues using exact signs of rational shifts."""
    n = len(a)
    radius = 1 + max(sum((abs(x) for x in row), ZERO) for row in a)
    cache = {ZERO: inertia(a)}
    negative, _, positive = cache[ZERO]
    if negative + positive <= repeat:
        exact = sorted([trace(a) / repeat] + [ZERO] * (n // repeat - 1), reverse=True)
        return [(value, value) for value in exact]
    for target in targets:
        if target not in cache:
            cache[target] = inertia(a, target)
    resolution = Fraction(1, 1 << 23)
    intervals = []
    for index in range(1, n + 1, repeat):
        exact = next((shift for shift, (_, zeros, above) in cache.items()
                      if above < index <= above + zeros), None)
        if exact is not None:
            intervals.append((exact, exact))
            continue
        lo, hi = -radius, radius
        shift = ZERO
        while hi - lo > resolution:
            if shift not in cache:
                cache[shift] = inertia(a, shift)
            _, zeros, above = cache[shift]
            if index <= above:
                lo = shift
            elif index <= above + zeros:
                lo = hi = shift
                break
            else:
                hi = shift
            shift = (lo + hi) / 2
        intervals.append((lo, hi))
    return intervals


def ordered_intervals(intervals):
    return list(zip(
        sorted((lo for lo, _ in intervals), reverse=True),
        sorted((hi for _, hi in intervals), reverse=True),
    ))


def encoded(real, imag, repeat):
    if repeat == 1:
        return real
    return matrix(
        len(real) * 2, len(real[0]) * 2,
        lambda i, j: real[i // 2][j // 2] if i % 2 == j % 2
        else (-1 if i % 2 == 0 else 1) * imag[i // 2][j // 2],
    )


def hermitian(n, repeat, rng):
    real = matrix(n, n, lambda i, j: ZERO)
    imag = matrix(n, n, lambda i, j: ZERO)
    for i in range(n):
        for j in range(i + 1):
            real[i][j] = real[j][i] = Fraction(rng.randrange(-13, 14), 7)
            if i != j and repeat == 2:
                imag[i][j] = Fraction(rng.randrange(-13, 14), 7)
                imag[j][i] = -imag[i][j]
    return encoded(real, imag, repeat)


def principal_blocks(pairs, k, repeat):
    cosines = [c for c, _ in pairs] + [ONE] * (k - len(pairs))
    sines = [s for _, s in pairs] + [ZERO] * (k - len(pairs))
    require(all(c * c + s * s == ONE for c, s in zip(cosines, sines)),
            "invalid principal coordinates", pairs)
    c_block = diagonal([c for c in cosines for _ in range(repeat)])
    s_block = matrix(len(pairs) * repeat, k * repeat,
                     lambda i, j: sines[i // repeat] if i == j else ZERO)
    return c_block, s_block, [s * s for s in sines]


INTERIOR = tuple(
    (Fraction(1 - p * p, 1 + p * p), Fraction(2 * p, 1 + p * p))
    for p in (Fraction(4, 5), Fraction(2, 3), Fraction(1, 2),
              Fraction(1, 3), Fraction(1, 5))
)


def dense_checks():
    rng = Random(2642881)
    counts = {1: 0, 2: 0}
    for repeat in (1, 2):
        for k in range(2, 6 if repeat == 1 else 5):
            for r in range(1, k + 1):
                profiles = (
                    INTERIOR[:r],
                    ((ZERO, ONE),) + INTERIOR[:r - 1],
                    (INTERIOR[2],) * r,
                )
                for profile, pairs in enumerate(profiles):
                    c, s, angles = principal_blocks(pairs, k, repeat)
                    b = hermitian(k, repeat, rng)
                    v = hermitian(r, repeat, rng)
                    ritz_y = combine(multiply(multiply(c, b), c),
                                     multiply(multiply(transpose(s), v), s), 1)
                    sx = eigen_intervals(b, repeat)
                    sy = eigen_intervals(ritz_y, repeat)
                    whole = ordered_intervals(sx + eigen_intervals(v, repeat))
                    upper_errors = sorted((
                        max(x_hi - y_lo, y_hi - x_lo)
                        for (x_lo, x_hi), (y_lo, y_hi) in zip(sx, sy)
                    ), reverse=True)
                    lower_terms = [
                        (whole[i][0] - whole[k + r - 1 - i][1]) * angles[i]
                        if i < r else ZERO for i in range(k)
                    ]
                    for m, (error, weight) in enumerate(
                        zip(prefixes(upper_errors), prefixes(lower_terms)), start=1
                    ):
                        require(error <= weight, "dense Ritz interval separation",
                                repeat, k, r, profile, m, error, weight)
                    counts[repeat] += 1
    print(f"DENSE RITZ PASS | {counts[1]} real and {counts[2]} complex cases "
          "| all prefixes certified by rational inertia enclosures", flush=True)


def witness_blocks(c, s, k, m, repeat, rng):
    if not m:
        return diagonal([ZERO] * len(c)), diagonal([ZERO] * len(s))
    real = matrix(k, m, lambda i, j: Fraction(rng.randrange(-8, 9), 7) + (3 if i == j else 0))
    imag = matrix(k, m, lambda i, j: Fraction(rng.randrange(-8, 9), 7))
    columns = encoded(real, imag, repeat)
    on_x = multiply(c, columns)
    on_v = multiply(s, columns)
    ambient = projection(on_x + on_v, len(c) + len(s))
    p_l = projection(on_x, len(c))
    p_w_x = [row[:len(c)] for row in ambient[:len(c)]]
    p_w_v = [row[len(c):] for row in ambient[len(c):]]
    return combine(p_l, p_w_x, -1), p_w_v


def joint_checks():
    rng = Random(9632137)
    count = 0
    for repeat in (1, 2):
        for k in range(2, 5):
            for r in range(1, k + 1):
                c, s, angles = principal_blocks(INTERIOR[:r], k, repeat)
                t = diagonal([angle for angle in angles[:r] for _ in range(repeat)])
                for p, q in ((1, 0), (0, 1), (1, 1), (k - 1, 1)):
                    ep, fp = witness_blocks(c, s, k, p, repeat, rng)
                    em, fm = witness_blocks(c, s, k, q, repeat, rng)
                    for e, f, size in ((ep, fp, p), (em, fm, q)):
                        require(
                            inertia(e)[0] == inertia(f)[0] == inertia(combine(t, f, -1))[0] == 0
                            and inertia(e)[2] == inertia(f)[2] <= size * repeat,
                            "witness PSD and ranks", repeat, k, r, p, q,
                        )
                        e_power, f_power = e, f
                        for exponent in range(1, r + 1):
                            require(trace(e_power) == trace(f_power),
                                    "witness spectral moments", repeat, k, r, p, q, exponent)
                            if exponent < r:
                                e_power = multiply(e_power, e)
                                f_power = multiply(f_power, f)
                    dx = combine(ep, em, -1)
                    dv = combine(fm, fp, -1)
                    require(trace(dx) + trace(dv) == ZERO, "joint trace", repeat, k, r, p, q)
                    n_x, _, p_x = inertia(dx)
                    n_v, _, p_v = inertia(dv)
                    require(
                        max(n_x + n_v, p_x + p_v) <= (p + q) * repeat,
                        "joint tail rank", repeat, k, r, p, q,
                    )
                    targets = [sign * angle for angle in angles[:r] for sign in (1, -1)]
                    spectrum = ordered_intervals(
                        eigen_intervals(dx, repeat, targets) + eigen_intervals(dv, repeat, targets)
                    )
                    for sign in (1, -1):
                        if sign == 1:
                            positive = (p_x + p_v) // repeat
                            upper = [hi for _, hi in spectrum[:positive]]
                        else:
                            positive = (n_x + n_v) // repeat
                            upper = [-lo for lo, _ in reversed(spectrum)][:positive]
                        for j, bound in enumerate(prefixes(angles[:min(p + q, r)]
                                                          + [ZERO] * (k + r - min(p + q, r))),
                                                  start=1):
                            total = sum(upper[:j], ZERO)
                            require(total <= bound, "joint interval separation",
                                    repeat, k, r, p, q, sign, j, total, bound)
                    count += 1
    print(f"JOINT SPECTRAL PASS | {count} real and complex witness pairs | "
          "PSD, ranks, spectral moments, trace and both signed prefixes", flush=True)


def obstruction_check():
    a, b = Fraction(3, 5), Fraction(4, 5)
    lp = projection([[a], [ONE], [ZERO]], 3)
    lm = projection([[a], [-ONE], [ZERO]], 3)
    wp = projection([[a], [ONE], [b]], 3)
    wm = projection([[a], [-ONE], [b]], 3)
    difference = combine(combine(lp, lm, -1), combine(wp, wm, -1), -1)
    off_diagonal = Fraction(24, 85)
    expected = [[ZERO, off_diagonal, ZERO],
                [off_diagonal, ZERO, -b],
                [ZERO, -b, ZERO]]
    require(difference == expected, "full-projection matrix", difference)
    require(inertia(difference, b) == (2, 0, 1), "full-projection obstruction")
    print("FULL PROJECTION OBSTRUCTION PASS | inertia at 4/5 = (2 negative, 0 zero, 1 positive)",
          flush=True)


if __name__ == "__main__":
    flag_checks()
    commuting_and_sharpness_checks()
    dense_checks()
    joint_checks()
    obstruction_check()
    print("ALL CHECKS PASSED")
