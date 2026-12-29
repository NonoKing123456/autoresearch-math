from functools import lru_cache
from itertools import combinations, product
from math import gcd


def check(condition, detail):
    if not condition:
        print("FAIL", detail)
        raise SystemExit(1)


def verify_parity():
    space = tuple(product(range(2), repeat=3))
    for k in range(9):
        for selected in combinations(space, k):
            sums = {tuple(x ^ y for x, y in zip(a, b))
                    for a, b in product(selected, repeat=2)}
            if k >= 3:
                check(any(frozenset(c) <= sums and c[0] == (0, 0, 0) and
                          all(sum(p[i] for p in c) % 2 == 0 for i in range(3))
                          for c in combinations(space, 4)), selected)
            if k >= 5:
                check(len(sums) == 8, selected)
    caps = (0, 1, 4, 6, 9, 20, 22, 23, 27)
    # Enumerate integer partitions by their largest allowed part.
    @lru_cache(None)
    def max_count(total, largest):
        if total == 0:
            return 0
        return max(caps[x] + max_count(total-x, x)
                   for x in range(1, min(total, largest)+1))
    budgets = [max_count(q, q) for q in range(9)]
    check(max(budgets) == 27 and max_count(8, 7) == 26, budgets)
    print(f"parity sumsets: 256 subsets; maximum budgets by total parity use {budgets}")
    check(2*27+2*5 == 64 and 4*27 <= 125 and 2*17 > 27, "fibre budgets")
    print("fibre budgets: 64 with up to five planar fibres at s=4; 108 without 3D fibres at s=5")


def verify_complements():
    space = frozenset(product(range(3), repeat=3))
    lines = {frozenset((a, b, tuple(-(x+y) % 3 for x, y in zip(a, b))))
             for a, b in combinations(space, 2)}
    planes = {frozenset(v for v in space if sum(a*b for a, b in zip(v, w)) % 3 == c)
              for w in space if any(w) for c in range(3)}
    check(len(lines) == 117 and len(planes) == 39, (len(lines), len(planes)))

    standard = frozenset(v for v in space if sum(v) <= 3)
    # Recover the independent-direction pattern as the union of layers of
    # the dilate in width-one coordinates and use every horizontal basis.
    horizontal = tuple(product(range(3), repeat=2))
    basis_pairs = [(u, w) for u, w in product(horizontal, repeat=2)
                   if (u[0]*w[1]-u[1]*w[0]) % 3 != 0]
    triangle = {(a % 3, b % 3) for a, b in product(range(4), repeat=2) if a+b <= 3}
    check(len(triangle) == 8, triangle)
    for u, w in basis_pairs:
        for dx, dy, dz in space:
            layer_points = {
                ((i*u[0]+j*w[0]+dx) % 3, (i*u[1]+j*w[1]+dy) % 3, (height+dz) % 3)
                for height in range(4) for i in range(4-height) for j in range(height+1)
            }
            image = {((i*u[0]+k*w[0]+dx) % 3, (i*u[1]+k*w[1]+dy) % 3, (j+k+dz) % 3)
                     for i, j, k in standard}
            check(layer_points == image and len(image) == 17, (u, w, dx, dy, dz))
    print(f"tripled empty triangle: 8 residues; independent width-one tetrahedra: "
          f"{len(basis_pairs)*len(space)} basis/translation cases with 17 residues")

    special = set()
    for missing in product(range(3), repeat=4):
        omit = {(x, y, z) for x, (y, z) in zip(missing, product((1, 2), repeat=2))}
        special.add(frozenset(v for v in space
                              if v[1] == 0 or (v[1] != 0 and v[2] != 0 and v not in omit)))
    check(len(special) == 81 and standard not in special, len(special))

    def components(collection):
        pending = list(collection)
        result = []
        while pending:
            group = [pending.pop()]
            for current in group:
                linked = [line for line in pending if line & current]
                group.extend(linked)
                pending = [line for line in pending if line not in linked]
            result.append(group)
        return result

    max_plane = 0
    for pattern in [standard, *special]:
        outside = space - pattern
        check(len(outside) == 10, pattern)
        intersection = max(len(outside & plane) for plane in planes)
        max_plane = max(max_plane, intersection)
        check(intersection <= 7, (pattern, intersection))
        full_lines = [line for line in lines if line <= outside]
        check(len(full_lines) == (6 if pattern == standard else 4), pattern)
        if pattern != standard:
            groups = components(full_lines)
            check(len(groups) == 2 and all(len(g) == 2 and len(set.union(set(), *g)) == 5
                                          for g in groups), pattern)
            check({frozenset(p[1] for line in g for p in line) for g in groups} ==
                  {frozenset({1}), frozenset({2})}, pattern)
        for k in range(1, len(full_lines)+1):
            for group in combinations(full_lines, k):
                count = len(set.union(set(), *group))
                if pattern == standard:
                    if k >= 4:
                        check(count == k+4 and len(components(group)) == 1, (group, count))
                    else:
                        check(count < 9, (group, count))
                elif count >= 9:
                    check(k == 4, (pattern, group, count))
    print(f"82 tetrahedron complements: maximum plane intersection {max_plane}; "
          "standard six-line pattern and all 81 four-line component patterns verified")


