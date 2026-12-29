"""Independent finite checks for the tight five-cycle proof note."""

from fractions import Fraction
from itertools import combinations, permutations, product


def require(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def triple(a, b, c):
    return tuple(sorted((a, b, c)))


def windows(word):
    return frozenset(
        triple(word[i], word[(i + 1) % 5], word[(i + 2) % 5])
        for i in range(5)
    )


def cycle_order(vertices, edges):
    first, *rest = vertices
    for tail in permutations(rest):
        word = (first, *tail)
        if windows(word) <= edges:
            return word
    return None


def check_cyclic_construction():
    labels = range(3)
    words = tuple(product(labels, repeat=5))
    triples = {triple(*entry) for entry in product(labels, repeat=3)}
    cyclic_edges = {entry for entry in triples if sum(entry) % 3 == 1}
    successor_edges = {
        triple(i, i, (i + 1) % 3) for i in labels
    }
    require(cyclic_edges == successor_edges, "cyclic signature identity")
    require(
        all(not windows(word) <= cyclic_edges for word in words),
        "cyclic construction contains a five-word",
    )
    for first, second in product(labels, repeat=2):
        actual = {k for k in labels if triple(first, second, k) in cyclic_edges}
        require(actual == {(1 - first - second) % 3}, (first, second, actual))
        if first == second:
            require(first not in actual, ("same-label endpoints", first))
        else:
            require(len(actual & {first, second}) <= 1,
                    ("at most one distinct endpoint label", first, second))
    print("cyclic construction: 243 words, no cycle; 9 pair types, one completion class and at most one endpoint lost")


def check_template_exclusions():
    # i -> j means iij is present. The pair ij cannot complete in either
    # out-neighbourhood or in the in-neighbourhood of i.
    all_words = [windows(word) for word in product(range(3), repeat=5)]
    initial = (0, 0, 1)
    cases = [(("loop",), {(0, 0, 0)}), (("reciprocal",), {initial, (0, 1, 1)})]
    for k in range(3):
        completion = triple(0, 1, k)
        cases.extend([
            (("tail out", k), {initial, completion, triple(0, 0, k)}),
            (("head out", k), {initial, completion, triple(1, 1, k)}),
            (("tail in", k), {initial, completion, triple(k, k, 0)}),
        ])
    for name, edges in cases:
        require(any(support <= edges for support in all_words), (name, edges))
    print("template exclusions: loop, reciprocal arcs and 9 completion conflicts forced by the 243 three-label words")


def check_small_templates():
    labels = range(4)
    triples = sorted({
        triple(*entry) for entry in product(labels, repeat=3)
        if len(set(entry)) > 1
    })
    bit = {edge: 1 << j for j, edge in enumerate(triples)}
    word_supports = {windows(word) for word in product(labels, repeat=5)}
    masks = {
        sum(bit[edge] for edge in support)
        for support in word_supports if support <= bit.keys()
    }
    minimal = sorted(
        mask for mask in masks if not any(
            other != mask and other & mask == other for other in masks
        )
    )
    free_count = 0
    maximum = 0
    for host in range(1 << len(triples)):
        if any(host & mask == mask for mask in minimal):
            continue
        free_count += 1
        codegree = min(
            sum(bool(host & bit.get(triple(i, j, k), 0)) for k in labels)
            for i in labels for j in range(i, len(labels))
        )
        require(3 * codegree <= len(labels), ("uniform four-label codegree", host, codegree))
        maximum = max(maximum, codegree)
    require(maximum == 1, ("sharp uniform four-label maximum", maximum))
    print(f"uniform four-label templates: {1 << len(triples)} loopless masks, {free_count} free, maximum weighted codegree {Fraction(maximum, len(labels))}")


def check_reported_arithmetic():
    threshold = Fraction("0.39045")
    discrepancy_cap = Fraction("0.0561")
    reported_upper_max = -201269828325027574800000
    reported_discrepancy_max = 28263300811306191
    normalized = Fraction(reported_discrepancy_max, 5040 * 10**14)
    margin = discrepancy_cap - normalized
    require(threshold == Fraction(7809, 20000) > Fraction(1, 3), threshold)
    require(reported_upper_max < 0, "sign of reported upper-bound maximum")
    require(normalized == Fraction(3140366756811799, 56000000000000000), normalized)
    require(margin > 0, margin)
    print(f"reported arithmetic: upper maximum is negative; discrepancy ratio {normalized}; margin below 0.0561 is {margin}")


def check_rounding_constants():
    disagreement_factor = Fraction(6)
    class_threshold_factor = Fraction(60)
    require(disagreement_factor / 2 / class_threshold_factor == Fraction(1, 20),
            "local conditional variance")
    require(2 * Fraction(1, 20) == Fraction(1, 10), "rounded window error")
    require(5 * Fraction(1, 10) < 1, "five-window union bound")
    require(2 * disagreement_factor / class_threshold_factor == Fraction(1, 5),
            "distinct-pair conditioning")
    # M is at least 2, so M + 3/2 <= 2(M + 1).
    require(Fraction(3, 2) <= 2, "discarded mass and balance allowance")
    # D >= 1, so 3D + 2 <= 20D.
    require(3 + 2 <= 20, "edit constant")
    print("rounding constants: conditional variance <= 1/20; five-window failure <= 1/2; distinct-pair error <= tau/5; edit factor <= 20(M+1)!")


def direct_discrepancy(vertices, edges):
    return sum(
        triple(x, a, b) in edges and triple(y, a, b) in edges
        and triple(x, c, z) in edges and triple(y, c, z) not in edges
        for x, y, a, b, c, z in permutations(vertices, 6)
    )


def discrepancy_by_links(vertices, edges):
    links = {
        x: {(a, b) for a, b in product(vertices, repeat=2) if triple(x, a, b) in edges}
        for x in vertices
    }
    total = 0
    collisions = 0
    for x, y in product(vertices, repeat=2):
        common = links[x] & links[y]
        directional = links[x] - links[y]
        total += len(common) * len(directional)
        for a, b in common:
            collisions += sum(
                c in (y, a, b) or z in (y, a, b) for c, z in directional
            )
    return total, collisions


def injection_count(vertices, pattern_size, pattern, edges):
    return sum(
        all(triple(labels[a], labels[b], labels[c]) in edges for a, b, c in pattern)
        for labels in permutations(vertices, pattern_size)
    )


def check_discrepancy_and_embeddings():
    # Vary every possible link of a sixth vertex to a planted F, with
    # the other six triples on the five vertices fixed absent.
    vertices = tuple(range(6))
    base = tuple(range(5))
    stem = {(0, 1, a) for a in (2, 3, 4)}
    f_edges = stem | {(2, 3, 4)}
    f_plus_edges = f_edges | {(2, 3, 5), (2, 4, 5)}
    added = [(*pair, 5) for pair in combinations(base, 2)]
    cycles = {
        windows((five[0], *tail))
        for five in combinations(vertices, 5) for tail in permutations(five[1:])
    }
    free_count = 0
    nonzero = 0
    nonzero_extensions = 0
    for mask in range(1 << len(added)):
        host = f_edges | {edge for j, edge in enumerate(added) if mask & (1 << j)}
        if any(support <= host for support in cycles):
            continue
        free_count += 1
        direct = direct_discrepancy(vertices, host)
        via_product, collisions = discrepancy_by_links(vertices, host)
        nonzero += bool(direct)
        require(via_product - direct == collisions <= 15 * len(vertices)**5,
                ("discrepancy collision bound", mask, direct, via_product, collisions))
        f = injection_count(vertices, 5, f_edges, host)
        f_plus = injection_count(vertices, 6, f_plus_edges, host)
        nonzero_extensions += bool(f_plus)
        require(Fraction(f_plus, len(vertices)**6) <= Fraction(f, len(vertices)**5),
                ("embedding normalization", mask, f, f_plus))
    require(0 < nonzero <= free_count, ("nonvacuous discrepancy cases", free_count, nonzero))
    require(0 < nonzero_extensions < free_count, ("nonvacuous F+ cases", nonzero_extensions))
    print(f"discrepancy: direct ordered count versus link product on {free_count} free sixth-vertex extensions of F; {nonzero} nonzero J cases")
    print(f"embeddings: t(F+) <= t(F) on those {free_count} extensions; {nonzero_extensions} nonzero t(F+) cases")


def check_crossing_obstructions():
    # Vertex roles are x, a, a', b, b'. The mixed completions must be used.
    cross = {(0, a, b) for a in (1, 2) for b in (3, 4)}
    mixed = {(1, 2, 3), (1, 3, 4)}
    minimal = {
        windows((0, *tail)) - mixed
        for tail in permutations(range(1, 5))
        if mixed <= windows((0, *tail)) <= mixed | cross
    }
    require(minimal == {frozenset({(0, 2, 3), (0, 1, 4), (0, 2, 4)})}, minimal)
    closing_path = {(0, 1, 2), (1, 2, 3), (0, 1, 4), (0, 3, 4), (2, 3, 4)}
    require(cycle_order(range(5), closing_path) is not None, "three closing pairs on a tight path")
    internal_triangle_and_stem = {(0, 1, 2), (0, 1, 3), (0, 1, 4), (2, 3, 4)}
    require(cycle_order(range(5), internal_triangle_and_stem) is None, "planted F alone")
    # Vertices 0,1,2 are in T and 3,4 in U. The only TUU edge is 234.
    third_signature = {(2, 3, 4), (0, 1, 3), (1, 2, 3), (0, 2, 4), (0, 1, 4)}
    require(cycle_order(range(5), third_signature) is not None, "one TUU and four TTU edges")
    print("crossing link: mixed completions force a cycle using exactly the three other crossing pairs; three closing pairs extend a tight path; one TUU and four TTU edges force a cycle")


def check_crossing_converse():
    # Integers stand for A, T, U, and the exceptional root X, respectively.
    a, t, u, x = range(4)
    bridging = {triple(a, a, t), triple(a, u, u), triple(x, a, t), triple(x, a, u)}
    internal = {triple(t, t, t), triple(t, t, u), triple(t, u, u)}
    tested = 0
    for word in product(range(4), repeat=5):
        if word.count(x) > 1 or (a not in word and x not in word):
            continue
        tested += 1
        require(not windows(word) <= bridging | internal, ("converse cycle", word))
    require(tested == 616, tested)

    # For the sharpness example, the only internal signature is TTU.
    example = bridging | {triple(t, t, u)}
    expected = {
        (a, a): (1, 0), (a, t): (1, 0), (a, u): (1, 0), (a, x): (2, 0),
        (t, t): (1, 0), (t, u): (1, -1), (t, x): (1, 0),
        (u, u): (1, 0), (u, x): (1, 0),
    }
    for pair, expected_coefficients in expected.items():
        i, j = pair
        choices = [k for k in range(4) if triple(i, j, k) in example]
        coefficients = (sum(k != x for k in choices),
                        sum(int(k == x) - pair.count(k) for k in choices))
        require(coefficients == expected_coefficients, (pair, coefficients, expected_coefficients))
    print("crossing converse: 616 role words exclude cycles meeting A or the root; 9 affine pair codegrees give minimum m-1 in the 3m+1 example")


def main():
    check_reported_arithmetic()
    check_cyclic_construction()
    check_template_exclusions()
    check_small_templates()
    check_rounding_constants()
    check_discrepancy_and_embeddings()
    check_crossing_obstructions()
    check_crossing_converse()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
