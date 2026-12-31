"""Independent exact second-coefficient test for two decorated heptagons.

On each of the three parallel bundles keep its two boundary representatives and
replace one interior representative by k degree-two twins. Each end face gets
one more vertex with an arbitrary subset of its seven possible spokes. Enumerate
all 2**14 choices, including isolated vertices and completely filled wheels.
"""
from collections import Counter
from itertools import combinations


def edge(u, v):
    return min(u, v), max(u, v)


def skeleton():
    x, z, y, t = range(4)
    left = (4, 5, 6)
    right = (7, 8, 9)
    twins = (10, 11, 12)
    spokes = []
    fixed = {edge(t, x)}
    for side in (left, right, twins):
        for v, (u, w) in zip(side, ((x, z), (z, y), (y, t))):
            fixed.update((edge(v, u), edge(v, w)))
    for center, (a, b, c) in zip((13, 14), (left, right)):
        spokes.extend(edge(center, v) for v in (x, a, z, b, y, c, t))
    return fixed, spokes, twins


def cycle_constraints(fixed, spokes, twins):
    """Count potential seven-cycles by their required and forbidden spoke bits."""
    optional = {e: 1 << i for i, e in enumerate(spokes)}
    neighbors = [set() for _ in range(15)]
    for u, v in fixed | set(spokes):
        neighbors[u].add(v)
        neighbors[v].add(u)
    counts = Counter()

    def extend(path):
        start, last = path[0], path[-1]
        if len(path) != 7:
            for v in neighbors[last]:
                if v > start and v not in path:
                    extend((*path, v))
            return
        if start not in neighbors[last] or path[1] > last:
            return
        perimeter = {edge(u, v) for u, v in zip(path, path[1:] + (start,))}
        chords = {edge(u, v) for u, v in combinations(path, 2)} - perimeter
        if fixed & chords:
            return
        required = sum(optional.get(e, 0) for e in perimeter)
        forbidden = sum(optional.get(e, 0) for e in chords)
        degree = sum(v in twins for v in path)
        counts[degree, required, forbidden] += 1

    for start in range(len(neighbors)):
        extend((start,))
    return counts


def all_polynomials(fixed, spokes, twins):
    # A cycle using two twins would close through both hubs after four edges.
    # A cycle using j distinct twin classes lifts in exactly k**j ways.
    size = 1 << len(spokes)
    coefficients = [[0] * 4 for _ in range(size)]
    for (degree, required, forbidden), count in cycle_constraints(fixed, spokes, twins).items():
        free = (size - 1) ^ (required | forbidden)
        subset = free
        while True:
            coefficients[required | subset][degree] += count
            if subset == 0:
                break
            subset = (subset - 1) & free
    return coefficients


def literal_count(fixed, spokes, twins, mask, k):
    selected = fixed | {e for i, e in enumerate(spokes) if mask & (1 << i)}
    rows = [0] * (12 + 3*k)
    for u, v in selected:
        rows[u] |= 1 << v
        rows[v] |= 1 << u
    fresh = 15
    for v in twins:
        for _ in range(k - 1):
            rows[fresh] = rows[v]
            for u in range(4):
                if rows[v] & (1 << u):
                    rows[u] |= 1 << fresh
            fresh += 1
    total = 0
    for chosen in combinations(range(len(rows)), 7):
        bits = sum(1 << v for v in chosen)
        if all((rows[v] & bits).bit_count() == 2 for v in chosen):
            visited = frontier = 1 << chosen[0]
            while frontier:
                bit = frontier & -frontier
                frontier ^= bit
                more = rows[bit.bit_length() - 1] & bits & ~visited
                visited |= more
                frontier |= more
            total += visited == bits
    return total


def main():
    fixed, spokes, twins = skeleton()
    polynomials = all_polynomials(fixed, spokes, twins)
    # n = 3k+12. The two leading coefficients of (n-2)**3/27 are 1,10.
    assert {p[3] for p in polynomials} == {1}
    histogram = Counter(p[2] for p in polynomials)
    assert max(histogram) == 10, histogram

    # For the two-disk construction, a=b=c=k+2 and the exact polynomial
    # (k+2)((k+4)**2-8) can also be inspected beyond its second term.
    disk = sum(1 << i for i in (0, 1, 5, 6))
    witness = disk | (disk << 7)
    assert polynomials[witness] == [16, 24, 10, 1]
    full = len(polynomials) - 1
    for mask in (0, full, disk, witness, 0x1555, 0x2933):
        for k in (1, 2):
            expected = sum(c * k**j for j, c in enumerate(polynomials[mask]))
            assert literal_count(fixed, spokes, twins, mask, k) == expected
    print(f"{len(polynomials)} disk pairs: maximum quadratic coefficient 10, "
          f"attained by {histogram[10]}; 12 direct seven-set cross-checks passed.")


if __name__ == "__main__":
    main()
