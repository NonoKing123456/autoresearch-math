from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product
from pathlib import Path
import subprocess


ZERO = Fraction(0)


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def triple(a, b, c):
    return tuple(sorted((a, b, c)))


def windows(word):
    return {triple(word[i], word[(i + 1) % 5], word[(i + 2) % 5]) for i in range(5)}


@lru_cache(maxsize=None)
def words_by_support(labels):
    return tuple({frozenset(windows(word)) for word in product(range(labels), repeat=5)})


class GraphSpace:
    def __init__(self, size):
        self.vertices = tuple(range(size))
        self.bits = {edge: 1 << i for i, edge in enumerate(combinations(self.vertices, 3))}
        self.cycles = {
            self.mask(windows(word))
            for block in combinations(self.vertices, 5)
            for tail in permutations(block[1:])
            for word in [(block[0], *tail)]
        }

    def edge(self, a, b, c):
        return self.bits.get(triple(a, b, c), 0)

    def mask(self, edges):
        return sum(self.bits[edge] for edge in {triple(*edge) for edge in edges})

    def free(self, graph):
        return all(graph & cycle != cycle for cycle in self.cycles)


def run_scan():
    binary = Path(__file__).resolve().with_name("gate2_independent_scan.exe")
    child = subprocess.run([str(binary)], check=False, capture_output=True, text=True)
    print(child.stdout, end="", flush=True)
    if child.stderr:
        print(child.stderr, end="", flush=True)
    require(child.returncode == 0, f"seven-vertex scanner exited {child.returncode}")


def link_closure(space, free_masks):
    families = [{11}, {11}, {10}, {10, 11}]
    targets = [{2, 8}, {2}, {0, 2, 3, 6}, {0, 1, 2, 3, 6}]
    distinct = [0] * 4
    diagonal = [0] * 4
    for graph in free_masks:
        def flag(b, c):
            return sum(
                weight for weight, slots in [(1, (0, 1, b)), (1, (0, 1, c)),
                                             (3, (0, b, c)), (6, (1, b, c))]
                if graph & space.edge(*slots)
            )

        for j, (tail, head) in enumerate(zip(families, targets)):
            if flag(2, 3) not in tail:
                continue
            diagonal[j] += 1
            require(flag(3, 3) in head, f"link closure j={j}, diagonal mask={graph}")
            if flag(2, 4) in tail:
                distinct[j] += 1
                require(flag(3, 4) in head, f"link closure j={j}, distinct mask={graph}")
    require(all(distinct) and all(diagonal), "all closure families must have triggered")
    print(f"Link closure: {len(free_masks)} free masks of 1024, "
          f"distinct triggers={distinct}, diagonal triggers={diagonal}")


def template_words():
    def force_cycle(name, required, labels):
        allowed = {triple(*edge) for edge in required}
        require(any(witness <= allowed for witness in words_by_support(labels)),
                f"template implication {name}")

    force_cycle("no homogeneous triple", [(0, 0, 0)], 1)
    force_cycle("no opposite arcs", [(0, 0, 1), (0, 1, 1)], 2)
    force_cycle("out-neighbour excluded", [(0, 0, 1), (0, 0, 2), (0, 1, 2)], 3)
    force_cycle("in-neighbour excluded", [(0, 0, 1), (0, 2, 2), (0, 1, 2)], 3)
    force_cycle("endpoints adjacent", [(0, 0, 1), (1, 1, 2), (0, 1, 2)], 3)
    force_cycle("no common neutral label",
                [(0, 1, 2), (2, 2, 3), (0, 2, 3), (1, 2, 3)], 4)
    successor_triples = [(*pair, 3) for pair in combinations_with_replacement(range(3), 2)]
    for internal in combinations_with_replacement(range(3), 3):
        force_cycle("no internal triple", [internal, *successor_triples], 4)
    cyclic = {triple(i, i, (i + 1) % 3) for i in range(3)}
    require(not any(witness <= cyclic for witness in words_by_support(3)),
            "cyclic template freeness")
    for i, j in product(range(3), repeat=2):
        completions = {h for h in range(3) if triple(i, j, h) in cyclic}
        require(completions == {(1 - i - j) % 3}, f"cyclic pair completion {i},{j}")
    require(all(any({i, j} <= {(k + t) % 5 for t in range(3)} for k in range(5))
                for i, j in combinations(range(5), 2)), "windows cover all position pairs")
    print("Cyclic template: 243 words excluded and nine ordered pair types have one completion")
    print("Template equality: six local exclusions and all ten internal multiset variants verified")


