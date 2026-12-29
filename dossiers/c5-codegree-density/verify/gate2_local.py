from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, perm
import sys


def require(condition, message):
    if not condition:
        print(message, file=sys.stderr)
        raise SystemExit(1)


def signature(*vertices):
    return tuple(sorted(vertices))


def windows(word):
    return tuple(
        signature(word[i], word[(i + 1) % 5], word[(i + 2) % 5])
        for i in range(5)
    )


def triples(vertices):
    return set(combinations(sorted(vertices), 3))


def embed(vertices):
    indices = {edge: 1 << i for i, edge in enumerate(sorted(triples(vertices)))}

    def mask(edges):
        return sum(indices[signature(*edge)] for edge in set(edges))

    return mask


def goodness(n):
    """Compile the tests for induced copies and positions outside a copy."""
    vertices = set(range(n))
    mask = embed(vertices)
    cycles = {mask(windows(word)) for word in permutations(vertices, 5)}
    tests = []
    for u, v in combinations(sorted(vertices), 2):
        for a, b, c in combinations(sorted(vertices - {u, v}), 3):
            leaf = (a, b, c)
            leaf_pairs = tuple(combinations(leaf, 2))
            trigger = mask([leaf, (a, u, v), (b, u, v), (c, u, v)])
            around = lambda x: tuple(mask([(*pair, x)]) for pair in leaf_pairs)
            outside = vertices - {a, b, c, u, v}
            tests.append((trigger, around(u), around(v),
                          tuple(around(x) for x in outside)))

    def good(graph):
        if any(graph & cycle == cycle for cycle in cycles):
            return False
        for trigger, us, vs, others in tests:
            if graph & trigger != trigger:
                continue
            u_choice = tuple(bool(graph & bit) for bit in us)
            v_choice = tuple(bool(graph & bit) for bit in vs)
            if sum(u_choice) != 1 or u_choice != v_choice:
                return False
            if any(sum(bool(graph & bit) for bit in bits) != 1 for bits in others):
                return False
        return True

    return good


def matched_copy():
    a, b, u, v, c, duplicate, w = range(7)
    original = {a, b, u, v, c}
    initial = triples({a, b, u, v}) | {(a, b, c), (u, v, c)}
    replace = lambda edge: signature(*(duplicate if i == u else i for i in edge))
    duplicate_edges = {replace(edge) for edge in initial}
    core = initial | duplicate_edges
    unspecified = sorted(signature(u, duplicate, p) for p in original - {u})
    n6 = embed(range(6))
    n7 = embed(range(7))
    good6 = goodness(6)
    good7 = goodness(7)
    cores = []
    for flags in product((False, True), repeat=4):
        added = {edge for edge, included in zip(unspecified, flags) if included}
        if good6(n6(core | added)):
            cores.append(added)
    require(cores == [set()], f"Unexpected acceptable duplicate cores: {cores}")
    pairs = tuple(combinations(range(6), 2))
    roots5 = tuple(combinations(range(5), 2))
    first_projection = set()
    links7 = 0
    for link in range(1 << len(pairs)):
        present = frozenset(p for i, p in enumerate(pairs) if link >> i & 1)
        if good7(n7(core | {(*p, w) for p in present})):
            links7 += 1
            if (u, duplicate) in present:
                first_projection.add(present.intersection(roots5))
    swap = {u: v, v: u}
    second_projection = {
        frozenset(signature(*(swap.get(p, p) for p in pair)) for pair in link)
        for link in first_projection
    }
    base_links = 0
    maximum = 0
    for link in range(1 << len(roots5)):
        present = frozenset(p for i, p in enumerate(roots5) if link >> i & 1)
        if not good6(n6(initial | {(*p, duplicate) for p in present})):
            continue
        base_links += 1
        weighted = 2 * sum(p in present for p in [(a, b), (u, v)])
        weighted += sum(signature(x, y) in present for x in (a, b) for y in (u, v))
        weighted += 3 * sum(present in projected
                            for projected in (first_projection, second_projection))
        maximum = max(maximum, weighted)
    require((links7, base_links, maximum) == (33, 17, 4),
            f"Incorrect matched-copy counts or maximum: {links7}, {base_links}, {maximum}")
    require(Fraction(14, 3) > maximum, "Matched-copy contradiction has no gap")
    print("matched-copy: 1/16 cores, 33/32768 duplicate links, "
          "17/1024 base links, maximum=4 < 14/3")


