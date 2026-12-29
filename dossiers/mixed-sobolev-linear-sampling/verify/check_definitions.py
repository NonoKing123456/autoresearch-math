from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, isqrt, prod


def require(condition, claim, *witness):
    if not condition:
        print("FAIL", claim, witness, flush=True)
        raise SystemExit(1)


def lattice():
    allocations = 0
    for denominator in range(1, 11):
        for grain in range(min(4, denominator)):
            for cuts in combinations(range(1, denominator), grain):
                boundaries = (0, *cuts, denominator)
                gaps = [Fraction(v - u, denominator) for u, v in zip(boundaries, boundaries[1:])]
                for mesh in (4, 8):
                    capacities = [int(2 * mesh * gap) for gap in gaps]
                    # Fill by differences of a clipped prefix capacity.
                    cumulative = [min(mesh, sum(capacities[:i])) for i in range(len(gaps) + 1)]
                    require(cumulative[-1] == mesh, "mesh allocation", gaps, mesh)
                    require(
                        all(0 <= Fraction(v-u, mesh) <= 2*gap
                            for u, v, gap in zip(cumulative, cumulative[1:], gaps)),
                        "mesh slopes", gaps, mesh, cumulative,
                    )
                    allocations += 1

    def integral(coefficients):
        return sum((Fraction(c, k + 1) for k, c in enumerate(coefficients)), Fraction(0))

    def multiply(a, b):
        coefficients = [Fraction(0)] * (len(a) + len(b) - 1)
        for (i, x), (j, y) in product(enumerate(a), enumerate(b)):
            coefficients[i + j] += x * y
        return coefficients

    # Solve the two moment conditions in the monomial basis before testing on hats.
    midpoint = Fraction(1, 2)
    variance = Fraction(1, 3) - midpoint**2
    slope = -midpoint / variance
    weight = (1 - slope*midpoint, slope)
    require(weight == (4, -6), "dual weight coefficients", weight)
    channels = tensor_cells = 0
    for mesh in (4, 8):
        hat_channels = {}
        for j in range(mesh):
            pieces = [(int(i == j), int((i+1) % mesh == j) - int(i == j)) for i in range(mesh)]
            mass = sum(map(integral, pieces), Fraction(0))/mesh
            require(mass == Fraction(1, mesh), "hat mean", mesh, j)
            for i, piece in enumerate(pieces):
                derivative = mesh*piece[1]
                require(integral(multiply(piece, weight)) == int(i == j),
                        "dual extraction", mesh, i, j)
                require(derivative == mesh*(int((i+1) % mesh == j) - int(i == j)),
                        "cyclic difference", mesh, i, j)
                hat_channels[i, j] = (mass, derivative)
                channels += 1
        for i, j, a, c in product(range(mesh), repeat=4):
            # Compare the coefficients of 1, b, b^2 with the discrete cell stencil.
            continuous = multiply(hat_channels[i, a], hat_channels[j, c])
            base = int(i == a and j == c)
            right = int((i+1) % mesh == a and j == c)
            top = int(i == a and (j+1) % mesh == c)
            diagonal = int((i+1) % mesh == a and (j+1) % mesh == c)
            mean_differences = (
                int((i+1) % mesh == a) - int(i == a)
                + int((j+1) % mesh == c) - int(j == c)
            )
            discrete = [Fraction(1, mesh**2), mean_differences, mesh**2*(diagonal-right-top+base)]
            require(continuous == discrete, "tensor cell identity", mesh, i, j, a, c)
            tensor_cells += 1
    print(f"PASS A exact lattice identities: {allocations} allocations, {channels} hat-cell pairs, {tensor_cells} tensor cell checks")


def largest_gap_order(indices, mesh):
    successors = indices[1:] + indices[:1]
    gaps = [((end-start) % mesh or mesh, end) for start, end in zip(indices, successors)]
    _, first = max(gaps, key=lambda item: (item[0], -item[1]))
    cut = indices.index(first)
    return indices[cut:] + indices[:cut]


def tent(i, start, width):
    if not start <= i < start + width:
        return Fraction(0)
    return Fraction(2*min(i-start, start+width-i), width)


