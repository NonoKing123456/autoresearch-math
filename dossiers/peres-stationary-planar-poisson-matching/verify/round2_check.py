"""Finite checks for the boundary, cost and calibration arguments in MASTER_PROOF.md.

Run with Python 3. No simulation of infinite-volume or limiting laws is used.
"""
from itertools import product, permutations, combinations_with_replacement
from math import log, sqrt
from pathlib import Path
import re


def check_bounds():
    doc = (Path(__file__).resolve().parents[1] / "MASTER_PROOF.md").read_text(encoding="utf-8")
    tags = re.findall(r"\\tag\{([^}]+)\}", doc)
    assert len(set(tags)) == len(tags)
    for tag in ("3.7", "6.3a", "6.10", "7.10a", "7.11", "7.12", "7.13", "C.3", "D.4"):
        assert tag in tags
    for ref in ("2610.21070#page=27", "2001.08074#page=8", "2105.07329#page=5",
                "2612.04622v1", "2609.08717#page=2"):
        assert ref in doc
    chain = 6 * sqrt(2) * (1 + sqrt(2)) * sqrt(2 * (log(2) + 6 * log(5)))
    assert chain < 94
    assert 4 * sqrt(2) < 6
    assert (6 + sqrt(5 / 2)) * sqrt(2) < 11
    assert 11 + 4 * sqrt(2) < 17
    # In units of c_g, coordinate along F(s) as the origin of the intervals.
    low_bal, high_bal = -94 - 6, 6
    low_fin, high_fin = -94 - 14, 17
    low_stat, high_stat = -94 - 1, 6
    assert 2 * max(high_stat - low_bal, high_bal - low_stat) == 212
    assert 2 * max(high_fin + 99 - low_bal, high_bal + 95 - low_fin) == 432
    assert max(high_fin - (-94 - 2), 6 - low_fin) == 114
    print(f"Perimeter coefficient {chain:.6f} < 94. Comparison bounds 212, 432, 114.")


def grid_functions():
    # Exhaust the anchored integer Lipschitz fields on a 4 by 3 vertex grid.
    # Group extensions by two boundary values, keeping the other boundary
    # values zero. The two interior sites have coupled constraints.
    fields = {}
    for p, q in product((-1, 0, 1), repeat=2):
        if abs(p - q) > 1:
            continue
        for x, y in product((-1, 0, 1), repeat=2):
            if max(abs(x - y), abs(p - x), abs(q - y)) <= 1:
                fields.setdefault((p, q), []).append((p, q, x, y))
    return fields


def check_trace():
    fields = grid_functions()
    signed = list(product(range(-2, 3), repeat=4))
    vals = {d: {t: max(sum(a*b for a, b in zip(d, f)) for f in fs)
                for t, fs in fields.items()} for d in signed}
    n = 0
    for d, z in vals.items():
        for i in range(len(d)):
            e = d[:i] + (d[i] + 1,) + d[i+1:]
            if e not in vals:
                continue
            delta = {t: vals[e][t] - z[t] for t in fields}
            for t, u in product(fields, repeat=2):
                h = max(abs(a - b) for a, b in zip(t, u))
                assert abs(delta[t] - delta[u]) <= h
                if all(a <= b for a, b in zip(t, u)):
                    assert delta[t] <= delta[u]
                n += 1
    for t in fields:
        assert sum(z[t] - z[0, 0] for z in vals.values()) <= 0
    # Two independent symmetric samples conditioned on their pooled atoms.
    # Single label changes move the atom in opposite directions.
    pooled = [(i, s) for i in range(4) for s in (-1, 1)]
    split = {}
    for mask in range(1 << len(pooled)):
        d, e = [0]*4, [0]*4
        for j, (i, s) in enumerate(pooled):
            target = d if mask & (1 << j) else e
            target[i] += s
        split[mask] = {t: vals[tuple(d)][t] - vals[tuple(e)][t] for t in fields}
    for t in fields:
        assert sum(w[t] for w in split.values()) == 0
    changes = 0
    for mask, w in split.items():
        for i in range(len(pooled)):
            wp = split[mask ^ (1 << i)]
            for t, u in product(fields, repeat=2):
                h = max(abs(a - b) for a, b in zip(t, u))
                assert abs(w[t]-w[u]-wp[t]+wp[u]) <= 2*h
                changes += 1
    print(f"Ordered trace and perturbation tests {n}. Pooled-label changes {changes}.")


def check_cone():
    # With d horizontal and g the Manhattan norm, the two transverse
    # extremal slopes are +1 and -1. Enumerate profiles and ordered pairs.
    calibrated = 0
    for slopes in product((-1, 0, 1), repeat=5):
        h = [0]
        for s in slopes:
            h.append(h[-1]+s)
        for r, b, x in product(range(6), range(6), range(-3, 4)):
            if r == b or x + h[r] - h[b] != abs(x) + abs(r-b):
                continue
            assert x >= 0
            assert all(s == (1 if r > b else -1) for s in slopes[min(r,b):max(r,b)])
            calibrated += 1
    # Every collection of blue-to-red displacements in the positive orthant
    # has the affine certificate against every finite permutation.
    pairs = [((i, j), (i-x, j-y)) for i, j in product(range(2), repeat=2)
             for x, y in product((1, 2), repeat=2)]
    checks = 0
    for group in combinations_with_replacement(pairs, 3):
        reds, blues = zip(*group)
        def cost(order):
            return sum(abs(a-c)+abs(b-d) for (a,b), (c,d) in zip(reds, order))
        assert cost(blues) == min(map(cost, permutations(blues)))
        checks += 1
    print(f"Extreme secants {calibrated}. Common-face assignments {checks}.")


if __name__ == "__main__":
    check_bounds()
    check_trace()
    check_cone()
