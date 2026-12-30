"""Cold audit of the counting, rigidity, and deletion arguments (Python 3.10+)."""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial, isqrt
from random import Random


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def add(rows, u, v):
    rows[u] |= 1 << v
    rows[v] |= 1 << u


def remove(rows, u, v):
    rows[u] &= ~(1 << v)
    rows[v] &= ~(1 << u)


def canonical_key(rows):
    """Minimize the upper triangle over all orders of nondecreasing degree."""
    groups = {}
    for v, row in enumerate(rows):
        groups.setdefault(row.bit_count(), []).append(v)
    orders = product(*(permutations(groups[d]) for d in sorted(groups)))
    keys = []
    for blocks in orders:
        order = sum(blocks, ())
        keys.append(tuple((rows[u] >> v) & 1 for u, v in combinations(order, 2)))
    return min(keys)


def small_graphs():
    # Every triangle-free graph arises by adjoining a vertex with independent
    # neighborhood to some representative of the preceding order.
    level = [[]]
    yield from level
    for n in range(1, 8):
        new = {}
        for rows in level:
            for neighbors in range(1 << (n - 1)):
                if any(rows[u] & neighbors for u in bits(neighbors)):
                    continue
                graph = rows + [0]
                for u in bits(neighbors):
                    add(graph, u, n - 1)
                new.setdefault(canonical_key(graph), graph)
        level = list(new.values())
        yield from level


def maximal_independent_sets(graph, universe):
    """Pivoted Bron-Kerbosch on the complement, restricted to universe."""
    compatible = [universe & ~(row | (1 << u)) for u, row in enumerate(graph)]

    def visit(chosen, possible, excluded):
        if not possible:
            if not excluded:
                yield chosen
            return
        pivot = max(bits(possible | excluded),
                    key=lambda u: (possible & compatible[u]).bit_count())
        for u in bits(possible & ~compatible[pivot]):
            bit = 1 << u
            yield from visit(chosen | bit, possible & compatible[u],
                             excluded & compatible[u])
            possible ^= bit
            excluded |= bit

    yield from visit(0, universe, 0)


def count_independent_dominating_sets(graph):
    return sum(1 for _ in maximal_independent_sets(graph, (1 << len(graph)) - 1))