def row_trace():
    basis_count = tent_count = pair_count = 0
    for mesh in (4, 8):
        for size in range(1, mesh + 1):
            for row in combinations(range(mesh), size):
                order = largest_gap_order(row, mesh)
                closing = (order[0] - order[-1]) % mesh or mesh
                gaps = [(v-u) % mesh for u, v in zip(order, order[1:])]
                require(sum(gaps) + closing == mesh and all(g <= closing for g in gaps),
                        "cyclic row cut", mesh, row, order)
                for node in row:
                    data = [int(x == node) for x in order]
                    # Build the linear combination of indicator tails at all nodes.
                    tails = [data[0]] + [v-u for u, v in zip(data, data[1:])]
                    reconstructed = [sum(tails[:i + 1]) for i in range(size)]
                    require(reconstructed == data, "row anchor and tails", mesh, row, node)
                    basis_count += 1
                if mesh != 8:
                    continue
                for level in range(4):
                    for sy in range(level + 1):
                        wx, wy = 8 >> (level-sy), 8 >> sy
                        for x0, y0 in product(range(0, 8, wx), range(0, 8, wy)):
                            values = [tent(1, x0, wx)*tent(y, y0, wy) for y in order]
                            inside = [x0 <= 1 < x0+wx and y0 <= y < y0+wy for y in order]
                            require(0 <= values[0] <= int(inside[0]), "anchor coefficient", row)
                            for i, gap in enumerate(gaps):
                                difference = abs(values[i + 1] - values[i])
                                eligible = inside[i] or inside[i + 1]
                                require(difference <= (min(Fraction(1), Fraction(2*gap, wy)) if eligible else 0),
                                        "gap coefficient", row, order, wx, wy, x0, y0, i)
                                tent_count += 1

    # Directly count shared grid cells, then compute the moment independently.
    for level in range(4):
        points = tuple(product(range(8), repeat=2))
        dimensions = [(8 >> (level-sy), 8 >> sy) for sy in range(level + 1)]
        for x, y in points:
            boxes = [
                {(u, v) for u, v in points if u//wx == x//wx and v//wy == y//wy}
                for wx, wy in dimensions
            ]
            for (s, first), (t, second) in product(enumerate(boxes), repeat=2):
                require(len(first & second) == 64 >> (level+abs(s-t)),
                        "dyadic box intersection", level, x, y, s, t)
                pair_count += 1
            for count in range(1, len(boxes) + 1):
                multiplicities = Counter(point for box in boxes[:count] for point in box)
                moment = sum(v*v for v in multiplicities.values())
                require(moment <= 3*count*(64 >> level), "trace second moment", level, count, x, y)
    p, q = Fraction(3, 2), Fraction(4)
    a = 1 - 1/p
    coeff = 1/(2*q*a)
    require(coeff*2**4 == p*4 and coeff*2**16 > p*16, "band endpoints", coeff)
    print(f"PASS B row traces and band endpoints: {basis_count} unit data vectors, {tent_count} gap-box coefficients, {pair_count} intersections")


def choose(n, k):
    if 0 <= k <= n:
        return comb(n, k)
    return 0


def matching():
    pairs = 0
    for population in range(1, 25):
        for marked in range(population//4 + 1):
            denominator = comb(population, marked)
            avoid = [Fraction(choose(population-k, marked), denominator)
                     for k in range(population + 1)]
            for k in range(population//2 + 1):
                sequential = prod((Fraction(population-marked-j, population-j)
                                   for j in range(k)), start=Fraction(1))
                require(avoid[k] == sequential and avoid[k] >= Fraction(1, 2**k),
                        "single-block avoidance", population, marked, k)
                for other in range(population//2 + 1):
                    require(avoid[k+other] <= avoid[k]*avoid[other],
                            "negative covariance", population, marked, k, other)
                    pairs += 1

    # Enumerate labeled matchings with repeated coordinates and disjoint blocks.
    m = 7
    labels = (0, 0, 1, 1, 2, 2, 3)
    y_labels = (1, 1, 1, 2, 2, 3, 0)
    hist = Counter()
    permutation_count = 0
    for perm in permutations(range(m)):
        occupied = {x for x, j in zip(labels, perm) if y_labels[j] == 0}
        hist.update(set(range(4)) - occupied)
        permutation_count += 1
    for block in range(4):
        k = labels.count(block)
        require(Fraction(hist[block], permutation_count) == Fraction(m-k, m),
                "labeled permutation with repeated sites", block, hist)
    print(f"PASS C and O7 block probabilities: {pairs} exact covariance comparisons, {permutation_count} labeled permutations")


def reversal(value, width):
    if width == 0:
        return 0
    return int(format(value, f"0{width}b")[::-1], 2)


def cycle(order):
    return list(zip(order, order[1:] + order[:1]))


def crossings(edges, vertices):
    return sum((x in vertices) != (y in vertices) for x, y in edges)


def graph():
    checked = 0
    for m in (2, 4):
        width = m.bit_length()-1
        for pi in permutations(range(m)):
            x_order = list(range(2*m))
            y_coordinates = [c for i in range(m) for c in (2*reversal(i, width), 2*pi[i]+1)]
            y_order = sorted(x_order, key=y_coordinates.__getitem__)
            x_edges, y_edges = cycle(x_order), cycle(y_order)
            projected = [(i//2, j//2) for i, j in y_edges[::2]]
            expected = [(i, pi.index(reversal(i, width))) for i in range(m)]
            require(Counter(projected) == Counter(expected), "quotient edges", m, pi)
            require([(i//2, j//2) for i, j in x_edges[1::2]] == cycle(list(range(m))),
                    "quotient cycle", m, pi)
            quotient = cycle(list(range(m))) + expected
            for cardinality in range(1, m+1):
                for subset in combinations(x_order, cardinality):
                    selected = set(subset)
                    occupancies = Counter(i//2 for i in selected)
                    full = {i for i, count in occupancies.items() if count == 2}
                    split = cardinality - 2*len(full)
                    original_cut = crossings(x_edges+y_edges, selected)
                    require(original_cut >= max(split, crossings(quotient, full)-4*split),
                            "lift of quotient cut", m, pi, subset)
                    checked += 1
    require(64*3 < 2**8, "O6 numerical constant using e < 3")
    print(f"PASS D quotient and cut transfer: 26 permutations, {checked} cuts, O6 constant bound")


def digital_net():
    coordinate_checks = digital_checks = 0
    for r in range(1, 11):
        m = 1 << r
        fixed = tuple((Fraction(4*i+1, 4*m), Fraction(4*reversal(i, r)+1, 4*m))
                      for i in range(m))
        for rx in range(r+1):
            cells = {(int(x*(1 << rx)), int(y*(m >> rx))) for x, y in fixed}
            require(len(cells) == m, "dyadic net occupancy", r, rx)
            digital_checks += len(cells)
        for t in range(2, r+1):
            k = 1 << t
            count = k//4
            s = t-2
            d, f = 1 << (s//2), 1 << ((s+1)//2)
            for begin in range(0, m, k):
                theta_x = Fraction(1, 16)
                theta_y = Fraction(4*reversal(begin//k, r-t)+1, 4*(m//k))
                actual = [(x, y) for x, y in fixed[begin:begin+k] if y < Fraction(1, 4)]
                require(len(actual) == count, "strip site count", r, t, begin)
                for j, (x, y) in enumerate(actual):
                    xx, yy = (m*x-begin)/k, 4*y
                    require((xx, yy) == ((j+theta_x)/count,
                                         (reversal(j, s)+theta_y)/count),
                            "local rescaling", r, t, begin, j, xx, yy)
                    # Compare the exact arguments of the two factors in U and W.
                    i, h = divmod(j, f)
                    wi, wj = reversal(h, (s+1)//2), reversal(i, s//2)
                    require(int(d*xx) == i and int(f*yy) == wi, "local sine support", r, t, j)
                    require((d*xx-i, (wj+theta_y)/d) == ((h+theta_x)/f, f*yy-wi),
                            "local sine arguments", r, t, begin, j)
                    coordinate_checks += 1
    for width in range(2, 13):
        length = 1 << width
        residues = Counter((2*j) % length for j in range(length))
        require(all(residues[i] == residues[i+length//2] for i in range(length//2)),
                "antipodal cancellation of squared-sine mode", length)
    cutoff_area = Fraction(4, 128)
    require(Fraction(1, 2)-4*cutoff_area == Fraction(3, 8), "cutoff L2 bound")
    print(f"PASS D dispersion and local mixed tests: {digital_checks} dyadic cells, {coordinate_checks} exact local site identities, squared L2 lower bound 3/8")


def rectangles_and_exponents():
    partitions = 0
    for volume in range(2, 129):
        for dispersion in range(1, volume//2 + 1):
            divisions = isqrt(volume//(2*dispersion))
            require(dispersion*divisions**2 < volume <= 8*dispersion*divisions**2,
                    "partition area and strip widths", volume, dispersion, divisions)
            partitions += 1
    p, q = Fraction(3, 2), Fraction(4)
    a = 1 - 1/p
    beta = a + 1/q
    quantities = (beta, beta/(q*(1+a)), beta-Fraction(1, 2), beta/2)
    require(quantities == (Fraction(7, 12), Fraction(7, 64), Fraction(1, 12), Fraction(7, 24)),
            "reported exponents", quantities)
    require(1/(q/(q-1)) + beta == 1+a, "trace exponent")
    print(f"PASS E partition geometry: {partitions} integer ratios, exponents 7/12, 7/64, 1/12, 7/24")


def main():
    lattice()
    row_trace()
    matching()
    graph()
    digital_net()
    rectangles_and_exponents()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

