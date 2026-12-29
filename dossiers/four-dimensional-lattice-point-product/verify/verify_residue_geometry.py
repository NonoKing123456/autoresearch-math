from collections import Counter
from functools import cache
from itertools import combinations, product
from math import gcd


def require(condition, message):
    if not condition:
        print(message)
        raise SystemExit(1)


def residue(point, modulus):
    return tuple(x % modulus for x in point)


def affine_lines(dimension):
    space = list(product(range(3), repeat=dimension))
    return {
        frozenset([a, b, residue(tuple(2 * y - x for x, y in zip(a, b)), 3)])
        for a, b in combinations(space, 2)
    }


def components(lines):
    unseen = set(lines)
    parts = []
    while unseen:
        seen = {unseen.pop()}
        old_size = 0
        while old_size < len(seen):
            old_size = len(seen)
            union = frozenset().union(*seen)
            touching = {line for line in unseen if line & union}
            seen.update(touching)
            unseen.difference_update(touching)
        parts.append(seen)
    return parts


def check_three_space():
    space = set(product(range(3), repeat=3))
    lines = affine_lines(3)
    planes = {
        frozenset(a for a in space if sum(x * y for x, y in zip(normal, a)) % 3 == b)
        for normal in space if any(normal) for b in range(3)
    }
    require((len(lines), len(planes)) == (117, 39),
            f"Affine space has {len(lines)} lines and {len(planes)} planes")
    standard = {a for a in space if sum(a) <= 3}
    off_rows = list(product((1, 2), repeat=2))
    exceptional_complements = [
        frozenset({(x, y, 0) for x in range(3) for y in (1, 2)}
                  | {(x, y, z) for x, (y, z) in zip(eta, off_rows)})
        for eta in product(range(3), repeat=4)
    ]
    complements = [frozenset(space - standard), *exceptional_complements]
    require(len(set(complements)) == 82, "Wrong number of tripled-tetrahedron patterns")
    plane_max = 0
    for number, complement in enumerate(complements):
        require(len(complement) == 10, f"Pattern {number}: complement size {len(complement)}")
        maximum = max(len(complement & plane) for plane in planes)
        plane_max = max(plane_max, maximum)
        require(maximum <= 7, f"Pattern {number}: plane intersection {maximum}")
        filtered = [line for line in lines if line <= complement]
        if number == 0:
            require(len(filtered) == 6, f"Standard pattern: line count {len(filtered)}")
            for count in range(1, 7):
                for selection in combinations(filtered, count):
                    size = len(frozenset().union(*selection))
                    valid = size < 9 if count < 4 else size == count + 4 and len(components(selection)) == 1
                    require(valid, f"Standard pattern: lines {selection}, union size {size}")
        else:
            parts = components(filtered)
            summary = sorted((len(part), len(frozenset().union(*part))) for part in parts)
            require(summary == [(2, 5), (2, 5)] and len(filtered) == 4,
                    f"Pattern {number}: line components {summary}")
            for part in parts:
                require(len({a[1] for line in part for a in line}) == 1,
                        f"Pattern {number}: component crosses rows")
            for selection in combinations(filtered, 3):
                require(len(frozenset().union(*selection)) < 9,
                        f"Pattern {number}: three lines cover at least nine")
    print(f"82 tripled-tetrahedron patterns, {len(planes)} planes each, maximum complement intersection={plane_max}")
    print("Standard complement: six lines and all nonempty subcollections checked. Other patterns: two 5-point components.")
    return lines


def cross(a, b, p):
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def on_segment(a, b, p):
    return cross(a, b, p) == 0 and all(min(i, j) <= k <= max(i, j) for i, j, k in zip(a, b, p))


def in_triangle(a, b, c, point):
    orientation = cross(a, b, c)
    if orientation == 0:
        return any(on_segment(x, y, point) for x, y in ((a, b), (b, c), (c, a)))
    if orientation < 0:
        b, c = c, b
    return all(cross(x, y, point) >= 0 for x, y in ((a, b), (b, c), (c, a)))


def grid_search(side, modulus, shape_counts):
    grid = list(product(range(side), repeat=2))
    ids_by_class = {a: [] for a in product(range(3), repeat=2)}
    for i, point in enumerate(grid):
        ids_by_class[residue(point, 3)].append(i)
    classes = [residue(point, 3) for point in grid]
    injectivity_classes = [residue(point, modulus) for point in grid]
    lines = affine_lines(2)
    patterns = {a | b for a, b in combinations(lines, 2) if len(a & b) == 1}
    require(len(patterns) == 54, f"Planar pattern count {len(patterns)}")

    @cache
    def simplex_mask(ids):
        vertices = [grid[i] for i in ids]
        if len(ids) == 1:
            return 1 << ids[0]
        return sum(
            1 << i for i, point in enumerate(grid)
            if (on_segment(*vertices, point) if len(ids) == 2 else in_triangle(*vertices, point))
        )

    def extend(chosen, closure, new):
        for i, node in enumerate(new):
            earlier = chosen + new[:i]
            closure |= 1 << node
            for count in (1, 2):
                for support in combinations(earlier, count):
                    closure |= simplex_mask(tuple(sorted((*support, node))))
        return closure

    def admissible(closure, pattern):
        occurrence = Counter()
        injected = set()
        while closure:
            bit = closure & -closure
            closure ^= bit
            i = bit.bit_length() - 1
            a = classes[i]
            b = injectivity_classes[i]
            if a not in pattern or occurrence[a] == 2 or b in injected:
                return False
            occurrence[a] += 1
            injected.add(b)
        return True

    surviving = [0] * 6
    attempted = 0

    def walk(chosen, closure, level, choices, pattern):
        nonlocal attempted
        surviving[level] += 1
        if level == len(choices):
            print(f"Surviving selection: side={side}, modulus={modulus}, points={[grid[i] for i in chosen]}")
            raise SystemExit(1)
        for new in choices[level]:
            attempted += 1
            enlarged = extend(chosen, closure, new)
            if admissible(enlarged, pattern):
                walk(chosen + new, enlarged, level + 1, choices, pattern)

    for pattern in patterns:
        for doubles, singles in shape_counts:
            for doubled in combinations(sorted(pattern), doubles):
                for singleton in combinations(sorted(pattern - set(doubled)), singles):
                    double_choices = [tuple(combinations(ids_by_class[a], 2)) for a in doubled]
                    if modulus == 5:
                        double_choices.sort(key=len)
                    choices = double_choices + [tuple(combinations(ids_by_class[a], 1)) for a in singleton]
                    walk((), 0, 0, choices, pattern)
    print(f"Grid {side}x{side}, modulus {modulus}: {surviving[0]} configurations, "
          f"{attempted} extensions, surviving by depth={surviving}")
    return surviving, attempted


