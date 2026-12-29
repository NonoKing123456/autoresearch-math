from collections import defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb, factorial, perm


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def triple(a, b, c):
    return tuple(sorted((a, b, c)))


def windows(order):
    return frozenset(triple(order[i], order[(i + 1) % 5], order[(i + 2) % 5])
                     for i in range(5))


@cache
def cycles_on(n):
    return tuple(windows((first, *tail))
                 for first, *rest in combinations(range(n), 5)
                 for tail in permutations(rest)
                 if tail[0] < tail[-1])


def is_free(n, edges):
    return all(not cycle <= edges for cycle in cycles_on(n))


def check_link_closure():
    keys = ({11}, {11}, {10}, {10, 11})
    dominates = ({2, 8}, {2}, {0, 2, 3, 6}, {0, 1, 2, 3, 6})
    all_edges = tuple(combinations(range(5), 3))
    free_masks = 0
    triggers = [[0, 0] for _ in keys]
    for mask in range(1 << len(all_edges)):
        edges = {edge for bit, edge in enumerate(all_edges) if mask & (1 << bit)}
        if not is_free(5, edges):
            continue
        free_masks += 1

        def flag(b, c):
            return sum(weight for vertices, weight in (
                ((0, 1, b), 1), ((0, 1, c), 1), ((0, b, c), 3), ((1, b, c), 6)
            ) if triple(*vertices) in edges)

        for j, (key, domination) in enumerate(zip(keys, dominates)):
            for b, c, d in product((2, 3, 4), repeat=3):
                if flag(b, c) in key and flag(b, d) in key:
                    triggers[j][int(c == d)] += 1
                    require(flag(c, d) in domination,
                            f"link closure mask={mask}, row={j}, indices={(b, c, d)}")
    inclusion_exclusion = sum((-1)**len(chosen) * 2**(10 - len(frozenset().union(*chosen)))
                              for chosen in subsets(cycles_on(5)))
    require(free_masks == inclusion_exclusion and all(min(row) > 0 for row in triggers),
            f"link closure coverage free={free_masks}, triggers={triggers}")
    print(f"Link closure: 1024 masks, {free_masks} free, distinct/diagonal triggers {triggers}")


@cache
def leaf_and_stems(n):
    return tuple((leaf, stem, tuple(i for i in range(n) if i not in leaf + stem))
                 for leaf in combinations(range(n), 3)
                 for stem in combinations((i for i in range(n) if i not in leaf), 2))


def good(n, edges):
    if not is_free(n, edges):
        return False
    for leaf, (u, v), outsiders in leaf_and_stems(n):
        if leaf not in edges or any(triple(u, v, a) not in edges for a in leaf):
            continue
        pairs = tuple(combinations(leaf, 2))

        def completed_by(vertex):
            return frozenset(pair for pair in pairs if triple(vertex, *pair) in edges)

        left = completed_by(u)
        if len(left) != 1 or left != completed_by(v):
            return False
        if any(len(completed_by(w)) != 1 for w in outsiders):
            return False
    return True


def subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        yield from map(frozenset, combinations(items, size))


def check_matched_copies():
    a, b, u, v, c, replacement, w = range(7)
    base_edges = frozenset(combinations((a, b, u, v), 3)) | {
        triple(a, b, c), triple(u, v, c)
    }
    duplicate_edges = frozenset(triple(*(replacement if label == u else label
                                         for label in edge)) for edge in base_edges)
    optional_edges = tuple(triple(u, replacement, label) for label in (a, b, v, c))
    cores = [base_edges | duplicate_edges | optional for optional in subsets(optional_edges)
             if good(6, base_edges | duplicate_edges | optional)]
    require(cores == [base_edges | duplicate_edges], f"surviving duplicate cores {cores}")

    # Each projected link records every feasible duplicate contribution (zero or three).
    options = defaultdict(set)
    swap = {u: v, v: u}
    other_options = defaultdict(set)
    good_seven = 0
    for link in subsets(combinations(range(6), 2)):
        if not good(7, cores[0] | {triple(*pair, w) for pair in link}):
            continue
        good_seven += 1
        base_link = frozenset(pair for pair in link if replacement not in pair)
        score = 3 * ((u, replacement) in link)
        options[base_link].add(score)
        swapped_link = frozenset(tuple(sorted(swap.get(label, label) for label in pair))
                                 for pair in base_link)
        other_options[swapped_link].add(score)

    scored_pairs = {(a, b): 2, (u, v): 2, (a, u): 1, (a, v): 1, (b, u): 1, (b, v): 1}
    good_six = 0
    compatible = 0
    maximum = -1
    conservative_maximum = -1
    for link in subsets(combinations(range(5), 2)):
        if not good(6, base_edges | {triple(*pair, replacement) for pair in link}):
            continue
        good_six += 1
        base_score = sum(scored_pairs.get(pair, 0) for pair in link)
        conservative_maximum = max(conservative_maximum, base_score + max(options[link], default=0)
                                   + max(other_options[link], default=0))
        for left, right in product(options[link], other_options[link]):
            compatible += 1
            maximum = max(maximum, base_score + left + right)
    values = good_seven, good_six, maximum, conservative_maximum
    require(values == (33, 17, 4, 4), f"matched copies coverage or maxima {values}")
    total_weight = sum(scored_pairs.values()) + 6
    gap = Fraction(total_weight, 3) - maximum
    require(gap == Fraction(2, 3), f"matched-copy expected weight gap {gap}")
    print(f"Matched copies: 1/16 cores, {good_seven}/32768 duplicate links, "
          f"{good_six}/1024 base links, {compatible} compatible score assignments, "
          f"compatible and conservative maxima both {maximum}, limiting gap {gap}")


