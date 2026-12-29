"""Exact parametric checks and the reductions that make them exhaustive.

For a fixed larger-edge law and a star, the capacitated Hall test says that
the demand of every subset of spokes is at most the total probability of
outcomes allowing at least one of those spokes. Use a bipartite network with
spoke demands, availability arcs, and outcome capacities. Given a successful
flow, split every outcome according to its assigned spoke masses. Conditional
on a larger-edge outcome, run these choices independently across the stars,
which have disjoint vertex sets.

For a subset of r spokes of total fractional mass A, let B be the whole
star's fractional mass. A larger-edge outcome blocks the subset if its
center is covered or if its center is free and all r leaves are covered.
Center coverage has probability at most h_3(1-B). To bound the other event,
charge a covered subset leaf 1/h_k if the selected edge covering it has size
k. The expected total charge is at most r-A by the fractional constraints
and the specified larger-edge marginals. If the second event costs at least
D, its probability is at most (r-A)/D. Using B >= A, total blockage plus
demand is at most h_3 + (h_2-h_3) A + (r-A)/D. This is affine on 0 <= A <= 1.
For r <= 4, use D=r/h_3. Under the four-leaf condition and r >= 5, the selected
triples cover at most four subset leaves, so use D=4/h_3+(r-4)/h_4.

With at most seven support edges and all three required sizes, a subset can
have at most five spokes. Five spokes leave exactly one triple and one
4-edge. Both must be selected to cover five leaves. If one contains the
center this cannot happen with the center free. If neither does, blockage
has probability at most h_4, the maximum allowed 4-edge marginal.
Singletons, when present, can be inserted after all these choices because
their target mass plus current coverage at their vertex is at most one.

For the smallest-size deletion criterion, let k be the minimum nonsingleton
size and p=h_k. Independence of the incidence columns on tight rows gives
at least as many tight rows touching the size-k columns as such columns.
Counting the k incidences per column yields a row touching j of these edges
with 1 <= j <= k. Let A be their total mass. If all these edges have blocking
mass >1, average their bounds P(v)+(k-1)p(1-x_e). This requires
1-(k-1)p < P(v)-(k-1)pA/j. When larger discounts are at most p/k, the right
side is at most pA/k+(p/k)(1-A)=p/k, a contradiction. Greedy insertion, support
restriction and convex decomposition then give the law when each possible
minimum size satisfies the criterion. For singletons, direct insertion uses
only that every discount is at most one.
"""

from fractions import Fraction
from itertools import combinations


