from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations, product
from math import factorial
from pathlib import Path
import subprocess


def require(condition, message):
    if not condition:
        print(message, flush=True)
        raise SystemExit(1)


def signature(*labels):
    return tuple(sorted(labels))


def windows(word):
    return frozenset(signature(word[i], word[(i + 1) % 5], word[(i + 2) % 5])
                     for i in range(5))


@cache
def cycle_patterns(n):
    return set(map(windows, permutations(range(n), 5)))


def free(edges, n):
    return all(not pentagon <= edges for pentagon in cycle_patterns(n))


def all_subsets(items):
    items = tuple(items)
    for size in range(len(items) + 1):
        for members in combinations(items, size):
            yield set(members)


def words_on(allowed, labels, applies=lambda word: True):
    count = 0
    for word in product(labels, repeat=5):
        if applies(word):
            require(not windows(word) <= allowed, f"Supported word {word} in {allowed}")
            count += 1
    return count


def check_cyclic_construction():
    edges = {(0, 0, 1), (0, 2, 2), (1, 1, 2)}
    count = words_on(edges, range(3))
    for pair in combinations_with_replacement(range(3), 2):
        completions = [i for i in range(3) if signature(*pair, i) in edges]
        require(completions == [(1 - sum(pair)) % 3], f"Cyclic codegree error at {pair}")
        require(pair.count(completions[0]) <= 1, f"Cyclic completion loses two at {pair}")
    for u, v, a, b, c in product(range(3), repeat=5):
        require(not {signature(u, v, a), signature(u, v, b), signature(u, v, c),
                     signature(a, b, c)} <= edges, f"Cyclic F at {(u, v, a, b, c)}")
    for x, y, a, b, c, z in product(range(3), repeat=6):
        if {signature(x, a, b), signature(y, a, b), signature(x, c, z)} <= edges:
            require(signature(y, c, z) in edges, f"Cyclic J at {(x, y, a, b, c, z)}")
    print(f"Cyclic construction: {count} words excluded, six pair signatures verified, no F or J")


def check_template_obstructions():
    # Build minimal supports of the putative configurations, then search for
    # a cycle word directly. No candidate cycle word is prescribed.
    cases = {
        "loop triple": [(0, 0, 0)],
        "opposite arcs": [(0, 0, 1), (1, 1, 0)],
        "arc with an out-neighbor completion": [(0, 0, 1), (0, 0, 2), (0, 1, 2)],
        "arc with an in-neighbor completion": [(0, 0, 1), (2, 2, 0), (0, 1, 2)],
        "two-edge path with neutral endpoints at equality": [(0, 0, 1), (1, 1, 2), (0, 1, 2)],
        "common neutral of an arc at equality": [(0, 0, 1), (0, 1, 2), (2, 2, 3),
                                                  (0, 2, 3), (1, 2, 3)],
    }
    # An internal multiset can use one, two, or three distinct labels.
    for arity, internal in enumerate(((0, 0, 0), (0, 0, 1), (0, 1, 2)), 1):
        labels = set(internal)
        successor = max(labels) + 1
        cases[f"internal triple with {arity} labels"] = [internal, *(
            (*pair, successor) for pair in combinations_with_replacement(sorted(labels), 2)
        )]
    for name, triples in cases.items():
        edges = {signature(*edge) for edge in triples}
        labels = sorted({i for edge in edges for i in edge})
        witness = next((word for word in product(labels, repeat=5) if windows(word) <= edges), None)
        require(witness is not None, f"Missing template obstruction: {name}")
    print(f"Weighted-template proof: {len(cases)} obstruction cases have five-word witnesses")


