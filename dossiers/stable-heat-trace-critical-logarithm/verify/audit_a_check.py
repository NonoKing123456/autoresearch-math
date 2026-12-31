"""Independent checks for (16), (19), and (28). Run with Python, SciPy and mpmath."""

from itertools import combinations
from math import atan2, cos, fsum, hypot, sin, sqrt
from random import Random

import mpmath as mp
from scipy.integrate import quad
from scipy.optimize import brentq, minimize_scalar


# Use y^2 + f(x) <= 1. Its Hessian is positive definite, and the two
# horizontal end points have different curvatures.
def f(x):
    return x*x*(1 + x*(0.45 + 0.18*x))


def df(x):
    return x*(2 + x*(1.35 + 0.72*x))


def root(fun, a, b):
    return brentq(fun, a, b, xtol=2e-15)


LEFT = root(lambda x: f(x) - 1, -3, 0)
RIGHT = root(lambda x: f(x) - 1, 0, 3)


def height(x):
    if x <= LEFT or x >= RIGHT:
        return 0.
    return sqrt(max(0., 1 - f(x)))


def boundary(nx, ny):
    if ny == 0:
        x = RIGHT if nx > 0 else LEFT
    else:
        x = root(lambda t: 2*nx*height(t) - abs(ny)*df(t), LEFT, RIGHT)
    y = height(x)
    slope = df(x)
    second = 2 + x*(2.7 + 2.16*x)
    curvature = (2*slope**2 + 4*y*y*second)/hypot(slope, 2*y)**3
    return nx*x + abs(ny)*y, curvature


def height_integral(a, b):
    # Factor 1-f(x) at the oval's endpoints. A fixed substitution for each
    # translated oval also resolves slices ending very close to a tip.
    width = RIGHT-LEFT
    linear = 0.45 + 0.18*(LEFT+RIGHT)
    constant = 1 + linear*(LEFT+RIGHT) - 0.18*LEFT*RIGHT

    def angle(x):
        return atan2(sqrt(max(0., x-LEFT)), sqrt(max(0., RIGHT-x)))

    def integrand(t):
        s, c = sin(t), cos(t)
        x = LEFT + width*s*s
        return 2*(width*s*c)**2 * sqrt(constant + x*(linear + .18*x))

    return quad(integrand, angle(a), angle(b), epsabs=3e-14, epsrel=3e-14)[0]


AREA = 2*height_integral(LEFT, RIGHT)


def intersection(vertices):
    """Integral of the actual vertical slices of the translated ovals."""
    a = max(LEFT - x for x, _ in vertices)
    b = min(RIGHT - x for x, _ in vertices)
    if a >= b:
        return 0.
    cuts = {a, b}
    for sign in (-1, 1):
        for (x, y), (u, v) in combinations(vertices, 2):
            # Concavity of height makes the difference of two shifted
            # upper (or lower) graphs monotone throughout the common range.
            def difference(t):
                return sign*(height(t+x)-height(t+u)) + (v-y)
            if difference(a)*difference(b) < 0:
                cuts.add(root(difference, a, b))
    cuts = sorted(cuts)
    areas = []
    for lo, hi in zip(cuts, cuts[1:]):
        mid = (lo+hi)/2
        upper = min(vertices, key=lambda p: height(mid+p[0])-p[1])
        lower = max(vertices, key=lambda p: -height(mid+p[0])-p[1])

        def gap(t):
            return height(t+upper[0]) + height(t+lower[0]) + lower[1]-upper[1]

        if gap(lo) < 0 or gap(hi) < 0:
            # The gap is concave. Include the endpoints for monotone gaps.
            peak = minimize_scalar(lambda t: -gap(t), bounds=(lo, hi),
                                   method='bounded', options={'xatol': 1e-14}).x
            peak = max((lo, peak, hi), key=gap)
            if gap(peak) <= 0:
                continue
            if gap(lo) < 0:
                lo = root(gap, lo, peak)
            if gap(hi) < 0:
                hi = root(gap, peak, hi)
        areas.extend([height_integral(lo+upper[0], hi+upper[0]),
                      height_integral(lo+lower[0], hi+lower[0]),
                      (lower[1]-upper[1])*(hi-lo)])
    return fsum(areas)


def hull(points):
    def chain(ordered):
        result = []
        for x, y in ordered:
            while len(result) >= 2:
                (a, b), (u, v) = result[-2:]
                if (u-a)*(y-b) > (v-b)*(x-a):
                    break
                result.pop()
            result.append((x, y))
        return result

    points = sorted(set(points))
    if len(points) <= 2:
        return points
    return chain(points)[:-1] + chain(reversed(points))[:-1]