def check(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def discount(size):
    return Fraction(size, size * size - size + 1)


def is_matching(edges, names):
    return all(edges[first].isdisjoint(edges[second])
               for first, second in combinations(names, 2))


def check_eight_edge_family():
    edges = {f"d{i}": {"c", i} for i in range(1, 6)}
    edges.update(a={1, 2, 3}, b={4, 5, "v"}, f={"v", 6, 7, 8})
    vertices = set().union(*edges.values())
    spokes = tuple(f"d{i}" for i in range(1, 6))
    clique = ("d1", "d2", "d3", "a")
    check(all(not edges[first].isdisjoint(edges[second])
              for first, second in combinations(clique, 2)), "clique pairs")

    # Every expression below is affine in u. Checking both endpoints proves
    # each stated equality and weak inequality throughout the interval.
    for u in (Fraction(0), Fraction(1, 5)):
        x = {name: 1 - u if name in ("a", "b") else u for name in edges}
        y = {name: discount(len(edge)) * x[name] for name, edge in edges.items()}
        for vertex in vertices:
            load = sum((x[name] for name, edge in edges.items() if vertex in edge),
                       Fraction(0))
            check(0 <= load <= 1, ("fractional feasibility", u, vertex, load))

        p, q, r = y["d1"], y["a"], y["f"]
        # A packing in time of total length 3p+q. Dividing by this length
        # yields the probability law and makes the clique upper bound tight.
        schedule = (
            (("d1", "b"), p), (("d2", "b"), p), (("d3", "f"), r),
            (("d3",), p - r), (("d4", "a"), p), (("d5", "a"), p),
            (("a", "b"), q - 2 * p),
        )
        check(all(mass >= 0 and is_matching(edges, outcome)
                  for outcome, mass in schedule), ("schedule atoms", u))
        total = sum((mass for _, mass in schedule), Fraction(0))
        clique_mass = sum((y[name] for name in clique), Fraction(0))
        check(total == clique_mass == (3 + 11 * u) / 7 > 0,
              ("schedule length and clique bound", u, total, clique_mass))
        for name, target in y.items():
            marginal = sum((mass for outcome, mass in schedule if name in outcome),
                           Fraction(0))
            check(marginal == target, ("schedule marginal", u, name, marginal, target))

        fixed = ((("a", "b"), q), (("f",), r), ((), 1 - q - r))
        check(all(mass >= 0 and is_matching(edges, outcome)
                  for outcome, mass in fixed), ("fixed law atoms", u))
        check(sum((mass for _, mass in fixed), Fraction(0)) == 1,
              ("fixed law normalization", u))
        for name in ("a", "b", "f"):
            marginal = sum((mass for outcome, mass in fixed if name in outcome),
                           Fraction(0))
            check(marginal == y[name], ("fixed law marginal", u, name))
        # Availability of all spokes is identical in each outcome. It is
        # therefore enough to split the unblocked probability among spokes.
        for outcome, _ in fixed:
            available = tuple(name for name in spokes
                              if is_matching(edges, outcome + (name,)))
            check(available == (() if outcome == ("a", "b") else spokes),
                  ("fixed law availability", outcome, available))
        available_mass = sum((mass for outcome, mass in fixed if outcome != ("a", "b")),
                             Fraction(0))
        total_demand = sum((y[name] for name in spokes), Fraction(0))
        check(available_mass - total_demand == (12 - 61 * u) / 21,
              ("extension slack", u, available_mass, total_demand))
        if u == Fraction(1, 5):
            check((available_mass, total_demand, 1 / clique_mass) ==
                  (Fraction(23, 35), Fraction(2, 3), Fraction(35, 26)),
                  "endpoint values")

    check(Fraction(12, 61) < Fraction(1, 5), "strict counterexample interval")
    print("Theorem 3: rho = 7/(3+11u), extension slack = (12-61u)/21 on [0,1/5].")
    print("At u=1/5: available = 23/35, demand = 2/3, rho = 35/26.")


def check_star_bounds():
    pair, triple, quadruple = (discount(k) for k in (2, 3, 4))
    for leaves in range(1, 5):
        cost = Fraction(leaves) / triple
        for mass in (Fraction(0), Fraction(1)):
            bound = triple + (pair - triple) * mass + (leaves - mass) / cost
            check(bound <= 1, ("Hall bound up to four leaves", leaves, mass, bound))

    # For r>=5 write D=r/h_4+4/h_3-4/h_4. At A=0 it suffices
    # that D>=r/h_3 and 2*h_3<=1. At A=1 require D>=3*(r-1).
    # Both differences are affine in r with a nonnegative slope.
    slope = 1 / quadruple
    intercept = 4 / triple - 4 / quadruple
    check(2 * triple <= 1, "large subset zero-mass bound")
    check(1 / (1 - pair) == 3, "large subset unit-mass coefficient")
    for required_slope, required_intercept in ((1 / triple, Fraction(0)),
                                                (Fraction(3), Fraction(-3))):
        gap_slope = slope - required_slope
        gap_at_five = 5 * gap_slope + intercept - required_intercept
        check(gap_slope >= 0 and gap_at_five >= 0,
              ("all r>=5", gap_slope, gap_at_five))

    # Five spokes and at most seven edges leave exactly two slots. If one
    # larger edge contains the center, only the center term contributes.
    for mass in (Fraction(0), Fraction(1)):
        check(triple + (pair - triple) * mass <= 1,
              ("five spokes with center coverage", mass))
    check(pair + quadruple == Fraction(38, 39) < 1,
          "five spokes with both larger edges avoiding the center")
    print("Hall bounds: subsets of 1-4 spokes always pass, and the four-leaf cap covers all r>=5.")
    print("Theorem 3 minimum: five spokes on <=7 edges give blockage plus demand <=38/39.")


def check_size_deletion():
    for size in range(2, 6):
        p = discount(size)
        check(1 - (size - 1) * p == p / size, ("minimum-size identity", size))
        check(all(p >= discount(larger) for larger in range(size + 1, 6)),
              ("discount ordering", size))
    check(all(discount(larger) <= discount(2) / 2 for larger in (4, 5)),
          "size-two deletion in the presence of sizes four and five")
    print("Deletion: exact in uniform sizes through rank five and removes size two when all larger sizes are four or five.")


if __name__ == "__main__":
    check_eight_edge_family()
    check_star_bounds()
    check_size_deletion()
    print("ALL CHECKS PASSED")