def check_signature_words(labels, edges, eligible, expected):
    count = 0
    for word in product(range(labels), repeat=5):
        if not eligible(word):
            continue
        require(not windows(word) <= edges, f"signature cycle word={word}, types={edges}")
        count += 1
    require(count == expected, f"word coverage {count}, expected {expected}")
    return count


def check_affine_degrees(sizes, signatures, expected):
    """An affine is (coefficient of m, constant), with feasibility for m >= 3."""
    actual = {}
    for i, j in combinations_with_replacement(range(len(sizes)), 2):
        if i == j and 3 * sizes[i][0] + sizes[i][1] < 2:
            continue
        coefficient = constant = 0
        for k, (slope, offset) in enumerate(sizes):
            if triple(i, j, k) in signatures:
                coefficient += slope
                constant += offset - (k == i) - (k == j)
        actual[i, j] = coefficient, constant
    require(actual == expected, f"affine pair completions {actual}, expected {expected}")


def check_crossing_link():
    a, t, u, x = range(4)
    added = {(a, a, t), (a, u, u), (a, t, x), (a, u, x)}
    extension = check_signature_words(4, added | {(t, t, t), (t, t, u), (t, u, u)},
                                      lambda word: word.count(x) <= 1 and
                                      (a in word or x in word), 616)
    check_affine_degrees(((1, 0), (1, 0), (1, 0), (0, 1)), added, {
        (a, a): (1, 0), (a, t): (1, 0), (a, u): (1, 0), (a, x): (2, 0),
        (t, t): (0, 0), (t, u): (0, 0), (t, x): (1, 0), (u, u): (1, 0), (u, x): (1, 0),
    })
    check_signature_words(2, {(0, 0, 1)}, lambda word: True, 32)
    check_affine_degrees(((1, 0), (1, 0)), {(0, 0, 1)}, {
        (0, 0): (1, 0), (0, 1): (1, -1), (1, 1): (0, 0),
    })
    p, u, y = range(3)
    example = {(p, p, u), (p, p, y), (u, u, y)}
    example_words = check_signature_words(3, example, lambda word: word.count(y) <= 1, 112)
    check_affine_degrees(((1, -1), (1, 0), (0, 1)), example, {
        (p, p): (1, 1), (p, u): (1, -2), (p, y): (1, -2), (u, u): (0, 1), (u, y): (1, -1),
    })

    # Extend the one-exceptional-vertex example with A and the apex.
    a, p, y, u, x = range(5)
    extended_example = {(a, a, p), (a, a, y), (a, u, u), (p, p, u), (p, p, y), (y, u, u),
                        (a, p, x), (a, y, x), (a, u, x)}
    check_affine_degrees(((1, 0), (1, -1), (0, 1), (1, 0), (0, 1)), extended_example, {
        (a, a): (1, 0), (a, p): (1, 0), (a, y): (1, 0), (a, u): (1, 0), (a, x): (2, 0),
        (p, p): (1, 1), (p, y): (1, -2), (p, u): (1, -2), (p, x): (1, 0),
        (y, u): (1, -1), (y, x): (1, 0), (u, u): (1, 1), (u, x): (1, 0),
    })
    stem_u, stem_v, leaf_a, leaf_b, leaf_c, witness = a, a, y, p, p, p
    required_signatures = {triple(stem_u, stem_v, leaf) for leaf in (leaf_a, leaf_b, leaf_c)} | {
        triple(leaf_a, leaf_b, leaf_c), triple(witness, leaf_a, leaf_b),
        triple(witness, leaf_a, leaf_c),
    }
    require(required_signatures <= extended_example, "exceptional example F+ witnesses")

    a, b, c, d, x = range(5)
    path = {triple(a, b, c), triple(b, c, d)}
    closing_sets = set()
    for size in range(4):
        for pairs in combinations(combinations(range(4), 2), size):
            joined = path | {triple(*pair, x) for pair in pairs}
            if not is_free(5, joined):
                closing_sets.add(frozenset(pairs))
    require(closing_sets == {frozenset({(a, b), (a, d), (c, d)}),
                             frozenset({(a, c), (a, d), (b, d)})},
            f"closing sets for the two orders of the middle pair: {closing_sets}")

    # Cross-pair completions count only if all three named edges through the apex occur.
    order = (x, a, b, d, c)
    completions = frozenset({triple(a, b, d), triple(b, d, c)})
    required_link_edges = frozenset({triple(x, a, b), triple(x, c, a), triple(x, d, c)})
    require(windows(order) == completions | required_link_edges, "cross-pair missing-link roles")
    print(f"Crossing link: {extension} extension words, {example_words} example words, "
          "32 sharpness words, affine pair codegrees, F+ witnesses and closing pairs verified")


