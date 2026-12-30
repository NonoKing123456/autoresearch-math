"""Independent audit of PROOF_NOTE.md. Run with python verify/audit_a_check.py.

The upper tests use exact rational FW trajectories. The lower tests use
120-digit geometric moments on the full infinite coordinate range.
"""

from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from functools import lru_cache
from random import Random


def norm2(vector):
    return sum(x * x for x in vector)


def check_upper():
    rng = Random(53812)
    radius = F(1, 4)  # The four-dimensional box has diameter exactly one.
    for case in range(32):
        curvature = [F(rng.randrange(5), 4) for _ in range(4)]
        linear = [F(rng.randrange(-4, 5), 16) for _ in range(4)]
        if case < 4:
            curvature = [[0] * 4, [1] * 4, [0] * 4, [1] * 4][case]
            linear = [[0] * 4, [0] * 4, [10**6] * 4, [radius] * 4][case]
        optimum = [max(-radius, min(radius, -F(b) / c)) if c else
                   (-radius if b > 0 else radius) for b, c in zip(linear, curvature)]

        def value(point):
            return sum(c * x*x * F(1, 2) + b*x for x, b, c in zip(point, linear, curvature))

        x = [radius * F(rng.randrange(-4, 5), 4) for _ in curvature]
        vertices = []
        positive = penalty = previous_variance = F(0)
        for i in range(1, 23):
            grad = [c*t + b for c, t, b in zip(curvature, x, linear)]
            vertex = [(-radius if g > 0 else radius) if g else
                      rng.choice([-radius, F(0), radius]) for g in grad]
            vertices.append(vertex)
            y = [s - t for s, t in zip(vertex, x)]
            weight = F(i, i + 1)
            positive += weight * norm2(y)
            # For a diagonal quadratic the scaled gradient difference is C y.
            penalty += weight * norm2([(1-c)*v for c, v in zip(curvature, y)])
            penalty += F(i, 2) * norm2([c*(t-opt) for c, t, opt in zip(curvature, x, optimum)])
            x = [t + F(2, i+1)*v for t, v in zip(x, y)]
            mass = i*(i+1)//2
            assert mass * (value(x) - value(optimum)) <= positive - penalty
            variance = sum(k * norm2([s-t for s, t in zip(old, x)])
                           for k, old in enumerate(vertices, 1)) / mass
            assert 0 <= variance <= F(1, 2)
            if i > 1:
                assert weight * norm2(y) == F(mass, i-1)*variance - F(i, 2)*previous_variance
            previous_variance = variance
    print("704 exact FW prefixes passed the gap and variance checks")


getcontext().prec = 120
lam = D(2).sqrt()
half = D("0.5")
d = D("0.25")


