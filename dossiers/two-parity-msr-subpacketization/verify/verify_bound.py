"""Independent verification of the subspace-family bound and its code reduction.

The universal steps can be checked directly. Inside M_I(S), the two domain
conditions on H_j and A_j H_j are exchanged by precomposition with A_j^{-1}.
Their common kernel consists of maps into U_{I+j} because the domains span V.
The dimension formula for their sum gives (1). Iteration branches on whether
j joins I, with one leaf for each subset of S, and each leaf has dimension
L dim U_{I+J}. Halving follows because the two images of U_{I+j} in U_I
are disjoint and have the same dimension.

For independence, divide a relation by its earliest possible factor via the
projection to A_j H_j along H_j, restricted to H_j. Every later product
preserves H_j. Consequently this projection followed by A_j^{-1} extracts
the coefficient combination with leading bit 1 on U_{I+j}. If every term has
leading bit 0, no restriction is needed. Repeat down the lexicographically
greatest nonzero support. The terminal scalar is zero on a nonzero space.
All products avoiding S stabilize its members. This gives the lower bound
in (3); the iteration and halving give its two upper bounds. The algebra
check verifies the factors of the expected contribution for arbitrary n.

For the code reduction, systematic projection gives coordinates and the
MDS property makes each parity's coefficient on each systematic coordinate
invertible. After systematic normalization, the coded downloads from the two
parities have an invertible square coefficient stack on the repaired symbol:
the decoder's parity part is a left inverse. Comparing the other coefficients
and multiplying by this parity part's inverse puts the parity interference
row spaces inside the systematic download row space. All these row spaces
have dimension m. Fixing h then gives right multiplication by P_h^{-1} P_j
on the row space S_i P_h, and its image is the row space S_i P_j. On its
own member the two row spaces are complementary by the square stack, and
each other member is preserved. Two equal members would contradict those
properties. When k=1 the empty family suffices.
"""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, isqrt


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def basis(dimension):
    return tuple(tuple(int(i == j) for i in range(dimension)) for j in range(dimension))


def dot(left, right, prime):
    return sum(x * y for x, y in zip(left, right)) % prime


def multiply(left, right, prime):
    columns = tuple(zip(*right))
    return tuple(tuple(dot(row, col, prime) for col in columns) for row in left)


def apply(matrix, vector, prime):
    return tuple(dot(row, vector, prime) for row in matrix)


def rank(rows, prime):
    pivots = {}
    for row in rows:
        residual = list(row)
        for index, value in enumerate(residual):
            value = residual[index] % prime
            if value == 0:
                continue
            if index not in pivots:
                inverse = pow(value, -1, prime)
                pivots[index] = tuple(entry * inverse % prime for entry in residual[index:])
                break
            for offset, coefficient in enumerate(pivots[index]):
                residual[index + offset] -= value * coefficient
    return len(pivots)


def span(generators, prime):
    return {
        tuple(dot(coeffs, column, prime) for column in zip(*generators))
        for coeffs in product(range(prime), repeat=len(generators))
    }


def tensor(left, right):
    return tuple(x * y for x in left for y in right)


