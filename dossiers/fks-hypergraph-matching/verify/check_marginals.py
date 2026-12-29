from fractions import Fraction
from itertools import combinations, product


ZERO = Fraction(0)
ONE = Fraction(1)
PAIR = Fraction(2, 3)
TRIPLE = Fraction(3, 7)
FOUR = Fraction(4, 13)


def require(condition, detail):
    if not condition:
        print(f"FAILED: {detail}")
        raise SystemExit(1)


def subsets(items):
    for size in range(len(items) + 1):
        yield from combinations(items, size)


def check_eight_edge_example():
    endpoints = (ZERO, Fraction(1, 5))
    edges = {f"d{i}": {"c", str(i)} for i in range(1, 6)}
    edges.update(a={"1", "2", "3"}, b={"4", "5", "v"}, f={"v", "6", "7", "8"})
    masses = {
        label: tuple(1 - u if label in ("a", "b") else u for u in endpoints)
        for label in edges
    }
    vertices = set().union(*edges.values())
    # Every bound here is affine in u, so testing both ends covers the closed range.
    for j, u in enumerate(endpoints):
        for vertex in vertices:
            load = sum((masses[label][j] for label in edges if vertex in edges[label]), ZERO)
            require(ZERO <= load <= ONE, ("fractional matching", u, vertex, load))

    intervals = {f"d{i}": (-2, 0) if i <= 3 else (0, 2) for i in range(1, 6)}
    intervals.update(a=(-3, -2), b=(2, 3), f=(3, 4))
    for first, second in combinations(edges, 2):
        left, right = intervals[first], intervals[second]
        overlap = max(left[0], right[0]) <= min(left[1], right[1])
        require(overlap == bool(edges[first] & edges[second]), ("interval model", first, second))

    cliques = [group for group in subsets(tuple(edges))
               if all(edges[a] & edges[b] for a, b in combinations(group, 2))]
    maximal = [group for group in cliques
               if not any(set(group) < set(other) for other in cliques)]
    witness = {"a", "d1", "d2", "d3"}
    require(any(set(group) == witness for group in maximal), "missing sharp clique")
    discounts = {k: Fraction(k, k * k - k + 1) for k in (2, 3, 4)}
    for j, u in enumerate(endpoints):
        upper = (3 + 11 * u) / 7
        for clique in maximal:
            load = sum((discounts[len(edges[label])] * masses[label][j] for label in clique), ZERO)
            require(load <= upper, ("clique bound", u, clique, load, upper))
            if set(clique) == witness:
                require(load == upper, ("sharp clique equality", u, load, upper))

    # In left-endpoint order, the previously allocated conflicting intervals
    # all contain the new left endpoint. Verify that these sets are cliques.
    # Allocate each new edge a measurable subset of [0,1] of its requested
    # mass outside the previous conflicting sets. The clique bounds guarantee
    # the required space. Sampling a point gives a matching with those marginals.
    order = sorted(edges, key=lambda label: intervals[label])
    for i, label in enumerate(order):
        neighborhood = {label} | {prior for prior in order[:i] if edges[label] & edges[prior]}
        require(any(neighborhood <= set(group) for group in maximal), ("allocation order", label))
    print(f"Eight-edge scaling: {len(maximal)} maximal cliques, two exact endpoints, "
          "sharp load (3+11u)/7, and a verified interval allocation order.")

    # Represent an affine function as (constant, coefficient of u).
    law = {
        ("a", "b"): (TRIPLE, -TRIPLE),
        ("f",): (ZERO, FOUR),
        (): (1 - TRIPLE, TRIPLE - FOUR),
    }
    for j, u in enumerate(endpoints):
        values = {group: constant + coefficient * u for group, (constant, coefficient) in law.items()}
        require(all(value >= ZERO for value in values.values()), ("law probabilities", u, values))
        require(sum(values.values(), ZERO) == ONE, ("law normalization", u))
        for group in values:
            require(all(not edges[a] & edges[b] for a, b in combinations(group, 2)),
                    ("invalid larger-edge matching", group))
        for label in ("a", "b", "f"):
            marginal = sum((value for group, value in values.items() if label in group), ZERO)
            require(marginal == discounts[len(edges[label])] * masses[label][j],
                    ("larger-edge marginal", label, u))
    spokes = tuple(label for label in edges if len(edges[label]) == 2)
    cutoffs = []
    for group in subsets(spokes):
        if not group:
            continue
        usable = [coefficients for state, coefficients in law.items()
                  if any(all(not edges[spoke] & edges[large] for large in state) for spoke in group)]
        supply_constant = sum((constant for constant, _ in usable), ZERO)
        supply_slope = sum((slope for _, slope in usable), ZERO)
        require((supply_constant, supply_slope) == (1 - TRIPLE, TRIPLE),
                ("common availability of all spokes", group, usable))
        slope = len(group) * PAIR - supply_slope
        require(slope > ZERO, ("positive demand slope", group, slope))
        cutoffs.append(supply_constant / slope)
    cutoff = min(cutoffs)
    require(cutoff == Fraction(12, 61) < endpoints[1], ("fixed-law cutoff", cutoff))
    print(f"Fixed law: {len(cutoffs)} nonempty spoke subsets; all spokes share availability, "
          f"and total pair demand fits exactly when u <= {cutoff}.")


