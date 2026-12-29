"""Exact Gate 2 checks from the theorem definitions and Markdown appendices."""

from fractions import Fraction as F
from itertools import combinations, product


def check(condition, context):
    if not condition:
        print(f"FAILED: {context}")
        raise SystemExit(1)


def transpose(matrix):
    return list(zip(*matrix))


def dot(left, right):
    return sum((x * y for x, y in zip(left, right, strict=True)), F(0))


def multiply(left, right):
    return [[dot(row, column) for column in transpose(right)] for row in left]


def subtract(left, right):
    return [
        [x - y for x, y in zip(a, b, strict=True)]
        for a, b in zip(left, right, strict=True)
    ]


def add(left, right):
    return subtract(left, scale(right, -1))


def scale(matrix, factor):
    return [[entry * factor for entry in row] for row in matrix]


def diagonal(*entries):
    return [
        [F(value) if i == j else F(0) for j in range(len(entries))]
        for i, value in enumerate(entries)
    ]


def identity(size):
    return diagonal(*([1] * size))


def norm2(matrix):
    return sum((dot(row, row) for row in matrix), F(0))


def trace(matrix):
    return sum((row[i] for i, row in enumerate(matrix)), F(0))


def inverse(matrix):
    size = len(matrix)
    rows = [list(a) + b for a, b in zip(matrix, identity(size), strict=True)]
    for i in range(size):
        pivot = next((j for j in range(i, size) if rows[j][i]), None)
        check(pivot is not None, f"singular matrix at pivot {i}")
        rows[i], rows[pivot] = rows[pivot], rows[i]
        divisor = rows[i][i]
        rows[i] = [F(value) / divisor for value in rows[i]]
        for j in range(size):
            if j != i:
                multiple = rows[j][i]
                rows[j] = [x - multiple * y for x, y in zip(rows[j], rows[i])]
    return [row[size:] for row in rows]


def projector(*columns):
    basis = transpose(columns)
    gram = multiply(columns, basis)
    return multiply(multiply(basis, inverse(gram)), columns)


def is_psd(matrix):
    # A zero diagonal pivot in a PSD matrix forces the entire row to be zero.
    # A strictly positive pivot reduces the test to its Schur complement.
    while matrix:
        pivot = matrix[0][0]
        if pivot < 0 or (pivot == 0 and any(matrix[0])):
            return False
        tail = [row[1:] for row in matrix[1:]]
        if pivot:
            column = [[row[0]] for row in matrix[1:]]
            tail = subtract(tail, scale(multiply(column, [matrix[0][1:]]), 1 / F(pivot)))
        matrix = tail
    return True


def verify_greedy_accounting():
    root = [[3, 0], [0, 0], [0, 2], [0, 0]]
    child_data = ([[0], [2]], [[0], [1]])
    energy = norm2(root) + sum((norm2(data) for data in child_data), F(0))

    # Both leaf Grams are diagonal in these coordinates. The active root
    # Gram is diagonal too, so selecting the largest entry is the exact SVD.
    chosen = []
    discard_loss = F(0)
    for j, local in enumerate(child_data):
        restricted = root[2 * j:2 * j + 2]
        gram = add(multiply(restricted, transpose(restricted)), multiply(local, transpose(local)))
        check(gram[0][1] == 0 and gram[1][0] == 0, "greedy leaf Gram")
        i = max(range(2), key=lambda a: gram[a][a])
        chosen.append(i)
        discard_loss += gram[1 - i][1 - i]
    active = [root[2 * j + i] for j, i in enumerate(chosen)]
    gram = multiply(active, transpose(active))
    check(gram[0][1] == 0 and gram[1][0] == 0, "greedy active root Gram")
    retained = max(range(2), key=lambda j: gram[j][j])
    discard_loss += gram[1 - retained][1 - retained]
    direct_loss = energy - gram[retained][retained] - sum(
        (norm2([data[i]]) for data, i in zip(child_data, chosen, strict=True)), F(0)
    )

    # For arbitrary leaf lines, p and q are the squared cosines with their
    # first coordinate axes. The best possible captured energy is the max
    # of two affine functions on [0,1]^2, so a vertex attains its maximum.
    best_capture = max(
        max(9 * p, 4 * q) + 4 * (1 - p) + (1 - q)
        for p, q in product((0, 1), repeat=2)
    )
    optimum = energy - best_capture
    check(optimum == 8 and discard_loss == direct_loss == 9 and optimum <= direct_loss <= 2 * optimum,
          "greedy loss accounting and benchmark")
    print("A.1 bottom-up SVD: direct loss = discard loss = 9, exact optimum = 8")


