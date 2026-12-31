"""Independent checks for Sections 1-5 and 8 using only the standard library.

Run with python verify/audit_a_check.py. No code or state lists are imported
from the proof under review.
"""
from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import factorial
from random import Random


def bits(xs):
    return sum(1 << x for x in xs)


def burnside():
    """Fixed words of a permutation use only fixed two-subsets at each step."""
    fixed_sets = Counter()
    for perm in permutations(range(6)):
        fixed = tuple(bits((i, j)) for i, j in combinations(range(6), 2)
                      if {perm[i], perm[j]} == {i, j})
        fixed_sets[fixed] += 1
    counts = [0] * 10
    for choices, weight in fixed_sets.items():
        dist = [1] + [0] * 63
        for n in range(1, 10):
            dist = [sum(dist[x ^ label] for label in choices) for x in range(64)]
            counts[n] += weight * dist[63 if n % 2 else 0]
    expected = [10, 56, 701, 8421, 119610, 1718536]
    assert counts[4:] == [factorial(6) * size for size in expected]
    print("Burnside orbit counts", expected)


def universe(n):
    columns = [c for c in range(1 << n) if c.bit_count() % 2 == n % 2]
    return [s for s in combinations_with_replacement(columns, 6)
            if sum(c.bit_count() for c in s) == 2*n
            and all(sum(c >> j & 1 for c in s) == 2 for j in range(n))]


def cap_relation(vertices, terminal_edges):
    """At each vertex choose exactly one incident edge for one matching.

    An edge ID repeated in terminal_edges is a wire with two free ends.
    """
    edge_count = max(e for edges in [*vertices, terminal_edges] for e in edges) + 1
    full = (1 << edge_count) - 1
    matchings = [m for m in range(full + 1)
                 if all((m & bits(edges)).bit_count() == 1 for edges in vertices)]
    relation = set()

    def extend(start, singles, doubles, boundary):
        if len(boundary) == 6:
            if doubles == full:
                relation.add(tuple(sorted(boundary)))
            return
        for i in range(start, len(matchings)):
            m = matchings[i]
            if m & doubles:
                continue
            column = bits(j for j, edge in enumerate(terminal_edges) if m >> edge & 1)
            extend(i, singles ^ m, doubles | (singles & m), boundary + [column])

    extend(0, 0, 0, [])
    return frozenset(relation)


def reorder(s, perm):
    return tuple(sorted(bits(j for j, old in enumerate(perm) if c >> old & 1) for c in s))


def relabelings(relation, n):
    return {frozenset(reorder(s, p) for s in relation) for p in permutations(range(n))}


@cache
def pair_partitions(items):
    if not items:
        return ((),)
    return tuple(((items[0], items[k]),) + tail for k in range(1, len(items))
                 for tail in pair_partitions(items[1:k] + items[k+1:]))


@cache
def outcomes(a, b):
    """Use all subsets of paths, including the last path and the empty set."""
    positions = tuple(i for i in range((a ^ b).bit_length()) if (a ^ b) >> i & 1)
    result = []
    for paths in pair_partitions(positions):
        values = set()
        for selected in product((False, True), repeat=len(paths)):
            change = bits(i for take, pair in zip(selected, paths) if take for i in pair)
            values.add(tuple(sorted((a ^ change, b ^ change))))
        result.append(values)
    return result


def switch_rules(states):
    ids = {s: i for i, s in enumerate(states)}
    for i, s in enumerate(states):
        distinct = set()
        for pairs in pair_partitions(tuple(range(6))):
            alternatives = set()
            for choices in product(*(outcomes(s[a], s[b]) for a, b in pairs)):
                images = set()
                for triple in product(*choices):
                    image = tuple(sorted(c for pair in triple for c in pair))
                    images.add(ids[image])
                alternatives.add(frozenset(images - {i}))
            if frozenset() not in alternatives:
                distinct.add(frozenset(alternatives))
        for alternatives in distinct:
            yield i, alternatives