def check_star_extension_and_minimum():
    # For a set of k spokes with total fractional mass s, a center hit costs
    # probability at most (3/7)(1-s). Give each covered leaf credit 1/h of its
    # covering edge in the larger-edge law. The expected total credit is at most
    # k-s by the leaf capacities. A center-free event blocking every spoke
    # costs at least k/h3, and at least k/h3+(k-4)(1/h4-1/h3) when the triple
    # leaf-coverage hypothesis holds and k >= 5. Hence the chance all spokes
    # are blocked plus their demand is bounded by the expressions below.
    for size, s in product(range(1, 5), (ZERO, ONE)):
        bound = PAIR * s + TRIPLE * (1 - s) + (size - s) * TRIPLE / size
        require(bound <= ONE, ("short star subset bound", size, s, bound))

    # At fixed k the bound is affine in s. For the long subsets, clear the
    # positive credit denominator D(k) and check each affine bound at k=5
    # and its slope. This proves the inequalities on the entire unbounded tail.
    denominator_slope = ONE / FOUR
    denominator_intercept = 4 * (ONE / TRIPLE - ONE / FOUR)
    require(denominator_slope > ZERO and 5 * denominator_slope + denominator_intercept > ZERO,
            "positive credit denominator for k >= 5")
    tail_slacks = []
    for s in (ZERO, ONE):
        unused = 1 - PAIR * s - TRIPLE * (1 - s)
        slope = unused * denominator_slope - 1
        intercept = unused * denominator_intercept + s
        at_five = 5 * slope + intercept
        require(slope >= ZERO and at_five >= ZERO,
                ("long star subset bound", s, slope, at_five))
        tail_slacks.append(f"({at_five}, {slope})")
    # A finite flow assigns each state's probability capacity to its available
    # spokes. Each subset demand <= the capacity of its neighboring states is
    # the min-cut condition. Conditional on the larger matching, sample these
    # distributions over the stars. Distinct pair components are disjoint.
    print(f"Star extension: k=1..4 and all k>=5 under the triple leaf condition; "
          f"cleared slacks at k=5 and slopes are {tail_slacks[0]} and {tail_slacks[1]}.")

    size_counts = [counts for counts in product(range(5), range(1, 6), range(1, 6), range(1, 6))
                   if sum(counts) <= 7]
    require(len(size_counts) == 70, ("size count enumeration", len(size_counts)))
    exceptional = [counts for counts in size_counts if counts[1] > 4]
    require(exceptional == [(0, 5, 1, 1)], ("long subset size counts", exceptional))
    # In the exceptional shape, a center-free matching covering all five
    # leaves must use both larger edges. If no such matching exists, only a
    # center hit blocks every spoke. If it exists, both larger edges avoid the
    # center, and simultaneous blocking has probability at most the 4-edge
    # marginal. A singleton, if present, can be inserted after matching all
    # other edges because the total incident marginal never exceeds one.
    require(TRIPLE <= ONE and PAIR <= ONE, "do not exceed one when only center hits block")
    require(PAIR + FOUR == Fraction(38, 39) < ONE, "long subset with both larger edges")
    print(f"Seven-edge minimum: {len(size_counts)} size-count patterns; the sole long-star "
          f"case has (singletons, pairs, triples, fours)={exceptional[0]} and bound 38/39.")


