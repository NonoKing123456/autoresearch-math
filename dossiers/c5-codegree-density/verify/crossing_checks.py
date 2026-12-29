from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import perm


def require(condition, message):
    if not condition:
        print(f"FAIL {message}")
        raise SystemExit(1)


def windows(word):
    return {
        tuple(sorted(word[(i + j) % 5] for j in range(3)))
        for i in range(5)
    }


def check_crossing_extensions():
    # A, T, U, and the exceptional singleton X, respectively.
    a, t, u, x = range(4)
    added = {(a, a, t), (a, u, u), (a, t, x), (a, u, x)}
    residual = {(t, t, t), (t, t, u), (t, u, u)}
    checked = 0
    for word in product(range(4), repeat=5):
        if word.count(x) > 1 or set(word) <= {t, u}:
            continue
        require(not windows(word) <= added | residual, f"extension cycle {word}")
        checked += 1
    require(checked == 616, "extension word count")
    print(f"Crossing extension: {checked} words containing A or the exceptional root excluded")

    # The middle cross pair (a0,b0) has distinct completions a1 and b1.
    # Enumerate all ways the root crossing pairs could be present.
    a0, a1, b0, b1, root = range(5)
    root_pairs = [(a0, b0), (a0, b1), (a1, b0), (a1, b1)]
    internal = {(a0, a1, b0), (a0, b0, b1)}
    forcing_pairs = {(a0, b1), (a1, b0), (a1, b1)}
    cycles = {frozenset(windows(word)) for word in permutations(range(5))}
    for choices in product((0, 1), repeat=4):
        present = {pair for pair, is_present in zip(root_pairs, choices) if is_present}
        edges = internal | {(*pair, root) for pair in present}
        found = any(cycle <= edges for cycle in cycles)
        require(found == (forcing_pairs <= present), f"root pair configuration {choices}")

    # Two internal edges on consecutive triples of a four-vertex path.
    # A fifth vertex completing the three marked pairs closes the path.
    path = {(0, 1, 2), (1, 2, 3)}
    closure = {(0, 1, 4), (0, 3, 4), (2, 3, 4)}
    require(any(cycle <= path | closure for cycle in cycles), "four-vertex path closure")
    # Fix one TUU edge and allow every TTU edge on these five vertices.
    t_labels = {0, 1, 2}
    one_tuu = (0, 3, 4)
    ttu = {edge for edge in combinations(range(5), 3) if len(t_labels.intersection(edge)) == 2}
    require(any(cycle <= ttu | {one_tuu} for cycle in cycles), "one TUU and four TTU")
    print("Crossing local implications: 16 link configurations, three path-closing pairs,"
          " and one TUU plus four TTU")


def check_attaining_family():
    a, t, u, x = range(4)
    signatures = {(a, a, t), (a, u, u), (t, t, u), (a, t, x), (a, u, x)}
    # A, T, U have size m and X has size 1. Coefficients are (m, constant).
    sizes = ((1, 0), (1, 0), (1, 0), (0, 1))
    expected = {
        (a, a): (1, 0), (a, t): (1, 0), (a, u): (1, 0), (a, x): (2, 0),
        (t, t): (1, 0), (t, u): (1, -1), (t, x): (1, 0),
        (u, u): (1, 0), (u, x): (1, 0),
    }
    for i, j in combinations_with_replacement(range(4), 2):
        if i == j == x:
            continue
        allowable = [h for h in range(4) if tuple(sorted((i, j, h))) in signatures]
        codegree = (
            sum(sizes[h][0] for h in allowable),
            sum(sizes[h][1] - (i == h) - (j == h) for h in allowable),
        )
        require(codegree == expected[i, j], f"affine codegree for pair {(i, j)}")
    for m in (2, 3):
        labels = [a] * m + [t] * m + [u] * m + [x]
        edges = {v for v in combinations(range(len(labels)), 3)
                 if tuple(sorted(labels[i] for i in v)) in signatures}
        for i, j in combinations(range(len(labels)), 2):
            slope, offset = expected[tuple(sorted((labels[i], labels[j])))]
            direct = sum(i in e and j in e for e in edges)
            require(direct == slope * m + offset, f"direct degree m={m}, pair {(i, j)}")
    print("Crossing sharpness: 9 affine pair types on n=3m+1; d=m-1 for every m>=2")


def check_cyclic_lower_bound():
    cyclic = {sig for sig in combinations_with_replacement(range(3), 3)
              if sum(sig) % 3 == 1}
    require(all(not windows(word) <= cyclic for word in product(range(3), repeat=5)),
            "balanced cyclic family")
    for i, j in combinations_with_replacement(range(3), 2):
        completions = [h for h in range(3) if tuple(sorted((i, j, h))) in cyclic]
        require(len(completions) == 1, f"cyclic completion {i},{j}")
        h, = completions
        require((i == h) + (j == h) <= 1, f"deleted endpoint count {i},{j}")
    def is_edge(i, j, h):
        return tuple(sorted((i, j, h))) in cyclic

    for x, y, a, b, c, z in product(range(3), repeat=6):
        require(not (is_edge(x, a, b) and is_edge(y, a, b) and is_edge(x, c, z)
                     and not is_edge(y, c, z)), "cyclic J witness")
        require(not (is_edge(x, y, a) and is_edge(x, y, b) and is_edge(x, y, c)
                     and is_edge(a, b, c)), "cyclic F witness")
    print("Cyclic lower bound: 243 words excluded; all 6 pair types lose at most one endpoint")
    print("Cyclic stability: 729 class assignments exclude J and F witnesses")


def check_discrepancy_normalization():
    require(perm(7, 6) == 5040, "seven-vertex ordered six-tuple count")
    scaled = Fraction(28263300811306191, 5040 * 10**14)
    written = Fraction(3140366756811799, 56000000000000000)
    target = Fraction(561, 10000)
    require(scaled == written, "two discrepancy normalizations")
    require(target > scaled, "strict discrepancy margin")
    print(f"Discrepancy scaling: stated fractions agree; exact margin {target - scaled}")


def main():
    check_crossing_extensions()
    check_attaining_family()
    check_cyclic_lower_bound()
    check_discrepancy_normalization()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

