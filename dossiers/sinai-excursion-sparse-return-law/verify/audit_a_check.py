"""Cold audit of the omitted-block estimates and the ordered-index multiplicity.

All tables count step strings with unit weight. Run with Python's assertions on.
"""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb


def kernel(length, allowed):
    states = Counter({(0, 0): 1})
    for time in range(1, length + 1):
        following = Counter()
        for (height, area), count in states.items():
            for end in (height - 1, height + 1):
                if allowed(time, end):
                    following[end, area + end] += count
        states = following
    return states


def positive(time, height):
    return height > 0


def unrestricted(time, height):
    return True


def bridge_areas(m, r, width):
    def allowed(time, height):
        if time == m:
            return height == 0
        return height > 0 or r < time < r + width

    return Counter({area: ways for (_, area), ways in kernel(m, allowed).items()})


def max_difference(counts):
    # Include the jump into each occupied cell as well as the jump out.
    return max(abs(count - counts[a + shift])
               for a, count in counts.items() for shift in (-2, 2))


def check_omitted_block(m, width):
    r = m // 4
    left = kernel(r, positive)
    right = kernel(m - r - width, positive)  # reversed from the endpoint
    middle = defaultdict(Counter)
    for (x, a), count in kernel(width, unrestricted).items():
        middle[x][a] = count
    by_splicing = Counter()
    for (x, prefix), nleft in left.items():
        for (z, reverse_area), nright in right.items():
            # Forward and reversed suffix sums count different endpoints.
            outside = prefix + reverse_area - z
            for a, count in middle.get(z - x, {}).items():
                by_splicing[outside + width * x + a] += nleft * count * nright

    relaxed = bridge_areas(m, r, width)
    strict = bridge_areas(m, r, 0)
    assert relaxed == by_splicing, (m, r, width)
    assert strict.total() == comb(m - 2, m // 2 - 1) // (m // 2)
    assert all((area - m // 2) % 2 == 0 for area in relaxed)
    assert strict <= relaxed
    if width == 1:
        assert strict == relaxed
    smooth_bound = left.total() * right.total() * max(map(max_difference, middle.values()))
    assert max_difference(relaxed) <= smooth_bound

    # Count the allowed prefixes followed by a hit in the next width steps.
    hit_count = Counter()
    for steps in product((-1, 1), repeat=width):
        end = minimum = 0
        for step in steps:
            end += step
            minimum = min(minimum, end)
        hit_count.update(range(1, 1 - minimum))
    bad_prefixes = sum(count * hit_count[x] for (x, _), count in left.items())
    gap_kernel = kernel(m - 2 * r - width, unrestricted)
    excess_bound = bad_prefixes * max(gap_kernel.values()) * left.total()
    excess = relaxed - strict
    assert max(excess.values(), default=0) <= excess_bound
    return bool(excess)


def check_ordered_indices(limit):
    all_pairs, fixed_slots = Counter(), Counter()
    signs_of_remainder = set()
    bridges = 0
    for m in range(2, limit + 1, 2):
        for up in combinations(range(m), m // 2):
            bridges += 1
            steps = [-1] * m
            for i in up:
                steps[i] = 1
            x = area = last_time = last_area = 0
            excursions = []
            for time, step in enumerate(steps, 1):
                x += step
                area += x
                if x == 0:
                    excursions.append((time - last_time, area - last_area))
                    last_time, last_area = time, area
            if area:
                continue
            assert m % 4 == 0
            k = len(excursions)
            for cutoff in range(2, m // 2 + 1):
                long = [(index, t, y) for index, (t, y) in enumerate(excursions)
                        if t >= cutoff]
                if len(long) != 2:
                    continue
                (neg, s, v), (pos, l, y) = sorted(long, key=lambda mark: mark[2])
                if not v < 0 < y:
                    continue
                w = -v - y
                assert (w - (m - l - s) // 2) % 2 == 0
                assert (y + w - s // 2) % 2 == 0
                key = (m, k, cutoff, l, s, y, w)
                all_pairs[key] += 1
                if pos == 0 and neg == k - 1:
                    fixed_slots[key] += k * (k - 1)
                signs_of_remainder.add((w > 0) - (w < 0))
    assert fixed_slots == all_pairs
    assert signs_of_remainder == {-1, 0, 1}
    print(f"Ordered positive-negative indices agree in {len(all_pairs)} marked "
          f"cells across {bridges} bridges through length {limit}.")


def main():
    cases = excesses = 0
    for m in range(10, 39, 2):
        for width in range(1, (m - 1) // 8 + 1):
            excesses += check_omitted_block(m, width)
            cases += 1
    assert excesses > 0
    print(f"Omitted-block factorization and both pointwise bounds agree in "
          f"{cases} cases through length 38, including {excesses} with excess paths.")
    check_ordered_indices(20)


if __name__ == "__main__":
    main()
