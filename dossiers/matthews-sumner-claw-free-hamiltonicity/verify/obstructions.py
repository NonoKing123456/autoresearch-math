"""Verify the finite obstruction certificates of Appendix C, using raw leaves."""

from collections import Counter
from itertools import combinations
from check_note import NOTE, require

F = ((1, 2), (1, 6), (2, 3), (2, 7), (3, 4), (3, 8), (4, 9), (6, 8),
     (6, 9), (7, 9))
PETERSEN = F + ((0, 5), (0, 1), (0, 4), (5, 7), (5, 8))
FRAGMENT = (1, 2, 3, 4, 6, 7, 8, 9)


def graph(n, edges):
    rows = [0] * n
    for a, b in edges:
        assert a != b and not rows[a] & (1 << b)
        rows[a] |= 1 << b
        rows[b] |= 1 << a
    return rows


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def comp(rows, active):
    reached = frontier = active & -active
    while frontier:
        neighbors = 0
        for i in bits(frontier):
            neighbors |= rows[i]
        frontier = neighbors & active & ~reached
        reached |= frontier
    return reached


def nontrivial_cut(rows):
    full = (1 << len(rows)) - 1
    return min(sum((rows[i] & ~shore).bit_count() for i in bits(shore))
               for shore in range(1, full, 2) if 2 <= shore.bit_count() <= len(rows) - 2)


def cycle_profile(rows):
    """Count unoriented simple cycles by size, and those whose complement is independent."""
    counts = Counter()
    dominating = Counter()
    full = (1 << len(rows)) - 1

    def visit(start, first, last, used):
        if last > first and rows[last] & (1 << start):
            size = used.bit_count()
            counts[size] += 1
            missing = full ^ used
            if all(not (rows[v] & missing) for v in bits(missing)):
                dominating[size] += 1
        for v in bits(rows[last] & ~used & ~((1 << (start + 1)) - 1)):
            visit(start, first, v, used | (1 << v))

    for start, row in enumerate(rows):
        for first in bits(row & ~((1 << (start + 1)) - 1)):
            visit(start, first, first, (1 << start) | (1 << first))
    return counts, dominating


def petersen_trials():
    rows = graph(10, PETERSEN)
    listed = NOTE.split("**Sharpness.**", 1)[1].split("~~~text\n", 1)[1].split("\n~~~", 1)[0]
    assert sorted(listed.split()) == sorted(str(x) + str(y) for x, y in PETERSEN)
    assert nontrivial_cut(rows) >= 4
    cycles, covers = cycle_profile(rows)
    assert max(cycles) == max(covers) == 9
    assert collapsible_support(rows) is None
    for mask in range(1, 1 << len(rows)):
        support = tuple(bits(mask))
        if len(support) < 3 or any((rows[i] & mask).bit_count() < 2 for i in support):
            continue
        assert direct_parities(rows, support) < 1 << (len(support) - 1)
    triples = []
    for es in combinations(PETERSEN, 3):
        ends = {v for e in es for v in e}
        if len(ends) == 6 and sum(a in ends and b in ends for a, b in PETERSEN) == 3:
            triples.append(es)
    assert ((1, 2), (4, 9), (5, 8)) in triples
    print("Petersen is reduced; induced three-edge matchings", len(triples), "example", triples[0])
    trials = Counter()
    for triple in combinations(range(10), 3):
        s = set(triple)
        a = sum(x in s and y in s for x, y in PETERSEN)
        if a > 1:
            continue
        core = [e for e in PETERSEN if s.isdisjoint(e)]
        keep = 1023 ^ sum(1 << x for x in s)
        success = False
        for edges in combinations(core, 6):
            if comp(graph(10, edges), keep) != keep:
                continue
            if comp(graph(10, set(PETERSEN).difference(edges)), 1023) == 1023:
                success = True
                break
        trials[a, success] += 1
    print("Petersen Appendix B tree trials (internal edges, success)", sorted(trials.items()))
    assert trials == {(0, False): 30, (1, False): 60}


def has_k33_minus_edge(rows):
    # a,b require three common neighbors. A third vertex needs two of those three.
    for a, b in combinations(range(len(rows)), 2):
        common = rows[a] & rows[b]
        if common.bit_count() >= 3 and any(
                (common & row).bit_count() >= 2 for c, row in enumerate(rows) if c not in (a, b)):
            return True
    return False


def isomorphic(left, right):
    """Find a bijection preserving edges and nonedges by individualizing vertices."""
    domains = [sum(1 << j for j, r in enumerate(right) if row.bit_count() == r.bit_count())
               for row in left]

    def extend(free, choices):
        if not free:
            return True
        x = min(bits(free), key=lambda i: choices[i].bit_count())
        rest = free ^ (1 << x)
        for y in bits(choices[x]):
            after = choices.copy()
            for v in bits(rest):
                allowed = right[y] if left[x] & (1 << v) else ~(right[y] | (1 << y))
                after[v] &= allowed
            if extend(rest, after):
                return True
        return False

    return len(left) == len(right) and extend((1 << len(left)) - 1, domains)


