"""Independent exact checks for the two-parity MSR bound.

The general argument was checked in the following form.

* In the dual of the space of maps with image in U_I preserving S, take
  the two spaces of linear constraints induced by H_j and A_j H_j.
  They have equal rank by precomposition and their combined rank is
  the codimension of maps into U_{I union {j}} preserving S. The rank
  of the combined constraints is at most the sum of their ranks. In
  nullities this gives (1). Induction expands the two branches into
  all subsets of S, with each leaf nullity L dim U_{I union J}.
  The witness embeds two disjoint copies of U_{I union {j}} in U_I.
* For any remaining ordered suffix and any selected subset K of earlier
  indices, the products with U_{K union J} nonzero are independent as
  maps on U_K. Induct on the suffix length. For its first index j,
  restrict a relation to U_{K union {j}} and project onto A_j H_j along
  H_j. This isolates the terms containing j. Cancel A_j and apply the
  induction hypothesis with K enlarged by j. The remaining terms then
  satisfy the hypothesis with K unchanged. The base case is the identity
  on a nonzero U_K, or the empty list. For complementary supports the
  products preserve S. Their rank lower bound gives (3).
* For each fixed support, the expectation factors over coordinates.
  The two possible single-coordinate identities below prove the equality
  for every support and every n. The common sum contains the unit term.
* To verify the reduction, normalize the first parity by the invertible
  systematic coefficient maps. For repair of i, the stacked parity
  download restricted to x_i is an isomorphism, as a left inverse exists
  between spaces of dimension L. The parity decoder coefficient is its
  inverse. Vary one helper input x_j inside its download kernel. Its
  combined parity contribution must be zero by injectivity of that
  inverse. Dualizing gives that each parity-download row space on x_j
  is contained in the helper row space. Each parity space has dimension
  m, so both inclusions are equalities. Comparing with helper h gives
  the right multipliers P_h^{-1}P_i. Own-index directness follows from
  the stacked isomorphism and distinctness follows from cross-preservation.
  For k=1 the empty family suffices.
"""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, isqrt


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}", flush=True)
        raise SystemExit(1)


def reduced_rows(rows, width, field):
    rows = [list(row) for row in rows]
    pivots = []
    for col in range(width):
        lead = len(pivots)
        candidate = next((i for i in range(lead, len(rows)) if rows[i][col]), None)
        if candidate is None:
            continue
        rows[lead], rows[candidate] = rows[candidate], rows[lead]
        scale = pow(rows[lead][col], -1, field)
        rows[lead] = [scale * x % field for x in rows[lead]]
        pivot = rows[lead]
        for i, row in enumerate(rows):
            if i != lead and row[col]:
                factor = row[col]
                rows[i] = [(x - factor * y) % field for x, y in zip(row, pivot)]
        pivots.append(col)
        if len(pivots) == len(rows):
            break
    return rows, pivots


def rank(rows, width, field):
    return len(reduced_rows(rows, width, field)[1])


def kernel(rows, width, field):
    reduced, pivots = reduced_rows(rows, width, field)
    basis = []
    for free in range(width):
        if free in pivots:
            continue
        vec = [0] * width
        vec[free] = 1
        for row, pivot in zip(reduced, pivots):
            vec[pivot] = -row[free] % field
        basis.append(tuple(vec))
    return basis


def identity(size):
    return tuple(tuple(int(i == j) for j in range(size)) for i in range(size))


def dot(left, right, field):
    return sum(a * b for a, b in zip(left, right)) % field


def row_times(row, mat, field):
    return tuple(dot(row, col, field) for col in zip(*mat))


def mat_times(left, right, field):
    return tuple(row_times(row, right, field) for row in left)


def image(mat, vectors, field):
    return [tuple(dot(row, vec, field) for row in mat) for vec in vectors]


def tensor_flat(left, right, field):
    return tuple(x * y % field for x in left for y in right)


def matrix_tensor(left, right, field):
    result = []
    for row in left:
        for other in right:
            result.append(tensor_flat(row, other, field))
    return tuple(result)


