"""Independent audit of PROOF_NOTE.md. Run with python -B verify/audit_a_check.py."""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import exp, factorial, inf, isclose, log, prod, sqrt
from random import Random

from check_main import sample_window


def exhaustive_trees(limit):
    """Visit each prefix once. Compare attainment dates with the record process."""
    totals = Counter()
    children = [[] for _ in range(limit)]
    returns = 0

    def visit(size, records, seen):
        nonlocal returns
        totals[size] += 1
        top = max(len(row) for row in children[:size])
        contenders = [i for i in range(size) if len(children[i]) == top]
        leader = min(contenders, key=lambda i: children[i][-1]) if top else 0
        assert records[-1] == leader
        assert len(records) == top + 1 and set(records) == seen | {leader}
        seen = seen | {leader}
        if size == limit:
            return
        for parent in range(size):
            children[parent].append(size)
            increased = len(children[parent]) > top
            if increased and parent != records[-1] and parent in seen:
                returns += 1
            visit(size + 1, records + (parent,) if increased else records, seen)
            children[parent].pop()

    visit(1, (0,), set())
    assert all(totals[n] == factorial(n - 1) for n in range(1, limit + 1))
    assert returns > 0
    print(f"Tree identity: {sum(totals.values())} distinct prefixes, "
          f"{totals[limit]} at size {limit}, including returning leaders")


def scan_from_zero(rng, steps):
    """Certify the first two points at every level using only forward clocks."""
    best = [inf] * (steps + 1)
    second = best.copy()
    labels = [None] * (steps + 1)
    mass = 0.0
    index = 0
    while True:
        mass += rng.expovariate(1)
        score = log(mass)
        # All subsequent uncentered scores of all unseen rows exceed this one.
        if score > max(second):
            return labels, [exp(x - k * log(2)) for k, x in enumerate(best)], [
                b - a for a, b in zip(best, second)]
        for k in range(steps + 1):
            if k:
                score += rng.expovariate(1)
            if score < best[k]:
                second[k], best[k], labels[k] = best[k], score, index
            elif score < second[k]:
                second[k] = score
        index += 1


def check_particle_laws():
    rng = Random(107431)
    samples = 10000
    steps = 4
    counts = Counter()
    for _ in range(samples):
        labels, minima, gaps = scan_from_zero(rng, steps)
        counts["gap"] += gaps[-1] > log(3)
        counts["adjacent"] += labels[-1] == labels[-2]
        counts["asymmetric void"] += minima[0] > 1 and minima[-1] > 1 / 32
        counts["equal cutoff void"] += min(minima[0], minima[-1]) > 1

    # Final mass is at least initial mass divided by 16, so the asymmetric
    # void reduces to the initial void. For equal cutoffs split the overlap
    # integral at Gamma(4,1) = 4 log(2). Above the split the rate tilts to 2.
    split = steps * log(2)

    def survival(x):
        return exp(-x) * sum(x**j / factorial(j) for j in range(steps))

    overlap = 1 - survival(split) + survival(2 * split)
    assert 0 < overlap <= (sqrt(2) / 1.5) ** steps
    targets = {"gap": 1 / 3, "adjacent": log(2),
               "asymmetric void": exp(-1), "equal cutoff void": exp(overlap - 2)}
    for name, target in targets.items():
        observed = counts[name] / samples
        se = sqrt(target * (1 - target) / samples)
        assert abs(observed - target) < 6 * se, (name, observed, target, se)
        print(f"{name}: {observed:.5f}, analytic {target:.5f}, SE {se:.5f}")


def bridge_law(left, right):
    """Integrate three independent uniform scores on their actual intervals."""
    cuts = sorted(set(left + right))
    laws = []
    for i, (start, end) in enumerate(zip(left, right)):
        def density(x):
            tails = [min(1, max(0, (b - x) / (b - a)))
                     for j, (a, b) in enumerate(zip(left, right)) if i != j]
            return prod(tails) / (end - start)

        probability = Fraction(0)
        for a, b in zip(cuts, cuts[1:]):
            if start <= a < b <= end:
                # The product of two uniform survival functions is quadratic
                # on each open segment. Simpson integration is exact here.
                value = density(a) + 4 * density((a + b) / 2) + density(b)
                probability += (b - a) * value / 6
        laws.append(probability)
    assert sum(laws) == 1
    return laws