def collapsible_on(rows):
    """For each even prescription, enumerate its full coset of the cycle space."""
    n = len(rows)
    full = (1 << n) - 1
    order = [0]
    parent = {0: None}
    for v in order:
        for w in bits(rows[v]):
            if w not in parent:
                parent[w] = v
                order.append(w)
    if len(order) != n:
        return False
    tree = [(parent[v], v) for v in order[1:]]
    tree_set = {tuple(sorted(e)) for e in tree}
    chords = [(i, j) for i in range(n) for j in bits(rows[i]) if j > i and (i, j) not in tree_set]
    root_path = [0] * n
    for j, (a, b) in enumerate(tree):
        root_path[b] = root_path[a] | (1 << j)
    cycles = [0]
    for j, (a, b) in enumerate(chords, n-1):
        basis = root_path[a] ^ root_path[b] ^ (1 << j)
        cycles += [mask ^ basis for mask in cycles]
    incidence = [0] * n
    endpoints = []
    for j, (a, b) in enumerate(tree + chords):
        incidence[a] |= 1 << j
        incidence[b] |= 1 << j
        endpoints.append((1 << a) | (1 << b))

    def spanning(mask):
        if mask.bit_count() < n-1 or any(not row & mask for row in incidence):
            return False
        reached = frontier = 1
        while frontier:
            adjacent = 0
            for i in bits(frontier):
                adjacent |= incidence[i]
            following = 0
            for j in bits(adjacent & mask):
                following |= endpoints[j]
            mask &= ~adjacent
            frontier = following & ~reached
            reached |= frontier
        return reached == full

    for size in range(0, n+1, 2):
        for prescribed in combinations(range(n), size):
            representative = 0
            for v in prescribed:
                representative ^= root_path[v]
            if not any(spanning(representative ^ c) for c in cycles):
                return False
    return True


def collapsible_support(rows):
    # A nontrivial collapsible support in a simple graph has minimum degree two.
    # Extra induced edges preserve all of its connected parity witnesses.
    for size in range(3, len(rows)+1):
        for support in combinations(range(len(rows)), size):
            mask = sum(1 << i for i in support)
            if any((rows[i] & mask).bit_count() < 2 for i in support):
                continue
            induced = [sum(1 << j for j, b in enumerate(support) if rows[a] & (1 << b))
                       for a in support]
            if collapsible_on(induced):
                return support
    return None


def direct_parities(rows, support):
    """Independent certificate check by deleting edges; no cycle basis or prescribed joins."""
    edges = [(i, j) for i, j in combinations(support, 2) if rows[i] & (1 << j)]
    attained = set()
    full = sum(1 << v for v in support)
    graph_rows = [r & full if full & (1 << i) else 0 for i, r in enumerate(rows)]
    all_odd = sum(1 << i for i in support if graph_rows[i].bit_count() % 2)
    for num_deleted in range(len(edges)-len(support)+2):
        for removed in combinations(edges, num_deleted):
            sub = graph_rows.copy()
            odd = all_odd
            for a, b in removed:
                sub[a] ^= 1 << b
                sub[b] ^= 1 << a
                odd ^= (1 << a) | (1 << b)
            if odd not in attained and comp(sub, full) == full:
                attained.add(odd)
        if len(attained) == 1 << (len(support) - 1):
            return len(attained)
    return len(attained)


def signature(rows):
    return tuple(sorted((r.bit_count(), tuple(sorted(rows[j].bit_count() for j in bits(r))))
                        for r in rows))


def verify_representatives(leaves):
    if not __debug__:
        raise RuntimeError("Run without -O")
    block = NOTE.split("~~~text\nsub ", 1)[1].split("\n~~~", 1)[0]
    representatives = {}
    counts = Counter()
    seen = Counter()
    for line in ("sub " + block).splitlines():
        kind, mask, *fields = line.split()
        mask = int(mask)
        rows = tuple(map(int, fields))
        n = len(rows)
        require(0 < mask < 1 << n, line)
        require(all(0 <= r < 1 << n and not r >> i & 1 and
                    all(rows[j] >> i & 1 for j in bits(r))
                    for i, r in enumerate(rows)), line)
        support = tuple(bits(mask))
        if kind == "cut":
            require(2 <= len(support) <= n-2 and
                    sum((rows[i] & ~mask).bit_count() for i in support) < 4, line)
            counts[0] += 1
        else:
            require(kind == "sub" and len(support) >= 3 and nontrivial_cut(rows) >= 4, line)
            require(direct_parities(rows, support) == 1 << (len(support)-1), line)
            counts[len(support)] += 1
        bucket = representatives.setdefault(signature(rows), [])
        require(not any(isomorphic(rows, prior) for prior in bucket), "duplicate class")
        bucket.append(rows)
    require(counts == {0:1, 7:12, 8:1, 9:9, 10:4, 11:2, 12:1}, counts)
    profile = Counter()
    complete_degrees = 0
    for _, u, rows in leaves:
        if any(row.bit_count() < 4 and not u >> i & 1 for i, row in enumerate(rows)):
            continue
        complete_degrees += 1
        if has_k33_minus_edge(rows):
            continue
        n = len(rows)
        profile[n, 4*n-sum(r.bit_count() for r in rows)] += 1
        match = next((rep for rep in representatives.get(signature(rows), ())
                      if isomorphic(rows, rep)), None)
        require(match is not None, ("unclassified graph", rows))
        seen[match] += 1
    require(complete_degrees == 11676 and len(seen) == 30, (complete_degrees, len(seen)))
    require(profile == {(10,10):33, (11,10):600, (12,10):2265,
                        (12,12):149, (13,10):22}, profile)
    print("Saturated leaves", complete_degrees, "after exclusion", sum(profile.values()))
    print("Classes by support size (zero denotes a small cut)", sorted(counts.items()))
    petersen_trials()
