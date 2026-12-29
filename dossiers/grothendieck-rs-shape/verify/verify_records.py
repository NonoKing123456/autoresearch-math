"""Independent finite and symbolic checks from the definitions in PROOF_NOTE.md."""

from bisect import bisect_left
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from math import comb

import sympy as sp


# Digit c is the number of c-cross masks. The radix exceeds any count in
# these enumerations, so adding counts and multiplying by x can use integers.
COEFFICIENT_BITS = 128
RADIX = 1 << COEFFICIENT_BITS
DIGIT_MASK = RADIX - 1


def require(condition, context):
    if not condition:
        print(f"CHECK FAILED: {context}", flush=True)
        raise SystemExit(1)


def coefficients(encoded, degree):
    require(degree < COEFFICIENT_BITS, f"degree exceeds packing bound: {degree}")
    result = tuple((encoded >> (COEFFICIENT_BITS * c)) & DIGIT_MASK for c in range(degree + 1))
    require(encoded >> (COEFFICIENT_BITS * (degree + 1)) == 0, "coefficient outside degree")
    return result


def all_masks(degree):
    require(degree < COEFFICIENT_BITS, f"too many coins: {degree}")
    return (1 + RADIX) ** degree


def check_mass(distribution, degree, context):
    require(sum(distribution.values()) == all_masks(degree), f"mask mass: {context}")


def literal_permutations(n):
    """Route west/south inputs into north/east ports, tracking crossed labels."""
    cells = [(i, j) for j in range(1, n + 1) for i in range(n + 1 - j, 0, -1)]
    pair_bits = {
        (a, b): 1 << (a * n + b)
        for a in range(1, n + 1)
        for b in range(1, n + 1)
        if a < b
    }
    west = list(range(n + 1))
    exits = [0] * n
    distribution = defaultdict(int)

    def route(index, south, crossed, weight):
        if index == len(cells):
            distribution[tuple(exits)] += weight
            return
        i, j = cells[index]
        incoming_west = west[i]
        if i + j == n + 1:
            # A diagonal cell has no pipe entering from outside the staircase.
            west[i] = 0
            if i == 1:
                exits[j - 1] = incoming_west
            route(index + 1, incoming_west, crossed, weight)
        else:
            pair = (incoming_west, south) if incoming_west < south else (south, incoming_west)
            bit = pair_bits[pair]
            west[i] = south
            if i == 1:
                exits[j - 1] = incoming_west
            # Both coin outcomes have the identical elbow route for a recross.
            elbow_weight = weight * (1 + RADIX) if crossed & bit else weight
            route(index + 1, incoming_west, crossed, elbow_weight)
            if crossed & bit == 0:
                west[i] = incoming_west
                if i == 1:
                    exits[j - 1] = south
                route(index + 1, south, crossed | bit, weight * RADIX)
        west[i] = incoming_west

    route(0, 0, 0, 1)
    return distribution


def update(distribution, left, right):
    """On success move the larger entry into slot right when left > right."""
    result = defaultdict(int)
    for state, weight in distribution.items():
        if state[left] > state[right]:
            swapped = list(state)
            swapped[left], swapped[right] = swapped[right], swapped[left]
            result[tuple(swapped)] += weight * RADIX
            result[state] += weight
        else:
            result[state] += weight * (1 + RADIX)
    return result


def row_permutations(n):
    distribution = {tuple(range(1, n + 1)): 1}
    for i in range(n - 1, 0, -1):
        for j in range(1, n - i + 1):
            # Word slots are the reverse of the direction of larger entries.
            distribution = update(distribution, i + j - 1, i + j - 2)
    return distribution


def descending_sweep(distribution, cutoff, highest_bond):
    for bond in range(highest_bond, cutoff - 1, -1):
        distribution = update(distribution, bond - cutoff, bond + 1 - cutoff)
    return distribution


