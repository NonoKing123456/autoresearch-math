"""Independent exact checks of the bivariate mixed Sobolev proof."""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, isqrt
from random import Random


ZERO = Fraction(0)


def check(condition, label, *witness):
    if not condition:
        print("FAIL", label, *witness)
        raise SystemExit(1)


def subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        yield from combinations(items, size)


def polynomial_integral(coefficients):
    return sum(
        (Fraction(coefficient, degree + 1) for degree, coefficient in enumerate(coefficients)),
        ZERO,
    )


def lattice():
    transports = 0
    for denominator in range(1, 15):
        for cuts in subsets(range(1, denominator)):
            if len(cuts) > 4:
                continue
            endpoints = (0, *cuts, denominator)
            gaps = [Fraction(y - x, denominator) for x, y in zip(endpoints, endpoints[1:])]
            for mesh in (5, 8, 16):
                capacity = [int(2 * mesh * gap) for gap in gaps]
                # Allocate from the closing gap backward, by cumulative capacities.
                increments = []
                total = 0
                for maximum in reversed(capacity):
                    increments.append(min(mesh, total + maximum) - min(mesh, total))
                    total += maximum
                increments.reverse()
                check(sum(increments) == mesh, "degree one", mesh, gaps, increments)
                for increment, gap in zip(increments, gaps):
                    check(0 <= Fraction(increment, mesh) <= 2 * gap,
                          "transport slope", mesh, increment, gap)
                transports += 1

    basis_cells = 0
    # Local nodal basis is built from the two endpoint evaluations on each cell.
    for mesh in (4, 8, 16):
        for node in range(mesh):
            affine = [
                (int(cell == node), int((cell + 1) % mesh == node) - int(cell == node))
                for cell in range(mesh)
            ]
            mean = sum((polynomial_integral(piece) / mesh for piece in affine), ZERO)
            check(mean == Fraction(1, mesh), "nodal hat mean", mesh, node)
            for cell, (constant, slope) in enumerate(affine):
                weighted = polynomial_integral((4 * constant, 4 * slope - 6 * constant, -6 * slope))
                check(weighted == int(node == cell), "weighted extraction", mesh, node, cell)
                # Test the average and derivative coefficients separately for arbitrary b.
                discrete = (Fraction(1, mesh), mesh * (int(node == (cell + 1) % mesh)
                                                          - int(node == cell)))
                check((mean, mesh * slope) == discrete, "multiplier coefficients", mesh, node, cell)
                basis_cells += 1
    print(f"A lattice: {transports} relocation cases, {basis_cells} nodal basis/cell pairs")


def tent(offset, span):
    if not 0 <= offset <= span:
        return ZERO
    return Fraction(2 * min(offset, span - offset), span)


