"""Independent audit of pathwise compensation on a disk and a thin annulus.

Use two perpendicular jumps of lengths J and 1, with J = 2**k under a
geometric law. E[J] is finite and E[J**2] is infinite. This tests the
geometric compensation and its expectation, not a time discretization of X.
Only the standard library is needed.
"""

from functools import lru_cache
from itertools import combinations
from math import acos, asin, atan2, fsum, hypot, pi, sqrt


@lru_cache(maxsize=None)
def overlap(outer, inner, path):
    """Common area of translated annuli by exact vertical strip integration."""
    circles = sorted({(-x, -y, radius) for x, y in path
                      for radius in (outer, inner) if radius})
    cuts = {x + sign * radius for x, y, radius in circles for sign in (-1, 1)}
    for (x, y, r), (u, v, s) in combinations(circles, 2):
        dx, dy = u-x, v-y
        d = hypot(dx, dy)
        if abs(r-s) < d < r+s:
            along = (d*d + (r-s)*(r+s)) / (2*d)
            across = sqrt(max(0, (r-along)*(r+along)))
            cuts.update(x + (along*dx + sign*across*dy)/d for sign in (-1, 1))
        elif d and (d == r+s or d == abs(r-s)):
            cuts.add(x + (d*d + (r-s)*(r+s))*dx/(2*d*d))

    def arc_integral(circle, sign, left, right):
        x, y, radius = circle

        def primitive(at):
            q = min(radius, max(-radius, at-x))
            h = sqrt((radius-q)*(radius+q))
            return (q*h + radius**2*atan2(q, h))/2

        return y*(right-left) + sign*(primitive(right)-primitive(left))

    pieces = []
    cuts = sorted(cuts)
    for left, right in zip(cuts, cuts[1:]):
        mid = (left+right)/2
        endpoints = []
        for circle in circles:
            x, y, r = circle
            q = abs(mid-x)
            if q < r:
                h = sqrt((r-q)*(r+q))
                endpoints.extend((y+sign*h, circle, sign) for sign in (-1, 1))
        endpoints.sort()
        for lower, upper in zip(endpoints, endpoints[1:]):
            y = (lower[0]+upper[0])/2
            if all(inner <= hypot(mid+px, y+py) <= outer for px, py in path):
                pieces.append(arc_integral(upper[1], upper[2], left, right)
                              - arc_integral(lower[1], lower[2], left, right))
    return fsum(pieces)


def compensated(outer, inner, j, r):
    """Return F(path) - f(first jump) - f(second jump) in physical units."""
    origin = (0., 0.)
    small_pair = (origin, (0., r))
    area = pi*(outer-inner)*(outer+inner)
    small_loss = area - overlap(outer, inner, small_pair)
    # Integral of the support function on a circle equals its radius times
    # the hull perimeter. Rationalize hypot(j,r)-j for arbitrarily large j.
    linear_difference = (outer+inner)*(r*r/(hypot(j, r)+j)-r)
    additional_loss = 0.
    if j < 2*outer:
        big_pair = (origin, (j, 0.))
        triangle = (*big_pair, (j, r))
        additional_loss = overlap(outer, inner, big_pair) - overlap(outer, inner, triangle)
    return linear_difference + small_loss - additional_loss


def check_slices():
    outer = 1.
    for j in (0., .125, 1., 1.999999, 2., 2.001):
        pair = ((0., 0.), (j, 0.))
        lens = 0. if j >= 2 else 2*acos(j/2) - j*sqrt(4-j*j)/2
        assert abs(overlap(outer, 0., pair) - lens) < 3e-13
    # At small displacement the two removed disks are inside both outer
    # disks. The annulus overlap is the outer lens less the union of holes.
    inner, j = .875, .06
    def loss(radius):
        return 2*radius**2*asin(j/(2*radius)) + j*sqrt(4*radius**2-j*j)/2
    exact = pi*(1-inner**2) - loss(1) - loss(inner)
    assert abs(overlap(1., inner, ((0., 0.), (j, 0.))) - exact) < 3e-13


def check_heavy_tail():
    alpha = 1.5
    p = 2**(-alpha)
    mean_area = (1-p)/(2*(1-2*p))
    for inner, chi in ((0., 1), (.875, 0)):
        eps = 1/2048
        for jump in (1, 4, 16):
            actual = compensated(1., inner, eps*jump, eps) / eps**2
            assert abs(actual - chi*jump/2) < .002
        errors = []
        for eps in (1/32, 1/128, 1/512, 1/2048, 1/8192, 1/32768, 1/131072):
            # For k>=48 the large translated disk is disjoint. The remaining
            # support difference is <= (1+inner)*eps in absolute value and
            # small_loss <= 2*(1+inner)*eps by slicing perpendicular to the
            # small jump. The discarded expectation has the bound below.
            tail_bound = 3*(1+inner)*p**48/eps
            assert tail_bound < 1e-14
            value = fsum((1-p)*p**k * compensated(1., inner, eps*2**k, eps)
                         for k in range(48)) / eps**2
            errors.append(abs(value-chi*mean_area))
        print(f"inner={inner:g}, target={chi*mean_area:.8f}, errors={errors}")
        assert all(b < a for a, b in zip(errors, errors[1:]))
        assert errors[-1] < .05

    # A missing compensation leaves a divergent second-order expectation.
    # A jump of exactly four at physical scale spans the unit disk, so this
    # one atom alone gives an explicit lower bound growing as eps**(alpha-2).
    previous = 0.
    for m in (5, 9, 13):
        eps = 2**(-m)
        pair = ((0., 0.), (4., 0.))
        f_big = 8 - (pi - overlap(1., 0., pair))
        assert abs(f_big - (8-pi)) < 1e-14
        lower = (1-p)*p**(m+2)*f_big/eps**2
        assert lower > previous
        previous = lower


if __name__ == "__main__":
    check_slices()
    check_heavy_tail()