def solutions(states, rules, caps, sides, forbidden=()):
    width = len(states)
    ids = {s: i for i, s in enumerate(states)}
    # Each bit is one state on one side. Branch on a single membership
    # at a time. Alternatives of a rule are conjunctions of positive bits.
    full = (1 << (width * sides)) - 1
    banned = 0
    obligations = []
    tests = []
    for side in range(sides):
        offset = side * width
        banned |= bits(ids[s] + offset for s in forbidden)
        obligations.extend(bits(ids[s] + offset for s in cap) for cap in caps)
        for i, alternatives in rules:
            tests.append((1 << (offset + i),
                          tuple(bits(image) << offset for image in alternatives)))
    low = (1 << width) - 1

    # Compute failure of all disjunctions in parallel using integer bit
    # sets. In each column k, rule i has a 1 iff its kth alternative
    # is blocked by some forbidden membership (or k is out of range).
    # AND over columns flags precisely those rules with no viable choice.
    by_state = [[] for _ in range(width*sides)]
    stride = len(tests)
    span = max(len(alts) for _, alts in tests)
    blocked = [0] * (width*sides)
    padding = 0
    for i, (antecedent, alts) in enumerate(tests):
        by_state[antecedent.bit_length()-1].append(alts)
        for k in range(span):
            flag = 1 << (i + stride*k)
            if k >= len(alts):
                padding |= flag
            else:
                pending = alts[k]
                while pending:
                    bit = pending & -pending
                    blocked[bit.bit_length()-1] |= flag
                    pending ^= bit

    def enumerate_models(yes, no, covered=padding, known=0):
        while True:
            if sides == 2:
                no |= ((yes & low) << width) | (yes >> width)
            if yes & no:
                return
            positive = negative = 0
            branch = full ^ (yes | no)
            for cap in obligations:
                if yes & cap:
                    continue
                choices = cap & ~no
                if not choices:
                    return
                if choices.bit_count() == 1:
                    positive |= choices
                elif choices.bit_count() < branch.bit_count():
                    branch = choices
            pending = no & ~known
            while pending:
                bit = pending & -pending
                covered |= blocked[bit.bit_length()-1]
                pending ^= bit
            known = no
            bad = (1 << stride)-1
            for k in range(span):
                bad &= covered >> (k*stride)
            while bad:
                bit = bad & -bad
                negative |= tests[bit.bit_length()-1][0]
                bad ^= bit
            negative &= ~no
            if (yes | positive) & negative:
                return
            pending = yes
            while pending:
                bit = pending & -pending
                pending ^= bit
                for alternatives in by_state[bit.bit_length()-1]:
                    common = full
                    for alt in alternatives:
                        if no & alt:
                            continue
                        missing = alt & ~yes
                        if not missing:
                            common = 0
                            break
                        common &= missing
                        if missing.bit_count() < branch.bit_count():
                            branch = missing
                    if common == full:
                        return
                    positive |= common
            if not (positive or negative):
                break
            yes |= positive
            no |= negative
        if not branch:
            yield tuple(frozenset(s for i,s in enumerate(states)
                                  if yes >> (side*width + i) & 1)
                        for side in range(sides))
            return
        pivot = branch & -branch
        yield from enumerate_models(yes | pivot, no, covered, known)
        yield from enumerate_models(yes, no | pivot, covered, known)

    if width != 56 or sides != 2:
        yield from enumerate_models(0, banned)
        return
    # Split on the ten repeated missing pairs [ij] first. Each can be
    # absent, left or right. Use a single representative of each orbit.
    assert not banned
    perms = list(permutations(range(5)))
    loops = [s for s in states if any(c.bit_count() == 3 and s.count(c) == 2 for c in s)]
    assert len(loops) == 10
    transforms = [[loops.index(reorder(s, p)) for s in loops] for p in perms]
    assigned = bits(ids[s] for s in loops)
    assigned |= assigned << width
    seen = set()
    outputs = set()
    for pattern in product(range(3), repeat=10):
        if pattern in seen:
            continue
        seen.update(tuple(pattern[i] for i in perm) for perm in transforms)
        # The two shores are interchangeable. Restore both orders below.
        swapped = tuple(3-x if x else 0 for x in pattern)
        seen.update(tuple(swapped[i] for i in perm) for perm in transforms)
        yes = bits(ids[s] + (side-1)*width for side, s in zip(pattern, loops) if side)
        for pair in enumerate_models(yes, assigned ^ yes):
            outputs.update(tuple(frozenset(reorder(s,p) for s in rel) for rel in pair)
                           for p in perms)
    yield from outputs | {(b,a) for a,b in outputs}


