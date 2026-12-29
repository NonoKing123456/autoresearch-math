from fractions import Fraction
from itertools import combinations, permutations, product


def require(condition, detail):
    if not condition:
        print(f"FAILED {detail}", flush=True)
        raise SystemExit(1)


def adjacency(n, edges):
    matrix = [[0] * n for _ in range(n)]
    for i, j, sign in edges:
        matrix[i][j] = matrix[j][i] = sign
    return matrix


def degree_orders(n, edges):
    degree = [0] * n
    for i, j in edges:
        degree[i] += 1
        degree[j] += 1
    groups = [[i for i in range(n) if degree[i] == d] for d in sorted(set(degree))]
    for order in product(*(permutations(group) for group in groups)):
        yield tuple(i for group in order for i in group)


def underlying_children(graphs, n):
    pairs = tuple(combinations(range(n), 2))
    canonical_graphs = set()
    for parent in graphs:
        for neighbors in range(1, 1 << (n - 1)):
            edges = parent + tuple((i, n - 1) for i in range(n - 1) if neighbors >> i & 1)
            graph = adjacency(n, ((i, j, 1) for i, j in edges))
            # Any isomorphism preserves degree. Sort degrees first, then minimize the edge mask.
            key = min(
                sum(graph[order[i]][order[j]] << p for p, (i, j) in enumerate(pairs))
                for order in degree_orders(n, edges)
            )
            canonical_graphs.add(key)
    return [
        tuple(edge for p, edge in enumerate(pairs) if key >> p & 1)
        for key in sorted(canonical_graphs)
    ]


def signings(n, edges):
    tree_paths = {0: ()}
    tree_edges = set()
    while len(tree_paths) < n:
        for i, j in edges:
            if (i in tree_paths) != (j in tree_paths):
                parent, child = (i, j) if i in tree_paths else (j, i)
                tree_paths[child] = (*tree_paths[parent], (i, j))
                tree_edges.add((i, j))

    chords = tuple(edge for edge in edges if edge not in tree_edges)
    if not chords:
        yield adjacency(n, ((i, j, 1) for i, j in edges))
        return

    # A switching class is indexed by the signs of the fundamental cycles.
    cycles = [((i, j), *tree_paths[i], *tree_paths[j]) for i, j in chords]
    chord_bits = {edge: 1 << p for p, edge in enumerate(chords)}
    edge_set = set(edges)
    transformations = set()
    for order in degree_orders(n, edges):
        if any(tuple(sorted((order[i], order[j]))) not in edge_set for i, j in edges):
            continue
        rows = []
        for cycle in cycles:
            bits = 0
            for i, j in cycle:
                bits ^= chord_bits.get(tuple(sorted((order[i], order[j]))), 0)
            rows.append(bits)
        transformations.add(tuple(rows))

    seen = set()
    for code in range(1 << len(chords)):
        if code in seen:
            continue
        for rows in transformations:
            seen.add(sum(((code & bits).bit_count() % 2) << p for p, bits in enumerate(rows)))
        yield adjacency(n, ((i, j, -1 if code & chord_bits.get((i, j), 0) else 1) for i, j in edges))


def represents_dn(matrix):
    pending = set(range(len(matrix)))
    while pending:
        order = [min(pending)]
        pending.remove(order[0])
        while pending:
            vertex = max(pending, key=lambda i: (sum(matrix[i][j] != 0 for j in order), -i))
            if not any(matrix[vertex][j] for j in order):
                break
            order.append(vertex)
            pending.remove(vertex)
        submatrix = [[matrix[i][j] for j in order] for i in order]
        if not represents_connected_dn(submatrix):
            return False
    return True


def represents_connected_dn(matrix):
    roots = [{0: 1, 1: 1}]

    def extend(coordinates):
        vertex = len(roots)
        if vertex == len(matrix):
            return True
        anchor = next(j for j in range(vertex) if matrix[vertex][j])
        for shared, anchor_sign in roots[anchor].items():
            shared_sign = anchor_sign * matrix[vertex][anchor]
            for other in range(coordinates + 1):
                if other in roots[anchor]:
                    continue
                for other_sign in ((1,) if other == coordinates else (-1, 1)):
                    if any(
                        shared_sign * root.get(shared, 0) + other_sign * root.get(other, 0)
                        != matrix[vertex][j]
                        for j, root in enumerate(roots)
                    ):
                        continue
                    roots.append({shared: shared_sign, other: other_sign})
                    if extend(coordinates + (other == coordinates)):
                        return True
                    roots.pop()
        return False

    return extend(2)


