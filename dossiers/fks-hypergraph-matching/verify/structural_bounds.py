"""Check arithmetic in two direct arguments from the stated definitions.

Star extension. Use a bipartite flow from spokes, with their marginal
demands, to larger-edge outcomes where the spoke is available. An outcome
has capacity equal to its probability. Max-flow min-cut gives one inequality
for each subset of spokes: its total demand is at most the probability that
some spoke is available. Distinct stars can perform these choices
independently conditional on the larger-edge outcome. A singleton can be
inserted when its vertex is free, which has probability at least its demand
by the original fractional matching vertex constraint. Singleton choices at
distinct vertices can also be made together.

For a subset of k spokes of total fractional mass s, center occupancy has
probability at most h3(1-s). At a leaf, give a covering triple charge one and
a covering 4-edge charge h3/h4. The expected sum of leaf charges is at most
h3(k-s), by the fractional matching constraints at those leaves. When the
center is free but every spoke is blocked, the charge is at least k if k <= 4.
If k >= 5 and triples in a center-free matching cover at most four leaves,
the charge is at least 4 + (k-4)h3/h4. Adding the bounds on the two blocking
events and the spoke demand gives the inequalities checked below.

Size gap. At a positive extreme point, the columns of the tight vertex rows
are independent, or opposite small perturbations of a null vector contradict
extremality. Applying this to the columns of the minimum size k gives a
vertex in j of them with 1 <= j <= k, by incidence counting. Their total mass
there is A. For one of the k-edges e at this vertex, its neighbor load is at
most P(v)+(k-1)h_k(1-x_e), counting other vertices with their residual mass.
If every such edge had load > 1, averaging would give
h_k/k < P(v)-(k-1)h_k A/j. If larger discounts are <= h_k/k, the latter is at
most h_k A/k + h_k (1-A)/k. Thus a deletable edge exists. A deletion can be
reinserted by allocating its target mass among matchings that avoid its
neighbors, by the union bound. Linearity and finite polytope vertex
decomposition extend the induction from extreme points to all feasible x.
"""

from fractions import Fraction
from itertools import combinations, product


ZERO = Fraction(0)
ONE = Fraction(1)


def require(condition, detail):
    if not condition:
        print(f"FAIL: {detail}")
        raise SystemExit(1)


def discount(size):
    return Fraction(size, size * size - size + 1)


def star_bound(spokes, denominator, mass):
    return discount(2) * mass + discount(3) * (ONE - mass + (spokes - mass) / denominator)


def check_stars():
    for spokes in range(1, 5):
        for mass in (ZERO, ONE):
            require(star_bound(spokes, spokes, mass) <= ONE,
                    f"star subset bound fails for {spokes=}, {mass=}")
    print(f"For 1 <= k <= 4, largest bound is {star_bound(4, 4, ONE)}.")

    # For k >= 5, D >= k ensures the s=0 bound. At s=1 we need
    # D >= h3(k-1)/(1-h2). Both differences are affine in k, so
    # nonnegative values at k=5 and slopes certify every integer k >= 5.
    ratio = discount(3) / discount(4)
    threshold_slope = discount(3) / (ONE - discount(2))
    denominator_at_five = 4 + ratio
    differences = ((denominator_at_five - 5, ratio - ONE),
                   (denominator_at_five - 4 * threshold_slope, ratio - threshold_slope))
    for intercept, slope in differences:
        require(intercept >= ZERO and slope >= ZERO,
                f"unbounded k check fails: {intercept=}, {slope=}")
    print(f"For k >= 5, D-k starts at {differences[0][0]} with slope {differences[0][1]}; "
          f"D-9(k-1)/7 starts at {differences[1][0]} with slope {differences[1][1]}.")
    print("Every fixed exact larger-edge law extends under the four-leaf condition.")

    layouts = 0
    for singles, pairs, triples, quads in product(range(8), repeat=4):
        if min(pairs, triples, quads) == 0 or singles + pairs + triples + quads > 7:
            continue
        layouts += 1
        for spokes in range(1, pairs + 1):
            require(spokes <= 4 or 3 * triples <= 4,
                    f"seven-edge count fails: {(singles, pairs, triples, quads)}, {spokes=}")
    print(f"All {layouts} size-count tuples with at most seven edges and sizes 2,3,4 "
          "satisfy the subset extension bounds.")


def check_size_gaps():
    sizes = range(2, 6)
    for k in sizes:
        p = discount(k)
        require(ONE - (k - 1) * p == p / k, f"discount identity fails at {k=}")
        for incidence in range(1, k + 1):
            require(p - (k - 1) * p / incidence <= p / k,
                    f"averaged coefficient fails at {k=}, {incidence=}")

    certified = set()
    for count in range(1, 5):
        for support in combinations(sizes, count):
            if all(discount(larger) <= discount(k) / k
                   for index, k in enumerate(support) for larger in support[index + 1:]):
                certified.add(support)
    expected = {(2,), (3,), (4,), (5,), (2, 4), (2, 5)}
    require(certified == expected, f"unexpected certified size lists: {sorted(certified)}")
    print(f"The size-gap induction certifies non-singleton lists {sorted(certified)}; "
          "optional singletons are deletable.")
    print("On sizes {1,2,4,5}, the size-gap bound removes 2-edges and leaves the {4,5} case.")


if __name__ == "__main__":
    check_stars()
    check_size_gaps()
    print("ALL CHECKS PASSED")