def verify_correction():
    for d, offset in product(range(1, 4), range(12)):
        case = f"anchor d={d}, offset={offset}"
        anchor = [[F(d) if i == j else F(0) for j in range(2)] for i in range(6)]
        error = [
            [F(d * ((3 * i + 5 * j + offset) % 7 - 3), 32) for j in range(2)]
            for i in range(6)
        ]
        fitted = subtract(anchor, error)
        fitted_t = transpose(fitted)
        gram = multiply(fitted_t, fitted)
        check(gram[0][0] * gram[1][1] > gram[0][1] * gram[1][0], case + " Gram")
        correction = multiply(multiply(error, inverse(gram)), fitted_t)
        other = diagonal(*(d * j for j in range(1, 7)))
        err2 = norm2(error)
        check(multiply(correction, fitted) == error, case + " interpolation")
        check(err2 <= F(d * d, 4), case + " scale")
        check(d * d * norm2(correction) <= 4 * err2, case + " correction size")
        check(norm2(multiply(correction, other)) <= 144 * err2, case + " residual")
        leaf_map = add(identity(6), correction)
        # Certify the stronger operator-norm statement directly in PSD order.
        check(is_psd(subtract(scale(identity(6), 4), multiply(transpose(leaf_map), leaf_map))),
              case + " leaf map norm")

        anchor_p = projector(*transpose(anchor))
        fitted_p = projector(*fitted_t)
        off_anchor = subtract(identity(6), anchor_p)
        transform = multiply(off_anchor, subtract(identity(6), fitted_p))
        check(norm2(multiply(transform, fitted)) == 0, case + " root-only kernel")
        check(multiply(off_anchor, transform) == transform, case + " root-only range")
        check(is_psd(subtract(identity(6), multiply(transpose(transform), transform))),
              case + " root-only contraction")
        displacement = norm2(subtract(transform, off_anchor))
        check(displacement == norm2(multiply(subtract(identity(6), fitted_p), anchor_p)),
              case + " root-only displacement identity")
        check(d * d * displacement <= err2, case + " root-only displacement bound")
    print("A.4 anchor correction and root-only contraction: 36 exact rational cases")