def minimal_obstructions(target, max_order):
    graphs = [()]
    obstructions = []
    for n in range(2, max_order + 1):
        graphs = underlying_children(graphs, n)
        signed_count = 0
        before = len(obstructions)
        for edges in graphs:
            for matrix in signings(n, edges):
                signed_count += 1
                if represents_dn(matrix):
                    continue
                if all(
                    represents_dn([
                        [entry for j, entry in enumerate(row) if j != deleted]
                        for i, row in enumerate(matrix) if i != deleted
                    ])
                    for deleted in range(n)
                ):
                    obstructions.append(matrix)
        print(
            f"order={n} underlying={len(graphs)} signed={signed_count} "
            f"minimal_non_Dn={len(obstructions) - before} cumulative={len(obstructions)}",
            flush=True,
        )
        if len(obstructions) >= target:
            break
    return obstructions


LOW = Fraction("2.0198008")
HIGH = Fraction("2.0198009")
F = adjacency(6, ((i, j, -1) for i, j in ((0, 1), (0, 2), (0, 5), (2, 3), (4, 5))))


def scaled_shift(graph, shift):
    return [
        [shift.numerator if i == j else shift.denominator * sign for j, sign in enumerate(row)]
        for i, row in enumerate(graph)
    ]


def characteristic_coefficients(matrix):
    # Newton identities for det(xI + M); the integer scale preserves the inertia.
    n = len(matrix)
    columns = list(zip(*matrix))
    power = matrix
    traces = [0]
    coeffs = [1]
    for k in range(1, n + 1):
        traces.append(sum(power[i][i] for i in range(n)))
        numerator = sum((-1) ** (i - 1) * traces[i] * coeffs[k - i] for i in range(1, k + 1))
        next_coeff, residue = divmod(numerator, k)
        require(residue == 0, f"Newton coefficient {k} is nonintegral")
        coeffs.append(next_coeff)
        if k < n:
            power = [[sum(a * b for a, b in zip(row, col)) for col in columns] for row in power]
    return coeffs


def positive_definite(coeffs):
    return min(coeffs) > 0


def negative_direction(coeffs):
    # A negative eigenvalue yields a positive root. Conversely, a PSD matrix
    # has nonnegative coefficients because each factor is x + eigenvalue.
    return min(coeffs) < 0


def sign_coefficients(graph, shift):
    return characteristic_coefficients(scaled_shift(graph, shift))


def powers_sum(*terms):
    # Evaluate identities in the quotient by R^6 - R^2 - 1.
    coeffs = [0] * max(6, 1 + max(degree for degree, _ in terms))
    for degree, coefficient in terms:
        coeffs[degree] += coefficient
    for i in range(len(coeffs) - 1, 5, -1):
        coeffs[i - 4] += coeffs[i]
        coeffs[i - 6] += coeffs[i]
    return tuple(coeffs[:6])


def root_bracket():
    require(powers_sum((30, 1), (20, -5), (10, 4), (0, -1)) == (0,) * 6,
            "threshold polynomial at t=R^5")
    require(powers_sum((6, 1), (2, -1), (0, -1)) == (0,) * 6,
            "R(R^5-R)=1")
    require(powers_sum((10, 2), (0, -1), (16, -1), (6, 1)) == (0,) * 6,
            "L1(t)+L2(t)=R after clearing denominators")

    def threshold_poly(s):
        return s**6 - 5 * s**4 + 4 * s**2 - 1

    # For u=s^2 >= 4, dP/du = 3(u-4)^2 + 14(u-4) + 12.
    require(2 < LOW < HIGH and threshold_poly(LOW) < 0 < threshold_poly(HIGH),
            "threshold bracket")
    lower, upper = Fraction(1), Fraction(2)
    for _ in range(64):
        middle = (lower + upper) / 2
        if middle**6 - middle**2 - 1 < 0:
            lower = middle
        else:
            upper = middle
    require(lower**6 - lower**2 - 1 < 0 < upper**6 - upper**2 - 1, "R bracket")
    require(LOW < lower**5 < upper**5 < HIGH, "independent R-derived threshold bracket")
    print("Exact threshold bracket 2.0198008 < t < 2.0198009 and L1(t)+L2(t)=R", flush=True)
    return lower, upper