def binary_family():
    def decode(columns):
        return tuple(tuple((col >> i) & 1 for col in columns) for i in range(3))

    def blocks(upper_left, upper_right, lower_left, lower_right):
        return tuple(a + b for a, b in zip(upper_left, upper_right)) + tuple(
            a + b for a, b in zip(lower_left, lower_right)
        )

    def add(left, right):
        return tuple(tuple(x ^ y for x, y in zip(a, b)) for a, b in zip(left, right))

    def graph(mat):
        return [e + col for e, col in zip(identity(3), zip(*mat))]

    zero = decode((0, 0, 0))
    t = decode((3, 1, 0))
    s = decode((6, 2, 1))
    d = decode((3, 1, 4))
    dt = mat_times(d, t, 2)
    require(dt == mat_times(t, d, 2) == decode((2, 3, 0)), "binary D,T commutation")
    require(add(mat_times(s, t, 2), mat_times(t, s, 2)) == decode((5, 7, 3)),
            "binary S,T commutator")
    require(add(mat_times(d, s, 2), mat_times(s, d, 2)) == decode((1, 7, 2)),
            "binary D,S commutator")
    px, rx = decode((7, 2, 3)), decode((6, 5, 1))
    py, ry = decode((1, 7, 4)), decode((3, 2, 5))
    pz, rz = decode((3, 6, 4)), decode((1, 3, 7))
    qx, qy, qz = add(px, rx), add(py, ry), add(pz, rz)
    require((qx, qy, qz) == tuple(map(decode, ((1, 7, 2), (2, 5, 1), (2, 5, 3)))),
            "binary anchor Q columns")
    for c, expected in ((t, ((2, 1, 2), (1, 3, 0), (2, 1, 0))),
                        (s, ((5, 2, 4), (7, 2, 3), (4, 3, 1)))):
        target_x, target_y, target_z = map(decode, expected)
        require(add(qx, mat_times(rx, c, 2)) == mat_times(c, px, 2) == target_x,
                "binary X graph formula")
        require(mat_times(ry, c, 2) == mat_times(c, add(py, mat_times(qy, c, 2)), 2)
                == target_y, "binary Y graph formula")
        require(mat_times(rz, c, 2) == mat_times(c, pz, 2) == target_z,
                "binary Z graph formula")
    bases = [graph(zero), [(0, 0, 0) + e for e in identity(3)], graph(identity(3)),
             graph(t), graph(s)]
    witnesses = [blocks(px, zero, qx, rx), blocks(py, qy, zero, ry),
                 blocks(pz, zero, zero, rz), blocks(s, zero, zero, s),
                 blocks(d, zero, zero, d)]
    return bases, witnesses


def ternary_family():
    unit = identity(2)
    lines = list(unit) + [(1, 1)]
    bases = [[tensor_flat(v, e, 3) for e in unit] for v in lines]
    bases += [[tensor_flat(e, v, 3) for e in unit] for v in lines]
    matrices = [((1, 0), (2, 2)), ((2, 2), (0, 1)), ((2, 0), (0, 1))]
    witnesses = [matrix_tensor(a, unit, 3) for a in matrices]
    witnesses += [matrix_tensor(unit, a, 3) for a in matrices]
    return bases, witnesses


def submasks(mask):
    yield mask
    value = mask
    while value:
        value = (value - 1) & mask
        yield value


def indices(mask, count):
    return (i for i in range(count) if mask & (1 << i))


def check_family_axioms(bases, witnesses, size, field):
    half = size // 2
    for i, (hi, ai) in enumerate(zip(bases, witnesses)):
        require(rank(hi, size, field) == half, ("half dimension", field, size, i))
        require(rank(ai, size, field) == size, ("witness invertible", field, size, i))
        require(rank(hi + image(ai, hi, field), size, field) == size,
                ("witness complement", field, size, i))
        for j, hj in enumerate(bases):
            if i != j:
                require(rank(hi + hj, size, field) > half,
                        ("distinctness", field, size, i, j))
                require(rank(hj + image(ai, hj, field), size, field) == half,
                        ("cross-preservation", field, size, i, j))


def quadratic_multiply(left, right):
    """Arithmetic in Z[sqrt(17)], with pairs in the basis 1, sqrt(17)."""
    a, b = left
    c, d = right
    return a * c + 17 * b * d, a * d + b * c


def quadratic_sign(a, b):
    if a == 0:
        return (b > 0) - (b < 0)
    if b == 0 or (a > 0) == (b > 0):
        return (a > 0) - (a < 0)
    delta = a * a - 17 * b * b
    return ((a > 0) - (a < 0)) * ((delta > 0) - (delta < 0))


def powers(base, limit):
    result = [(1, 0)]
    for _ in range(limit):
        result.append(quadratic_multiply(result[-1], base))
    return result


def bound_sign(size, count):
    a, b = powers((-1, 1), count)[-1]
    return quadratic_sign(size * size * 2**count - a, -b)