def row_trace():
    rows = gap_checks = 0
    for mesh in (4, 8):
        shapes = range(mesh.bit_length())
        for occupied in subsets(range(mesh)):
            if not occupied:
                continue
            circular = [(start, end, (end - start) % mesh or mesh)
                        for start, end in zip(occupied, occupied[1:] + occupied[:1])]
            closing = min(circular, key=lambda edge: (-edge[2], edge[1]))
            anchor = closing[1]
            row = tuple(sorted(occupied, key=lambda point: (point - anchor) % mesh))
            internal = tuple(zip(row, row[1:]))
            check(len(internal) + 1 == len(occupied), "row coefficient count", row)
            for unit in occupied:
                coefficients = [int(anchor == unit)]
                coefficients.extend(int(right == unit) - int(left == unit) for left, right in internal)
                for point, node in enumerate(row):
                    check(sum(coefficients[:point + 1]) == int(node == unit),
                          "row identity", mesh, occupied, unit, node)
            for left, right in internal:
                gap = (right - left) % mesh
                check(0 < gap <= closing[2], "closing gap dominates", occupied, closing, left, right)
                for level in shapes:
                    span = mesh >> level
                    for start in range(0, mesh, span):
                        coefficient = tent(right - start, span) - tent(left - start, span)
                        bound = min(Fraction(1), Fraction(2 * gap, span))
                        check(abs(coefficient) <= bound, "row tent coefficient", mesh, row, level, start)
                        if not any(start <= end < start + span for end in (left, right)):
                            check(coefficient == 0, "discarded endpoints", mesh, row, level, start)
                        gap_checks += 1
            rows += 1

    moments = 0
    for mesh in (4, 8, 16):
        for level in range(mesh.bit_length()):
            shapes = [(mesh >> (level - s), mesh >> s) for s in range(level + 1)]
            membership = []
            samples = tuple(product(range(mesh), repeat=2))
            for width, height in shapes:
                boxes = {}
                for bit, (x, y) in enumerate(samples):
                    box = x // width, y // height
                    boxes[box] = boxes.get(box, 0) | (1 << bit)
                membership.append([boxes[x // width, y // height] for x, y in samples])
            for anchor in range(len(samples)):
                for top in range(level + 1):
                    length = top + 1
                    overlaps = [
                        (membership[s][anchor] & membership[t][anchor]).bit_count()
                        for s, t in product(range(length), repeat=2)
                    ]
                    moment = Fraction(sum(overlaps), mesh * mesh)
                    volume = Fraction(1, 1 << level)
                    check(moment == volume * (3 * length - 4 + Fraction(4, 1 << length)),
                          "dyadic second moment", mesh, level, top, anchor, moment)
                    check(moment <= 3 * length * volume, "uniform dyadic moment", mesh, level, top, anchor)
                    moments += 1

    # The tower band tests use a rational straddling example plus the exact monotonicity
    # factor for 2**T/T. No tower value beyond the base is needed for the induction.
    p, q = Fraction(3, 2), Fraction(4)
    a = 1 - 1 / p
    band = 1 / (2 * q * a)
    check(band * (1 << 4) == p * 4 and band * (1 << 16) > p * 16, "band boundary")
    for exponent in range(2, 257):
        check(2 * exponent > exponent + 1, "band monotonicity", exponent)
    print(f"B trace: {rows} rows, {gap_checks} tent coefficients, {moments} exact dyadic moments")


def projection():
    tents = 0
    for mesh in (4, 8, 16):
        for length, start in product(range(2, mesh + 1), range(mesh)):
            rise = length // 2
            fall = length - rise
            values = []
            for point in range(mesh):
                offset = (point - start) % mesh
                height = max(ZERO, min(Fraction(offset, rise), Fraction(length - offset, fall)))
                values.append(height)
                if not 0 < offset < length:
                    check(height == 0, "tent support", mesh, length, start, point, height)
            check(max(values) == 1, "tent peak", mesh, length, start)
            check(length <= 3 * rise <= 2 * length and length <= 3 * fall <= 2 * length,
                  "tent leg balance", length)
            integrals = {}
            for power in (1, 2, 4):
                cells = []
                for left, right in zip(values, values[1:] + values[:1]):
                    cells.append(polynomial_integral(
                        comb(power, j) * left ** (power - j) * (right - left) ** j
                        for j in range(power + 1)
                    ))
                integrals[power] = sum(cells, ZERO) / mesh
                check(integrals[power] == Fraction(length, (power + 1) * mesh),
                      "tent powered integral", mesh, length, start, power, integrals[power])
            expected = [Fraction(1, rise)] * rise + [Fraction(-1, fall)] * fall + [ZERO] * (mesh - length)
            check([values[(start + i + 1) % mesh] - values[(start + i) % mesh] for i in range(mesh)]
                  == expected, "tent forward differences", mesh, length, start)
            tents += 1
    print(f"B projection: {tents} cyclic tents with exact piecewise-polynomial integrals")


def matching():
    enumerated = comparisons = 0
    for labels in range(1, 19):
        for marked in range(labels // 4 + 1):
            counts = [0] * (labels + 1)
            history_count = 0
            for locations in combinations(range(labels), marked):
                # Prefix blocks of length at most the first marked location are empty.
                first = locations[0] if locations else labels
                counts[first] += 1
                history_count += 1
            probabilities = [ZERO] * (labels + 1)
            tail = 0
            for size in range(labels, -1, -1):
                tail += counts[size]
                probabilities[size] = Fraction(tail, history_count)
                expected = Fraction(comb(labels - size, marked), comb(labels, marked))
                check(probabilities[size] == expected, "marked subset avoidance", labels, marked, size)
            for size in range(labels // 2 + 1):
                check(probabilities[size] >= Fraction(1, 1 << size),
                      "single-block avoidance lower bound", labels, marked, size)
                for other in range(labels - size + 1):
                    check(probabilities[size + other] <= probabilities[size] * probabilities[other],
                          "disjoint-block covariance", labels, marked, size, other)
                    comparisons += 1
            enumerated += history_count
    print(f"C/D matching: {enumerated} marked subsets, {comparisons} disjoint-block covariance comparisons")


def reverse_bits(value, width):
    result = 0
    for bit in range(width):
        result = (result << 1) | ((value >> bit) & 1)
    return result


def cut_size(mask, edges):
    return sum((mask >> x ^ mask >> y) & 1 for x, y in edges)


def graph():
    cuts = cases = 0
    random = Random(473)
    for mesh in (2, 4, 8):
        reverse = [reverse_bits(i, mesh.bit_length() - 1) for i in range(mesh)]
        if mesh < 8:
            orders = permutations(range(mesh))
        else:
            orders = [tuple(random.sample(range(mesh), mesh)) for _ in range(24)]
        for order in orders:
            y = tuple(value for i in range(mesh) for value in (2 * reverse[i], 2 * order[i] + 1))
            by_y = sorted(range(2 * mesh), key=y.__getitem__)
            by_x = list(range(2 * mesh))
            edges = [(a, b) for seq in (by_x, by_y) for a, b in zip(seq, seq[1:] + seq[:1])]
            def cycle_edges(vertices):
                return list(zip(vertices, vertices[1:] + vertices[:1]))
            quotient = cycle_edges(list(range(mesh)))
            random_edges = [(by_y[j] // 2, by_y[j + 1] // 2) for j in range(0, 2 * mesh, 2)]
            expected = [(i, order.index(reverse[i])) for i in range(mesh)]
            check(sorted(random_edges) == sorted(expected), "quotient permutation", mesh, order)
            quotient.extend(random_edges)
            for vertices in subsets(by_x):
                if not 0 < len(vertices) <= mesh:
                    continue
                mask = sum(1 << vertex for vertex in vertices)
                occupancies = [((mask >> (2 * i)) & 3).bit_count() for i in range(mesh)]
                split = occupancies.count(1)
                full = sum(1 << i for i, occupancy in enumerate(occupancies) if occupancy == 2)
                original = cut_size(mask, edges)
                contracted = cut_size(full, quotient)
                check(original >= max(split, contracted - 4 * split),
                      "cut transfer", mesh, order, vertices, original, contracted, split)
                cuts += 1
            cases += 1

    # Certify the numerical step in the asymptotic union bound using e < 3.
    # k! >= 2**(k-1) for k >= 1, strictly for k >= 3, giving e < 1 + 2.
    check(64 * 3 < 2 ** 8, "union-bound constant")
    print(f"D graph: {cases} matchings, {cuts} original cuts, exact union-bound constant comparison")


def digital_geometry():
    dyadic_cells = local_sites = circular_arcs = 0
    for bits in range(1, 11):
        mesh = 1 << bits
        fixed = [(4 * i + 1, 4 * reverse_bits(i, bits) + 1) for i in range(mesh)]
        for first_bits in range(bits + 1):
            boxes = {(x >> (bits + 2 - first_bits), y >> (2 + first_bits)) for x, y in fixed}
            check(len(boxes) == mesh, "bit-reversal dyadic occupancy", bits, first_bits, len(boxes))
            dyadic_cells += len(boxes)
        for block_bits in range(2, bits + 1):
            block = 1 << block_bits
            count = block // 4
            first_bits = (block_bits - 2) // 2
            second_bits = block_bits - 2 - first_bits
            first = 1 << first_bits
            second = 1 << second_bits
            for start in range(0, mesh, block):
                offset_x = Fraction(1, 16)
                offset_y = Fraction(4 * reverse_bits(start // block, bits - block_bits) + 1,
                                    4 * (mesh // block))
                points = [(Fraction(x - 4 * start, 4 * block), Fraction(y, mesh))
                          for x, y in fixed[start:start + block] if y < mesh]
                check(len(points) == count, "number of fixed sites in local box", bits, block, start)
                for idx, (x, y) in enumerate(points):
                    paired = reverse_bits(idx, block_bits - 2)
                    check((x, y) == ((idx + offset_x) / count, (paired + offset_y) / count),
                          "local offsets", bits, block, start, idx, x, y)
                    i, j = divmod(idx, second)
                    check(first * x - i == (j + offset_x) / second and
                          second * y - reverse_bits(j, second_bits)
                          == (reverse_bits(i, first_bits) + offset_y) / first,
                          "local sine arguments", bits, block, start, idx)
                    local_sites += 1

    for denominator in range(1, 34):
        for start, size in product(range(denominator), range(1, denominator + 1)):
            left, length = Fraction(start, denominator), Fraction(size, denominator)
            width = Fraction(1)
            while 2 * width >= length:
                width /= 2
            first_cell = (left // width + 1) * width
            check(length / 4 <= width < length / 2 and
                  left < first_cell and first_cell + width < left + length,
                  "open arc dyadic inclusion", left, length, first_cell, width)
            circular_arcs += 1
    cutoff_loss = 4 * Fraction(4, 128)
    check(Fraction(1, 2) - cutoff_loss == Fraction(3, 8), "cutoff L2 mass")
    print(f"D geometry: {dyadic_cells} occupied dyadic cells, {local_sites} local sites, {circular_arcs} open arcs")


def rectangles():
    partitions = 0
    for area in range(2, 257):
        for dispersion in range(1, area // 2 + 1):
            count = isqrt(area // (2 * dispersion))
            check(2 * dispersion * count**2 <= area < 2 * dispersion * (count + 1)**2,
                  "floor square root", area, dispersion, count)
            check(dispersion * count**2 < area < 8 * dispersion * count**2,
                  "strip partition area", area, dispersion, count)
            partitions += 1

    # Exhaust the signs of a 2x2 density and evaluate its rectangle primitive by
    # overlaps with each density cell. The independent strip bound here uses L1.
    strip_checks = 0
    for density in product((-1, 0, 1), repeat=4):
        cells = list(zip(product(range(2), repeat=2), density))
        def primitive(x, y):
            return sum(
                (value * max(0, min(x, Fraction(i + 1, 2)) - Fraction(i, 2))
                 * max(0, min(y, Fraction(j + 1, 2)) - Fraction(j, 2))
                 for (i, j), value in cells),
                ZERO,
            )
        for i, j in product(range(2), repeat=2):
            ax, ay = Fraction(2 * i + 1, 4), Fraction(2 * j + 1, 4)
            strip_x = sum((Fraction(abs(value), 4) for (a, _), value in cells if a == i), ZERO)
            strip_y = sum((Fraction(abs(value), 4) for (_, b), value in cells if b == j), ZERO)
            for x, y in product((ax - Fraction(1, 4), ax, ax + Fraction(1, 4)),
                                (ay - Fraction(1, 4), ay, ay + Fraction(1, 4))):
                check(abs(primitive(x, y) - primitive(ax, ay)) <= strip_x + strip_y,
                      "rectangle strip primitive", density, i, j, x, y)
                strip_checks += 1
    print(f"E rectangles: {partitions} partition ratios, {strip_checks} rational primitive comparisons")


def exponents():
    # Formal affine exponents, represented in the independent basis (1, a, 1/q).
    def add(*terms):
        return tuple(sum(column) for column in zip(*terms))
    one = (1, 0, 0)
    a = (0, 1, 0)
    inv_q = (0, 0, 1)
    inv_p = (1, -1, 0)
    inv_q_dual = (1, 0, -1)
    beta = add(a, inv_q)
    row_count_decay = (1, 1, -1)
    check(add(inv_q_dual, beta) == add(one, a), "R3 exponent")
    check(add(row_count_decay, inv_q) == add(one, a), "short-gap row exponent")
    check(add(inv_p, beta) == add(one, inv_q), "published exponent conversion")
    p, q = Fraction(3, 2), Fraction(4)
    a = 1 - 1 / p
    beta = a + 1 / q
    observed = (beta, beta / (q * (1 + a)), beta - Fraction(1, 2), beta / 2)
    check(observed == (Fraction(7, 12), Fraction(7, 64), Fraction(1, 12), Fraction(7, 24)),
          "representative exponents", observed)
    print("B/D/E/G exponents: exact formal identities and p=3/2, q=4 values 7/12, 7/64, 1/12, 7/24")


if __name__ == "__main__":
    lattice()
    row_trace()
    projection()
    matching()
    graph()
    digital_geometry()
    rectangles()
    exponents()
    print("ALL CHECKS PASSED")