def verify_quotas():
    trees = nodes = 0
    for k, levels, offset in product(range(1, 9), range(1, 7), range(5)):
        trees += 1
        end = 1 << levels
        n = 2 * end * k
        reserved = [0] * end
        slack = F(1, 8 * n)
        for i in range(1, end):
            parent = reserved[i // 2]
            reserved[i] = parent + (i + offset) % (k - parent + 1)

        quotas = [0] * end
        subtree_quotas = [0] * end
        for i in range(end - 1, 0, -1):
            nodes += 1
            case = f"quota k={k}, L={levels}, offset={offset}, node={i}"
            size = (end * k) >> (i.bit_length() - 1)
            s = k - reserved[i]
            if 2 * i >= end:
                active = size - reserved[i]
                descendants = 0
            else:
                children = (2 * i, 2 * i + 1)
                leftover = sum(reserved[j] for j in children) - reserved[i]
                active = sum(k - reserved[j] for j in children) + leftover
                descendants = sum(subtree_quotas[j] for j in children)
                check(all(k - reserved[j] + 2 <= s + 2 for j in children),
                      case + " multiplier order")
            quotas[i] = active - s
            subtree_quotas[i] = quotas[i] + descendants
            check(quotas[i] == k and subtree_quotas[i] == size - reserved[i] - s,
                  case + " telescoping")
            cutoff = F(1, s + 2)
            check(s + slack <= (s + 1) * (1 - cutoff), case + " trace margin")
            if s:
                check(F(5 * (s + 2), 4) <= 2 * (s + 1), case + " constant-rank factor")
        eta = F(2, 32 * n * n)
        check((sum(quotas) + end - 1) * eta <= slack, "total quota perturbation")
        penalty = 32 * n * n
        gradient = n * (1 + penalty)
        epsilon = F(1, 4 * levels)
        step = epsilon / gradient**2
        iterations = (2 * n)**2 * gradient**2 / epsilon**2
        check(iterations.denominator == 1 and iterations > 0, "iteration count")
        distance_term = F((2 * n)**2) / (2 * step * iterations)
        gradient_term = step * gradient**2 / 2
        check(distance_term + gradient_term == epsilon, "summed subgradient bound")
        check((1 + epsilon) / penalty <= eta and 1 + epsilon * levels == F(5, 4),
              "penalty violation and cost bounds")
    check((trees, nodes) == (240, 4800), "quota case count")
    print(f"A.2-A.4 quota, trace, rank and iteration constants: {trees} trees, {nodes} nodes")


def leaves(node, levels):
    below = levels - node.bit_length()
    return range(node << below, (node + 1) << below)


def ancestors(node):
    path = []
    while node:
        path.append(node)
        node //= 2
    return path


def coordinate(leaf, index, value=1):
    return {(leaf, index): value}


def uniform(node, index, levels):
    return {(leaf, index): 1 for leaf in leaves(node, levels)}


def difference(node, index, levels):
    return {
        **uniform(2 * node, index, levels),
        **{key: -1 for key in uniform(2 * node + 1, index, levels)},
    }


def restrict(vector, node, levels):
    leaf_range = leaves(node, levels)
    return {key: value for key, value in vector.items() if key[0] in leaf_range}


def inner(left, right):
    return sum((value * right.get(key, 0) for key, value in left.items()), F(0))


def loss(vector, basis):
    return inner(vector, vector) - sum(
        (inner(vector, item) ** 2 / inner(item, item) for item in basis), F(0)
    )


def orthogonal(columns):
    return all(inner(column, column) > 0 for column in columns) and all(
        inner(a, b) == 0 for a, b in combinations(columns, 2)
    )


def comparator_loss(data, spaces, k, levels):
    total = F(0)
    for node in range(1, 1 << levels):
        columns = data.get(node, [])
        basis = spaces.get(node, [])
        check(len(columns) <= k and orthogonal(columns), f"data normalization at {node}")
        check(len(basis) <= k and orthogonal(basis), f"comparator dimension at {node}")
        if node > 1:
            check(all(loss(restrict(v, node, levels), basis) == 0
                      for v in spaces.get(node // 2, [])), f"comparator nesting at {node}")
        total += sum((loss(column, basis) for column in columns), F(0))
    return total


def cut_columns(data, node, levels):
    return [
        restricted
        for j in ancestors(node)
        for column in data.get(j, [])
        if (restricted := restrict(column, node, levels))
    ]


def axis_spectrum(columns):
    energy_by_axis = {}
    for column in columns:
        check(len(column) == 1, "cut Gram is not diagonal")
        axis, value = next(iter(column.items()))
        energy_by_axis[axis] = energy_by_axis.get(axis, F(0)) + value**2
    return sorted(energy_by_axis.values(), reverse=True)


def verify_distributed_example(k, levels):
    theta = F(1, 2 * levels)
    leaf0, leaf1 = (1 << levels) - 2, (1 << levels) - 1
    branch = leaf0 // 2
    kept = {
        1: [uniform(1, 1, levels)],
        **{j: [uniform(j, c, levels) for c in range(2, k)] for j in (2, 3)},
    }
    remainder = {
        branch: [difference(branch, 2, levels)],
        leaf0: [coordinate(leaf0, c, theta) for c in (k, k + 1)],
    }
    data = {**kept, **remainder}
    spaces = {i: cut_columns(kept, i, levels) for i in range(1, 1 << levels)}
    spaces[branch] += remainder[branch]
    spaces[leaf0] += remainder[leaf0][:1]
    optimum = theta**2
    check(comparator_loss(data, spaces, k, levels) == optimum, "distributed upper bound")
    spectrum = axis_spectrum(cut_columns(data, leaf0, levels))
    check(spectrum == [2] + [1] * (k - 2) + [optimum] * 2, "distributed cut spectrum")
    check(sum(spectrum[k:], F(0)) == optimum, "distributed lower bound")
    check(optimum < 4 * optimum <= 4 * levels * optimum <= 1, "distributed scale window")
    beta = F(0)
    for leaf in leaves(1, levels):
        anchors = cut_columns(kept, leaf, levels)
        check(len(anchors) == k - 1 and axis_spectrum(anchors) == [1] * (k - 1),
              "distributed selected stacks")
        residual_spec = axis_spectrum(cut_columns(remainder, leaf, levels))
        beta = max(beta, max(residual_spec, default=F(0)))
        if leaf in leaves(branch, levels):
            check(loss(restrict(remainder[branch][0], leaf, levels), anchors) == 0,
                  "distributed dependent prefix")
        if leaf == leaf0:
            for column in remainder[leaf0]:
                check(min(axis_spectrum(anchors + [column])) == optimum,
                      "distributed leaf prefix below threshold")
    check(beta == 1, "distributed beta")
    check(all(k - len(cut_columns(kept, i, levels)) == 1 for i in remainder),
          "distributed cutoff")
    check(4 * (1 + beta) * min(levels, F(15, 4)) == 30, "distributed factor")


def verify_locking_example(k, levels):
    m = 1 << (levels - 1)
    data = {1: [uniform(1, c, levels) for c in range(1, k + 1)]}
    data.update({i: [difference(i, i.bit_length() - 1, levels)] for i in range(2, m)})
    locked = {i: cut_columns({1: data[1]}, i, levels) for i in range(1, 2 * m)}
    flexible = {i: locked[i][:-1] + (data[i] if 2 <= i < m else [])
                for i in locked}
    check(comparator_loss(data, flexible, k, levels) == m, "locking free upper bound")
    check(comparator_loss(data, locked, k, levels) == (levels - 2) * m, "locked loss")
    check(all(len(basis) == k for basis in locked.values()), "forced locked range")
    cut_tail = F(0)
    for i in (2, 3):
        columns = cut_columns(data, i, levels)
        spectrum = sorted(inner(v, v) for v in columns)
        check(orthogonal(columns) and spectrum == [F(m, 2)] * (k + 1), "locking cut Gram")
        cut_tail += sum(spectrum[k:], F(0))
    check(cut_tail == m, "locking free lower bound")
    for leaf in leaves(1, levels):
        check(axis_spectrum(locked[leaf]) == [1] * k, "locked leaf anchor spectrum")
        check(axis_spectrum(cut_columns({i: data[i] for i in data if i != 1}, leaf, levels))
              == [1] * (levels - 2), "locked leaf residual spectrum")


def verify_empty_example(k, levels):
    leaf = (1 << levels) - 1
    repeated = [coordinate(leaf, c) for c in range(1, k + 1)]
    path = ancestors(leaf)
    data = {i: repeated for i in path[1:]}
    data[leaf] = [coordinate(leaf, c) for c in range(k + 1, 2 * k + 1)]
    check(comparator_loss(data, {i: repeated for i in path}, k, levels) == k,
          "empty plan upper bound")
    spectrum = axis_spectrum(cut_columns(data, leaf, levels))
    check(spectrum == [levels - 1] * k + [1] * k and sum(spectrum[k:], F(0)) == k,
          "empty plan lower bound")
    check(all(any(j != leaf and all(not restrict(v, j, levels) for v in data[i])
                  for j in leaves(i, levels)) for i in path[1:]), "empty strict ancestor tests")
    check(axis_spectrum(data[leaf]) == [1] * k and 1 < 4 * k, "empty marked leaf test")
    energy = sum((inner(v, v) for block in data.values() for v in block), F(0))
    cutoffs = [
        (energy if h < k else 0) + 4 * (1 if h == 0 else min(levels, F(5 * (h + 2), 4))) * k
        for h in range(k + 1)
    ]
    check(energy == levels * k and min(levels, F(5 * (k + 2), 4)) == levels
          and min([levels * k, *cutoffs]) == levels * k, "empty plan bounds")


def verify_examples():
    distributed = list(product(range(3, 8), range(4, 6)))
    locking = [(k, levels) for levels in range(3, 7) for k in range(levels - 1, levels + 2)]
    empty = [(k, levels) for levels in range(2, 7) for k in range(levels, levels + 3)]
    for cases, validate in (
        (distributed, verify_distributed_example),
        (locking, verify_locking_example),
        (empty, verify_empty_example),
    ):
        for k, levels in cases:
            validate(k, levels)
    print(f"A.5 normalized examples: {len(distributed)} distributed, "
          f"{len(locking)} full-root locking, {len(empty)} empty-plan")


def verify_identities():
    for t in range(-5, 6):
        p, q = projector([1, 0]), projector([1, t])
        other_p, other_q = subtract(identity(2), p), subtract(identity(2), q)
        target = 1 - F(1, 1 + t * t)
        check(norm2(multiply(other_p, q)) == norm2(multiply(other_q, p)) == target,
              f"projector displacement t={t}")
        matrix, trunc, tail = diagonal(2, 1), diagonal(2, 0), diagonal(0, 1)
        a, b, c = (norm2(multiply(other_q, z)) for z in (matrix, trunc, tail))
        check(a == b + c and c <= 1 <= a, f"normalization t={t}")

        old = projector([1, t, 0, 0])
        extended = projector([1, t, 0, 0], [0, 0, 1, 0])
        twice_c = diagonal(F(1, 2), 2, 1, 0)
        expected = 2 <= t * t
        check(is_psd(subtract(twice_c, old)) == expected
              and is_psd(subtract(twice_c, extended)) == expected, f"signed extension t={t}")
    print("A.3, A.4, A.6 projector, orthogonal tail and extension identities: 11 cases each")


def verify_hierarchical_rounding():
    # Two rank-one children with fractional discards. The parent sum mixes
    # the children and does not commute with the starting discarded projector.
    child_c = diagonal(F(1, 4), F(3, 4))
    child_discards = [[1, 2, 0, 0], [0, 0, 1, -2]]
    embedded = diagonal(F(1, 4), F(3, 4), F(1, 4), F(3, 4))
    coupling = projector([1, 0, 1, 0])
    parent_e = add(diagonal(F(1, 16), F(1, 8), F(1, 16), F(1, 8)), scale(coupling, F(5, 8)))
    parent_c = add(embedded, parent_e)
    check(trace(parent_e) == 1 and trace(child_c) == 1, "fractional discard quotas")
    check(not is_psd(subtract(scale(parent_c, 3), identity(4))), "nontrivial rounding threshold")
    starting = projector(*child_discards)
    check(multiply(starting, parent_c) != multiply(parent_c, starting),
          "fractional rounding fixture commutativity")
    for matrix in (parent_c, subtract(identity(4), parent_c), subtract(parent_c, embedded)):
        check(is_psd(matrix), "fractional rounding feasibility")
    check(is_psd(subtract(scale(child_c, 3), projector([1, 2]))), "child discard domination")
    check(is_psd(subtract(scale(child_c, 3), projector([1, -2]))), "second child domination")
    check(is_psd(subtract(scale(parent_c, 3), starting)), "starting domination")
    extension = [1, 0, 1, 0]
    extended = projector(*child_discards, extension)
    check(is_psd(subtract(scale(parent_c, 3), extended)), "extended domination")
    check(multiply(extended, starting) == starting, "child discard containment")
    check(trace(extended) == 3, "parent discard rank")

    parent_data = [[1, -2], [2, 1], [-1, 3], [1, 4]]
    child_data = ([[0, 2], [2, 1]], [[-1, 1], [3, 2]])
    parent_gram = multiply(parent_data, transpose(parent_data))
    fractional_by_discard = trace(multiply(parent_gram, parent_e))
    fractional_by_block = trace(multiply(parent_gram, parent_c))
    rounded = norm2(multiply(extended, parent_data))
    check(rounded <= 3 * fractional_by_block, "rounded parent loss")
    for j, (data, direction) in enumerate(zip(child_data, ([1, 2], [1, -2]), strict=True)):
        child_gram = multiply(data, transpose(data))
        restricted = parent_data[2 * j:2 * j + 2]
        ancestor_gram = multiply(restricted, transpose(restricted))
        fractional_by_discard += trace(multiply(add(child_gram, ancestor_gram), child_c))
        fractional_by_block += trace(multiply(child_gram, child_c))
        rounded += norm2(multiply(projector(direction), data))
    check(fractional_by_discard == fractional_by_block, "fractional objective regrouping")
    check(rounded <= 3 * fractional_by_block, "rounded total loss")
    print("A.2-A.3 hierarchical rounding: noncommuting PSD extension and exact loss regrouping")


def verify_reconstruction():
    shape = 8
    tree_indices = {1: list(range(4)), 2: list(range(4, 8)),
                    **{i + 3: [2 * i, 2 * i + 1] for i in range(4)}}
    left = {1: [1, 2, -1, 3], 2: [2, 1, 3, -1], 3: [1, 2],
            4: [-1, 3], 5: [2, 1], 6: [3, -1]}
    right = {1: [2, 1, 1, -2], 2: [1, 3, 2, 1], 3: [2, 1],
             4: [1, -2], 5: [1, 3], 6: [2, 1]}
    original = [[F((3 * i + 5 * j + i * j) % 11 - 5) for j in range(shape)] for i in range(shape)]
    approximation = [row[:] for row in original]
    owner = [[0] * shape for _ in range(shape)]
    block_loss = row_loss = col_loss = F(0)
    for i in range(1, 7):
        sibling = i + 1 if i % 2 else i - 1
        row_ids, col_ids = tree_indices[i], tree_indices[sibling]
        block = [[original[row][col] for col in col_ids] for row in row_ids]
        q, p = projector(left[i]), projector(right[sibling])
        fitted = multiply(multiply(q, block), p)
        error = norm2(subtract(block, fitted))
        first = norm2(subtract(block, multiply(q, block)))
        second = norm2(subtract(multiply(q, block), fitted))
        column = norm2(subtract(block, multiply(block, p)))
        check(error == first + second and second <= column, f"two-sided loss at node {i}")
        block_loss += error
        row_loss += first
        col_loss += column
        for row, values in zip(row_ids, fitted, strict=True):
            for col, value in zip(col_ids, values, strict=True):
                owner[row][col] += 1
                approximation[row][col] = value
    for row, col in product(range(shape), repeat=2):
        check(owner[row][col] == (row // 2 != col // 2), "directed block partition")
    for i in range(1, 7):
        rows = tree_indices[i]
        cols = [j for j in range(shape) if j not in rows]
        for matrix, basis in ((approximation, left[i]), (transpose(approximation), right[i])):
            cut = [[matrix[row][col] for col in cols] for row in rows]
            check(multiply(projector(basis), cut) == cut, f"two-sided cut space at node {i}")
    check(norm2(subtract(original, approximation)) == block_loss <= row_loss + col_loss,
          "global reconstruction loss")
    print("A.6 two-sided reconstruction: all 12 cut spaces and exact global loss bound")


def main():
    verify_greedy_accounting()
    verify_correction()
    verify_quotas()
    verify_examples()
    verify_identities()
    verify_hierarchical_rounding()
    verify_reconstruction()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
