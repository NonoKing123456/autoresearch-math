"""Independent audit by slicing unit balls into horizontal disks (NumPy and SciPy).

Surface area is the integral of exposed arc angle in height. Volume is the
integral of disk-intersection area, obtained from arc endpoints by Green's
theorem. Neither calculation uses the radial densities in the manuscript.
Run with: python verify/audit_a_check.py
"""
from itertools import combinations
from math import acos, atan2, cos, fsum, hypot, log, pi, sin, sqrt, tau

import numpy as np
from scipy.optimize import brentq
from scipy.special import roots_legendre


def section_events(centers):
    low = max(c[2] for c in centers) - 1
    high = min(c[2] for c in centers) + 1
    heights = [low, high]
    # A two-sphere intersection circle has two extremal heights.
    for a, b in combinations(centers, 2):
        v = b - a
        length = np.linalg.norm(v)
        mid = (a[2] + b[2]) / 2
        span = sqrt(1 - length**2 / 4) * hypot(*v[:2]) / length
        heights.extend([mid - span, mid + span])
    # Endpoints of clipping arcs can exchange order at triple points.
    for a, b, c in combinations(centers, 3):
        v, w = b - a, c - a
        n = np.cross(v, w)
        nn = n @ n
        if nn < 1e-26 * (v @ v) * (w @ w):
            continue
        p = ((v @ v) * np.cross(w, n) + (w @ w) * np.cross(n, v)) / (2 * nn)
        rem = 1 - p @ p
        if rem >= 0:
            z = (a + p)[2]
            dz = n[2] * sqrt(rem / nn)
            heights.extend([z - dz, z + dz])
    return sorted(set(z for z in heights if low <= z <= high))


def intersect_arcs(arcs, heading, width):
    start = (heading - width) % tau
    end = start + 2 * width
    allowed = [(start, min(tau, end))]
    if end > tau:
        allowed.append((0, end - tau))
    return [(max(i, k), min(j, l)) for i, j in arcs for k, l in allowed
            if max(i, k) < min(j, l)]


def measures(points, order):
    centers = np.unique(np.array(points, dtype=float), axis=0)
    events = section_events(centers)
    disks = centers.tolist()
    neighbors = []
    for i, (x, y, z) in enumerate(disks):
        neighbors.append([(hypot(a-x, b-y), atan2(b-y, a-x), c)
                          for j, (a, b, c) in enumerate(disks) if i != j])

    def density(height):
        area_terms, vol_terms = [], []
        for (x, y, z), others in zip(disks, neighbors):
            r2 = (1 - (height-z)) * (1 + (height-z))
            if r2 <= 0:
                return 0., 0.
            r = sqrt(r2)
            arcs = [(0., tau)]
            for dist, heading, zj in others:
                # r_i^2 - r_j^2, evaluated without subtracting nearly equal radii
                diff = (z-zj) * (2*height-z-zj)
                if dist == 0:
                    if diff > 0:
                        arcs = []
                        break
                    continue
                cutoff = (dist**2 + diff) / (2 * r * dist)
                if cutoff >= 1:
                    arcs = []
                    break
                if cutoff > -1:
                    arcs = intersect_arcs(arcs, heading, acos(cutoff))
                    if not arcs:
                        break
            for u, v in arcs:
                area_terms.append(v-u)
                first_moment = x*(sin(v)-sin(u)) + y*(cos(u)-cos(v))
                vol_terms.append((r2*(v-u) + r*first_moment)/2)
        return fsum(area_terms), fsum(vol_terms)

    nodes, weights = roots_legendre(order)
    # A cosine change of variable regularizes square-root arc endpoints.
    angles = (nodes + 1) * pi / 2
    fractions = (1 - np.cos(angles)) / 2
    weights = weights * np.sin(angles) * pi / 4
    area, volume = [], []
    for lo, hi in zip(events, events[1:]):
        if hi-lo < 4e-15:
            continue
        for frac, weight in zip(fractions, weights):
            sa, va = density(lo + frac*(hi-lo))
            area.append(weight*(hi-lo)*sa)
            volume.append(weight*(hi-lo)*va)
    return np.array([fsum(area), fsum(volume)])


