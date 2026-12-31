"""Independent numerical audit of PROOF_NOTE.md using the standard library.

Recover the Jacobian by rotating equal-length edges in Cartesian coordinates.
Test the boundary of the sparse lifting on inputs outside the undilated hull.
"""

import cmath
import itertools
import math
import random
from collections import Counter
from decimal import Decimal, localcontext


def dot(u, v):
    return (u.conjugate() * v).real


def solve(rows, rhs):
    """Gaussian elimination with partial pivoting and a complex right side."""
    n = len(rows)
    matrix = [row + [value] for row, value in zip(rows, rhs)]
    for k in range(n):
        pivot = max(range(k, n), key=lambda i: abs(matrix[i][k]))
        matrix[k], matrix[pivot] = matrix[pivot], matrix[k]
        lead = matrix[k]
        assert abs(lead[k]) > 1e-14
        for i in range(k + 1, n):
            row = matrix[i]
            factor = row[k] / lead[k]
            for j in range(k + 1, n + 1):
                row[j] -= factor * lead[j]
    x = [0j] * n
    for i in reversed(range(n)):
        row = matrix[i]
        x[i] = (row[n] - sum(row[j] * x[j] for j in range(i + 1, n))) / row[i]
    for row, value in zip(rows, rhs):
        assert abs(sum(c * z for c, z in zip(row, x)) - value) < 1e-12
    return x


def cartesian_columns(signs, roots, f0):
    """Use one dilation and n-1 rotations, omitting global rotation."""
    n = len(signs)
    inputs, outputs = [[1.0] * n], [-f0]
    for p in range(1, n):
        d_edge = 1j * (roots[p + 1] - roots[p])
        d_vertex = [(float(j > p) - 0.5) * d_edge for j in range(n)]
        inputs.append([-dot(z, dz) for z, dz in zip(roots, d_vertex)])
        outputs.append(signs[p] * d_edge - 1j * d_vertex[0].imag * f0)
    return solve(inputs, outputs)


def supporting_edges(cols):
    """Walk the hull counterclockwise by finding successive supporting lines."""
    start = min(range(len(cols)), key=lambda j: (cols[j].real, cols[j].imag))
    i = start
    for _ in cols:
        j = (i + 1) % len(cols)
        for k, point in enumerate(cols):
            u, v = cols[j] - cols[i], point - cols[i]
            turn = (u.conjugate() * v).imag
            if turn < 0 or (turn == 0 and abs(v) > abs(u)):
                j = k
        edge = cols[j] - cols[i]
        outward = -1j * edge / abs(edge)
        offset = dot(outward, cols[i])
        assert max(dot(outward, z) for z in cols) <= offset + 1e-12
        yield i, j, outward, offset
        i = j
        if i == start:
            return
    raise AssertionError("hull did not close")


def regular_chord(n):
    """Evaluate 2 sin(pi/(2n)) independently of the chord solver."""
    pi = Decimal("3.1415926535897932384626433832795028841971693993751058209749445923")
    x = pi / (2 * n)
    term = total = x
    for k in itertools.count(1):
        term *= -x*x / ((2*k) * (2*k + 1))
        total += term
        if abs(term) < Decimal("1e-60"):
            return 2 * total


def chord_walk(signs, dents, a):
    """Use Decimal pairs for unit rotations to avoid subtractive loss."""
    n = len(signs)
    radii = [Decimal(1) - dents.get(j, 0) for j in range(n)]
    pairs = [tuple(sorted((r, s))) for r, s in zip(radii, radii[1:] + radii[:1])]
    counts = Counter(pairs)

    # Newton's method on sin(sum alpha) near pi. The cosine law gives
    # d alpha / dh = h/(rs sin alpha). Check the branch and endpoint.
    h = a
    for _ in range(10):
        steps = {}
        derivative = Decimal(0)
        for (r, s), count in counts.items():
            c = (r*r + s*s - h*h) / (2*r*s)
            b = (1 - c*c).sqrt()
            steps[r, s] = c, b
            derivative += count * h / (r*s*b)
            assert 0 < float(c) < 1 and 0 < math.atan2(b, c) < 2 * math.pi / n
        x, y = Decimal(1), Decimal(0)
        for pair in pairs:
            c, b = steps[pair]
            x, y = c*x - b*y, b*x + c*y
        assert x < 0
        if abs(y) < Decimal("1e-48"):
            break
        h -= y / (x * derivative)
    else:
        raise AssertionError("chord solver did not converge")

    x, y = Decimal(1), Decimal(0)
    zx, zy = radii[0], Decimal(0)
    fx = fy = Decimal(0)
    for j, pair in enumerate(pairs):
        c, b = steps[pair]
        x, y = c*x - b*y, b*x + c*y
        radius = radii[(j + 1) % n]
        ex, ey = radius*x, radius*y
        fx += signs[j] * (ex - zx)
        fy += signs[j] * (ey - zy)
        zx, zy = ex, ey
    assert (zx + radii[0])**2 + zy**2 < Decimal("1e-84")
    return complex(fx, fy), n * (a - h)


