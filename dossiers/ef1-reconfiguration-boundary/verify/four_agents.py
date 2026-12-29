"""Decide unbounded one-move cleanup queries in quantifier-free integer arithmetic."""

from fractions import Fraction
from itertools import combinations, product

import z3


def verify_four_agents(check):
    for agents in range(1, 5):
        solver = build_query(agents)
        result = solver.check()
        check(result == z3.unsat, f"n={agents}: adverse integer query returned {result}")
        print(f"n={agents}: no nonclean EF1 allocation lacks a lexicographic improvement (UNSAT, unbounded m).")


def build_query(agents):
    types = range(1 << agents)
    people = range(agents)
    slots = list(product(people, types))
    count = {key: z3.Int(f"c_{key[0]}_{key[1]}") for key in slots}

    def approves(agent, mask):
        return (mask >> agent) & 1

    size = {agent: z3.Sum([count[agent, mask] for mask in types]) for agent in people}
    value = {
        (i, j): z3.Sum([count[j, mask] for mask in types if approves(i, mask)])
        for i, j in product(people, repeat=2)
    }
    pairs = [(i, j) for i, j in value if i != j]
    slack = {(i, j): 1 + value[i, i] - value[i, j] for i, j in pairs}

    def legal_move(changes):
        available = [count[key] >= -delta for key, delta in changes.items() if delta < 0]
        sufficient_slack = []
        for i, j in pairs:
            delta = sum((
                step * approves(i, mask) * ((owner == i) - (owner == j))
                for (owner, mask), step in changes.items()
            ), Fraction(0))
            if delta < 0:
                sufficient_slack.append(slack[i, j] >= -delta.numerator)
        return z3.And(*(available + sufficient_slack))

    def welfare_change(changes):
        return sum((step * approves(owner, mask) for (owner, mask), step in changes.items()), Fraction(0))

    solver = z3.SolverFor("QF_LIA")
    solver.set(random_seed=0, timeout=60000)
    solver.add(*(entry >= 0 for entry in count.values()))
    solver.add(*(entry >= 0 for entry in slack.values()))
    solver.add(z3.Or(*(count[a, t] >= 1 for a, t in slots if t and not approves(a, t))))
    solver.add(*(size[a] >= size[a + 1] for a in range(agents - 1)))

    for donor, receiver in product(people, repeat=2):
        if donor == receiver:
            continue
        for mask in types:
            changes = {(donor, mask): -1, (receiver, mask): 1}
            delta = welfare_change(changes)
            if delta > 0:
                solver.add(z3.Not(legal_move(changes)))
            elif delta == 0:
                solver.add(z3.Not(z3.And(legal_move(changes), size[donor] >= 2, size[receiver] == 0)))

    for first, second in combinations(people, 2):
        for left, right in product(types, repeat=2):
            if left == right:
                continue
            changes = {(first, left): -1, (second, left): 1,
                       (second, right): -1, (first, right): 1}
            if welfare_change(changes) > 0:
                solver.add(z3.Not(legal_move(changes)))
    return solver