def check_template_local_rules():
    labels = range(3)
    signatures = tuple(combinations_with_replacement(labels, 3))
    forbidden = {windows(word) for word in product(labels, repeat=5)}
    free_count = 0
    for edges in subsets(signatures):
        if any(cycle <= edges for cycle in forbidden):
            continue
        free_count += 1
        for i, j in permutations(labels, 2):
            require(triple(i, i, i) not in edges, "a constant word is supported")
            if triple(i, i, j) not in edges:
                continue
            require(triple(i, j, j) not in edges, "opposite arcs coexist")
            for h in labels:
                if triple(i, j, h) in edges:
                    require(triple(i, i, h) not in edges and triple(i, h, h) not in edges,
                            f"completion not in the non-neighbourhood: {i, j, h}")
                if triple(j, j, h) in edges and triple(i, i, h) not in edges and \
                        triple(i, h, h) not in edges:
                    require(triple(i, j, h) not in edges,
                            f"non-adjacent endpoints on a two-arc path complete its first arc: {i, j, h}")

    cyclic = {signature for signature in signatures if sum(signature) % 3 == 1}
    require(cyclic == {(0, 0, 1), (0, 2, 2), (1, 1, 2)}, f"cyclic signatures {cyclic}")
    check_signature_words(3, cyclic, lambda word: True, 243)
    for i, j in combinations_with_replacement(labels, 2):
        completions = [k for k in labels if triple(i, j, k) in cyclic]
        require(completions == [(1 - i - j) % 3], f"cyclic pair classes {(i, j)}")
        require(len(completions) == 1 and (i == j or completions[0] in (i, j)),
                f"cyclic endpoint loss {(i, j)}")
        omitted_endpoints = int(completions[0] == i) + int(completions[0] == j)
        require(omitted_endpoints <= 1, f"cyclic pair loses two endpoints {(i, j)}")
    for u, v, a, b, c in product(labels, repeat=5):
        require(not {triple(u, v, a), triple(u, v, b), triple(u, v, c), triple(a, b, c)} <= cyclic,
                f"F in the cyclic template: {u, v, a, b, c}")
    for x, y, a, b, c, z in product(labels, repeat=6):
        positive = {triple(x, a, b), triple(y, a, b), triple(x, c, z)}
        require(not positive <= cyclic or triple(y, c, z) in cyclic,
                f"J in the cyclic template: {x, y, a, b, c, z}")
    print(f"Template rules: {free_count}/1024 free three-label masks, "
          "arc exclusions, 243 cyclic words, six completion classes and absence of F and J verified")


def check_exact_constants():
    # Each ordered injection is included whenever the sample contains its six vertices.
    # Algebraically, comb(n, 7) == (n)_6 * (n - 6) / 7!, so the n - 6 cancels.
    for n in range(7, 41):
        multiplicity = Fraction(comb(n - 6, 1), comb(n, 7))
        require(multiplicity == Fraction(factorial(7), perm(n, 6)),
                f"discrepancy normalization n={n}, multiplicity={multiplicity}")
    upper = Fraction(28263300811306191, factorial(7) * 10**14)
    gap = Fraction(561, 10000) - upper
    require(upper == Fraction(3140366756811799, 56000000000000000) and gap > 0,
            f"discrepancy constant {upper} with gap {gap}")
    # For M >= 2, D >= 6 and the edit cost is at most (12 D + 17/2) a n^3.
    require(8 * factorial(3) >= Fraction(17, 2) and Fraction(20, 6) >= 1,
            "rounding and balance edit budget")
    crossing_gap = Fraction(1, 3) - Fraction(4683, 10000) * Fraction(2, 3)
    require(crossing_gap == Fraction(317, 15000), f"crossing-link density gap {crossing_gap}")
    require(Fraction(1, 3) / 6 == Fraction(1, 18), "internal path threshold")
    print(f"Exact arithmetic: discrepancy normalization 7!/(n)_6, scaled constant {upper}, "
          f"positive gap {gap}, crossing-link density gap {crossing_gap}")


if __name__ == "__main__":
    check_link_closure()
    check_matched_copies()
    check_crossing_link()
    check_template_local_rules()
    check_exact_constants()
    print("ALL CHECKS PASSED")
