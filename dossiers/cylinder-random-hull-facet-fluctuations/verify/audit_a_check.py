"""Independent checks for Sections 3 and 4. Run with a standard Python 3."""
from fractions import Fraction
from itertools import combinations, product
from math import atan2, cos, exp, expm1, fsum, hypot, isclose, pi, prod, sin, sqrt
from random import Random


def marked_caps(points, start, stop):
    """Enumerate lower supporting-plane candidates; signs are exact."""
    caps = []
    for vertices in combinations(range(len(points)), 3):
        (u, v, z), (x, y, t), (g, h, k) = (points[i] for i in vertices)
        det = (x-u)*(k-z) - (g-u)*(t-z)
        if not det:
            continue
        a = ((y-v)*(k-z) - (h-v)*(t-z)) / det
        c = ((x-u)*(h-v) - (g-u)*(y-v)) / det
        if start <= a < stop:
            b = v-a*u-c*z
            blockers = [i for i, (x, y, t) in enumerate(points) if y < a*x+b+c*t]
            caps.append((vertices, blockers))
    return caps


def poisson_quadrature(rate):
    # For functions polynomial through degree 2 on positive counts, with an
    # arbitrary value at zero, this three-node rule integrates the Poisson law.
    p = -expm1(-rate)
    m = rate/p
    second = (rate+rate**2)/p
    high = (second-m)/(m-1)
    phigh = p*(m-1)/(high-1)
    return ((0, exp(-rate)), (1, p-phigh), (high, phigh))


def check_poisson_covariance():
    # A finite atomic intensity inside E. Distinct-site triples are counted
    # with multiplicity; each one is removed if any open-cap site is occupied.
    # X*N is at most quadratic in any single positive site's count.
    locations = [(-3, 5, 1), (-2, 1, 6), (-1, 4, 3), (0, 1, 4),
                 (1, 2, 0), (2, 4, 7), (3, 1, 5)]
    points = [(Fraction(u), Fraction(u*u+w, 2), Fraction(z, 8))
              for u, w, z in locations]
    rates = [0.09, 0.35, 0.7, 1.15, 2.4, 0.27, 1.9]
    marked_sets = [set(), set(range(7)), {0, 3, 4}, {1, 2, 6}, {5}]
    rules = [poisson_quadrature(rate) for rate in rates]
    ncases = 0
    for start, stop in [(-40, 40), (-2, 1), (0, 4)]:
        caps = marked_caps(points, start, stop)
        assert any(blockers for _, blockers in caps)
        means, cross = [], [[] for _ in marked_sets]
        for state in product(*rules):
            nums, weights = zip(*state)
            weight = prod(weights)
            score = fsum(prod(nums[i] for i in vertices) for vertices, blockers in caps
                         if all(nums[i] == 0 for i in blockers))
            means.append(weight*score)
            for s, terms in zip(marked_sets, cross):
                terms.append(weight*score*fsum(nums[i] for i in s))
        expected_score = fsum(means)
        for s, terms in zip(marked_sets, cross):
            direct = fsum(terms) - expected_score*fsum(rates[i] for i in s)
            insertion = fsum(
                prod(rates[i] for i in vertices) * exp(-fsum(rates[i] for i in blockers))
                * (len(s.intersection(vertices)) - fsum(rates[i] for i in blockers if i in s))
                for vertices, blockers in caps)
            assert isclose(direct, insertion, abs_tol=4e-13, rel_tol=1e-12), (direct, insertion)
            ncases += 1
    return ncases


def ellipse_errors(axes, theta, scale, a, b, c):
    # Parameterize the physical ellipse and minimize the physical plane's
    # linear form by the ellipse support formula, without a parabolic graph.
    A, B = axes
    ct, st = cos(theta), sin(theta)
    speed = hypot(A*st, B*ct)
    curvature = A*B/speed**3
    tx, ty = -A*st/speed, B*ct/speed
    ux, vy = scale*curvature**(1/3), scale**2*curvature**(-1/3)
    nx, ny = -ty*vy-a*tx*ux, tx*vy-a*ty*ux
    center = atan2(-B*ny, -A*nx)
    delta = atan2(sin(center-theta), cos(center-theta))
    # Stable form of gamma(center)-gamma(theta).
    dx = -2*A*sin(theta+delta/2)*sin(delta/2)
    dy = 2*B*cos(theta+delta/2)*sin(delta/2)
    h = (b+max(c, 0)-nx*dx-ny*dy)/hypot(nx, ny)
    new_speed = hypot(A*sin(center), B*cos(center))
    new_k = A*B/new_speed**3
    center_x = scale*(A*B)**(1/3)*delta
    H = b+a*a/2+max(c, 0)
    rho_sq = scale**2*new_k**(-1/3)*h
    assert h > 0
    return max(abs(center_x-a)/(1+abs(a)), abs(rho_sq-H)/(1+H))


def check_ellipse_limits():
    rng = Random(829475)
    scales = (2**10, 2**13, 2**16)
    worst = [0.0]*len(scales)
    cases = 0
    for axes, theta, a, c in product(
            ((1, 1), (3, 0.7), (0.8, 2.5)),
            (0., pi-1e-9, -pi+1e-8, *(rng.uniform(-pi, pi) for _ in range(6))),
            (-4.2, 0., 0.8, 3.7), (-32768., 0., 8192.)):
        H = rng.uniform(0.5, 4)
        b = H-a*a/2-max(c, 0)
        for j, scale in enumerate(scales):
            worst[j] = max(worst[j], ellipse_errors(axes, theta, scale, a, b, c))
        cases += 1
    assert worst[-1] < 0.002, worst
    assert all(fine < coarse/6 for coarse, fine in zip(worst, worst[1:])), worst
    return cases, worst


if __name__ == "__main__":
    print("Poisson facet/count covariance identities:", check_poisson_covariance())
    cases, worst = check_ellipse_limits()
    print("Ellipse configurations:", cases, "maximum normalized errors:", worst)