def finite_tag(n, y):
    k = n - y
    distribution = {(2,) * k + (1,): 1}
    draws = 0
    for s in range(1, y + 1):
        if s > 1:
            distribution = {word + (0,): weight for word, weight in distribution.items()}
        distribution = descending_sweep(distribution, -k, s - 2)
        draws += k + s - 1
    return distribution, draws


def packed_scans(cutoff, sweeps, tagged):
    """Use a fixed coordinate window. No occupied site can overtake its right edge."""
    initial = (2,) * (-cutoff) + ((1,) if tagged else (0,)) + (0,) * sweeps
    distribution = {initial: 1}
    draws = 0
    yield distribution, draws
    for s in range(1, sweeps + 1):
        distribution = descending_sweep(distribution, cutoff, s - 2)
        draws += s - 1 - cutoff
        check_mass(distribution, draws, f"packed scan {cutoff=}, {s=}, {tagged=}")
        yield distribution, draws


def longest_chain(word, increasing):
    ending = []
    for i, value in enumerate(word):
        earlier = (
            ending[j] for j in range(i)
            if (word[j] < value if increasing else word[j] > value)
        )
        ending.append(1 + max(earlier, default=0))
    return max(ending)


def row_insertion(word):
    rows = []
    for value in word:
        for row in rows:
            index = bisect_left(row, value)
            if index == len(row):
                row.append(value)
                break
            row[index], value = value, row[index]
        else:
            rows.append([value])
    return tuple(map(len, rows))


def suffix_records(word):
    records = set()
    largest = 0
    for label in reversed(word):
        if label > largest:
            records.add(label)
            largest = label
    return records


def strict_drops(word):
    inverse = {label: slot for slot, label in enumerate(word, start=1)}
    maxima = [max(inverse[a] for a in range(y, len(word) + 1)) for y in range(1, len(word) + 1)] + [0]
    return {label for label in range(1, len(word) + 1) if maxima[label - 1] > maxima[label]}


