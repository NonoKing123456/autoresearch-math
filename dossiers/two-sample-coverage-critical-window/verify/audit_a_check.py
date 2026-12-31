"""Cold audit. Exact disk void exponents and two ways to sample boundary cells."""

import math
from random import Random

import numpy as np


C = 1 / math.sqrt(math.pi)


def void_exponents(log_n, depth, probes, panels):
    """Conditional on the base disk being empty, find the void cost of a union.

    All lengths are in q-scaled coordinates. Along a ray each probe disk
    contains the origin, so only its far endpoint is needed. Integrate the
    added annulus inside the actual area-one disk, then compare with (1).
    """
    level = -0.75
    base = math.sqrt(log_n * (log_n + math.log(log_n) + level) / math.pi)
    theta = (np.arange(panels) + 0.5) * (2 * math.pi / panels)
    cs, sn = np.cos(theta), np.sin(theta)
    excess = np.zeros_like(theta)
    support = np.zeros_like(theta)
    for x, y, delta in probes:
        assert math.hypot(x, y) < base
        axial = x * cs + y * sn
        transverse = y * cs - x * sn
        change = delta * log_n / math.pi - transverse**2
        reach = axial + change / (np.sqrt(base**2 + change) + base)
        excess = np.maximum(excess, reach)
        support = np.maximum(support, axial + C * delta / 2)

    domain_radius = C * math.sqrt(log_n) * math.exp(log_n / 2)
    if depth is not None:
        for x, y, _ in probes:
            height = depth + y
            assert 0 <= height and x*x + height*height <= 2*domain_radius*height
        relative = depth / domain_radius
        projection = (1 - relative) * sn
        root = np.sqrt(projection**2 + relative * (2 - relative))
        end = domain_radius * (root + projection)
        below = projection < 0
        end[below] = depth * (2 - relative) / (root[below] - projection[below])
        excess = np.minimum(excess, np.maximum(0, end - base))
        support[sn < 0] = 0
    else:
        assert base + excess.max() < domain_radius
    # Intensity n/q^2 = 1/log(n). The limiting half-plane void probability
    # is the exponential of minus the angular integral of the support.
    finite = 2 * math.pi * np.mean(excess * (base + excess / 2)) / log_n
    limiting = 2 * math.pi * C * np.mean(support)
    return float(finite), float(limiting)


def check_void_costs():
    for depth in (None, 0.0, 0.13, 2.4):
        y = -1.6 if depth is None else 0.01 - 0.9 * depth
        sets = (
            [(0, 0, 0)], [(0, 0, 2.3)],
            [(-1.7, y, 0), (0.9, 0.7, 1.4), (0, 2.2, 0.4)],
        )
        errors = []
        for log_n in (16, 64, 256, 1024):
            gaps = []
            for probes in sets:
                fine = void_exponents(log_n, depth, probes, 65536)
                coarse = void_exponents(log_n, depth, probes, 32768)
                assert max(abs(a - b) for a, b in zip(fine, coarse)) < 0.0003
                gaps.append(abs(fine[0] - fine[1]))
            errors.append(max(gaps))
        assert errors[-1] < 0.03 and errors[-1] < errors[0] / 8, errors
        print(f"depth={depth}, max conditional log-void errors: "
              f"{[round(e, 6) for e in errors]}")


def base_interval(lines, depth, shift):
    """A shifted set survives exactly when it intersects its horizontal base."""
    left, right = -math.inf, math.inf
    for cs, sn, offset in lines:
        x = (offset + depth * sn - shift) / cs
        if cs > 0:
            right = min(right, x)
        else:
            left = max(left, x)
    return left, right