class Goodness:
    def __init__(self, size):
        self.space = GraphSpace(size)
        self.tests = []
        for block in combinations(range(size), 5):
            for a, b, c in combinations(block, 3):
                u, v = sorted(set(block) - {a, b, c})
                trigger = self.space.mask([(a, b, c), (a, u, v), (b, u, v), (c, u, v)])
                leaf_pairs = list(combinations((a, b, c), 2))
                ends_u = tuple(self.space.edge(*pair, u) for pair in leaf_pairs)
                ends_v = tuple(self.space.edge(*pair, v) for pair in leaf_pairs)
                outsiders = [
                    self.space.mask([triple(*pair, z) for pair in leaf_pairs])
                    for z in range(size) if z not in block
                ]
                self.tests.append((trigger, ends_u, ends_v, outsiders))

    def good(self, graph):
        if not self.space.free(graph):
            return False
        for trigger, ends_u, ends_v, outsiders in self.tests:
            if graph & trigger != trigger:
                continue
            u_pattern = tuple(bool(graph & edge) for edge in ends_u)
            v_pattern = tuple(bool(graph & edge) for edge in ends_v)
            if u_pattern != v_pattern or u_pattern.count(True) != 1:
                return False
            if any((graph & mask).bit_count() != 1 for mask in outsiders):
                return False
        return True


def link_masks(pair_order, position, space):
    subset_masks = [0]
    for i, j in pair_order:
        edge = space.edge(i, j, position)
        subset_masks += [mask | edge for mask in subset_masks]
    return subset_masks


def matched_test():
    # In the base, positions are a,b,u,v,c. The replacement is position 5.
    a, b, u, v, c, replacement = range(6)
    m_edges = set(combinations((a, b, u, v), 3)) | {(a, b, c), (u, v, c)}
    good6, good7 = Goodness(6), Goodness(7)
    root_space = good6.space
    replacement_edges = {triple(*(replacement if x == u else x for x in edge))
                         for edge in m_edges}
    duplicate_core = root_space.mask(m_edges | replacement_edges)
    unspecified = [root_space.edge(u, replacement, x) for x in (a, b, v, c)]
    valid_cores = []
    for choice in product((False, True), repeat=4):
        graph = duplicate_core | sum(bit for bit, on in zip(unspecified, choice) if on)
        if good6.good(graph):
            valid_cores.append(graph)
    require(valid_cores == [duplicate_core], "unique six-vertex core")

    base_pairs = list(combinations(range(5), 2))
    new_pairs = [(x, replacement) for x in range(5)]
    extended_links = link_masks(base_pairs + new_pairs, 6, good7.space)
    # The link labels are encoded so its low ten bits are exactly the base.
    upairs = 1 << (len(base_pairs) + u)
    u_completions = set()
    good_link_count = 0
    core_in_seven = good7.space.mask(m_edges | replacement_edges)
    for key, link in enumerate(extended_links):
        if good7.good(core_in_seven | link):
            good_link_count += 1
            if key & upairs:
                u_completions.add(key & ((1 << len(base_pairs)) - 1))

    def swap_stems(x):
        return v if x == u else u if x == v else x

    swap_bits = [1 << base_pairs.index(tuple(sorted((swap_stems(i), swap_stems(j)))))
                 for i, j in base_pairs]
    v_completions = {sum(bit for i, bit in enumerate(swap_bits) if key & (1 << i))
                     for key in u_completions}
    base_core = root_space.mask(m_edges)
    base_links = link_masks(base_pairs, 5, root_space)
    weights = {(a, b): 2, (u, v): 2, (a, u): 1, (a, v): 1, (b, u): 1, (b, v): 1}
    scores = []
    for key, link in enumerate(base_links):
        if good6.good(base_core | link):
            base_weight = sum(weights.get(pair, 0) for i, pair in enumerate(base_pairs)
                              if key & (1 << i))
            scores.append(base_weight + 3 * (key in u_completions) + 3 * (key in v_completions))
    require((good_link_count, len(scores), max(scores, default=-1)) == (33, 17, 4),
            f"matched enumeration found {good_link_count}, {len(scores)}, {scores}")
    require(sum(weights.values()) + 3 + 3 == 14 and Fraction(14, 3) > 4,
            "matched sample expectation contradiction")
    print(f"Matched copies: one of 16 cores, {good_link_count} of 32768 extensions, "
          f"{len(scores)} of 1024 base links, maximum weight={max(scores)} < 14/3")


