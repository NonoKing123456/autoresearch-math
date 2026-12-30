"""Independent exact-arithmetic audit. Run with python verify/audit_a_check.py."""

from bisect import bisect_left
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import ceil, floor


def certify_game_bonus():
    """Enclose the sum defining b_m from below, independently of the log estimate."""
    m = 2**24
    scale = 10**12
    harmonic_upper = bonus_lower = 0
    first = 1
    while first <= m:
        last = min(m, first + first // 256)
        length = last - first + 1
        # Units of 1/scale. Bound each 1/k in the block by 1/first.
        upper = harmonic_upper + ceil(F(scale * (length - 1), first))
        bonus_lower += (length * scale**2) // (4 * (4 * last * scale + upper))
        harmonic_upper += ceil(F(scale * length, first))
        first = last + 1
    assert F(bonus_lower - scale, scale * m) > F(2, 10**9)
    return F(bonus_lower, scale)


def nested_windows():
    """Test Lemma 2 on genuine schedules with three pairs at separated scales."""
    tol = F(1, 20)
    primes = (47, 53)
    period = primes[0] * primes[1]
    shares = (1 / F(47), 1 / F(53), 1 - 1 / F(47) - 1 / F(53))
    pair_cap = party_cap = 3
    sizes = [period]
    denoms = []
    for share in reversed(shares):
        divisor = max(1 + floor(2 / share), ceil((9 * sizes[0] + 1) / (2 * tol)))
        denoms.insert(0, divisor)
        sizes.insert(0, 3 * divisor)

    def pairs(h):
        first = floor(h * shares[0] + F(2, 7))
        second = floor((h - first) * shares[1] / (1 - shares[0]) + F(5, 6))
        return (first, second, h - first - second)

    paths = set()
    for trial, shifts in enumerate(product((F(0), F(99, 100)), repeat=3)):
        # Rounding within each pair defines a valid binary split for all times.
        def minor(j, h):
            return floor(F(pairs(h)[j], denoms[j]) / shares[j] + shifts[j])

        start = 10**22 + trial * 7919
        branch, levels, errors = [], [], []
        for j, divisor in enumerate(denoms):
            # Different previous answers select different interior phases.
            phase = F(2 + sum((k + 1) * b for k, b in enumerate(branch)), 8)
            cycle = ceil(F(start, divisor))
            left = cycle * divisor + ceil((phase - tol) * divisor)
            right = cycle * divisor + floor((phase + tol) * divisor)
            assert start <= left <= right < start + sizes[j]
            assert right - left + 1 >= 9 * sizes[j + 1]

            # Locate each change by monotone search without iterating huge windows.
            span = range(right - left + 1)
            offsets = [0]
            for value in range(minor(j, left) + 1, minor(j, right) + 1):
                offsets.append(bisect_left(span, value, key=lambda k: minor(j, left + k)))
            offsets.append(right - left + 1)
            longest = max(zip(offsets, offsets[1:]), key=lambda ab: ab[1] - ab[0])
            assert longest[1] - longest[0] >= sizes[j + 1]
            start = left + longest[0]
            level = minor(j, start)
            levels.append(level)
            errors.append(level - cycle - phase)
            branch.append(int(level > cycle))
        paths.add(tuple(branch))

        for j in range(3):
            for h in (start, start + period - 1):
                assert minor(j, h) == levels[j]
                assert abs(levels[j] - F(h, denoms[j]) - errors[j]) <= tol
        for upper in (False, True):
            endpoint = ([min(pair_cap, e + party_cap) for e in errors] if upper
                        else [max(-pair_cap, e - party_cap) for e in errors])
            shift = tol if upper else -tol
            residues = []
            for p, end in zip(primes, endpoint):
                fractions = [(F(r, p) + end + shift) % 1 for r in range(p)]
                residue = (max if upper else min)(
                    (r for r in range(p) if fractions[r]), key=fractions.__getitem__)
                distance = 1 - fractions[residue] if upper else fractions[residue]
                assert 0 < distance < tol
                residues.append(residue)
            hits = [h for h in range(start, start + period)
                    if all(h % p == r for p, r in zip(primes, residues))]
            assert len(hits) == 1
            h, = hits
            raw = [h * share + end + shift for share, end in zip(shares, endpoint)]
            counts = pairs(h)
            if upper:
                assert all(k <= floor(x) for k, x in zip(counts, raw))
                assert sum(endpoint) >= 2 - 6 * tol
            else:
                assert all(k >= ceil(x) for k, x in zip(counts, raw))
                assert sum(endpoint) <= -2 + 6 * tol
    assert len(paths) == 8
    return len(paths)


def triple_counts(rates, t):
    quotients = [divmod(t * q, 1) for q in rates]
    parts = [f for _, f in quotients]
    up = [2 * f >= 1 for f in parts]
    if (not any(up) and sum(parts) > 1) or (all(up) and sum(parts) < 2):
        # The signed time remaining to half, including negative values.
        order = sorted(range(3), key=lambda i: (F(1, 2) - parts[i]) / rates[i])
        selected = order[-1] if all(up) else order[0]
        up[selected] = not up[selected]
    return tuple(k + b for (k, _), b in zip(quotients, up))


def triple_cells(rates):
    """Check all continuous-time cells over two periods, including singleton cells."""
    events = sorted({F(k, d) for d in (sum(rates), *(2 * q for q in rates))
                     for k in range(2 * d + 1)})
    cells = [(events[0], events[0])]
    for left, right in zip(events, events[1:]):
        cells.extend(((left, right), (right, right)))
    previous = (0, 0, 0)
    # For each i, retain the last point/supremum at which each level occurred.
    last_seen = [{} for _ in rates]
    # Maximize (q_i+q_j)s - Z_i(s) on earlier cells with large negative error.
    maxima = {}
    for left, right in cells:
        mid = (left + right) / 2
        counts = triple_counts(rates, mid)
        assert all(old <= new for old, new in zip(previous, counts))
        previous = counts
        for end in (left, right):
            errors = [k - q * end for k, q in zip(counts, rates)]
            for sign in (-1, 1):
                assert sum(max(0, sign * e) for e in errors) <= 1
        for i, (q, k) in enumerate(zip(rates, counts)):
            # Explicitly distinguish an attained boundary from a one-sided limit.
            for level in (k - 2, k - 3):
                if level in last_seen[i]:
                    s, attained = last_seen[i][level]
                    gap = 4 * q * (left - s)
                    assert gap > 1 or (gap == 1 and not (attained and left == right))
            # Any increase of >=4 needs >1/4 ideal increment by the error bound.
            last_seen[i][k] = (right, left == right)
            e = k - q * mid
            for j, other in enumerate(rates):
                if j == i:
                    continue
                slope = q + other
                if e > F(1, 2) and (i, j) in maxima:
                    assert maxima[i, j] <= slope * left - k + 1
                if e < -F(1, 2):
                    val = slope * right - k
                    maxima[i, j] = max(val, maxima.get((i, j), val))
    return len(cells)


def schedule_boxes():
    """Compare (3) to all binary recipient words for arbitrary small integer bounds."""
    horizon = 4
    words = list(product((0, 1), repeat=horizon))
    prefixes = [tuple(sum(w[:t]) for t in range(horizon + 1)) for w in words]
    curves = [(0,) + tail for tail in combinations_with_replacement(range(3), horizon)]
    boxes = []
    for low, high in product(curves, repeat=2):
        if any(a > b for a, b in zip(low, high)):
            continue
        masks = []
        for complement in (False, True):
            mask = 0
            for n, prefix in enumerate(prefixes):
                path = [t - k if complement else k for t, k in enumerate(prefix)]
                if all(a <= k <= b for a, k, b in zip(low, path, high)):
                    mask |= 1 << n
            masks.append(mask)
        boxes.append((low, high, *masks))
    for a, b, first, _ in boxes:
        for c, d, _, second in boxes:
            capacity = all(b[t] + d[t] >= t for t in range(1, horizon + 1))
            feasible = capacity and all(
                max(0, a[t] - b[s]) + max(0, c[t] - d[s]) <= t - s
                for t in range(1, horizon + 1) for s in range(t))
            assert feasible == bool(first & second), (a, b, c, d)
    return len(boxes)**2


def closed_seat_word(weights, exact_pair_quota):
    """Search actual recipient words, merging equal count vectors at each prefix."""
    total = sum(weights)
    frontier = {(0,) * len(weights)}
    for h in range(1, total + 1):
        reachable = set()
        for state in frontier:
            for i, limit in enumerate(weights):
                if state[i] == limit:
                    continue
                v = state[:i] + (state[i] + 1,) + state[i + 1:]
                err = [n * total - h * w for n, w in zip(v, weights)]
                pair_err = [a + b for a, b in zip(err[::2], err[1::2])]
                party_max = max(map(abs, err))
                pair_max = max(map(abs, pair_err))
                if exact_pair_quota:
                    valid = pair_max < total and 2 * party_max <= 3 * total
                else:
                    valid = 3 * max(party_max, pair_max) <= 4 * total
                if valid:
                    reachable.add(v)
        assert reachable, (weights, exact_pair_quota, h)
        frontier = reachable
    assert frontier == {weights}


if __name__ == "__main__":
    print("Certified rational lower bound on b_(2^24):", certify_game_bonus())
    print("Distinct adaptive branches extracted:", nested_windows())
    profiles = list(product((1, 2, 5, 9), repeat=3))
    profiles.extend(((1, 17, 91), (91, 17, 1), (12, 12, 13), (31, 32, 33)))
    print("Triple event and open cells checked:", sum(map(triple_cells, profiles)))
    print("Scheduling interval systems checked against all words:", schedule_boxes())
    pairs = ((1, 1), (2, 3), (1, 3), (1, 6), (2, 7))
    cases = [sum(group, ()) for m in (2, 3)
             for group in combinations_with_replacement(pairs, m)]
    for weights in cases:
        for exact in (False, True):
            closed_seat_word(weights, exact)
    print("Periodic feasibility checks on actual seat recipients:", 2 * len(cases))
