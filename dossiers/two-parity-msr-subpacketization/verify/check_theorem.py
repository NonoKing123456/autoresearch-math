"""Independent exact checks for the earlier bound L**2 >= (4/(1+sqrt(3)))**n.

For the current improved bound and its constants, see verify_bound.py.

Universal derivation used alongside the finite tests:

For disjoint I,S, the restriction of T in M_I(S) to H_j, followed by
projection onto U_I/(U_I intersect H_j), is linear. The analogous
restriction to A_j H_j has equal rank by precomposition with A_j.
The joint restriction has kernel M_{I+j}(S) because its domains sum
directly to V. Its rank is at most twice the first restriction rank.
Rank-nullity gives (1) in every dimension and characteristic.

For Q = U_I, its invariance under A_j embeds two copies of Q intersect
H_j as disjoint subspaces of Q. Induction gives the halving bound.
Annihilating a sum gives an intersection, and annihilating an
intersection gives a sum. The contragredient witnesses exchange these
two depth tests and preserve both family axioms.

Unrolling (1) on t imposed members branches between placing each index
in the image intersection and dropping it. For I empty, the leaves with
a image indices contribute at most L^2 2^(-a) each, and vanish for a>s.
Thus d_empty(S) <= L^2 2^(-t) sum_{a<=s} binom(t,a) 2^(-a).
For 0<x<1, the sum is bounded by x^(-s) (1+x/2)^t by weighting
the surviving terms with x^(a-s) >= 1 and adding nonnegative terms.
The same argument for a nonempty I gives (2), with the leaf cutoff
a <= s-|I| and the extra initial factor 2^(-|I|).

Evaluation at a nonzero common vector splits the ordered products into
two disjoint spans in H_j and A_j H_j at the first witness. Each span
has the recursively obtained rank for the remaining witnesses, since
they preserve H_j and A_j is injective. The base case has rank one.
All products preserve the members outside J, whose stabilizer therefore
has dimension at least 2^s.
The exact identities checked below cancel s, yielding the universal
bound, and rho^2<1/2 gives the weaker integer logarithmic bound.

For the code reduction, projection to systematic coordinates is an
isomorphism by MDS and the dimension assumption. Each parity
coefficient is invertible by erasing the associated systematic node
and the other parity; renormalize the first parity coefficients to I.
The decoder coefficients on the parity downloads form a square matrix
B. Matching the desired node's coefficient gives B[R; S P_i]=I, so
B and the stack are invertible. Matching any helper j's coefficient
gives B[R; S P_j]=-E_j D_j, where E_j is its decoder coefficient.
Both constituent row spaces have rank m and hence equal row(D_j).
For omitted h, right multiplication by P_h^(-1) P_j therefore fixes
every kept H_i except H_j, which it sends to a complement. Equality of
two kept spaces would contradict these two properties for one witness.
For k=1 the family is empty. Applying Theorem 1 at n=k-1 gives the
corollary by taking the positive square root.
"""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb


def require(condition, message):
    if not condition:
        print("FAIL", message)
        raise SystemExit(1)


def units(length):
    return tuple(tuple(int(i == j) for j in range(length)) for i in range(length))