def check_link_and_mixed_inequalities():
    closure = [({11}, {2, 8}), ({11}, {2}), ({10}, {0, 2, 3, 6}),
               ({10, 11}, {0, 1, 2, 3, 6})]
    required_windows = {
        "cross pair": {(1, 2, 3), (2, 3, 4), (0, 1, 2), (0, 1, 4), (0, 3, 4)},
        "outside apex and internal path": {(1, 2, 3), (2, 3, 4), (0, 1, 2), (0, 1, 4), (0, 3, 4)},
        "one TUU edge and four TTU edges": {(1, 2, 4), (0, 3, 4), (0, 1, 4), (0, 2, 3), (1, 2, 3)},
        "sparse link reference vertex": {(0, 1, 2), (1, 2, 3), (2, 3, 4), (0, 3, 4), (0, 1, 4)},
    }
    for name, edges in required_windows.items():
        require(not free(edges, 5), f"Closing configuration {name} admits a free mask")
    cycle_count = mixed_count = 0
    for edges in all_subsets(combinations(range(5), 3)):
        if not free(edges, 5):
            continue
        cycle_count += 1

        def f(b, c):
            terms = ((1, (0, 1, b)), (1, (0, 1, c)), (3, (0, b, c)), (6, (1, b, c)))
            return sum(weight for weight, triple in terms if signature(*triple) in edges)

        for flag_class, (kernel, dominating) in enumerate(closure):
            for b, c, d in product(range(2, 5), repeat=3):
                if f(b, c) in kernel and f(b, d) in kernel:
                    require(f(c, d) in dominating,
                            f"Link closure violation class {flag_class} on {edges}, {(b, c, d)}")

        # For t=0, u=1, v=2, p=3, q=4, p,q in S means they
        # both complete each of tu and tv. Their two links cannot overlap.
        if (0, 1, 2) in edges:
            mixed_count += 1
            prerequisite = {(0, 1, 3), (0, 2, 3), (0, 1, 4), (0, 2, 4)}
            forbidden = {(1, 3, 4), (2, 3, 4)}
            require(not prerequisite <= edges or not forbidden <= edges,
                    f"Mixed-pair disjointness violated on {edges}")
    require(mixed_count == 361, f"Unexpected mixed-pair scope: {mixed_count}")
    print(f"Link closure: four kernel classes on all {cycle_count} free five-vertex masks, including diagonals")
    print(f"Mixed-pair disjointness: all {mixed_count} free masks containing the fixed TUU edge")
    print(f"Crossing-link arguments: {len(required_windows)} closing configurations contain a cycle")


@cache
def stem_leaf_tests(n):
    tests = []
    for leaf in combinations(range(n), 3):
        other = set(range(n)).difference(leaf)
        for u, v in combinations(sorted(other), 2):
            stem = frozenset({leaf, *(signature(u, v, a) for a in leaf)})
            leaf_pairs = tuple(combinations(leaf, 2))
            completions = {z: tuple(signature(z, *pair) for pair in leaf_pairs) for z in other}
            outside = other.difference((u, v))
            tests.append((u, v, stem, completions, outside))
    return tests


def good(edges, n):
    if not free(edges, n):
        return False
    for u, v, stem, completions, outside in stem_leaf_tests(n):
        if stem <= edges:
            left = tuple(i for i, edge in enumerate(completions[u]) if edge in edges)
            right = tuple(i for i, edge in enumerate(completions[v]) if edge in edges)
            if len(left) != 1 or left != right:
                return False
            for z in outside:
                if sum(edge in edges for edge in completions[z]) != 1:
                    return False
    return True


def check_duplicate_test():
    a, b, c, u, v, new, witness = range(7)

    def matched(x, y):
        return set(combinations(sorted((a, b, x, y)), 3)) | {(a, b, c), signature(x, y, c)}

    first = matched(u, v)
    base_pairs = tuple(combinations(range(5), 2))
    core_pairs = tuple(combinations(range(6), 2))

    def projection_table(changed, kept):
        imposed = first | matched(new, kept)
        unspecified = [signature(changed, new, z) for z in (a, b, c, kept)]
        cores = [imposed | extra for extra in all_subsets(unspecified) if good(imposed | extra, 6)]
        require(len(cores) == 1 and cores[0] == imposed, f"Unexpected good duplicate cores for {changed}")
        projections = defaultdict(set)
        accepted = 0
        for pairs in all_subsets(core_pairs):
            augmented = cores[0] | {signature(*pair, witness) for pair in pairs}
            if good(augmented, 7):
                accepted += 1
                base_link = frozenset(pair for pair in pairs if new not in pair)
                projections[base_link].add(signature(changed, new) in pairs)
        require(accepted == 33, f"Unexpected good duplicate links for {changed}: {accepted}")
        return projections

    left = projection_table(u, v)
    right = projection_table(v, u)
    weights = {(a, b): 2, (u, v): 2, (a, u): 1, (a, v): 1, (b, u): 1, (b, v): 1}
    maximum = base_count = outcomes = 0
    # Join the two marginal tests only on the observed base link. This permits
    # all compatible independent completions and also covers coincident replacements.
    for pairs in all_subsets(base_pairs):
        if not good(first | {signature(*pair, new) for pair in pairs}, 6):
            continue
        base_count += 1
        fixed_score = sum(weights.get(pair, 0) for pair in pairs)
        for hit_left, hit_right in product(left[frozenset(pairs)], right[frozenset(pairs)]):
            outcomes += 1
            maximum = max(maximum, fixed_score + 3 * (hit_left + hit_right))
    require((base_count, maximum) == (17, 4), f"Duplicate test gives {base_count=}, {maximum=}")
    require(Fraction(maximum) < Fraction(sum(weights.values()) + 6, 3), "No duplicate weight gap")
    print(f"Matched duplicates: 1 surviving core and 33 links on each side, {base_count} good base links, "
          f"{outcomes} joined outcomes, maximum score {maximum} < 14/3")


