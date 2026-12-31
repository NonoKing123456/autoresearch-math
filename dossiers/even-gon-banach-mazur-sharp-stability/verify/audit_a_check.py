"""Cold audit of the stability theorem, runnable with python -IS and no packages.

At the predicted dilation, test the signed area of every polygon vertex
against the sides of the dilated quadrilateral. Negative area certifies
strict inequality. Compute the radius using both Hausdorff directions.
"""
from decimal import Decimal as D, localcontext
from random import Random


PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342117")
TOL = D("1e-75")
HALF = D("0.5")
ZERO = D(0)


def cosine(angle):
    term = total = D(1)
    for k in range(2, 500, 2):
        term *= -angle * angle / (k * (k - 1))
        previous, total = total, total + term
        if previous == total:
            return total
    raise ArithmeticError("cosine series did not converge")


def direction(angle):
    return cosine(angle), cosine(PI / 2 - angle)


def rotate(p, rotation):
    x, y = p
    c, s = rotation
    return c*x - s*y, s*x + c*y


def scale(p, factor):
    return factor*p[0], factor*p[1]


def subtract(p, q):
    return p[0] - q[0], p[1] - q[1]


def cross(p, q):
    return p[0]*q[1] - q[0]*p[1]


def corners(x, y):
    if cross(x, y) < 0:
        x, y = y, x
    return (x, y, scale(x, -1), scale(y, -1))


def hausdorff(q, e):
    pairwise = [[(x-a)**2 + (y-b)**2 for a, b in e] for x, y in q]
    return max(max(map(min, pairwise)), max(map(min, zip(*pairwise)))).sqrt()


def constants(n):
    t = PI / n
    c, s = direction(t)
    C, S = direction(2*t*((n+4)//8))
    L = C + HALF/C
    U, V = s*S/(c*L), s*C/L
    h = 1 - s*U/2 + U*V/4
    return t, c, s, L, U, V, s*min(c*C, S)/(2*c*h)


def audit(n, rng):
    t, c, s, L, U, V, gamma = constants(n)
    polygon = [direction(2*k*t) for k in range(n)]
    normals = [direction((2*k+1)*t) for k in range(n)]

    def chart(a, b):
        return corners((1-s*U*a, c*U*a), (-V*b, c))

    def edge_point(k, fraction):
        x, y = polygon[k % n], polygon[(k+1) % n]
        return tuple(v + fraction*(w-v) for v, w in zip(x, y))

    def ray(angle):
        x, y = direction(angle)
        support = max(a*x + b*y for a, b in normals)
        return scale((x, y), c/support)

    def orbit(base, reflections):
        reflected = tuple((x,-y) for x,y in reversed(base))
        return [tuple(rotate(p, r) for p in shape)
                for shape in ([base, reflected] if reflections else [base])
                for r in polygon[:n//2]]

    A = corners((D(1), ZERO), (ZERO, c))
    B = corners((1/L, c/L), (-1/L, c/L))
    # A and B have horizontal reflection symmetry. A half-turn fixes all sets.
    family = orbit(A, False) + orbit(B, False)
    stars = orbit(chart(HALF, HALF), True)

    def slack(q, dilation):
        # q is counterclockwise. Dividing edge vectors by the positive
        # dilation preserves the sign of each side test, even near collapse.
        area = D("Infinity")
        for p, r in zip(q, q[1:] + q[:1]):
            side = subtract(r, p)
            origin = scale(p, dilation)
            area = min(area, min(cross(side, subtract(z, origin)) for z in polygon))
        return area

    count = 0

    def check(q, expectation=None):
        nonlocal count
        count += 1
        radius = min(hausdorff(q, e) for e in family)
        trial = L + gamma*radius
        margin = slack(q, trial)
        assert margin <= TOL, (n, q, radius, margin)
        if abs(margin) <= TOL:
            if radius <= TOL:
                outcome = "optimizer"
            else:
                assert min(hausdorff(q, star) for star in stars) < TOL, (n,q)
                assert abs(radius - max(U,V)/2) < TOL
                outcome = "midpoint"
            # Confirm genuine contact by bracketing the containing dilation.
            assert slack(q, trial - D("1e-65")) < -TOL
            assert slack(q, trial + D("1e-65")) > TOL
        else:
            assert radius > TOL
            outcome = "strict"
        assert expectation in (None, outcome), (n, expectation, outcome, q)

    for q in family + stars:
        for x,y in q:
            assert abs(max(a*x+b*y for a,b in normals) - c) < TOL
    for q in family:
        check(q, "optimizer")
        for r, v in [(1, 1-D("1e-38")), (1-D("1e-38"), 1)]:
            assert slack(corners(scale(q[0], r), scale(q[1], v)), L) < -TOL
    for q in stars:
        check(q, "midpoint")

    # Sweep every relative edge position, including repeated incident-edge
    # descriptions at polygon vertices. Exclude exactly the collinear pairs.
    mesh = [D(i)/4 for i in range(5)]
    for k in range(n):
        for f in mesh:
            for g in mesh:
                if (k+g-f) % (n//2):
                    check(corners(edge_point(0, f), edge_point(k, g)))
        f, g = (D(rng.randrange(1, 2**40))/2**40 for _ in range(2))
        check(corners(edge_point(0, f), edge_point(k, g)))

    # Perturb critical points in all eight coordinate directions. At u=0
    # negative u continues onto the incident edge by reflection about x-axis.
    for z in (ZERO, HALF, D(1)):
        for perturb in (D("1e-12"), D("1e-42")):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if i == j == 0:
                        continue
                    a, b = z+i*perturb, z+j*perturb
                    x, y = chart(abs(a), b)[:2]
                    if a < 0:
                        x = x[0], -x[1]
                    check(corners(x, y), "strict")

    # Work in polar angles independently of the adjacent-edge chart.
    for theta in (ZERO, t, 3*t/2):
        for sign in (-1, 1):
            for offset in (-D("1e-39"), ZERO, D("1e-39")):
                q = corners(ray(theta), ray(theta+PI/2+sign*t*(1+offset)))
                check(q, "strict")
                if offset >= 0:
                    assert slack(q, (2*(1+s)).sqrt()) <= TOL
        for almost_collinear in (D("1e-40"), PI-D("1e-40")):
            check(corners(ray(theta), ray(theta+almost_collinear)), "strict")

    # Independent containment test along the entire family of sampled
    # diagonal parameters where the manuscript asserts exact interpolation.
    for i in range(33):
        z = D(i)/32
        q = chart(z, z)
        K = V*direction(2*t*((n+4)//8))[1]
        trial = L + K*s*z*(1-z)/cross(q[0],q[1])
        assert abs(slack(q, trial)) < TOL
    return count


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 90
        rng = Random(496228)
        sizes = (10, 14, 18, 22, 26, 30)
        count = sum(audit(n, rng) for n in sizes)
        target = 1/(2*D(2).sqrt())
        for n in (10**12+2, 10**12+6, 10**24+2, 10**24+6):
            t, *_, gamma = constants(n)
            assert abs(gamma/t - target) < t
    print(f"PASS: {count} direct geometric tests, 90-digit arithmetic, "
          "198 segment contacts, 4 large-n limit checks.")