def classify():
    for n in (4, 5):
        states = universe(n)
        if n == 4:
            wire = cap_relation([], [0, 0, 1, 1])
            path = cap_relation([[0, 1, 4], [2, 3, 4]], range(4))
        else:
            wire = cap_relation([[1, 2, 3]], [0, 0, 1, 2, 3])
            path = cap_relation([[0, 1, 5], [5, 2, 6], [6, 3, 4]], range(5))
        caps = relabelings(wire, n) | relabelings(path, n)
        rules = list(switch_rules(states))
        assert (len(states), len(caps), len(rules)) == {4: (10, 6, 22), 5: (56, 25, 350)}[n]
        if n == 4:
            assert not list(solutions(states, rules, caps, 2))
            continue
        pent = cap_relation([[i, 5+i, 5+(i-1)%5] for i in range(5)], range(5))
        cycles = relabelings(pent, 5)
        assert (len(pent), len(cycles)) == (16, 12)
        candidates = Counter(len(r) for r, in solutions(states, rules, caps, 1, pent))
        assert candidates == {25:5, 28:5, 32:15, 33:20, 34:5, 36:5, 37:5, 38:5, 39:5, 40:1}
        expected = set()
        for c, d in combinations(cycles, 2):
            if len(c & d) == 1:
                first = c ^ d
                second = frozenset(states) - first
                expected.update(((first, second), (second, first)))
        actual = set(solutions(states, rules, caps | cycles, 2))
        assert len(actual) == 12 and actual == expected
        print("Membership models: 0 four-cut pairs, 71 pentagon candidates, 12 ordered five-cut pairs")
        verify_common_edges(*next((a, b) for a, b in actual if len(a) == 30))


def boundary(word):
    return tuple(sorted(bits(j for j, x in enumerate(word) if x >> k & 1) for k in range(6)))


def verify_common_edges(first, second):
    states = universe(6)
    assert len(states) == 701
    labels = [bits(p) for p in combinations(range(6), 2)]
    extensions = {}
    for s in states:
        word = [bits(k for k, c in enumerate(s) if c >> j & 1) for j in range(6)]
        # Five-terminal odd parity forces the second shared-edge label.
        xor = 63 ^ word[0] ^ word[1] ^ word[2]
        assert xor == 63 ^ word[3] ^ word[4] ^ word[5]
        extensions[s] = [(boundary([a, a ^ xor] + word[:3]), boundary([a, a ^ xor] + word[3:]))
                         for a in labels if (a ^ xor).bit_count() == 2]

    def supported(s, live):
        for i, j in combinations(range(6), 2):
            rest = [c for k, c in enumerate(s) if k not in (i, j)]
            if not any(all(tuple(sorted([*rest, a, b])) in live for a, b in selection)
                       for selection in outcomes(s[i], s[j])):
                return False
        return True

    for relation, initial in ((first, 154), (second, 158)):
        live = {s for s, ext in extensions.items()
                if all(x not in relation or y not in relation for x, y in ext)}
        assert len(live) == initial
        while True:
            smaller = {s for s in live if supported(s, live)}
            if smaller == live:
                break
            live = smaller
        assert len(live) == 34 and all(not extensions[s] for s in live)
        print("Shared edges:", len(relation), initial, len(live), "zero extendible survivors")


def compare_printed_xiii():
    # One-based terminal numbers, as used in Proposition 4.1 of Li v6.
    # The switch of the star in that proposition omits position 2.
    printed_left = {"35", "45", "24", "13", "14"}
    printed_right = {"12", "15", "23", "25", "34"}
    cycle = {"12", "23", "34", "45", "15"}
    choices = [("13", "45"), ("14", "35"), ("15", "34")]

    def allowed(pair, part):
        a, b = pair
        return (a in part) != (b in part)

    assert all(not allowed(p, printed_left) for p in choices)
    assert [p for p in choices if allowed(p, cycle)] == [("13", "45")]
    degrees = sorted(sum(str(i) in e for e in printed_right) for i in range(1, 6))
    assert degrees == [1, 2, 2, 2, 3]
    print("Printed XIII star obstruction distinguishes it from equation (3)")


