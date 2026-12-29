from itertools import combinations, product


def check(condition, detail):
    if not condition:
        print("FAIL", detail)
        raise SystemExit(1)


def subsets(points):
    for size in range(len(points) + 1):
        yield from map(frozenset, combinations(points, size))


def residue_geometry():
    plane = tuple(product(range(3), repeat=2))
    lines = {
        frozenset((a, b) for a, b in plane if (x*a + y*b) % 3 == c)
        for x, y in plane if x or y for c in range(3)
    }
    all_sets = list(subsets(plane))
    line_counts = [0] * 10
    for s in all_sets:
        line_counts[len(s)] = max(line_counts[len(s)], sum(line <= s for line in lines))
    check(line_counts == [0, 0, 0, 1, 1, 2, 3, 5, 8, 12], line_counts)
    caps = [min(16*k//9, k+line_counts[k]) if k < 8 else 16*k//9 for k in range(10)]
    check(caps == [0, 1, 2, 4, 5, 7, 9, 12, 14, 16], caps)
    print(f"rank-two line maxima {line_counts}; level caps {caps}")

    # Use actual triangle lattice points and group their midpoint images by
    # the unknown parity of an endpoint in each of the nine residue classes.
    triangle = [(a, b) for a, b in product(range(4), repeat=2) if a+b <= 3]
    midpoint_options = {r: [] for r in plane}
    for x, y in product(range(6), repeat=2):
        midpoint_options[x % 3, y % 3].append(frozenset(
            ((x+a)//2 % 3, (y+b)//2 % 3) for a, b in triangle
            if (x+a) % 2 == (y+b) % 2 == 0
        ))
    minimum = min(len(s) for s in all_sets if all(
        any(image <= s for image in options) for options in midpoint_options.values()
    ))
    check(minimum >= 5, minimum)
    print(f"nine endpoint residues force at least {minimum} middle-level residues")

    tables = {}
    for n in (2, 3, 4):
        for j in range(1, n):
            options = {r: [] for r in plane}
            for x, y in product(range(3*n), repeat=2):
                # Offset from the lowest lattice point above the triangle base.
                left = -(-j*x // n)
                bottom = -(-j*y // n)
                slack = (j*(x+y) + 3*(n-j)) // n - left - bottom
                options[x % 3, y % 3].append(frozenset(
                    ((left+a) % 3, (bottom+b) % 3)
                    for a in range(slack+1) for b in range(slack+1-a)
                ))
            table = [0]*10
            for s in all_sets:
                count = sum(any(image <= s for image in variants) for variants in options.values())
                table[len(s)] = max(table[len(s)], count)
            tables[n, j] = table
    expected = {
        (2, 1): [0,1,2,6,7,8,9,9,9,9],
        (3, 1): [0,1,1,8,8,8,9,9,9,9],
        (3, 2): [1,8,8,9,9,9,9,9,9,9],
        (4, 1): [0,1,2,9,9,9,9,9,9,9],
        (4, 2): [0,1,2,6,7,8,9,9,9,9],
        (4, 3): [9]*10,
    }
    check(tables == expected, tables)
    for key, table in tables.items():
        print(f"footprints {key}: {table}")
    return caps, tables


def repeat_options(levels, start, triangle_level):
    end = start + 3
    a, b, c, d = levels[start:end+1]
    for count in range(max(0, a+d-9), min(a, d, b*c)+1):
        if triangle_level in (start, end) and count == levels[triangle_level]:
            continue
        if count == 9 and start < triangle_level < end:
            opposite = start+end-triangle_level
            if levels[opposite] < 5:
                continue
        yield count


def verify_profiles(n, caps, tables):
    singleton = [0]*n
    best_net = [{}, {}]
    for levels in product(range(10), repeat=n):
        for ell, population in enumerate(levels):
            if population < 8:
                continue
            if n == 5 and any(
                levels[end] > tables[abs(end-ell), abs(mid-ell)][levels[mid]]
                for end in range(n)
                for mid in range(min(end, ell)+1, max(end, ell))
            ):
                continue
            if n == 4:
                cap = sum(16*x//9 for x in levels)
            else:
                cap = min(16, caps[levels[0]]+caps[levels[4]]) + sum(
                    caps[x] for x in levels[1:4])
            for repeats in product(*(repeat_options(levels, start, ell)
                                     for start in range(n-3))):
                usage = [0]*3
                for i, x in enumerate(levels):
                    usage[i % 3] += x
                for i, x in enumerate(repeats):
                    usage[i] -= x
                net = cap - 2 * sum(usage)
                singleton[ell] = max(singleton[ell], 54+net)
                for i in (0, 1):
                    for direction in (-1, 1):
                        u = tuple(usage[(ell+direction*(j-i)) % 3] for j in range(3))
                        if u[1-i] <= 1:
                            best_net[i][u] = max(net, best_net[i].get(u, net))
    pair = max(54+a+b for u, a in best_net[0].items() for v, b in best_net[1].items()
               if all(x+y <= 9 for x, y in zip(u, v)))
    sizes = tuple(map(len, best_net))
    print(f"{n}-level single-section maxima by triangle level: {singleton}; "
          f"joint bound with two planar sections: {pair}; usage vector counts {sizes}")
    if n == 4:
        check(max(singleton) == 64 and pair == 61 and sizes == (40, 40), n)
    else:
        check(singleton == [63, 64, 64, 64, 63] and pair == 62 and sizes == (40, 40), n)


def verify_shift_union():
    growth = [17]*17
    for mask in range(1 << 16):
        bits = mask.bit_count()
        u = ((mask & 0x7777) << 1) | ((mask & 0x8888) >> 3)
        v = ((mask & 0x0fff) << 4) | (mask >> 12)
        growth[bits] = min(growth[bits], (mask | u | v).bit_count()-bits)
    # The four disjoint cosets add their cardinalities and differences.
    global_min = [0]
    for _ in range(4):
        updated = [65]*(len(global_min)+16)
        for i, a in enumerate(global_min):
            for j, b in enumerate(growth):
                updated[i+j] = min(updated[i+j], a+b)
        global_min = updated
    check(min(global_min[1:15]) == 2 and global_min[15] == 1, global_min)
    print(f"three-shift growth lower bounds for sizes 1..15: {global_min[1:16]}")


if __name__ == "__main__":
    caps, tables = residue_geometry()
    verify_profiles(4, caps, tables)
    verify_profiles(5, caps, tables)
    verify_shift_union()
    print("ALL CHECKS PASSED")


