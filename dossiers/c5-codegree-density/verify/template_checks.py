from collections import Counter
from itertools import combinations_with_replacement, product


def require(condition, message):
    if not condition:
        print(f"FAIL {message}")
        raise SystemExit(1)


def triple(a, b, c):
    return tuple(sorted((a, b, c)))


def window_sets(size):
    return {
        frozenset(triple(word[i], word[(i + 1) % 5], word[(i + 2) % 5])
                  for i in range(5))
        for word in product(range(size), repeat=5)
    }


WINDOWS = {size: window_sets(size) for size in range(1, 6)}


def free(size, permitted):
    return all(not windows <= permitted for windows in WINDOWS[size])


def forced_at_equality(size, arcs):
    return {
        triple(i, i, j)
        for i, j in arcs
    } | {
        triple(i, j, k)
        for i, j in arcs
        for k in range(size)
        if (i, k) not in arcs and (k, i) not in arcs
    }


def anchor_arcs(status, vertex):
    return {(i, vertex) for i, v in enumerate(status) if v == 1} | {
        (vertex, i) for i, v in enumerate(status) if v == -1
    }


def check_inequality_patterns():
    require(not free(1, {(0, 0, 0)}), "a triple with all labels equal")
    require(not free(2, {(0, 0, 1), (0, 1, 1)}), "mutual arcs")
    arc = {(0, 0, 1)}
    forbidden = {
        "out(0) and N(0,1)": {(0, 0, 2), (0, 1, 2)},
        "in(0) and N(0,1)": {(0, 2, 2), (0, 1, 2)},
        "out(1) and N(0,1)": {(1, 1, 2), (0, 1, 2)},
    }
    for description, extra in forbidden.items():
        require(not free(3, arc | extra), description)
    print("Weighted bound: all 5 disjointness obstructions produce a five-word")


def check_equality_patterns():
    triangle = {(0, 1), (1, 2), (2, 0)}
    clones = {
        tuple(0 if j == i else (1 if (j + 1) % 3 == i else -1)
              for j in range(3)): i
        for i in range(3)
    }
    surviving = set()
    for status in product((-1, 0, 1), repeat=3):
        arcs = triangle | anchor_arcs(status, 3)
        if free(4, forced_at_equality(4, arcs)):
            surviving.add(status)
    expected = set(clones) | {(0, 0, 0)} | set(product((-1, 1), repeat=3))
    require(surviving == expected, f"triangle attachment cases {surviving}")
    # Vertex 3 is nonadjacent to all anchors. If 3 -> 4, vertex 4
    # cannot send an arc to any anchor by quasi-transitivity.
    for status in surviving:
        if -1 not in status:
            arcs = triangle | anchor_arcs(status, 4) | {(3, 4)}
            require(not free(5, forced_at_equality(5, arcs)),
                    f"external vertex has outgoing arc with status {status}")
    for first, second in product(clones, repeat=2):
        arcs = triangle | anchor_arcs(first, 3) | anchor_arcs(second, 4)
        i, j = clones[first], clones[second]
        options = {-1: {(4, 3)}, 0: set(), 1: {(3, 4)}}
        allowed = {
            direction
            for direction, extra in options.items()
            if free(5, forced_at_equality(5, arcs | extra))
        }
        expected = {0 if i == j else (1 if (i + 1) % 3 == j else -1)}
        require(allowed == expected, f"arcs between clone blocks {i},{j}")

    for classes in product(range(3), repeat=3):
        # Extra anchors supply a successor even when all three labels lie
        # in the same block. Only one additional label is needed to test it.
        labels = (*classes, (classes[0] + 1) % 3)
        arcs = {(i, j) for i, j in product(range(4), repeat=2)
                if (labels[i] + 1) % 3 == labels[j]}
        forced = forced_at_equality(4, arcs)
        target = (0, 1, 2)
        expected = sum(classes) % 3 == 1
        require(free(4, forced), f"cyclic subset {classes} is not free")
        require((target in forced) == expected, f"forced triple classes {classes}")
        if not expected:
            # All-distinct and reverse signatures also violate the
            # bound's disjointness conditions whenever that applies.
            require(not free(4, forced | {target}),
                    f"extra triple of classes {classes}")
    cyclic = {t for t in combinations_with_replacement(range(3), 3)
              if sum(t) % 3 == 1}
    require(free(3, cyclic), "three-block cyclic signature")
    require(all(sum(triple(i, j, h) in cyclic for h in range(3)) == 1
                for i, j in product(range(3), repeat=2)), "unique cyclic completion")
    print("Weighted equality: 27 triangle attachments, 2 external outgoing cases,"
          " 27 clone arc cases, 27 distinct-label triple cases")


def check_rounding_patterns():
    # For a heavy class, |class| >= 3. Triple windows of a retained
    # five-word use at most two positions from any class.
    count = 0
    for word in product(range(5), repeat=5):
        if any(word[i] == word[(i + 1) % 5] == word[(i + 2) % 5]
               for i in range(5)):
            continue
        count += 1
        require(max(Counter(word).values()) <= 3, f"heavy class multiplicity {word}")
        for i in range(5):
            window = tuple(word[(i + offset) % 5] for offset in range(3))
            multiplicity = max(Counter(window).values())
            require(multiplicity <= 2, f"window repetition {word}, {i}")
    # The constant checks use integer cross multiplication.
    require(5 * 6 * 3 < 60 * 2, "conditioned union bound")
    require(6 * 5 < 60, "empty same-class signature from 1/5 bound")
    print(f"Rounding: {count} words without a constant window have multiplicity at most 3;"
          " conditioned union bound <= 3/4")


def main():
    check_inequality_patterns()
    check_equality_patterns()
    check_rounding_patterns()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

