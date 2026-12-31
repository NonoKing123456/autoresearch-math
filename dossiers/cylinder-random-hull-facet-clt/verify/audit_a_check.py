"""Independent finite-cylinder and change-of-law checks. Run with plain Python."""

from decimal import Decimal, localcontext
from itertools import combinations


# The physical coordinates are these integers divided by 256. At scale a=4
# the plane x=240/256 has depth exactly 1 and center on the angular seam.
# The plane x=-192/256 has depth exactly 4 for its outward orientation.
UNIT = 256
SCALE = 4
SITES = (
    (240, 0, -117), (240, 44, 91), (240, -33, 187), (247, 14, -53),
    (-192, 0, 211), (-192, 93, -151), (-192, -49, 37), (-209, 77, 134),
    (31, 181, -214), (18, 19, 229), (-101, 42, -99),
)


def oriented_planes():
    for ids in combinations(range(len(SITES)), 3):
        p, q, r = (SITES[i] for i in ids)
        u, v, w = (j - i for i, j in zip(p, q))
        x, y, z = (j - i for i, j in zip(p, r))
        normal = (v*z - w*y, w*x - u*z, u*y - v*x)
        assert normal[:2] != (0, 0)
        generators = sum(1 << i for i in ids)
        for sign in (-1, 1):
            nx, ny, nz = (sign * t for t in normal)
            levels = [nx*x + ny*y + nz*z for x, y, z in SITES]
            offset = levels[ids[0]]
            assert sum(1 << i for i, h in enumerate(levels) if h == offset) == generators
            blockers = sum(1 << i for i, h in enumerate(levels) if h > offset)
            yield generators, blockers, nx, ny, nz, offset


def width_test(plane, radius):
    # For radius < a, the support level minus the maximum axial term
    # must exceed (1 - radius^2/a^2) times the horizontal normal length.
    # Both sign and squared magnitude are tested using exact integers.
    if radius == SCALE:
        return True
    _, _, nx, ny, nz, offset = plane
    lhs = SCALE**2 * (offset - UNIT * abs(nz))
    rhs_factor = UNIT * (SCALE**2 - radius**2)
    return lhs >= 0 and lhs**2 >= rhs_factor**2 * (nx**2 + ny**2)


def visible(mask, planes):
    return {i for i, (generators, blockers, *_) in planes
            if mask & generators == generators and mask & blockers == 0}


def check_layer():
    assert all(x*x + y*y < UNIT**2 and abs(z) < UNIT for x, y, z in SITES)
    planes = list(enumerate(oriented_planes()))
    total = 1 << len(SITES)
    for radius in range(1, SCALE + 1):
        layer = sum(1 << i for i, (x, y, _) in enumerate(SITES)
                    if SCALE**4 * (x*x + y*y) >= (UNIT * (SCALE**2 - radius**2))**2)
        eligible = [(i, plane) for i, plane in planes if width_test(plane, radius)]
        for _, (generators, blockers, *_) in eligible:
            assert (generators | blockers) & ~layer == 0
        for mask in range(total):
            faces = visible(mask, eligible)
            assert faces == visible(mask & layer, eligible)
            if radius == SCALE:
                count = mask.bit_count()
                if count <= 3:
                    assert len(faces) == (2 if count == 3 else 0)
                else:
                    vertices = 0
                    for i in faces:
                        vertices |= planes[i][1][0]
                    assert len(faces) == 2 * vertices.bit_count() - 4
        if radius in (1, 2):
            start = 0 if radius == 1 else 4
            triple = 7 << start
            outer, = visible(triple, eligible)
            assert planes[outer][1][0] == triple
            assert not width_test(planes[outer][1], radius - 1)
            assert outer not in visible(triple | (1 << (start + 3)), eligible)
    print(f"Layer locality and cutoff endpoints passed for {total} subsets at 4 cutoffs.")


def check_likelihood():
    # Compute the two mass functions separately. Sum B(k)^2/P(k) - 1
    # as a chi-square divergence, with zero binomial mass for k > n.
    tests = [(a, 1) for a in (2, 4, 8, 16)] + [(4, 3)]
    with localcontext() as ctx:
        ctx.prec = 65
        one = Decimal(1)
        tol = Decimal("1e-55")
        cases = 0
        for a, radius in tests:
            n = a**3
            p = one - (one - Decimal(radius**2)/a**2)**2
            mean = n*p
            bin_mass = (one-p)**n
            pois_mass = (-mean).exp()
            max_bound = (((mean + one/2)**2)/(2*n)).exp()
            mass = second = maximum = Decimal(0)
            for k in range(n + 1):
                ratio = bin_mass / pois_mass
                maximum = max(maximum, ratio)
                assert ratio <= max_bound
                mass += bin_mass
                second += bin_mass * ratio
                cases += 1
                if k < n:
                    bin_mass *= (n-k)*p / ((k+1)*(one-p))
                    pois_mass *= mean / (k+1)
            assert abs(mass-one) < tol
            assert one < second <= maximum + tol
        print(f"Poisson-to-binomial likelihood and second-moment bounds passed for {cases} count values.")


if __name__ == "__main__":
    check_layer()
    check_likelihood()