def enclosing_radius(points):
    centers = np.unique(points, axis=0)
    candidates = list(centers)
    for count in range(2, min(len(centers), 4) + 1):
        for subset in combinations(centers, count):
            basis = np.array(subset[1:]) - subset[0]
            if np.linalg.matrix_rank(basis) != count-1:
                continue
            gram = basis @ basis.T
            offset = np.linalg.lstsq(basis, np.diag(gram)/2, rcond=None)[0]
            candidates.append(subset[0]+offset)
    return min(np.linalg.norm(centers-c, axis=1).max() for c in candidates)


def lens_volume(a):
    return 2*pi*(1-a)**2*(2+a)/3


def check_global(points):
    area, volume = measures(points, 64)
    fine = measures(points, 96)
    assert np.max(abs(fine - [area, volume])) < 4e-9, (fine, area, volume)
    area, volume = fine
    a = 1-area/(4*pi)
    D = enclosing_radius(points)
    e = a-D
    ell = sqrt((D*e)**2 + 4*(1-D*D)*D*max(e, 0))-D*e
    assert -2e-10 <= e <= D*(1-D)+2e-10
    assert (volume-lens_volume(a))/(4*pi) >= (1-D)*e*ell/6-2e-10


def global_cases():
    rng = np.random.default_rng(11639)
    tetra = np.array([[x,y,x*y] for x in (-1,1) for y in (-1,1)])/sqrt(3)
    count = 0
    for A in (.018, .41, .83, .991):
        axis = np.array([.36, -.48, .8])
        pair = np.array([-A*axis, A*axis])
        expected = [4*pi*(1-A), lens_volume(A)]
        assert np.max(abs(measures(pair, 48)-expected)) < 3e-12
        for n in (1, 4):
            extra = rng.normal(size=(n, 3))
            extra *= A*rng.uniform(.25,.97,(n,1))/np.linalg.norm(extra,axis=1)[:,None]
            points = np.vstack((A*tetra, extra))
            assert abs(enclosing_radius(points)-A) < 1e-12
            check_global(points)
            count += 1
        # A near-pole center outside the diametral ball gives negative g.
        p = .06*A
        z = sqrt(4*A*A-p*p)-A-p*p/(16*A)
        points = np.array([[0,0,A],[0,0,-A],[p,0,z],[0,p/2,-z],[0,0,0]])
        assert np.linalg.norm(points[2]) > A and enclosing_radius(points) > A
        check_global(points)
        count += 1
    print(f"{count} noncoplanar global gap checks and 4 oblique lens calibrations")


def sharp_body(A, h):
    d = A*A/(1+sqrt(1-A*A))+h
    return [[0,0,A],[0,0,-A],[-d,0,0]]


def sharpness():
    for a in (.06, .46, .91, .986):
        observed = []
        for h in (8e-6, 2e-6, 5e-7):
            def area_error(A):
                return measures(sharp_body(A,h), 32)[0]-4*pi*(1-a)
            A = brentq(area_error, a-h, a, xtol=6e-16, rtol=1e-15)
            area, volume = measures(sharp_body(A,h), 64)
            assert abs(area-4*pi*(1-a)) < 2e-13
            deficits = np.array([a-A, volume-lens_volume(a)])
            assert min(deficits) > 0
            observed.append(deficits)
        slopes = np.log(np.array(observed[:-1])/observed[1:])/log(4)
        assert np.max(abs(slopes-1.5)) < .018, (a, slopes)
        print(f"a={a:g} fixed-area inradius and volume slopes {slopes[-1]}")


if __name__ == "__main__":
    global_cases()
    sharpness()
