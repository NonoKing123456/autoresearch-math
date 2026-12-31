"""Independent disk checks for (16), (19), (25) and (26). Standard library only."""

from itertools import combinations
from math import acos, asin, atan2, cos, fsum, log, pi, sin, sqrt, tau


def segment(r):
    """Unit disk overlap minus pi - 2r, with small-r cancellation removed."""
    if r >= 2:
        return 2*r - pi
    if r >= 0.5:
        return 2*r - 2*asin(r/2) - r*sqrt(1 - r*r/4)
    # Integrate the series for 2(1 - sqrt(1 - r^2/4)).
    term = r*r/4
    total = 0.0
    for k in range(1, 17):
        total += r*term/(2*k + 1)
        term *= (k - 0.5)/(k + 1) * (r*r/4)
    return total


def check_mellin():
    # For the unit disk, integration by parts gives the continued energy
    # 2 pi 2^(s+3) B((s+3)/2,3/2)/(s+2). Expand at -5 and scale by R^(4+s).
    residue = pi/6
    fp = residue*(5/6 + 2*log(2))
    for radius in (0.25, 1, 4):
        eps = 1.e-6
        x0 = eps/radius
        assert abs(tau*segment(x0)/x0**3 - residue) < 1.e-11
        # Integrate the compensated overlap from the cutoff to the diameter
        # by Simpson's rule with r/R = 2 sin(theta), then add the exact tail.
        n = 32768
        start = asin(x0/2)
        step = (pi/2 - start)/n

        def integrand(i):
            angle = start + step*i
            x = 2*sin(angle)
            return (tau*segment(x)/x**3 - residue)*2*cos(angle)/x

        integral = (step/3)*fsum(
            (1 if i in (0, n) else 4 if i % 2 else 2)*integrand(i)
            for i in range(n + 1)
        )
        tail = tau*(1/4 - pi/24)
        cutoff_fp = (integral + residue*log(2/x0) + tail)/radius
        cutoff_fp -= (residue/radius)*log(1/eps)
        expected = (fp + residue*log(radius))/radius
        print(f"R={radius:g}, finite part error {cutoff_fp - expected:.3g}")
        assert abs(cutoff_fp - expected) < 1.e-10


def cross(a, b):
    return (a.conjugate()*b).imag


def hull(points):
    ordered = sorted(set(points), key=lambda z: (z.real, z.imag))
    if len(ordered) < 2:
        return ordered

    def chain(seq):
        out = []
        for z in seq:
            while len(out) >= 2 and cross(out[-1]-out[-2], z-out[-1]) <= 0:
                out.pop()
            out.append(z)
        return out[:-1]

    return chain(ordered) + chain(reversed(ordered))


def edges(points):
    return [b-a for a, b in zip(points, points[1:]+points[:1])]


def disk_intersection(centers):
    """Integrate (x dy - y dx)/2 along arcs lying in all the disks."""
    pieces = []
    for c in centers:
        cuts = [0.0, tau]
        arcs = []
        for d in centers:
            if d == c:
                continue
            if abs(d-c) >= 2:
                return 0.0
            mid = atan2((d-c).imag, (d-c).real)
            half = acos(abs(d-c)/2)
            arcs.append((mid, half))
            cuts.extend([(mid-half) % tau, (mid+half) % tau])
        cuts.sort()
        for a, b in zip(cuts, cuts[1:]):
            m = (a+b)/2
            # Angular membership stays accurate for almost coincident centers.
            if all(abs((m-mid+pi) % tau - pi) <= half for mid, half in arcs):
                pieces.append((b-a + c.real*(sin(b)-sin(a))
                               + c.imag*(cos(a)-cos(b)))/2)
    return fsum(pieces)


def defect(points):
    polygon = hull(points)
    area = fsum(cross(z, e) for z, e in zip(polygon, edges(polygon)))/2
    perimeter = fsum(map(abs, edges(polygon)))
    erosion = disk_intersection([-z for z in polygon])
    return fsum([erosion, -pi, perimeter, -area])


def check_paths():
    paths = [[0j], [0j, 1], [0j, 0.3, 1, 0.6],
             [0j, 1+1j, 1j, 1, 0.2+0.1j]]
    for r in (1.e-2, 1.e-4, 1.e-7):
        # Two clusters, including reversed time order and a cyclic shift.
        p = [0j, 1, 1+r*1j, r*(1+0.4j), -r*1j]
        paths.extend([p, p[::-1], p[2:]+p[:2]])
    largest_ratio = 0
    for path in paths:
        jumps = list(map(abs, edges(path)))
        triple = fsum(a*b*c for a, b, c in combinations(jumps, 3))
        cubic = fsum(abs(e)**3 for e in edges(hull(path)))/24
        for scale in (0.005, 0.1, 0.9, 1.999, 2.001, 4):
            delta = defect([scale*z for z in path])
            if scale == 0.005:
                assert abs(delta/scale**3 - cubic) < 2.e-6
            residual = abs(delta - fsum(segment(scale*j) for j in jumps)/2)
            # A numerical sanity threshold on these examples only.
            assert residual < 1.e-13 + 5*scale**3*triple
            if scale**3*triple > 1.e-11:
                largest_ratio = max(largest_ratio, residual/(scale**3*triple))
    print(f"{len(paths)} paths at 6 scales, largest resolved ratio {largest_ratio:.6g}")


if __name__ == "__main__":
    check_mellin()
    check_paths()
