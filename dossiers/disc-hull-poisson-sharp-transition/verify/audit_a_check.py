"""Independent deterministic-seed stress test of the two implications in Lemma 2."""

import cmath
import math
import random


def dot(a, b):
    return (a.conjugate() * b).real


def cell_edges(marks, lam):
    """Clip each supporting line against all the other half-planes."""
    for i, (normal, depth) in enumerate(marks):
        base = (lam + depth) * normal
        tangent = 1j * normal
        low, high = -math.inf, math.inf
        for j, (other, h) in enumerate(marks):
            if j == i:
                continue
            slope = dot(other, tangent)
            slack = lam + h - dot(other, base)
            if slope > 0:
                high = min(high, slack / slope)
            elif slope < 0:
                low = max(low, slack / slope)
            elif slack < 0:
                break
        else:
            if low < high:
                assert math.isfinite(low) and math.isfinite(high)
                yield base + low * tangent, base + high * tangent


def local_radius(edges, lam):
    """Maximize q for direction (1,0) directly on polygon edges.

    The angular condition is |z| + x >= 2 lambda. It persists along
    each ray outwards. For lambda > 0 its boundary is the parabola
    y^2 + 4 lambda (x-lambda) = 0. On each eligible portion of an
    edge the convex norm takes its maximum at an endpoint.
    """
    vertices = [p for edge in edges for p in edge]
    if lam == 0:
        return max(map(abs, vertices))
    candidates = [p for p in vertices if abs(p) + p.real >= 2 * lam]
    for start, end in edges:
        step = end - start
        a = step.imag**2
        b = 2 * start.imag * step.imag + 4 * lam * step.real
        c = start.imag**2 + 4 * lam * (start.real - lam)
        if a == 0:
            roots = [-c / b] if b else []
        else:
            discriminant = b * b - 4 * a * c
            if discriminant < 0:
                continue
            t = -(b + math.copysign(math.sqrt(discriminant), b)) / 2
            roots = [t / a, c / t] if t else [0.0]
        candidates.extend(start + s * step for s in roots if 0 <= s <= 1)
    return max(map(abs, candidates)) - lam


def touching_disc_exists(points, x, r):
    """Intersect the allowed angular arcs for a center x + r exp(i phi).

    Relative to the first arc's midpoint its whole interval is within
    (-pi/2, pi/2). Each other arc has half-width below pi/2 as well,
    so only its nearest 2*pi translate can intersect the first.
    """
    origin = cmath.phase(points[0] - x)
    low, high = -math.pi, math.pi
    for point in points:
        offset = point - x
        assert 0 < abs(offset) < 2 * r
        angle = math.remainder(cmath.phase(offset) - origin, math.tau)
        width = math.acos(abs(offset) / (2 * r))
        low, high = max(low, angle - width), min(high, angle + width)
        if low >= high:
            return False
    return True


def check_cell(rng, n, lam, trial):
    k = (1 + lam)**(1 / 3)
    r = n / (n - lam)
    count = 40
    phase = rng.random() * math.tau
    scale = min(1.4 * k, 0.005 * n)
    marks = []
    for j in range(count):
        theta = phase + (j + rng.uniform(-0.2, 0.2)) * math.tau / count
        h = scale * rng.uniform(0.1, 1)
        if trial % 4 == 0 and j < 2:
            h *= 1e-3
        marks.append((cmath.exp(1j * theta), h))
    # One deep point represents all remaining marks. Its constraints are
    # redundant on G, and repeating them leaves either geometry unchanged.
    marks.append((1j, 0.9 * n))
    edges = list(cell_edges(marks, lam))
    assert max(abs(p) for edge in edges for p in edge) < lam + n / 100
    m = max(p.real for edge in edges for p in edge) - lam
    q = local_radius(edges, lam)
    assert q + 1e-10 >= m > 0
    second = sorted(h for _, h in marks)[1]
    rho = lam if lam >= 1 else lam + second / 2
    delta = 5 * q**2 / n
    bound = delta * (1 + (lam + q) / rho)
    points = [(1 - h / n) * normal for normal, h in marks]
    probes = [0, n, m + 1.001 * delta, m - 1.001 * bound]
    probes.extend(m + s * delta for s in (-1.5, -0.02, -0.001, 0.001, 0.02, 1.5))
    outside = inside = mismatches = 0
    for h in probes:
        if not 0 <= h <= n:
            continue
        disc = touching_disc_exists(points, 1 - h / n, r)
        differs = disc != (h < m)
        if h < m - bound or h > m + delta:
            assert not differs, (n, lam, h, m, q, bound, delta)
            outside += 1
        else:
            inside += 1
            mismatches += differs
    return outside, inside, mismatches


def main():
    rng = random.Random(2829939)
    totals = [0, 0, 0]
    cells = 0
    for n in (100, 1000, 16000, 200000):
        for lam in (0, 1e-8, 0.999999, 1, 1.000001, math.sqrt(n), n / 2):
            for trial in range(24):
                counts = check_cell(rng, n, lam, trial)
                totals = [a + b for a, b in zip(totals, counts)]
                cells += 1
    outside, inside, mismatches = totals
    assert mismatches > 0
    print(f"{cells} cells: {outside} outside-band probes agreed; "
          f"{mismatches} of {inside} inside-band probes disagreed.")


if __name__ == "__main__":
    main()
