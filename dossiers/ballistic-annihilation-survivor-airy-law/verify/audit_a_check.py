"""Independent audit. Run with python verify/audit_a_check.py (standard library).

Integrate finite collision histories over exponential gaps with exact rational
volumes. Test absolute rare-event probabilities with an undifferentiated
Cauchy integral and a positive Bessel integral independent of the Airy contour.
"""

import cmath
import math
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache


def clip(vertices, volume, normal):
    """Keep normal . x >= 0. Return simplices with their relative volumes."""
    heights = [sum(a*b for a, b in zip(normal, v)) for v in vertices]
    if min(heights) >= 0:
        yield vertices, volume
        return
    if max(heights) <= 0:
        return
    lo, hi = heights.index(min(heights)), heights.index(max(heights))
    fraction = -heights[lo] / (heights[hi] - heights[lo])
    cut = tuple(a + fraction*(b-a) for a, b in zip(vertices[lo], vertices[hi]))
    # Subdividing an edge divides the determinant in the edge-length ratio.
    for endpoint, share in ((hi, fraction), (lo, 1-fraction)):
        child = vertices.copy()
        child[endpoint] = cut
        yield from clip(child, volume*share, normal)


def history_law(speeds):
    """Absolute meeting times are linear in the original gaps at every stage."""
    size = len(speeds)
    result = Counter()

    def visit(alive, regions):
        events = []
        for i, j in zip(alive, alive[1:]):
            if speeds[i] > speeds[j]:
                time = tuple(Q(int(i <= g < j), speeds[i]-speeds[j])
                             for g in range(size-1))
                events.append((i, j, time))
        if not events:
            key = tuple(sum(speeds[i] == v for i in alive) for v in (-1, 0, 1))
            result[key] += sum(vol for _, vol in regions)
            return
        for i, j, time in events:
            kept = regions
            for other_i, _, other_time in events:
                if i != other_i:
                    normal = tuple(b-a for a, b in zip(time, other_time))
                    kept = [part for vs, vol in kept for part in clip(vs, vol, normal)]
            if kept:
                visit([h for h in alive if h != i and h != j], kept)

    # Normalized iid exponential spacings are uniform on the unit simplex.
    # At n=0,1 there is no event or geometric cut.
    simplex = [tuple(Q(i == j) for i in range(size-1)) for j in range(size-1)]
    visit(list(range(size)), [(simplex, Q(1))])
    assert sum(result.values()) == 1, (speeds, result)
    return result


def predicted_law(size, p):
    """Truncated series in z. Evaluate (3) without Lagrange inversion."""
    limit = size+1
    zero = [Q(0)] * (limit+1)
    one = [Q(1)] + zero[1:]

    def mul(a, b):
        return [sum(a[i]*b[h-i] for i in range(h+1)) for h in range(limit+1)]

    f = zero.copy()
    for h in range(1, limit+1):
        square = mul(f, f)
        f[h] = ((1-p)*int(h == 1) + (1+2*p)*square[h-1]
                - p*mul(square, square)[h-1])/2
    square = mul(f, f)
    g = zero.copy()
    for h in range(1, limit+1):
        g[h] = (2*p*f[h] + p*sum(square[i]*g[h-i] for i in range(1, h+1)))/(1-p)

    def powers(a):
        out = [one]
        for _ in range(limit):
            out.append(mul(out[-1], a))
        return out

    fp, gp = powers(f), powers(g)
    law = {}
    for left, still, right in product(range(size+1), repeat=3):
        d = left+right
        if d+still <= size:
            mass = sum(a*b for a, b in zip(fp[d], reversed(gp[still+1])))/p
            if mass:
                law[left, still, right] = mass
    return law


def small_systems():
    for n in range(7):
        by_still = [Counter() for _ in range(n+1)]
        for speeds in product((-1, 0, 1), repeat=n):
            by_still[speeds.count(0)].update(history_law(speeds))
        # Both event weights are evaluated at parameters on both sides of 1/4.
        for p in (Q(1, 11), Q(1, 4), Q(1, 2), Q(7, 8)):
            law = Counter()
            for h, row in enumerate(by_still):
                weight = p**h*((1-p)/2)**(n-h)
                for counts, volume in row.items():
                    law[counts] += weight*volume
            assert law == predicted_law(n, p), (n, p)
        print(f"Exact Poisson law agrees for n={n}", flush=True)


def check_later_side():
    # For ++0-, the second + reaches 0 first whenever its adjacent gap
    # is shorter than the gap on the right. The first + then kills the -.
    # In isolation that - survives. The strict gap inequality has mass 1/2.
    assert history_law((1, 1, 0, -1)) == {(0, 0, 0): Q(1, 2), (0, 0, 2): Q(1, 2)}
    assert history_law((-1,)) == {(1, 0, 0): 1}
    print("Counterexample to unconditional later-side isolation confirmed for ++0-.")


