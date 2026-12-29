"""Independent exact finite checks for abelian complexity.

All interval endpoints are integers in units of 2**-96. Operations round
outward. Counts and volume computations use integers without rounding.
"""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb, isqrt
from random import Random


SCALE = 1 << 96
ONE = (SCALE, SCALE)
CONSTRUCTION_PREFIX = 16_384
CONSTRUCTION_N = 1_024
STRESS_PREFIX = 8_192
STRESS_N = 256
PROGRESSIONS = (2, 3, 5, 7, 11)


def require(condition, details):
    if not condition:
        print(f"FAIL {details}", flush=True)
        raise SystemExit(1)


def ceil_div(numerator, denominator):
    return -(-numerator // denominator)


def bracket(rational):
    value = rational.numerator * SCALE
    return value // rational.denominator, ceil_div(value, rational.denominator)


def subtract(left, right):
    return left[0] - right[1], left[1] - right[0]


def multiply(left, right):
    return left[0] * right[0] // SCALE, ceil_div(left[1] * right[1], SCALE)


def divide(left, right):
    require(right[0] > 0, ("interval division", left, right))
    return left[0] * SCALE // right[1], ceil_div(left[1] * SCALE, right[0])


def isolate_root(lower, upper, scaled_polynomial):
    require(scaled_polynomial(lower) < 0 < scaled_polynomial(upper), "root bracket")
    while upper - lower > 1:
        midpoint = (lower + upper) // 2
        if scaled_polynomial(midpoint) < 0:
            lower = midpoint
        else:
            upper = midpoint
    require(scaled_polynomial(lower) < 0 < scaled_polynomial(upper), "root isolation")
    return lower, upper


def radical(d):
    # The reciprocal of the positive root of the Eisenstein polynomial x**d-2.
    return isolate_root(0, SCALE, lambda numerator: 2 * numerator**d - SCALE**d)


def floor_multiple(interval, integer):
    lower, upper = (endpoint * integer // SCALE for endpoint in interval)
    require(lower == upper, ("uncertified floor", interval, integer))
    return lower


def tail_frequencies(slopes):
    tails = [ONE]
    for slope in slopes:
        tails.append(multiply(tails[-1], slope))
    frequencies = tuple(subtract(a, b) for a, b in zip(tails, tails[1:])) + (tails[-1],)
    require(all(lo > 0 for lo, _ in frequencies), ("nonpositive frequency", frequencies))
    return frequencies


def coloring(slopes, length, count_retained_letter):
    # A local clock advances only when an input symbol reaches that layer.
    # RESULT counts the letter removed at each layer with a mechanical floor.
    # FINITE_ONSET instead counts the surviving letters with a mechanical floor.
    rates = [subtract(ONE, slope) for slope in slopes] if count_retained_letter else slopes
    clocks = [0] * len(slopes)
    previous = [0] * len(slopes)
    word = []
    for _ in range(length):
        for layer, rate in enumerate(rates):
            clocks[layer] += 1
            current = floor_multiple(rate, clocks[layer])
            grew = current > previous[layer]
            previous[layer] = current
            if grew == count_retained_letter:
                word.append(layer)
                break
        else:
            word.append(len(slopes))
    return word


def count_prefix(slopes, length, retained_floor=False):
    current = length
    counts = []
    for slope in slopes:
        remaining = floor_multiple(slope, current)
        if retained_floor and current > 0:
            remaining += 1
        counts.append(current - remaining)
        current = remaining
    return tuple(counts + [current])


def first_at_nested_length(slopes, minimum, retained_floor=False):
    for slope in reversed(slopes):
        if minimum > 0:
            source = minimum - int(retained_floor)
            minimum = floor_multiple(divide(ONE, slope), source) + 1
    return minimum


def modular_candidates(coefficient, lo, hi, first, last):
    # Partition k by residue modulo a continued-fraction denominator. Within
    # each class the modular phases then move in an integer arithmetic
    # progression, so a single division skips a run outside the desired band.
    old_remainder, remainder = SCALE, coefficient
    previous, step = 0, 1
    limit = isqrt(last - first + 1)
    while remainder:
        quotient, next_remainder = divmod(old_remainder, remainder)
        next_step = quotient * step + previous
        if next_step > limit:
            break
        old_remainder, remainder = remainder, next_remainder
        previous, step = step, next_step
    increment = (coefficient * step + SCALE // 2) % SCALE - SCALE // 2
    for k in range(first, min(first + step, last + 1)):
        span = (last - k) // step
        phase = coefficient * k % SCALE
        if increment == 0:
            if lo <= phase <= hi:
                yield from range(k, last + 1, step)
            continue
        end_phase = phase + span * increment
        low_turn = ceil_div(min(phase, end_phase) - hi, SCALE)
        high_turn = (max(phase, end_phase) - lo) // SCALE
        for turn in range(low_turn, high_turn + 1):
            band_lo, band_hi = turn * SCALE + lo, turn * SCALE + hi
            if increment > 0:
                lower = ceil_div(band_lo - phase, increment)
                upper = (band_hi - phase) // increment
            else:
                lower = ceil_div(phase - band_hi, -increment)
                upper = (phase - band_lo) // -increment
            for index in range(max(0, lower), min(span, upper) + 1):
                yield k + index * step


def find_pattern(slopes, length, counts, retained_floor=False):
    # Filter candidate starts using the narrowest phase interval in the
    # requested path. Certify the actual factor with both endpoint counts.
    remaining = length
    cells = []
    for layer, slope in enumerate(slopes):
        next_length = remaining - counts[layer]
        if remaining:
            floor = floor_multiple(slope, remaining)
            fractional_low = slope[0] * remaining - floor * SCALE
            fractional_high = slope[1] * remaining - floor * SCALE
            if next_length == floor:
                cells.append((0, SCALE - fractional_high - 1, layer))
            else:
                cells.append((SCALE - fractional_low, SCALE - 1, layer))
        remaining = next_length
    lo, hi, layer = min(cells, key=lambda cell: cell[1] - cell[0])
    slope = slopes[layer]
    first = 1
    for exponent in range(14, 29):
        last = 1 << exponent
        margin = last * (slope[1] - slope[0])
        for k in modular_candidates(slope[0], lo, hi - margin, first, last):
            earliest = first_at_nested_length(slopes[:layer], k, retained_floor)
            latest = first_at_nested_length(slopes[:layer], k + 1, retained_floor)
            for start in range(earliest, latest):
                before = count_prefix(slopes, start, retained_floor)
                after = count_prefix(slopes, start + length, retained_floor)
                if tuple(b - a for a, b in zip(before, after)) == counts:
                    return start
        first = last + 1
    return None


def rounding_patterns(slopes, length, with_mass=False):
    # Form full Parikh vectors, retaining different histories even when their
    # last nested lengths coincide. Each interval is a rounding-cell width.
    branches = [(length, (), ONE)]
    for slope in slopes:
        developed = []
        for remaining, counts, mass in branches:
            lower = floor_multiple(slope, remaining)
            if not remaining:
                developed.append((0, counts + (0,), mass))
                continue
            fraction = tuple(endpoint * remaining - lower * SCALE for endpoint in slope)
            for next_length, factor in ((lower, subtract(ONE, fraction)), (lower + 1, fraction)):
                new_mass = multiply(mass, factor) if with_mass else ONE
                developed.append((next_length, counts + (remaining - next_length,), new_mass))
        branches = developed
    patterns = {counts + (remaining,): mass for remaining, counts, mass in branches}
    require(len(patterns) == len(branches), ("rounding histories collide", length))
    if with_mass:
        require(all(0 < lo <= hi <= SCALE for lo, hi in patterns.values()), ("cell mass", length))
        low_mass = sum((Fraction(lo, SCALE) for lo, _ in patterns.values()), Fraction(0))
        high_mass = sum((Fraction(hi, SCALE) for _, hi in patterns.values()), Fraction(0))
        require(low_mass <= 1 <= high_mass, ("mass normalization", length, low_mass, high_mass))
    return patterns


def onset(slopes):
    return first_at_nested_length(slopes[:-1], 1)


def pack(counts, base):
    packed = 0
    for count in reversed(counts):
        packed = packed * base + count
    return packed


def check_pattern_discrepancy(name, patterns, length, frequencies, maximum):
    tolerance = (maximum - 1) * SCALE
    for vector in patterns:
        for axis, (count, (lo, hi)) in enumerate(zip(vector, frequencies)):
            require(length * hi - tolerance <= count * SCALE <= length * lo + tolerance,
                    ("pattern discrepancy", name, length, axis, vector, maximum))


def check_windows(name, word, frequencies, horizon, slopes=None, retained_floor=False):
    dimension = len(frequencies)
    base = horizon + 1
    weights = [base**letter for letter in range(dimension)]
    prefix = [0]
    for letter in word:
        prefix.append(prefix[-1] + weights[letter])

    maximum = 0
    target = 1 << (dimension - 1)
    first = None
    complete = 0
    missing_patterns = 0
    unresolved = []
    furthest_witness = 0
    progressions_seen = set()
    discrepancies = [None] * dimension
    for length in range(1, horizon + 1):
        patterns = {end - start for start, end in zip(prefix, prefix[length:])}
        count = len(patterns)
        maximum = max(maximum, count)
        if count >= target:
            if first is None:
                first = length
            progressions_seen.update(step for step in PROGRESSIONS if length % step == 0)
        if slopes is not None:
            predicted = rounding_patterns(slopes, length, with_mass=True)
            encoded = {pack(vector, base) for vector in predicted}
            require(patterns <= encoded, ("unexpected window", name, length, patterns - encoded))
            require(len(encoded) <= target, ("upper bound", name, length, len(encoded), target))
            require((len(encoded) == target) == (length >= onset(slopes)), ("onset", name, length))
            check_pattern_discrepancy(name, predicted, length, frequencies, target)
            if patterns == encoded:
                complete += 1
            else:
                missing = sorted(set(predicted) - {
                    tuple(value // weight % base for weight in weights) for value in patterns
                })
                missing_patterns += len(missing)
                for vector in missing:
                    start = find_pattern(slopes, length, vector, retained_floor)
                    if start is None:
                        unresolved.append((length, vector))
                    else:
                        furthest_witness = max(furthest_witness, start)
        for axis, (lo, hi) in enumerate(frequencies):
            digits = [value // weights[axis] % base for value in patterns]
            left, right = min(digits), max(digits)
            require(right - left <= count - 1, ("coordinate range", name, length, axis))
            negative_error = length * hi - left * SCALE
            positive_error = right * SCALE - length * lo
            error = max(negative_error, positive_error)
            if discrepancies[axis] is None or error > discrepancies[axis][0]:
                discrepancies[axis] = (error, length, left, right)

    for axis, (error, length, left, right) in enumerate(discrepancies):
        # Using the observed finite maximum makes this a stronger finite test
        # than using the unknown maximum over the whole infinite language.
        require(error <= (maximum - 1) * SCALE,
                ("discrepancy", name, length, axis, left, right, maximum))
    worst = ceil_div(max(error for error, *_ in discrepancies) * 1000, SCALE)
    return maximum, first, complete, missing_patterns, unresolved, furthest_witness, progressions_seen, worst


def check_constructions():
    windows = 0
    for dimension in (2, 3, 4):
        root = radical(dimension)
        multipliers = ((9, 10), (7, 8), (19, 20))[:dimension - 1]
        for label, slopes in (
            ("equal", [root] * (dimension - 1)),
            ("scaled", [multiply(root, bracket(Fraction(a, b))) for a, b in multipliers]),
        ):
            # The tails are nonzero rational multiples of distinct powers of
            # the Eisenstein radical. Taking adjacent differences is invertible.
            frequencies = tail_frequencies(slopes)
            expected_onset = onset(slopes)
            for floor_retained in (False, True):
                name = f"d={dimension} {label} {'retained' if floor_retained else 'surviving'}-floor"
                word = coloring(slopes, CONSTRUCTION_PREFIX, floor_retained)
                result = check_windows(name, word, frequencies, CONSTRUCTION_N, slopes, floor_retained)
                maximum, first, complete, missing, unresolved, furthest, _, _ = result
                windows += CONSTRUCTION_N * (len(word) + 1) - CONSTRUCTION_N * (CONSTRUCTION_N + 1) // 2
                require(maximum == 1 << (dimension - 1) and first == expected_onset,
                        ("finite onset witness", name, maximum, first, expected_onset))
                print(f"CONSTRUCTION {name} max={maximum} onset={first} "
                      f"complete_prefix_lengths={complete}/{CONSTRUCTION_N} "
                      f"extra_witnesses={missing - len(unresolved)} furthest_start={furthest} "
                      f"unresolved={unresolved}", flush=True)
                require(not unresolved, ("witness search exhausted", name, unresolved))
            if label == "equal":
                require(expected_onset == dimension - 1, ("equal-slope onset", dimension))
                initial = []
                for length in range(1, dimension):
                    observed = len(rounding_patterns(slopes, length))
                    expected = sum(comb(dimension - 1, k) for k in range(length + 1))
                    require(observed == expected, ("binomial counts", dimension, length))
                    initial.append(observed)
                print(f"BINOMIAL d={dimension} counts={initial}")

    d = 4
    slopes = [radical(d)] * (d - 1)
    prefix = "".join("ABCD"[letter] for letter in coloring(slopes, 13, False))
    require(prefix == "ABCDDDADBDCDA", ("d=4 prefix", prefix))
    positions = (0, 1, 2, 3, 4, 6, 7, 10)
    patterns = ["".join(sorted(prefix[start:start + 3])) for start in positions]
    require(patterns == ["ABC", "BCD", "CDD", "DDD", "ADD", "ABD", "BDD", "ACD"],
            ("d=4 witness factors", patterns))
    print(f"D4_WITNESS prefix={prefix} starts={positions} counts={','.join(patterns)}")
    print(f"CONSTRUCTION_TOTAL words=12 prefixes={CONSTRUCTION_PREFIX} "
          f"lengths=1..{CONSTRUCTION_N} scanned_windows={windows}", flush=True)


def check_prime_frequency_examples():
    # Distinct prime square roots are independent by the independent sign
    # automorphisms of their multiquadratic field. Common scaling preserves it.
    radicands = (2, 3, 5, 7, 11, 13)
    square_roots = []
    for radicand in radicands:
        value = radicand * SCALE**2
        low = isqrt(value)
        require(low**2 < value < (low + 1)**2, ("prime square-root bracket", radicand))
        square_roots.append((low, low + 1))
    for dimension in range(2, 7):
        weights = square_roots[:dimension]
        tails = [tuple(sum(weight[side] for weight in weights[i:]) for side in (0, 1))
                 for i in range(dimension)]
        slopes = [divide(tail, prior) for prior, tail in zip(tails, tails[1:])]
        word = coloring(slopes, 16_000, True)
        maximum, first, *_ = check_windows(f"prime square roots d={dimension}", word, normalize(weights), 80)
        require((maximum, first) == (1 << (dimension - 1), dimension - 1),
                ("prime square-root example", dimension, maximum, first))
        print(f"PRIME_ROOTS d={dimension} max={maximum} onset={first} prefix=16000 lengths=1..80")


def check_delays():
    for dimension in (3, 4):
        for horizon in (7, 31, 127):
            scale = horizon + 1
            slopes = [multiply(radical(dimension), bracket(Fraction(1, scale)))] * (dimension - 1)
            frequencies = tail_frequencies(slopes)
            first_full = onset(slopes)
            target = 1 << (dimension - 1)
            # A letter first appears when its nested level first reaches 1.
            # Count differences at those starts supply witnesses for every n<=T.
            starts = [0]
            for depth in range(1, dimension):
                ramp = first_at_nested_length(slopes[:depth], 1)
                starts.append(ramp - 1)
            stress_maximum, stress_first = 0, 0
            for length in range(1, max(first_full + 1, STRESS_N) + 1):
                predicted = rounding_patterns(slopes, length, with_mass=length <= horizon or length >= first_full - 1)
                require((len(predicted) == target) == (length >= first_full),
                        ("delayed onset", dimension, scale, length))
                check_pattern_discrepancy(f"delayed d={dimension} M={scale}", predicted, length, frequencies, target)
                if length <= STRESS_N and len(predicted) > stress_maximum:
                    stress_maximum, stress_first = len(predicted), length
                if length > horizon:
                    continue
                realized = set()
                for start in starts:
                    before = count_prefix(slopes, start)
                    after = count_prefix(slopes, start + length)
                    realized.add(tuple(b - a for a, b in zip(before, after)))
                require(len(predicted) == dimension and realized == set(predicted),
                        ("delayed exact patterns", dimension, scale, length, realized, predicted))
            full_witnesses = [find_pattern(slopes, first_full, vector)
                              for vector in sorted(rounding_patterns(slopes, first_full))]
            require(all(start is not None for start in full_witnesses),
                    ("delayed onset witness search exhausted", dimension, scale, full_witnesses))
            if stress_first < first_full:
                for vector in rounding_patterns(slopes, stress_first):
                    require(find_pattern(slopes, stress_first, vector) is not None,
                            ("delayed stress witness search exhausted", dimension, scale, stress_first, vector))
            print(f"DELAY d={dimension} M={scale} lengths=1..{horizon} rho={dimension} "
                  f"first_full={first_full} witness_starts={starts} "
                  f"max_through_{STRESS_N}={stress_maximum} first_max={stress_first} "
                  f"full_onset_witnesses={full_witnesses}", flush=True)


def normalize(weights):
    total = tuple(sum(weight[side] for weight in weights) for side in (0, 1))
    return tuple(divide(weight, total) for weight in weights)


def field_weights(dimension, rng):
    # Distinct powers of the radical, with positive rational coefficients.
    root = radical(dimension)
    power = ONE
    weights = []
    for _ in range(dimension):
        weights.append(multiply(power, bracket(Fraction(rng.randrange(1, 10), rng.randrange(1, 10)))))
        power = multiply(power, root)
    return weights


def billiard(velocities, offsets, length):
    def time_interval(axis, k):
        offset = offsets[axis]
        distance = (k * offset.denominator + offset.numerator) * SCALE**2
        low, high = velocities[axis]
        return distance // (offset.denominator * high), ceil_div(distance, offset.denominator * low)

    crossings = [0] * len(velocities)
    upcoming = [time_interval(axis, 0) for axis in range(len(velocities))]
    word = []
    for _ in range(length):
        first = min(range(len(velocities)), key=lambda axis: upcoming[axis][0])
        require(all(first == axis or upcoming[first][1] < lo for axis, (lo, _) in enumerate(upcoming)),
                ("billiard crossing order", upcoming))
        word.append(first)
        crossings[first] += 1
        upcoming[first] = time_interval(first, crossings[first])
    return word


def rotation(weights, angle, phase, length):
    total = tuple(sum(weight[side] for weight in weights) for side in (0, 1))
    boundaries = []
    low, high = 0, 0
    for a, b in weights[:-1]:
        low += a
        high += b
        boundaries.append(divide((low, high), total))
    lower_edges, upper_edges = list(zip(*boundaries))
    phase_lo, phase_hi = phase
    word = []
    for j in range(length):
        lo, hi = phase_lo + angle[0] * j, phase_hi + angle[1] * j
        require(lo // SCALE == hi // SCALE, ("rotation wrap", j))
        first = bisect_right(upper_edges, lo % SCALE)
        last = bisect_right(lower_edges, hi % SCALE)
        require(first == last, ("rotation boundary", j, first, last))
        word.append(first)
    return word


def substitution(coefficients, length):
    dimension = len(coefficients)
    images = [bytes(coefficients[j]) + bytes([j + 1]) for j in range(dimension - 1)]
    images.append(bytes(coefficients[-1]))
    word = bytes([0])
    while len(word) < length:
        word = b"".join(images[symbol] for symbol in word)[:length]

    # The incidence matrix has the coefficients as top row and ones on its
    # subdiagonal. Its Perron eigenvector is proportional to (1,r^-1,...).
    def polynomial(numerator):
        return numerator**dimension - sum(
            value * numerator**(dimension - index - 1) * SCALE**(index + 1)
            for index, value in enumerate(coefficients)
        )

    root = isolate_root(SCALE, (sum(coefficients) + 1) * SCALE, polynomial)
    inverse = divide(ONE, root)
    weights = [ONE]
    for _ in range(1, dimension):
        weights.append(multiply(weights[-1], inverse))
    return word, normalize(weights)


def check_stress():
    seed = 179603
    rng = Random(seed)
    stats = {}
    potential = []
    for dimension in (2, 3, 4):
        target = 1 << (dimension - 1)
        cases = []
        for trial in range(6):
            weights = field_weights(dimension, rng)
            offsets = [Fraction(rng.randrange(1, 42), 43) for _ in weights]
            cases.append(("billiard", trial, billiard(weights, offsets, STRESS_PREFIX), normalize(weights)))
            # Coprime field degrees exclude ties at a nonzero iterate.
            angle = multiply(radical(2 if dimension == 3 else 3), bracket(Fraction(trial + 1, 8)))
            widths = field_weights(dimension, rng)
            phase = bracket(Fraction(rng.randrange(1, 42), 43))
            cases.append(("rotation", trial, rotation(widths, angle, phase, STRESS_PREFIX), normalize(widths)))

        for repeat in range(1, 5):
            # This substitution is the left episturmian morphism at 0 repeated
            # 'repeat' times, composed with cyclic relabeling. Its d-th power
            # has a directive block covering all letters (periodic AR).
            # (x-1)p(x)=x^(d+1)-(repeat+1)x^d+(repeat-1)x+1.
            # Rouche just outside |x|=1 leaves one root outside, and equality
            # in the triangle inequality on |x|=1 forces x=1. Thus p is Pisot
            # and irreducible (a monic factor with all roots inside has
            # constant term zero, but p(0)=-1).
            coefficients = (repeat,) * (dimension - 1) + (1,)
            cases.append(("AR", coefficients, *substitution(coefficients, STRESS_PREFIX)))

        used = set()
        while len(used) < 6:
            tail = tuple(rng.randrange(1, 4) for _ in range(dimension - 1))
            leading = sum(tail) + rng.randrange(2, 6)
            coefficients = (leading,) + tail
            if coefficients in used:
                continue
            used.add(coefficients)
            # Strict dominance of the second term on the unit circle gives
            # d-1 roots inside. The same constant-term argument shows degree d.
            require(leading > 1 + sum(tail), ("Pisot dominance", coefficients))
            cases.append(("Pisot", coefficients, *substitution(coefficients, STRESS_PREFIX)))

        for family, parameters, word, frequencies in cases:
            name = f"d={dimension} {family} {parameters}"
            maximum, first, _, _, _, _, steps, error = check_windows(name, word, frequencies, STRESS_N)
            stats.setdefault((dimension, family), []).append((maximum, first, len(steps), error))
            if maximum < target:
                record = (name, maximum, target, frequencies, word[:64])
                potential.append(record)
                print(f"POTENTIAL_COUNTEREXAMPLE {record}", flush=True)

    for (dimension, family), group in stats.items():
        maxima = [maximum for maximum, _, _, _ in group]
        hits = [first for _, first, _, _ in group if first is not None]
        steps = sum(number for _, _, number, _ in group)
        error = max(error for _, _, _, error in group)
        print(f"STRESS d={dimension} family={family} words={len(group)} "
              f"maxima={min(maxima)}..{max(maxima)} first_hits={hits} "
              f"progressions_hit={steps}/{len(group) * len(PROGRESSIONS)} "
              f"max_error_rounded_up_milli={error}")
    print(f"STRESS_TOTAL seed={seed} words={sum(map(len, stats.values()))} "
          f"prefixes={STRESS_PREFIX} lengths=1..{STRESS_N} potential_counterexamples={len(potential)}", flush=True)
    require(not potential, "one or more stress words missed the threshold at the tested horizon")


def check_volume_models():
    # A is a union of half-open unit cubes in R^m x Z/q. Each admissible
    # ordered pair contributes an open cube of side 2 to the positive
    # correlation set. Count its constituent unit cubes using odd half-grid
    # test points, omitting only null cube boundaries.
    rng = Random(47323)
    for dimension, side, modulus in ((1, 3, 3), (2, 2, 3), (3, 2, 2)):
        coordinates = list(product(range(side), repeat=dimension))
        universe = list(product(coordinates, range(modulus)))
        offsets = list(product((-1, 0), repeat=dimension))
        unit_cells = {}
        for i, (a, g) in enumerate(universe):
            for j, (b, h) in enumerate(universe):
                diff = tuple(y - x for x, y in zip(a, b))
                unit_cells[i, j] = [(tuple(x + y for x, y in zip(diff, offset)), (h - g) % modulus)
                                    for offset in offsets]
        masks = (range(1, 1 << len(universe)) if dimension <= 2
                 else [rng.randrange(1, 1 << len(universe)) for _ in range(4096)])
        equalities = 0
        for mask in masks:
            selected = [i for i in range(len(universe)) if mask & (1 << i)]
            support = {cell for i in selected for j in selected for cell in unit_cells[i, j]}
            required = (1 << dimension) * len(selected)
            require(len(support) >= required,
                    ("volume inequality", dimension, modulus, mask, len(support), required))
            equalities += len(support) == required
        mode = "exhaustive" if dimension <= 2 else "seeded"
        print(f"VOLUME m={dimension} q={modulus} models={len(masks)} mode={mode} equalities={equalities}")


if __name__ == "__main__":
    check_constructions()
    check_prime_frequency_examples()
    check_delays()
    check_stress()
    check_volume_models()
    print("DISCREPANCY tested prefix factors satisfy |count_i-n*alpha_i| <= observed_K-1 "
          "and coordinate width <= observed_rho(n)-1. Rounding supports also satisfy the bound with K=2^(d-1).")
    print("ALL CHECKS PASSED")
