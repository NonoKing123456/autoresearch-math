"""Finite checks for PROOF_NOTE.md. Run with python verify/check_main.py.

Only standard library and exact arithmetic. These checks are independent of
the asymptotic proof.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product


def neighbors(x):
    for i, coord in enumerate(x):
        for delta in (-1, 1):
            yield x[:i] + (coord + delta,) + x[i + 1:]


def first_hit(targets, d, p, horizon):
    """Sum the killed first-entrance weights up to the stated step."""
    b = (1 - p) / (2 * d)
    live = {(0,) * d: 1}
    ans = Fraction(0)
    for step in range(horizon + 1):
        ans += b**step * sum(live.pop(y, 0) for y in set(targets))
        if step == horizon:
            break
        new = defaultdict(int)
        for x, count in live.items():
            for z in neighbors(x):
                new[z] += count
        live = new
    return ans


def check_union():
    # The omitted hitting probabilities are at most q**(horizon+1).
    # Propagate the resulting intervals through both sides of (2).
    d, p, horizon = 2, Fraction(1, 2), 36
    tail = (1 - p)**(horizon + 1)
    pairs = [((0, 0), (1, 2)), ((2, 1), (2, 1)),
             ((1, 0), (0, 1)), ((-3, 1), (2, 0)), ((2, 2), (3, 2))]
    for x, y in pairs:
        z = tuple(v - u for u, v in zip(x, y))
        hx, hy, hz = (first_hit([a], d, p, horizon) for a in (x, y, z))
        union = first_hit([x, y], d, p, horizon)
        lower = (hx + hy) / (1 + hz + tail)
        upper = (hx + hy + 2 * tail) / (1 + hz)
        assert lower <= union + tail and union <= upper
    print(f"Union identity: {len(pairs)} interval checks passed (tail <= {tail}).")


def paths(prefix, steps_left):
    yield prefix
    if steps_left:
        for x in neighbors(prefix[-1]):
            yield from paths(prefix + (x,), steps_left - 1)


def check_splitting(d, p, horizon):
    b = (1 - p) / (2 * d)
    assert b.numerator == 1
    r = b.denominator
    targets = {(1, 0) + (0,) * (d - 2), (-1, 1) + (0,) * (d - 2)}
    origin = (0,) * d
    short, long, unpaired = {}, {}, set()
    for path in paths((origin,), horizon):
        hits = [y for y in targets if path[-1] == y and y not in path[:-1]]
        options = [y for y in targets if y in neighbors(path[-1]) and y not in path]
        assert len(hits) + len(options) <= 1
        if hits:
            long[path] = hits[0]
        elif options:
            if len(path) <= horizon:  # Keep both members within the horizon.
                short[path] = options[0]
        else:
            unpaired.add(frozenset(path))
    assert {path + (y,): y for path, y in short.items()} == long
    for y in targets:
        short_mass = sum(p * b**(len(a) - 1) for a in short if short[a] == y)
        long_mass = sum(p * b**(len(a) - 1) for a in long if long[a] == y)
        assert b * short_mass == long_mass == p * first_hit([y], d, p, horizon)

    # Given the revealed data, only the visited set and possible new target
    # of each copy matter. Include repeated pairs and interfering prefixes.
    states = {(frozenset(path), y) for path, y in short.items()}
    assert any(base & targets for base, _ in states)
    others = [(base, None) for base in unpaired]
    count = 0
    for copies in product(states, list(states) + others):
        base = copies[0][0] | copies[1][0]
        counts = Counter(y for _, y in copies if y is not None)
        # Exact unnormalized generating polynomial from the lemma.
        predicted = Counter({len(base): 1})
        for y, m in counts.items():
            no_new = (1 + r)**m if y in base else r**m
            new = (1 + r)**m - no_new
            updated = Counter()
            for k, weight in predicted.items():
                updated[k] += weight * no_new
                updated[k + 1] += weight * new
            predicted = updated
        # Directly enumerate the appendings, with relative masses r and 1.
        observed = Counter()
        alternatives = [[(a, r), (a | {y}, 1)] if y is not None else [(a, 1)]
                        for a, y in copies]
        for (u, wu), (v, wv) in product(*alternatives):
            observed[len(u | v)] += wu * wv
            for y in targets:
                clean = counts[y] == 1 and y not in base
                event = counts[y] == 1 and all(
                    y not in visited for (_, t), visited in zip(copies, (u, v))
                    if t != y)
                assert event == clean
        assert observed == +predicted
        count += 1
    print(f"d={d}, p={p}: {len(long)} pairs, {count} conditional laws passed.")


if __name__ == "__main__":
    check_union()
    check_splitting(2, Fraction(1, 3), 5)
    check_splitting(3, Fraction(1, 2), 4)

