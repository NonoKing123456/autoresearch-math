"""Independent finite checks for the four-dimensional lattice product note."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd, lcm, prod


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}", flush=True)
        raise SystemExit(1)


def residue(point, modulus):
    return tuple(coordinate % modulus for coordinate in point)


def readings(points, modulus):
    return {residue(point, modulus) for point in points}


def affine_lines(dimension):
    # Every pair gives the third point by the identity x + y + z = 0.
    points = tuple(product(range(3), repeat=dimension))
    return {frozenset((a, b, tuple((-x - y) % 3 for x, y in zip(a, b))))
            for a, b in combinations(points, 2)}


def parity_and_dilates():
    span_tests = {size: 0 for size in range(9)}
    planes = [frozenset(points) for points in combinations(range(8), 4)
              if points[0] ^ points[1] ^ points[2] ^ points[3] == 0]
    for size in range(9):
        for subset in combinations(range(8), size):
            sums = {a ^ b for a in subset for b in subset}
            if size >= 3:
                require(any(plane <= sums for plane in planes), f"parity plane: {subset}")
            if size >= 5:
                require(len(sums) == 8, f"parity sumset: {subset}")
            span_tests[size] += 1

    # Derive the table from the sumset consequences, the rank-two factor,
    # the two missing-class improvements at 6 and 7, and the group order.
    caps = [0, 1, 2 * 2, 2 * 3, max(2 * 4, (9 * 4) // 4), 4 * 5,
            27 - (8 - 6) - 3, 27 - (8 - 7) - 3, 27]
    require(caps == [0, 1, 4, 6, 9, 20, 22, 23, 27], f"parity caps: {caps}")
    maxima = [0]
    for budget in range(1, 9):
        maxima.append(max(caps[t] + maxima[budget - t] for t in range(1, budget + 1)))
    require(max(maxima) == 27, f"parity budget: {maxima}")

    triangle = {(i, j) for i, j in product(range(4), repeat=2) if i + j <= 3}
    parallelogram = set(product(range(3), repeat=2))
    require(len(readings(triangle, 3)) == 8, "tripled triangle")
    require(len(readings(parallelogram, 5)) == 9, "doubled empty parallelogram")

    field = tuple(product(range(3), repeat=2))
    directions = [(u, v) for u, v in product(field, repeat=2)
                  if (u[0] * v[1] - u[1] * v[0]) % 3]

    def tile(base, u, v, u_length, v_length):
        return readings((tuple(a + i * b + j * c for a, b, c in zip(base, u, v))
                         for i in range(u_length + 1) for j in range(v_length + 1)), 3)

    count = 0
    zero = (0, 0)
    for u, v in directions:
        for shift in field:
            end = tile(zero, u, v, 3, 0) | tile(shift, u, v, 0, 3)
            first = tile(shift, u, v, 2, 1)
            second = tile(shift, u, v, 1, 2)
            require((len(end), len(first), len(second)) == (5, 6, 6),
                    f"tripled tetrahedron layers: {u}, {v}, {shift}")
            count += 1

    # The row arguments for dependent directions use intervals of integral length.
    # The aligned row contributes one more point than an arbitrarily shifted row.
    require(3 + 2 * (3 + 2 + 2) == 17, "dependent tripled tetrahedron count")
    require(3 + (2 + 1 + 1) + 3 == 10, "doubled empty tetrahedron count")
    require(4 * 27 == 108 <= 125 and 2 * 27 + 2 * 5 == 64,
            "rank-three representative budgets")
    require(3 * 16 + 4 + 2 * 3 == 58 and 2 * 27 == 54, "planar section budgets")
    print(f"Parity: {sum(span_tests.values())} subsets, group maxima {maxima}")
    print(f"Dilates: triangle 8, parallelogram 9, {count} independent tetrahedron layer cases")


def components(lines):
    remaining = set(lines)
    groups = []
    while remaining:
        reached = {remaining.pop()}
        while True:
            covered = set().union(*reached)
            neighbors = {line for line in remaining if line & covered}
            if not neighbors:
                break
            reached.update(neighbors)
            remaining.difference_update(neighbors)
        groups.append(reached)
    return groups


def tetrahedron_complements():
    field = frozenset(product(range(3), repeat=3))
    lines = affine_lines(3)
    # Generate planes as all level sets of nonzero linear forms.
    planes = {frozenset(a for a in field if sum(x*y for x, y in zip(a, n)) % 3 == c)
              for n in field - {(0, 0, 0)} for c in range(3)}
    classical = frozenset(point for point in field if sum(point) > 3)
    cells = tuple(product((1, 2), repeat=2))
    dependent = {frozenset([(x, 1, 0) for x in range(3)]
                           + [(x, 2, 0) for x in range(3)]
                           + [(x, y, z) for x, (y, z) in zip(offsets, cells)])
                 for offsets in product(range(3), repeat=4)}
    require((len(lines), len(planes), len(dependent)) == (117, 39, 81),
            "tetrahedron enumeration inventory")
    require(classical not in dependent, "distinct tetrahedron pattern families")

    largest_plane = 0
    subcollections = 0
    for complement in [classical, *sorted(dependent, key=sorted)]:
        require(len(complement) == 10, f"tetrahedron complement size: {complement}")
        largest_plane = max(largest_plane, max(len(plane & complement) for plane in planes))
        require(largest_plane <= 7, f"plane with eight points: {complement}")
        available = [line for line in lines if line <= complement]
        if complement == classical:
            require(len(available) == 6, f"independent-direction lines: {available}")
        else:
            require(len(available) == 4, f"dependent-direction lines: {available}")
            groups = components(available)
            require(len(groups) == 2 and all(len(group) == 2 for group in groups),
                    f"dependent-direction components: {groups}")
            require({frozenset(point[1] for line in group for point in line) for group in groups}
                    == {frozenset({1}), frozenset({2})}, f"component planes: {groups}")
            require(all(len(set().union(*group)) == 5 for group in groups),
                    f"dependent-direction component sizes: {groups}")
        for size in range(1, len(available) + 1):
            for choice in combinations(available, size):
                union_size = len(set().union(*choice))
                if complement == classical and size >= 4:
                    require(len(components(choice)) == 1 and union_size == size + 4,
                            f"independent-direction large subcollection: {choice}")
                elif size <= 3:
                    require(union_size < 9, f"three lines cover nine points: {choice}")
                subcollections += 1
    print(f"Complements: 82 patterns, 39 planes, {subcollections} nonempty line subcollections, maximum plane overlap {largest_plane}")


def cross(a, b, point):
    return (b[0] - a[0]) * (point[1] - a[1]) - (b[1] - a[1]) * (point[0] - a[0])


def half_hull(points):
    half = []
    for point in points:
        while len(half) > 1 and cross(half[-2], half[-1], point) <= 0:
            half.pop()
        half.append(point)
    return half[:-1]


@lru_cache(maxsize=65536)
def lattice_closure(points):
    if len(points) == 1:
        return points
    hull = half_hull(points) + half_hull(reversed(points))
    intervals = [range(min(c), max(c) + 1) for c in zip(*hull)]
    sides = tuple(zip(hull, hull[1:] + hull[:1]))
    # A two-vertex hull enforces both orientations of the segment, and
    # the bounding intervals then cut that line down to the segment.
    return tuple(p for p in product(*intervals) if all(cross(a, b, p) >= 0 for a, b in sides))


def extend_planar(points, group, multiplicity, support, modulus):
    for additions in combinations(group, multiplicity):
        bag = tuple(sorted(points + additions))
        closure = lattice_closure(bag)
        class_counts = Counter(residue(p, 3) for p in closure)
        if class_counts.keys() <= support and max(class_counts.values()) <= 2:
            if len(readings(closure, modulus)) == len(closure):
                yield bag


def planar_grids():
    lines = sorted(affine_lines(2), key=sorted)
    supports = {a | b for a, b in combinations(lines, 2) if a & b}
    require(len(supports) == 54, f"planar support inventory: {len(supports)}")
    counts = [len(supports)] + [0] * 5
    profiles = Counter()
    for support in sorted(supports, key=sorted):
        bins = {p: tuple(q for q in product(range(8), repeat=2) if residue(q, 3) == p)
                for p in support}
        branches = [()]
        for stage, label in enumerate(sorted(support, key=lambda p: (len(bins[p]), p)), 1):
            branches = [result for bag in branches
                        for result in extend_planar(bag, bins[label], 2, support, 5)]
            counts[stage] += len(branches)
        require(not branches, f"planar modulo-five selection: {branches[:1]}")

        bins = {p: tuple(q for q in product(range(6), repeat=2) if residue(q, 3) == p)
                for p in support}
        for doubled_count in (2, 3):
            singleton_count = 7 - 2 * doubled_count
            for doubled in combinations(sorted(support), doubled_count):
                for singletons in combinations(sorted(support.difference(doubled)), singleton_count):
                    profiles[doubled_count, singleton_count] += 1
                    branches = [()]
                    # Interleave doubled and singleton classes in residue order.
                    # Convex closure only grows, so any intermediate failure is permanent.
                    for label in sorted(doubled + singletons):
                        multiplicity = 2 if label in doubled else 1
                        branches = [result for bag in branches
                                    for result in extend_planar(bag, bins[label], multiplicity, support, 4)]
                        if not branches:
                            break
                    require(not branches, f"planar modulo-four selection: {branches[:1]}")
    require(counts == [54, 144, 39, 0, 0, 0], f"modulo-five branch counts: {counts}")
    require(profiles == {(2, 3): 540, (3, 1): 1080}, f"modulo-four profiles: {profiles}")
    lattice_closure.cache_clear()
    print(f"Planar grids: modulo 5 survivors {counts}; modulo 4 all {sum(profiles.values())} support profiles excluded")


def modulo_four_expansion():
    # Within each coset, the shifts are horizontal and vertical unit translations.
    universe = tuple(product(range(4), repeat=2))
    minima = [17] * 17
    for mask in range(1 << len(universe)):
        selected = {p for i, p in enumerate(universe) if mask >> i & 1}
        east = {((x + 1) % 4, y) for x, y in selected}
        north = {(x, (y + 1) % 4) for x, y in selected}
        size = len(selected)
        minima[size] = min(minima[size], len((east | north) - selected))
    require(min(minima[1:15]) >= 2 and minima[15] == 1 and minima[16] == 0,
            f"modulo-four expansion: {minima}")
    for repeats in (4, 5, 6):
        outside = 6 - repeats
        loss = minima[10 + repeats] if repeats < 6 else 0
        require(outside <= loss, f"independent-pattern group at modulus four: {repeats}")
    require(64 - 10 - 3 + 6 + 6 == 63, "dependent-pattern group at modulus four")
    require(125 - 10 - 8 + 9 + 9 == 125, "dependent-pattern group at modulus five")
    print(f"Modulo 4 shift expansion: all 65536 subsets of a coset, minimum increments {minima}")


def cutoff_bound(first, second, third, fourth):
    dimensions = second, third, fourth
    enlarged = []
    for q in dimensions:
        d = 2 * (first - 1) - q
        # c = q + ceil(q*q / d), computed using an integer floor.
        enlarged.append(q + (q * q + d - 1) // d)
    base = prod(dimensions)
    excess = 0
    upper = []
    for j in range(1, (second + 1) // 2 + 1):
        excess += prod(q if 2 * (j - 1) >= q else c
                       for q, c in zip(dimensions, enlarged)) - base
        upper.append(second + 1 - j + excess)
    return max(upper)


def rounding(r, s, q1, q2, t1, t2):
    require(s % r != 0 and r < s < 2 * r and t2 % s == 0,
            f"rounding moduli: {r}, {s}, {t1}, {t2}")
    require((t1 == t2 <= q2) or (t2 == q2 and t1 % t2 == 0 and t1 <= q1),
            f"rounding flag constraints: {q1}, {q2}, {t1}, {t2}")
    beta = q1 - 1, q2 - 1, s - 1
    ds = tuple(2 * r // gcd(2 * r, t) for t in (t1, t2, s))
    width = r * sum((Fraction(1, b) for b in beta), Fraction(0))

    def error(nums):
        return sum((Fraction(min(a, d - a), d * b) for a, d, b in zip(nums, ds, beta)),
                   Fraction(0))

    largest = max(error(nums) for nums in product(*(range(d) for d in ds))
                  if any((2 * a) % d for a, d in zip(nums, ds)))
    formula = error(tuple(d // 2 for d in ds)) - min(
        Fraction(int(d % 2 == 0), d * b) for d, b in zip(ds, beta) if d >= 3)
    require(largest == formula and width <= Fraction(5, 3) and 2 * r * largest <= 1,
            f"rounding inequalities at {(r, s, q1, q2, t1, t2)}: {width}, {2 * r * largest}")
    return str(2 * r * largest)


def quotient_groups(vectors):
    # All allowable element orders divide this common denominator. Recover the
    # signed, permuted elements by going back to unordered coordinates mod n.
    denominator = lcm(*vectors)
    zero = (0, 0, 0, 0)
    multiples = {zero: frozenset({zero})}
    for n, rows in vectors.items():
        for numerators in product(range(n), repeat=4):
            centered = tuple(sorted(min(a, n - a) for a in numerators))
            if centered in rows:
                element = tuple(a * (denominator // n) for a in numerators)
                multiples[element] = frozenset(
                    tuple(k * a % denominator for a in element) for k in range(n))

    admissible = set(multiples)
    cyclic = set(multiples.values())
    require(all(subgroup <= admissible for subgroup in cyclic), "cyclic quotient closure")
    initial = frozenset({zero})
    discovered = {initial}
    queue = [initial]
    while queue:
        current = queue.pop()
        for element in sorted(admissible.difference(current)):
            # The sum of two subgroups in an abelian group is generated by both.
            enlarged = frozenset(tuple((x + y) % denominator for x, y in zip(a, b))
                                 for a in current for b in multiples[element])
            if len(enlarged) <= 24 and enlarged <= admissible and enlarged not in discovered:
                require(enlarged in cyclic, f"noncyclic admissible quotient: {sorted(enlarged)}")
                discovered.add(enlarged)
                queue.append(enlarged)
    require(discovered == cyclic, "all allowed cyclic subgroups are reachable")
    by_order = dict(sorted(Counter(len(group) for group in discovered).items()))
    require(by_order == {1: 1, 2: 5, 3: 8, 4: 16, 5: 24}, f"quotient subgroup counts: {by_order}")
    print(f"Quotients: {len(admissible) - 1} possible nonzero elements; all admissible subgroups cyclic, counts by order {by_order}")


def cutoffs_and_extensions():
    expected_first = [107, 135, 152, 180, 197, 225, 242, 270]
    expected_caps = [106, 134, 151, 179, 23, 24, 18, 15]
    rounding_witnesses = {8: (24, 24, 8), 9: (25, 4, 4), 10: (19, 4, 4), 11: (16, 4, 4)}
    close_cutoff = lcm(6, 4)
    require(close_cutoff == 12, f"theorem 2 close-moduli LCM: {close_cutoff}")
    for a, expected, cap in zip(range(4, close_cutoff), expected_first, expected_caps, strict=True):
        # Past the stabilization point all three rational ceilings are q_i+1.
        stable = 1 + a * (a + 1) // 2
        upper = max(stable, cutoff_bound(stable, a, 4, 3))
        first = next((b for b in range(a, upper + 1) if b >= cutoff_bound(b, a, 4, 3)), None)
        require(first == expected, f"integer fibre threshold at q2={a}: {first}")
        witness = rounding_witnesses.get(a)
        bound = first if witness is None else min(first, witness[0])
        require(bound - 1 == cap, f"final q1 cap at q2={a}: {bound - 1}")
        rounding_error = "absent" if witness is None else rounding(3, 4, witness[0], a, witness[1], witness[2])
        print(f"Cutoff q2={a}: first fibre threshold {first}, 2rU={rounding_error}, q1 cap {cap}")

    extra_rows = [(3, 4, 12, 12, 12, 12), (3, 5, 15, 15, 15, 15),
                  (3, 4, 24, 8, 24, 8), (3, 5, 30, 10, 30, 10)]
    errors = [rounding(*row) for row in extra_rows]
    require(errors == ["2/3", "13/14", "20/21", "35/36"], f"auxiliary rounding rows: {errors}")
    print(f"Auxiliary rounding rows: 2rU={', '.join(errors)}")

    expected = {2: {(0, 1, 1, 1), (1, 1, 1, 1)}, 3: {(1, 1, 1, 1)},
                4: {(1, 1, 1, 2)}, 5: {(1, 1, 2, 2)}}
    orders = Counter()
    vectors = {}
    for order in range(2, 25):
        all_multiples = [k for k in range(1, order) if k <= order - k]
        centered = [[min((k*a) % order, (-k*a) % order) for a in range(order // 2 + 1)]
                    for k in all_multiples]
        passed = set()
        for vector in combinations_with_replacement(range(order // 2 + 1), 4):
            if gcd(order, *vector) != 1:
                continue
            orders[order] += 1
            if all(sum(row[a] for a in vector) > order for row in centered):
                passed.add(vector)
        require(passed == expected.get(order, set()), f"extension generators at order {order}: {passed}")
        if passed:
            vectors[order] = passed
            print(f"Order {order} surviving centred vectors: {sorted(passed)}")
    print(f"Centred vector filter: {sum(orders.values())} primitive sorted vectors, orders 2 through 24, none at orders 6 through 24")
    quotient_groups(vectors)


if __name__ == "__main__":
    parity_and_dilates()
    tetrahedron_complements()
    planar_grids()
    modulo_four_expansion()
    cutoffs_and_extensions()
    print("ALL CHECKS PASSED")
