"""Reproducible sanity checks for PROOF_NOTE.md, using only the standard library.

The checks are independent of the proof. Draw successive offsets of the
Poisson lines. Stop only when no later line can affect even the shifted
polygon. If the starting box may have clipped the answer, enlarge it and
replay the same lines.
"""

from math import cos, exp, expm1, hypot, pi, sin, sqrt
from random import Random
from statistics import fmean, stdev

C = 1 / sqrt(pi)
DELTAS = (0.0, 0.5, 1.0, 2.0)
SHIFTS = tuple(C * delta / 2 for delta in DELTAS)


def clip(poly, a, b, v):
    """Clip an oriented convex polygon to a*x+b*y <= v."""
    if not poly:
        return []
    out = []
    x, y = poly[-1]
    d = a * x + b * y - v
    for X, Y in poly:
        D = a * X + b * Y - v
        if (d > 0) != (D > 0):
            t = d / (d - D)
            out.append((x + t * (X - x), y + t * (Y - y)))
        if D <= 0:
            out.append((X, Y))
        x, y, d = X, Y, D
    return out


def area(poly):
    return abs(sum(x * Y - X * y for (x, y), (X, Y)
                   in zip(poly, poly[1:] + poly[:1]))) / 2


def sample(rng, boundary):
    h = rng.expovariate(2 * C) if boundary else None
    angle_range = pi if boundary else 2 * pi
    lines = []
    offset = 0.0
    box = 8.0
    while True:
        initial = [(-box, -box), (box, -box), (box, box), (-box, box)]
        if boundary:
            initial = clip(initial, 0, -1, h)
        poly = initial
        for line in lines:
            poly = clip(poly, *line)
        while offset < max(hypot(x, y) for x, y in poly) + SHIFTS[-1]:
            offset += rng.expovariate(C * angle_range)
            theta = rng.random() * angle_range
            line = (cos(theta), sin(theta), offset)
            lines.append(line)
            poly = clip(poly, *line)
        if all(max(abs(x), abs(y)) < box for x, y in poly):
            break
        box *= 2
    areas = [area(poly)]
    for shift in SHIFTS[1:]:
        shrunk = poly
        for a, b, v in lines:
            shrunk = clip(shrunk, a, b, v - shift)
            if not shrunk:
                break
        areas.append(area(shrunk))
    assert areas[0] > 0
    assert all(0 <= y <= x + 1e-10 for x, y in zip(areas, areas[1:]))
    return areas


def check(boundary, seed, count=20000):
    rng = Random(seed)
    samples = [sample(rng, boundary) for _ in range(count)]
    print("boundary" if boundary else "interior")
    # Sampling h with density 2c exp(-2ch) changes the weight by 1/(2c).
    weight = 1 / (2 * C) if boundary else 1.0
    inv = [weight / row[0] for row in samples]
    target = C if boundary else 1.0
    print(f"  inverse area {fmean(inv):.5f}, target {target:.5f}, "
          f"sample sd/sqrt(n) {stdev(inv) / sqrt(count):.5f}")
    # Inverse areas can have heavy tails. The bounded ratios below
    # give a more stable test. See equation (21) in the note.
    coeff = []
    for i, delta in enumerate(DELTAS):
        ratio = fmean(row[i] / row[0] for row in samples)
        predicted = exp(-delta / 2 if boundary else -delta)
        value = weight * fmean(-expm1(-row[0]) / row[0] if row[i] == 0 else 0
                               for row in samples)
        print(f"  delta={delta:.1f}  mean ratio {ratio:.5f}, "
              f"target {predicted:.5f}, lambda=1 coefficient {value:.5f}")
        assert abs(ratio - predicted) < 0.025
        coeff.append(value)
    assert coeff[0] == 0 < coeff[1] <= coeff[2] <= coeff[3]


if __name__ == "__main__":
    check(False, 381)
    check(True, 382)
