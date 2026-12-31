"""Physical-domain corner tests and conformal Ritz tests with the standard library.

The corner tests integrate radial Robin modes on each smooth boundary piece
of a Lipschitz graph and measure the shifted form in an angular trial block.

On the exterior unit disk use z = c*(w + sum a_n w^(1-n)).
Dirichlet energy is conformally invariant, mass acquires |z'|^2, and
arclength acquires |z'|. Assemble all three directly. A negative second
shifted Ritz value is evidence for a deficit. Its magnitude is a trial-space
diagnostic, not a two-sided enclosure of the continuum eigenvalue.
"""

from cmath import exp as phase
from functools import lru_cache
from math import (copysign, cos, cosh, exp, fsum, gcd, hypot, isclose,
                  log1p, pi, sqrt)


def complex_sum(values):
    values = list(values)
    return complex(fsum(v.real for v in values), fsum(v.imag for v in values))


def boundary(terms, points):
    # |w^(1-n) - v^(1-n)| <= (n-1)|w-v| for exterior points.
    assert sum((n - 1) * abs(a) for n, a in terms) < 1
    samples = []
    for i in range(points):
        w = phase(2j * pi * i / points)
        z = w + sum(a * w**(1-n) for n, a in terms)
        derivative = 1 + sum((1-n)*a * w**(-n) for n, a in terms)
        samples.append((w, z, 1j*w*derivative))
    scale = points / fsum(abs(t) for _, _, t in samples)
    speeds, angles, first, second, norms = [], [], [], [], []
    for w, z, tangent in samples:
        speed = (tangent / z).imag
        assert speed > 0
        radius = abs(z) * scale
        u = radius - 1
        u_prime = (tangent / z).real * radius / speed
        direction = z.conjugate() / abs(z)
        speeds.append((w, abs(tangent)*scale))
        angles.append(speed)
        first.append(u * direction * speed)
        second.append(u * direction**2 * speed)
        norms.append((u*u + u_prime*u_prime) * speed)
    assert abs(fsum(angles)/points - 1) < 1e-12
    assert abs(complex_sum(first)/points) < 1e-12
    a2 = abs(complex_sum(second)/points)
    return scale, speeds, a2, a2 + fsum(norms)/points