def check_expectations(size, count, support):
    lam = powers((-1, 1), count)
    p = powers((-3, 1), count)
    complement = powers((5, -1), count)
    full = (1 << count) - 1
    expected_left = [0, 0]
    expected_right = [0, 0]
    independent_sum = [0, 0]
    for s in range(full + 1):
        t = s.bit_count()
        weight = quadratic_multiply(p[t], complement[count - t])
        # Denominators are 2**count for the probability and at most
        # 2**count for the support weight. Scale by 4**count throughout.
        left = 2**(count + t) * sum(j & s == 0 for j in support)
        right = sum(2**(count - j.bit_count()) for j in support if j & s == j)
        for i in range(2):
            expected_left[i] += left * weight[i]
            expected_right[i] += right * weight[i]
    for j in support:
        t = j.bit_count()
        for i in range(2):
            independent_sum[i] += 2**(2 * (count - t)) * p[t][i]
    require(expected_right == independent_sum, ("right expectation", size, count))
    require(tuple(2**count * value for value in expected_left) ==
            quadratic_multiply(lam[count], independent_sum),
            ("left expectation", size, count))
    require(bound_sign(size, count) >= 0, ("theorem bound", size, count))


def check_family(field, size, bases, witnesses, expected_support):
    check_family_axioms(bases, witnesses, size, field)
    count = len(bases)
    full = (1 << count) - 1
    ambient = identity(size)
    annihilators = [kernel(hi, size, field) for hi in bases]

    def constraints(domain, target):
        return [tensor_flat(form, vec, field) for form in annihilators[target] for vec in domain]

    def rows_by_mask(per_member):
        return [[row for i in indices(mask, count) for row in per_member[i]]
                for mask in range(full + 1)]

    images = rows_by_mask([constraints(ambient, i) for i in range(count)])
    preserves = rows_by_mask([constraints(bases[i], i) for i in range(count)])
    translates = [constraints(image(witnesses[i], bases[i], field), i) for i in range(count)]
    u = [size - rank(rows, size, field) for rows in rows_by_mask(annihilators)]
    support = [j for j, dim in enumerate(u) if dim]
    require(len(support) == expected_support, ("support count", field, size, len(support)))
    for j, dim in enumerate(u):
        require((1 << j.bit_count()) * dim <= size, ("halving", field, size, j, dim))

    width = size * size
    dimensions = {}
    for i in range(full + 1):
        for s in submasks(full ^ i):
            dimensions[i, s] = width - rank(images[i] + preserves[s], width, field)
    recurrences = 0
    for (i, s), dim in dimensions.items():
        require((1 << s.bit_count()) * dim <= size * sum(u[i | j] for j in submasks(s)),
                ("inequality (2)", field, size, i, s))
        if not s:
            require(dim == size * u[i], ("base nullity", field, size, i))
        for j in indices(full ^ (i | s), count):
            flag = 1 << j
            rows = images[i] + preserves[s] + translates[j]
            ordinary = dimensions[i, s | flag]
            common = dimensions[i | flag, s]
            require(width - rank(rows, width, field) == ordinary,
                    ("translated nullity", field, size, i, s, j))
            require(width - rank(rows + preserves[flag], width, field) == common,
                    ("common nullity", field, size, i, s, j))
            require(2 * ordinary <= dim + common, ("inequality (1)", field, size, i, s, j))
            recurrences += 1

    for s in range(full + 1):
        t = s.bit_count()
        lower = (1 << t) * sum(j & s == 0 for j in support)
        rank_term = (1 << t) * dimensions[0, s]
        intersection_term = size * sum(u[j] for j in submasks(s))
        scaled_last = width * sum(1 << (t - j.bit_count()) for j in submasks(s) if u[j])
        require(lower <= rank_term <= intersection_term and
                (1 << t) * intersection_term <= scaled_last,
                ("inequality (3)", field, size, s))

    orders = 0
    for order in permutations(range(count)):
        rows = []
        for j in support:
            operator = ambient
            for i in order:
                if j & (1 << i):
                    operator = mat_times(operator, witnesses[i], field)
            rows.append(tuple(value for row in operator for value in row))
        require(rank(rows, width, field) == len(support), ("product independence", field, order))
        orders += 1

    defects = 0
    for i in range(count):
        flag = 1 << i
        delta = {t: u[t] - 2 * u[t | flag] for t in submasks(full ^ flag)}
        for t, other in product(delta, repeat=2):
            require(0 <= delta[t] and delta[t | other] <= delta[t] + delta[other],
                    ("inequality (4)", field, size, i, t, other))
            defects += 1
    check_expectations(size, count, support)
    print(f"GF({field}) L={size} n={count}: nullities={len(dimensions)}, recurrence={recurrences}, "
          f"(3)={full + 1}, orders={orders}, products/order={len(support)}, (4)={defects}, "
          "exact expectations and theorem bound verified", flush=True)


