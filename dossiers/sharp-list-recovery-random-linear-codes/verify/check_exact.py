from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
from math import factorial, gcd

ZERO = Fraction(0)
SCALE = 1 << 112


def require(condition, claim, detail=None):
    if not condition:
        print(f"FAIL {claim} {detail!r}", flush=True)
        raise SystemExit(1)


class Field:
    # Polynomial coefficients are packed as base-p digits, low degree first.
    def __init__(self, p, modulus):
        self.p = p
        self.q = q = p ** (len(modulus) - 1)
        self.elements = range(q)
        degree = len(modulus) - 1
        digits = [tuple(i // p**j % p for j in range(degree)) for i in range(q)]
        powers = [p**j for j in range(degree)]
        self.add = [
            [sum((x + y) % p * pp for x, y, pp in zip(a, b, powers)) for b in digits]
            for a in digits
        ]
        self.neg = [row.index(0) for row in self.add]
        self.mul = []
        for a in digits:
            row = []
            for b in digits:
                coeff = [0] * (2 * degree - 1)
                for i, x in enumerate(a):
                    for j, y in enumerate(b):
                        coeff[i + j] += x * y
                for i in range(2 * degree - 2, degree - 1, -1):
                    for j, c in enumerate(modulus[:-1]):
                        coeff[i - degree + j] -= coeff[i] * c
                row.append(sum((coeff[j] % p) * powers[j] for j in range(degree)))
            self.mul.append(row)
        require(all(row.count(1) == 1 for row in self.mul[1:]), "field inverses", q)

    def add_all(self, entries):
        result = 0
        for entry in entries:
            result = self.add[result][entry]
        return result

    def dot(self, left, right):
        return self.add_all(self.mul[a][b] for a, b in zip(left, right))

    def maps(self, width, rank=None):
        # An independent representative for every output entropy, namely an RREF row basis.
        ranks = range(width + 1) if rank is None else (rank,)
        for d in ranks:
            for pivots in combinations(range(width), d):
                free = [(i, j) for i, pivot in enumerate(pivots)
                        for j in range(pivot + 1, width) if j not in pivots]
                for values in product(self.elements, repeat=len(free)):
                    rows = [[0] * width for _ in pivots]
                    for i, j in enumerate(pivots):
                        rows[i][j] = 1
                    for (i, j), value in zip(free, values):
                        rows[i][j] = value
                    yield tuple(map(tuple, rows))

    def project(self, rows, point):
        return tuple(self.dot(row, point) for row in rows)

    def points(self, basis, width):
        return frozenset(
            tuple(self.dot(coeff, column) for column in zip(*basis)) if basis
            else (0,) * width
            for coeff in product(self.elements, repeat=len(basis))
        )


FIELDS = {
    2: Field(2, (0, 1)),
    3: Field(3, (0, 1)),
    4: Field(2, (1, 1, 1)),
    5: Field(5, (0, 1)),
    7: Field(7, (0, 1)),
    8: Field(2, (1, 1, 0, 1)),
    9: Field(3, (1, 0, 1)),
}


def ceil_div(numerator, denominator):
    return -(-numerator // denominator)


@cache
def log_unit_bounds(numerator, denominator):
    # log(x)=2*atanh(z) on 1 <= x <= 2. Propagate bounds on S*z**k
    # with outward-rounded integer operations and bound the geometric tail.
    z = SCALE * (numerator - denominator)
    lower = z // (numerator + denominator)
    upper = ceil_div(z, numerator + denominator)
    square_lo = lower**2 // SCALE
    square_hi = ceil_div(upper**2, SCALE)
    lo = hi = 0
    for i in range(40):
        lo += 2 * lower // (2 * i + 1)
        hi += ceil_div(2 * upper, 2 * i + 1)
        lower = lower * square_lo // SCALE
        upper = ceil_div(upper * square_hi, SCALE)
    # z <= 1/3, so 2/(1-z*z) <= 9/4.
    return lo, hi + ceil_div(9 * upper, 4 * 81)


@cache
def log_bounds(integer):
    exponent = integer.bit_length() - 1
    unit_lo, unit_hi = log_unit_bounds(integer, 1 << exponent)
    two_lo, two_hi = log_unit_bounds(2, 1)
    return exponent * two_lo + unit_lo, exponent * two_hi + unit_hi


def signature(weights):
    common = gcd(*weights)
    return tuple(sorted(weight // common for weight in weights if weight))


def add_log(expression, base, coefficient):
    if base != 1:
        expression[base] += coefficient
        if not expression[base]:
            del expression[base]


@cache
def entropy(weights):
    total = sum(weights)
    expression = Counter()
    add_log(expression, total, Fraction(1))
    for weight, count in Counter(weights).items():
        add_log(expression, weight, -Fraction(weight * count, total))
    return expression


def log_identity(expression):
    # Split overlapping bases by gcd. Pairwise coprime bases detect exact zero.
    factors = Counter(expression)
    while True:
        shared = next(((a, b, gcd(a, b)) for a, b in combinations(factors, 2)
                       if gcd(a, b) != 1), None)
        if shared is None:
            return not factors
        a, b, common = shared
        ea, eb = factors.pop(a), factors.pop(b)
        add_log(factors, common, ea + eb)
        add_log(factors, a // common, ea)
        add_log(factors, b // common, eb)


def sign(*terms):
    expression = Counter()
    for factor, term in terms:
        for base, coefficient in term.items():
            add_log(expression, base, factor * coefficient)
    lo = hi = ZERO
    for base, coefficient in expression.items():
        a, b = log_bounds(base)
        if coefficient < 0:
            a, b = b, a
        lo += coefficient * a
        hi += coefficient * b
    if lo > 0:
        return 1
    if hi < 0:
        return -1
    require(log_identity(expression), "entropy comparison unresolved", expression)
    return 0


def counts(probabilities):
    denominator = 1
    for probability in probabilities:
        denominator = denominator * probability.denominator // gcd(
            denominator, probability.denominator
        )
    return tuple(int(probability * denominator) for probability in probabilities)


def tilt(field, subset, rho):
    high = (1 - rho) / len(subset)
    low = rho / (field.q - len(subset))
    return counts([high if t in subset else low for t in field.elements])


def multiplicities(field):
    return product(range(field.p), repeat=field.q - 1)


def candidate_powers(field):
    if field.q != 7:
        return list(multiplicities(field))
    patterns = [powers for powers in multiplicities(field)
                if sum(power != 0 for power in powers) <= 2]
    patterns.extend((power,) * (field.q - 1) for power in range(1, field.p))
    patterns.append(tuple(range(1, field.p)))
    return patterns


def convolve(field, left, right, coefficient=1):
    result = [0] * field.q
    for x, u in enumerate(left):
        if u:
            for y, v in enumerate(right):
                result[field.add[x][field.mul[coefficient][y]]] += u * v
    return tuple(result)


def noise(field, subset, rho, powers):
    law = (1,) + (0,) * (field.q - 1)
    tilted = tilt(field, subset, rho)
    for coefficient, power in enumerate(powers, 1):
        for _ in range(power):
            law = convolve(field, law, tilted, coefficient)
    return law


def affine(field, subset, scalar, shift):
    return frozenset(field.add[field.mul[scalar][x]][shift] for x in subset)


def finite_field_checks():
    examined = 0
    inequalities = 0
    for q, field in FIELDS.items():
        for ell in range(2, q):
            rho = Fraction(q - ell, 3 * q)
            uniform_weight = Fraction(q) * rho / (q - ell)
            lower = rho + uniform_weight * (1 - Fraction(ell, q) - rho)
            for entries in combinations(field.elements, ell):
                subset = frozenset(entries)
                examined += 1
                moves = {(a, t) for a in range(1, q) for t in field.elements
                         if affine(field, subset, a, t) == subset}
                periods = {t for a, t in moves if a == 1}
                require(gcd(q, ell) % len(periods) == 0, "period divisibility", (q, subset))
                if ell == q - 1:
                    z = next(x for x in field.elements if x not in subset)
                    expected = {(a, field.add[z][field.neg[field.mul[a][z]]])
                                for a in range(1, q)}
                    require(moves == expected, "omitted-symbol moves", (q, subset))
                if ell == 2:
                    x, y = entries
                    swap_shift = field.add[x][y]
                    require(moves == {(1, 0), (field.neg[1], swap_shift)},
                            "pair moves", (q, subset))
                tilted = tilt(field, subset, rho)
                total = sum(tilted) ** 2
                for a in range(1, q):
                    scaled = [0] * q
                    for x in field.elements:
                        scaled[field.mul[a][x]] = tilted[x]
                    for b in range(1, q):
                        law = convolve(field, scaled, tilted, b)
                        for t in field.elements:
                            miss = sum(law[x] for x in field.elements
                                       if field.add[x][t] not in subset)
                            require(miss * lower.denominator >= total * lower.numerator,
                                    "two-symbol miss gap", (q, subset, a, b, t))
                            inequalities += 1
    print(f"PASS finite fields and stabilizers lists={examined} two-input miss inequalities={inequalities}",
          flush=True)


def multinomial(frequencies):
    result = factorial(sum(frequencies))
    for count in frequencies:
        result //= factorial(count)
    return result


def occurrence_checks():
    inclusions = 0
    for q, max_n in [(2, 4), (3, 4), (4, 3)]:
        field = FIELDS[q]
        for n in range(1, max_n + 1):
            spaces = [tuple(field.points(mat, n) for mat in field.maps(n, d))
                      for d in range(n + 1)]
            for k, codes in enumerate(spaces):
                require(len(codes) == len(set(codes)), "subspace enumeration", (q, n, k))
                for s, subspaces in enumerate(spaces):
                    formula = Fraction(1)
                    for j in range(s):
                        formula *= Fraction(q**k - q**j, q**n - q**j)
                    for subspace in subspaces:
                        measured = Fraction(sum(subspace <= code for code in codes), len(codes))
                        require(measured == formula, "containment product", (q, n, k, s))
                        require(measured <= Fraction(1, q ** ((n - k) * s)),
                                "containment bound", (q, n, k, s))
                        inclusions += 1
    fiber_cases = 0
    for q in (2, 3, 4):
        field = FIELDS[q]
        rows = ((0, 0), (1, 0), (0, 1), (1, 1), (1, 1))
        matrices = set(permutations(rows))
        forms = [m for m in product(field.elements, repeat=2) if any(m)]
        for a, b in product(forms, repeat=2):
            left_seq = tuple(field.dot(a, row) for row in rows)
            right_type = Counter(field.dot(b, row) for row in rows)
            predicted = 0
            if Counter(left_seq) == right_type:
                predicted = 1
                for value in right_type:
                    multiplicities_in_fiber = Counter(row for row in rows if field.dot(b, row) == value)
                    predicted *= multinomial(list(multiplicities_in_fiber.values()))
            actual = sum(tuple(field.dot(b, row) for row in mat) == left_seq for mat in matrices)
            require(actual == predicted, "type fiber count", (q, a, b))
            fiber_cases += 1
    print(f"PASS random-subspace containment cases={inclusions} and type-fiber counts={fiber_cases}",
          flush=True)


def witness_atoms(atoms):
    weights = counts([probability for _, _, probability in atoms])
    return [(t, s, w) for (t, s, _), w in zip(atoms, weights) if w]


def baseline(field, ell, rho):
    subsets = [frozenset(s) for s in combinations(field.elements, ell)]
    with_zero = sum(0 in s for s in subsets)
    atoms = [((), s, (1 - rho) / with_zero if 0 in s else rho / (len(subsets) - with_zero))
             for s in subsets]
    return witness_atoms(atoms)


def odd_pair(field, rho):
    directions = sorted({tuple(sorted({a, field.neg[a]})) for a in range(1, field.q)})
    atoms = []
    for entries in directions:
        subset = frozenset(entries)
        weights = tilt(field, subset, rho)
        for t, weight in enumerate(weights):
            atoms.append(((t,), affine(field, subset, 1, t),
                          Fraction(weight, len(directions) * sum(weights))))
    return witness_atoms(atoms)


def even_pair(field, rho, width, zero_mass):
    atoms = []
    cosets = sorted({tuple(sorted((a, field.add[a][1]))) for a in field.elements})
    for direction in range(1, field.q):
        for bits in product(range(2), repeat=width):
            bit_mass = zero_mass if not any(bits) else (1 - zero_mass) / (2**width - 1)
            t = tuple(field.mul[direction][bit] for bit in bits)
            for rep, other in cosets:
                s = frozenset((field.mul[direction][rep], field.mul[direction][other]))
                coset_mass = 1 - rho if rep == 0 else rho / (len(cosets) - 1)
                atoms.append((t, s, bit_mass * coset_mass / (field.q - 1)))
    return witness_atoms(atoms)


def test_candidate(field, atoms, rho, moves, target, expected_anchor=True):
    # Count outcomes directly from a joint table, convolutions and RREF projections.
    width = len(atoms[0][0])
    sets = sorted({s for _, s, _ in atoms}, key=lambda s: tuple(sorted(s)))
    translates = {s: [affine(field, s, 1, t) for t in field.elements] for s in sets}
    tilted_entropy = entropy(signature(tilt(field, sets[0], rho)))
    if expected_anchor:
        actual_rho = Fraction(sum(w for _, s, w in atoms if 0 not in s), sum(w for _, _, w in atoms))
        require(actual_rho == rho, "anchor miss probability", (field.q, width, actual_rho))
    for a, v in moves:
        require(all(affine(field, s, a, field.dot(v, t)) == s for t, s, _ in atoms),
                "candidate move support", (field.q, a, v))

    shifts = {}
    for b in product(field.elements, repeat=width):
        shifts.setdefault(tuple(translates[s][field.dot(b, t)] for t, s, _ in atoms), b)
    # An identical translated list for every atom gives the same channel for all noises.
    set_id = {s: i for i, s in enumerate(sorted(set().union(*map(set, translates.values())),
                                               key=lambda s: tuple(sorted(s))))}
    id_translates = {s: [set_id[t] for t in values] for s, values in translates.items()}
    noise_families = set()
    powers_to_check = candidate_powers(field)
    for powers in powers_to_check:
        channels = [noise(field, s, rho, powers) for s in sets]
        scale = gcd(*(w for pmf in channels for w in pmf))
        noise_families.add(tuple(tuple(w // scale for w in pmf) for pmf in channels))
    tables = []
    for family in noise_families:
        per_set = {}
        denominator = sum(family[0])
        for s, pmf in zip(sets, family):
            require(sum(pmf) == denominator, "reduced noise kernel denominators", (field.q, width))
            per_set[s] = pmf
        for shifted in shifts:
            conditional_entries = []
            for (t, s, weight), shifted_set in zip(atoms, shifted):
                entries = Counter()
                for z, mass in enumerate(per_set[s]):
                    if mass:
                        entries[id_translates[shifted_set][z]] += weight * mass
                conditional_entries.append(tuple(entries.items()))
            tables.append(conditional_entries)

    compared = equalities = projections = 0
    seen = set()
    for rows in field.maps(width):
        j = len(rows)
        q_ids = [field.project(rows, t) for t, _, _ in atoms]
        q_counts = Counter()
        for key, (_, _, weight) in zip(q_ids, atoms):
            q_counts[key] += weight
        h_projection = entropy(signature(list(q_counts.values())))
        require(sign((1, h_projection), (-j, tilted_entropy)) >= 0,
                "core projection constraint", (field.q, rho, rows))
        for table in tables:
            joint = Counter()
            for key, entries in zip(q_ids, table):
                for s, weight in entries:
                    joint[key, s] += weight
            law = signature(list(joint.values()))
            if (j, law) not in seen:
                order = sign((1, entropy(law)), (-j, tilted_entropy), *target)
                require(order >= 0, "entropy test below claimed candidate minimum",
                        (field.q, width, rho, rows, law))
                equalities += order == 0
                seen.add((j, law))
            compared += 1
        projections += 1
    require(equalities, "candidate minimum attained", (field.q, rho, width))
    return projections, len(shifts), len(noise_families), compared, len(powers_to_check)


def common_entropy(atoms):
    list_counts = Counter()
    for _, s, w in atoms:
        list_counts[s] += w
    return entropy(signature(list(list_counts.values())))


def candidate_checks():
    cases = [(3, 2, Fraction(1, 6)), (4, 2, Fraction(1, 16)),
             (4, 3, Fraction(1, 8)), (5, 3, Fraction(1, 5)),
             (7, 2, Fraction(1, 100)), (8, 4, Fraction(1, 8))]
    for q, ell, rho in cases:
        field = FIELDS[q]
        atoms = baseline(field, ell, rho)
        h = entropy(signature(tilt(field, atoms[0][1], rho)))
        log_n_over_q = {len({s for _, s, _ in atoms}): Fraction(1), q: Fraction(-1)}
        if ell == q - 1:
            require(sign((1, common_entropy(atoms)), (-1, h)) == 0,
                    "omitted-symbol baseline K=h", q)
        else:
            require(sign((1, common_entropy(atoms)), (-1, h), (-1, log_n_over_q)) == 0,
                    "baseline closed form", (q, ell, rho))
        result = test_candidate(field, atoms, rho, [(1, ())], [(-1, common_entropy(atoms))])
        print(f"PASS baseline q={q} ell={ell} rho={rho} patterns={result[4]} tests={result[3]}",
              flush=True)

    for q, rho, reflection_wins in [(5, Fraction(1, 10), False),
                                    (7, Fraction(1, 100), True), (7, Fraction(1, 4), False)]:
        field = FIELDS[q]
        atoms = odd_pair(field, rho)
        h = entropy(signature(tilt(field, atoms[0][1], rho)))
        direction_entropy = {(q - 1) // 2: Fraction(1)}
        require((sign((1, direction_entropy), (-1, h)) > 0) == reflection_wins,
                "odd-pair crossover comparison", (q, rho))
        two = field.add[1][1]
        result = test_candidate(field, atoms, rho, [(1, (0,)), (field.neg[1], (two,))],
                                [(-1, direction_entropy)])
        print(f"PASS odd-pair candidate q={q} rho={rho} F=A tests={result[3]} "
              f"patterns={result[4]} 2A>K={reflection_wins}", flush=True)

    for q, rho, width, zero_mass in [
        (4, Fraction(1, 4), 1, Fraction(1, 4)),
        (4, Fraction(1, 16), 1, Fraction(1, 4)),
        (4, Fraction(1, 16), 2, Fraction(1, 3)),
        (4, Fraction(1, 16), 3, Fraction(1, 8)),
        (4, Fraction(1, 16), 4, Fraction(1, 16)),
        (8, Fraction(1, 8), 2, Fraction(1, 4)),
    ]:
        field = FIELDS[q]
        atoms = even_pair(field, rho, width, zero_mass)
        h = entropy(signature(tilt(field, atoms[0][1], rho)))
        k = common_entropy(baseline(field, 2, rho))
        a = entropy(signature(counts([zero_mass] + [(1 - zero_mass) / (2**width - 1)]
                                                  * (2**width - 1))))
        e = [(1, a), (1 - zero_mass, {q - 1: Fraction(1)})]
        require(sign(*e, (-width, h)) >= 0, "even-pair feasibility in (2)", (q, rho, width))
        core = Counter()
        for t, _, w in atoms:
            core[t] += w
        require(sign((1, entropy(signature(list(core.values())))), (-1, a),
                     (zero_mass - 1, {q - 1: Fraction(1)})) == 0,
                "even-pair core entropy E", (q, rho, width))
        result = test_candidate(field, atoms, rho,
                                [(1, v) for v in product(range(2), repeat=width)],
                                [(-1, k), (-1, a), (width, h)])
        print(f"PASS even-pair candidate q={q} rho={rho} s={width} x={zero_mass} "
              f"F=K+a_s(x)-sh projections={result[0]} patterns={result[4]} tests={result[3]}",
              flush=True)
        if q == 4 and width == 1:
            require(sign((2, k), (2, a), (-2, h),
                         (-1, {4: Fraction(1), 3: Fraction(1, 2)})) == 0,
                    "q=4 coefficient of uniform scalar core", rho)
    # Compare q^2*3 with 6^2 after exponentiating twice the base-4 comparison.
    # The witness expression exceeds the uniform-code reference for every rho.
    require(4**2 * 3 > 6**2, "q=4 strict comparison")
    print("PASS q=4 scalar-witness comparison 4^2*3=48 > 6^2=36", flush=True)


def repeated_projection_checks():
    field = FIELDS[4]
    rho = Fraction(1, 8)
    checked = strict = 0
    for atoms in (baseline(field, 2, rho), even_pair(field, rho, 1, Fraction(1, 4))):
        width = len(atoms[0][0])
        kernels = {s: tilt(field, s, rho) for _, s, _ in atoms}
        h = entropy(signature(next(iter(kernels.values()))))
        core = Counter()
        for t, _, weight in atoms:
            core[t] += weight
        core_entropy = entropy(signature(list(core.values())))
        for repeat in (1, 2, 3):
            law = Counter()
            for t, s, weight in atoms:
                for values in product(field.elements, repeat=repeat):
                    probability_weight = weight
                    for value in values:
                        probability_weight *= kernels[s][value]
                    law[t + values] += probability_weight
            ambient = width + repeat
            core_axis = (1,) + (0,) * repeat
            for rows in field.maps(ambient):
                if not rows:
                    continue
                j = int(bool(width and core_axis in field.points(rows, ambient)))
                marginal = Counter()
                for point, weight in law.items():
                    marginal[field.project(rows, point)] += weight
                measured = entropy(signature(list(marginal.values())))
                order = sign((1, measured), (-j, core_entropy), (j - len(rows), h))
                require(order >= 0, "repeated projection entropy floor", (width, repeat, rows))
                if not j:
                    require(order > 0, "repeated j=0 strict gain", (width, repeat, rows))
                    strict += 1
                checked += 1
    print(f"PASS repeated GF(4) construction entropy floors={checked} strict rank-cases={strict}",
          flush=True)


def multiplicity_checks():
    field = FIELDS[4]
    rho = Fraction(1, 7)
    atoms = [
        ((0,), frozenset((0, 1)), 1),
        ((1,), frozenset((0, 1)), 2),
        ((2,), frozenset((2, 3)), 3),
        ((3,), frozenset((0, 2)), 4),
        ((1,), frozenset((1, 3)), 5),
        ((0,), frozenset((1, 2)), 6),
    ]
    subsets = {s for _, s, _ in atoms}

    @cache
    def outcome_entropy(rows, shift, powers):
        kernels = {s: noise(field, s, rho, powers) for s in subsets}
        outcomes = Counter()
        for t, s, atom_mass in atoms:
            for z, conditional_mass in enumerate(kernels[s]):
                translated = affine(field, s, 1, field.add[field.dot(shift, t)][z])
                outcomes[field.project(rows, t), translated] += conditional_mass * atom_mass
        return entropy(signature(list(outcomes.values())))

    checked = 0
    for rows in field.maps(1):
        for b in field.elements:
            for powers in multiplicities(field):
                initial = outcome_entropy(rows, (b,), powers)
                for c in range(field.q - 1):
                    extended = tuple(m + (field.p if i == c else 0) for i, m in enumerate(powers))
                    after = outcome_entropy(rows, (b,), extended)
                    require(sign((1, after), (-1, initial)) >= 0,
                            "multiplicity block deletion", (rows, b, powers, c))
                    checked += 1
    print(f"PASS characteristic-block deletion comparisons={checked}", flush=True)


def main():
    occurrence_checks()
    finite_field_checks()
    repeated_projection_checks()
    multiplicity_checks()
    candidate_checks()
    print("ALL CHECKS PASSED", flush=True)


if __name__ == "__main__":
    main()