def check_pair_rounding_and_uniform_base():
    # Let t_v be incident pair mass. For e=vw, its availability a_e is at least
    # D_e=1-2p+p(t_v+t_w), where p bounds the larger-edge discounts. Give an
    # available pair conditional fractional demand (2/3)x_e/a_e. For a row
    # with d incident pairs, replace t_w by x_e in D_e. Concavity of
    # x/(1-2p+pt_v+px) gives the row bound below. It increases in t_v, so
    # evaluate t_v=1. The same argument with no t_w term works for p<=1/3.
    p = TRIPLE
    require(1 - 2 * p > ZERO, "positive pair availability bound")
    row_bounds = []
    for degree in range(1, 5):
        bound = PAIR / (1 - p + p / degree)
        require(bound <= ONE, ("conditional pair row", degree, bound))
        row_bounds.append(str(bound))
    five = Fraction(5, 5 * 5 - 5 + 1)
    require(ZERO < five < FOUR < Fraction(1, 3),
            "unbounded degree when larger edges have size four or five")
    require(PAIR / (1 - FOUR) == Fraction(26, 27) < ONE, "unbounded-degree row bound")

    # For internal edges of a cycle, convexity of 1/t splits 1/D_e into the
    # mean of 1/(1-2p+2pt_v) and 1/(1-2p+2pt_w). Each vertex contributes
    # at most (1/3)*t_v/(1-2p+2pt_v) <= 1/3 at t_v=1. A cycle of odd length
    # 3+2j thus has slack j/3 in its odd-cycle row.
    require(PAIR / 2 == Fraction(1, 3), "cycle contribution per vertex")
    require(1 - 3 * PAIR / 2 == ZERO and 1 - 2 * PAIR / 2 == Fraction(1, 3),
            "odd-cycle slack intercept and slope")
    # At a positive basic point, pair components are trees or odd unicyclic.
    # The cycle degree rows plus the cycle row give an integral polytope:
    # a positive extreme point needs at least k-1 tight degree rows. For odd
    # k=2j+1, those rows force alternating a and 1-a with total j+a, a>0.
    # A zero coordinate leaves paths, where alternating perturbations and the
    # slack endpoints of every positive fractional free path give integrality.
    # The cycle row is redundant on a zero-coordinate face: the other k-1
    # coordinates split into adjacent pairs, each with sum at most one.
    # Draw a cycle matching, then round the attached trees away from the cycle.
    # At each vertex, conditional on being free, allocate a child edge its
    # demand divided by the free probability; the degree row bounds the sum.
    print(f"Conditional pair rounding: degree-one through degree-four bounds {', '.join(row_bounds)}; "
          "unbounded-degree bound 26/27 for sizes four and five; odd-cycle slack (k-3)/6.")

    # For a uniform size k>=2, the basic stuck reduction in the note gives
    # sum(k*x_e)>=number of support edges. But every stuck edge has
    # x_e<(k*h_k-1)/((k-1)*h_k)=1/k. This supplies the one-size base cases.
    for size in range(2, 6):
        discount = Fraction(size, size * size - size + 1)
        require((size * discount - 1) / ((size - 1) * discount) == Fraction(1, size),
                ("uniform stuck threshold", size))
    print("Uniform exact base cases: sizes 2 through 5; stuck threshold equals 1/k. "
          "Together with pair rounding this covers size sets {2,4} and {2,5}, with optional singletons.")


def main():
    check_eight_edge_example()
    check_star_extension_and_minimum()
    check_pair_rounding_and_uniform_base()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
