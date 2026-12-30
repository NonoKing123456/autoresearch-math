"""Independent exact audit of the row, block, interval, and equality arguments."""

from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb
from random import Random


def controls(values):
    """Recover Bernstein coefficients from exact, equally spaced samples."""
    n = len(values) - 1
    rows = []
    for i, value in enumerate(values):
        x = Q(i, n)
        rows.append([comb(n, j) * x**j * (1-x)**(n-j) for j in range(n+1)] + [value])
    for j in range(n+1):
        pivot = next(i for i in range(j, n+1) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        rows[j] = [v / rows[j][j] for v in rows[j]]
        for i in range(n+1):
            if i != j:
                factor = rows[i][j]
                rows[i] = [a - factor*b for a, b in zip(rows[i], rows[j])]
    return [row[-1] for row in rows]


def certify_rectangle(slack, d_range, e_range, depth=0):
    """Certify a polynomial of bidegree at most (2,4) on a closed box."""
    left, right = d_range
    low, high = e_range
    rows = []
    for i in range(3):
        d = left + (right-left)*Q(i, 2)
        rows.append(controls([slack(d, low+(high-low)*Q(j, 4)) for j in range(5)]))
    if all(min(controls(column)) > 0 for column in zip(*rows)):
        return  # The tensor Bernstein basis is nonnegative and sums to one.
    assert depth < 10, (d_range, e_range)
    mid = (low+high)/2
    for part in [(low, mid), (mid, high)]:
        certify_rectangle(slack, d_range, part, depth+1)


def check_scalar_bounds():
    def row_slack(_, z):
        denom = 1+z*z
        largest = 2/denom
        second = (1+z)**2/(2*denom)
        mass = Q(53, 25)-largest/2
        return denom**2 * (Q(73, 20)-mass*largest-(3-mass)*second)

    certify_rectangle(row_slack, (0, 1), (Q(0), Q(1)))
    rows = [(9, 14, 100, 300, 773), (14, 19, 80, 250, 772),
            (19, 24, 55, 220, 771), (24, 30, 35, 195, 772),
            (30, 36, 19, 175, 772), (36, 42, 10, 160, 772),
            (42, 60, 0, 145, 773), (60, 88, 0, 125, 773)]
    previous = Q(9, 100)
    for row in rows:
        left, right, theta, k, target = (Q(v, 100) for v in row)
        assert left == previous < right and 0 <= theta <= 1
        assert target > 6 and (target-6)**2 < 3 and k > 0
        assert not theta or 10*right < 6
        g = 49*theta/(6-10*right) if theta else 0

        def slack(d, e):
            # Start at (11)-(13). Take the tangent to the radical and
            # maximize the quadratic in m over the whole real line.
            weight = 2+k*(1+e)
            center = (d+e)/3
            y_center = d-center**2-(d-center)**2/2-(1-center)*e
            at_center = (6-4*d+2*d*d + ((3-d)/2+3/(4*k))*(1+e)
                         + weight*y_center + theta*(center-3*(d-e)/2)
                         + g*e*(d-e))
            # The linear and quadratic coefficients in m-center are
            # theta and -3*weight/2. Clearing weight gives bidegree (2,4).
            return weight*(target-at_center)-theta**2/6

        certify_rectangle(slack, (left, right), (Q(0), right))
        previous = right
    assert previous == Q(22, 25)


# All complex calculations below use small Gaussian integers. Even the
# squared norms and intermediate products are smaller than 2**53.
def add(a, b, factor=1):
    return [[x+factor*y for x, y in zip(u, v)] for u, v in zip(a, b)]


def scale(a, k):
    return [[k*x for x in row] for row in a]


def mul(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def bracket(a, b):
    return add(mul(a, b), mul(b, a), -1)


def inner(a, b):
    return int(sum((x.conjugate()*y).real for u, v in zip(a, b) for x, y in zip(u, v)))


def diagonal(entries):
    return [[x if i == j else 0 for j in range(len(entries))] for i, x in enumerate(entries)]


def edge(n, i, j, phase):
    a = diagonal([0]*n)
    a[i][j], a[j][i] = phase, phase.conjugate()
    return a


PAULI = [edge(2, 0, 1, 1), edge(2, 0, 1, 1j), diagonal([1, -1])]
ZERO = diagonal([0, 0])


def check_pauli_quartic():
    # Compare every coefficient of (6) in the eight real entries of Z.
    # Polarization recovers each quadratic form inside a square.
    axes = []
    for i, j, phase in product(range(2), range(2), (1, 1j)):
        z = diagonal([0, 0])
        z[i][j] = phase
        axes.append(z)

    def coefficients(z):
        left = [mul(h, z) for h in PAULI]
        right = [mul(z, h) for h in PAULI]
        return ([inner(a, z) for a in left]
                + [inner(a, b) for a in left for b in right] + [inner(z, z)])

    forms = [dict() for _ in range(13)]
    values = [coefficients(v) for v in axes]
    for i, v in enumerate(axes):
        for form, c in zip(forms, values[i]):
            form[i, i] = c
        for j in range(i):
            for form, whole, x, y in zip(forms, coefficients(add(v, axes[j])), values[i], values[j]):
                form[j, i] = whole-x-y
    quartic = Counter()
    # Multiply (6) by four to use unnormalized Pauli matrices.
    for factor, form in zip([2]*3 + [1]*9 + [-3], forms):
        for u, a in form.items():
            for v, b in form.items():
                quartic[tuple(sorted(u+v))] += factor*a*b
    assert all(c == 0 for c in quartic.values()) and len(quartic) == comb(11, 4)


def blocks(top, w, bottom):
    adjoint = [[z.conjugate() for z in col] for col in zip(*w)]
    return [a+b for a, b in zip(top+adjoint, w+bottom)]


def energy(frame):
    brackets = [bracket(a, b) for a, b in combinations(frame, 2)]
    return sum(inner(c, c) for c in brackets)


def check_block_cancellation():
    # Use W_i = Z_i/sqrt(2) as the raw off-diagonal block. The identity
    # preceding (6) only needs orthogonal p_i and stationarity. Vary all
    # residual coordinates freely to expose sign or factor errors.
    random = Random(15673)
    for _ in range(128):
        p = [scale(PAULI[0], random.randint(-3, 3)),
             scale(PAULI[1], random.randint(-3, 3)), PAULI[2], ZERO]
        w = [[[complex(random.randint(-3, 3), random.randint(-3, 3))
               for _ in range(2)] for _ in range(2)] for _ in p]
        w[2] = scale(mul(p[2], add(mul(p[0], w[0]), mul(p[1], w[1]))), -1)
        assert add(add(mul(p[0], w[0]), mul(p[1], w[1])), mul(p[2], w[2])) == ZERO
        pure, residual, full = [], [], []
        interaction = 0
        for h, off in zip(p, w):
            half_t = random.randint(-3, 3)
            q = ZERO
            for sigma in PAULI:
                q = add(q, sigma, random.randint(-3, 3))
            scalar = diagonal([half_t]*2)
            pure.append(blocks(h, ZERO, ZERO))
            residual.append(blocks(scalar, off, add(q, scalar, -1)))
            full.append(add(pure[-1], residual[-1]))
            for z in w:
                interaction += 4*inner(mul(h, z), add(scale(z, 2*half_t), mul(z, q), -1))
        lengths = [inner(h, h) for h in p]
        masses = [inner(z, z) for z in w]
        cross = sum(lengths)*sum(masses)-4*sum(a*b for a, b in zip(lengths, masses))
        assert energy(full)-energy(pure)-energy(residual) == cross+interaction


def check_equality_spectrum():
    triple = [edge(4, 0, 1, 1), edge(4, 0, 1, 1j), edge(4, 0, 2, 1)]
    assert energy(triple) == 12  # The three normalized vectors contribute 3.
    assert add(mul(triple[0], triple[0]), mul(triple[2], triple[2])) == diagonal([2, 1, 1, 0])

    def twice_operator(h):
        result = diagonal([0]*4)
        for a in triple:
            result = add(result, bracket(a, bracket(a, h)))
        return result

    # x +/- sqrt(3)*y are the diagonal eigenvectors with eigenvalues
    # 3 +/- sqrt(3) for the normalized triple. The plus vector is sqrt(12)*D.
    x = diagonal([1, -2, 1, 0])
    y = diagonal([1, 0, -1, 0])
    assert (inner(x, x), inner(x, y), inner(y, y)) == (6, 0, 2)
    assert twice_operator(x) == add(scale(x, 6), y, 6)
    assert twice_operator(y) == add(scale(x, 2), y, 6)
    assert twice_operator(diagonal([1, 1, 1, -3])) == diagonal([0]*4)
    for i, j in combinations(range(4), 2):
        for phase in (1, 1j):
            h = edge(4, i, j, phase)
            image = twice_operator(h)
            eigenvalue, remainder = divmod(inner(h, image), inner(h, h))
            assert remainder == 0 and image == scale(h, eigenvalue)
            assert 0 <= eigenvalue <= 6  # Half this eigenvalue is at most 3.


if __name__ == "__main__":
    check_scalar_bounds()
    check_pauli_quartic()
    check_block_cancellation()
    check_equality_spectrum()
    print("Passed: cubic-trace row, eight closed interval certificates, all 330 Pauli quartic coefficients,")
    print("128 stationary block expansions, fixed-triple spectrum, and common kernel.")