def determinant(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def grid_test(modulus, limit):
    grid = tuple(product(range(limit), repeat=2))
    point_bits = {p: 1 << i for i, p in enumerate(grid)}
    classes = tuple(product(range(3), repeat=2))
    point_choices = {c: [] for c in classes}
    for x, y in grid:
        point_choices[x % 3, y % 3].append((x, y))
    class_masks = {c: sum(point_bits[p] for p in point_choices[c]) for c in classes}
    mod_target_masks = {}
    for x, y in grid:
        c = (x % modulus, y % modulus)
        mod_target_masks[c] = mod_target_masks.get(c, 0) | point_bits[x, y]
    supports = set()
    for a, b in classes:
        lines = []
        for x, y in ((1, 0), (0, 1), (1, 1), (1, 2)):
            lines.append(frozenset(((a+t*x) % 3, (b+t*y) % 3) for t in range(3)))
        supports.update(tuple(sorted(p | q)) for p, q in combinations(lines, 2))
    check(len(supports) == 54, len(supports))

    @lru_cache(maxsize=5000)
    def segment(a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]
        length = gcd(dx, dy)
        return sum(point_bits[a[0]+i*dx//length, a[1]+i*dy//length]
                   for i in range(length+1))

    @lru_cache(maxsize=30000)
    def triangle(a, b, c):
        det = determinant(a, b, c)
        if not det:
            return 0  # Its segments are already included.
        if det < 0:
            b, c = c, b
        return sum(point_bits[p] for p in grid
                   if determinant(a, b, p) >= 0 and determinant(b, c, p) >= 0
                   and determinant(c, a, p) >= 0)

    def add_points(selected, closure, additions):
        for p in additions:
            closure |= point_bits[p]
            for q in selected:
                closure |= segment(*sorted((p, q)))
            for q, r in combinations(selected, 2):
                closure |= triangle(*sorted((p, q, r)))
            selected += (p,)
        return selected, closure

    stage_counts = [0]*6
    schedules = 0
    surviving = 0
    for support in sorted(supports):
        permitted = sum(class_masks[c] for c in support)
        stage_choices = {c: list(combinations(point_choices[c], 2)) for c in support}

        def search(schedule, depth, selected, closure):
            stage_counts[depth] += 1
            if depth == len(schedule):
                return 1
            c, n = schedule[depth]
            choices = stage_choices[c] if n == 2 else [(p,) for p in point_choices[c]]
            found = 0
            for points in choices:
                new_selected, new_closure = add_points(selected, closure, points)
                if new_closure & ~permitted:
                    continue
                if any((new_closure & class_masks[k]).bit_count() > 2 for k in support):
                    continue
                if any((new_closure & mask).bit_count() > 1 for mask in mod_target_masks.values()):
                    continue
                found += search(schedule, depth+1, new_selected, new_closure)
            return found

        if modulus == 5:
            order = sorted(support, key=lambda c: (len(stage_choices[c]), c))
            schedules += 1
            surviving += search([(c, 2) for c in order], 0, (), 0)
        else:
            for d, b in ((2, 3), (3, 1)):
                for double in combinations(support, d):
                    for single in combinations([c for c in support if c not in double], b):
                        schedules += 1
                        surviving += search([(c, 2) for c in double] +
                                            [(c, 1) for c in single], 0, (), 0)
    print(f"modulo {modulus}, {limit}x{limit} grid: {schedules} schedules, "
          f"stage counts {stage_counts}, {surviving} full selections")
    check(surviving == 0, (modulus, surviving))
    if modulus == 5:
        check(schedules == 54 and stage_counts[:4] == [54, 144, 39, 0], stage_counts)
    else:
        check(schedules == 1620, schedules)


if __name__ == "__main__":
    verify_parity()
    verify_complements()
    grid_test(5, 8)
    grid_test(4, 6)
    print("ALL CHECKS PASSED")