def allowed_words():
    cases = [
        ("iiiii", {"iii"}),
        ("iijij", {"iij", "ijj"}),
        ("iijih", {"iij", "iih", "ijh"}),
        ("ijihh", {"iij", "ihh", "ijh"}),
        ("iijhj", {"iij", "ijh", "hjj"}),
        ("ijhth", {"ijh", "hjt", "hht", "hit"}),
        ("yabca", {"yab", "abc", "cay", "aya"}),
    ]
    for word, expected in cases:
        expected = {signature(*w) for w in expected}
        require(set(windows(word)) == expected, f"Wrong template identity for {word}")
    print("weighted templates: 7 word identities")

    extension = {(0, 0, 1), (0, 2, 2), (1, 1, 1), (1, 1, 2),
                 (1, 2, 2), (0, 1, 3), (0, 2, 3)}
    obstruction = {(0, 0, 1), (0, 0, 2), (1, 1, 2)}
    for allowed, alphabet, accept, total in [
        (extension, range(4), lambda w: w.count(3) <= 1 and (0 in w or 3 in w), 616),
        (obstruction, range(3), lambda w: w.count(2) <= 1, 112),
    ]:
        count = 0
        for word in product(alphabet, repeat=5):
            if accept(word):
                count += 1
                require(any(edge not in allowed for edge in windows(word)),
                        f"Unexpected supported word: {word}")
        require(count == total, f"Wrong number of words: {count} != {total}")

    # An affine quantity alpha*m+beta is represented by (alpha,beta).
    sizes = ((1, -1), (1, 0), (0, 1))
    expected = {(0, 0): (1, 1), (0, 1): (1, -2),
                (0, 2): (1, -2), (1, 2): (1, -1)}
    for (i, j), degree in expected.items():
        terms = [(sizes[h][0], sizes[h][1] - (i == h) - (j == h))
                 for h in range(3) if signature(i, j, h) in obstruction]
        require(tuple(map(sum, zip(*terms))) == degree,
                f"Wrong affine degree for pair {(i, j)}")
    print("residual constructions: 616 extension words, 112 obstruction words, "
          "4 affine degrees")


def cycle_witnesses():
    identities = [
        ("uabcv", ["uab", "abc", "bcv", "cvu", "vua"]),
        ("xpbaq", ["xpb", "pba", "baq", "aqx", "qxp"]),
        ("yabce", ["yab", "abc", "bce", "cey", "eya"]),
        ("pqutv", ["pqu", "qut", "utv", "tvp", "vpq"]),
        ("uabcd", ["uab", "abc", "bcd", "cdu", "dua"]),
        ("sautv", ["sau", "aut", "utv", "tvs", "vsa"]),
    ]
    for word, required in identities:
        require(windows(word) == tuple(signature(*edge) for edge in required),
                f"Wrong structural cycle window in {word}")

    # Label t,u,v,p,q by 0,1,2,3,4. Check the inequality directly, even if
    # q lies outside S, allowing every possible edge on these five vertices.
    t, u, v, p, q = range(5)
    T = {t, p, q}
    mask = embed(range(5))
    bits = {edge: mask([edge]) for edge in triples(range(5))}
    cycles = {mask(windows(word)) for word in permutations(range(5))}
    free = 0
    for graph in range(1 << len(bits)):
        if not (graph & bits[(t, u, v)]):
            continue
        if any(graph & cycle == cycle for cycle in cycles):
            continue
        free += 1

        def nbr(a, b):
            return {c for c in T - {a, b} if graph & bits[signature(a, b, c)]}

        S = nbr(t, u) & nbr(t, v)
        for vertex in S:
            left, right = nbr(vertex, u), nbr(vertex, v)
            require(not ((left & right) & (S - {vertex})),
                    f"Mixed-pair collision at graph {graph}")
            require(len(left) + len(right) <= 2 * len(T) - len(S) - 1,
                    f"Mixed-pair inequality failed at graph {graph}")
    require(free == 361, f"Wrong free count for mixed-pair inequality: {free}")
    print("structural witnesses: 6 cycle identities, mixed-pair inequality on "
          "361/512 masks containing tuv")


def cyclic_and_normalization():
    def allowed(x, y, z):
        return (x + y + z) % 3 == 1

    for word in product(range(3), repeat=5):
        require(not all(allowed(*edge) for edge in windows(word)),
                f"Cyclic construction admits {word}")
    for x, y in product(range(3), repeat=2):
        completions = {z for z in range(3) if allowed(x, y, z)}
        require(len(completions) == 1, "Cyclic pair lacks unique completion block")
    f_edges = [(0,1,2), (0,1,3), (0,1,4), (2,3,4)]
    j_present = [(0,2,3), (1,2,3), (0,4,5)]
    for assignment in product(range(3), repeat=5):
        require(not all(allowed(*(assignment[i] for i in edge)) for edge in f_edges),
                "Cyclic labels admit F")
    for assignment in product(range(3), repeat=6):
        if all(allowed(*(assignment[i] for i in edge)) for edge in j_present):
            require(allowed(assignment[1], assignment[4], assignment[5]),
                    "Cyclic labels admit J on distinct slots")

    require(perm(7, 6) == 5040, "Incorrect ordered-sextuple count")
    c = Fraction(28263300811306191, perm(7, 6) * 10**14)
    require(c == Fraction(3140366756811799, 56000000000000000) < Fraction(561, 10000),
            "Discrepancy scaling or gap is incorrect")
    K = Fraction(4683, 10000)
    require(K * K / 4 == Fraction(548262225, 10**10) > Fraction(5, 128),
            "Razborov corollary normalization is incorrect")
    require(K * Fraction(2, 3) < Fraction(1, 3), "Crossing-link gap is incorrect")
    require(comb(6, 2) * 2 == 30, "Incorrect collision allowance for J")
    print(f"certificate normalization: 5040; {c}; gap={Fraction(561, 10000) - c}")
    print(f"cyclic freeness and F/J exclusions; Razborov corollary K^2/4={K*K/4}")


if __name__ == "__main__":
    matched_copy()
    allowed_words()
    cycle_witnesses()
    cyclic_and_normalization()
    print("ALL CHECKS PASSED")
