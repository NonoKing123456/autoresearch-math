"""Independent numerical audits using only the Python 3 standard library.

The physical-domain audit shoots the radial ODE and integrates along rays
ending at the exact mapped boundary. It checks mixed perturbations without
using the torsion gauge or the asserted expansion to compute their energy.
The separate Ritz and high-frequency regression checks are retained below.

Use an unconstrained Rayleigh-Ritz basis on the disk. Neumann conditions are
natural. No branch formula, Kummer series or shape Hessian enters the solver.
Integrals use angular mean measure, so the common factor 2*pi is omitted.
"""

from cmath import exp
from functools import lru_cache
from math import comb, cos, fsum, pi, sqrt
from random import Random


def shooting_polynomial(x, energy, mode):
    """Raw radial ODE coefficients, before imposing the Neumann condition."""
    p = abs(mode)
    terms = [1.0]
    previous = 0.0
    for j in range(1, 31):
        coefficient = (x*x*previous - (energy + 2*mode*x)*terms[-1]) / (4*j*(p+j))
        previous = terms[-1]
        terms.append(coefficient)
    return [(p+2*j, c) for j, c in enumerate(terms)]


def shoot(x, mode):
    def boundary_slope(energy):
        return fsum(i*c for i, c in shooting_polynomial(x, energy, mode))

    lo, hi = 1.5, 2.0
    assert boundary_slope(lo) > 0 > boundary_slope(hi)
    for _ in range(50):
        mid = (lo+hi)/2
        if boundary_slope(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def physical_state(x, energy, deformation, step):
    """Represent U + step*V as terms (angular mode, radial power, amplitude)."""
    radial = shooting_polynomial(x, energy, 1)
    boundary = fsum(c for _, c in radial)
    terms = [(1, i, c/boundary) for i, c in radial]
    a = x-1
    d = a*a-energy
    for k, coefficient in deformation.items():
        p, q = k+1, k-1
        cp, cm = (1.49, 2.2) if k == 2 else (p-1.3, q+3)
        plus = -step*(d-k*a)*coefficient/(2*cp)
        minus = -step*(d+k*a)*coefficient.conjugate()/(2*cm)
        if k == 2:
            terms.extend([(p, p, 2*plus), (p, p+2, -plus)])
        else:
            terms.append((p, p, plus))
        terms.append((-q, q, minus))
    return terms


def physical_energy(x, energy, deformation, step, angles):
    """Shifted energy divided by 2*pi, with radial integration term by term."""
    terms = physical_state(x, energy, deformation, step)
    primitive = {}
    for m, i, u in terms:
        for n, j, v in terms:
            # Integrate the two polar gradient components and the mass.
            powers = primitive.setdefault(n-m, {})
            product = u.conjugate()*v
            for power, factor in ((i+j, i*j+m*n),
                                  (i+j+2, -x*(m+n)-energy),
                                  (i+j+4, x*x)):
                powers[power] = powers.get(power, 0) + product*factor/power

    linear = sqrt(1-step**2*fsum((k+1)*abs(c)**2 for k, c in deformation.items()))
    assert abs(step)*sum((k+1)*abs(c) for k, c in deformation.items()) < linear
    angular_values = []
    for j in range(angles):
        z = exp(2j*pi*j/angles)
        displacement = {k: step*c*z**k for k, c in deformation.items()}
        boundary = z*(linear + sum(displacement.values()))
        derivative = linear + sum((k+1)*h for k, h in displacement.items())
        jacobian = (z*derivative/boundary).real  # d arg(f(z)) / d arg(z)
        assert jacobian > 0
        radius = abs(boundary)
        unit = boundary/radius
        angular_values.append(jacobian * fsum(
            ((unit**frequency)*sum(c*radius**i for i, c in powers.items())).real
            for frequency, powers in primitive.items()
        ))
    return fsum(angular_values)/angles


def check_physical_hessian(crossing):
    rng = Random(29417)
    modes = (2, 3, 4, 6, 13)
    mixed = {k: complex(rng.uniform(-1, 1), rng.uniform(-1, 1))/sqrt(k) for k in modes}
    for b in (crossing, crossing+0.004):
        x = b/2
        energy = shoot(x, 1)
        assert abs(energy-sector(b, 1)[0]) < 1e-11
        if b == crossing:
            assert abs(energy-shoot(x, 0)) < 1e-11
        else:
            assert energy < shoot(x, 0)
        empty = physical_energy(x, energy, {}, 0, 16)
        assert abs(empty) < 2e-13

        def second_coefficient(deformation, angles):
            def symmetric(step):
                return (physical_energy(x, energy, deformation, step, angles)
                        + physical_energy(x, energy, deformation, -step, angles)
                        - 2*empty)/(2*step**2)

            coarse, fine = symmetric(1/256), symmetric(1/512)
            return (4*fine-coarse)/3

        diagonal = {k: second_coefficient({k: 1.0}, 128) for k in modes}
        if b == crossing:
            # The proof bounds Q by -0.046*pi, and our measure omits 2*pi.
            assert max(diagonal.values()) < -0.023, diagonal
        assert max(diagonal.values()) < 0
        expected = fsum(abs(mixed[k])**2 * diagonal[k] for k in modes)
        observed = second_coefficient(mixed, 256)
        coarse = second_coefficient(mixed, 128)
        assert abs(observed-expected) < 5e-6, (observed, expected)
        assert abs(observed-coarse) < 1e-8, (observed, coarse)
        print(f"Physical Hessian b={b:.10f}  cubic={diagonal[2]:.8f}  "
              f"mixed={observed:.8f}  diagonal prediction={expected:.8f}")


def check_torsion_trial(crossing):
    """Compare direct integration on ellipses with the level-set formula."""
    energy = shoot(crossing/2, 0)
    coefficients = shooting_polynomial(crossing/2, energy, 0)
    boundary = fsum(c for _, c in coefficients)
    for semiaxis in (1, 1.001, 1.5, 10, 10000):
        # Semiaxes A, 1/A. In elliptic polar coordinates T=peak*(1-r^2)
        # and the angular average of |grad T|^2 is peak*r^2.
        peak = 1/(2*(semiaxis**2+semiaxis**-2))
        direct, levels = [], []
        for r, weight in radial_rule(48):
            disk_radius_squared = 1-4*peak*(1-r*r)
            f = fsum(c*disk_radius_squared**(i//2) for i, c in coefficients)
            df = fsum(-2*i*c*disk_radius_squared**(i//2-1) for i, c in coefficients if i)
            kinetic = df*df + crossing**2*f*f
            direct.append(2*weight*(peak*r*r*kinetic - energy*f*f))
            kernel = kinetic - 2*energy*f*df
            levels.append(2*weight*peak*r*r*kernel)
        shifted = fsum(direct)
        assert abs(shifted - (fsum(levels)-energy*boundary**2)) < 1e-12
        if semiaxis == 1:
            assert abs(shifted) < 1e-12
        else:
            assert shifted < 0
    print("Direct and level-set torsion energies agree through ellipse axis ratio 1e8.")


@lru_cache(None)
def radial_rule(order):
    """Gauss-Legendre on [0,1] with the radial Jacobian included."""
    result = []
    for j in range(1, order // 2 + 1):
        x = cos(pi * (j - 0.25) / (order + 0.5))
        for _ in range(12):
            prev, val = 1.0, x
            for k in range(2, order + 1):
                prev, val = val, ((2*k - 1)*x*val - (k - 1)*prev) / k
            slope = order * (prev - x*val) / (1 - x*x)
            step = val / slope
            if abs(step) < 2e-16:
                break
            x -= step
        else:
            raise ArithmeticError("Legendre root did not converge")
        for r in ((1 - x)/2, (1 + x)/2):
            result.append((r, r / ((1 - x*x) * slope**2)))
    assert len(result) == order and abs(fsum(w for r, w in result) - 0.5) < 1e-13
    return result


@lru_cache(None)
def radial_basis(p, count, r):
    """r^p P_j^(0,p)(2r^2-1) and radial derivatives by binomial expansion."""
    def jacobi(j, a, b):
        return fsum(comb(j+a, i) * comb(j+b, j-i) * (r*r-1)**(j-i) * r**(2*i)
                    for i in range(j+1))

    basis = []
    for j in range(count):
        v = r**p * jacobi(j, 0, p)
        dv = p*v/r
        if j:
            dv += 2*(j+p+1) * r**(p+1) * jacobi(j-1, 1, p+1)
        basis.append((v, dv))
    return basis


def dot(x, y):
    return fsum(a*b for a, b in zip(x, y))


def lowest(stiffness, mass, pivot):
    """Solve (K-E M)u=0 with one component fixed to 1.

    Eliminate all other components by Cholesky. The Rayleigh quotient
    update is Newton's step on the remaining scalar Schur complement.
    Positive pivots on the complement at convergence exclude a lower root.
    """
    indices = [i for i in range(len(mass)) if i != pivot]
    energy = 1.7
    for _ in range(12):
        rows = []
        rhs = []
        for i in indices:
            row = []
            for j, other in zip(indices, rows):
                row.append((stiffness[i][j] - energy*mass[i][j] - dot(row, other))
                           / other[-1])
            diag = stiffness[i][i] - energy*mass[i][i] - dot(row, row)
            if diag <= 0:
                raise ArithmeticError("Complement is not positive definite")
            row.append(sqrt(diag))
            rows.append(row)
            rhs.append((energy*mass[i][pivot] - stiffness[i][pivot] - dot(row, rhs))
                       / row[-1])
        u = [1.0] * len(mass)
        for k in reversed(range(len(indices))):
            tail = fsum(rows[j][k]*u[indices[j]] for j in range(k+1, len(indices)))
            u[indices[k]] = (rhs[k] - tail) / rows[k][k]
        ku = [dot(row, u) for row in stiffness]
        mu = [dot(row, u) for row in mass]
        updated = dot(u, ku) / dot(u, mu)
        if abs(updated - energy) < 2e-14:
            assert max(abs(a - updated*b) for a, b in zip(ku, mu)) < 1e-11
            return updated, u
        energy = updated
    raise ArithmeticError("Ritz eigenpair did not converge")


def ritz(b, t, modes, count, pivot_mode, order):
    """Assemble a real symmetric block by matching angular frequencies."""
    size = len(modes)*count
    stiffness = [[0.0]*size for _ in range(size)]
    mass = [[0.0]*size for _ in range(size)]
    scale = sqrt(1 + 3*t*t)
    for r, weight in radial_rule(order):
        # The polar potential is i*r*(1+t*r^2 exp(2i*theta))*(1+3t*r^2 exp(-2i*theta))
        # divided by 2*scale^2. Store the Fourier coefficients of i*D_r u,
        # D_theta u and f' u. Each input mode feeds m and possibly m +/- 2.
        a = b*r/(2*scale**2)
        h = t*r*r
        groups = {}
        for k, m in enumerate(modes):
            for j, (v, dv) in enumerate(radial_basis(abs(m), count, r)):
                i = k*count + j
                angular = (m/r - a*(1 + 3*h*h))*v
                groups.setdefault(m, []).append((i, dv, angular, v/scale))
                if h:
                    z = a*h*v
                    groups.setdefault(m+2, []).append((i, -z, -2*z, 3*h*v/scale))
                    groups.setdefault(m-2, []).append((i, z, -2*z, 0.0))
        for group in groups.values():
            for k, (i, dr, ang, val) in enumerate(group):
                for j, d, g, w in group[:k+1]:
                    stiffness[i][j] += weight*(dr*d + ang*g)
                    mass[i][j] += weight*val*w
    for i in range(size):
        for j in range(i):
            stiffness[j][i] = stiffness[i][j]
            mass[j][i] = mass[i][j]
    return lowest(stiffness, mass, modes.index(pivot_mode)*count)


def sector(b, m):
    return ritz(b, 0.0, [m], 9, m, 48)


def cubic_eigenvalue(b, t, cutoff, count):
    # The half-turn symmetry splits the nearly degenerate disk states.
    return min(ritz(b, t, [m for m in range(-cutoff, cutoff+1) if m % 2 == parity],
                    count, parity, 36)[0] for parity in (0, 1))


def check_cubics(crossing):
    for t in (0.004, 0.012, 0.025):
        deficit = 3 * t**2 / (1 + 3 * t**2)
        for offset in (0, t**2, 0.004):
            b = crossing + offset
            disk = min(sector(b, m)[0] for m in (0, 1))
            fine = cubic_eigenvalue(b, t, 8, 7)
            coarse = cubic_eigenvalue(b, t, 6, 6)
            rotated = cubic_eigenvalue(b, -t, 8, 7)
            ratio = (disk - fine) / deficit
            assert abs(fine - rotated) < 1e-9, (t, b, fine, rotated)
            assert abs(fine - coarse) < 0.001 * deficit, (t, b, fine, coarse)
            assert 0.01 < ratio < 10, (t, b, ratio)
            print(f"t={t:.3f}  b-beta={offset:.6f}  eigenvalue gap/deficit={ratio:.7f}")


def check_high_modes(b):
    # f=R*z+c*z^n has Re(f')>0 throughout the closed disk for these c.
    # The derivative defect at z=1 stays near 0.9 as the area deficit vanishes.
    energy, state = sector(b, 1)
    state = [a / fsum(state) for a in state]  # Each basis function equals 1 at r=1.
    target = -(b / 2 - 1)**2 / 2
    for n in (257, 1025, 4097):
        c = 0.9 / n
        delta = n * c**2
        linear = sqrt(1 - delta)
        assert linear > n * c
        # All scalar densities contain just the first two harmonics of (n-1)*theta.
        directions = [exp(2j*pi*j/(8*(n-1))) for j in range(8)]
        estimates = []
        for order in (224, 336):
            integral = []
            for r, weight in radial_rule(order):
                values, derivatives = zip(*radial_basis(1, len(state), r))
                v, dv = dot(values, state), dot(derivatives, state)
                densities = []
                for e in directions:
                    z = r * e
                    f = linear*z + c*z**n
                    df = linear + n*c*z**(n-1)
                    # 4*T is the harmonic extension of the boundary data |f|^2 minus |f|^2.
                    grad = 2*linear*c*(n-1)*z.conjugate()**(n-2)
                    polar_p = 0.25j * (2*f*df.conjugate() - grad) * e.conjugate()
                    density = dv**2 + (b*polar_p.real*v)**2
                    density += ((1/r - b*polar_p.imag)*v)**2
                    density -= energy * abs(df*v)**2
                    densities.append(density)
                integral.append(weight * fsum(densities) / len(directions))
            estimates.append(fsum(integral) / delta)
        assert abs(estimates[0] - estimates[1]) < 2e-7, estimates
        error = abs(estimates[1] - target)
        assert estimates[1] < -0.2 and error < 4 / n, (n, estimates, target)
        print(f"n={n}  shifted trial energy/(2*pi*delta)={estimates[1]:.7f}  limit={target:.7f}")


def main():
    def difference(b):
        return sector(b, 0)[0] - sector(b, 1)[0]

    lo, hi = 3.84, 3.86
    assert difference(lo) < 0 < difference(hi)
    while hi - lo > 2e-13:
        mid = (lo + hi) / 2
        if difference(mid) < 0:
            lo = mid
        else:
            hi = mid
    crossing = (lo + hi) / 2
    assert abs(crossing - 3.847538710016) < 2e-10
    x = crossing / 2
    assert abs(sector(crossing, 1)[0] - x * (x - 1)) < 2e-10
    print(f"Rayleigh-Ritz crossing b={crossing:.12f}")
    check_torsion_trial(crossing)
    check_physical_hessian(crossing)
    check_cubics(crossing)
    for b in (crossing, crossing + 0.004):
        check_high_modes(b)
    print("All independent spectral and high-mode checks passed.")


if __name__ == "__main__":
    main()