def binary_family():
    def decode(encoded):
        return tuple(zip(*(tuple((column >> i) & 1 for i in range(3)) for column in encoded)))

    def encode(matrix):
        return tuple(sum(bit << i for i, bit in enumerate(col)) for col in zip(*matrix))

    def add(left, right):
        return tuple(tuple(x ^ y for x, y in zip(row, other)) for row, other in zip(left, right))

    def block(top_left, top_right, bottom_left, bottom_right):
        return tuple(x + y for x, y in zip(top_left, top_right)) + tuple(
            x + y for x, y in zip(bottom_left, bottom_right)
        )

    identity = basis(3)
    zero = ((0, 0, 0),) * 3
    t, s, d = map(decode, ((3, 1, 0), (6, 2, 1), (3, 1, 4)))
    anchor_data = (
        ((7, 2, 3), (6, 5, 1), (1, 7, 2)),
        ((1, 7, 4), (3, 2, 5), (2, 5, 1)),
        ((3, 6, 4), (1, 3, 7), (2, 5, 3)),
    )
    (px, rx, qx), (py, ry, qy), (pz, rz, qz) = (
        tuple(map(decode, row)) for row in anchor_data
    )
    for p, r, q in ((px, rx, qx), (py, ry, qy), (pz, rz, qz)):
        require(add(p, r) == q, "binary appendix Q = P + R table")
        require(all(rank(matrix, 2) == 3 for matrix in (p, r, q)), "binary table ranks")
    dt, td = multiply(d, t, 2), multiply(t, d, 2)
    st, ts = multiply(s, t, 2), multiply(t, s, 2)
    ds, sd = multiply(d, s, 2), multiply(s, d, 2)
    require(encode(dt) == encode(td) == (2, 3, 0), "binary appendix DT and TD")
    for left, right, expected in ((st, ts, (5, 7, 3)), (ds, sd, (1, 7, 2))):
        difference = add(left, right)
        require(encode(difference) == expected and rank(difference, 2) == 3,
                "binary appendix commutator and invertibility")
    require(rank(s, 2) == rank(d, 2) == 3, "binary appendix ranks of S and D")
    for c, values in ((t, ((2, 1, 2), (1, 3, 0), (2, 1, 0))),
                      (s, ((5, 2, 4), (7, 2, 3), (4, 3, 1)))):
        left = (add(qx, multiply(rx, c, 2)), multiply(ry, c, 2), multiply(rz, c, 2))
        right = (multiply(c, px, 2), multiply(c, add(py, multiply(qy, c, 2)), 2),
                 multiply(c, pz, 2))
        require(left == right and tuple(map(encode, left)) == values,
                "binary appendix anchor preservation table")
    spaces = tuple(tuple(tuple(col) for col in zip(*(upper + lower))) for upper, lower in (
        (identity, zero), (zero, identity), (identity, identity), (identity, t), (identity, s)
    ))
    witnesses = (block(px, zero, qx, rx), block(py, qy, zero, ry), block(pz, zero, zero, rz),
                 block(s, zero, zero, s), block(d, zero, zero, d))
    return spaces, witnesses


def ternary_family():
    e1, e2 = basis(2)
    lines = (e1, e2, (1, 1))
    spaces = tuple((tensor(v, e1), tensor(v, e2)) for v in lines) + tuple(
        (tensor(e1, v), tensor(e2, v)) for v in lines
    )
    factors = (((1, 0), (2, 2)), ((2, 2), (0, 1)), ((2, 0), (0, 1)))
    witnesses = tuple(tuple(tensor(row, unit) for row in matrix for unit in (e1, e2))
                      for matrix in factors) + tuple(
        tuple(tensor(unit, row) for unit in (e1, e2) for row in matrix) for matrix in factors
    )
    return spaces, witnesses


def submasks(mask):
    subset = mask
    while True:
        yield subset
        if subset == 0:
            break
        subset = (subset - 1) & mask


def selected(mask, size):
    return tuple(index for index in range(size) if mask & (1 << index))


