"""Cold audit. Run with python -I -S -B verify/audit_a_check.py.

Reconstruct the two alternative covers from immutable interval endpoints.
Also minimize the exact squared radius on individual lattice pentagons
by enumerating stationary points and switches of the farthest vertex.
"""
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import isqrt, prod
from operator import le, lt
from random import Random
import os

N, W = 4096, 8192
EDGES = tuple((i, (i + 1) % 5) for i in range(5))
PAIRS = tuple(combinations(range(5), 2))


def signed_component(value, norm2):
    if not norm2:
        return 0
    size = isqrt((4 * W * value) ** 2 // (169 * norm2))
    return -size if value < 0 else size


@lru_cache(maxsize=256)
def axis_data(intervals):
    # Each record contains vertex coordinates and directed edge differences.
    ends = [tuple(dict.fromkeys(pair)) for pair in intervals]
    return tuple((p, tuple(p[j] - p[i] for i, j in EDGES)) for p in product(*ends))


def gap(a, b):
    return max(0, a[0] - b[1], b[0] - a[1])


def choose_trial(x, y, i, j):
    dx, dy = x[j] - x[i], y[j] - y[i]
    m = 128
    for step in (64, 32, 16, 8, 4, 2, 1):
        a, b = 256*x[i] + m*dx, 256*y[i] + m*dy
        peak = -1
        for vx, vy in zip(x, y):
            rx, ry = a - 256*vx, b - 256*vy
            dist = rx*rx + ry*ry
            if dist > peak:
                peak, slope = dist, rx*dx + ry*dy
        m += -step if slope > 0 else step
    if not 0 <= m <= 256:
        raise ArithmeticError("trial outside segment")
    return m * (W // 256)


def center_distances(x, y, i, j, t):
    a = W*x[i] + t*(x[j] - x[i])
    b = W*y[i] + t*(y[j] - y[i])
    return [(W*u - a)**2 + (W*v - b)**2 for u, v in zip(x, y)]


def squared_offsets(records, i, k, t):
    return [(W*(p[k] - p[i]) - t*edge[i])**2 for p, edge in records]


def small_radius(cx, cy, fx, fy, i, t, order, lower):
    for k in order:
        xx, yy = squared_offsets(cx, i, k, t), squared_offsets(cy, i, k, t)
        if max(xx) + max(yy) < lower**2:
            continue
        if any(a + b >= (s + v)**2
               for a, s in zip(xx, fx) for b, v in zip(yy, fy)):
            return False
    return True


def foot_on_line(cx, cy, x, y, i, j):
    nx, ny = y[j] - y[i], x[i] - x[j]
    k = max(range(5), key=lambda h: nx*x[h] + ny*y[h])
    if k in (i, j):
        return False
    edge2 = max(e[i]**2 for p, e in cx) + max(e[i]**2 for p, e in cy)
    for h in (i,) + tuple(v for v in range(5) if v not in (i, k)):
        horizontal = [(p[k] - p[h], e[i]) for p, e in cx]
        vertical = [(p[k] - p[h], e[i]) for p, e in cy]
        # The determinant is affine in each scalar coordinate separately.
        low = min(a*d - b*c for a, c in horizontal for b, d in vertical)
        if low <= 0:
            return False
        if h == i:
            height = low
        sep2 = max(a*a for a, _ in horizontal) + max(b*b for b, _ in vertical)
        if 2*height*low <= edge2*sep2:
            return False
    return True


def classify(xs, ys):
    for i, j in PAIRS:
        if gap(xs[i], xs[j])**2 + gap(ys[i], ys[j])**2 > N*N:
            return 1
    x, y = tuple(map(sum, xs)), tuple(map(sum, ys))  # twice the midpoint
    bx, by = [], []
    for i, j in EDGES:
        dx, dy = x[j] - x[i], y[j] - y[i]
        n2 = dx*dx + dy*dy
        u, v = signed_component(dx, n2), signed_component(dy, n2)
        if 169*(u*u + v*v) > 16*W*W:
            raise ArithmeticError("edge minorant exceeds allowed norm")
        bx.append(u)
        by.append(v)
    cx, cy = axis_data(xs), axis_data(ys)
    fx = [sum(a*b for a, b in zip(bx, e)) for p, e in cx]
    fy = [sum(a*b for a, b in zip(by, e)) for p, e in cy]
    lower = min(fx) + min(fy)
    if lower > N*W:
        return 2
    if lower > 0:
        twice_center = sum(bx[i]*(x[j]-x[i]) + by[i]*(y[j]-y[i]) for i, j in EDGES)
        for i, j in EDGES:
            t = choose_trial(x, y, i, j)
            dist = center_distances(x, y, i, j, t)
            if max(dist) < twice_center**2:
                order = sorted(range(5), key=dist.__getitem__, reverse=True)
                if small_radius(cx, cy, fx, fy, i, t, order, lower):
                    return 3
    return 4 if all(foot_on_line(cx, cy, x, y, i, j) for i, j in EDGES) else 0


def cover_part(task):
    d, root, start, stop = task
    free = [i for i in reversed(range(5)) if i not in (0, d)]
    pending = [(root, start)]
    deferred = []
    volume = splits = deepest = 0
    leaves = [0]*4
    while pending:
        box, depth = pending.pop()
        if depth == stop:
            deferred.append((d, box, depth, None))
            continue
        xs, ys = [(0, 0)]*5, [(0, 0)]*5
        xs[d] = (N, N)
        for h, i in enumerate(free):
            ys[i], xs[i] = box[2*h:2*h+2]
        code = classify(tuple(xs), tuple(ys))
        if code:
            deepest = max(deepest, depth)
            leaves[code-1] += 1
            volume += prod(b-a for a, b in box)
            continue
        h = depth % 6
        a, b = box[h]
        if b <= a or (b-a) % 2:
            raise ArithmeticError(("unresolved", d, box))
        mid = (a+b)//2
        splits += 1
        for child in ((mid, b), (a, mid)):
            pending.append((box[:h] + (child,) + box[h+1:], depth+1))
    # Check each partial tree, counting its deferred roots as temporary leaves.
    deferred_volume = sum(prod(b-a for a, b in box) for _, box, _, _ in deferred)
    if (volume + deferred_volume != prod(b-a for a, b in root)
            or sum(leaves) + len(deferred) != splits+1):
        raise ArithmeticError(("incomplete subtree", d, root))
    return volume, splits, deepest, leaves, deferred


def cover(d, pool):
    # Each immutable box lists the free variables in its subdivision order.
    free = [i for i in reversed(range(5)) if i not in (0, d)]
    root = tuple(interval for i in free for interval in
                 (((0, N) if i < d else (-N, 0)), (0, N)))
    volume, splits, deepest, leaves, tasks = cover_part((d, root, 0, 12))
    for size, count, depth, row, deferred in pool.map(cover_part, tasks, chunksize=4):
        if deferred:
            raise ArithmeticError("unfinished subtree")
        volume += size
        splits += count
        deepest = max(deepest, depth)
        leaves = [a+b for a, b in zip(leaves, row)]
    if volume != N**6 or sum(leaves) != splits+1:
        raise ArithmeticError(("incomplete cover", d))
    print(f"d={d} splits={splits} leaves={leaves} max_depth={deepest}", flush=True)


def direct_measures(points):
    """Compute delta squared, width squared and a lower bound for L exactly."""
    side_minima, widths, lengths = [], [], []
    for i, j in EDGES:
        ax, ay = points[i]
        dx, dy = points[j][0] - ax, points[j][1] - ay
        size = dx*dx + dy*dy
        offsets = [(ax-x, ay-y) for x, y in points]
        const = [x*x + y*y for x, y in offsets]
        if size == 0:
            side_minima.append(max(const))
            continue
        lengths.append(isqrt(size << 160))
        heights = [dy*x - dx*y for x, y in offsets]
        widths.append(Fraction((max(heights)-min(heights))**2, size))
        # On [0,1] the envelope equals size*t^2 + max_k(linear_k*t+const_k).
        linear = [2*(x*dx + y*dy) for x, y in offsets]
        times = {Fraction(0), Fraction(1)}
        times.update(Fraction(-v, 2*size) for v in linear)
        for a, b in PAIRS:
            if linear[a] != linear[b]:
                times.add(Fraction(const[b]-const[a], linear[a]-linear[b]))
        side_minima.append(min(
            size*t*t + max(c+v*t for c, v in zip(const, linear))
            for t in times if 0 <= t <= 1))
    return min(side_minima), min(widths), Fraction(sum(lengths), 1 << 80)


def direct_audit():
    # Reflection-symmetric nearly regular example with rational coordinates.
    base = [(1000000, 0), (309017, 951057), (-809017, 587785),
            (-809017, -587785), (309017, -951057)]
    cases = [
        [(0, 0), (4, 0), (4, 1), (2, 2), (0, 1)],
        [(0, 0), (1, 0), (2, 0), (2, 2), (0, 2)],
        [(0, 0), (0, 0), (6, 0), (3, 2), (0, 2)],
        [(0, 0), (1, 0), (10**12, 1), (10**12, 2), (0, 1)],
    ]
    for h, v in product((-200000, -1, 0, 1, 200000), repeat=2):
        cases.append([(x+h, y+v) if i == 0 else (x, y)
                      for i, (x, y) in enumerate(base)])
    # Closed-form checks on subdivided rectangles with tied farthest vertices.
    # For long sides a and short sides b, delta^2 = a^2/4+b^2 or
    # a^2+b^2/4, whichever is smaller (the side midpoints).
    for a, b in ((2, 2), (8, 3), (10**7, 1)):
        rect = [(0, 0), (1, 0), (a, 0), (a, b), (0, b)]
        delta2, width2, _ = direct_measures(rect)
        if delta2 != min(Fraction(a*a, 4)+b*b, Fraction(b*b, 4)+a*a) or width2 != min(a,b)**2:
            raise ArithmeticError(("rectangle oracle", a, b))
        cases.append(rect)
    narrow = below_cutoff = 0
    for p in cases:
        delta2, width2, lower = direct_measures(p)
        if width2 > delta2:
            raise ArithmeticError(("width", p))
        # Certify lower^2*(5+2*sqrt(5)) > 100*delta^2 without floating point.
        residual = 100*delta2 - 5*lower**2
        if residual >= 0 and residual**2 >= 20*lower**4:
            raise ArithmeticError(("sharp constant", p))
        if width2 < delta2:
            narrow += 1
            if 16*lower**2 <= 169*delta2:
                raise ArithmeticError(("restricted gap", p))
        # Each of the five directed square roots was rounded down by <2^-80.
        if 16*(lower+Fraction(5, 1 << 80))**2 < 169*delta2:
            below_cutoff += 1
            if width2 != delta2:
                raise ArithmeticError(("low-perimeter branch", p))
    if not narrow or not below_cutoff:
        raise ArithmeticError("did not exercise both regimes")
    print(f"direct cases={len(cases)} strict_width={narrow} below_cutoff={below_cutoff}", flush=True)


def turn(a, b, c):
    return (b[0]-a[0])*(c[1]-a[1]) - (b[1]-a[1])*(c[0]-a[0])


def hull_boundary(points):
    """Counterclockwise hull, retaining points on straight sides."""
    ordered = sorted(set(points))
    if len(ordered) < 3 or all(turn(ordered[0], ordered[-1], p) == 0 for p in ordered):
        return []

    def chain(vertices):
        result = []
        for p in vertices:
            while len(result) >= 2 and turn(result[-2], result[-1], p) < 0:
                result.pop()
            result.append(p)
        return result[:-1]

    return chain(ordered) + chain(reversed(ordered))


def cell_radius_squared(p):
    """Clip each side against all five closed farthest-point Voronoi cells."""
    minima = []
    for a, b in zip(p, p[1:] + p[:1]):
        dx, dy = b[0]-a[0], b[1]-a[1]
        norm = dx*dx + dy*dy
        if not norm:
            minima.append(max((a[0]-x)**2 + (a[1]-y)**2 for x, y in p))
            continue
        for kx, ky in p:
            lo, hi = Fraction(0), Fraction(1)
            for x, y in p:
                # Squared distance to k minus squared distance to (x,y)
                # is offset + slope*t. Keep the region where k is farthest.
                slope = 2*(dx*(x-kx) + dy*(y-ky))
                offset = (x-kx)*(2*a[0]-x-kx) + (y-ky)*(2*a[1]-y-ky)
                if slope > 0:
                    lo = max(lo, Fraction(-offset, slope))
                elif slope < 0:
                    hi = min(hi, Fraction(-offset, slope))
                elif offset < 0:
                    break
                if lo > hi:
                    break
            else:
                foot = Fraction((kx-a[0])*dx + (ky-a[1])*dy, norm)
                t = min(hi, max(lo, foot))
                minima.append((a[0]-kx+t*dx)**2 + (a[1]-ky+t*dy)**2)
    return min(minima)


def probe_polygon(p):
    delta2 = cell_radius_squared(p)
    # Width equals the centered inradius of the difference polygon. Compute
    # that polygon from the point cloud, independently of P's side normals.
    diff = hull_boundary([(x-u, y-v) for x, y in p for u, v in p])
    width2 = min(Fraction(turn(a, b, (0, 0))**2, (b[0]-a[0])**2 + (b[1]-a[1])**2)
                 for a, b in zip(diff, diff[1:] + diff[:1]))
    if width2 > delta2:
        raise ArithmeticError(("width exceeds radius", p))
    edges = list(zip(p, p[1:] + p[:1]))
    length2 = [(b[0]-a[0])**2 + (b[1]-a[1])**2 for a, b in edges]
    scale = 1 << 96
    lower = sum(isqrt(n*scale**2) for n in length2)
    upper = lower + len(edges)
    # 10*tan(pi/10) squared is 100-40*sqrt(5).
    gap = 100*delta2*scale**2 - lower**2
    if gap >= 0 and gap**2 >= 8000*(delta2*scale**2)**2:
        raise ArithmeticError(("sharp ratio", p))
    threshold = 169*delta2*scale**2
    if 16*lower**2 > threshold:
        return width2 < delta2, False
    if 16*upper**2 > threshold:
        raise ArithmeticError(("perimeter comparison inconclusive", p))
    if width2 != delta2:
        raise ArithmeticError(("restricted gap", p))
    # Test the strict witness at the geometric foot, using rational distances
    # directly. The inward side normal need not be constructed here.
    for (a, b), n in zip(edges, length2):
        dx, dy = b[0]-a[0], b[1]-a[1]
        for k in set(p):
            if not n or not turn(a, b, k):
                continue
            t = Fraction((k[0]-a[0])*dx + (k[1]-a[1])*dy, n)
            qx, qy = a[0]+t*dx, a[1]+t*dy
            rk = (qx-k[0])**2 + (qy-k[1])**2
            if all((qx-x)**2 + (qy-y)**2 < rk for x, y in p if (x, y) != k) and p.count(k) == 1:
                break
        else:
            raise ArithmeticError(("missing strict foot witness", p, a, b))
    return False, True


def adversarial_audit():
    cases = narrow = redundant = 0
    for five in combinations(product(range(4), repeat=2), 5):
        p = hull_boundary(five)
        if len(p) == 5:
            is_narrow, _ = probe_polygon(p)
            cases += 1
            narrow += is_narrow
            redundant += any(turn(p[i-2], p[i-1], p[i]) == 0 for i in range(5))
    if not (0 < redundant < cases and 0 < narrow < cases):
        raise ArithmeticError("lattice sweep missed a regime")

    # Sweep across the cutoff in a one-parameter family. Bisection only
    # needs opposite labels at its endpoints, with no monotonicity premise.
    base = [(1000000, 0), (309017, 951057), (-809017, 587785),
            (-809017, -587785), (309017, -951057)]
    unit = 10**12

    def stretched(factor):
        return [(factor*x, unit*y) for x, y in base]

    lo, hi = unit, 2*unit
    if not probe_polygon(stretched(lo))[1] or probe_polygon(stretched(hi))[1]:
        raise ArithmeticError("cutoff not bracketed")
    while hi-lo > 1:
        mid = (lo+hi)//2
        if probe_polygon(stretched(mid))[1]:
            lo = mid
        else:
            hi = mid
    for factor, below in [(lo, True), (hi, False)]:
        p = stretched(factor)
        # Reverse orientation, relabel, reflect, and add a large translation.
        p = [(10**60-x, y-10**65) for x, y in reversed(p[2:]+p[:2])]
        if probe_polygon(p)[1] != below:
            raise ArithmeticError(("cutoff not invariant", factor))
    print(f"lattice pentagons={cases} redundant={redundant} strict_width={narrow} "
          f"cutoff bracket=[{lo}/{unit}, {hi}/{unit}]", flush=True)


def fits_boundary_disk(points, radius2, strict=False):
    """Decide delta^2 <= radius2 (or <) by intersecting intervals on a side.

    The intervals are stored as center and squared half-length. In one
    dimension pairwise intersection is sufficient, including singleton ties.
    """
    compare = lt if strict else le
    for a, b in zip(points, points[1:] + points[:1]):
        dx, dy = b[0] - a[0], b[1] - a[1]
        size = dx*dx + dy*dy
        if size == 0:
            if all(compare((x-a[0])**2 + (y-a[1])**2, radius2) for x, y in points):
                return True
            continue
        # The parameter is 2*size*t. For open disks a feasible endpoint
        # has a feasible neighbor inside any nonzero segment as well.
        intervals = [(size, size*size)]
        for x, y in points:
            ux, uy = x-a[0], y-a[1]
            determinant = dx*uy - dy*ux
            radicand = 4*(size*radius2 - determinant**2)
            if not compare(0, radicand):
                break
            center = 2*(dx*ux + dy*uy)
            for other, squared_half_length in intervals:
                # |center-other| <= sqrt(radicand) + sqrt(squared_half_length).
                residual = (center-other)**2 - radicand - squared_half_length
                if residual >= 0 and not compare(residual**2, 4*radicand*squared_half_length):
                    break
            else:
                intervals.append((center, radicand))
                continue
            break
        else:
            return True
    return False


def audit_disk_thresholds():
    # The bottom midpoint has squared radius max(25s^2, 9s^2+b^2).
    # On every other side the normal width exceeds this radius, for
    # b=4s+offset below. At offset zero the top three vertices tie.
    cases = []
    for scale in (10, 10**8, 10**80):
        for offset in (-1, 0, 1):
            height = 4*scale + offset
            house = [(-3*scale, 0), (3*scale, 0), (3*scale, height),
                     (0, 5*scale), (-3*scale, height)]
            expected = max(25*scale**2, 9*scale**2 + height**2)
            for start in range(5):
                p = house[start:] + house[:start]
                for order in (p, list(reversed(p))):
                    if (not fits_boundary_disk(order, expected)
                            or fits_boundary_disk(order, expected, strict=True)
                            or fits_boundary_disk(order, 25*scale**2) != (offset <= 0)):
                        raise ArithmeticError(("width transition", scale, offset, start))
                    cases.append(order)

    # Rational points in circular order via stereographic parametrization.
    # Clear all denominators, then apply nonsingular integer affine maps.
    rng = Random(213743)
    for _ in range(350):
        params = sorted(rng.sample(range(-24, 25), 5))
        denominators = [100 + t*t for t in params]
        common = prod(denominators)
        p = [((100-t*t)*(common//d), 20*t*(common//d))
             for t, d in zip(params, denominators)]
        shear, stretch = rng.randint(-3, 3), rng.choice((1, 2, 17, 10**12))
        cases.append([(x + shear*y, stretch*y) for x, y in p])
    cases.extend([
        [(0, 0), (0, 0), (9, 0), (9, 4), (0, 4)],
        [(0, 0), (3, 0), (9, 0), (9, 4), (0, 4)],
        [(0, 0), (0, 0), (9, 0), (0, 4), (0, 4)],
    ])
    strict_count = 0
    for p in cases:
        delta2, width2, lower_perimeter = direct_measures(p)
        if not fits_boundary_disk(p, delta2) or fits_boundary_disk(p, delta2, strict=True):
            raise ArithmeticError(("incorrect side minimum", p, delta2))
        if fits_boundary_disk(p, width2, strict=True):
            raise ArithmeticError(("radius below width", p))
        if not fits_boundary_disk(p, width2):
            strict_count += 1
            if not fits_boundary_disk(p, (4*lower_perimeter/13)**2, strict=True):
                raise ArithmeticError(("restricted perimeter", p))
        # Round 1/(10*tan(pi/10))^2 = (5+2*sqrt(5))/100 downward.
        unit = 1 << 160
        inverse_constant2 = Fraction(5*unit + 2*isqrt(5*unit**2), 100*unit)
        if not fits_boundary_disk(p, lower_perimeter**2 * inverse_constant2, strict=True):
            raise ArithmeticError(("sharp perimeter", p))
    print(f"disk oracle cases={len(cases)} strict_width={strict_count}", flush=True)


if __name__ == "__main__":
    audit_disk_thresholds()
    adversarial_audit()
    direct_audit()
    with ProcessPoolExecutor(max_workers=min(8, os.cpu_count() or 1)) as workers:
        cover(1, workers)
        cover(2, workers)
