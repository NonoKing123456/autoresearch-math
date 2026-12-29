from collections import defaultdict
from itertools import combinations, product
from math import prod


def require(condition, message):
    if not condition:
        print(message)
        raise SystemExit(1)


def index(x, y):
    return 3 * (x % 3) + y % 3


def bits(points):
    mask = 0
    for x, y in points:
        mask |= 1 << index(x, y)
    return mask


def line_caps():
    points = list(product(range(3), repeat=2))
    lines = set()
    for (x, y), (u, v) in combinations(points, 2):
        lines.add(bits([(x, y), (u, v), (2 * u - x, 2 * v - y)]))
    require(len(lines) == 12, f"Wrong affine line count: {len(lines)}")
    caps = [0] * 10
    for subset in range(1 << 9):
        k = subset.bit_count()
        caps[k] = max(caps[k], sum(line & subset == line for line in lines))
    require(caps == [0, 0, 0, 1, 1, 2, 3, 5, 8, 12], f"Line caps: {caps}")
    return [min(k + caps[k], 16 * k // 9) if k < 8 else 16 * k // 9 for k in range(10)]


def footprint_tables():
    tables = {}
    for n in range(2, 5):
        for j in range(1, n):
            per_class = defaultdict(set)
            for x, y in product(range(3 * n), repeat=2):
                lo_u = -(-j * x // n)
                lo_v = -(-j * y // n)
                hi_sum = (j * (x + y) + 3 * (n - j)) // n
                image = bits((u, v) for u in range(lo_u, hi_sum - lo_v + 1)
                             for v in range(lo_v, hi_sum - u + 1))
                per_class[index(x, y)].add(image)
            table = [0] * 10
            for subset in range(1 << 9):
                compatible = sum(any(image & subset == image for image in images)
                                 for images in per_class.values())
                k = subset.bit_count()
                table[k] = max(table[k], compatible)
            tables[n, j] = table
    expected = {
        (2, 1): [0, 1, 2, 6, 7, 8, 9, 9, 9, 9],
        (3, 1): [0, 1, 1, 8, 8, 8, 9, 9, 9, 9],
        (3, 2): [1, 8, 8, 9, 9, 9, 9, 9, 9, 9],
        (4, 1): [0, 1, 2, 9, 9, 9, 9, 9, 9, 9],
        (4, 2): [0, 1, 2, 6, 7, 8, 9, 9, 9, 9],
        (4, 3): [9] * 10,
    }
    require(tables == expected, f"Footprint compatibility bounds: {tables}")
    print("Six footprint rows agree from all 512 intermediate residue masks per row")
    return tables


def repeat_range(levels, left, triangle):
    right = left + 3
    lo = max(0, levels[left] + levels[right] - 9)
    hi = min(levels[left], levels[right], prod(levels[left + 1:right]))
    if triangle in (left, right):
        hi = min(hi, levels[triangle] - 1)
    if left < triangle < right and levels[left + right - triangle] < 5:
        hi = min(hi, 8)
    return range(lo, hi + 1)


def profiles(width, cap, tables):
    single = [0] * width
    pair = [{}, {}]
    for triangle in range(width):
        for counts in product(*(range(8, 10) if j == triangle else range(10) for j in range(width))):
            if width == 5:
                footprints_fit = True
                for endpoint in range(width):
                    n = abs(endpoint - triangle)
                    direction = 1 if endpoint > triangle else -1
                    for j in range(1, n):
                        if counts[endpoint] > tables[n, j][counts[triangle + direction * j]]:
                            footprints_fit = False
                            break
                    if not footprints_fit:
                        break
                if not footprints_fit:
                    continue
            maximum = sum(cap[count] for count in counts)
            if width == 5:
                maximum -= max(0, cap[counts[0]] + cap[counts[4]] - 16)
            for repeats in product(*(repeat_range(counts, j, triangle) for j in range(width - 3))):
                by_residue = [sum(counts[j::3]) for j in range(3)]
                for j, repeat in enumerate(repeats):
                    by_residue[j] -= repeat
                single[triangle] = max(single[triangle], maximum + 2 * (27 - sum(by_residue)))
                for i, usage_caps in enumerate(pair):
                    for direction in (-1, 1):
                        usage = tuple(by_residue[(triangle + direction * (j - i)) % 3] for j in range(3))
                        if usage[1 - i] <= 1:
                            usage_caps[usage] = max(usage_caps.get(usage, 0), maximum)
    best_pair = max(
        value + other_value + 2 * (27 - sum(used) - sum(other))
        for used, value in pair[0].items()
        for other, other_value in pair[1].items()
        if all(x + y <= 9 for x, y in zip(used, other))
    )
    return single, tuple(map(len, pair)), best_pair


if __name__ == "__main__":
    caps = line_caps()
    require(caps == [0, 1, 2, 4, 5, 7, 9, 12, 14, 16], f"Level caps: {caps}")
    print(f"Affine line based level caps={caps}")
    tables = footprint_tables()
    single, usage, best_pair = profiles(4, [16 * k // 9 for k in range(10)], tables)
    print(f"Four levels: one-section maxima={single}, usage counts={usage}, two-section maximum={best_pair}")
    require(max(single) == 64 and usage == (40, 40) and best_pair == 61,
            "Four-level profile claim failed")
    single, usage, best_pair = profiles(5, caps, tables)
    print(f"Five levels: one-section maxima={single}, usage counts={usage}, two-section maximum={best_pair}")
    require(single == [63, 64, 64, 64, 63] and usage == (40, 40) and best_pair == 62,
            "Five-level profile claim failed")
    print("ALL CHECKS PASSED")