def codegree_forms(sizes, edges):
    """For class sizes am+b, return the two integer coefficients per feasible pair type."""
    forms = {}
    for pair in combinations_with_replacement(range(len(sizes)), 2):
        uses = Counter(pair)
        if any(3 * sizes[label][0] + sizes[label][1] < count for label, count in uses.items()):
            continue
        slope = intercept = 0
        for label, (a, b) in enumerate(sizes):
            if signature(*pair, label) in edges:
                slope += a
                intercept += b - uses[label]
        forms[pair] = (slope, intercept)
    return forms


def check_crossing_examples():
    # A,T,U,x are encoded 0,1,2,3. A cycle meeting either new class
    # cannot occur even when all three signatures inside G are admitted.
    allowed = {(0, 0, 1), (0, 2, 2), (0, 1, 3), (0, 2, 3), (1, 1, 1), (1, 1, 2), (1, 2, 2)}
    extension_words = words_on(allowed, range(4), lambda w: w.count(3) <= 1 and (0 in w or 3 in w))
    sharp = allowed - {(1, 1, 1), (1, 2, 2)}
    words_on(sharp, range(4), lambda w: w.count(3) <= 1)
    forms = codegree_forms(((1, 0), (1, 0), (1, 0), (0, 1)), sharp)
    require(all(a >= 1 and 3 * a + b >= 2 for a, b in forms.values()) and (1, -1) in forms.values(),
            f"Sharpness example has unexpected codegrees: {forms}")

    # P,U,y are encoded 0,1,2, with y a singleton.
    example = {(0, 0, 1), (0, 0, 2), (1, 1, 2)}
    example_words = words_on(example, range(3), lambda w: w.count(2) <= 1)
    forms = codegree_forms(((1, -1), (1, 0), (0, 1)), example)
    expected = {(0, 0): (1, 1), (0, 1): (1, -2), (0, 2): (1, -2),
                (1, 1): (0, 1), (1, 2): (1, -1)}
    require(forms == expected, f"Unexpected exceptional-vertex example codegrees: {forms}")
    # P,U,y,A,x are encoded 0,1,2,3,4 in the lifted example.
    lifted = example | {(0, 3, 3), (2, 3, 3), (1, 1, 3),
                        (0, 3, 4), (1, 3, 4), (2, 3, 4)}
    lifted_sizes = ((1, -1), (1, 0), (0, 1), (1, 0), (0, 1))
    words_on(lifted, range(5), lambda w: w.count(2) <= 1 and w.count(4) <= 1)
    forms = codegree_forms(lifted_sizes, lifted)
    require(all(a >= 1 and 3 * a + b >= 1 for a, b in forms.values()) and (1, -2) in forms.values(),
            f"Lifted example has unexpected codegrees: {forms}")
    require(sum(a for a, _ in lifted_sizes) == 3 and sum(b for _, b in lifted_sizes) == 1,
            "Lifted example has unexpected size")
    u, v, a, b, c, z = (3, 3, 2, 0, 0, 0)
    require({signature(u, v, i) for i in (a, b, c)} | {
        signature(a, b, c), signature(z, a, b), signature(z, a, c)} <= lifted,
        "The stated labeling does not give F+ in the lifted example")
    require((extension_words, example_words) == (616, 112), "Unexpected number of words tested")
    print(f"Crossing link: {extension_words} extension words and {example_words} exceptional-example words "
          "excluded, sharp and exceptional-example codegrees verified as affine forms")


def check_normalization():
    value = Fraction(28263300811306191, factorial(7) * 10**14)
    stated = Fraction(3140366756811799, 56000000000000000)
    gap = Fraction(561, 10000) - value
    require(value == stated and gap > 0, f"Discrepancy normalization mismatch: {value}, {gap}")
    print(f"Conditional discrepancy normalization: {value}, positive margin {gap}")


def main():
    print("Seven-vertex enumeration", flush=True)
    scanner = Path(__file__).resolve().with_name("scan.exe")
    completed = subprocess.run([str(scanner)], check=False)
    require(completed.returncode == 0, f"Enumeration exited with {completed.returncode}")
    check_cyclic_construction()
    check_template_obstructions()
    check_link_and_mixed_inequalities()
    check_duplicate_test()
    check_crossing_examples()
    check_normalization()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
