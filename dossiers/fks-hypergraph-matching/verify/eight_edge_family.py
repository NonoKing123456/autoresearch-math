"""Verify Theorem 3's parametric claims from its eight sets.

A clique bounds the sum of its requested marginals by one. A simplicial
elimination order also makes these bounds sufficient: in reverse order,
assign each vertex a subset of [0, 1) outside its already assigned neighbors.
Those neighbors form a clique, so their assigned sets have disjoint measure.
The law is the set of active vertices at a uniform time. This proves the
construction for real feasible marginals as well as the rational examples.
"""

from fractions import Fraction
from itertools import combinations


ZERO = Fraction(0)
ONE = Fraction(1)
MAX_U = Fraction(1, 5)
EDGES = {f"d{i}": frozenset(("c", i)) for i in range(1, 6)}
EDGES.update(a=frozenset((1, 2, 3)), b=frozenset((4, 5, "v")),
             f=frozenset(("v", 6, 7, 8)))
SPOKES = frozenset(f"d{i}" for i in range(1, 6))
MASS = {name: (ZERO, ONE) for name in EDGES}
MASS.update(a=(ONE, -ONE), b=(ONE, -ONE))
Y = {
    name: tuple(Fraction(len(edge), len(edge)**2 - len(edge) + 1) * term
                for term in MASS[name])
    for name, edge in EDGES.items()
}


def require(condition, detail):
    if not condition:
        print(f"FAIL: {detail}")
        raise SystemExit(1)


def subsets(names):
    for size in range(len(names) + 1):
        yield from (frozenset(group) for group in combinations(names, size))


def total(forms, names):
    return tuple(sum((forms[name][index] for name in names), ZERO)
                 for index in range(2))


def value(form, u):
    return form[0] + form[1] * u


def allocate(order, neighbors, demand):
    """Construct a distribution by cutting [0, 1) into rational intervals."""
    assigned = {}
    for name in reversed(order):
        forbidden = sorted(interval for other in neighbors[name] & assigned.keys()
                           for interval in assigned[other])
        intervals = []
        cursor = ZERO
        remaining = demand[name]
        for lower, upper in forbidden + [(ONE, ONE)]:
            require(cursor <= lower, f"overlapping intervals for neighbors of {name}")
            take = min(remaining, lower - cursor)
            if take > ZERO:
                intervals.append((cursor, cursor + take))
                remaining -= take
            cursor = upper
        require(remaining == ZERO, f"insufficient free interval for {name}")
        assigned[name] = intervals

    endpoints = sorted({ZERO, ONE} | {x for intervals in assigned.values()
                                     for interval in intervals for x in interval})
    law = []
    for lower, upper in zip(endpoints, endpoints[1:]):
        outcome = frozenset(name for name, intervals in assigned.items()
                            if any(start <= lower < end for start, end in intervals))
        law.append((outcome, upper - lower))
    return law


def verify_law(law, matchings, demand):
    require(all(outcome in matchings and probability >= ZERO
                for outcome, probability in law), "invalid matching outcome or mass")
    require(sum((probability for _, probability in law), ZERO) == ONE,
            "law has total mass different from one")
    for name, target in demand.items():
        actual = sum((probability for outcome, probability in law if name in outcome), ZERO)
        require(actual == target, f"wrong marginal for {name}: {actual} != {target}")