def geometric_moment(first, last, slope):
    """Sum l^2 exp(slope*(l-anchor)) and return the anchor at the large end."""
    if not slope:
        assert last is not None
        def squares(n):
            return D(n*(n+1)*(2*n+1)//6)
        return squares(last) - squares(first-1), first
    if slope > 0:
        assert last is not None
        anchor, step = last, -1
    else:
        anchor, step = first, 1
    q = (-abs(slope)).exp()
    den = 1 - q

    def tail(a):
        return D(a*a)/den + 2*a*step*q/den**2 + q*(1+q)/den**3

    total = tail(anchor)
    if last is not None:
        count = last-first+1
        total -= (-abs(slope)*count).exp() * tail(anchor + step*count)
    return total, anchor


@lru_cache(maxsize=None)
def inner(i, j, b, second_is_x):
    """Compute <G_i,X_j> or <G_i,G_j> by splitting at the two cutoff indices."""
    indices = [i] if second_is_x else [i, j]
    rates = [lam / D(k).sqrt() for k in indices]
    starts = sorted({1, i+1, j+1})
    total = D(0)
    for first, last in zip(starts, [s-1 for s in starts[1:]] + [None]):
        if second_is_x and first > j:
            break
        signs = [1 if first <= k else -1 for k in indices]
        slope = sum(sign*rate for sign, rate in zip(signs, rates))
        moment, anchor = geometric_moment(first, last, slope)
        exponent = -sum(rate * abs(D(anchor-k)-half) for k, rate in zip(indices, rates))
        product = exponent.exp() * moment
        for k, sign in zip(indices, signs):
            product *= sign*half + b/D(k).sqrt()
        total += product
    return 2*total / (i*(i+1)*j*(j+1))


@lru_cache(maxsize=None)
def normal(i, b):
    s = inner(i, i, b, True) - inner(i, i, b, False)
    assert s > 0
    return 2*s / (d + (d*d+4*s).sqrt())


def margin(i, j, b):
    alpha = normal(i, b)
    # <p_i,r_i> = d alpha_i. A positive margin certifies the support plane.
    return alpha*(d+normal(j, b)) - inner(i, j, b, True) + inner(i, j, b, False)


def coord_score(i, l, b):
    factor = (half if l <= i else -half) + b/D(i).sqrt()
    t = abs(D(l-i)-half) / D(i).sqrt()
    return l * factor * (-lam*t).exp() / (i*(i+1))


def check_moment_implementation(b):
    # Direct coordinate products on small indices check the summation code.
    for i, j in [(3, 3), (3, 12), (12, 3), (15, 16)]:
        for second_is_x in (False, True):
            direct = D(0)
            for l in range(1, 400):
                second = (D(l * (l <= j)) / (j*(j+1)) if second_is_x
                          else coord_score(j, l, b))
                direct += 2*coord_score(i, l, b)*second
            assert abs(inner(i, j, b, second_is_x) - direct) < D("1e-50")


def check_lower():
    base = D(9)/(16*lam)
    check_moment_implementation(base)
    i = 10**16
    root = D(i).sqrt()
    for delta in [D("0.0000001"), D("0.08"), lam/8-D("0.0000001")]:
        b = base+delta
        shifts = [-7, -2, -1, 1, 2, 7]
        for m in shifts:
            scaled = margin(i, i+m, b) * i*i*root/2
            predicted = m*(13/(16*lam)-b) + lam*m*m/8
            assert scaled > 0 and abs(scaled-predicted) < D("1e-7")*m*m
        for j in [10**5, i//3, 2*i//3, i-10**10, i-10**8, i-10**4,
                  i+10**4, i+10**8, i+10**10, 3*i, 10**20]:
            assert margin(i, j, b) > 0, (i, j, delta)
        # Check the two independently contributing terms in the final constant.
        height_term = (half - (i+1)*(-coord_score(i, i+1, b) + d*normal(i, b))) * root
        terminal_term = (inner(i, i, b, False) + normal(i, b)**2)*i*root/2
        assert abs(4*height_term-terminal_term - (lam+4*delta)) < D("1e-6")
        print(f"delta={float(delta):.9f}, scaled j=i-1 margin="
              f"{float(margin(i, i-1, b)*i*i*root/2):.10f}")

    # Negative control just beyond the admissible endpoint reverses the sign.
    assert margin(i, i-1, base-D("0.0000001")) < 0

    # Both sides of the height switch, including exact and nonintegral cutoffs.
    for n in (10**12-1, 10**12, 10**12+1):
        cut = 10**9 + int(n > 10**12)
        assert (cut-1)**4 < n**3 <= cut**4
        b = base + D("0.01")
        states = [4096, cut-2, cut-1, cut, cut+1, n-2, n-1]
        def q(k):
            return d*normal(k, b) if k**4 >= n**3 else D(0)
        for k in states:
            for j in states:
                score = coord_score(k, j+1, b) - coord_score(j, j+1, b) + q(j)
                assert score >= q(k) and (j != k or score == q(k))
    print("Projection regimes, negative control, oracle switch and gap coefficient passed")


if __name__ == "__main__":
    check_upper()
    check_lower()