def defect_and_cubic(points):
    vertices = hull(points)
    mixed, double_area, cubic = [], [], []
    for (a, b), (x, y) in zip(vertices, vertices[1:] + vertices[:1]):
        length = hypot(x-a, y-b)
        if length == 0:
            continue
        support, curvature = boundary((y-b)/length, (a-x)/length)
        mixed.append(length*support)
        double_area.append(a*y-b*x)
        cubic.append(length**3*curvature/24)
    return (fsum([intersection(vertices), -AREA, fsum(mixed), -fsum(double_area)/2]),
            fsum(cubic))


def check_cubics():
    rng = Random(54132)
    fixtures = [[(0., 0.), (0., 1.), (-1., .3)],
                [(0., 0.), (0., -1.), (1., -.3)],
                [(0., 0.), (1.3, .7)], [(0., 1.), (0., -1.)]]
    for _ in range(12):
        fixtures.append([(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(10)])
    worst = 0.
    coefficients = []
    for points in fixtures:
        _, predicted = defect_and_cubic(points)
        coefficients.append(predicted)
        for scale in (.035, .012, .004, .0006):
            delta, _ = defect_and_cubic([(scale*x, scale*y) for x, y in points])
            error = abs(delta/scale**3 - predicted)/predicted
            # Close hull normals can still interact at the coarser scale.
            if scale == .0006:
                assert error < .0003, (points, scale, predicted, error)
                worst = max(worst, error)
    assert abs(coefficients[0] - coefficients[1]) > .01
    print(f'{len(fixtures)} oriented hulls, worst final relative cubic error {worst:.3g}')


def check_compensation():
    origin = (0., 0.)
    assert defect_and_cubic([origin]) == (0., 0.)
    width = RIGHT-LEFT
    # The horizontal chord along y=0 realizes the diameter in this direction.
    assert intersection([origin, (width, 0.)]) == 0.
    assert intersection([origin, (width - .001, 0.)]) > 0.
    worst = 0.
    count = 0
    for theta in (0., .71, 2.23):
        dx, dy = cos(theta), sin(theta)
        for scale in (.08, .5, width*(1-1e-6), width, width*(1+1e-6), 4.):
            end = (scale*dx, scale*dy)
            for ratio in (0., .000001, .007, .01, .05):
                # Cycle of three jumps with an arbitrarily small third side.
                other = (end[0]-ratio*scale*dy, end[1]+ratio*scale*dx)
                vertices = [origin, end, other]
                delta, _ = defect_and_cubic(vertices)
                lengths, segments = [], []
                for p, q in zip(vertices, vertices[1:] + vertices[:1]):
                    jump = (q[0]-p[0], q[1]-p[1])
                    segments.append(defect_and_cubic([origin, jump])[0])
                    lengths.append(hypot(*jump))
                compensated = delta - fsum(segments)/2
                triple = lengths[0]*lengths[1]*lengths[2]
                if triple == 0:
                    assert abs(compensated) < 3e-13
                else:
                    quotient = abs(compensated)/triple
                    assert quotient < 5, (theta, scale, ratio, quotient)
                    worst = max(worst, quotient)
                count += 1
    print(f'{count} closed paths, largest resolved compensation/triple ratio {worst:.6g}')


def check_kernel():
    # A planar Brownian motion of symbol |xi|^2 at a 1/4-stable clock
    # gives E|X|^s = 2^s Gamma(1+s/2) Gamma(1-2s) / Gamma(1-s/2).
    # Its normalized Laurent constant equals the subtracted radial integral.
    with mp.workdps(65):
        alpha = mp.mpf(1)/2
        c = alpha*2**(alpha-1)*mp.gamma(1+alpha/2)/(mp.pi*mp.gamma(1-alpha/2))
        d = mp.mpf('1e-22')
        s = alpha-d
        moment = 2**s*mp.gamma(1+s/2)*mp.gamma(1-2*s)/mp.gamma(1-s/2)
        finite_part = moment/(2*mp.pi*c) - 1/d
        error = abs(finite_part - (mp.log(4)-2-mp.euler))
        assert error < 5*d
        print('Normalized radial Laurent constant error', mp.nstr(error, 4))


if __name__ == '__main__':
    check_cubics()
    check_compensation()
    check_kernel()