def check_matching_bound():
    tested = 0
    for rows in small_graphs():
        n = len(rows)
        m = 0
        direct_count = 0
        for mask in range(1 << n):
            degrees = [(row & mask).bit_count() for row in rows]
            inside = [v for v in range(n) if mask & (1 << v)]
            if all(degrees[v] == 1 for v in inside):
                m = max(m, len(inside) // 2)
            if all((degrees[v] == 0) == bool(mask & (1 << v)) for v in range(n)):
                direct_count += 1
        assert direct_count == count_independent_dominating_sets(rows)
        assert direct_count * 5**(n - 2*m) <= 2**m * 7**(n - 2*m)
        tested += 1
    assert tested == 173
    print(f"Matching bound and independent count verified on {tested} graphs up to isomorphism.")


def extremal_graph(s):
    graph = [0] * (4*s)
    for u, v in combinations(range(4*s), 2):
        # Labels have the form (index, copy, side).
        i, copy_u, side_u = u // 4, u // 2 % 2, u % 2
        j, copy_v, side_v = v // 4, v // 2 % 2, v % 2
        if (copy_u == copy_v and side_u != side_v and i != j
                or copy_u != copy_v and i == j):
            add(graph, u, v)
    return graph


def completions(required, allowed, minimum):
    """Enumerate all triangle-free completions satisfying the degree bound."""
    while True:
        # A forced common neighbor forbids an edge.
        for u, row in enumerate(required):
            for v in bits(allowed[u] >> (u + 1)):
                v += u + 1
                if row & required[v]:
                    if row & (1 << v):
                        return
                    remove(allowed, u, v)
        changed = False
        for u, row in enumerate(allowed):
            if row.bit_count() < minimum:
                return
            if row.bit_count() == minimum and row != required[u]:
                for v in bits(row & ~required[u]):
                    add(required, u, v)
                changed = True
        if not changed:
            break

    # Endpoints of a required edge need disjoint open neighborhoods.
    for u, row in enumerate(required):
        for v in bits(row):
            if (allowed[u] | allowed[v]).bit_count() < 2 * minimum:
                return

    for u, row in enumerate(allowed):
        undecided = row & ~required[u]
        if undecided:
            v = next(bits(undecided))
            with_edge = required.copy()
            add(with_edge, u, v)
            yield from completions(with_edge, allowed.copy(), minimum)
            remove(allowed, u, v)
            yield from completions(required, allowed, minimum)
            return
    yield required


def check_rigidity(s):
    expected = extremal_graph(s)
    vertices = range(4*s)
    full = (1 << (4*s)) - 1

    types = models = 0
    # Up to relabeling, the intersection consists of shared edges and single
    # vertices. Each single vertex must have a private partner in each support.
    for shared in range(s+1):
        for singles in range(s-shared+1):
            overlap = 2*shared + singles
            if overlap in (0, 2*s):
                continue
            types += 1
            required = [0] * (4*s)
            allowed = [full ^ (1 << v) for v in vertices]
            common = list(range(overlap))
            for start in (overlap, 2*s):
                private = list(range(start, start + 2*s-overlap))
                pairs = set(zip(common[:2*shared:2], common[1:2*shared:2]))
                pairs.update(zip(common[2*shared:], private[:singles]))
                pairs.update(zip(private[singles::2], private[singles+1::2]))
                for u, v in combinations(common + private, 2):
                    if (u, v) in pairs:
                        add(required, u, v)
                    else:
                        remove(allowed, u, v)

            # Keep all labelings outside the two supports. Test the explicit
            # isomorphism only after finding a completion.
            outside = sum(1 << v for v in range(4*s-overlap, 4*s))
            for graph in completions(required, allowed, s+1):
                assert (shared, singles) == (0, s), (s, shared, singles)
                order = []
                for i in common:
                    d, = bits(outside & ~graph[i])
                    order.extend((i, d, s+i, 2*s+i))
                assert sorted(order) == list(vertices)
                for i, u in enumerate(order):
                    assert graph[u] == sum(1 << order[j] for j in bits(expected[i]))
                models += 1
    assert types == (s+1)*(s+2)//2 - 2
    assert models == factorial(s)
    print(f"s={s}: overlap types={types}, completions={models}, counterexamples=0.")


def planted_bipartite(s, defect, rng):
    """Keep an induced matching and vary the graph outside its endpoints."""
    m = s - defect
    half = 2*s
    width = half - m
    graph = [0] * (4*s)
    for i in range(half):
        for j in range(half):
            if max(i, j) < m:
                edge = i == j
            elif min(i, j) < m:
                # With a defect, one vertex on either side misses the support.
                edge = defect == 0 or max(i, j) != m
            else:
                edge = (i == m or j == m or (i-j) % width <= defect
                        or rng.randrange(3) == 0)
            if edge:
                add(graph, i, half+j)
    return graph


def induced_supports(graph, minimum):
    """Build matchings in increasing order of their smaller edge endpoints."""
    def extend(chosen, available):
        if chosen.bit_count() >= 2*minimum:
            yield chosen
        while available:
            u = next(bits(available))
            available ^= 1 << u
            for v in bits(graph[u] & available):
                edge = (1 << u) | (1 << v)
                yield from extend(chosen | edge, available & ~(graph[u] | graph[v]))

    return list(extend(0, (1 << len(graph)) - 1))


def deletion_record(graph, membership, threshold):
    remaining = (1 << len(graph)) - 1
    record = 0
    while remaining:
        u = max(bits(remaining), key=lambda v: (graph[v] & remaining).bit_count())
        if (graph[u] & remaining).bit_count() <= threshold:
            break
        remaining ^= 1 << u
        if membership & (1 << u):
            record |= 1 << u
            remaining &= ~graph[u]
    return record, remaining


def check_deletion(graph, s, threshold, max_sets=None):
    full = (1 << len(graph)) - 1
    assert min(row.bit_count() for row in graph) >= s+1
    assert all(not (row & graph[v]) for row in graph for v in bits(row))
    supports = induced_supports(graph, s-1)
    assert supports and len(set(supports)) == len(supports)
    for x in supports:
        m = x.bit_count() // 2
        assert m <= s and all((graph[v] & x).bit_count() == 1 for v in bits(x))
        deficits = [m - (graph[v] & x).bit_count() for v in bits(full ^ x)]
        assert min(deficits) >= 0 and sum(deficits) <= 2*m*(s-m)

    # A shared edge guarantees |X union Y| <= 2s even at these small orders.
    # Audit this implication without assuming the asymptotic class dichotomy.
    neighbors = {}
    low = {}
    for y in supports:
        family = []
        for x in supports:
            overlap = x & y
            if any(graph[v] & overlap for v in bits(overlap)):
                assert (x | y).bit_count() <= 2*s
                family.append(x)
        neighbors[y] = family
        # Here Y has s or s-1 edges, so |X minus Y| <= 2.
        low[y] = sum(1 << v for v, row in enumerate(graph)
                     if (row & y).bit_count() <= threshold+2)

    records = {}
    by_representative = {}
    if max_sets is None:
        max_sets = list(maximal_independent_sets(graph, full))
    for chosen in max_sets:
        record, remaining = deletion_record(graph, chosen, threshold)
        if record not in records:
            assert deletion_record(graph, record, threshold) == (record, remaining)
            assert record.bit_count() * (threshold+2) <= len(graph)-remaining.bit_count()
            assert all(not (graph[v] & remaining) for v in bits(record))
            if any(graph[v] & remaining for v in bits(remaining)):
                assert remaining.bit_count() <= 2*s+2*threshold-2
            witnesses = {x for y in supports if not (y & ~remaining)
                         for x in neighbors[y]}
            residual_sets = set(maximal_independent_sets(graph, remaining))
            records[record] = remaining, witnesses, residual_sets
        old_remaining, witnesses, residual_sets = records[record]
        assert old_remaining == remaining
        assert chosen == record | (chosen & remaining)
        assert chosen & remaining in residual_sets
        for x in witnesses:
            assert not (chosen & ~low[x])
            by_representative.setdefault(x, {}).setdefault(record, set()).add(chosen)

    multiple_records = 0
    for x, groups in by_representative.items():
        covered = set().union(*groups.values())
        assert covered <= set(maximal_independent_sets(graph, low[x]))
        multiple_records += len(groups) > 1
    return len(max_sets), multiple_records


def check_record_aggregation():
    rng = Random(983057)
    cases = sets = multiple = 0
    for s in range(3, 8):
        for graph in (extremal_graph(s), planted_bipartite(s, 0, rng),
                      planted_bipartite(s, 1, rng)):
            for _ in range(3):
                order = list(range(4*s))
                rng.shuffle(order)
                relabeled = [sum(1 << j for j, v in enumerate(order)
                                 if graph[u] & (1 << v)) for u in order]
                all_sets = list(maximal_independent_sets(relabeled, (1 << (4*s))-1))
                for threshold in (1, 1+isqrt(s-1)):
                    count, pooled = check_deletion(relabeled, s, threshold, all_sets)
                    cases += 1
                    sets += count
                    multiple += pooled
    assert multiple > 0
    print(f"Deletion replay and support coverage: {cases} cases, {sets} set runs, "
          f"{multiple} supports covering multiple records.")


def check_constants():
    b = Fraction(7, 5)
    assert b**-1 + b**-4 == Fraction(2340, 2401) < 1
    assert b**-2 + b**-3 < 1
    assert 2*b**-3 + b**-4 == Fraction(2375, 2401) < 1
    assert Fraction(3, 996) < Fraction(1, 200)
    assert b**201 < (2*Fraction(99, 100))**100
    assert 2 + 2*Fraction(99, 100) + Fraction(1, 100) == Fraction(399, 100)


if __name__ == "__main__":
    check_constants()
    check_record_aggregation()
    check_matching_bound()
    for size in range(3, 6):
        check_rigidity(size)
    for size in range(3, 16):
        graph = extremal_graph(size)
        assert all(row.bit_count() == size+1 for row in graph)
        assert all(not (row & graph[v]) for row in graph for v in bits(row))
        actual = count_independent_dominating_sets(graph)
        assert actual == 4*2**size + size*size - 5*size - 4, (size, actual)
    print("Direct independent-domination counts match the formula for s=3 through 15.")