@lru_cache(None)
def gauss_legendre(n):
    """Newton iteration on P_n for the two even quadrature orders used here."""
    assert n % 2 == 0
    rule = []
    for i in range(1, n//2 + 1):
        x = cos(pi * (i - 0.25)/(n + 0.5))
        for _ in range(20):
            prev, p = 1.0, x
            for j in range(2, n+1):
                prev, p = p, ((2*j-1)*x*p - (j-1)*prev)/j
            dp = n*(prev-x*p)/(1-x*x)
            step = p/dp
            if abs(step) < 2e-16:
                break
            x -= step
        else:
            raise ArithmeticError("Legendre root did not converge")
        weight = 2/((1-x*x)*dp*dp)
        rule.extend([(-x, weight), (x, weight)])
    assert abs(fsum(weight for _, weight in rule)-2) < 1e-14
    return sorted(rule)


def scaled_bessel(x, highest):
    # Integrate exp(x) K_0(x), exp(x) K_1(x) on the same trapezoid mesh.
    # Here 0.05 <= x <= 64. Use the forward recurrence for higher orders.
    y = [cosh(i/32) for i in range(353)]
    weights = [exp(-x*(v-1)) for v in y]
    weights[0] *= 0.5
    weights[-1] *= 0.5
    result = [fsum(weights)/32, fsum(w*v for w, v in zip(weights, y))/32]
    for m in range(1, highest):
        result.append(result[-2] + (2*m/x)*result[-1])
    return result


def robin_parameter(k):
    k0, k1 = scaled_bessel(k, 1)
    return 1 + k*k0/k1


@lru_cache(None)
def radial_data(k, max_mode, quadrature):
    # For each |m| store F_m and (1-1/r) F_m, with log-radius derivatives.
    base = scaled_bessel(k, max_mode)
    end = log1p(48/k)
    rows = []
    for node, weight in gauss_legendre(quadrature):
        r = exp((1+node)*end/2)
        values = scaled_bessel(k*r, max_mode)
        profiles = {}
        for m in range(max_mode+1):
            factor = exp(k*(1-r))/base[m]
            f = factor*values[m]
            df = -m*f - k*r*factor*values[abs(m-1)]
            profiles[m, 0] = (f, df)
            profiles[m, 1] = (f*(1-1/r), df*(1-1/r) + f/r)
        rows.append((r, weight*end/2, profiles))
    return rows


def eigenvalues(shifted, mass):
    """Reduce by Cholesky congruence, then apply unitary Jacobi rotations."""
    n = len(mass)
    indices = range(n)
    lower = [[0j]*n for _ in indices]
    for i in indices:
        for j in range(i+1):
            for matrix in (shifted, mass):
                assert abs(matrix[i][j] - matrix[j][i].conjugate()) < 2e-12
            pivot = mass[i][j] - sum(lower[i][l]*lower[j][l].conjugate()
                                     for l in range(j))
            if i == j:
                assert pivot.real > 0
                lower[i][j] = sqrt(pivot.real)
            else:
                lower[i][j] = pivot/lower[j][j]

    def solve(rhs):
        result = []
        for i in indices:
            result.append([(rhs[i][j] - sum(lower[i][l]*result[l][j]
                                            for l in range(i)))/lower[i][i]
                           for j in indices])
        return result

    # L^(-1) (L^(-1) shifted)^* has the desired ordinary eigenvalues.
    first = solve(shifted)
    h = solve([[first[j][i].conjugate() for j in indices] for i in indices])
    for _ in range(50):
        changed = False
        for p in indices:
            for q in range(p+1, n):
                off = abs(h[p][q])
                if off <= 1e-14:
                    continue
                changed = True
                # Phase the q column to make h[p,q] positive before rotating.
                unit = h[p][q].conjugate()/off
                a, d = h[p][p].real, h[q][q].real
                tau = (d-a)/(2*off)
                t = copysign(1, tau)/(abs(tau) + hypot(1, tau))
                c = 1/hypot(1, t)
                s = t*c
                for i in indices:
                    if i != p and i != q:
                        x, y = h[i][p], unit*h[i][q]
                        h[i][p], h[i][q] = c*x-s*y, s*x+c*y
                        h[p][i], h[q][i] = h[i][p].conjugate(), h[i][q].conjugate()
                h[p][p], h[q][q] = a-t*off, d+t*off
                h[p][q] = h[q][p] = 0j
        if not changed:
            return [h[i][i].real for i in indices]
    raise ArithmeticError("Jacobi iteration did not converge")


def ritz(k, terms, max_mode, quadrature):
    points = 1024
    scale, speeds, a2, delta = boundary(terms, points)
    b = robin_parameter(k)
    # Rotational symmetry splits the full trial space by angular residue.
    # For the disk each harmonic forms its own block.
    period = 0
    for n, _ in terms:
        period = gcd(period, n)
    period = period or 2*max_mode+1
    robin = {n: complex_sum(speed*w**(-n) for w, speed in speeds)/points
             for n in range(-2*max_mode, 2*max_mode+1) if n % period == 0}
    radial = []
    for r, weight, profiles in radial_data(k, max_mode, quadrature):
        # z' = sum c_n exp(-in theta). Convolve to get Fourier coefficients
        # of |z'|^2 exactly in angle, including all mixed phases.
        coeffs = [(0, scale)] + [(n, scale*(1-n)*a*r**(-n)) for n, a in terms]
        jac = {}
        for n, x in coeffs:
            for m, y in coeffs:
                jac[m-n] = jac.get(m-n, 0j) + x*y.conjugate()
        radial.append((weight, r*r, profiles, jac))

    def entry(left, right):
        i, p = left
        j, q = right
        kinetic, masses = [], []
        for weight, r2, profiles, jac in radial:
            f, df = profiles[abs(i), p]
            g, dg = profiles[abs(j), q]
            if i == j:
                kinetic.append(weight*(df*dg + i*j*f*g))
            masses.append(weight*r2*jac.get(i-j, 0j)*f*g)
        mass = complex_sum(masses)
        boundary_term = 0 if p or q else b*robin[i-j]
        return fsum(kinetic) + k*k*mass - boundary_term, mass

    blocks = {}
    for i in range(-max_mode, max_mode+1):
        blocks.setdefault(i % period, []).extend([(i, 0), (i, 1)])
    levels = []
    for block in blocks.values():
        entries = [[entry(i, j) for j in block] for i in block]
        shifted = [[q for q, m in row] for row in entries]
        mass = [[m for q, m in row] for row in entries]
        levels.extend(eigenvalues(shifted, mass))
    return sorted(levels)[:3], a2, delta


def check(label, k, family, amplitude, modes):
    disk, _, _ = ritz(k, [], modes, 100)
    assert disk[0] < -1e-5 and max(map(abs, disk[1:])) < 2e-9, disk
    previous = None
    for divisor in (1, 2, 4):
        terms = family(amplitude / divisor)
        levels, a2, delta = ritz(k, terms, modes, 100)
        refined, _, _ = ritz(k, terms, modes, 150)
        assert isclose(levels[1], refined[1], abs_tol=2e-10, rel_tol=2e-5), (levels, refined)
        ratio = -refined[1] / delta
        assert ratio > 0, (label, divisor, refined, delta)
        if previous is not None:
            assert 0.9 < ratio / previous < 1.1, (label, ratio, previous)
        previous = ratio
        if label == "rotated ellipse":
            # Disk norm from the K_1 integral, and the first-order split.
            b = robin_parameter(k)
            D = b*b - 1 - k*k
            expected = (2 - b + D) * a2 / (D / (2*k*k))
            assert isclose(refined[1], -expected, rel_tol=0.02)
            assert isclose(refined[2], expected, rel_tol=0.02)
    print(f"{label}: k={k:g}, finest Ritz deficit/Delta={previous:.7g}")


def corner_block(k, repeats, half_width, slope, panels):
    """Direct physical-domain calculation on a piecewise linear radial graph.

    One angular period consists of an ascending ramp, a descending ramp and
    a flat interval. Integrate inside each piece using its own slope.
    Rotational symmetry removes mode 1 of the perturbation
    and decouples the radial trial from the angular block. No conformal map,
    shape derivative or mass approximation enters this calculation.
    """
    # Independent quadrature of K_m and -x K'_m, with a common exp(x) factor.
    # Symmetric integration on the line reduces to a half-weight at zero.
    from math import acosh

    modes = (1, 1 - repeats) if repeats <= 3 else (1,)
    orders = {0, *(abs(j) for j in modes)}
    steps = 48
    end = int(steps * acosh(1 + 100 / k)) + 1
    ys = [cosh(i / steps) for i in range(end + 1)]
    weights = {m: [cosh(m * i / steps) * (0.5 if i == 0 else 1)
                   for i in range(end + 1)] for m in orders}

    @lru_cache(None)
    def moments(r, m):
        x = k * r
        terms = [w * exp(-x * (y - 1)) for y, w in zip(ys, weights[m])]
        value = fsum(terms)
        return value, x * fsum(w * y for w, y in zip(terms, ys)) / value

    b = moments(1, 1)[1]
    D = b*b - 1 - k*k
    T = b - D
    period = 2*pi / repeats
    rows = []
    rule = [(sign*node, weight) for sign in (-1, 1) for node, weight in (
        (0.3399810435848563, 0.6521451548625461),
        (0.8611363115940526, 0.3478548451374539),
    )]
    for left, right, base, derivative in (
        (0, half_width, 0, slope),
        (half_width, 2*half_width, period*half_width*slope, -slope),
        (2*half_width, 1, 0, 0),
    ):
        half_panel = (right-left)/(2*panels)
        for i in range(panels):
            for node, weight in rule:
                x = left + (2*i+1+node)*half_panel
                r = 1 + base + derivative*period*(x-left)
                rows.append((x*period, r, derivative, weight*half_panel))
    scale = 1 / fsum(w*hypot(r, dr) for _, r, dr, w in rows)
    rows = [(theta, r*scale, dr*scale, w) for theta, r, dr, w in rows]
    assert abs(fsum(w*hypot(r, dr) for _, r, dr, w in rows)-1) < 1e-14

    def entry(j, ell):
        terms = []
        for theta, r, dr, w in rows:
            value, log_derivative = moments(r, abs(j))
            other, _ = moments(r, abs(ell))
            product = (exp(2*k*(1-r)) * value/moments(1, abs(j))[0]
                       * other/moments(1, abs(ell))[0])
            # Integrated exterior flux on the polar boundary minus Robin energy.
            flux = log_derivative + 1j*j*dr/r - b*hypot(r, dr)
            terms.append(w * phase(1j*(j-ell)*theta) * product * flux)
        return complex(fsum(t.real for t in terms), fsum(t.imag for t in terms))

    assert entry(0, 0).real < 0
    first = entry(1, 1)
    assert abs(first.imag) < 1e-12
    energy = first.real
    if len(modes) == 2:
        other = modes[1]
        coupling = entry(1, other)
        assert abs(entry(other, 1).conjugate()-coupling) < 2e-10
        gap = entry(other, other).real - first.real
        if repeats == 2:
            assert abs(gap) < 1e-13
            energy -= abs(coupling)
        else:
            assert gap > 0
            energy -= 2*abs(coupling)**2 / (gap + hypot(gap, 2*abs(coupling)))

    h2 = fsum(w*((r-1)**2 + dr*dr) for _, r, dr, w in rows)
    a = (abs(sum(w*(r-1)*phase(-2j*theta) for theta, r, _, w in rows))
         if repeats == 2 else 0)
    assert energy < 0
    if repeats == 2:
        assert isclose(-energy, (2-T)*a, rel_tol=0.03)
    if repeats >= 96:
        assert isclose(-energy/h2, D/2, rel_tol=0.03)
    return -energy / (a + h2)


def check_corners():
    cases = (
        (0.12, 2, 0.23, 0.002),
        (0.6, 3, 0.41, 0.003),
        (0.03, 96, 0.002, 0.006),
        (16, 192, 0.0001, 0.01),
    )
    for k, repeats, half_width, slope in cases:
        ratios = []
        for divisor in (1, 2, 4):
            args = (k, repeats, half_width, slope/divisor)
            coarse = corner_block(*args, 8)
            fine = corner_block(*args, 16)
            assert isclose(coarse, fine, rel_tol=2e-5), (args, coarse, fine)
            ratios.append(fine)
        assert max(ratios)/min(ratios) < 1.04, ratios
        print(f"corner graph k={k:g}, repeats={repeats}, "
              f"slope support={2*half_width:g}, shifted form deficit/Delta={ratios[-1]:.7g}")


if __name__ == "__main__":
    check_corners()
    check("near-threshold third harmonic", 0.05, lambda t: [(3, t)], 0.003, 5)
    check("rotated ellipse", 1.4, lambda t: [(2, t*(0.6+0.8j))], 0.001, 4)
    check("linear and quadratic effects of the same order", 1,
          lambda t: [(4, t*1j), (2, 4*t*t)], 0.002, 6)
    check("strong coupling, mixed phases", 16,
          lambda t: [(3, t), (6, (0.3-0.7j)*t)], 0.001, 8)
    # At phase a*w^(-n) = -|a| the signed curvature has the sign of
    # 1 - (n-1)^2 |a|. The coarsest graph in this family is nonconvex.
    n, amplitude = 31, 0.0013
    assert (n - 1)**2 * amplitude > 1
    check("high harmonic", 0.7, lambda t: [(n, 1j*t)], amplitude, n+1)
