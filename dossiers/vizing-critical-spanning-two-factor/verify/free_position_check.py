"""Local check of Part A §5, reversed four-port collapse with i free.

The internal edge on P has been deleted and neither endpoint belongs to X.
The only data at the component are the four remaining positions.  For a
projected forced pair its two equal positions are omitted.  Test each
possible four-position pattern independently, without a Hall test.
"""

from itertools import permutations, product


def blocks(d, x):
    """All multiplicity matrices with the fourth port at row 0, j,k at 0,1."""
    n = x + 1
    caps = (d - 1, d - 1) + (d,) * (n - 2)
    rows = list(product(range(d + 1), repeat=n))
    choices = [[row for row in rows if sum(row) == d - (p == 0)]
               for p in range(x)]
    for matrix in product(*choices):
        used = tuple(map(sum, zip(*matrix)))
        if all(1 <= u <= cap for u, cap in zip(used, caps)):
            yield matrix, tuple(cap - u for u, cap in zip(used, caps))


def boundaries(d, matrix, spare, ports):
    """Enumerate assignments on i and the ordinary outgoing edges from N.

    All the spare slots at N are given separate leaves.  Dropping some
    leaves projects to the cases with nonfull vertices of N, since their
    missing colors can always be filled independently at those vertices.
    """
    fourth, i, j, k = ports
    palette = set(range(d))
    used = [{j}, {k}] + [set() for _ in spare[2:]]
    targets = [tuple(q for q, m in enumerate(row) for _ in range(m))
               for row in matrix]

    def assign(p):
        if p == len(matrix):
            lists = [palette - colors for colors in used]
            assert tuple(map(len, lists)) == spare
            for outgoing in product(*(permutations(s) for s in lists)):
                yield (i,) + sum(outgoing, ())
            return
        available = palette - {fourth} if p == 0 else palette
        for colors in permutations(available):
            edges = tuple(zip(targets[p], colors))
            if any(c in used[q] for q, c in edges):
                continue
            for q, c in edges:
                used[q].add(c)
            yield from assign(p + 1)
            for q, c in edges:
                used[q].remove(c)

    return set(assign(0))


def main():
    # Normalize the first color to 0 and the second, if present, to 1.
    patterns = ((0, 0, 0, 0), (0, 0, 1, 1), (0, 1, 0, 1), (0, 1, 1, 0))
    for d, x in product((4, 5), (1, 2)):
        expected = set(permutations(range(d)))
        counts = [0] * len(patterns)
        total = 0
        for matrix, spare in blocks(d, x):
            total += 1
            for index, ports in enumerate(patterns):
                words = boundaries(d, matrix, spare, ports)
                assert words <= expected, (matrix, ports, words - expected)
                if index == 1:  # The attempted split, with j,k paired.
                    assert not words, (matrix, words)
                if words:
                    counts[index] += 1
                    word = next(iter(words))
                    images = {tuple(perm[c] for c in word) for perm in expected}
                    assert images == expected
        assert total and counts[0] and counts[2] and counts[3]
        print(f"d={d}, |X|={x}, blocks={total}, feasible by pattern={counts}")


if __name__ == "__main__":
    main()