def log1p_complex(z):
    return complex(math.log1p(2*z.real + abs(z)**2)/2,
                   math.atan2(z.imag, 1+z.real))


def contour_ratio(n, k, lam, width, panels, shift):
    """Cancel the common Airy factor between opposite compositions at fixed k.

    Apply Simpson quadrature to the exact residue. Use factored polynomials
    and scale out the common real exponent before exponentiating.
    """
    m = n**(1/3)
    delta = lam/m
    p = 0.25 + delta
    alpha = 4*lam/3
    b = math.sqrt(2*k/(3*m)+alpha*alpha)
    t = alpha+b+shift/math.sqrt(b)
    low = 1 if (k-n) % 2 == 0 else 2
    high = k//2 - (k//2-low) % 2

    def factors(y):
        w = complex(t, y)/m
        h = complex(math.expm1(-w.real)*math.cos(w.imag)-2*math.sin(w.imag/2)**2,
                    -math.exp(-w.real)*math.sin(w.imag))
        u = 1+h
        # B-1=(1-u)^2 [1-p(1+u)^2]/(2u).
        phase = (n+1)*log1p_complex(h*h*(-4*delta-p*h*(4+h))/(2*u))-k*w
        # log(G/u^2) with the critical tilt 8*delta removed.
        g = (math.log1p(4*delta)-math.log1p(-4*delta)-8*delta
             - log1p_complex(h*(-4*delta-p*h*(3+h))/(1-2*p)))
        return phase, g, (1-p+p*u*u)/(1-p-p*u*u)

    offset = factors(0)[0].real
    sums = [[], []]
    for i in range(panels+1):
        y = width*i/(panels*math.sqrt(b))
        phase, g, derivative = factors(y)
        weight = 1 if i in (0, panels) else 2 if i % 2 == 0 else 4
        for values, j in zip(sums, (low, high)):
            integrand = (k-2*j+j*derivative)*cmath.exp(phase-offset+j*g)
            values.append(weight*integrand.real)
    ratio = math.fsum(sums[1])/math.fsum(sums[0])
    return ratio, math.exp((high-low)*k/n)


def sharpness():
    for n in (10**12, 10**24+1):
        k = math.isqrt(n)
        for lam in (-0.5, 0.0, 0.5):
            ratio, limit = contour_ratio(n, k, lam, 9, 240, -0.3)
            repeat, _ = contour_ratio(n, k, lam, 12, 640, 0.4)
            assert abs(ratio/repeat-1) < 2e-7, (n, lam, ratio, repeat)
            error = abs(ratio/limit-1)
            assert error < (0.25 if n == 10**12 else 0.035), (n, lam, error)
            print(f"n={n} lambda={lam:+.1f} composition ratio={ratio:.7f}"
                  f" predicted={limit:.7f}", flush=True)


def simpson(function, upper, panels):
    step = upper / panels
    terms = [function(0), function(upper)]
    for i in range(1, panels):
        terms.append((4 if i % 2 else 2) * function(i * step))
    return step * math.fsum(terms) / 3


def log_airy_positive(h):
    """Ai(h) = sqrt(h/3) K_{1/3}(z)/pi, where z = 2 h^(3/2)/3."""
    z = 2 * h**1.5 / 3
    scale = math.sqrt(max(1, z))
    upper = 2 * scale * math.asinh(math.sqrt(60 / (2*z)))

    def integrand(u):
        t = u / scale
        return math.exp(-2*z*math.sinh(t/2)**2) * math.cosh(t/3)

    integral = simpson(integrand, upper, 512) / scale
    return math.log(math.sqrt(h/3) * integral / math.pi) - z


def absolute_ratio(n, k, j, lam, width, panels, shift):
    """Coefficient divided by (1), using z=u/phi(u) directly in Cauchy's formula.

    This version never differentiates H. Its Jacobian is
    1-u*phi'/phi = (1-u^2)(1-p-3*p*u^2)/(2*phi).
    """
    assert 1 <= j <= k//2 and (k-j-1-n) % 2 == 0
    m = n**(1/3)
    delta = lam / m
    p = 0.25 + delta
    x = k / m
    c = (2/3)**(1/3)
    h = c * (x + 8*lam**2/3)
    log_airy = math.log(c) - 64*lam**3/27 - 4*lam*x/3 + log_airy_positive(h)
    log_base = math.log(8*k/m**4) + log_airy + k*(j-k/6)/n
    b = max(1, math.sqrt(2*x/3 + (4*lam/3)**2))
    t = 4*lam/3 + b + shift/math.sqrt(b)
    log_g0 = math.log1p(4*delta) - math.log1p(-4*delta)

    def integrand(s):
        w = complex(t, s/math.sqrt(b)) / m
        # Form u-1 and u^2-1 before rounding u to working precision.
        inc = complex(math.expm1(-w.real)*math.cos(w.imag) - 2*math.sin(w.imag/2)**2,
                      -math.exp(-w.real)*math.sin(w.imag))
        u = 1+inc
        square_inc = inc*(2+inc)
        b_inc = inc**2 * (-4*delta-p*inc*(4+inc)) / (2*u)
        jacobian = square_inc * (4*delta+3*p*square_inc) / (2*u*(1+b_inc))
        log_weight = ((n+1)*log1p_complex(b_inc) - (k-j)*w
                      + j*((log_g0-8*delta)-log1p_complex(-p*square_inc/(1-2*p))))
        return (jacobian * cmath.exp(log_weight-log_base)).real

    return 2*simpson(integrand, width, panels) / (math.pi*p*m*math.sqrt(b))