def affine_degree(permitted, sizes, i, j):
    slope = intercept = 0
    for h, (a, b) in enumerate(sizes):
        if triple(i, j, h) in permitted:
            slope += a
            intercept += b - (h == i) - (h == j)
    return slope, intercept


def structural_tests(space, free_masks):
    # The strings describe the five edges available if the stated premises
    # hold, in the vertex names of each argument.
    witness_tests = {
        "cross link": "abp abq xbp xpq xaq",
        "different stem attachments": "uab abc vbc uvc uva",
        "closing a tight path": "abc bcd uab uad ucd",
        "forcing TUU sparse": "pqu qut utv tvp vpq",
        "sparse exceptional vertex": "sau aut utv tvs vsa",
    }
    for name, edges in witness_tests.items():
        relabel = {vertex: i for i, vertex in enumerate(sorted(set(edges) - {" "}))}
        premise = space.mask(triple(*(relabel[vertex] for vertex in edge)) for edge in edges.split())
        require(not space.free(premise), f"cycle witness {name}")

    extension = {(0, 0, 1), (0, 2, 2), (1, 1, 1), (1, 1, 2), (1, 2, 2),
                 (0, 1, 3), (0, 2, 3)}
    count = 0
    for word in product(range(4), repeat=5):
        if word.count(3) <= 1 and (0 in word or 3 in word):
            count += 1
            require(not windows(word) <= extension, f"extension cycle {word}")
    require(count == 616, f"extension word count {count}")

    obstruction = {(0, 0, 1), (0, 0, 2), (1, 1, 2)}
    obstruction_count = 0
    for word in product(range(3), repeat=5):
        if word.count(2) <= 1:
            obstruction_count += 1
            require(not windows(word) <= obstruction, f"obstruction cycle {word}")
    require(obstruction_count == 112, f"obstruction word count {obstruction_count}")
    for pair, expected in {(0, 0): (1, 1), (0, 1): (1, -2),
                           (0, 2): (1, -2), (1, 2): (1, -1)}.items():
        require(affine_degree(obstruction, [(1, -1), (1, 0), (0, 1)], *pair) == expected,
                f"obstruction affine codegree {pair}")
    extension_only = extension - {(1, 1, 1), (1, 1, 2), (1, 2, 2)}
    apex_degrees = {(0, 0): (1, 0), (0, 1): (1, 0), (0, 2): (1, 0),
                    (0, 3): (2, 0), (1, 3): (1, 0), (2, 3): (1, 0), (2, 2): (1, 0)}
    for pair, expected in apex_degrees.items():
        require(affine_degree(extension_only, [(1, 0)] * 3 + [(0, 1)], *pair)
                == expected, f"extension affine codegree {pair}")

    # For a TUU edge, fix t=0,u=1,v=2,p=3,q=4. For each q in S,
    # the two completion sets of p may use q at most once.
    mixed_masks = 0
    overlap_masks = 0
    for graph in free_masks:
        if not graph & space.edge(0, 1, 2):
            continue
        mixed_masks += 1
        root_edges = [(0, 1, 3), (0, 2, 3), (0, 1, 4), (0, 2, 4)]
        if all(graph & space.edge(*edge) for edge in root_edges):
            overlap_masks += 1
            require(not (graph & space.edge(1, 3, 4) and graph & space.edge(2, 3, 4)),
                    f"mixed overlap inequality at mask {graph}")
    require(mixed_masks == 361 and overlap_masks > 0, "mixed overlap enumeration coverage")
    print(f"Crossing link and residual: {count} extension words, {obstruction_count} example "
          f"words, 11 affine pair counts, {mixed_masks} free mixed masks "
          f"and {overlap_masks} overlap triggers")


