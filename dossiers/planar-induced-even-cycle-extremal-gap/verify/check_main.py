"""Finite sanity checks for PROOF_NOTE.md. Run with Python 3.10+."""

from itertools import combinations, combinations_with_replacement, product
from math import prod
from random import Random


def induced_cycles(adj, length):
    """Generate each chordless cycle once, starting at its minimum vertex."""
    for root in range(len(adj)):
        larger = ((1 << len(adj)) - 1) ^ ((1 << (root + 1)) - 1)

        def extend(path, available):
            # Available vertices avoid the internal vertices before the tip.
            choices = adj[path[-1]] & available
            if len(path) == length - 1:
                choices &= adj[root]
            elif len(path) >= 2:
                choices &= ~adj[root]
            while choices:
                bit = choices & -choices
                choices ^= bit
                v = bit.bit_length() - 1
                if len(path) == length - 1:
                    if v > path[1]:
                        yield path + (v,)
                else:
                    rest = available ^ bit
                    if len(path) >= 2:
                        rest &= ~adj[path[-1]]
                    yield from extend(path + (v,), rest)

        yield from extend((root,), larger)


def classes(sizes):
    first = len(sizes)
    parts = []
    for size in sizes:
        parts.append(tuple(range(first, first + size)))
        first += size
    return parts


def check(parts, inside, cross, exceptions=()):
    k = len(parts)
    base = 1 + parts[-1][-1]
    adj = [0] * (base + len(exceptions))
    owner = {x: i for i, part in enumerate(parts) for x in part}

    def add(u, v):
        adj[u] |= 1 << v
        adj[v] |= 1 << u

    for x, i in owner.items():
        add(x, i)
        add(x, (i + 1) % k)
    for u, v in (*inside, *cross):
        add(u, v)
    for x, neighbors in enumerate(exceptions, base):
        for y in neighbors:
            add(x, y)

    trans = extra = 0
    for cycle in induced_cycles(adj, 2 * k):
        chosen = set(cycle)
        if all(i in chosen and len(chosen.intersection(part)) == 1
               for i, part in enumerate(parts)):
            trans += 1
        else:
            extra += 1
            r = sum(x in chosen and i in chosen and (i + 1) % k in chosen
                    for x, i in owner.items())
            assert r <= k - (2 if exceptions else 3), (cycle, r, adj)
    if not exceptions:
        expected = sum(all(u not in pick or v not in pick for u, v in cross)
                       for pick in product(*parts))
        assert trans == expected, (parts, cross, trans, expected)
        if len(cross) <= 1:
            assert extra == 0, (parts, inside, cross, extra)
    return extra


def subsets(seq):
    for m in range(len(seq) + 1):
        yield from combinations(seq, m)


def exhaustive():
    cases = extras = 0
    for sizes in [(2, 2, 2, 2), (3, 3, 2, 2), (2,) * 5]:
        parts = classes(sizes)
        # On at most three vertices every proper subset of a triangle
        # and both subsets of a single edge give linear forests.
        forests = [[f for f in subsets(list(combinations(p, 2))) if len(f) < len(p)]
                   for p in parts]
        pairs = [e for p, q in combinations(parts, 2) for e in product(p, q)]
        for fs in product(*forests):
            inside = sum(fs, ())
            for cross in [(), *((e,) for e in pairs)]:
                extras += check(parts, inside, cross)
                cases += 1
            if sizes == (2, 2, 2, 2):
                # Noncrossing chords among the two sets of four boundary
                # vertices. Either diagonal may be present on each side.
                faces = []
                for a, b, c, d in zip(*parts):
                    sides = [(a, b), (b, c), (c, d), (d, a)]
                    faces.append([s + diag for s in subsets(sides)
                                  for diag in [(), ((a, c),), ((b, d),)]])
                for left, right in product(*faces):
                    if len(left) + len(right) >= 2:
                        extras += check(parts, inside, left + right)
                        cases += 1
    print(f"Checked {cases} graphs without exceptions, {extras} extra cycles")


def with_exceptions():
    rng = Random(4891)
    cases = extras = 0
    for k in range(4, 8):
        parts = classes([2] * k)
        pairs = [e for p, q in combinations(parts, 2) for e in product(p, q)]
        for _ in range(250):
            inside = [p for p in parts if rng.randrange(2)]
            cross = rng.sample(pairs, rng.randrange(2 * k))
            exceptions = []
            for x in range(3 * k, 3 * k + rng.randint(1, 4)):
                neighbors = rng.sample(range(x), rng.randint(1, 5))
                hubs = sorted(y for y in neighbors if y < k)
                if len(hubs) == 2 and hubs[1] - hubs[0] in (1, k - 1):
                    neighbors.remove(hubs[1])
                exceptions.append(neighbors)
            # The connector bound itself does not need planarity.
            extras += check(parts, inside, cross, exceptions)
            cases += 1
    print(f"Checked {cases} graphs with exceptions, {extras} extra cycles")


def balancing():
    cases = 0
    for k in range(4, 9):
        for b in combinations_with_replacement(range(1, 11), k):
            q, r = divmod(sum(b), k)
            a = (q,) * (k - r) + (q + 1,) * r
            if b != a:
                assert prod(a) - prod(b) >= prod(a[:-2]), (a, b)
            cases += 1
    print(f"Checked {cases} integer products")


if __name__ == "__main__":
    balancing()
    exhaustive()
    with_exceptions()