def test_lift(signs):
    n = len(signs)
    a = regular_chord(n)
    f0, loss = chord_walk(signs, {}, a)
    assert abs(loss) < Decimal("1e-42") and 0 < abs(f0) <= 0.25
    roots = [cmath.rect(1, j * math.pi / n) for j in range(n + 1)]
    cols = cartesian_columns(signs, roots, f0)
    hull = list(supporting_edges(cols))
    assert len(hull) >= 3 and min(offset for _, _, _, offset in hull) >= 1 / (2*n)
    target = -f0
    gauge = max(dot(normal, target) / offset for _, _, normal, offset in hull)

    # Move the target just beyond tK. Radial projection gives a witness
    # to its distance from tK, independent of the nonlinear calculation.
    t = gauge * (1 - n * gauge**2 / (4 * abs(f0)))
    mass = t + 10 * n*n * t*t
    assert 0 < t < gauge < mass <= 2*t
    assert abs(f0) * (1 - t/gauge) < n*t*t
    assert any(dot(normal, target) > t * offset for _, _, normal, offset in hull)

    values = []
    min_projection = math.inf
    for i, j, outward, offset in hull:
        assert dot(outward, f0) + mass * offset > 0
        for frac in (0, 0.25, 0.5, 0.75):
            share = Decimal(mass) * Decimal(frac)
            dents = {i: Decimal(mass) - share, j: share}
            actual, loss = chord_walk(signs, dents, a)
            linear = f0 + mass * ((1-frac) * cols[i] + frac * cols[j])
            assert abs(actual - linear) < n * mass**2
            assert abs(loss - a * Decimal(mass)) < n * Decimal(mass)**2
            # A positive outward projection keeps the straight homotopy
            # between the sampled linear and nonlinear images off zero.
            projection = dot(outward, actual)
            assert projection > 0
            min_projection = min(min_projection, projection)
            values.append(actual)
    turn = math.fsum(cmath.phase(y / x) for x, y in zip(values, values[1:] + values[:1]))
    assert abs(turn / (2*math.pi) - 1) < 1e-10
    print(f"n={n}  boundary samples={len(values)}  winding=1"
          f"  min outward projection={min_projection:.4g}")