def check_parity_and_dilates():
    points = list(range(8))
    for mask in range(1 << 8):
        subset = [p for p in points if (mask >> p) & 1]
        sumset = {a ^ b for a in subset for b in subset}
        if len(subset) >= 3:
            require(any(a and b and a != b and (a ^ b) in sumset
                        for a, b in combinations(sumset, 2)),
                    f"Parity mask {mask} has no plane")
        if len(subset) >= 5:
            require(len(sumset) == 8, f"Parity mask {mask} has sumset size {len(sumset)}")
    cap = [0, 1, 4, 6, 9, 20, 22, 23, 27]
    actual = [0] * 9
    for total in range(1, 9):
        actual[total] = max(cap[k] + actual[total - k] for k in range(1, total + 1))
    require(actual == [0, 1, 4, 6, 9, 20, 22, 24, 27],
            f"Parity group partition maxima {actual}")
    print(f"256 parity subsets and partition maxima through eight occupied classes={actual}")
    triangle = [(x, y) for x, y in product(range(4), repeat=2) if x + y <= 3]
    require(len({residue(p, 3) for p in triangle}) == 8, "Tripled triangle residue count")
    require(len({residue(p, 5) for p in product(range(3), repeat=2)}) == 9,
            "Doubled parallelogram residue count")
    for u, w in product(product(range(3), repeat=2), repeat=2):
        if (u[0] * w[1] - u[1] * w[0]) % 3 == 0:
            continue
        for a in product(range(3), repeat=2):
            base = {residue(tuple(k * v for v in u), 3) for k in range(3)}
            top = {residue(tuple(x + k * v for x, v in zip(a, w)), 3) for k in range(3)}
            counts = [len({residue(tuple(i * x + j * y for x, y in zip(u, w)), 3)
                           for i, j in product(range(4 - h), range(h + 1))}) for h in (1, 2)]
            require((len(base | top), *counts) == (5, 6, 6),
                    f"Independent-direction tetrahedron: {(u, w, a)}, counts={counts}")
    # In positive second-coordinate rows a rational horizontal interval of length
    # two has at least two distinct residues, irrespective of its origin.
    for d in range(3, 25, 3):
        for p in range(d):
            if gcd(p, d) != 1:
                continue
            for y in range(3):
                left = -(-y * p // d)
                right = (y * p + 2 * d) // d
                require(len({x % 3 for x in range(left, right + 1)}) >= (3 if y == 0 else 2),
                        f"Dependent-direction row: {(p, d, y)}")
    require(2 * 27 + 2 * 5 == 64 and 4 * 27 <= 125 and 2 * 17 > 27,
            "Fibre-dimension cutoffs")
    print("Tripled triangle=8, doubled parallelogram=9, independent tetrahedron layers=5+6+6")


def check_torus_growth():
    points = list(product(range(4), repeat=2))
    shifts = [[points.index(((x + dx) % 4, (y + dy) % 4)) for x, y in points]
              for dx, dy in ((1, 0), (0, 1))]
    minimal = [16] * 17
    for mask in range(1 << 16):
        k = mask.bit_count()
        enlarged = mask
        for shift in shifts:
            for i, j in enumerate(shift):
                if mask & (1 << i):
                    enlarged |= 1 << j
        minimal[k] = min(minimal[k], (enlarged ^ mask).bit_count())
    require(all(g >= 2 for g in minimal[1:15]) and minimal[15] == 1 and minimal[16] == 0,
            f"4x4 torus growth: {minimal}")
    print(f"All 65536 torus subsets checked. Minimum new classes by size={minimal}")


if __name__ == "__main__":
    check_three_space()
    five, _ = grid_search(8, 5, [(5, 0)])
    require(five[:4] == [54, 144, 39, 0], f"Modulo-five survivor stages: {five}")
    four, trials = grid_search(6, 4, [(2, 3), (3, 1)])
    require(four[0] == 1620 and four[4:] == [0, 0] and sum(four) == 4500,
            f"Modulo-four admitted node counts: {four}")
    print(f"Modulo-four search: {sum(four)} admitted nodes including roots, {trials} attempted extensions")
    check_parity_and_dilates()
    check_torus_growth()
    print("ALL CHECKS PASSED")