def area_above_base(lines, depth, left, right):
    # Above this interval the roof is the lower envelope of affine functions.
    # A descending list of slopes gives the roof pieces from left to right.
    envelope = []
    slopes = sorted(((-cs/sn, offset/sn + depth) for cs, sn, offset in lines),
                    reverse=True)
    for slope, intercept in slopes:
        start = -math.inf
        while envelope:
            old_slope, old_intercept, old_start = envelope[-1]
            start = (intercept - old_intercept) / (old_slope - slope)
            if start > old_start:
                break
            envelope.pop()
        envelope.append((slope, intercept, start if envelope else -math.inf))

    total = 0.0
    stop = right
    for slope, intercept, start in reversed(envelope):
        lo = max(start, left)
        if lo < stop:
            total += (stop - lo) * (intercept + slope * ((lo + stop)/2))
            stop = lo
    assert total > 0 and stop == left
    return total


def boundary_cell(rng, endpoint, shifts):
    depth = 0.0 if endpoint else rng.expovariate(2 * C)
    lines = []
    if endpoint:
        # A right base endpoint is cut by a positive-horizontal normal. For
        # intersection coordinate x its offset has Jacobian dv = cos(theta) dx.
        # Poisson insertion therefore pins one line with density cos(theta).
        sn = rng.random()
        lines.append((math.sqrt(1 - sn*sn), sn, 0.0))
    offset = rng.expovariate(C * math.pi)
    cutoff = 6.0
    while True:
        while offset < cutoff:
            theta = math.pi * rng.random()
            lines.append((math.cos(theta), math.sin(theta), offset))
            offset += rng.expovariate(C * math.pi)
        left, right = base_interval(lines, depth, 0.0)
        if math.isfinite(left) and math.isfinite(right):
            # y <= (v - cos(theta) x) / sin(theta) for every generating line.
            roof = min(max(v - cs*left, v - cs*right)/sn for cs, sn, v in lines)
            radius = math.hypot(max(-left, right), max(depth, roof))
            if radius + max(shifts) < cutoff:
                break
        cutoff *= 2
    area = area_above_base(lines, depth, left, right)
    extinct = []
    for shift in shifts:
        left, right = base_interval(lines, depth, shift)
        extinct.append(left > right)
    assert not extinct[0] and extinct == sorted(extinct)
    return area, extinct


def check_boundary_laws():
    """Compare (3) to endpoint sampling without an inverse-area weight.

    Horizontal re-rooting as in (6) transfers an area-weighted observation
    to the base, dividing by its length W. Rooting at its right endpoint by
    Poisson insertion cancels 1/W: the allowed original anchors fill that
    base interval. Endpoints have intensity c. Thus b_lambda equals c times
    the endpoint mean of (1-exp(-lambda S)) times the extinction indicator.
    In particular (22) predicts endpoint extinction probability 1-exp(-delta/2).
    """
    count = 18000
    deltas = (0, 0.6, 2.4)
    shifts = [C * d / 2 for d in deltas]
    rates = (0.4, 1.8)
    models = []
    for endpoint in (False, True):
        rng = Random(73122 + int(endpoint))
        draws = [boundary_cell(rng, endpoint, shifts) for _ in range(count)]
        area = np.array([s for s, _ in draws])
        extinct = np.array([flags for _, flags in draws])
        means = []
        for rate in rates:
            weight = -np.expm1(-rate * area) * (C if endpoint else 1/(2*C*area))
            means.append(np.mean(weight[:, None] * extinct, axis=0))
        models.append(means)

    # Two independent bounded means for each coefficient, plus two endpoint
    # extinction frequencies. Six nontrivial comparisons, family risk 1e-5.
    factor = math.sqrt(math.log(12 / 1e-5) / (2 * count))
    for rate, vacancy, endpoint_mean in zip(rates, *models):
        bound = factor * math.hypot(rate / (2*C), C)
        assert np.all(np.abs(vacancy - endpoint_mean) < bound)
        print(f"lambda={rate}, depth and endpoint b estimates: "
              f"{vacancy.round(5)}, {endpoint_mean.round(5)}, tolerance {bound:.5f}")
    expected = -np.expm1(-np.array(deltas)/2)
    observed = extinct.mean(axis=0)
    assert np.all(np.abs(expected - observed) < factor)
    print(f"endpoint extinction: {observed.round(5)}, expected {expected.round(5)}, "
          f"tolerance {factor:.5f}")


if __name__ == "__main__":
    check_void_costs()
    check_boundary_laws()