def test_zero_mass():
    for n in (9, 12, 18):
        signs = [(-1)**(j//(n//3)) for j in range(n)]
        closure, loss = chord_walk(signs, {}, regular_chord(n))
        assert abs(closure) < 1e-42 and abs(loss) < Decimal("1e-42")
        roots = [cmath.rect(1, j * math.pi / n) for j in range(n + 1)]
        edges = [s * (v - u) for s, u, v in zip(signs, roots, roots[1:])]
        ordered = sorted(edges, key=cmath.phase)
        points = list(itertools.accumulate(ordered, initial=0j))[:-1]
        distances = [abs(u - v) for u, v in itertools.combinations(points, 2)]
        assert abs(max(distances) - 1) < 1e-13
        assert sum(abs(d - 1) < 1e-13 for d in distances) == n
    print("Zero-mass closures and all diameter pairs verified for n=9,12,18.")


def measure_polygon(edges):
    """Measure a primal polygon from its vertices, ignoring radial coordinates."""
    ordered = sorted(edges, key=cmath.phase)
    points = list(itertools.accumulate(ordered, initial=0j))
    endpoint = points.pop()
    assert abs(endpoint) < 2e-13
    for j, edge in enumerate(ordered):
        for k, point in enumerate(points):
            if k not in (j, (j+1) % len(points)):
                assert (edge.conjugate() * (point-points[j])).imag > 0
    distances = sorted(abs(x-y) for x, y in itertools.combinations(points, 2))
    return distances


def primal_competitor(signs, roots, f0, rng):
    """Perturb directions, then close two equal sides by intersecting circles."""
    n = len(signs)
    chord = abs(roots[1]-1)
    edges = [s * (v-u) * cmath.exp(1j * rng.uniform(-1, 1) * abs(f0))
             for s, u, v in zip(signs, roots, roots[1:])]
    j = rng.randrange(n)
    k = (j+n//2) % n
    target = -sum(e for i, e in enumerate(edges) if i not in (j, k))
    mid = target/2
    offset = 1j * target / abs(target) * math.sqrt(chord**2 - abs(mid)**2)
    if abs(mid-offset-edges[j]) < abs(mid+offset-edges[j]):
        offset = -offset
    edges[j], edges[k] = mid+offset, mid-offset
    distances = measure_polygon(edges)
    diameter = distances[-1]
    assert distances[-3] < diameter - 5e-14
    assert max(abs(abs(e)-chord) for e in edges) < 1e-14
    # Build P-P by centering the *unsigned* half walk independently of
    # the all-pairs diameter computation. Its vertices give the mass in (1).
    half = [s*e for s, e in zip(signs, edges)]
    start = -sum(half)/2
    radii = [abs(z) for z in itertools.accumulate(half, initial=start)][:-1]
    assert abs(max(radii)-diameter) < 1e-13
    mass = math.fsum(1-r/diameter for r in radii)
    deficit = n*chord*(1-1/diameter)
    assert 0 < mass <= 2*n*deficit
    assert abs(deficit-chord*mass) <= n*mass**2 + 5e-14
    return deficit


def symmetric_repair(signs, roots, f0):
    """Parameterize by the angle between consecutive undented vertices."""
    n = len(signs)
    theta = math.pi/n

    def evaluate(support, tau):
        # A regular-radius chord subtends alpha = theta-tau. The two
        # edges at each dent subtend beta, fixed by the half-turn sum.
        # The cosine law gives d^2 - 2B*d + c = 0 for the radial dent.
        gap = tau*n/(2*len(support))
        alpha = theta-tau
        beta = alpha+gap
        B = 2*math.sin(beta/2)**2
        c = 4*math.sin((alpha+beta)/2)*math.sin(gap/2)
        dent = c/(B+math.sqrt(B*B-c))
        angle_offset = 0.0
        changes = []
        for i, root in enumerate(roots):
            d = dent if i % n in support else 0.0
            change = complex(-2*math.sin(angle_offset/2)**2, math.sin(angle_offset))
            changes.append(root*((1-d)*change-d))
            if i < n:
                touches = i in support or (i+1) % n in support
                angle_offset += gap-tau if touches else -tau
        residual = f0+sum(s*(v-u) for s, u, v in zip(signs, changes, changes[1:]))
        return residual, dent, [z+dz for z, dz in zip(roots, changes)]

    axis = f0/abs(f0)
    # Reflection keeps closure on this axis for the chosen signs. Find a
    # pair of supports (or one fixed support) that reverses its projection.
    for j in range(n//2+1):
        support = {j, (-j) % n}
        hi = 4*abs(f0)*(2*len(support)/n)*math.tan(theta/2)
        value, _, _ = evaluate(support, hi)
        if dot(axis, value) < 0:
            break
    else:
        raise AssertionError("no symmetric support bracketed closure")
    lo = 0.0
    for _ in range(60):
        mid = (lo+hi)/2
        value, dent, z = evaluate(support, mid)
        if dot(axis, value) > 0:
            lo = mid
        else:
            hi = mid
    h = 2*math.sin((theta-mid)/2)
    loss = 4*n*math.cos(theta/2-mid/4)*math.sin(mid/4)
    assert abs(value) < 1e-18 and loss > 0
    assert abs(z[-1]+z[0]) < 3e-14 and dent > 1e-12
    edges = [s*(v-u) for s, u, v in zip(signs, z, z[1:])]
    assert max(abs(abs(e)-h) for e in edges) < 1e-14
    distances = measure_polygon(edges)
    assert abs(distances[-1]-1) < 4e-14
    assert sum(abs(v-1) < 4e-14 for v in distances) == n-len(support)
    return float(loss)


def test_primal_replacement(n):
    rng = random.Random(1837+n)
    signs = [(-1)**j.bit_count() for j in range(n)]
    roots = [cmath.rect(1, j*math.pi/n) for j in range(n)] + [-1+0j]
    f0 = (roots[1]-1)*math.prod(1-roots[1 << r] for r in range(n.bit_length()-1))
    replacement = symmetric_repair(signs, roots, f0)
    losses = [primal_competitor(signs, roots, f0, rng) for _ in range(16)]
    assert all(replacement <= loss + n**3 * loss**2 for loss in losses)
    print(f"n={n}: 16 directly closed inputs, smallest deficit={min(losses):.6g}, "
          f"sparse replacement deficit={replacement:.6g}")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 60
        test_zero_mass()
        for size in (64, 128, 256):
            test_lift([(-1)**j.bit_count() for j in range(size)])
        blocks = (1, 1, -1)
        test_lift([blocks[j//32] * (-1)**(j%32).bit_count() for j in range(96)])
        for size in (64, 128, 256):
            test_primal_replacement(size)
