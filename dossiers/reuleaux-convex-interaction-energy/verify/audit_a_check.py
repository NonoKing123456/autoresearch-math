"""Independent audit of PROOF_NOTE.md, using only the standard library.

The potential check uses integer and rational enclosures over whole intervals.
The angular and regular-body chord checks are floating-point diagnostics.
"""

from fractions import Fraction as Q
from math import cos, hypot, pi, sin, sqrt
from random import Random


def normalized_disk_bound(radius, scale, upper):
    """Enclose W_radius(scale)/scale**3, viewed from the rim of the disk.

    A ray at angle beta from the inward normal has chord 2*radius*cos(beta).
    Put v=tan(beta/2) and integrate in normalized radial distance first.
    The integrand on [0,1] is 4*(s**2/2-s**3/3)/(1+v**2), where
    s=min(1,2*radius*(1-v**2)/(scale*(1+v**2))). It is decreasing.
    """
    cells = 1024
    precision = 10**12
    ratio = 2*radius/scale
    total = 0
    start = 0 if upper else 1
    for j in range(start, start+cells):
        common = cells*cells+j*j
        den = ratio.denominator*common
        num = min(den, ratio.numerator*(cells*cells-j*j))
        # Integer arithmetic for the integrand at v=j/cells, rounded outward.
        top = 4*cells*cells*num*num*(3*den-2*num)*precision
        bottom = 6*common*den**3
        total += (top+bottom-1)//bottom if upper else top//bottom
    return Q(total, cells*precision)


def potential_certificate():
    b, switch, small = Q(21, 50), Q(3, 4), Q(1, 4)
    ratio, mean_shift, area_factor = Q(3, 4), Q(1, 100), Q(54, 100)
    mass_upper = Q(22, 7)*b*b
    at_switch = ratio*switch**3*normalized_disk_bound(Q(1), switch, True)

    # Convexity makes L(t)/t**3 nonincreasing down to arbitrarily small t.
    lower = normalized_disk_bound(b, small, False)-mean_shift/small
    small_margin = lower-ratio*Q(22, 42)
    assert small_margin > 0
    margin = small_margin
    for i in range(256, 1024):
        lo, hi = Q(i, 1024), Q(i+1, 1024)
        # Disk profiles W(t)/t**3 and both normalized displacement costs
        # are decreasing. Take adverse endpoints separately on each cell.
        cost = mean_shift*min(1/lo, mass_upper/lo**3)
        lower = normalized_disk_bound(b, hi, False)-cost
        upper = ratio*normalized_disk_bound(Q(1), lo, True)
        if lo >= switch:
            upper = min(upper, (at_switch+area_factor*(hi-switch))/lo**3)
        assert lower > upper, (lo, hi, float(lower-upper))
        margin = min(margin, lower-upper)
    print("Given (5), certified (L-M)/t^3 above %.9f for all 0<t<=1."
          % (int(margin*10**9)/10**9))


def angular_concavity():
    rng = Random(26061)
    h_max = pi/6
    for h in (1e-8, .03, .29, h_max-1e-7, h_max):
        q, a = .5/cos(h), 2*h
        r = 1-q

        def cap_point():
            # Intersect the actual join circle with a ray, then choose a
            # point between that intersection and the incircle.
            phi = a*(2*rng.betavariate(.3, .3)-1)
            offset = a-abs(phi)
            cap = (1-q*q)/(sqrt(1-(q*sin(offset))**2)+q*cos(offset))
            return r+(cap-r)*rng.random(), phi

        for i in range(2400):
            rho, phi = cap_point()
            sigma, psi = cap_point()
            lo, hi = 2*a, 2*pi-2*a
            u, v = (0., 1.) if i%2 else sorted((rng.random(), rng.random()))
            d1, d2 = lo+u*(hi-lo), lo+v*(hi-lo)
            weight = rng.random()

            def distance(delta):
                theta = delta+psi-phi
                return hypot(rho-sigma, 2*sqrt(rho*sigma)*sin(theta/2))

            assert distance(d1+weight*(d2-d1))+3e-15 >= (
                (1-weight)*distance(d1)+weight*distance(d2))
    print("12,000 point-pair concavity checks passed.")


def regular_body_energies(sides, directions, offsets, scales):
    """Integrate the covariogram from chords cut by all defining disks."""
    if sides == 1:  # disk of diameter one
        radius, orbit, disk_radius = .5, 0., .5
    else:
        radius = orbit = .5/cos(pi/(2*sides))
        disk_radius = 1.
    sums = [0.]*len(scales)
    for k in range(directions):
        # The regular body's dihedral symmetry reduces the direction range.
        angle = pi*(k+.5)/(directions*sides)
        centers = [(orbit*cos(2*pi*j/sides-angle),
                    orbit*sin(2*pi*j/sides-angle)) for j in range(sides)]
        for row in range(offsets):
            y = radius*(2*(row+.5)/offsets-1)
            left, right = -radius, radius
            for cx, cy in centers:
                disc = disk_radius**2-(y-cy)**2
                if disc <= 0:
                    right = left
                    break
                half = sqrt(disc)
                left, right = max(left, cx-half), min(right, cx+half)
            chord = max(0., right-left)
            for i, t in enumerate(scales):
                # Integrate v(1-v)*(chord-t*v)_+ exactly for 0<=v<=1.
                u = min(chord/t, 1.)
                sums[i] += (chord*u*u*(.5-u/3)-t*u**3*(1/3-u/4))
    return [s*2*pi*2*radius/(directions*offsets) for s in sums]


def chord_checks():
    scales = (1e-9, .06, .249999, .25, .250001, .5, .749999, .75,
              .750001, .84, .999999, 1.)
    families = []
    for directions, offsets in ((24, 512), (48, 1024)):
        energies = [regular_body_energies(n, directions, offsets, scales)
                    for n in (3, 5, 9, 1)]
        assert all(min(b-a for a, b in zip(row, nxt)) > .001
                   for row, nxt in zip(energies, energies[1:]))
        families.append(energies)
    drift = max(abs(a-b) for coarse, fine in zip(*families)
                for a, b in zip(coarse, fine))
    assert drift < 5e-5, drift
    triangle, _, _, disk = families[1]
    assert abs(triangle[0]-pi*(pi-sqrt(3))/6) < 3e-5
    assert abs(disk[0]-pi**2/12) < 3e-5
    print("Chord energies passed at 12 scales for the triangle, pentagon,"
          " nonagon and disk. Maximum refinement change: %.3g" % drift)


if __name__ == "__main__":
    potential_certificate()
    angular_concavity()
    chord_checks()