def cycle_pivot(length, shift):
    cycle = adjacency(length, [
        *((i, i + 1, 1) for i in range(length - 1)),
        (length - 1, 0, (-1) ** (length + 1)),
    ])
    inner = [row[1:] for row in cycle[1:]]
    numerator = sign_coefficients(cycle, shift)[-1]
    inner_coeffs = sign_coefficients(inner, shift)
    require(positive_definite(inner_coeffs), f"cycle inner path order={length - 1}")
    return Fraction(numerator, shift.denominator * inner_coeffs[-1])


def cycle_and_bridge_checks(R_lower, R_upper):
    r_lower, r_upper = 1 / R_upper, 1 / R_lower
    low = {m: cycle_pivot(m, LOW) for m in range(3, 7)}
    high = {m: cycle_pivot(m, HIGH) for m in range(3, 7)}
    bounds = {
        "R-r<1/t": HIGH**2 - 4 < 1 / HIGH**2,
        "C3>R": low[3] > R_upper,
        "r<C4<R": r_upper < low[4] and high[4] < R_lower,
        "C5<r": high[5] < r_lower,
        "C3*C6<1": min(low[3], low[6]) > 0 and high[3] * high[6] < 1,
        "C3-1/t<r": high[3] - 1 / HIGH < r_lower,
        "C4-1/t<1/C3": high[4] - 1 / HIGH < 1 / high[3],
        "1/C3+r+1/t>t": 1 / high[3] + r_lower + 1 / HIGH > HIGH,
        "r<2/t<R": r_upper < 2 / HIGH and 2 / LOW < R_lower,
    }
    for name, condition in bounds.items():
        require(condition, name)
    print(f"Cycle and bridge inequalities certified ({len(bounds)}): {', '.join(bounds)}", flush=True)


def decorated_core(k, z=0, a=0, b=0, square_neighbors=(1,)):
    # Triangle root 0, square root 3, square neighbors 4 and 6, opposite 5.
    edges = [(0, 1, 1), (1, 2, 1), (0, 2, 1), (3, 4, 1),
             (4, 5, 1), (5, 6, 1), (6, 3, -1)]
    order = 7

    def path(start, length, endpoint=None):
        nonlocal order
        for step in range(length):
            if step == length - 1 and endpoint is not None:
                finish = endpoint
            else:
                finish = order
                order += 1
            edges.append((start, finish, 1))
            start = finish

    path(0, k, 3)
    for i, length in enumerate(square_neighbors):
        path(4 if i < 2 else 6, length)
    for start, length in ((5, z), (1, a), (2, b)):
        path(start, length)
    return adjacency(order, edges)


def two_cycle_checks():
    exclusions = {
        "length-2 at p": decorated_core(1, square_neighbors=(2,)),
        "two leaves at p": decorated_core(1, square_neighbors=(1, 1)),
        "one leaf each at p,q": decorated_core(1, square_neighbors=(1, 0, 1)),
        "z=3": decorated_core(1, 3),
        "k=6": decorated_core(6),
        "a=4": decorated_core(1, 0, 4),
    }
    for name, graph in exclusions.items():
        require(negative_direction(sign_coefficients(graph, HIGH)), f"exclusion {name}")
    print(f"Negative direction at h for all six exclusions: {', '.join(exclusions)}", flush=True)

    expected = {
        (1, 0, 1, 1), (1, 0, 2, 0), (1, 0, 2, 1), (1, 0, 3, 0),
        (1, 1, 1, 0), (1, 2, 0, 0),
        (2, 0, 1, 0), (2, 0, 1, 1), (2, 0, 2, 0), (2, 1, 0, 0),
        (3, 0, 0, 0), (3, 0, 1, 0), (4, 0, 0, 0), (4, 0, 1, 0), (5, 0, 0, 0),
    }
    included = set()
    rejected_at_high = 0
    pd_at_low = 0
    negative_at_two = 0
    orders = {}
    for k, z, a in product(range(1, 6), range(3), range(4)):
        for b in range(a + 1):
            key = (k, z, a, b)
            graph = decorated_core(*key)
            lower = sign_coefficients(graph, LOW)
            upper = sign_coefficients(graph, HIGH)
            good_upper_test = positive_definite(lower)
            fails_upper_test = negative_direction(upper)
            require(good_upper_test != fails_upper_test, f"unresolved t comparison for {key}")
            good_lower_test = negative_direction(sign_coefficients(graph, Fraction(2)))
            pd_at_low += good_upper_test
            rejected_at_high += fails_upper_test
            negative_at_two += good_lower_test
            if good_upper_test and good_lower_test:
                included.add(key)
                orders[key] = len(graph)
    require(included == expected, f"tuple mismatch added={sorted(included - expected)} removed={sorted(expected - included)}")
    require(max(orders.values()) == 12, "maximum order")
    per_bridge = [sum(key[0] == k for key in included) for k in range(1, 6)]
    one_path = sorted(k for k, z, a, b in included if not (z or a or b))
    two_paths = sorted({k for k, z, a, b in included if sum(length > 0 for length in (z, a, b)) == 1})
    require(per_bridge == [6, 4, 2, 2, 1] and one_path == [3, 4, 5] and two_paths == [1, 2, 3, 4],
            "attached path and bridge counts")
    print(f"150 tuples: PD at l={pd_at_low}, negative at h={rejected_at_high}, negative at 2={negative_at_two}", flush=True)
    print(f"Accepted (k,z,a,b)={sorted(included)}", flush=True)
    print(f"Classes={len(included)}, maximum order={max(orders.values())}, bridge counts={per_bridge}, "
          f"one-path bridges={one_path}, two-path bridges={two_paths}", flush=True)