def rref(rows, width, prime):
    matrix = [[entry % prime for entry in row] for row in rows]
    pivots = []
    for col in range(width):
        top = len(pivots)
        pivot = next((i for i in range(top, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            continue
        matrix[top], matrix[pivot] = matrix[pivot], matrix[top]
        inverse = pow(matrix[top][col], -1, prime)
        matrix[top] = [entry * inverse % prime for entry in matrix[top]]
        for index, row in enumerate(matrix):
            if index != top and row[col]:
                multiplier = row[col]
                matrix[index] = [
                    (entry - multiplier * pivot_entry) % prime
                    for entry, pivot_entry in zip(row, matrix[top])
                ]
        pivots.append(col)
    return tuple(tuple(row) for row in matrix[:len(pivots)]), tuple(pivots)


def rank(rows, width, prime):
    return len(rref(rows, width, prime)[1])


def kernel(rows, width, prime):
    reduced, pivots = rref(rows, width, prime)
    basis = []
    for free in range(width):
        if free in pivots:
            continue
        vector = [0] * width
        vector[free] = 1
        for row, pivot in zip(reduced, pivots):
            vector[pivot] = -row[free] % prime
        basis.append(tuple(vector))
    return tuple(basis)


def inverse(rows, prime):
    length = len(rows)
    reduced, pivots = rref(
        (row + unit for row, unit in zip(rows, units(length))), length, prime
    )
    require(len(pivots) == length, "inverse of singular map")
    return tuple(row[length:] for row in reduced)


def apply(operator, vector, prime):
    return tuple(
        sum(coefficient * entry for coefficient, entry in zip(vector, column)) % prime
        for column in zip(*operator)
    )


def transform(operator, basis, prime):
    return tuple(apply(operator, v, prime) for v in basis)


def tensor(left, right):
    return tuple(a * b for a in left for b in right)


def tensor_family(prime):
    axes = units(2)
    lines = axes + ((1, 1),)
    operators = (((1, -1), (0, 2)), ((2, 0), (-1, 1)), ((2, 0), (0, 1)))
    spaces = tuple(tuple(tensor(v, e) for e in axes) for v in lines)
    spaces += tuple(tuple(tensor(e, v) for e in axes) for v in lines)
    witnesses = tuple(tuple(tensor(v, e) for v in op for e in axes) for op in operators)
    witnesses += tuple(tuple(tensor(e, v) for e in axes for v in op) for op in operators)
    return spaces, tuple(tuple(tuple(a % prime for a in v) for v in w) for w in witnesses)


def binary_family():
    def decode(values):
        return tuple(tuple((value >> j) & 1 for j in range(3)) for value in values)

    def blocks(p, q, r, s):
        return tuple(a + b for a, b in zip(p, r)) + tuple(a + b for a, b in zip(q, s))

    eye, zero = units(3), decode((0, 0, 0))
    t, s, d = (decode(values) for values in ((3, 1, 0), (6, 2, 1), (3, 1, 4)))
    px, rx, qx = (decode(values) for values in ((7, 2, 3), (6, 5, 1), (1, 7, 2)))
    py, ry, qy = (decode(values) for values in ((1, 7, 4), (3, 2, 5), (2, 5, 1)))
    pz, rz = (decode(values) for values in ((3, 6, 4), (1, 3, 7)))
    spaces = tuple(tuple(a + b for a, b in zip(p, q)) for p, q in (
        (eye, zero), (zero, eye), (eye, eye), (eye, t), (eye, s)
    ))
    witnesses = (
        blocks(px, zero, qx, rx), blocks(py, qy, zero, ry),
        blocks(pz, zero, zero, rz), blocks(s, zero, zero, s), blocks(d, zero, zero, d)
    )
    return spaces, witnesses


def family_axioms(spaces, witnesses, length, prime, label):
    require(len(spaces) == len(witnesses), f"{label} witness count")
    for i, (space, witness) in enumerate(zip(spaces, witnesses)):
        require(rank(space, length, prime) == length // 2, f"{label} dimension at {i}")
        require(rank(witness, length, prime) == length, f"{label} invertibility at {i}")
        require(rank(space + transform(witness, space, prime), length, prime) == length,
                f"{label} complement at {i}")
        for j, other in enumerate(spaces):
            if j != i:
                require(rank(other + transform(witness, other, prime), length, prime) == length // 2,
                        f"{label} preservation at {(i, j)}")
                require(rank(space + other, length, prime) > length // 2,
                        f"{label} repeated members at {(i, j)}")


def quadratic_sign(a, b):
    """Sign of a+b sqrt(3), using exact comparisons."""
    if a == 0:
        return (b > 0) - (b < 0)
    if b == 0 or (a > 0) == (b > 0):
        return (a > 0) - (a < 0)
    difference = a * a - 3 * b * b
    return ((a > 0) - (a < 0)) * ((difference > 0) - (difference < 0))


def mul(left, right):
    a, b = left
    c, d = right
    return a * c + 3 * b * d, a * d + b * c


def power(value, exponent):
    result = (1, 0)
    for _ in range(exponent):
        result = mul(result, value)
    return result


def check_family(spaces, witnesses, length, prime, label):
    family_axioms(spaces, witnesses, length, prime, label)
    size = len(spaces)
    indices = frozenset(range(size))
    subsets = tuple(frozenset(group) for k in range(size + 1) for group in combinations(indices, k))
    annihilators = tuple(kernel(space, length, prime) for space in spaces)
    intersections = {
        group: kernel((v for i in group for v in annihilators[i]), length, prime)
        for group in subsets
    }
    for group, basis in intersections.items():
        require((2 ** len(group)) * len(basis) <= length, f"{label} intersection halving {group}")
    depth = max(len(group) for group, basis in intersections.items() if basis)
    sum_depth = max(len(group) for group in subsets
                    if rank((v for i in group for v in spaces[i]), length, prime) < length)

    def nullity(image_basis, constraints):
        # T is specified by the image coordinates of each ambient basis vector.
        # Each constraint is a source basis and an output annihilator.
        width = length * len(image_basis)
        if width == 0:
            return 0
        rows = (
            tensor(v, tuple(sum(a * b for a, b in zip(w, functional)) % prime for w in image_basis))
            for source, target_annihilator in constraints
            for v in source
            for functional in target_annihilator
        )
        return width - rank(rows, width, prime)

    ordinary = tuple((spaces[i], annihilators[i]) for i in range(size))
    moved = tuple((transform(witnesses[i], spaces[i], prime), annihilators[i]) for i in range(size))
    dims = {
        (image, imposed): nullity(intersections[image], tuple(ordinary[i] for i in imposed))
        for image in subsets for imposed in subsets if image.isdisjoint(imposed)
    }
    require(len(dims) == 3 ** size, f"{label} stabilizer coverage")
    x = (-1, 1)
    half_x = (Fraction(-1, 2), Fraction(1, 2))
    rho = (Fraction(1, 4), Fraction(1, 4))
    x_to_depth = power(x, depth)
    transitions = 0
    for (image, imposed), value in dims.items():
        constraints = tuple(ordinary[i] for i in imposed)
        for j in indices - image - imposed:
            plus = dims[image, imposed | {j}]
            joint = dims[image | {j}, imposed]
            require(nullity(intersections[image], constraints + (moved[j],)) == plus,
                    f"{label} moved nullity at {(image, imposed, j)}")
            require(nullity(intersections[image], constraints + (ordinary[j], moved[j])) == joint,
                    f"{label} joint nullity at {(image, imposed, j)}")
            require(2 * plus <= value + joint, f"{label} recurrence at {(image, imposed, j)}")
            transitions += 1
        places = len(imposed)
        relative_depth = depth - len(image)
        envelope = Fraction(length * length, 2 ** (places + len(image))) * sum(
            (Fraction(comb(places, a), 2 ** a) for a in range(min(places, relative_depth) + 1)),
            Fraction(0)
        )
        require(value <= envelope, f"{label} unrolled bound at {(image, imposed)}")
        a, b = mul(power(half_x, len(image)), power(rho, places))
        require(quadratic_sign(length * length * a - value * x_to_depth[0],
                               length * length * b - value * x_to_depth[1]) >= 0,
                f"{label} weighted bound at {(image, imposed)}")

    evals = 0
    for group, basis in intersections.items():
        if len(group) != depth or not basis:
            continue
        require(dims[frozenset(), indices - group] >= 2 ** depth,
                f"{label} outside stabilizer at {group}")
        for scalars in product(range(prime), repeat=len(basis)):
            if not any(scalars):
                continue
            v = apply(basis, scalars, prime)
            for order in permutations(group):
                images = (v,)
                for j in reversed(order):
                    images += transform(witnesses[j], images, prime)
                require(rank(images, length, prime) == 2 ** depth,
                        f"{label} product rank at {(order, v)}")
                evals += 1
    a, b = power((1, 1), size)
    require(quadratic_sign(length * length * a - 4 ** size, length * length * b) >= 0,
            f"{label} numerical theorem inequality")
    require(3 * transitions == size * 3 ** size, f"{label} recurrence coverage")
    print(f"{label} L={length} n={size} intersection_depth={depth} sum_depth={sum_depth} "
          f"dimensions={len(dims)} transitions={transitions} product_ranks={evals} theorem_inequality=PASS")
    return depth, sum_depth


def log_bounds(value, terms=24):
    ratio = (value - 1) / (value + 1)
    partial = 2 * sum((ratio ** (2 * j + 1) / (2 * j + 1) for j in range(terms)), Fraction(0))
    tail = 2 * ratio ** (2 * terms + 1) / ((2 * terms + 1) * (1 - ratio ** 2))
    return partial, partial + tail


def verify_constants():
    x = (-1, 1)
    rho = (Fraction(1, 4), Fraction(1, 4))
    require(quadratic_sign(*x) == 1 and quadratic_sign(2, -1) == 1, "0<x<1")
    require(rho == (Fraction(1, 2) + Fraction(x[0], 4), Fraction(x[1], 4)), "rho recurrence factor")
    require(mul(x, rho) == (Fraction(1, 2), 0), "depth cancellation")
    a, b = mul(rho, rho)
    require(quadratic_sign(Fraction(1, 2) - a, -b) == 1, "rho squared bound")
    root_lo = Fraction("1.73205080756887729")
    root_hi = Fraction("1.73205080756887730")
    require(0 < root_lo and root_lo ** 2 < 3 < root_hi ** 2, "sqrt(3) interval")
    ln2_lo, ln2_hi = log_bounds(Fraction(2))
    log_lo = log_bounds(4 / (1 + root_hi))[0]
    log_hi = log_bounds(4 / (1 + root_lo))[1]
    exponent_lo, exponent_hi = log_lo / (2 * ln2_hi), log_hi / (2 * ln2_lo)
    for name, lo, hi, rounded in (
        ("exponent", exponent_lo, exponent_hi, Fraction("0.27501")),
        ("logarithmic bound", 1 / exponent_hi, 1 / exponent_lo, Fraction("3.63626")),
    ):
        half_step = Fraction(1, 200000)
        require(rounded - half_step < lo <= hi < rounded + half_step, f"{name} rounding")
    print("Quadratic identities, rho^2 < 1/2, and rational enclosures for 3.63626 and 0.27501 PASS")


def repair_rank(parities, target, first, second, helper_rows, length, prime):
    # Build the full linear map from data to downloads. A target is uniquely
    # decoded exactly when adding its columns adds length to the helper rank.
    n = len(parities)
    rows = [row * n for row in first]
    rows += [tuple(a for p in parities for a in apply(p, row, prime)) for row in second]
    zero = (0,) * length
    rows += [zero * j + row + zero * (n - 1 - j)
             for j, basis in helper_rows.items() for row in basis]
    other_rows = (row[:target * length] + row[(target + 1) * length:] for row in rows)
    return rank(rows, n * length, prime) - rank(other_rows, (n - 1) * length, prime)


def mds(parities, length, prime):
    return all(rank(p, length, prime) == length for p in parities) and all(
        rank((tuple(a - b for a, b in zip(u, v)) for u, v in zip(p, q)), length, prime) == length
        for p, q in combinations(parities, 2)
    )


def check_small_codes():
    for prime in (2, 3):
        length = 2
        identity = units(length)
        # All possible download rows up to nonzero scaling, including zero.
        downloads = ((0, 0), (0, 1)) + tuple((1, a) for a in range(prime))
        matrices = tuple((a, b) for a in product(range(prime), repeat=2)
                         for b in product(range(prime), repeat=2))
        configurations, repairs = 0, 0
        codes = ((identity,),) + tuple((p, identity) for p in matrices if mds((p, identity), length, prime))
        for parities in codes:
            for i in range(len(parities)):
                helpers = tuple(j for j in range(len(parities)) if j != i)
                for first, second, *other in product(downloads, repeat=2 + len(helpers)):
                    helper_rows = {j: (row,) for j, row in zip(helpers, other)}
                    configurations += 1
                    if repair_rank(parities, i, (first,), (second,), helper_rows, length, prime) != length:
                        continue
                    repairs += 1
                    desired = (first, apply(parities[i], second, prime))
                    require(rank(desired, length, prime) == length, "small-code desired stack")
                    for j in helpers:
                        require(rank((first, apply(parities[j], second, prime)) + helper_rows[j],
                                     length, prime) == 1, "small-code interference")
        require(repairs > 0, f"GF({prime}) small-code test coverage")
        print(f"GF({prime}) normalized L=2 k=1,2 MDS_codes={len(codes)} "
              f"download_configurations={configurations} exact_repairs={repairs} reduction=PASS")


def check_larger_code():
    prime, length = 29, 4
    spaces, witnesses = tensor_family(prime)
    parity_list = []
    for count, witness in enumerate(witnesses, 1):
        for scalar in range(1, prime):
            candidate = tuple(tuple(scalar * entry % prime for entry in row) for row in witness)
            if mds(parity_list + [candidate], length, prime):
                parity_list.append(candidate)
                break
        require(len(parity_list) == count, "MDS coefficient search")
    parities = tuple(parity_list)
    require(len(parities) == len(spaces) and mds(parities, length, prime), "larger-code MDS")
    for i, space in enumerate(spaces):
        helpers = {j: space for j in range(len(spaces)) if j != i}
        require(repair_rank(parities, i, space, space, helpers, length, prime) == length,
                f"larger-code exact repair at {i}")
        require(rank(space + transform(parities[i], space, prime), length, prime) == length,
                f"larger-code desired stack at {i}")
        for j in helpers:
            require(rank(space + transform(parities[j], space, prime), length, prime) == length // 2,
                    f"larger-code interference at {(i, j)}")
    for h in range(len(spaces)):
        kept = tuple(i for i in range(len(spaces)) if i != h)
        undo = inverse(parities[h], prime)
        derived = tuple(transform(parities[j], undo, prime) for j in kept)
        family_axioms(tuple(spaces[i] for i in kept), derived, length, prime, f"omitted {h}")
    print(f"GF({prime}) L={length} k={len(spaces)} MDS=PASS "
          f"exact_repairs={len(spaces)} valid_omissions={len(spaces)}")


def main():
    verify_constants()
    for prime, length, family, expected_depth in (
        (2, 6, binary_family(), 2),
        (3, 4, tensor_family(3), 2),
        (2, 2, ((), ()), 0),
    ):
        spaces, witnesses = family
        label = f"GF({prime})"
        intersection_depth, sum_depth = check_family(spaces, witnesses, length, prime, label)
        require(intersection_depth == expected_depth, f"{label} stated intersection depth")
        if spaces:
            dual_spaces = tuple(kernel(space, length, prime) for space in spaces)
            dual_witnesses = tuple(tuple(zip(*inverse(witness, prime))) for witness in witnesses)
            dual_depth, dual_sum_depth = check_family(
                dual_spaces, dual_witnesses, length, prime, f"{label} dual"
            )
            require((dual_depth, dual_sum_depth) == (sum_depth, intersection_depth),
                    f"{label} dual depth exchange")
    check_small_codes()
    check_larger_code()
    print("EARLIER BOUND: ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