def verify_two_path_restoration():
    """Compare both orders of Section 5 with a direct cubic-vertex CSP.

    Lowercase letters are the prescribed residual labels. Digits are the
    five original terminals. Uppercase letters identify internal edges.
    Compare labelled five-words before quotienting by index permutations.
    """
    edge_labels = tuple(bits(pair) for pair in combinations(range(6), 2))
    partitions = tuple((a, b, 63 ^ a ^ b) for a in edge_labels for b in edge_labels
                       if not a & b)
    triples = (
        ("0HJ", "HaK", "KbL", "L1M", "JcN", "NdM"),
        ("0tH", "HJK", "JaL", "Lb1", "KcM", "Md4"),
        ("0HJ", "HaK", "KbL", "Lc1", "JdM", "MeN", "Nf4"),
        ("0aH", "HbK", "KcL", "Ld1", "2eJ", "JfM", "MgN", "Nh3"),
    )
    untouched = ("234", "23", "23", "4")
    residuals = ("rstabcd", "rstabcd", "rsabcdef", "rabcdefgh")
    # Vertices restored while the other path remains deleted, followed by
    # the exposed edges read in that other path's single-path numbering.
    partial = (
        (("45", "234JabM"), ("12", "234HcdL")),
        (("45", "234tKab"), ("23", "321tJcd")),
        (("456", "234Jabc"), ("123", "321Hdef")),
        (("4567", "234abcd"), ("0123", "401efgh")),
    )

    @cache
    def options(fixed):
        return tuple(p for p in partitions if all(
            not value or value == pick for value, pick in zip(fixed, p)))

    def direct(vertices, fixed, exposed):
        if not vertices:
            yield tuple(fixed[i] for i in exposed)
            return
        vertex = max(vertices, key=lambda v: sum(e in fixed for e in v))
        rest = tuple(v for v in vertices if v != vertex)
        for partition in options(tuple(fixed.get(e, 0) for e in vertex)):
            yield from direct(rest, fixed | dict(zip(vertex, partition)), exposed)

    @cache
    def ends(legs):
        pairs = []
        for start in edge_labels:
            current = start
            for leg in legs:
                if current & leg:
                    break
                current ^= 63 ^ leg
            else:
                pairs.append((start, current))
        return pairs

    def intermediate(case, word, side):
        # Form a seven-word exactly in the single-path numbering being tested.
        if case == 0:
            r, s, t, a, b, c, d = word
            keep, add = ((a, b), (c, d)) if not side else ((c, d), (a, b))
            seven = ((r, s, t, x, *keep, y) for x, y in ends(add))
        elif case == 1:
            r, s, t, a, b, c, d = word
            keep, add = ((a, b), (c, d)) if not side else ((c, d), (a, b))
            rs = (r, s) if not side else (s, r)
            seven = ((*rs, y, t, x, *keep) for x, y in ends(add))
        elif case == 2:
            r, s, a, b, c, d, e, f = word
            keep, add = ((a, b, c), (d, e, f)) if not side else ((d, e, f), (a, b, c))
            rs = (r, s) if not side else (s, r)
            seven = ((*rs, y, x, *keep) for x, y in ends(add))
        else:
            r, a, b, c, d, e, f, g, h = word
            seven = (((x, y, r, a, b, c, d) for x, y in ends((e, f, g, h))) if not side
                     else ((r, x, y, e, f, g, h) for x, y in ends((a, b, c, d))))
        return set(seven)

    def restored(case, seven, side):
        order = ("01234", "04321", "04321", "23401")[case] if side else "01234"
        for u in seven:
            for x, y in ends(u[3:]):
                numbered = dict(zip(order, (x, y, *u[:3])))
                yield tuple(numbered[i] for i in "01234")

    random = Random(20261229)
    for case, (vertices, symbols) in enumerate(zip(triples, residuals)):
        live = dead = tested = 0
        while tested < 1024:
            prefix = tuple(random.choice(edge_labels) for _ in symbols[:-1])
            last = 63 if len(symbols) % 2 else 0
            for value in prefix:
                last ^= value
            if last not in edge_labels:
                continue
            word = (*prefix, last)
            fixed = dict(zip(symbols, word))
            fixed.update(zip(untouched[case], word))
            expected = set(direct(vertices, fixed, "01234"))
            for side in range(2):
                chosen, exposed = partial[case][side]
                pieces = tuple(vertices[int(i)] for i in chosen)
                seven = intermediate(case, word, side)
                assert seven == set(direct(pieces, fixed, exposed)), (case, side, word)
                assert set(restored(case, seven, side)) == expected, (case, side, word)
            tested += 1
            if expected:
                live += 1
            else:
                dead += 1
        assert live and dead
        print("Two-path case", case + 1, "labelled boundaries", tested, "extendible", live)