def check_staircases():
    masks = 0
    permutations = 0
    labels = 0
    passage_cases = 0
    height_cases = 0
    for n in range(1, 8):
        degree = comb(n, 2)
        literal = literal_permutations(n)
        check_mass(literal, degree, f"literal staircase {n=}")
        require(literal == row_permutations(n), f"literal and row staircase histograms: {n=}")
        masks += 1 << degree
        permutations += len(literal)
        for word in literal:
            require(sorted(word) == list(range(1, n + 1)), f"exit permutation: {word}")
            shape = row_insertion(word)
            records = suffix_records(word)
            require(records == strict_drops(word), f"strict drops and records: {word}")
            require(shape[0] == longest_chain(word, increasing=True), f"first row: {word}")
            require(len(shape) == longest_chain(word, increasing=False), f"first column: {word}")
            record_word = [label for label in word if label in records]
            require(all(a > b for a, b in zip(record_word, record_word[1:])), f"record chain: {word}")
            require(len(records) <= len(shape), f"record count bound: {word}")

        for y in range(1, n + 1):
            labels += 1
            k = n - y
            projection = defaultdict(int)
            record_mass = 0
            for word, weight in literal.items():
                state = tuple(2 if a > y else 1 if a == y else 0 for a in reversed(word))
                projection[state] += weight
                if y in suffix_records(word):
                    record_mass += weight
            finite, draws = finite_tag(n, y)
            require(draws <= degree, f"finite scan draws: {n=}, {y=}")
            check_mass(finite, draws, f"finite tag {n=}, {y=}")
            elevation = all_masks(degree - draws)
            require(projection == {state: weight * elevation for state, weight in finite.items()},
                    f"three-class word histogram: {n=}, {y=}")
            if k == 0:
                require(record_mass == all_masks(degree), f"maximum label record: {n=}")
                continue
            tag_state, extended_draws = list(packed_scans(-k - 2, y, tagged=True))[-1]
            passage_mass = 0
            for state, weight in tag_state.items():
                twos = [position for position, label in enumerate(state) if label == 2]
                if state.index(1) < twos[-k]:
                    passage_mass += weight
            common_degree = max(degree, extended_draws)
            require(record_mass * all_masks(common_degree - degree) ==
                    passage_mass * all_masks(common_degree - extended_draws),
                    f"record and extended passage probabilities: {n=}, {y=}")
            passage_cases += 1

            cutoff = -k - 2
            binary, binary_draws = list(packed_scans(cutoff, y, tagged=False))[-1]
            common_degree = max(degree, binary_draws)
            for prefix in range(n + 1):
                empirical = defaultdict(int)
                for word, weight in literal.items():
                    empirical[sum(a > y for a in word[:prefix])] += weight
                packed = defaultdict(int)
                for state, weight in binary.items():
                    tail = sum(value == 2 for value in state[y - prefix - cutoff:])
                    packed[min(k, tail)] += weight
                require({count: weight * all_masks(common_degree - degree) for count, weight in empirical.items()}
                        == {count: weight * all_masks(common_degree - binary_draws) for count, weight in packed.items()},
                        f"prefix height distribution: {n=}, {y=}, {prefix=}")
                height_cases += 1

        if n == 3:
            require(coefficients(literal[(2, 1, 3)], degree) == (0, 1, 0, 0), "213 probability")
            require(coefficients(literal[(1, 3, 2)], degree) == (0, 2, 1, 0), "132 probability")
            require(len(suffix_records((2, 1, 3))) == 1 and len(row_insertion((2, 1, 3))) == 2,
                    "213 strict record/LDS witness")

    print(f"Staircases n=1..7: {masks} masks, {permutations} output words, {labels} projected histograms agree coefficientwise.", flush=True)
    print("RS witnesses: 213 has Q=1 and LDS=2; probabilities are p*q^2 for 213 and p*q*(1+q) for 132.", flush=True)
    print(f"Extended rank passage: {passage_cases} finite/packed comparisons agree for every p; two extra particles.", flush=True)
    print(f"Prefix height: {height_cases} literal/packed count histograms agree coefficientwise.", flush=True)


def tail_moment(distribution, cutoff, threshold):
    return sum(weight * sum(value == 2 for value in word[max(0, threshold + 1 - cutoff):])
               for word, weight in distribution.items())


def check_tag_identity():
    cases = 0
    for s in range(1, 6):
        cutoff = -2 * s - 3
        tagged, tag_draws = list(packed_scans(cutoff, s, tagged=True))[-1]
        binary_scans = list(packed_scans(cutoff, s, tagged=False))
        previous, old_draws = binary_scans[s - 1]
        binary, draws = binary_scans[s]
        require(tag_draws == draws, f"tag/binary draw counts: {s=}")
        require(draws + (s - cutoff).bit_length() < COEFFICIENT_BITS, "tail moment packing bound")
        projection = defaultdict(int)
        for state, weight in tagged.items():
            projection[tuple(2 if value == 2 else 0 for value in state)] += weight
        require(projection == binary, f"binary projection: {s=}")
        for d in range(-s - 1, s + 2):
            tag_cdf = sum(weight for state, weight in tagged.items() if cutoff + state.index(1) <= d)
            occupied_tail = sum(weight * sum(value > 0 for value in state[d + 1 - cutoff:])
                                for state, weight in tagged.items())
            shifted_tail = tail_moment(previous, cutoff, d - 1) * all_masks(draws - old_draws)
            require(occupied_tail == shifted_tail, f"shifted occupied projection: {s=}, {d=}")
            # Move subtraction to the other side. Both coefficient vectors are nonnegative.
            require(tag_cdf + shifted_tail == all_masks(draws) + tail_moment(binary, cutoff, d),
                    f"tag CDF identity (1): {s=}, {d=}")
            cases += 1
    print(f"Identity (1): {cases} tag CDFs and shifted tail moments agree coefficientwise for s=1..5, -s-1<=d<=s+1.", flush=True)


