"""Cold audit. All comparisons use integers. Run directly with Python 3.10+."""

from itertools import combinations, combinations_with_replacement, permutations
from math import factorial, prod


def weighted_audit():
    """Exhaust integer measures on K5, including zero and disjoint supports."""
    edges = list(combinations(range(5), 2))
    cycles = {4: [], 5: []}
    for k in cycles:
        for vertices in combinations(range(5), k):
            root, *others = vertices
            for tail in permutations(others):
                if tail[0] > tail[-1]:
                    continue
                order = (root,) + tail
                cycles[k].append(tuple(edges.index(tuple(sorted(pair))) for pair
                                       in zip(order, order[1:] + (root,))))
    assert [len(cycles[k]) for k in (4, 5)] == [15, 12]

    cases = 0
    for mass in (8, 10):
        hits = {4: 0, 5: 0}
        for measure in combinations_with_replacement(range(len(edges)), mass):
            w = [0] * len(edges)
            for edge in measure:
                w[edge] += 1
            for k, supports in cycles.items():
                value = sum(prod(w[e] for e in c) for c in supports)
                scaled = k**k * value
                assert scaled <= mass**k, (w, k)
                if scaled == mass**k:
                    hits[k] += 1
                    assert sorted(v for v in w if v) == [mass // k] * k
                    assert any(all(w[e] for e in c) for c in supports)
                # Check the derivative truncation on a deterministic subsample.
                if cases % 47 == 0:
                    deriv = [0] * len(edges)
                    for c in supports:
                        for e in c:
                            deriv[e] += prod(w[f] for f in c if f != e)
                    assert factorial(k - 1) * sum(deriv) <= mass**(k - 1)
                    discarded = sum(v for v, d in zip(w, deriv)
                                    if 2 * k**k * d < mass**(k - 1))
                    assert 2 * scaled <= (2 * mass - discarded) * mass**(k - 1)
            cases += 1
        assert hits == {k: len(cs) if mass % k == 0 else 0
                        for k, cs in cycles.items()}
    return cases


def cycle_subsets(adj, length):
    """Independent oracle: test each vertex set for degree two and connectivity."""
    result = []
    for vertices in combinations(range(len(adj)), length):
        mask = sum(1 << v for v in vertices)
        if any((adj[v] & mask).bit_count() != 2 for v in vertices):
            continue
        seen = frontier = 1 << vertices[0]
        while frontier:
            bit = frontier & -frontier
            frontier ^= bit
            new = adj[bit.bit_length() - 1] & mask & ~seen
            seen |= new
            frontier |= new
        if seen == mask:
            result.append(vertices)
    return result


class Fixture:
    """A quotient graph. Each ordinary class has a group of independent twins."""

    def __init__(self, k):
        self.k = k
        self.adj = [0] * k
        self.groups = [[] for _ in range(k)]
        self.bulk = [self.member(i) for i in range(k)]

    def vertex(self):
        self.adj.append(0)
        return len(self.adj) - 1

    def edge(self, u, v):
        self.adj[u] |= 1 << v
        self.adj[v] |= 1 << u

    def member(self, i):
        v = self.vertex()
        self.groups[i].append(v)
        self.edge(v, i)
        self.edge(v, (i + 1) % self.k)
        return v

    def census(self):
        sets = cycle_subsets(self.adj, 2 * self.k)
        trans, extra = [], []
        for vertices in sets:
            chosen = set(vertices)
            is_trans = all(i in chosen and len(chosen.intersection(g)) == 1
                           for i, g in enumerate(self.groups))
            (trans if is_trans else extra).append(vertices)
        return trans, extra

    def multiplicities(self, sizes):
        weights = [1] * len(self.adj)
        for b, g, v in zip(sizes, self.groups, self.bulk):
            weights[v] = b - len(g) + 1
            assert weights[v] >= 0
        return weights


def evaluate(cycles, weights):
    # Two independent twins on a chordless cycle share both cycle neighbors
    # and thus exhaust a 4-cycle. For longer cycles the quotient count lifts
    # exactly by multiplying the numbers of choices, including zero choices.
    return sum(prod(weights[v] for v in vertices) for vertices in cycles)


def audit_fixtures():
    cases = 0
    for k in range(4, 9):
        # Replace the route through the last hub by x--z--y across its face.
        # Replicating z gives arbitrarily many exceptions in the same face.
        exc = Fixture(k)
        x, y = exc.member(k - 2), exc.member(k - 1)
        z = exc.vertex()
        exc.edge(z, x)
        exc.edge(z, y)
        exc_trans, exc_extra = exc.census()

        # Join the inner end of a 3-vertex class path to the preceding class
        # on the inner face and its outer end to the next on the outer face.
        # Set the middle bulk multiplicity to zero so both ends are exposed.
        two = Fixture(k)
        x, y = two.member(k - 3), two.member(k - 1)
        p, q, r = (two.member(k - 2) for _ in range(3))
        two.edge(p, q)
        two.edge(q, r)
        zero_trans, zero_extra = two.census()
        two.edge(x, p)
        one_trans, one_extra = two.census()
        two.edge(r, y)
        two_trans, two_extra = two.census()

        # Both chords lie in the central face and share an endpoint. Their
        # forbidden transversal sets overlap on exactly three fixed choices.
        star = Fixture(k)
        a, b, c = (star.member(i) for i in range(3))
        star.edge(a, b)
        star.edge(b, c)
        star_trans, star_extra = star.census()

        for base in (4, 73, 10**7):
            for residue in range(k):
                sizes = [base] * (k - residue) + [base + 1] * residue
                m, d = prod(sizes), prod(sizes[:-2])
                w = exc.multiplicities(sizes)
                for s in (0, 1, 2, 17):
                    w[z] = s
                    assert evaluate(exc_trans, w) == m
                    assert evaluate(exc_extra, w) == s * d
                    cases += 1
                # Isolate one member of a largest class. It lies on no cycle.
                w[z] = 0
                w[exc.bulk[-1]] -= 1
                deficit = m - evaluate(exc_trans + exc_extra, w)
                n = sum(sizes) + k
                assert deficit == prod(sizes[:-1])
                assert deficit * k**(k - 1) < n**(k - 1)
                cases += 1

                path_sizes = sizes.copy()
                path_sizes[-2] = 3
                w = two.multiplicities(path_sizes)
                unrestricted = prod(path_sizes)
                loss1 = unrestricted // (path_sizes[-3] * path_sizes[-2])
                loss2 = unrestricted // (path_sizes[-2] * path_sizes[-1])
                # The two chords require different middle-class vertices.
                assert evaluate(zero_trans, w) == unrestricted
                assert evaluate(one_trans, w) == unrestricted - loss1
                assert evaluate(two_trans, w) == unrestricted - loss1 - loss2
                assert not zero_extra and not one_extra
                assert evaluate(two_extra, w) == prod(path_sizes[:-3])
                cases += 3

                w = star.multiplicities(sizes)
                common = prod(sizes[3:])
                expected = m - common * (sizes[0] + sizes[2] - 1)
                assert evaluate(star_trans, w) == expected
                assert not star_extra and expected < m - d
                cases += 1
    return cases


if __name__ == "__main__":
    print(f"{weighted_audit()} measures checked exactly at k=4 and k=5")
    print(f"{audit_fixtures()} exact graph counts checked for k=4 through 8")