def moment_checks(space, free_masks):
    n = len(space.vertices)
    checked = 0
    for graph in free_masks:
        edges = [edge for edge, bit in space.bits.items() if graph & bit]
        links = [{tuple(v for v in edge if v != x) for edge in edges if x in edge}
                 for x in space.vertices]
        s = [Fraction(2 * len(link), n * n) for link in links]
        p = sum(s, ZERO) / n
        variance = sum(((sx - p) ** 2 for sx in s), ZERO) / n
        weights = [(1 + sx - p) / n for sx in s]
        require(min(weights) >= 0 and sum(weights, ZERO) == 1,
                f"probability weighting for mask {graph}")
        reweighted = 6 * sum((weights[a] * weights[b] * weights[c] for a, b, c in edges), ZERO)
        require(reweighted >= p + variance, f"weighted variance inequality for mask {graph}")
        overlap = [[Fraction(2 * len(x & y), n * n) for y in links] for x in links]
        relaxed = sum((overlap[i][j] * (s[i] - overlap[i][j])
                       for i, j in product(range(n), repeat=2)), ZERO) / n**2
        completed_square = sum(((s[i] + s[j]) ** 2 / 16
                                for i, j in product(range(n), repeat=2)), ZERO) / n**2
        require(relaxed <= completed_square == p * p / 4 + variance / 8,
                f"completed square for mask {graph}")
        checked += 1

    k = Fraction("0.4683")
    bound = k**2 / 4
    require(Fraction(5, 128) < bound == Fraction("0.0548262225"),
            "discrepancy constant and low-density range")
    require(Fraction(1, 4) < k and 2 * (k + Fraction(1, 4)) - 1 >= 0,
            "nonnegative linear factor for the high-density range")
    require(Fraction(28263300811306191, 5040 * 10**14)
            == Fraction(3140366756811799, 56000000000000000) < Fraction("0.0561"),
            "optional discrepancy certificate normalization")
    require(Fraction(39045, 100000) == Fraction("0.39045"), "codegree threshold")
    # D is at least 3! because M is at least two. The small-error estimate
    # is (12 D + 17/2) a; the large-error case uses a >= 1/(6 D).
    require(Fraction(17, 2) <= 8 * 6 and Fraction(20, 6) >= 1,
            "rounding edit coefficients")
    print(f"Exact moments: {checked} free five-graphs, 0.0548262225 = {bound}, "
          "optional normalization < 0.0561, rounding coefficient bounds verified")


def discrepancy_count():
    space = GraphSpace(6)
    graph = space.mask([(0, 2, 3), (1, 2, 3), (0, 4, 5), (0, 2, 4)])
    require(space.free(graph), "six-vertex discrepancy example is free")

    def pattern(slots):
        x, y, a, b, c, z = slots
        return (graph & space.edge(x, a, b) and graph & space.edge(y, a, b)
                and graph & space.edge(x, c, z) and not graph & space.edge(y, c, z))

    n = len(space.vertices)
    injective = sum(1 for slots in permutations(space.vertices) if pattern(slots))
    relaxed = sum(1 for slots in product(space.vertices, repeat=6) if pattern(slots))
    pairs = list(product(space.vertices, repeat=2))
    neighbourhood = {pair: {h for h in space.vertices if graph & space.edge(*pair, h)}
                     for pair in pairs}
    products = sum(len(a & b) * len(a ^ b) for a, b in product(neighbourhood.values(), repeat=2))
    require(0 < injective < relaxed and products == 2 * relaxed,
            "independent discrepancy counts with and without repetitions")
    require(products - 2 * injective <= 30 * n**5, "collision error bound")
    print(f"Discrepancy counts on a free six-graph: J={injective}, "
          f"relaxed J={relaxed}, neighbourhood products={products}")


def main():
    run_scan()
    space = GraphSpace(5)
    free_masks = [graph for graph in range(1 << len(space.bits)) if space.free(graph)]
    link_closure(space, free_masks)
    template_words()
    matched_test()
    structural_tests(space, free_masks)
    moment_checks(space, free_masks)
    discrepancy_count()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