def check_absolute_probabilities():
    # Minimal counts of both parities, the b=1 transition, and two distinct
    # square-root radii. Keeping the common factors tests the quartic term.
    cases = [
        (10**12, 2, 1, -2.0),
        (10**12 + 1, 3, 1, 0.0),
        (10**12, 15000, 7499, 0.0),
        (10**24, 10**12, 1, 0.0),
        (10**24, 10**12, 10**12//2-1, 0.0),
        (10**24 + 1, 2*10**12, 2, -0.5),
        (10**24 + 1, 2*10**12, 10**12, 0.5),
    ]
    for n, k, j, lam in cases:
        ratio = absolute_ratio(n, k, j, lam, 9, 384, 0.15)
        repeat = absolute_ratio(n, k, j, lam, 12, 768, 0.45)
        assert abs(ratio-repeat) < 3e-7, (n, k, j, lam, ratio, repeat)
        assert abs(ratio-1) < 0.08, (n, k, j, lam, ratio)
        print(f"n={n} k={k} j={j} lambda={lam:+g} absolute ratio={ratio:.8f}")


@lru_cache(maxsize=None)
def merge_survivors(left, right):
    """Two velocity-sorted lists have at most one adjacent inversion."""
    i, j = len(left), 0
    while i and j < len(right) and left[i-1] > right[j]:
        i -= 1
        j += 1
    return left[:i] + right[j:]


def largest_gap_check(max_size, moving_weight, still_weight):
    """Compute the law from collision dynamics without any block recursions.

    Permute the gaps 1,4,16,... uniformly. Each subinterval finishes its
    internal collisions by its initial span. That span is less than one
    third of the separating largest gap, and closing speed is at most two.
    On merging the two finished subintervals only their facing endpoints
    can collide. Conditional on the largest gap's index, the two relative
    gap orders are independent uniform permutations. Corollary 2 of
    Haslegrave--Tournier identifies this survivor law with the Poisson one.
    """
    total = 2 * moving_weight + still_weight
    p = Q(still_weight, total)
    laws = [{(): 1}, {(-1,): moving_weight, (0,): still_weight, (1,): moving_weight}]
    for size in range(2, max_size + 1):
        counts = Counter()
        for split in range(1, size):
            interleavings = math.comb(size - 2, split - 1)
            for left, left_count in laws[split].items():
                weight = interleavings * left_count
                for right, right_count in laws[size-split].items():
                    counts[merge_survivors(left, right)] += weight * right_count
        laws.append(counts)
    for size, counts in enumerate(laws):
        denominator = math.factorial(max(0, size-1)) * total**size
        assert sum(counts.values()) == denominator
        exact = {tuple(word.count(v) for v in (-1, 0, 1)): Q(count, denominator)
                 for word, count in counts.items()}
        assert exact == predicted_law(size, p), (size, p)
    print(f"Largest-gap enumeration agrees at every size 0..{max_size}, p={p}.")


def density_mass(lam, upper, panels):
    """Integrate the proposed density over u+2v+w <= upper.

    For fixed x=u+2v+w and v, the available interval in u has length
    x-2v. Integrate (x-2v)*exp(8*lam*v) exactly for v in [0,x/2].
    The resulting test uses no lattice coefficients or contour estimates.
    """
    c = (2/3)**(1/3)

    def integrand(x):
        if x == 0:
            return 0.0
        z = 4*lam*x
        shell = x*x/4 if z == 0 else (x*x/2)*(math.expm1(z)-z)/(z*z)
        log_a = math.log(c) - 64*lam**3/27 - z/3 + log_airy_positive(c*(x+8*lam**2/3))
        return 4*x*shell*math.exp(log_a)

    return simpson(integrand, upper, panels)


def check_new_audit():
    for moving, still in ((3, 1), (3, 2), (1, 5)):
        largest_gap_check(15, moving, still)
    for lam in (-1.0, 0.0, 1.0):
        mass = density_mass(lam, 72, 2304)
        refined = density_mass(lam, 96, 6144)
        assert abs(mass-refined) < 3e-7 and abs(refined-1) < 3e-8, (lam, mass, refined)
        print(f"Continuum mass at lambda={lam:+g}: {refined:.10f}")


if __name__ == "__main__":
    check_new_audit()
    check_later_side()
    small_systems()
    sharpness()
    check_absolute_probabilities()
