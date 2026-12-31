"""Finite checks for the revision of Parts A and B. Standard Python 3.10+."""

from itertools import combinations, product


def small_degree_lists(d):
    """Enumerate positive costs. Record zero-cost types separately.

    At k=2j+1 the cost is at least (d-2)j-1. Thus no admissible k
    lies beyond the loop. Each c upper bound follows from the cost.
    """
    cap = {3: 1, 4: 4}[d]
    zero = set()
    options = []
    for k in [0] + [2*j+1 for j in range((cap+1)//(d-2)+1)]:
        for odd in (0, 1):
            for c in range(max(k, 2, odd*d), cap + 2*k - d*(k//2) + 1):
                if (c-d*odd) % 2:
                    continue
                w = d*(k//2) + c - 2*k
                assert w >= 0
                if w == 0:
                    zero.add((k, c, odd))
                    # Inserting any number preserves the order parity.
                    assert (odd + k//2) % 2 == 0
                else:
                    options.append((w, (k, c, odd)))
    assert zero == ({(1, 2, 0), (3, 3, 1)} if d == 3 else {(1, 2, 0)})

    def extend(start, cost, blocks):
        odd_n = (1 + sum(k//2 + o for k, c, o in blocks)) % 2
        for u in range((cap-cost)//2 + 1):
            D = d + cost + 2*u
            if d == 4 and odd_n and D > 6:
                continue
            yield (odd_n, D, u, tuple(sorted(blocks)))
        for j in range(start, len(options)):
            w, block = options[j]
            if cost + w <= cap:
                yield from extend(j, cost+w, blocks + (block,))

    actual = set(extend(0, 0, ()))
    if d == 3:
        expected = {(1, 3, 0, ())}
        for t in ((1, 3, 1), (3, 4, 0), (5, 5, 1)):
            expected.add((0, 4, 0, (t,)))
    else:
        A, B, C = (1, 4, 1), (3, 4, 0), (3, 4, 1)
        expected = {(1, 4, 0, ()), (1, 6, 1, ())}
        for t in (C, (0, 2, 0), (1, 4, 0)):
            expected.add((1, 6, 0, (t,)))
            for other in (A, B):
                expected.add((0, 8, 0, tuple(sorted((t, other)))))
        for t in (A, B):
            expected.update(((0, 6, 0, (t,)), (0, 8, 1, (t,))))
        for t in ((0, 4, 1), (1, 6, 1), (3, 6, 0), (5, 6, 1)):
            expected.add((0, 8, 0, (t,)))
    assert actual == expected, actual ^ expected
    print("degree", d, "lists modulo zero-cost types:", len(actual))


def common_deletion():
    """All 3-by-5 incidence supports, with every nonempty set of splits.

    The three rows model the eligible full vertices only. Other rows may
    supply ordinary edges at the columns outside their neighborhoods.
    """
    tested = simultaneous = 0
    for rows in product(range(32), repeat=3):
        N = [0]*8
        for x in range(1, 8):
            N[x] = N[x & (x-1)] | rows[(x & -x).bit_length()-1]
        # R occupies bits 0,1,2. Filter for the final case of A.3.C.
        bad = [set() for _ in range(3)]
        for x in range(1, 8):
            if N[x].bit_count() != x.bit_count()+1:
                continue
            for i in range(3):
                pair = 7 ^ (1 << i)
                if N[x] & pair == pair:
                    bad[i].add(x)
        for mask in range(1, 8):
            choices = [bad[i] for i in range(3) if mask >> i & 1]
            if not all(choices):
                continue
            tested += 1
            simultaneous += len(choices) > 1
            f = [(N[x] & 24).bit_count() - x.bit_count() for x in range(8)]
            if min(f) <= -2:
                x = f.index(min(f))
            else:
                x = 7
                for witnesses in choices:
                    x &= min(witnesses)
                assert f[x] == -1
            seen = set().union(*(set(i for i in range(5) if row >> i & 1)
                                 for j, row in enumerate(rows) if x >> j & 1))
            assert len(seen) <= x.bit_count()+1 < 5
            for i in range(3):
                if mask >> i & 1:
                    assert len(seen & {3, 4, i}) < x.bit_count(), (rows, mask, x)
    assert simultaneous > 0
    print("common deletion cases:", tested, "multiple splits:", simultaneous)


def pairings(active):
    if not active:
        yield ()
        return
    for i in range(1, len(active)):
        for rest in pairings(active[1:i]+active[i+1:]):
            yield ((active[0], active[i]),) + rest


def normalize(word):
    # Canonicalize by first occurrence.
    return tuple(word.index(c) for c in word)


def describe(w):
    left, right = w[:3], w[3:]
    if len(set(left)) == 3:
        return "F", tuple(right.index(c) for c in left)
    i = next((i for i, c in enumerate(left) if left.count(c) == 1), None)
    j = next((j for j, c in enumerate(right) if right.count(c) == 1), None)
    if i is None:
        return ("A" if j is None else "D"), (i, j)
    if j is None:
        return "C", (i, j)
    return ("B" if len(set(w)) == 2 else "E"), (i, j)


def switch_options(w, a, b):
    active = tuple(i for i, c in enumerate(w) if c in (a, b))
    for pairs in pairings(active):
        results = set()
        for flip in product((False, True), repeat=len(pairs)):
            new = list(w)
            for change, pair in zip(flip, pairs):
                if change:
                    for pos in pair:
                        new[pos] = a+b-new[pos]
            results.add(normalize(new))
        yield results


def check_one_free():
    """B.6 with position 2 free and the identity as initial rainbow.

    Try every exception to B availability. Close downward under necessary
    two-color switches for all possible pairings, including a fresh color.
    """
    words = {normalize(w) for w in product(range(3), repeat=6)
             if all(w.count(c) % 2 == 0 for c in set(w))}
    assert len(words) == 31
    options = {w: [list(switch_options(w, a, b))
                   for a, b in combinations(sorted(set(w)) + [6], 2)]
               for w in words}
    for exception in (None, 0, 1):
        def candidate(w):
            kind, p = describe(w)
            if kind == "F":
                return sum(x > y for x, y in combinations(p, 2)) % 2 == 0
            if kind == "B":
                return p == (2, exception)
            if kind == "D":
                return p[1] == 2
            if kind == "E":
                return p not in {(1, 0), (0, 1)}
            return True

        family = {w for w in words if candidate(w)}
        while True:
            smaller = {w for w in family if all(
                any(orbit <= family for orbit in choices) for choices in options[w])}
            if smaller == family:
                break
            family = smaller
        assert (0, 1, 2, 0, 1, 2) not in family
    print("one free position: identity rainbow eliminated in all 3 cases")


if __name__ == "__main__":
    small_degree_lists(3)
    small_degree_lists(4)
    common_deletion()
    check_one_free()