def inverse_at(graph, shift):
    n = len(graph)
    block = [
        [shift if i == j else Fraction(value) for j, value in enumerate(row)]
        + [Fraction(i == j) for j in range(n)]
        for i, row in enumerate(graph)
    ]
    for i in range(n):
        pivot = next((j for j in range(i, n) if block[j][i]), None)
        require(pivot is not None, "singular inverse target")
        block[i], block[pivot] = block[pivot], block[i]
        value = block[i][i]
        block[i] = [entry / value for entry in block[i]]
        for j in range(n):
            if j != i and block[j][i]:
                value = block[j][i]
                block[j] = [entry - value * eliminated for entry, eliminated in zip(block[j], block[i])]
    return [row[n:] for row in block]


def bilinear(inverse, x, y):
    return sum(
        (x_i * y_j * inverse[i][j] for i, x_i in enumerate(x) if x_i for j, y_j in enumerate(y) if y_j),
        Fraction(0),
    )


def unit(n, i, sign=1):
    return tuple(sign if j == i else 0 for j in range(n))


def path_load(shift, length):
    value = Fraction(0)
    for _ in range(length):
        require(shift > value, "nonpositive path pivot")
        value = 1 / (shift - value)
    return value


def same_tree_as_F(graph):
    return len(graph) == len(F) and any(
        all(bool(graph[order[i]][order[j]]) == bool(F[i][j]) for i, j in combinations(range(len(F)), 2))
        for order in permutations(range(len(F)))
    )


def obstruction_checks():
    require(HIGH**2 < 5 and HIGH < 3, "K1,5 and all-negative K4 exclusion")
    print("K1,5 and all-negative K4 excluded by h^2 < 5 and h < 3", flush=True)
    # The proof note supplies the published total, not the adjacency lists.
    obstructions = minimal_obstructions(49, 6)
    require(len(obstructions) == 49, f"found {len(obstructions)} minimal non-Dn classes")
    require(sum(same_tree_as_F(graph) for graph in obstructions) == 1, "unique F in obstruction list")
    blocked = 0
    tested_blocks = 0
    test_vectors = 0
    load = path_load(HIGH, 12)
    for i, graph in enumerate(obstructions):
        if same_tree_as_F(graph):
            continue
        if not positive_definite(sign_coefficients(graph, HIGH)):
            blocked += 1
            continue
        tested_blocks += 1
        inverse = inverse_at(graph, HIGH)
        for b in product((-1, 0, 1), repeat=len(graph)):
            if not any(b):
                continue
            require(load * bilinear(inverse, b, b) > 1, f"obstruction {i}, vector={b}")
            test_vectors += 1
    print(f"49 independently generated minimal non-Dn classes including F; "
          f"excluding F: non-PD at h={blocked}, PD blocks={tested_blocks}, "
          f"L12(h) quadratic tests={test_vectors}", flush=True)


def check_exact_tip_columns():
    # Tip 3 inverse column as polynomials in R, using t=R^5.
    column = (
        ((3, 1),), ((4, 1), (0, -1)), ((2, 1),),
        ((1, 1),), ((5, 1), (3, -1)), ((0, 1),),
    )
    swap = (0, 1, 5, 4, 3, 2)
    for tip, entries in ((3, column), (4, tuple(column[i] for i in swap))):
        for i in range(len(F)):
            terms = [(degree + 5, coefficient) for degree, coefficient in entries[i]]
            for j, edge in enumerate(F[i]):
                terms.extend((degree, edge * coefficient) for degree, coefficient in entries[j] if edge)
            terms.append((0, -int(i == tip)))
            require(powers_sum(*terms) == (0,) * 6, f"F inverse column at t, tip={tip}, row={i}")
        require(entries[tip] == ((1, 1),), f"F diagonal inverse at t, tip={tip}")


