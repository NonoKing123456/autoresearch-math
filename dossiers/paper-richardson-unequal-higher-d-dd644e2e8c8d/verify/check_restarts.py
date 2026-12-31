"""Exact finite checks of Proposition 7. The tree tests the conditioning
argument on dependent events, independently of the Richardson geometry.
"""
from collections import defaultdict
from fractions import Fraction as Q
from itertools import product


def check_budget():
    cases = 0
    for d, rate, m, q in product((3, 5, 40), (Q(1001, 1000), Q(7, 2)),
                                 (1, Q(13, 4), 71), (2, 3, 9, 64)):
        r = 1
        while r ** (d - 1) < 20 * d * m:
            r += 1
        g = 8 * d * r + q
        length = 4096 * d * rate * q * m * g**2
        delta = 32 * g / length
        power = (1 + delta)**q
        assert q * delta <= Q(1, 4) and power < 2
        excess = power - 1 - q * delta
        assert 0 <= excess <= (q * delta)**2
        bound = 2 * d * rate * m * length * (q * delta)**2
        assert bound == Q(q, 2)
        # On dividing the tail estimate by the cutoff e, the exponent
        # becomes (1 - q) + bound - 1.
        assert 1 - q + bound - 1 == -Q(q, 2)
        cases += 1
    print(f"{cases} exact moment and cutoff checks")


def check_tree(horizon, length):
    # Four equally likely outcomes per tick. 0 and 1 end all future
    # low time, 2 spends a high tick and loses confinement at odd times, 3 spends
    # a low tick. An independent final coin defines the terminal event
    # with probability depending on the entire history of low ticks.
    # Given an active prefix, a further low tick has probability <= 1/3.
    # Terminal probabilities range from 1/2 to 1, so even among terminal
    # successes this probability is <= 1/2, smaller than 1 - 1/e.
    n = horizon // length
    p = [0] * (n + 2)
    groups = defaultdict(lambda: [0, 0, 0])
    total = 2 * 4**horizon
    for path in product(range(4), repeat=horizon):
        crossings = [0]
        lost = horizon + 1
        low = 0
        for t, mark in enumerate(path, 1):
            if mark < 2:
                break
            if mark == 2:
                if t % 2:
                    lost = min(lost, t)
            else:
                low += 1
                if low % length == 0:
                    crossings.append(t)
        successes = 1 + low % 2
        for j, t in enumerate(crossings):
            if t >= lost:
                break
            p[j] += successes
            group = groups[j, path[:t]]
            group[0] += 2
            group[1] += successes
            if low >= (j + 1) * length:
                group[2] += successes

    rhs = [Q(0)] * (n + 1)
    weighted_terminal = [Q(0)] * (n + 1)
    for (j, prefix), (mass, terminal, further) in groups.items():
        weight = Q(1, 4**len(prefix))
        assert weight == Q(mass, total)
        assert 2 * further <= terminal
        if horizon - len(prefix) < length:
            assert further == 0
        weighted_terminal[j] += weight * Q(terminal, mass)
        rhs[j] += weight * Q(further, mass)
    for j in range(n + 1):
        assert weighted_terminal[j] == Q(p[j], total)
        assert Q(p[j+1], total) <= rhs[j] <= weighted_terminal[j] / 2
        assert 2**j * p[j] <= p[0]
    if length < horizon:
        # Dropping future confinement must genuinely enlarge some events.
        assert Q(p[1], total) < rhs[0]
    return len(groups)


if __name__ == "__main__":
    check_budget()
    checked = sum(check_tree(h, length) for h in range(8)
                  for length in (1, 2, 3, 8))
    print(f"{checked} stopped histories, including crossings at the horizon")