def log_interval(x):
    z = (x - 1) / (x + 1)
    partial = 2 * sum((z**(2 * j + 1) / (2 * j + 1) for j in range(24)), Fraction(0))
    return partial, partial + 2 * z**49 / (49 * (1 - z*z))


def require_inside(interval, lower, upper, label):
    require(Fraction(lower) < interval[0] <= interval[1] < Fraction(upper), label)


def check_constants():
    # p=(sqrt(17)-3)/2, 1-p=(5-sqrt(17))/2, lambda=(sqrt(17)-1)/2.
    p_num = (-3, 1)
    complement_num = (5, -1)
    lambda_num = (-1, 1)
    require(tuple(a + b for a, b in zip(p_num, complement_num)) == (2, 0),
            "probability normalization")
    require(quadratic_sign(*p_num) > 0 and quadratic_sign(*complement_num) > 0,
            "0 < p < 1")
    require(quadratic_multiply(p_num, lambda_num) == tuple(4 * x for x in complement_num),
            "single-coordinate cancellation for an index in the support")
    require((2 + p_num[0], p_num[1]) == lambda_num,
            "single-coordinate normalization outside the support")
    require(bound_sign(4, 6) >= 0 and bound_sign(4, 7) < 0, "L=4 endpoint")
    scale = 10**15
    floor = isqrt(17 * scale**2)
    root_lo = Fraction(floor - scale, 2 * scale)
    root_hi = Fraction(floor + 1 - scale, 2 * scale)
    log_lam_lo = log_interval(root_lo)[0]
    log_lam_hi = log_interval(root_hi)[1]
    log_two_lo, log_two_hi = log_interval(Fraction(2))
    bound_interval = 2 * log_two_lo / log_lam_hi, 2 * log_two_hi / log_lam_lo
    exponent_interval = 1 / bound_interval[1], 1 / bound_interval[0]
    prior_lo, prior_hi = log_interval(Fraction(4, 3))
    prior_interval = 2 * log_two_lo / prior_hi, 2 * log_two_hi / prior_lo
    require_inside(bound_interval, "3.110505", "3.110515", "theorem coefficient rounding")
    require_inside(exponent_interval, "0.321485", "0.321495", "corollary exponent rounding")
    require_inside(prior_interval, "4.818835", "4.818845", "prior coefficient rounding")
    print("Universal two-case averaging identity verified in Q(sqrt(17)); "
          "lambda^6 <= 16 < lambda^7; rounding certified: 3.11051, 0.32149, 4.81884",
          flush=True)


def check_profiles():
    n = 30
    profiles = [(896, 448, 224, 112, 56, 28), (1022, 511, 245, 116, 52, 19)]
    for data, expected_min in zip(profiles, (628379, 870047)):
        dimensions = data + (0,) * (n + 1 - len(data))
        size = data[0]
        require(size**3 < 2**n, ("profile exceeds coefficient three", size))
        defect = [x - 2*y for x, y in zip(dimensions, dimensions[1:])]
        require(all(value >= 0 for value in defect), ("profile halving", size))
        slack = []
        for t in range(n + 1):
            right = size * sum(comb(t, j) * dimensions[j] for j in range(t + 1))
            left = 2**t * sum(comb(n - t, j) for j in range(n - t + 1) if dimensions[j])
            slack.append(right - left)
        require(min(slack) == expected_min, ("profile minimum slack", size, min(slack)))
        if size == 896:
            require(defect[5] == 28 > defect[1] + defect[4] == 0, "896 defect counterexample")
            print(f"Profile L={size}: 31 outer comparisons, minimum slack={min(slack)}; "
                  "expected defect counterexample 28 > 0", flush=True)
            continue
        require(defect[:6] == [0, 21, 13, 12, 14, 19] and not any(defect[6:]),
                "1022 defect sequence")
        triples = 0
        for a in range(n):
            for b in range(n - a):
                for c in range(n - a - b):
                    require(defect[a + b + c] <= defect[a + b] + defect[b + c],
                            ("1022 defect subadditivity", a, b, c))
                    triples += 1
        require(triples == comb(n + 2, 3) and all(x >= y for x, y in
                zip(dimensions, dimensions[1:])), "1022 profile coverage and monotonicity")
        # In every tensor power both outer comparisons factor by blocks.
        # Defect subadditivity persists since all factors are nonnegative
        # and the other-block product for a union is no larger than that
        # for either operand. The strict L**3 < 2**n also persists.
        print(f"Profile L={size}: 31 outer comparisons, minimum slack={min(slack)}; "
              f"{triples} defect comparisons and all tensor-power premises verified", flush=True)


