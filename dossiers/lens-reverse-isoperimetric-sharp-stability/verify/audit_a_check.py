"""Independent audit of finite ball intersections and the fixed-area cutoff.

Run with Python 3, NumPy and SciPy. Sphere-face integration below uses
outward normals and the divergence theorem, without radial area densities.
"""
from itertools import combinations
from math import acos, atan2, cos, hypot, pi, sin, sqrt, tau

import numpy as np
from scipy.integrate import quad, quad_vec
from scipy.optimize import brentq
from scipy.special import beta, betainc


def lens3(b):
    return np.array([4*pi*(1-b), 2*pi*(1-b)**2*(2+b)/3])


def break_heights(normals, offsets):
    """Vertex heights and all horizontal tangencies of the boundary circles."""
    heights = [-1., 1.]
    for u, k in zip(normals, offsets):
        half_span = sqrt((1-k*k) * max(0., 1-u[2]**2))
        heights.extend([k*u[2] - half_span, k*u[2] + half_span])
    for i, j in combinations(range(len(normals)), 2):
        u, v = normals[[i, j]]
        cross = np.cross(u, v)
        norm_sq = cross @ cross
        if norm_sq < 1e-22:
            continue
        base = (offsets[i]*np.cross(v, cross) +
                offsets[j]*np.cross(cross, u))/norm_sq
        remainder = 1 - base @ base
        if remainder >= 0:
            dz = cross[2]*sqrt(remainder/norm_sq)
            heights.extend([base[2]-dz, base[2]+dz])
    return np.unique(np.clip(heights, -1, 1))


def face_slice(center, normals, offsets, z):
    # On a unit sphere dA = dz dphi. Each retained interval contributes
    # its azimuth length and the integral of (N - center) dot N / 3.
    r = sqrt(max(0., 1-z*z))
    angles = [0., tau]
    for (ux, uy, uz), k in zip(normals, offsets):
        scale = r*hypot(ux, uy)
        level = k-uz*z
        if level < -scale:
            return np.zeros(2)
        if level >= scale:
            continue
        phase, span = atan2(uy, ux), acos(level/scale)
        angles.extend([(phase-span) % tau, (phase+span) % tau])
    angles.sort()
    area = flux = 0.
    for left, right in zip(angles, angles[1:]):
        mid = (left+right)/2
        if np.any(normals @ [r*cos(mid), r*sin(mid), z] > offsets):
            continue
        width = right-left
        moment = r*(center[0]*(sin(right)-sin(left)) +
                    center[1]*(cos(left)-cos(right)))
        area += width
        flux += (1-center[2]*z)*width - moment
    return np.array([area, flux/3])


def measure3(centers, tolerance):
    """Return area and volume for intersection of B(-c,1)."""
    # Oblique coordinates keep the nearly coincident faces in the tilt test
    # away from the polar coordinate singularity.
    rotation, _ = np.linalg.qr([[1., 2., 4.], [-3., 1., 2.], [2., 5., -1.]])
    centers = centers @ rotation
    answer = np.zeros(2)
    for i, center in enumerate(centers):
        diffs = np.delete(centers, i, axis=0)-center
        lengths = np.linalg.norm(diffs, axis=1)
        normals, offsets = diffs/lengths[:, None], -lengths/2
        heights = break_heights(normals, offsets)
        for low, high in zip(heights, heights[1:]):
            if high-low < 1e-15:
                continue
            half = (high-low)/2
            # This substitution regularizes the square-root endpoints.
            def integrand(angle):
                z = (high+low)/2 + half*sin(angle)
                return half*cos(angle)*face_slice(center, normals, offsets, z)
            part, error = quad_vec(integrand, -pi/2, pi/2,
                                   epsabs=tolerance*half, epsrel=tolerance)
            assert error < 5*tolerance*max(half, np.linalg.norm(part))
            answer += part
    return answer


