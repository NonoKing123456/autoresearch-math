"""Independent exact checks from the named Markdown definitions."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import ceil, gcd, lcm, prod


def require(condition, context):
    if not condition:
        print("FAILED:", context, flush=True)
        raise SystemExit(1)


def residue(point, modulus):
    return tuple(x % modulus for x in point)


def centered_abs(value, modulus):
    return abs((value + modulus // 2) % modulus - modulus // 2)


def rounding_width(r, s, b, a, t1, t2):
    periods = (t1, t2, s)
    scaled_modulus = 2 * r
    weights = tuple(Fraction(1, q - 1) for q in (b, a, s))
    grids = [range(0, scaled_modulus, gcd(t, scaled_modulus)) for t in periods]
    error = max(
        sum((centered_abs(x, scaled_modulus) * w for x, w in zip(point, weights)),
            Fraction(0))
        for point in product(*grids)
        if any(2 * x % scaled_modulus for x in point)
    )
    denominators = tuple(scaled_modulus // gcd(t, scaled_modulus) for t in periods)
    r_w = r * sum(weights, Fraction(0))
    formula = max(
        sum((Fraction(scaled_modulus, d) * (d // 2 - (i == j and d % 2 == 0)) * w
             for i, (d, w) in enumerate(zip(denominators, weights))), Fraction(0))
        for j, d in enumerate(denominators) if d >= 3
    )
    admissible = t2 % s == 0 and (
        t1 == t2 <= a or (t2 == a and t1 % t2 == 0 and t1 <= b)
    )
    require(admissible and error == formula and r_w <= Fraction(5, 3) and error <= 1,
            (r, s, b, a, periods, error, formula, r_w))
    return r_w, error


def cutoff(b, a, s, r):
    horizontal = (a, s, r)
    projected = tuple(ceil(Fraction(2 * (b - 1) * q, 2 * (b - 1) - q))
                      for q in horizontal)
    n = prod(horizontal)
    return max(
        a + 1 - j + sum(
            prod(c if 2 * (k - 1) < q else q for q, c in zip(horizontal, projected)) - n
            for k in range(1, j + 1)
        )
        for j in range(1, (a + 1) // 2 + 1)
    )


def cutoff_checks():
    r, s = 3, 4
    rows = {
        4: (107, None), 5: (135, None), 6: (152, None), 7: (180, None),
        8: (197, (24, 24, 8)), 9: (225, (25, 4, 4)),
        10: (242, (19, 4, 4)), 11: (270, (16, 4, 4)),
    }
    caps = []
    thresholds = []
    require(tuple(rows) == tuple(range(s, lcm(2 * r, s))), "cutoff row coverage")
    for a, (expected, witness) in rows.items():
        plateau = 1 + a * (a + 1) // 2
        search_end = max(plateau, cutoff(plateau, a, s, r))
        values = [cutoff(b, a, s, r) for b in range(a, search_end + 1)]
        require(all(x >= y for x, y in zip(values, values[1:])), ("cutoff monotonicity", a))
        first = next(b for b, value in enumerate(values, a) if b >= value)
        require(first == expected, ("first cutoff", a, expected, first))
        thresholds.append(first)
        if witness:
            b, t1, t2 = witness
            rounding_width(r, s, b, a, t1, t2)
            first = min(first, b)
        caps.append(first - 1)
    count = sum(cap - a + 1 for a, cap in zip(rows, caps))
    require(count == 598 and tuple(caps) == (106, 134, 151, 179, 23, 24, 18, 15),
            (caps, count))
    rounding_rows = ((4, 12, 12, 12, 12), (5, 15, 15, 15, 15),
                     (4, 24, 8, 24, 8), (5, 30, 10, 30, 10))
    rounding = [rounding_width(3, *row)[1] for row in rounding_rows]
    require(rounding == [Fraction(2, 3), Fraction(13, 14), Fraction(20, 21),
                         Fraction(35, 36)], ("supplementary rounding rows", rounding))
    alpha = (Fraction(0), Fraction(1, 4), Fraction(1, 2))
    distances = [
        min(sum((abs(j * x - Fraction(k, 2)) for x, k in zip(alpha, point)),
                Fraction(0))
            for point in product(range(-2, 5), repeat=3)
            if len({k % 2 for k in point}) == 1)
        for j in (1, 2, 3)
    ]
    require(distances == [Fraction(3, 4), Fraction(1, 2), Fraction(3, 4)],
            ("index-two example distances", distances))
    print(f"CUTOFFS first={thresholds} caps={caps} pairs={count}")
    print("ROUNDING 4 cutoff witnesses and 4 supplementary rows passed"
          f" | index-two distances={','.join(map(str, distances))}")


def cyclic_subgroup(generator, modulus):
    return frozenset(residue(tuple(k * x for x in generator), modulus)
                     for k in range(modulus))


def lattice_checks():
    observed = {}
    for modulus in range(2, 25):
        for vector in combinations_with_replacement(range(modulus // 2 + 1), 4):
            if gcd(modulus, *vector) != 1:
                continue
            subgroup = cyclic_subgroup(vector, modulus)
            if all(sum(centered_abs(x, modulus) for x in point) > modulus
                   for point in subgroup if any(point)):
                observed.setdefault(modulus, set()).add(vector)
    expected = {
        2: {(0, 1, 1, 1), (1, 1, 1, 1)}, 3: {(1, 1, 1, 1)},
        4: {(1, 1, 1, 2)}, 5: {(1, 1, 2, 2)},
    }
    require(observed == expected, ("normalized generators", observed))
    representatives = {
        2: [(1, 1, 1, 0), (0, 1, 1, 1), (1, 1, 1, 1)],
        3: [(1, 1, 1, 1)], 4: [(1, 1, 2, 1), (1, 1, 1, 2)],
        5: [(1, 1, 2, 2)],
    }

    def orbit(generator, modulus):
        return {
            cyclic_subgroup(tuple(x * s for x, s in zip(xyz + (generator[3],), signs)),
                            modulus)
            for xyz in permutations(generator[:3])
            for signs in product((-1, 1), repeat=4)
        }

    orbit_counts = [1]
    for modulus, vectors in observed.items():
        groups = {
            cyclic_subgroup(tuple(x * s for x, s in zip(permutation, signs)), modulus)
            for vector in vectors for permutation in permutations(vector)
            for signs in product((-1, 1), repeat=4)
        }
        orbits = [orbit(generator, modulus) for generator in representatives[modulus]]
        require(set().union(*orbits) == groups and sum(map(len, orbits)) == len(groups),
                ("first-tuple orbit partition", modulus))
        orbit_counts.append(len(orbits))
    print(f"LATTICES orders 2..24 checked | first-tuple orbits by index={orbit_counts}")


def affine_lines(points):
    modulus = 3
    return {
        frozenset((x, y, tuple((2 * b - a) % modulus for a, b in zip(x, y))))
        for x, y in combinations(points, 2)
    }


def subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        yield from combinations(items, size)


def line_components(lines):
    remaining = set(lines)
    sizes = []
    while remaining:
        component = {remaining.pop()}
        frontier = list(component)
        while frontier:
            line = frontier.pop()
            hit = {other for other in remaining if line & other}
            component.update(hit)
            remaining.difference_update(hit)
            frontier.extend(hit)
        sizes.append((len(component), len(set().union(*component))))
    return sorted(sizes)


def pattern_checks():
    field = tuple(product(range(3), repeat=3))
    lines = affine_lines(field)
    planes = {
        frozenset(v for v in field if sum(a * x for a, x in zip(normal, v)) % 3 == c)
        for normal in field if any(normal) for c in range(3)
    }
    require(len(lines) == 117 and len(planes) == 39, ("affine incidence", len(lines), len(planes)))
    standard = {v for v in field if sum(v) <= 3}
    slots = tuple(product((1, 2), repeat=2))
    additional = [
        {v for v in field if v[1] == 0 or v[2] != 0 and v[0] != omitted[(v[1], v[2])]}
        for eta in product(range(3), repeat=4)
        for omitted in [dict(zip(slots, eta))]
    ]
    require(len(set(map(frozenset, [standard, *additional]))) == 82, "distinct patterns")
    for idx, pattern in enumerate([standard, *additional]):
        complement = set(field) - pattern
        require(len(pattern) == 17 and all(len(p & complement) <= 7 for p in planes),
                ("tetrahedron plane intersection", idx))
        inside = [line for line in lines if line <= complement]
        if idx == 0:
            require(len(inside) == 6, ("standard lines", len(inside)))
            for selection in subsets(inside):
                covered = len(set().union(*selection))
                if len(selection) >= 4:
                    require(line_components(selection) == [(len(selection), len(selection) + 4)],
                            ("standard connected line budget", selection))
                else:
                    require(covered < 9, ("standard small line budget", selection, covered))
        else:
            require(line_components(inside) == [(2, 5), (2, 5)],
                    ("dependent components", idx))
            require(all(len({p[1] for p in line}) == 1 for line in inside)
                    and {next(iter(line))[1] for line in inside} == {1, 2},
                    ("dependent component rows", idx))
            for selection in subsets(inside):
                require(len(set().union(*selection)) < 9 or len(selection) == 4,
                        ("dependent nine-point coverage", idx, selection))
    for first, second in combinations(planes, 2):
        require(len(first & second) in (0, 3), ("plane intersection", first, second))
    print("PATTERNS 82 complements | 39 planes and 117 lines | all line subcollections passed")


def parity_and_budget_checks():
    data = tuple(range(8))
    planes = {frozenset(s) for s in combinations(data, 4)
              if s[0] ^ s[1] ^ s[2] ^ s[3] == 0}
    for points in subsets(data):
        sumset = {x ^ y for x in points for y in points}
        require(len(points) < 3 or any(p <= sumset for p in planes), ("parity plane", points))
        require(len(points) < 5 or len(sumset) == 8, ("parity full sumset", points))
    caps = (0, 1, 4, 6, 9, 20, 22, 23, 27)

    def partitions(cap, least=1):
        yield ()
        for n in range(least, cap + 1):
            for tail in partitions(cap - n, n):
                yield (n, *tail)

    distributions = list(partitions(8))
    maximum = max(sum(caps[n] for n in distribution) for distribution in distributions)
    require(maximum == 27, ("parity group budget", maximum))
    triangle = {(x % 3, y % 3) for x in range(4) for y in range(4 - x)}
    parallelogram = {(x % 5, y % 5) for x, y in product(range(3), repeat=2)}
    require(len(triangle) == 8 and len(parallelogram) == 9, "planar dilate class counts")

    field = tuple(product(range(3), repeat=2))
    origin = (0, 0)
    directions = [v for v in field if v != origin]
    for u in directions:
        multiples = {residue(tuple(k * x for x in u), 3) for k in range(3)}
        for w in directions:
            if w in multiples:
                continue
            for offset in field:
                layers = [(0, 3), (1, 2), (2, 1), (3, 0)]
                attained = {
                    (*residue(tuple(a * ui + b * wi + h * oi
                                    for ui, wi, oi in zip(u, w, offset)), 3), h % 3)
                    for h, low in layers for a in range(low + 1) for b in range(h + 1)
                }
                require(len(attained) == 17, ("independent tetrahedron grid", u, w, offset))

    # Each coset of the two independent shifts is a 4-by-4 torus.
    # Growth is additive over cosets, so these local tests suffice globally.
    for mask in range(1 << 16):
        points = {i for i in range(16) if mask & (1 << i)}
        union = points | {4 * (i // 4) + (i + 1) % 4 for i in points} | {
            (i + 4) % 16 for i in points
        }
        growth = len(union) - len(points)
        require((growth != 0 or len(points) in (0, 16))
                and (growth != 1 or len(points) == 15),
                ("strict two-set torus expansion", mask, growth))
    require(4 * 27 <= 125 and 2 * 27 + 2 * 5 == 64 and 3 * 16 + 4 + 2 * 3 == 58,
            "representative budgets")
    for r, s, limit, excess in ((3, 5, 125, 8), (3, 4, 64, 3)):
        for missing in range(1, 11):
            for doubled in range(min(excess, missing) + 1):
                require(limit - missing - excess + missing + doubled <= s**3,
                        ("missing-class budget", r, s, missing, doubled))
    for doubled in (4, 5, 6):
        b = 10 + doubled
        strict = 62 if b <= 14 else 63 if b == 15 else 64
        require(strict + 6 - doubled <= 64, ("standard pattern mod-four budget", doubled))
    require(125 - 10 - 8 + 2 * 9 == 125 and 64 - 10 - 3 + 2 * 6 <= 64,
            "two-component budgets")
    print(f"RESIDUES 256 parity subsets | {len(distributions)} partitions up to 8 | maximum={maximum}")
    print("BUDGETS tetrahedron, planar dilates, 65536 torus subsets and joint counts passed")


def cross(origin, first, second):
    return ((first[0] - origin[0]) * (second[1] - origin[1])
            - (first[1] - origin[1]) * (second[0] - origin[0]))


@lru_cache(maxsize=12000)
def grid_closure(selection):
    points = sorted(selection)
    if len(points) <= 1:
        return tuple(points)

    def boundary(ordered):
        chain = []
        for p in ordered:
            while len(chain) >= 2 and cross(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
        return chain

    polygon = boundary(points)[:-1] + boundary(reversed(points))[:-1]
    if len(polygon) == 2:
        first, second = polygon
        delta = tuple(y - x for x, y in zip(first, second))
        steps = gcd(*delta)
        return tuple(tuple(x + i * (d // steps) for x, d in zip(first, delta))
                     for i in range(steps + 1))

    edges = list(zip(polygon, polygon[1:] + polygon[:1]))
    bounds = [range(min(coords), max(coords) + 1) for coords in zip(*polygon)]
    return tuple(p for p in product(*bounds) if all(cross(a, b, p) >= 0 for a, b in edges))


def grid_checks():
    field = tuple(product(range(3), repeat=2))
    lines = affine_lines(field)
    patterns = {a | b for a, b in combinations(lines, 2) if a & b}
    require(len(patterns) == 54 and all(len(p) == 5 for p in patterns), "two-line supports")

    def search(side, modulus, plans):
        grid = tuple(product(range(side), repeat=2))
        classes = {p: tuple(v for v in grid if residue(v, 3) == p) for p in field}
        choose = {(p, k): tuple(combinations(classes[p], k)) for p in field for k in (1, 2)}
        counts = [0] * 6

        def grow(selection, plan, depth, allowed):
            counts[depth] += 1
            if depth == len(plan):
                require(False, ("forbidden grid selection", side, modulus, plan, sorted(selection)))
            for extension in choose[plan[depth]]:
                selected = selection.union(extension)
                closure = grid_closure(selected)
                attained = set()
                hits = {}
                for p in closure:
                    mod3 = residue(p, 3)
                    mod_upper = residue(p, modulus)
                    hits[mod3] = hits.get(mod3, 0) + 1
                    if mod3 not in allowed or hits[mod3] > 2 or mod_upper in attained:
                        break
                    attained.add(mod_upper)
                else:
                    grow(selected, plan, depth + 1, allowed)

        num_plans = 0
        for pattern, plan in plans(choose):
            grow(frozenset(), plan, 0, pattern)
            num_plans += 1
        return num_plans, counts

    def double_every_class(choose):
        for pattern in patterns:
            keys = [(p, 2) for p in pattern]
            yield pattern, sorted(keys, key=lambda key: (len(choose[key]), key[0]))

    def choose_seven(_choose):
        for pattern in patterns:
            for doubles, singles in ((2, 3), (3, 1)):
                for doubled in combinations(sorted(pattern), doubles):
                    for single in combinations(sorted(pattern.difference(doubled)), singles):
                        yield pattern, [(p, 2) for p in doubled] + [(p, 1) for p in single]

    size5, depth5 = search(8, 5, double_every_class)
    size4, depth4 = search(6, 4, choose_seven)
    require(size5 == 54 and depth5 == [54, 144, 39, 0, 0, 0],
            ("mod-five grid node census", size5, depth5))
    require(size4 == 1620 and sum(depth4) == 4500, ("mod-four grid node census", size4, depth4))
    require(depth4[4:] == [0, 0], ("mod-four full-depth census", depth4))
    print(f"GRIDS mod 5 | {size5} plans, admitted nodes by depth={depth5}")
    print(f"GRIDS mod 4 | {size4} plans, {sum(depth4)} admitted nodes, by depth={depth4}")


def residue_mask(points):
    return sum(1 << (3 * x + y) for x, y in set(points))


def footprint_tables():
    field = tuple(product(range(3), repeat=2))
    all_lines = [residue_mask(line) for line in affine_lines(field)]
    line_max = [0] * 10
    for subset in range(1 << 9):
        count = sum(subset & line == line for line in all_lines)
        size = subset.bit_count()
        line_max[size] = max(line_max[size], count)
    require(line_max == [0, 0, 0, 1, 1, 2, 3, 5, 8, 12], ("full planar lines", line_max))
    level_cap = [min((16 * k) // 9, k + line_max[k]) if k < 8 else (16 * k) // 9
                 for k in range(10)]
    require(level_cap == [0, 1, 2, 4, 5, 7, 9, 12, 14, 16], ("level caps", level_cap))
    expected = {
        (2, 1): (0, 1, 2, 6, 7, 8, 9, 9, 9, 9),
        (3, 1): (0, 1, 1, 8, 8, 8, 9, 9, 9, 9),
        (3, 2): (1, 8, 8, 9, 9, 9, 9, 9, 9, 9),
        (4, 1): (0, 1, 2, 9, 9, 9, 9, 9, 9, 9),
        (4, 2): (0, 1, 2, 6, 7, 8, 9, 9, 9, 9),
        (4, 3): (9, 9, 9, 9, 9, 9, 9, 9, 9, 9),
    }
    tables = {}
    for (n, j), table in expected.items():
        compatible = {p: set() for p in field}
        for x, y in product(range(3 * n), repeat=2):
            left = ceil(Fraction(j * x, n))
            bottom = ceil(Fraction(j * y, n))
            diagonal = (j * (x + y) + 3 * (n - j)) // n
            mask = residue_mask(
                (u % 3, v % 3)
                for u in range(left, diagonal - bottom + 1)
                for v in range(bottom, diagonal - u + 1)
            )
            compatible[(x % 3, y % 3)].add(mask)
        maxima = [0] * 10
        for subset in range(1 << 9):
            k = subset.bit_count()
            fitting = sum(any(mask & subset == mask for mask in options)
                          for options in compatible.values())
            maxima[k] = max(maxima[k], fitting)
        require(tuple(maxima) == table, ("footprint table", n, j, maxima, table))
        tables[n, j] = maxima
    print("FOOTPRINTS 6 tables and 12 affine lines tested over all 512 subsets")
    return tables, level_cap


def repeats(levels, triangle, start):
    end = start + 3
    low, high = levels[start], levels[end]
    lower_bound = max(0, low + high - 9)
    upper_bound = min(low, high, levels[start + 1] * levels[start + 2])
    if triangle in (start, end):
        upper_bound = min(upper_bound, levels[triangle] - 1)
    if triangle in (start + 1, start + 2) and levels[start + end - triangle] < 5:
        upper_bound = min(upper_bound, 8)
    return range(lower_bound, upper_bound + 1)


def profile_checks():
    tables, level_cap = footprint_tables()

    def fits_footprints(levels, triangle):
        for end, count in enumerate(levels):
            distance = abs(end - triangle)
            step = 1 if end > triangle else -1
            for j in range(1, distance):
                middle = levels[triangle + step * j]
                if count > tables[distance, j][middle]:
                    return False
        return True

    def check_length(length):
        by_triangle = [0] * length
        permitted = [{}, {}]
        for levels in product(range(10), repeat=length):
            if max(levels) < 8:
                continue
            if length == 4:
                bound = sum(16 * k // 9 for k in levels)
            else:
                bound = min(16, level_cap[levels[0]] + level_cap[levels[4]])
                bound += sum(level_cap[k] for k in levels[1:4])
            for triangle, count in enumerate(levels):
                if count < 8:
                    continue
                if length == 5 and not fits_footprints(levels, triangle):
                    continue
                for overlap in product(*(repeats(levels, triangle, start)
                                         for start in range(length - 3))):
                    usage = tuple(sum(levels[i::3]) - (overlap[i] if i < len(overlap) else 0)
                                  for i in range(3))
                    score = bound + 2 * (27 - sum(usage))
                    by_triangle[triangle] = max(by_triangle[triangle], score)
                    for own_plane, table in enumerate(permitted):
                        for orientation in (-1, 1):
                            aligned = tuple(usage[(triangle + orientation * (i - own_plane)) % 3]
                                            for i in range(3))
                            if aligned[1 - own_plane] <= 1:
                                table[aligned] = max(table.get(aligned, 0), bound)
        first, second = permitted
        joint = max(
            value1 + value2 + 2 * (27 - sum(vec1) - sum(vec2))
            for vec1, value1 in first.items() for vec2, value2 in second.items()
            if all(a + b <= 9 for a, b in zip(vec1, vec2))
        )
        return by_triangle, (len(first), len(second)), joint

    four, four_usage, four_joint = check_length(4)
    five, five_usage, five_joint = check_length(5)
    require(max(four) == 64 and four_usage == (40, 40) and four_joint == 61,
            ("four-level theorem", four, four_usage, four_joint))
    require(five == [63, 64, 64, 64, 63] and five_usage == (40, 40) and five_joint == 62,
            ("five-level theorem", five, five_usage, five_joint))
    print(f"PROFILES 4 levels | single maxima={four}, usage counts={four_usage}, joint={four_joint}")
    print(f"PROFILES 5 levels | single maxima={five}, usage counts={five_usage}, joint={five_joint}")




def simplex_contains_difference(vertices, target):
    """Solve the signed barycentric system by exact row reduction."""
    rows = [[Fraction(x) for x in coordinates] + [Fraction(value)]
            for coordinates, value in zip(zip(*vertices), target)]
    rows.append([Fraction(1)] * len(vertices) + [Fraction(0)])
    for j in range(len(vertices)):
        pivot = next((i for i in range(j, len(rows)) if rows[i][j]), None)
        if pivot is None:
            return False
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rows[j] = [x / rows[j][j] for x in rows[j]]
        for i, row in enumerate(rows):
            if i != j and row[j]:
                rows[i] = [x - row[j] * y for x, y in zip(row, rows[j])]
    if any(row[-1] for row in rows[len(vertices):]):
        return False
    return sum((max(Fraction(0), row[-1]) for row in rows[:len(vertices)]),
               Fraction(0)) <= 1


def hypergraph_checks():
    """Independent general support argument and finite regression checks.

    For any finite A, the difference hull is the image of coefficient
    vectors with sum zero and positive mass at most one. Split into
    positive and negative parts and add identical padding mass to get
    the two convex combinations. At the furthest point on a nonzero
    ray, choose a representing coefficient vector with smallest support.
    Its positive mass is one, since otherwise scaling extends the ray.
    An affine dependence on the support would preserve the affine
    equations. In a small sign-preserving perturbation, positive mass
    changes linearly. A nonzero slope lowers the mass in one direction,
    allowing a longer ray. A zero slope allows perturbing until a
    coefficient vanishes. Both contradict the choice of representative.
    The support is therefore affinely independent and has at most
    dimension + 1 points. Scaling its coefficients back to the original
    witness preserves the mass bound and proves the hypergraph criterion.
    """
    grid = tuple(product(range(3), repeat=2))
    targets = {p for p in product(range(-2, 3), repeat=2) if any(p)}
    edge_masks = {
        vertices: {p for p in targets if simplex_contains_difference(vertices, p)}
        for size in (2, 3) for vertices in combinations(grid, size)
    }
    tested = 0
    for a in subsets(grid):
        if not a:
            continue
        differences = frozenset(tuple(x - y for x, y in zip(p, q)) for p in a for q in a)
        direct = set(grid_closure(differences)) & targets
        detected = set()
        for size in (2, 3):
            for vertices in combinations(a, size):
                detected.update(edge_masks[vertices])
        require(detected == direct, ("finite hypergraph equivalence", a, direct, detected))
        tested += len(targets)

    axes = tuple(tuple(int(i == j) for j in range(4)) for i in range(4))
    simplex = ((0, 0, 0, 0), *axes)
    target = tuple(Fraction(x, 4) for x in (1, 1, -1, -2))
    require(simplex_contains_difference(simplex, target)
            and not any(simplex_contains_difference(face, target)
                        for face in combinations(simplex, 4)), "five-vertex witness")
    a = ((0, 0, 0, 0), (0, 1, 1, 6))
    q = (4, 4, 4, 3)
    for i, modulus in enumerate(q):
        grid_at_modulus = (
            range(-scale * modulus, scale * modulus + 1, modulus)
            for scale in (abs(x - y) // modulus for x, y in zip(*a))
        )
        for z in product(*grid_at_modulus):
            if any(z[i:]):
                require(not simplex_contains_difference(a, z), ("pruning original hull", z))
    new_point = tuple(Fraction(x + y, 2) for x, y in zip(a[1], (0, -1, -1, 0)))
    horizontal = sum(abs(k) for k in (0, -1, -1))
    require(horizontal <= q[0] - 1 and new_point == (0, 0, 0, 3),
            ("strengthened pruning witness", new_point))
    print(f"HYPERGRAPH {tested} exact small-grid cases | five-vertex witness and stronger pruning passed")


def auxiliary_example_checks():
    cases = [
        (3, (Fraction(1, 3),) * 3, (0, 0, 0, 0), 11),
        (4, (Fraction(1, 3),) * 3, (0, 0, 0, 0), 35),
        (6, (Fraction(1, 2), Fraction(1, 2), Fraction(1, 3)),
         (Fraction(1, 2), Fraction(1, 2), 0, 0), 82),
    ]
    sizes = []
    for a, alpha, center, expected in cases:
        count = 0
        for p in product(range(-5, 6), repeat=4):
            height = Fraction(p[3] - center[3])
            displacement = sum((abs(x - c - height * u) for x, c, u in
                                zip(p[:3], center[:3], alpha)), Fraction(0))
            if abs(height) / 7 + displacement / a <= Fraction(1, 2):
                count += 1
        require(count == expected, ("rational body count", a, count, expected))
        sizes.append(count)
    print(f"EXAMPLES rational-body counts={sizes}")


def main():
    cutoff_checks()
    lattice_checks()
    parity_and_budget_checks()
    pattern_checks()
    grid_checks()
    profile_checks()
    hypergraph_checks()
    auxiliary_example_checks()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
