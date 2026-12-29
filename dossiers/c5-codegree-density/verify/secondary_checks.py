"""Exact finite checks for Appendices B–D and the normalization in Appendix A."""

from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}")
        raise SystemExit(1)


def windows(word):
    return {
        tuple(sorted((word[i], word[(i + 1) % 5], word[(i + 2) % 5])))
        for i in range(5)
    }


class GraphTests:
    def __init__(self, size):
        self.size = size
        self.bits = {triple: 1 << i for i, triple in enumerate(combinations(range(size), 3))}
        self.cycles = set()
        self.copies = []
        for vertices in combinations(range(size), 5):
            for tail in permutations(vertices[1:]):
                self.cycles.add(self.mask(windows((vertices[0], *tail))))
            for leaf in combinations(vertices, 3):
                stem = tuple(v for v in vertices if v not in leaf)
                required = self.mask([leaf, *((*stem, a) for a in leaf)])
                pairs = tuple(combinations(leaf, 2))
                endpoints = [tuple(self.bit(*pair, v) for pair in pairs) for v in stem]
                outsiders = [tuple(self.bit(*pair, v) for pair in pairs)
                             for v in range(size) if v not in vertices]
                self.copies.append((required, endpoints, outsiders))

    def bit(self, *vertices):
        return self.bits[tuple(sorted(vertices))]

    def mask(self, edges):
        result = 0
        for triple in edges:
            result |= self.bit(*triple)
        return result

    def free(self, mask):
        return all(mask & cycle != cycle for cycle in self.cycles)

    def good(self, mask):
        if not self.free(mask):
            return False
        for required, (first, second), outside in self.copies:
            if mask & required != required:
                continue
            left = tuple(bool(mask & bit) for bit in first)
            right = tuple(bool(mask & bit) for bit in second)
            if left != right or sum(left) != 1:
                return False
            if any(sum(bool(mask & bit) for bit in triple) != 1 for triple in outside):
                return False
        return True


def all_links(graph, root):
    edges = [graph.bit(a, b, root) for a, b in combinations(range(root), 2)]
    result = [0]
    for bit in edges:
        result.extend([link | bit for link in result])
    return result


def duplicate_test():
    a, b, u, v, c, duplicate, w = range(7)
    g6 = GraphTests(6)
    g7 = GraphTests(7)
    original = [*combinations((a, b, u, v), 3), (a, b, c), (u, v, c)]
    copied = [tuple(duplicate if x == u else x for x in triple) for triple in original]
    optional = [(u, duplicate, other) for other in (a, b, v, c)]
    good_settings = []
    for values in product((False, True), repeat=4):
        extra = [triple for triple, present in zip(optional, values) if present]
        core = [*original, *copied, *extra]
        if g6.good(g6.mask(core)):
            good_settings.append((values, core))
    require([values for values, _ in good_settings] == [(False,) * 4], "duplicate cores")

    core = g7.mask(good_settings[0][1])
    projection = set()
    root_pairs = list(combinations(range(5), 2))
    good_links = 0
    for link in all_links(g7, w):
        if not g7.good(core | link):
            continue
        good_links += 1
        if link & g7.bit(u, duplicate, w):
            projection.add(frozenset(pair for pair in root_pairs if link & g7.bit(*pair, w)))

    def swap(pair):
        return tuple(sorted(v if x == u else u if x == v else x for x in pair))

    weights = {(a, b): 2, (u, v): 2, (a, u): 1, (a, v): 1, (b, u): 1, (b, v): 1}
    scores = []
    first = g6.mask(original)
    for link in all_links(g6, duplicate):
        if not g6.good(first | link):
            continue
        present = frozenset(pair for pair in root_pairs if link & g6.bit(*pair, duplicate))
        value = sum(weights.get(pair, 0) for pair in present)
        value += 3 * (present in projection)
        value += 3 * (frozenset(map(swap, present)) in projection)
        scores.append(value)
    require(good_links == 33 and len(scores) == 17 and max(scores) == 4, "matched duplicate score")
    print(f"matched duplicates: cores=1/16 good extensions={good_links}/32768 "
          f"good base links={len(scores)}/1024 maximum={max(scores)}")


def signatures(words):
    return {tuple(sorted(word)) for word in words.split()}


def word_test():
    template_cases = {
        "iiiii": "iii", "iijij": "iij ijj", "iijih": "iij iih ijh",
        "ijihh": "iij ihh ijh", "iijhj": "iij ijh jjh",
        "ijhth": "ijh jht hht iht", "yabca": "yab abc yac yaa",
    }
    for word, allowed in template_cases.items():
        require(windows(word) == signatures(allowed), f"template word {word}")

    extension = signatures("001 022 111 112 122 013 023")
    count = 0
    for word in product("0123", repeat=5):
        if word.count("3") <= 1 and ("0" in word or "3" in word):
            count += 1
            require(not windows(word) <= extension, f"crossing-link extension word {word}")
    require(count == 616, "extension word count")

    example = signatures("001 002 112")
    example_count = 0
    for word in product("012", repeat=5):
        if word.count("2") <= 1:
            example_count += 1
            require(not windows(word) <= example, f"exceptional-vertex example word {word}")
    require(example_count == 112, "example word count")
    population = ((1, -1), (1, 0), (0, 1))  # (coefficient of m, constant)
    expected = {"00": (1, 1), "01": (1, -2), "02": (1, -2), "12": (1, -1), "11": (0, 1)}
    for pair, codegree in expected.items():
        counts = [label for label in "012" if tuple(sorted(pair + label)) in example]
        coefficient = sum(population[int(label)][0] for label in counts)
        constant = sum(population[int(label)][1] - pair.count(label) for label in counts)
        require((coefficient, constant) == codegree, f"example codegree for {pair}")
    print(f"word tests: {len(template_cases)} template identities, {count} extension words, "
          f"{example_count} example words, {len(expected)} affine codegrees")


def mixed_pair_test():
    g5 = GraphTests(5)
    t, u, v, p, q = range(5)
    base = g5.bit(t, u, v)
    common = g5.mask([(t, p, u), (t, p, v), (t, q, u), (t, q, v)])
    both_closers = g5.mask([(p, q, u), (p, q, v)])
    tested = 0
    for graph in range(1 << 10):
        if not graph & base or not g5.free(graph):
            continue
        tested += 1
        if graph & common == common:
            require(graph & both_closers != both_closers, f"mixed-pair collision mask {graph}")
    require(tested == 361, "mixed-pair free-mask count")
    print(f"mixed-pair inequality: {tested}/512 free masks containing the prescribed edge")


def normalization():
    normalized = Fraction(28263300811306191, factorial(7) * 10**14)
    claimed = Fraction(3140366756811799, 56000000000000000)
    gap = Fraction(561, 10000) - normalized
    require(normalized == claimed and gap > 0, "normalized discrepancy constant")
    print(f"discrepancy normalization={normalized} positive gap to 561/10000={gap}")


def main():
    normalization()
    duplicate_test()
    word_test()
    mixed_pair_test()


if __name__ == "__main__":
    main()
