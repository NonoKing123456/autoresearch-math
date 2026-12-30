"""Cold audit of Step 4. Run directly with standard-library Python 3.10+.

Enumerate the assignments satisfying each prefix before inspecting their
projections. This tests the rectangle property without assuming linearity
in the enumeration. Check the truncation and the Holder step with integers.
"""

from collections import Counter, defaultdict
from itertools import product
from math import comb, prod
from operator import itemgetter
from random import Random


class NonrectangularFiber(ValueError):
    pass


def audit_instance(rows, groups, q, edges, m, stats):
    # Distinct group labels can have identical common neighbourhoods.
    # Keeping those labels separate preserves uniform sampling from X.
    masks = []
    for group in groups:
        mask = rows[group[0]]
        for x in group[1:]:
            mask &= rows[x]
        masks.append(mask)
    labels = range(len(groups))
    t = len(edges[0])
    counts = {}
    moment_sum = 0
    for values in product(labels, repeat=t):
        mask = masks[values[0]]
        for v in values[1:]:
            mask &= masks[v]
        u = mask.bit_count()
        f = comb(u, m)
        counts[values] = f
        moment_sum += u * f  # pointwise majorant of F**(1+1/m)

    prefix = list(product(labels, repeat=q))
    total = len(prefix)
    local_total = len(labels) ** t
    outside_total = total // local_total
    for edge in edges:
        inside = itemgetter(*edge)
        outside = tuple(j for j in range(q) if j not in edge)
        fibers = defaultdict(list)
        following = []
        weighted_sum = 0
        for assignment in prefix:
            local = inside(assignment)
            fibers[tuple(assignment[j] for j in outside)].append(local)
            weighted_sum += counts[local]
            if counts[local]:
                following.append(assignment)

        discarded = retained_weight = 0
        stats["empty fibers"] += outside_total - len(fibers)
        for key, fiber in fibers.items():
            sides = list(map(set, zip(*fiber)))
            if len(fiber) != prod(map(len, sides)):
                raise NonrectangularFiber((rows, groups, edge, key, fiber))
            stats["nonempty fibers"] += 1
            # Use P_i/2 as the cutoff. The proof permits any smaller cutoff.
            if 2 * len(fiber) * total < len(prefix) * local_total:
                discarded += len(fiber)
                stats["discarded nonempty fibers"] += 1
                continue
            for side in sides:
                if len(side) * local_total < len(fiber) * len(labels):
                    raise ValueError("side smaller in proportion than its fiber")
            retained_weight += sum(counts[values] for values in product(*sides))
        if 2 * discarded > len(prefix) or retained_weight > weighted_sum:
            raise ValueError("invalid truncation")
        # Multiply the probability-space Holder bound by total**(m+1).
        upper = len(following) * (outside_total * moment_sum) ** m
        if weighted_sum ** (m + 1) > upper:
            raise ValueError(("Holder", rows, groups, edges, m))
        stats["strict prefix losses"] += int(0 < len(following) < len(prefix))
        stats["prefix steps"] += 1
        prefix = following
    stats["hosts and patterns"] += 1


def main():
    stats = Counter()
    # Every labelled 3-by-3 host. The second edge is disjoint from the
    # first, and the third meets each of them at a different index.
    pairs = ((0, 1), (2, 3), (0, 2), (1, 2))
    for rows in product(range(8), repeat=3):
        audit_instance(rows, [(0,), (1,), (2,)], 5, pairs, 1, stats)

    rng = Random(863117)
    triples = ((0, 1, 2), (0, 3, 4), (1, 3, 5), (2, 4, 5))
    for s, edges, q in ((2, pairs, 5), (1, triples, 7), (2, triples, 7)):
        r = s * len(edges[0])
        population = list(product(range(5), repeat=s))
        for m in range(1, r):
            for trial in range(10):
                density = (trial + 1) / 11
                rows = [sum(1 << y for y in range(7) if rng.random() < density)
                        for _ in range(5)]
                groups = rng.sample(population, 3)
                order = rng.sample(edges, len(edges))
                audit_instance(rows, groups, q, order, m, stats)

    if not all(stats[name] for name in ("strict prefix losses", "empty fibers",
                                         "discarded nonempty fibers")):
        raise ValueError(("missing adversarial cases", stats))
    # Negative control. Two triples meeting twice can impose a diagonal
    # constraint on the free pair. Verify that the audit actually sees it.
    try:
        audit_instance((1, 2, 3), [(0,), (1,), (2,)], 4,
                       ((0, 1, 2), (0, 1, 3)), 1, Counter())
    except NonrectangularFiber:
        pass
    else:
        raise ValueError("nonlinear negative control escaped detection")
    for name in sorted(stats):
        print(f"{name}: {stats[name]}")
    print("PASS (including nonlinear negative control)")


if __name__ == "__main__":
    main()