def inverse(mat, field):
    size = len(mat)
    rows, pivots = reduced_rows([a + b for a, b in zip(mat, identity(size))], size, field)
    require(len(pivots) == size, "inverse of singular matrix")
    return tuple(tuple(row[size:]) for row in rows)


def row_embed(row, block, count):
    return (0, 0) * block + row + (0, 0) * (count - 1 - block)


def decoder_coordinates(downloads, target, field):
    # A linear functional of all downloads has coefficient vector c with
    # downloads^T c = target. Set any free entries of c to zero.
    width = len(downloads)
    rows, pivots = reduced_rows([tuple(col) + (rhs,) for col, rhs in
                                 zip(zip(*downloads), target)], width, field)
    if any(row[-1] for row in rows[len(pivots):]):
        return None
    solution = [0] * width
    for row, pivot in zip(rows, pivots):
        solution[pivot] = row[-1]
    return tuple(solution)


def check_small_codes(count):
    field = 3
    unit = identity(2)
    lines = ((1, 0), (1, 1), (1, 2), (0, 1))
    downloads = ((0, 0),) + lines
    matrices = [((a, b), (c, d)) for a, b, c, d in product(range(field), repeat=4)
                if (a*d - b*c) % field]
    pairs = {(a, b) for a, b in permutations(matrices, 2)
             if ((a[0][0] - b[0][0]) * (a[1][1] - b[1][1]) -
                 (a[0][1] - b[0][1]) * (a[1][0] - b[1][0])) % field}
    mds_codes = whole_codes = tested = repairs = families = 0
    for remaining in permutations([p for p in matrices if p != unit], count - 1):
        ps = (unit,) + remaining
        if any(pair not in pairs for pair in combinations(ps, 2)):
            continue
        mds_codes += 1
        options = []
        for i in range(count):
            helpers = [j for j in range(count) if j != i]
            target = [row_embed(e, i, count) for e in unit]
            repair_options = []
            for r, s in product(downloads, repeat=2):
                sp = [row_times(s, p, field) for p in ps]
                has_own_rank = rank((r, sp[i]), 2, field) == 2
                expected = has_own_rank and all(rank((r, sp[j]), 2, field) == 1 for j in helpers)
                has_decoder = False
                for helper_rows in product(downloads, repeat=len(helpers)):
                    rows = [r * count, tuple(entry for block in sp for entry in block)]
                    rows += [row_embed(row, j, count) for row, j in zip(helper_rows, helpers)]
                    dec = [decoder_coordinates(rows, tr, field) for tr in target]
                    direct = all(row is not None for row in dec)
                    require(direct == (expected and all(row == r for row in helper_rows)),
                            ("direct repair versus alignment", count, ps, i, r, s, helper_rows))
                    tested += 1
                    if direct:
                        require(mat_times(dec, rows, field) == tuple(target),
                                ("decoder on input basis", count, ps, i, r, s))
                        has_decoder = True
                        repairs += 1
                require(has_decoder == expected, ("parity row options", count, ps, i, r, s))
                if has_decoder:
                    repair_options.append(r)
            options.append(repair_options)
        if not all(options):
            continue
        whole_codes += 1
        for h in range(count):
            remaining_indices = [i for i in range(count) if i != h]
            ph_inv = inverse(ps[h], field)
            multipliers = [tuple(zip(*mat_times(ph_inv, ps[i], field))) for i in remaining_indices]
            for choice in product(*(options[i] for i in remaining_indices)):
                check_family_axioms([[r] for r in choice], multipliers, 2, field)
                families += 1
    require(mds_codes > 0 and whole_codes > 0 and families > 0, ("nonvacuous code check", count))
    print(f"GF(3) L=2 k={count}: MDS codes={mds_codes}, all-repairable codes={whole_codes}, "
          f"download tuples={tested}, basis-checked decoders={repairs}, "
          f"witness families={families}", flush=True)


def main():
    check_constants()
    check_family(2, 2, [], [], 1)
    check_family(2, 6, *binary_family(), 8)
    check_family(3, 4, *ternary_family(), 16)
    check_profiles()
    check_small_codes(2)
    check_small_codes(3)
    print("ALL CHECKS PASSED", flush=True)


if __name__ == "__main__":
    main()
