"""Cold audit of (7)-(8) at t=2, with exact arithmetic through degree four in p.

The direct calculation uses only finite propagation. The gap calculation
continues each two-step history to eventual absorption. Its continuation
probabilities are certified against the synchronous Bellman equations.
Run with python verify/audit_a_check.py (standard library).
"""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod


ORDER = 4
TIME = 2
ONE = Fraction(1)


@cache
def completion(n, holes, positions):
    """Candidate probability of filling every hole before any exit from (0,n)."""
    if not positions:
        return ONE
    x, *others = positions
    left = max((z for z in holes if z < x), default=0)
    right = min((z for z in holes if z > x), default=n)
    value = Fraction(0)
    for z, numerator in ((left, right - x), (right, x - left)):
        if z in holes:
            remaining = tuple(h for h in holes if h != z)
            value += Fraction(numerator, right - left) * completion(n, remaining, tuple(others))
    return value


def certify_completion(n):
    """Exhaust the finite state space, including collisions, without using labels.

    The claimed boundary values are 1 at completion and 0 at the first exit.
    Uniqueness follows because n all-right rounds force absorption or exit,
    with probability bounded below uniformly in the finite state space.
    """
    sites = set(range(1, n))
    count = 0
    for number in range(1, n // 2 + 1):
        for holes in combinations(sorted(sites), number):
            for positions in combinations_with_replacement(sorted(sites.difference(holes)), number):
                total = Fraction(0)
                for jumps in product((-1, 1), repeat=number):
                    dest = [x + step for x, step in zip(positions, jumps)]
                    if min(dest) == 0 or max(dest) == n:
                        continue
                    remaining = []
                    for hole in holes:
                        if hole in dest:
                            dest.remove(hole)
                        else:
                            remaining.append(hole)
                    total += completion(n, tuple(remaining), tuple(sorted(dest)))
                assert total == 2**number * completion(n, holes, positions), (n, holes, positions)
                count += 1
    return count


def tagged_round(active, blocked, n):
    """Emit labelled outcomes. A missing wall (n=None) gives the full line."""
    for steps in product((-1, 1), repeat=len(active)):
        arrivals = [(label, x + step) for (label, x), step in zip(active, steps)]
        if n is not None and any(x <= 0 or x >= n for _, x in arrivals):
            continue
        candidates = {}
        for label, x in arrivals:
            if x not in blocked:
                candidates.setdefault(x, []).append(label)
        choices = candidates.values()
        weight = Fraction(1, 2**len(active) * prod(map(len, choices)))
        for winners in product(*choices):
            survivors = tuple((label, x) for label, x in arrivals if label not in winners)
            yield survivors, blocked.union(candidates), weight


def marks(cars, n=None, required=()):
    """Compute one- and two-label survival weights, optionally with completion."""
    states = {(tuple((x, x) for x in cars), frozenset(cars)): ONE}
    for _ in range(TIME):
        following = Counter()
        for (active, blocked), mass in states.items():
            for survivors, filled, chance in tagged_round(active, blocked, n):
                if survivors and all(any(label == tag for label, _ in survivors) for tag in required):
                    following[survivors, filled] += mass * chance
        states = following
    weights = Counter()
    for (survivors, blocked), mass in states.items():
        if n is not None:
            holes = tuple(x for x in range(1, n) if x not in blocked)
            positions = tuple(sorted(x for _, x in survivors))
            mass *= completion(n, holes, positions)
        labels = [label for label, _ in survivors]
        for size in (1, 2):
            for tags in combinations(labels, size):
                weights[tags] += mass
    return weights


def word_coefficient(cars, spots, degree):
    """Coefficient of p^degree in p^cars (1-p)^spots."""
    k = degree - cars
    return (-1)**k * comb(spots, k) if 0 <= k <= spots else 0


def direct(tags):
    # Every final tag is within TIME of its start, and the backward cone
    # from each such observation reaches at most TIME more sites either way.
    region = set(range(min(tags) - 2*TIME, max(tags) + 2*TIME + 1))
    coeff = [Fraction(0)] * (ORDER + 1)
    for j in range(len(tags), ORDER + 1):
        mass = Fraction(0)
        for others in combinations(sorted(region.difference(tags)), j - len(tags)):
            cars = tuple(sorted(tags + others))
            mass += marks(cars, required=tags)[tags]
        for degree in range(j, ORDER + 1):
            coeff[degree] += mass * word_coefficient(j, len(region) - j, degree)
    return coeff


def marked_gaps():
    gap = {}
    for j in range(1, ORDER + 1):
        n = 2*j + 1
        weights = Counter()
        for cars in combinations(range(1, n), j):
            weights.update(marks(cars, n))
        gap[j] = weights
    return gap


def anchored_gap_coefficient(j, degree):
    # v W contributes (1-2p) p^j (1-p)^(j+1) times the conditional sum.
    return word_coefficient(j, j + 1, degree) - 2 * word_coefficient(j, j + 1, degree - 1)


def check_covariances(gap):
    marginal = direct((0,))
    for degree in range(ORDER + 1):
        prediction = sum(anchored_gap_coefficient(j, degree) * value
                         for j, weights in gap.items()
                         for tags, value in weights.items() if len(tags) == 1)
        assert marginal[degree] == prediction, (degree, marginal, prediction)

    # K for length 3 vanishes at positive times: a lone car parks or exits
    # on its first jump. Thus only two length-5 gaps enter (8) through p^4.
    assert not any(gap[1].values())
    singles = {i: gap[2][(i,)] for i in range(1, 5)}
    for d in range(1, 10):
        joint = direct((0, d))
        for degree in range(ORDER + 1):
            covariance = joint[degree] - sum(marginal[k] * marginal[degree-k]
                                             for k in range(degree + 1))
            shared = sum(anchored_gap_coefficient(j, degree) * value
                         for j, weights in gap.items()
                         for tags, value in weights.items()
                         if len(tags) == 2 and tags[1] - tags[0] == d)
            # At p=0, f_1=v=1. Hence u(k)-v equals -1 for k<0 and 0
            # elsewhere, including at the shared boundary k=0.
            correction = 0
            if degree == 4:
                correction = -sum(x*y for i, x in singles.items() for j, y in singles.items()
                                  if d - (5-i) - j < 0)
            assert covariance == shared + correction, (d, degree, covariance, shared, correction)
            if degree == 4 and d == 1:
                assert correction < 0 and shared > 0
            if d > 4*TIME:
                assert covariance == 0


if __name__ == "__main__":
    checked = sum(certify_completion(n) for n in range(3, 2*ORDER + 2, 2))
    check_covariances(marked_gaps())
    print(f"Checked {checked} synchronous absorption equations exactly.")
    print("Two-step marginal and covariances at distances 1 through 9 agree through p^4.")