def extension_test(inverse, columns, edge_sign, special, load):
    # Inverse quadratic form of the augmented graph with one or two outside vertices.
    diagonals = [HIGH - bilinear(inverse, column, column) for column in columns]
    if min(diagonals) <= 0:
        return False, 0
    if len(columns) == 2:
        offdiag = edge_sign - bilinear(inverse, columns[0], columns[1])
        determinant = diagonals[0] * diagonals[1] - offdiag**2
        if determinant <= 0:
            return False, 0
    tested = 0
    for x in special:
        base = bilinear(inverse, x, x)
        offsets = [bilinear(inverse, column, x) for column in columns]
        for y in product((-1, 0, 1), repeat=len(columns)):
            if not any(x) and not any(y):
                continue
            residual = [value - offset for value, offset in zip(y, offsets)]
            if len(columns) == 1:
                extra = residual[0] ** 2 / diagonals[0]
            else:
                u, v = residual
                extra = (diagonals[1] * u**2 + diagonals[0] * v**2 - 2 * offdiag * u * v) / determinant
            require(load * (base + extra) > 1, f"F extension columns={columns}, edge={edge_sign}, x={x}, y={y}")
            tested += 1
    return True, tested


def tree_checks():
    require(positive_definite(sign_coefficients(F, Fraction(2))), "F positive definiteness at 2")
    require(positive_definite(sign_coefficients(F, LOW)), "F positive definiteness at l")
    check_exact_tip_columns()
    inverse_two = inverse_at(F, Fraction(2))
    require(all(inverse_two[i][i] == Fraction(4, 3) for i in (3, 4)), "F tip inverse at 2")
    print("F positive definite at 2 and l; exact tip inverse diagonals R at t and 4/3 at 2", flush=True)
    inverse = inverse_at(F, HIGH)
    tips = tuple(unit(len(F), i, sign) for i, sign in product((3, 4), (-1, 1)))
    special = ((0,) * len(F), *tips)
    load_twelve = path_load(HIGH, 12)
    load_extension = path_load(HIGH, 64)
    require(load_extension > load_twelve, "longer path load")

    one_blocked = one_pd = one_tests = 0
    for b in product((-1, 0, 1), repeat=len(F)):
        if b in special:
            continue
        require(load_twelve * bilinear(inverse, b, b) > 1, f"F base vector={b}")
        pd, count = extension_test(inverse, (b,), 0, special, load_extension)
        one_pd += pd
        one_blocked += not pd
        one_tests += count
    require(one_pd + one_blocked == 724, "F non-tip vector count")
    for i in (2, 5):
        graph = adjacency(7, [
            *((u, v, F[u][v]) for u, v in combinations(range(len(F)), 2) if F[u][v]),
            (i, 6, 1),
        ])
        require(negative_direction(sign_coefficients(graph, HIGH)), f"F fork at vertex {i}")
    print("All 728 nonzero F vectors resolved: 724 strict L12(h) tests and 4 exact tip equalities. "
          "Both fork extensions have a negative direction at h.", flush=True)
    print(f"Forbidden one-neighbor patterns: non-PD at h={one_blocked}, PD at h={one_pd}, "
          f"additional L64(h) tests={one_tests}", flush=True)

    two_pd = two_blocked = two_tests = 0
    # Switch the new vertices to make their edges to the tips positive.
    # When either column is forbidden, its one-vertex extension already suffices.
    for i, j, edge_sign in product((3, 4), (3, 4), (-1, 0, 1)):
        columns = (unit(len(F), i), unit(len(F), j))
        pd, count = extension_test(inverse, columns, edge_sign, special, load_extension)
        two_pd += pd
        two_blocked += not pd
        two_tests += count
    require(two_pd + two_blocked == 12, "F two-neighbor normalized pattern count")
    print(f"Remaining two-neighbor patterns: non-PD at h={two_blocked}, PD at h={two_pd}, "
          f"additional L64(h) tests={two_tests}", flush=True)


if __name__ == "__main__":
    cycle_and_bridge_checks(*root_bracket())
    two_cycle_checks()
    obstruction_checks()
    tree_checks()
    print("ALL CHECKS PASSED", flush=True)
