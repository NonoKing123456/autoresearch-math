"""Verify the leading simplicity losses in Sections 2 and 4 using owner patterns."""

from collections import Counter
from itertools import combinations


def matchings(positions):
    if not positions:
        yield ()
        return
    a, *rest = positions
    for i, b in enumerate(rest):
        for tail in matchings(rest[:i] + rest[i+1:]):
            yield ((a, b),) + tail


def patterns(owners=(), outside=0):
    # Owners 0,1,2 are fixed. Label others in order of first appearance.
    if len(owners) == 6:
        yield owners, outside
        return
    for v in range(4 + outside):
        yield from patterns(owners + (v,), outside + (v == 3 + outside))


def defect(edges):
    if any(u == v for u, v in edges):
        return "loop"
    if len(set(tuple(sorted(e)) for e in edges)) != len(edges):
        return "parallel"
    return None


def check(d):
    origins = (0, 0, 1, 1, 2, 2)
    triangle = ((0, 1), (1, 2), (2, 0))
    # For m=1 each fixed internal pair has probability 1/N + O(N^-2).
    # At leading order the four sampled owners are distinct outside owners.
    internal = Counter()
    for i, j in combinations(range(6), 2):
        other = [origins[h] for h in range(6) if h not in (i, j)]
        edges = [(origins[i], origins[j])] + list(zip(other, range(3, 7)))
        internal[defect(edges)] += 1
        for pairs in matchings(range(3, 7)):
            assert defect(triangle + pairs) is None
    assert internal == {None: 12, "loop": 3}

    # A pattern with h outside owners has (n-3)_h labelings, multiplied
    # by the product of falling factorials for its ordered stub choices.
    # After division by (N-6)_6 only h=5,6 can affect the 1/N loss.
    cases = []
    for owners, h in patterns():
        if h < 5:
            continue
        remaining = [d-2]*3 + [d]*h
        choices = 1
        for v in owners:
            choices *= remaining[v]
            remaining[v] -= 1
        weight, rem = divmod(choices, d**h)
        assert not rem
        cases.append((owners, h, remaining, weight))

    for repair in matchings(range(6)):
        original, forced = Counter(), Counter()
        for owners, h, residual, weight in cases:
            old = tuple(zip(origins, owners))
            new = triangle + tuple((owners[i], owners[j]) for i, j in repair)
            for counts, added in ((original, old), (forced, new)):
                kind = defect(added)
                if kind:
                    assert h == 5
                    counts[kind] += weight
                elif h == 6:
                    # Count all possible residual stub pairs duplicating an edge.
                    counts["conflict"] += weight * sum(
                        residual[u] * residual[v] for u, v in added
                    )
        assert original == {"loop": 6*(d-2), "parallel": 3*(d-1),
                            "conflict": 6*(d-2)*(d-1)}
        assert forced == {"loop": 3*(d-1), "conflict": 3*((d-2)**2 + (d-1)**2)}
        difference = internal["loop"] + sum(original.values()) - sum(forced.values())
        assert difference == 6*(d-2)
        # Relative correction to the triangle mean in units 1/N.
        assert difference + sum((1, 3, 5)) - d*sum(range(3)) == 3*(d-1)


if __name__ == "__main__":
    for degree in (3, 4, 5, 7, 12, 100):
        check(degree)
    print("Triangle losses and mean bias passed for 6 degrees and all 15 rematchings.")