def main():
    neighbors = {name: {other for other in EDGES
                        if name != other and EDGES[name] & EDGES[other]}
                 for name in EDGES}
    matchings = set()
    cliques = []
    for group in subsets(tuple(EDGES)):
        if all(right not in neighbors[left] for left, right in combinations(group, 2)):
            matchings.add(group)
        if all(right in neighbors[left] for left, right in combinations(group, 2)):
            cliques.append(group)
    maximal_cliques = [group for group in cliques if not any(group < other for other in cliques)]
    remaining = set(EDGES)
    order = []
    while remaining:
        choices = [name for name in sorted(remaining) if neighbors[name] & remaining in cliques]
        require(bool(choices), f"no simplicial edge in {sorted(remaining)}")
        name = choices[0]
        order.append(name)
        remaining.remove(name)

    # Every load and every clique difference is affine in u, so the closed
    # interval endpoints suffice, including u=0 for the comparisons.
    bound_clique = frozenset(("a", "d1", "d2", "d3"))
    bound = total(Y, bound_clique)
    require(bound_clique in maximal_cliques and bound == (Fraction(3, 7), Fraction(11, 7)),
            f"claimed upper bound is not the load of a maximal clique: {bound}")
    for u in (ZERO, MAX_U):
        for vertex in set().union(*EDGES.values()):
            incident = [name for name, edge in EDGES.items() if vertex in edge]
            require(value(total(MASS, incident), u) <= ONE,
                    f"fractional matching overload at {vertex}, {u=}")
        require(all(value(form, u) >= ZERO for form in MASS.values()), f"negative mass at {u=}")
        require(value(bound, u) > ZERO, f"nonpositive bound at {u=}")
        for clique in maximal_cliques:
            require(value(total(Y, clique), u) <= value(bound, u),
                    f"different clique dominates at {u=}: {sorted(clique)}")
    print(f"Enumerated {len(matchings)} matchings and {len(maximal_cliques)} maximal cliques.")
    print(f"Simplicial elimination order: {', '.join(order)}.")
    print("Maximum clique load is (3+11u)/7 throughout [0, 1/5]; maximum rho is 7/(3+11u).")

    fixed = [
        (frozenset(("a", "b")), Y["a"]),
        (frozenset(("f",)), Y["f"]),
        (frozenset(), (ONE - Y["a"][0] - Y["f"][0], -Y["a"][1] - Y["f"][1])),
    ]
    for outcome, form in fixed:
        require(outcome in matchings and all(value(form, u) >= ZERO for u in (ZERO, MAX_U)),
                f"invalid fixed outcome: {outcome}, {form}")
    demand = total(Y, SPOKES)
    available = []
    for outcome, form in fixed:
        allowed = {name for name in SPOKES if outcome | {name} in matchings}
        require(allowed == SPOKES or not allowed, f"partial availability for {outcome}")
        if allowed:
            available.append(form)
    slack = tuple(sum((form[index] for form in available), ZERO) - demand[index]
                  for index in range(2))
    require(slack == (Fraction(4, 7), -Fraction(61, 21)) and -slack[0] / slack[1] == Fraction(12, 61),
            f"wrong extension cutoff: slack coefficients {slack}")
    print("Availability minus spoke demand is (12-61u)/21; extension holds iff u <= 12/61.")

    for u in (Fraction(1, 100), Fraction(12, 61), MAX_U):
        target = {name: value(form, u) / value(bound, u) for name, form in Y.items()}
        verify_law(allocate(order, neighbors, target), matchings, target)
        fixed_law = [(outcome, value(form, u)) for outcome, form in fixed]
        verify_law(fixed_law, matchings, {name: value(Y[name], u) for name in ("a", "b", "f")})
        free = sum((value(form, u) for form in available), ZERO)
        load = value(demand, u)
        if free >= load:
            expanded_law = []
            for outcome, probability in fixed_law:
                if all(outcome | {name} in matchings for name in SPOKES):
                    expanded_law.append((outcome, probability * (ONE - load / free)))
                    expanded_law.extend((outcome | {name}, probability * value(Y[name], u) / free)
                                        for name in SPOKES)
                else:
                    expanded_law.append((outcome, probability))
            verify_law(expanded_law, matchings, {name: value(form, u) for name, form in Y.items()})
        print(f"u={u}: optimal law verified, rho={ONE / value(bound, u)}, fixed-law free={free}, demand={load}.")
    require(value(slack, MAX_U) < ZERO, "eight-edge example must fail extension at u=1/5")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