def check_bodies():
    rng = np.random.default_rng(20261231)
    axis, side = np.eye(3)[[2, 0]]
    tetra = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]])/sqrt(3)
    ratios = []
    for b in (0.03, 0.41, 0.96):
        np.testing.assert_allclose(measure3(b*np.array([axis, -axis]), 2e-13),
                                   lens3(b), rtol=2e-12)
        for angle in (0.003, 0.3):
            tilted = [-cos(angle)*axis+s*sin(angle)*side for s in (-1, 1)]
            examples = [np.array([axis, *tilted])]
            extras = rng.normal(size=(2, 3))
            radii = rng.uniform(0.65, 0.995, size=(2, 1))
            examples.append(np.vstack([tetra, extras*radii/np.linalg.norm(
                extras, axis=1, keepdims=True)]))
            for directions in examples:
                centers = b*directions
                coarse = measure3(centers, 1e-8)
                area, volume = fine = measure3(centers, 1e-11)
                np.testing.assert_allclose(coarse, fine, rtol=1e-9, atol=1e-13)
                d, v_loss = lens3(b) - fine
                a = 1-area/(4*pi)
                m = (1-b*b)/2
                g = m*d-v_loss
                assert b < a < 1 and lens3(a)[1] < volume < lens3(b)[1]
                assert 0 < g < m*d
                ratios.append(g/(m*d))
    print(f"{len(ratios)} independent sphere-face tests, G/(M D) in "
          f"[{min(ratios):.8f}, {max(ratios):.8f}]")


def check_ridge():
    axis, side = np.eye(3)[[2, 0]]
    for b in (0.12, 0.55, 0.91):
        q = sqrt(1-b*b)
        area0, vol0 = lens3(b)
        deficits = []
        # Recover the equal-area lens parameter from the computed area.
        for h in (1e-4, 2.5e-5, 6.25e-6):
            d = 1-q+h
            centers = np.array([b*axis, -b*axis, d*side, -d*side])
            area, vol = measure3(centers, 2e-13)
            a = 1-area/(4*pi)
            qa = sqrt(1-a*a)
            # Eliminate t between the axial and transverse width tests.
            axial_slope = a*(1-a)
            width_bound = (h-(q-qa)-qa*(a-b)/axial_slope)/(1+qa/axial_slope)
            assert width_bound > 0.02*h
            assert area < area0 and lens3(a)[1] < vol < vol0
            deficits.append([area0-area, (vol-lens3(a)[1])/lens3(a)[1]])
        slopes = np.log(np.array(deficits[-2])/deficits[-1])/np.log(4)
        assert np.all(abs(slopes-1.5) < 0.025), (b, slopes)
        print(f"b={b:.2f} ridge area and relative excess powers {slopes}")


def check_cutoff():
    # Normalize both integrals by 2 |S^(n-2)|. On the unclipped portion,
    # use the cap's normal angle for area and the polar angle for volume.
    for n in (3, 5, 11):
        power = (n-1)/2
        hemisphere = beta(power, 0.5)/2
        def cap(angle):
            return hemisphere*betainc(power, 0.5, sin(angle)**2)
        for a in (0.035, 0.5, 0.965):
            target = cap(acos(a))
            s0, s1 = 1-a, (target/hemisphere)**(1/(n-1))
            volumes = []
            for t in (0., 0.002, 0.15, 0.6, 0.998, 1.):
                s = s0+t*(s1-s0)
                b = 1-s
                q2 = s*(2-s)
                def radius(angle):
                    p = b*cos(angle)
                    return q2/(sqrt(q2+p*p)+p)
                def area(angle):
                    y = radius(angle)
                    phi = atan2(y*sin(angle), b+y*cos(angle))
                    return cap(phi)+(hemisphere-cap(angle))*2*y**n/(y*y+q2)
                if t == 0:
                    split = pi/2
                elif t == 1:
                    split = 0.
                else:
                    split = brentq(lambda x: area(x)/target-1, 0, pi/2)
                assert abs(area(split)/target-1) < 5e-11
                core = quad(lambda u: radius(u)**n*sin(u)**(n-2), 0, split,
                            epsabs=1e-35, epsrel=1e-12)[0]
                volumes.append((core+radius(split)**n*(hemisphere-cap(split)))/n)
            lens_volume = beta((n+1)/2, 0.5)*betainc((n+1)/2, 0.5, 1-a*a)/(2*(n-1))
            assert abs(volumes[0]/lens_volume-1) < 2e-12
            assert abs(volumes[-1]/(hemisphere*s1**n/n)-1) < 2e-12
            assert np.all(np.diff(volumes) > 0), (n, a, volumes)
    print("9 fixed-area cutoff paths strictly increasing, including both endpoints")


if __name__ == "__main__":
    check_bodies()
    check_ridge()
    check_cutoff()
