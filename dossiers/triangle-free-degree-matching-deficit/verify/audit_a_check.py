"""Cold audit. Run with python verify/audit_a_check.py (standard library)."""

from functools import lru_cache
from itertools import combinations, product
from math import comb


def cuts_certify(r, d, edge_limit):
    """Every edge gives two units of flow in the bipartite double cover.

    The weighted network has one left and one right copy of each class.
    End arcs have capacity d*r[i]. Cross arcs have capacity r[i]*r[j]
    for consecutive indices. For fixed source-side left classes, each
    right class can independently choose the cheaper side of the cut.
    """
    for mask in (31, *range(31)):
        left = [size if mask >> i & 1 else 0 for i, size in enumerate(r)]
        cut = d * (sum(r) - sum(left))
        if cut >= 2 * edge_limit + 2:
            continue
        cut += sum(size * min(d, left[i - 1] + left[(i + 1) % 5])
                   for i, size in enumerate(r))
        if cut // 2 <= edge_limit:
            return True
    return False


def test_order(r, d, m):
    assert sum(r) == 2 * m + 1
    bound = d * m + m - d + 1
    # Test the stability bound on every sampled even-degree host with two
    # vertices per class. This also covers its non-deletable subgraphs.
    if d % 2 == 0 and min(r) >= 2:
        bound = d * m + 1
    assert cuts_certify(r, d, bound), (r, d, m, bound)


def small_pentagons():
    cases = 0
    # Exhaust all ordered class sizes up to dihedral symmetry, including
    # empty classes. Select all four residues and the top two odd orders.
    for d in range(20, 24):
        z = (5 * ((d + 1) // 2)) // 2
        for m in (z - 2, z - 1):
            n = 2 * m + 1
            ordered_count = 0
            # Stars and bars with a first part of minimum size.
            for a in range(n // 5 + 1):
                for b in range(a, n - 4 * a + 1):
                    for c in range(a, n - 3 * a - b + 1):
                        for e in range(a, n - 2 * a - b - c + 1):
                            r = (a, b, c, e, n - a - b - c - e)
                            orbit = {seq[k:] + seq[:k] for seq in (r, r[::-1])
                                     for k in range(5)}
                            if r != min(orbit):
                                continue
                            test_order(r, d, m)
                            cases += 1
                            ordered_count += len(orbit)
            assert ordered_count == comb(n + 4, 4)
    return cases


def large_pentagons():
    cases = 0
    for base in (10**12, 10**30):
        for d in range(base, base + 4):
            z = (5 * ((d + 1) // 2)) // 2
            for m in range(z - 3, z):
                middle = d // 2
                for offsets in product(range(-2, 3), repeat=4):
                    first = tuple(middle + j for j in offsets)
                    test_order(first + (2 * m + 1 - sum(first),), d, m)
                    cases += 1
    return cases


def uniform_margins():
    # Each tuple is a positive multiple of a required lower bound for
    # a strict margin, after using 4t <= d+1, 2q = d and d = p*p.
    # Check the value and linear coefficient after translating p by 10^6.
    margins = {
        "two disjoint internal edges": (1, -24, -1),
        "mixed vertex and internal edge": (1, -44, -3),
        "two mixed vertices in O": (1, -20, 3),
        "three mixed vertices in E": (1, -30, -3),
        "full-degree witness on both sides": (1, -88, -3),
        "shortest odd cycle has length below seven": (2, -14, -3),
        "core vertices have both large indices": (9, -4420, 0),
        "three units per packed cycle exceed budget": (1, -1860, 0),
        "a deficit of 620p forces a label": (2, -3910, 0),
        "two deficits of 620p force compatible labels": (1, -3428, 0),
        "remaining budget excludes a second unlabeled vertex": (3, -3240, 0),
        "remaining budget excludes an incompatible edge": (2, -3180, 0),
        "no large index gives degree below q": (1, -48, 0),
        "neighborhood overlap in U0": (3, -4860, 0),
        "shared large class meets the other neighborhood": (1, -15720, 0),
        "equal labels cannot carry the endpoint degree sum": (1, -648, 0),
        "R0 exceeds remaining deficit": (1, -1248, 0),
        "three negative units in E": (1, -900, 0),
        "two negative units in O": (1, -600, 0),
    }
    p = 10**6
    for label, (a, b, c) in margins.items():
        assert a > 0 and 2*a*p + b >= 0 and a*p*p + b*p + c > 0, label
    return len(margins)


def check_one_graph(adj):
    full = (1 << len(adj)) - 1

    @lru_cache(None)
    def matching(mask):
        if not mask:
            return 0
        low = mask & -mask
        rest = mask ^ low
        best = matching(rest)
        neighbors = adj[low.bit_length() - 1] & rest
        while neighbors:
            partner = neighbors & -neighbors
            best = max(best, 1 + matching(rest ^ partner))
            neighbors ^= partner
        return best

    value = matching(full)
    after = [matching(full ^ (1 << v)) for v in range(len(adj))]
    assert all(value - x in (0, 1) for x in after)
    if value - 1 in after:
        return
    unseen = full
    while unseen:
        frontier = unseen & -unseen
        component = 0
        while frontier:
            low = frontier & -frontier
            component |= low
            frontier = (frontier | adj[low.bit_length() - 1]) & ~component
        assert component.bit_count() == 2 * matching(component) + 1, adj
        unseen ^= component


def small_matching_reductions():
    total = 0
    for n in range(7):
        pairs = tuple(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            adj = [0] * n
            for i, (a, b) in enumerate(pairs):
                if mask >> i & 1:
                    adj[a] |= 1 << b
                    adj[b] |= 1 << a
            check_one_graph(adj)
            total += 1
    assert total == sum(2 ** comb(n, 2) for n in range(7))
    return total


if __name__ == "__main__":
    print("Uniform square-root margin certificates:", uniform_margins())
    print("Matching reductions on labeled graphs:", small_matching_reductions())
    print("Small five-class cut certificates:", small_pentagons())
    print("Large five-class cut certificates:", large_pentagons())