@lru_cache(maxsize=None)
def geometric_configurations(rows, columns, maximum):
    """Count feasible waiting-time rectangles grouped by total failures."""
    if maximum < 0:
        return {}
    grid = [[0] * (columns + 1) for _ in range(rows + 1)]
    counts = defaultdict(int)

    def fill(index, failures):
        if index == rows * columns:
            counts[failures] += 1
            return
        i, j = divmod(index, columns)
        i += 1
        j += 1
        parent = max(grid[i - 1][j], grid[i][j - 1])
        for wait in range(maximum - parent + 1):
            grid[i][j] = parent + wait
            fill(index + 1, failures + wait)

    fill(0, 0)
    return counts


def check_binary_hops():
    cases = 0
    cutoff = -13
    for s, (distribution, draws) in enumerate(packed_scans(cutoff, 5, tagged=False)):
        if s == 0:
            continue
        rank_distribution = defaultdict(int)
        for state, weight in distribution.items():
            ranks = tuple(cutoff + position for position in reversed(range(len(state))) if state[position] == 2)
            rank_distribution[ranks[:3]] += weight
        for j in range(1, 4):
            for m in range(1, 4):
                scan_mass = sum(weight for ranks, weight in rank_distribution.items() if ranks[j - 1] >= m - j)
                scan_counts = coefficients(scan_mass, draws)
                waits = geometric_configurations(j, m, s - m)
                for p in (Fraction(1, 3), Fraction(1, 2), Fraction(2, 3)):
                    q = 1 - p
                    scan_probability = sum((count * p**c * q**(draws - c)
                                            for c, count in enumerate(scan_counts)), Fraction(0))
                    hop_probability = p ** (j * m) * sum((count * q**r for r, count in waits.items()), Fraction(0))
                    require(scan_probability == hop_probability,
                            f"binary hop cutoff CDF: {j=}, {m=}, {s=}, {p=}, {scan_probability=}, {hop_probability=}")
                    cases += 1
    print(f"Geometric last passage: {cases} exact CDF comparisons (ranks and hops 1..3, sweeps 1..5, p=1/3,1/2,2/3).", flush=True)


def check_symbolic_reductions():
    p, q, a, b, c = sp.symbols("p q a b c", positive=True)
    z = sp.Symbol("z", real=True)
    u = (sp.sqrt(b - z) - sp.sqrt(q * b))**2 / p
    h = -a + (sp.sqrt(p * b) - sp.sqrt(q * a))**2
    require(sp.expand(h.subs(p, 1 - q) + (sp.sqrt(q * b) + sp.sqrt((1 - q) * a))**2 - b) == 0,
            "moving-branch inverse square identity")
    time = c + (q * (a + c) + 2 * sp.sqrt(q * a * c)) / p
    require(sp.expand((p * time - (sp.sqrt(q * a) + sp.sqrt(c))**2).subs(q, 1 - p)) == 0,
            "last-passage shape after restoring one sweep per hop")

    for expr, expected in ((u, p * b / q), (sp.diff(u, b), 0), (sp.diff(u, z), -1)):
        require(sp.simplify((expr.subs(z, -p * b / q) - expected).subs(p, 1 - q)) == 0,
                f"matching value/gradient at branch boundary: {expr}")
    direction = sp.diff(u, b) + sp.diff(u, z)
    substituted = direction.subs(z, b - (sp.sqrt(q * b) + sp.sqrt(p * a))**2)
    require(sp.simplify(substituted + sp.sqrt(q * a / (p * b))) == 0,
            "slope-one derivative on moving branch")

    v = sp.Symbol("v", positive=True)
    x = (sp.sqrt(p * (1 - v)) + sp.sqrt(q * v))**2
    hv = h.subs({a: 1 - v, b: v}, simultaneous=True)
    require(sp.simplify((x + hv - v).subs(q, 1 - p)) == 0, "arc coordinate from rank position")

    position = sp.Symbol("position", positive=True)
    root = (sp.sqrt(position) - sp.sqrt(q * v))**2 / p
    cdf = -sp.diff(root, v)
    for edge, value, expected_cdf in ((q * v, 0, 0), (v / q, v / q - v, 1)):
        require(sp.simplify((root.subs(position, edge) - value).subs(p, 1 - q)) == 0,
                f"height match at {edge}")
        require(sp.simplify((cdf.subs(position, edge) - expected_cdf).subs(p, 1 - q)) == 0,
                f"CDF match at {edge}")
    w = sp.Symbol("w", positive=True)
    arc_root = (sp.sqrt(p * w) + sp.sqrt(q * v))**2
    require(sp.simplify(root.subs(position, arc_root) - w) == 0, "height at saturation")
    require(sp.simplify(cdf.subs(position, arc_root) - sp.sqrt(q * w / (p * v))) == 0,
            "left CDF at the arc")

    theta = sp.Symbol("theta", real=True)
    rho = sp.sqrt(q / p)
    transformed_density = 2 * sp.sin(theta) * sp.cos(theta) - 2 * rho * sp.sin(theta)**2
    primitive = sp.sin(theta)**2 - rho * (theta - sp.sin(theta) * sp.cos(theta))
    alpha = sp.acos(sp.sqrt(q))
    require(sp.trigsimp(sp.diff(primitive, theta) - transformed_density) == 0, "arc mass antiderivative")
    require(sp.simplify((primitive.subs(theta, alpha) - primitive.subs(theta, 0) - (1 - rho * alpha))
                        .subs(p, 1 - q)) == 0, "arc mass endpoint evaluation")
    print("Symbolic identities: hop-time shape, inverse and boundary gradient, directional density, height joins, arc jump, and arc mass.", flush=True)


