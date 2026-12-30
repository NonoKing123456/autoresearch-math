"""Independent finite audit of the unfolding, renewal windows, and score gain."""
from fractions import Fraction
from itertools import product
from math import log
from random import Random


STEPS = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0),
         (0, 0, 1), (0, 0, -1))
UP = STEPS[0]


def heights(steps):
    levels = [0]
    for dy, _, _ in steps:
        levels.append(levels[-1] + dy)
    return levels


def opposite(step):
    return tuple(-a for a in step)


def reverse(steps):
    return tuple(map(opposite, reversed(steps)))


def reflect_height(steps, direction):
    return tuple((direction * dy, dx, dz) for dy, dx, dz in steps)


def unfold_and_recover(steps):
    levels = heights(steps)
    assert all(v > 0 for v in levels[1:])
    remaining = steps
    direction = 1
    pieces = {}
    while remaining:
        viewed = reflect_height(remaining, direction)
        levels = heights(viewed)
        span = max(levels)
        assert all(v > 0 for v in levels[1:])
        cut = len(levels) - 1 - levels[::-1].index(span)
        assert cut and span not in pieces
        pieces[span] = viewed[:cut]
        remaining = remaining[cut:]
        direction *= -1
    # Decode using only unordered, height-indexed bridges.
    recovered = ()
    for i, span in enumerate(sorted(pieces, reverse=True)):
        piece = pieces[span]
        levels = heights(piece)
        assert levels[-1] == span and all(0 < v <= span for v in levels[1:])
        recovered += reflect_height(piece, (-1)**i)
    assert recovered == steps
    return len(pieces)


def test_normalization_maps():
    seen = {(0, 0, 0)}
    count = deepest = 0

    def visit(point, steps):
        nonlocal count, deepest
        levels = heights(steps)
        cut = levels.index(min(levels))
        left = reverse(steps[:cut])
        right = (UP,) + steps[cut:]
        for side in (left, right):
            deepest = max(deepest, unfold_and_recover(side))
        assert reverse(left) + right[1:] == steps
        count += 1
        if len(steps) == 6:
            return
        for step in STEPS:
            dest = tuple(a + b for a, b in zip(point, step))
            if dest not in seen:
                seen.add(dest)
                visit(dest, steps + (step,))
                seen.remove(dest)

    visit((0, 0, 0), ())
    assert count == 21373 and deepest == 2
    right_step = STEPS[2]
    three_spans = (UP,)*3 + (right_step,) + (opposite(UP),)*2 + (right_step, UP)
    assert unfold_and_recover(three_spans) == 3
    return count


def test_window_probabilities():
    # Compute avoidance as a first-hit problem with absorbing success/failure.
    rng = Random(69037)
    windows = 0
    for r in (8, 64, 512):
        a, b = r // 4, r // 2
        support = sorted({1, a-1, a, a+1, b-1, b, b+1, 3*r})
        weights = [[int(i == j) for i in range(len(support))]
                   for j in range(len(support))]
        weights += [[rng.randrange(1, 6) for _ in support] for _ in range(25)]
        for row in weights:
            law = [(n, Fraction(k, sum(row))) for n, k in zip(support, row) if k]
            avoid = [Fraction(0)] * b
            for start in reversed(range(a)):
                avoid[start] = sum(p * (avoid[start+n] if start+n < b else 1)
                                   for n, p in law)
            def cap(t):
                return sum(p * min(n, t) for n, p in law)
            tail = sum(p for n, p in law if n > a)
            assert avoid[0] <= 2*a*tail/cap(a) <= 4*(cap(a)-cap(a//2))/cap(a)
            windows += 1
    return windows


def x_arm(span, pieces):
    # This bridge atom recrosses every internal axial level on another row.
    # Return its concatenation's x trace and the actual atom junctions.
    atom = ([1] * span + [0, 0] + [-1] * (span-1) + [0] + [1] * (span-1))
    trace = [0]
    junctions = set()
    for _ in range(pieces):
        for increment in atom:
            trace.append(trace[-1] + increment)
        junctions.add(len(trace)-1)
    return trace, junctions


def test_conditioned_scores():
    # A alternates +y steps with transverse steps (+z for a zero x increment).
    # B determines E independently of the orientation of A.
    r_values = (64, 512)
    prefixes = []
    for pattern in ((0,), (1,), (1,-1), (1,1,-1)):
        trace = [0]
        for k in range(600):
            trace.extend((trace[-1], trace[-1]+pattern[k % len(pattern)]))
        prefixes.append(trace)
    masks = tuple(product((0, 1), repeat=2))
    cases = 0
    sign_types = set()
    for r, span, turn in product(r_values, (1, 5, 17, 24, 81, 110), (2, 5)):
        pieces = max(10, r//(3*span+1)+1)
        btrace, junctions = x_arm(span, pieces)
        forced = any(r//4 <= k < r//2 for k in junctions)
        # Work given E. This B has y rise 3*pieces. Its y reflection drops
        # out of E for either turn length (take the common cap P = 5).
        samples = []
        for a_index, prefix in enumerate(prefixes):
            for mirror in (-1, 1):
                first, last = [], []
                for off in range(r):
                    i, j = r//4-off, 3*r//4-off
                    if off < r//8:
                        dx = btrace[j-turn] - btrace[i-turn]
                        sign = (dx > 0) - (dx < 0)
                        sign_types.add(sign)
                        if forced:
                            assert sign == 1
                        first.append(log(1+sign/4))
                    if off >= 7*r//8:
                        tip = len(prefix)-1
                        dx = mirror*(prefix[tip+j] - prefix[tip+i])
                        sign = (dx > 0) - (dx < 0)
                        last.append(log(1-sign/4))
                samples.append((a_index, mirror, sum(first)/len(first),
                                sum(last)/len(last)))
        baseline = sum(item[3] for item in samples)/len(samples)
        assert baseline >= log(15/16)/2 - 1e-12
        # Discard tuples based on A's orientation independently of the shift.
        # These deliberately asymmetric selections can skew the last eighth.
        for drop_positive, drop_negative in masks:
            kept = [v for v in samples
                    if not (v[0] == 1 and (drop_positive if v[1] > 0 else drop_negative))]
            lost = 1-len(kept)/len(samples)
            last_mean = sum(v[3] for v in kept)/len(kept)
            assert abs(last_mean-baseline) <= lost*log(5/3) + 1e-12
            first_floor = log(5/4) if forced else log(3/4)
            assert min(v[2] for v in kept) >= first_floor - 1e-12
            cases += 1
    assert sign_types == {-1, 0, 1}
    return cases


if __name__ == "__main__":
    print("Round trips through the normalization maps:", test_normalization_maps())
    print("Exact forward renewal window inequalities:", test_window_probabilities())
    print("Shift-averaged conditional score cases:", test_conditioned_scores())