def verify_adjacent_pentagons():
    """Test the six dangling edges directly, with no path restoration routine.

    From pentagon position 1 to position 0 the two length-four arms have
    legs 0,1,2 (positions 2,3,4) and 5,4,3 (vertices t1,u,t0).
    Their common edge has ID 14. Enumerate matchings of this entire fragment
    and, independently, of the smaller replacement path.
    """
    double_pentagon = (
        (14, 6, 10), (6, 0, 7), (7, 1, 8), (8, 2, 9),
        (9, 14, 13), (10, 5, 11), (11, 4, 12), (12, 3, 13),
    )
    replacement = ((0, 1, 6), (6, 2, 7), (7, 5, 8), (8, 3, 4))
    states = set(universe(6))
    forbidden = cap_relation(double_pentagon, range(6))
    cap = cap_relation(replacement, range(6))
    assert forbidden <= states and cap <= states
    assert len(states - forbidden) == 554

    # In each marked pair retain the actual pairing and the orbit of its two
    # columns. Use the whole orbit as the key. An extension exists for a
    # parent iff one of the refinements for a specified new pair exists.
    # Iterate just these Boolean equivalences, including implications back
    # from a possible child to every parent that has it as a refinement.
    @cache
    def marked_options(a, b):
        diff = tuple(i for i in range(6) if (a ^ b) >> i & 1)
        return tuple((p, tuple(sorted(orbit)))
                     for p, orbit in zip(pair_partitions(diff), outcomes(a, b)))

    equations = set()
    layer = {(s, ()) for s in states}
    for _ in range(3):
        children = set()
        for parent in layer:
            unmarked, marks = parent
            for a, b in set(combinations(unmarked, 2)):
                if (a ^ b).bit_count() < 4:
                    continue
                rest = list(unmarked)
                rest.remove(a)
                rest.remove(b)
                refinements = frozenset((tuple(rest), tuple(sorted((*marks, datum))))
                                        for datum in marked_options(a, b))
                equations.add((parent, refinements))
                children.update(refinements)
        layer = children

    excluded = {(s, ()) for s in forbidden}
    while True:
        before = len(excluded)
        for parent, refinements in equations:
            if parent in excluded:
                excluded.update(refinements)
            elif refinements <= excluded:
                excluded.add(parent)
        if len(excluded) == before:
            break
    survivors = {s for s in states if (s, ()) not in excluded}
    print("Double pentagon:", len(forbidden), "initially forbidden,",
          len(survivors), "Boolean survivors,", len(cap & survivors), "admit the cap")
    assert len(survivors) == 216 and cap.isdisjoint(survivors)


def verify_petersen_cover():
    """Derive all perfect matchings from the vertices and compare to the cited construction."""
    def edge(u, v):
        return tuple(sorted((u, v)))

    def rim(i, j, offset):
        return edge(offset + i % 5, offset + j % 5)

    spokes = frozenset((i, i + 5) for i in range(5))
    edges = spokes | {rim(i, i + 1, 0) for i in range(5)} | {rim(i, i + 2, 5) for i in range(5)}
    matchings = {frozenset(picks) for picks in combinations(edges, 5)
                 if len({v for e in picks for v in e}) == 10}
    listed = {spokes}
    for i in range(5):
        listed.add(frozenset(((i, i + 5), rim(i + 1, i + 2, 0), rim(i + 3, i + 4, 0),
                              rim(i + 1, i + 3, 5), rim(i + 2, i + 4, 5))))
    assert len(matchings) == 6 and matchings == listed
    assert Counter(e for matching in listed for e in matching) == dict.fromkeys(edges, 2)
    print("Petersen graph: all six perfect matchings, two uses on each of fifteen edges")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    verify_petersen_cover()
    verify_adjacent_pentagons()
    verify_two_path_restoration()
    burnside()
    classify()
    compare_printed_xiii()