def check_stationary_last_passage():
    def flip(horizontal, vertical, bulk):
        return bulk + max(horizontal - vertical, 0), bulk + max(vertical - horizontal, 0), min(horizontal, vertical)

    r = Fraction(2, 3)
    t = Fraction(3, 5)
    for horizontal in range(9):
        for vertical in range(9):
            for bulk in range(9):
                outgoing = flip(horizontal, vertical, bulk)
                require(flip(*outgoing) == (horizontal, vertical, bulk), "stationary involution")
                out_h, out_v, leftover = outgoing
                require(r**horizontal * t**vertical * (r * t)**bulk == r**out_h * t**out_v * (r * t)**leftover,
                        "stationary weight balance")

    h, v, w = sp.symbols("h v w", nonnegative=True, integer=True)
    # Exponents of r and t with q=r*t. Check both symbolic order regions.
    for incoming, outgoing in (((h + v, v, w), (w + h, w, v)),
                               ((h, h + v, w), (w, w + v, h))):
        require(tuple(incoming[i] + incoming[2] for i in range(2)) ==
                tuple(outgoing[i] + outgoing[2] for i in range(2)), "symbolic stationary balance")

    r, q, a, c, ratio = sp.symbols("r q a c ratio", positive=True)
    mean = c * r / (1 - r) + a * q / (r - q)
    r_star = (q + ratio) / (1 + ratio)
    require(sp.factor(sp.diff(mean, r).subs({r: r_star, a: c * ratio**2 / q})) == 0,
            "stationary characteristic derivative")
    shape = (q * (a + c) + 2 * c * ratio) / (1 - q)
    require(sp.factor((mean.subs(r, r_star) - shape).subs(a, c * ratio**2 / q)) == 0,
            "stationary shape at characteristic parameter")
    print("Stationary last passage: 729 exact local checks, symbolic balance in both orderings, and characteristic shape minimization.", flush=True)


def main():
    check_staircases()
    check_tag_identity()
    check_binary_hops()
    check_symbolic_reductions()
    check_stationary_last_passage()
    print("ALL CHECKS PASSED", flush=True)


if __name__ == "__main__":
    main()