def check_family(prime, dimension, spaces, witnesses):
    size = len(spaces)
    full = (1 << size) - 1
    dimension_end = dimension ** 2
    ambient_basis = basis(dimension)
    ambient = tuple(product(range(prime), repeat=dimension))
    points = tuple(span(space, prime) for space in spaces)
    moved = tuple(tuple(apply(witness, vector, prime) for vector in space)
                  for witness, space in zip(witnesses, spaces))
    for index, (space, witness) in enumerate(zip(spaces, witnesses)):
        require(rank(space, prime) == dimension // 2, f"basis rank {index}")
        require(rank(witness, prime) == dimension, f"witness rank {index}")
        require(rank(space + moved[index], prime) == dimension, f"complement {index}")
        for other in range(size):
            if other != index:
                require(points[index] != points[other], f"distinctness {index}, {other}")
                require(all(apply(witness, v, prime) in points[other] for v in spaces[other]),
                        f"preservation {index}, {other}")

    # Enumerate the ambient vectors to test the intersections independently.
    intersections = {}
    for mask in range(full + 1):
        members = selected(mask, size)
        count = sum(all(v in points[i] for i in members) for v in ambient)
        u = 0
        while prime ** u < count:
            u += 1
        require(prime ** u == count and (1 << len(members)) * u <= dimension,
                f"intersection count or halving {members}")
        intersections[mask] = u
    supports = tuple(mask for mask, u in intersections.items() if u)

    # Pick a dual basis from the enumerated ambient vectors. Row-major
    # vectorization gives the coefficients below without a nullspace solver.
    annihilators = []
    for space in spaces:
        independent = []
        for vector in ambient:
            if all(dot(vector, column, prime) == 0 for column in space):
                if rank(independent + [vector], prime) > len(independent):
                    independent.append(vector)
        require(len(independent) == dimension // 2, "annihilator dimension")
        annihilators.append(independent)

    def equations(domain, index):
        return tuple(tensor(row, v) for v in domain for row in annihilators[index])

    image_rows = tuple(equations(ambient_basis, i) for i in range(size))
    stay_rows = tuple(equations(spaces[i], i) for i in range(size))
    move_rows = tuple(equations(moved[i], i) for i in range(size))
    systems = {}
    for image in range(full + 1):
        for stay in submasks(full ^ image):
            rows = tuple(row for i in selected(image, size) for row in image_rows[i]) + tuple(
                row for i in selected(stay, size) for row in stay_rows[i]
            )
            systems[image, stay] = (rows, dimension_end - rank(rows, prime))
    triples = 0
    for (image, stay), (rows, base_dim) in systems.items():
        require((1 << stay.bit_count()) * base_dim <=
                dimension * sum(intersections[image | subset] for subset in submasks(stay)),
                f"inequality (2) {image}, {stay}")
        for i in selected(full ^ (image | stay), size):
            bit = 1 << i
            usual = systems[image, stay | bit][1]
            extra = dimension_end - rank(rows + move_rows[i], prime)
            both = dimension_end - rank(rows + stay_rows[i] + move_rows[i], prime)
            require(extra == usual and both == systems[image | bit, stay][1],
                    f"translated/common nullities {image}, {stay}, {i}")
            require(usual + extra <= base_dim + both, f"inequality (1) {image}, {stay}, {i}")
            triples += 1

    orders = 0
    for order in permutations(range(size)):
        flats = []
        for support in supports:
            matrix = ambient_basis
            for index in order:
                if support & (1 << index):
                    matrix = multiply(matrix, witnesses[index], prime)
            flats.append(tuple(entry for row in matrix for entry in row))
        require(rank(flats, prime) == len(supports), f"product independence {order}")
        orders += 1

    for stay in range(full + 1):
        disjoint_count = sum((stay & support) == 0 for support in supports)
        stabilizer = systems[0, stay][1]
        middle = dimension * sum(intersections[sub] for sub in submasks(stay))
        halved = dimension_end * sum(
            (Fraction(1, 1 << sub.bit_count()) for sub in supports if sub & stay == sub),
            Fraction(0),
        )
        factor = 1 << stay.bit_count()
        require(factor * disjoint_count <= factor * stabilizer <= middle <= halved,
                f"inequality (3) {stay}")

    print(f"F_{prime} L={dimension} n={size}: {len(systems)} systems, {triples} recurrence tests, "
          f"{full + 1} choices of S in (3), {len(supports)} products in each of {orders} orders")
    return dimension, size, supports


# Arithmetic in Q[sqrt(17)].  Fraction also keeps the averaging weights exact.
def add_q(left, right):
    return (left[0] + right[0], left[1] + right[1])


def mul_q(left, right):
    a, b = left
    c, d = right
    return (a * c + 17 * b * d, a * d + b * c)


def scale_q(coefficient, value):
    return (coefficient * value[0], coefficient * value[1])


def pow_q(value, power):
    result = (Fraction(1), Fraction(0))
    for _ in range(power):
        result = mul_q(result, value)
    return result


def sign_q(value):
    a, b = value
    if a >= 0 and b >= 0:
        return int(a != 0 or b != 0)
    if a <= 0 and b <= 0:
        return -1
    gap = a * a - 17 * b * b
    return ((gap > 0) - (gap < 0)) * ((a > 0) - (a < 0))


def total_q(values):
    real, radical = zip(*values)
    return sum(real, Fraction(0)), sum(radical, Fraction(0))


def check_averaging(examples):
    lam = (Fraction(-1, 2), Fraction(1, 2))
    p = add_q(lam, (-1, 0))
    absent = add_q((1, 0), scale_q(-1, p))
    from_outside = add_q(absent, scale_q(2, p))
    from_inside = scale_q(Fraction(1, 2), p)
    require(sign_q(p) == sign_q(absent) == 1, "0 < p < 1")
    require(add_q(pow_q(lam, 2), lam) == (4, 0), "quadratic equation for lambda")
    # Factor per index. Outside J the contribution is lambda. Inside J,
    # absence contributes 1-p, which equals lambda times the RHS factor p/2.
    require(from_outside == lam and absent == mul_q(lam, from_inside),
            "universal per-index factors in averaging (3)")
    for dimension, size, supports in examples:
        left = total_q([
            scale_q((1 << stay.bit_count()) * sum((support & stay) == 0 for support in supports),
                    mul_q(pow_q(p, stay.bit_count()), pow_q(absent, size - stay.bit_count())))
            for stay in range(1 << size)
        ])
        right_sum = total_q([pow_q(from_inside, support.bit_count()) for support in supports])
        require(sign_q(right_sum) == 1 and left == mul_q(pow_q(lam, size), right_sum),
                f"complete averaging sum L={dimension} n={size}")
        require(sign_q(add_q((dimension ** 2, 0), scale_q(-1, pow_q(lam, size)))) >= 0,
                f"theorem inequality L={dimension} n={size}")
    print("Averaging factors verified for arbitrary n. Full sums and L^2 >= lambda^n verified for 3 examples.")

    require(sign_q(add_q((16, 0), scale_q(-1, pow_q(lam, 6)))) >= 0 and
            sign_q(add_q((16, 0), scale_q(-1, pow_q(lam, 7)))) < 0, "L=4 bound is six")
    print("L=4: lambda^6 <= 16 < lambda^7.")


def check_log_coefficients():
    # For x > 1, log(x) = 2 * sum(t^(2j+1)/(2j+1)) with t = (x-1)/(x+1).
    # Bound the tail by replacing its denominators with the first one's.
    def log_bounds(x):
        t = (x - 1) / (x + 1)
        terms = 20
        partial = 2 * sum((t ** (2 * j + 1) / (2 * j + 1) for j in range(terms)), Fraction(0))
        tail = 2 * t ** (2 * terms + 1) / ((2 * terms + 1) * (1 - t * t))
        return partial, partial + tail

    scale = 10 ** 12
    root_floor = isqrt(17 * scale ** 2)
    lam_low = Fraction(root_floor - scale, 2 * scale)
    lam_high = Fraction(root_floor + 1 - scale, 2 * scale)
    log_lam_low = log_bounds(lam_low)[0]
    log_lam_high = log_bounds(lam_high)[1]
    log_two_low, log_two_high = log_bounds(Fraction(2))
    coefficient_low = 2 * log_two_low / log_lam_high
    coefficient_high = 2 * log_two_high / log_lam_low
    require(Fraction(622101, 200000) < coefficient_low <= coefficient_high <
            Fraction(622103, 200000), "Theorem 1 coefficient rounds to 3.11051")
    require(Fraction(64297, 200000) < 1 / coefficient_high <= 1 / coefficient_low <
            Fraction(64299, 200000), "Corollary 2 coefficient rounds to 0.32149")
    print("Rational log enclosures certify the rounded coefficients 3.11051 and 0.32149.")


def check_profile():
    size, dimension, cutoff = 30, 896, 5
    profile = [Fraction(dimension, 1 << j) if j <= cutoff else Fraction(0)
               for j in range(size + 1)]
    require(all(value.denominator == 1 for value in profile), "integral abstract profile")
    require(dimension ** 3 < 1 << size, "abstract profile exceeds coefficient three")
    margins = []
    for t in range(size + 1):
        left = (1 << t) * sum(comb(size - t, j) for j in range(min(cutoff, size - t) + 1))
        right = dimension * sum((comb(t, j) * profile[j] for j in range(t + 1)), Fraction(0))
        require(left <= right, f"abstract profile outer inequality at t={t}")
        margins.append(right - left)
    print(f"Abstract profile: 31 inequalities, minimum slack {min(margins)}, "
          f"{dimension ** 3} < {1 << size}.")


def check_reduction():
    # Enumerate normalized systematic codes over F_3 with L=2 and k=2,3,
    # fixing P_0=I by a parity coordinate change. Test all repair row pairs
    # and every choice of omitted systematic index on repairable codes.
    prime = 3
    identity = basis(2)
    invertible = []
    for entries in product(range(prime), repeat=4):
        matrix = (entries[:2], entries[2:])
        if rank(matrix, prime) == 2:
            invertible.append(matrix)
    lines = ((1, 0), (1, 1), (1, 2), (0, 1))

    def canonical(vector):
        pivot = next(value for value in vector if value)
        return tuple(value * pow(pivot, -1, prime) % prime for value in vector)

    def row_image(row, matrix):
        return multiply((row,), matrix, prime)[0]

    def difference(a, b):
        return tuple(tuple(x - y for x, y in zip(left, right)) for left, right in zip(a, b))

    def inverse(matrix):
        candidate = next((inv for inv in invertible if multiply(matrix, inv, prime) == identity), None)
        require(candidate is not None, "invertible 2x2 coefficient stack")
        return candidate

    for k in (2, 3):
        mds_count = repairable_count = repaired_pairs = families = 0
        for tail in permutations(invertible, k - 1):
            matrices = (identity,) + tail
            if any(rank(difference(a, b), prime) != 2 for a, b in combinations(matrices, 2)):
                continue
            mds_count += 1
            repairs = []
            for i in range(k):
                helpers = tuple(j for j in range(k) if j != i)
                options = []
                for r, s in product(lines, repeat=2):
                    stack = (r, row_image(s, matrices[i]))
                    if rank(stack, prime) != 2:
                        continue
                    if any(canonical(row_image(s, matrices[j])) != r for j in helpers):
                        continue
                    # Construct and check the decoder on every input basis
                    # vector. A helper sends r*x_j. Remove its contributions
                    # to both parity downloads, then invert the desired stack.
                    decoder = inverse(stack)
                    helper_coefficients = {
                        j: row_image(s, matrices[j])[r.index(1)] for j in helpers
                    }
                    for source in range(k):
                        for vector in identity:
                            y = dot(r, vector, prime)
                            z = dot(s, apply(matrices[source], vector, prime), prime)
                            if source != i:
                                z -= helper_coefficients[source] * y
                                y = 0
                            require(apply(decoder, (y, z), prime) ==
                                    (vector if source == i else (0, 0)),
                                    f"explicit decoder k={k} i={i} source={source}")
                    options.append(r)
                    repaired_pairs += 1
                repairs.append(tuple(options))
            if all(repairs):
                repairable_count += 1
                for h in range(k):
                    kept = tuple(i for i in range(k) if i != h)
                    witnesses = tuple(multiply(inverse(matrices[h]), matrices[j], prime) for j in kept)
                    for members in product(*(repairs[i] for i in kept)):
                        require(len(set(members)) == k - 1, "distinct reduced members")
                        for i, (member, witness) in enumerate(zip(members, witnesses)):
                            require(rank(witness, prime) == 2 and
                                    rank((member, row_image(member, witness)), prime) == 2,
                                    f"reduced complement k={k} h={h} i={i}")
                            for j, other in enumerate(members):
                                if j != i:
                                    require(canonical(row_image(other, witness)) == other,
                                            f"reduced preservation k={k} h={h} i={i} j={j}")
                        families += 1
        require(repairable_count > 0 and families > 0, f"nonvacuous code reduction for k={k}")
        print(f"Code reduction F_3 L=2 k={k}: {mds_count} MDS choices, {repaired_pairs} local repair pairs, "
              f"{repairable_count} repairable codes, {families} reduced families.")


def main():
    examples = [
        check_family(2, 6, *binary_family()),
        check_family(3, 4, *ternary_family()),
        check_family(2, 2, (), ()),
    ]
    require([len(supports) for _, _, supports in examples] == [8, 16, 1],
            "appendix support counts")
    check_averaging(examples)
    check_log_coefficients()
    check_profile()
    check_reduction()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