def check_bridge():
    rows = [(0, 1, 3), (6, 4, 5), (9, 12, 10), (16, 14, 15), (19, 21, 20)]
    rows = [tuple(map(Fraction, row)) for row in rows]
    evens = [row.index(min(row)) for row in rows]
    laws = [bridge_law(a, b) for a, b in zip(rows, rows[1:])]
    p = [law[prev] for law, prev in zip(laws, evens)]
    for left, right, prev, repeat in zip(rows, rows[1:], evens, p):
        gap = sorted(left)[1] - left[prev]
        assert repeat >= min(1, gap / (right[prev] - left[prev])) > 0
    witness = [Fraction(0) for _ in laws]
    cross = witness.copy()
    er = er2 = ez = ez2 = Fraction(0)
    for odds in product(range(3), repeat=len(laws)):
        mass = prod(law[w] for law, w in zip(laws, odds))
        distinct = len(set(evens).union(odds))
        residuals = [x - (w == prev) for x, w, prev in zip(p, odds, evens)]
        z = sum(residuals)
        ez += mass * z
        ez2 += mass * z**2
        er += mass * distinct
        er2 += mass * distinct**2
        for t, w in enumerate(odds):
            cross[t] += mass * distinct * residuals[t]
            if w not in evens and odds.count(w) == 1:
                witness[t] += mass * p[t]
    assert cross == witness and min(witness) > 0
    assert ez == 0 and ez2 == sum(x * (1 - x) for x in p)
    assert sum(witness)**2 <= (er2 - er**2) * ez2
    print("All four bridge covariance identities and the variance inequality hold exactly")


def check_coupling():
    """Reconstruct shared rows from an independently sampled chronological tree."""
    rng = Random(31947)
    size = 257
    depth = 8
    certified = stable = 0
    for _ in range(100):
        births = [0.0]
        dates = [[] for _ in range(size)]
        for child in range(1, size):
            births.append(births[-1] + rng.expovariate(child))
            dates[rng.randrange(child)].append(births[-1])

        # Conditional on the entire history to this size, each next clock
        # starts afresh at the horizon, even if its owner last gave birth earlier.
        mass = 0.0
        positions = []
        for _vertex in range(size + 1):
            mass += rng.expovariate(1)
            positions.append(log(mass))
        shifts = [b - x for b, x in zip(births, positions)]
        for times in dates:
            later = births[-1]
            while len(times) < depth:
                later += rng.expovariate(1)
                times.append(later)

        for k in range(depth):
            tree = [row[k] for row in dates]
            particle = [t - shift for t, shift in zip(tree, shifts)]
            first, second = sorted(range(size), key=particle.__getitem__)[:2]
            tree_first = min(range(size), key=tree.__getitem__)
            if tree[tree_first] > births[-1] or particle[first] >= positions[-1]:
                continue
            certified += 1
            difference = tree[tree_first] - particle[first]
            assert min(shifts) - 1e-12 <= difference <= max(shifts) + 1e-12
            # Both global minimizers are certified. On their common index
            # suffix the oscillation of the shifts equals twice the smallest
            # uniform error achievable by subtracting a common constant.
            suffix = shifts[min(first, tree_first):]
            if particle[second] - particle[first] > max(suffix) - min(suffix):
                stable += 1
                assert first == tree_first
    assert 0 < stable < certified
    print(f"Shared-clock coupling: {certified} certified pairs of minima, "
          f"{stable} passing the sufficient gap test")


def check_two_ceilings():
    # The first layer has a single path anchored on the right, with masses
    # (10,6). A fresh proposal (9,y) must be rejected for y=7 because of
    # its right endpoint, even though its left endpoint exceeds the old cutoff.
    for y in (7, 9):
        events = iter([(1, 17), (1, 6), (1, 17), (2, log(12 / 10)),
                       (1, 9), (1, 17), (1, log(2 * y / 9)), (1, 17)])

        class Tape:
            def expovariate(self, rate):
                expected, value = next(events)
                assert rate == expected
                return value

        labels, minima = sample_window(Tape(), 2)
        assert next(events, None) is None
        assert isclose(exp(minima[0]), 10 if y == 7 else 9)
        assert isclose(exp(minima[1]), 6)
        assert (labels[0] == labels[1]) == (y == 7)
    print("Two-ceiling sampler: right-anchored carryover and old-region rejection passed")


if __name__ == "__main__":
    exhaustive_trees(9)
    check_particle_laws()
    check_bridge()
    check_coupling()
    check_two_ceilings()
