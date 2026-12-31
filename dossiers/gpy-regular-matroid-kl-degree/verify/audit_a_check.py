"""Cold audit. Run with Python 3, without third-party modules or project imports."""

from collections import Counter
from functools import cache
from itertools import combinations_with_replacement, permutations, product
from math import comb, factorial


class Lattice:
    """Intersect kernels of ambient linear forms, independently of basis enumeration."""

    def __init__(self, p, columns):
        d = len(columns[0])
        self.top = (1 << len(columns)) - 1
        kernels = []
        flats = {self.top}
        for normal in product(range(p), repeat=d):
            if next((a for a in normal if a), 0) != 1:
                continue
            kernel = sum(1 << i for i, v in enumerate(columns)
                         if sum(a*b for a, b in zip(normal, v)) % p == 0)
            kernels.append(kernel)
            if kernel not in flats:
                flats.update([f & kernel for f in flats])
        self.ranks = {}
        for f in flats:
            annihilators = 1 + (p-1)*sum(f & h == f for h in kernels)
            codim = 0
            while annihilators > 1:
                assert annihilators % p == 0
                annihilators //= p
                codim += 1
            self.ranks[f] = d - codim
        self.flats = sorted(flats, key=lambda f: self.ranks[f])
        assert self.ranks[0] == 0

    def trace(self, images=None):
        if images is None:
            fixed = self.flats
        else:
            fixed = [f for f in self.flats if all(
                ((f >> i) ^ (f >> j)) & 1 == 0 for i, j in enumerate(images))]
        pol = {self.top: (1,)}
        for f in reversed(fixed[:-1]):
            degree = self.ranks[self.top] - self.ranks[f]
            z = [0] * (degree + 1)
            for h, coeff in pol.items():
                if f & h == f:
                    shift = self.ranks[h] - self.ranks[f]
                    for j, a in enumerate(coeff):
                        z[shift+j] += a
            pol[f] = tuple(z[degree-j]-z[j] for j in range((degree+1)//2))
        return pol

    def beta(self):
        # Alternating subset formula for the characteristic polynomial derivative.
        n = self.top.bit_length()
        rank = [self.ranks[self.top]] * (1 << n)
        for f in reversed(self.flats):
            subset = f
            while subset:
                rank[subset] = self.ranks[f]
                subset = (subset - 1) & f
        rank[0] = 0
        d = self.ranks[self.top]
        return (-1)**(d-1) * sum((-1)**i.bit_count() * (d-k)
                                  for i, k in enumerate(rank))


def vectors(words):
    return tuple(tuple(map(int, word)) for word in words.split())


def glue(a, b):
    """The common mark is the first coordinate vector on both sides."""
    assert a[0][0] == b[0][0] == 1 and not any(a[0][1:] + b[0][1:])
    pad_a = (0,) * (len(a[0])-1)
    pad_b = (0,) * (len(b[0])-1)
    return tuple(v + pad_b for v in a) + tuple(
        (v[0],) + pad_a + v[1:] for v in b[1:])


@cache
def stats(p, a):
    lat = Lattice(p, a)
    return lat.trace()[0], lat.beta()


@cache
def coordinates(p, a):
    # Compute sign multiplicities directly from every signed permutation on
    # actual flats. No cycle factors, orthogonality or rooted recursion.
    rank = len(a[0])
    attached = a
    coords = []
    for m in range(rank):
        lat = Lattice(p, attached)
        size = len(a)
        total = [0] * (1 + (rank + m - 1)//2)
        for perm in permutations(range(m)):
            inversions = sum(x > y for i, x in enumerate(perm) for y in perm[i+1:])
            for flips in product((0, 1), repeat=m):
                images = list(range(size))
                for j, k in enumerate(perm):
                    images.extend(size+2*k+(bit ^ flips[j]) for bit in (0, 1))
                sign = (-1)**(inversions+sum(flips))
                for j, value in enumerate(lat.trace(images)[0]):
                    total[j] += sign*value
        order = 2**m * factorial(m)
        coord = {}
        for j, value in enumerate(total):
            assert value >= 0 and value % order == 0
            if value:
                coord[rank+m-1-2*j] = value//order
        assert all(0 <= exponent <= rank-1-m for exponent in coord)
        coords.append(coord)
        attached = glue(attached, vectors("10 01 11"))
    assert coords[-1].get(0, 0) == stats(p, a)[1]
    return coords


def pair_checks(p, a, b):
    combined = glue(a, b)
    lattice = Lattice(p, combined)
    polys = lattice.trace()
    r = lattice.ranks[lattice.top]
    actual = {r-1-2*j: c for j, c in enumerate(polys[0]) if c}
    expected = {}
    for left, right in zip(coordinates(p, a), coordinates(p, b)):
        for i, u in left.items():
            for j, v in right.items():
                expected[i+j] = expected.get(i+j, 0) + u*v
    assert actual == expected, (a, b, actual, expected)
    if len(a[0]) == len(b[0]) and stats(p, a)[1] > 0 and stats(p, b)[1] > 0:
        assert all(c > 0 for c in polys[0])
        assert actual[0] >= stats(p, a)[1]*stats(p, b)[1]
    # The sample includes a coloop and disconnected examples.
    for side in (a, b):
        if len(side) == 1:
            return
        deleted = Lattice(p, side[1:])
        if deleted.ranks[deleted.top] < len(side[0]):
            return
    without = Lattice(p, combined[1:]).trace()[0]
    target = list(polys[0])
    point = next(f for f in lattice.flats if f & 1 and lattice.ranks[f] == 1)
    if point == 1:
        for j, c in enumerate(polys[point], start=1):
            if c:
                assert j < len(target)
                target[j] += c
    assert without == tuple(target), (a, b, without, target)


def join_at(a, index, b, retain):
    """Binary gluing at an arbitrary column, with b based at its first axis."""
    mark = a[index]
    pad = (0,) * (len(b[0])-1)
    original = tuple(v+pad for i, v in enumerate(a) if retain or i != index)
    extra = tuple(tuple(x * v[0] for x in mark) + v[1:] for v in b[1:])
    return original + extra


def tree_checks():
    triangle = vectors("10 01 11")
    circuit4 = vectors("100 010 001 111")
    # Three distinct labels at a vertex. In the last two configurations,
    # simplification identifies two or all three attachment sites.
    for center, sites in ((triangle, (0, 1, 2)),
                          (vectors("10 10 01 11"), (0, 1, 3)),
                          (vectors("10 10 10 01 11"), (0, 1, 2))):
        decorated = tree = center
        for i in reversed(sites):
            decorated = join_at(decorated, i, triangle, True)
            tree = join_at(tree, i, triangle, False)
        leaf_top = stats(2, glue(triangle, triangle))[0][-1]
        factor = stats(2, decorated)[0][-1] * leaf_top**3
        poly = stats(2, tree)[0]
        assert min(poly) > 0 and poly[-1] >= factor > 0
    # A rank-seven circuit leaf with an edge labelled zero gives total rank nine.
    basis = tuple(tuple(int(i == j) for j in range(7)) for i in range(7))
    circuit8 = basis + ((1,)*7,)
    tree = join_at(circuit8, 0, circuit4, False)
    poly = stats(2, tree)[0]
    assert min(poly) > 0
    assert poly[-1] >= stats(2, circuit8)[0][-1]*stats(2, circuit4)[0][-1] > 0


def block_coarsenings(weights):
    """Count partitions of the labelled blocks, retaining the new block sizes."""
    counts = Counter()
    sums = []

    def extend(i):
        if i == len(weights):
            counts[tuple(sorted(sums))] += 1
            return
        weight = weights[i]
        for j in range(len(sums)):
            sums[j] += weight
            extend(i + 1)
            sums[j] -= weight
        sums.append(weight)
        extend(i + 1)
        sums.pop()

    extend(0)
    return counts


def braid_decorations(vertices, site_limit):
    """Sum ordinary KL polynomials of triangle-decorated K_n by site count.

    In a contracted complete graph with block sizes w_i, the w_i*w_j original
    crossing edges are distinct eligible sites, even when they become parallel.
    All partitions of the current vertices are flats of its graphic matroid.
    """
    def edges(weights):
        return (vertices**2 - sum(w*w for w in weights)) // 2

    @cache
    def table(weights):
        rank = len(weights) - 1
        live = edges(weights)
        if not rank:
            return [(1,)]
        flats = block_coarsenings(weights)
        result = []
        for k in range(min(live, site_limit) + 1):
            degree = rank + k
            rhs = [0] * (degree + 1)
            for coarser, multiplicity in flats.items():
                drop = len(weights) - len(coarser)
                surviving = edges(coarser)
                lower = table(coarser) if drop else result
                for retained, poly in enumerate(lower[:k+1]):
                    # Of the other k-retained sites, 'inside' have both old
                    # endpoints in one block. Their triangle pair can be both
                    # in or both out of the flat, giving the factor (1+t).
                    # An outside site losing its decoration has two possible
                    # single-edge choices, giving the factor 2t. Untouched
                    # outside sites support the residual decorated polynomial.
                    for inside in range(min(live - surviving, k - retained) + 1):
                        outside = k - retained - inside
                        if outside > surviving - retained:
                            continue
                        ways = (multiplicity * comb(live - surviving, inside)
                                * comb(surviving - retained, outside) * 2**outside)
                        for both in range(inside + 1):
                            shift = drop + outside + both
                            term = ways * comb(inside, both)
                            for j, value in enumerate(poly):
                                rhs[shift + j] += term * value
            kl = tuple(rhs[degree-j] - rhs[j] for j in range((degree+1)//2))
            assert kl[0] == comb(live, k) and min(kl) >= 0
            result.append(kl)
        return result

    return table((1,) * vertices)


def complete_graph_checks():
    # K_7 is the unique rank-six row with 21 sites in full_run.txt. This
    # calculation uses ordinary flat multiplicities and arbitrary-precision
    # integers, and does not use (9), (10), (11), or the project programs.
    polys = braid_decorations(7, 21)
    assert polys[-1][-1] == 15_537_469
    assert len(polys[-1]) == 14 and min(polys[-1]) > 0
    # At smaller ranks the all-sites cases are also unique in the census
    # when the maximal number of edges gives odd decorated rank.
    assert braid_decorations(3, 3)[-1][-1] == 1
    assert braid_decorations(4, 6)[-1][-1] == 13
    # Ferroni--Larson, Theorem 1.1 and Table 2, give these two
    # undecorated braid polynomials independently.
    assert braid_decorations(8, 0)[0] == (1, 99, 1225, 735)
    rank_eight = braid_decorations(9, 0)[0]
    assert rank_eight == (1, 219, 6769, 16065)
    return rank_eight


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    binary = [vectors(s) for s in (
        "1", "1 1", "10 01", "10 01 11", "10 10 01 11",
        "100 010 001 111", "100 010 001 110 101 011",
        "100 010 001 110 101 011 111", "100 010 001 011",
        "1000 0100 0010 0001 1111")]
    ternary = [vectors(s) for s in (
        "1 1", "10 01 11 12", "10 20 01 11 12",
        "100 010 001 111 122", "100 010 001 111 112 121")]
    pairs = 0
    for p, cases in ((2, binary), (3, ternary)):
        for a, b in combinations_with_replacement(cases, 2):
            pair_checks(p, a, b)
            pairs += 1
    # Two Fano inputs are individually degenerate, each with beta = 3.
    fano = binary[7]
    assert stats(2, fano) == ((1, 0), 3)
    tree_checks()
    rank_eight = complete_graph_checks()
    print(f"{pairs} parallel-connection pairs passed over GF(2) and GF(3),"
          f" including all applicable deletion checks and {len(binary)+len(ternary)}"
          " direct signed-permutation coordinate tests. Four tree bounds passed.")
    print("Ordinary graphic-flat check reproduced the 21-site top 15537469."
          f" The rank-eight braid polynomial has coefficients {rank_eight}.")


if __name__ == "__main__":
    main()
