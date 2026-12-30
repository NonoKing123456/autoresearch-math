"""Cold audit of the torsion Hessian. Run with standard Python 3.

Solve the scalar Laplace boundary integral equation on the actual Cartesian
edges of each perturbed polygon. No strip energies or Hessian formulas from
the proof enter the solver. Panel refinement and exact continuum benchmarks
test discretization error. Finite differences are numerical diagnostics.
"""

from cmath import exp
from math import atan2, cos, fsum, hypot, isclose, log, pi, sin, sqrt


ZETA3 = 1.2020569031595942854


def solve(matrix, rhs):
    """Gaussian elimination with partial pivoting on the collocation matrix."""
    n = len(rhs)
    for i in range(n):
        pivot = max(range(i, n), key=lambda row: abs(matrix[row][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        rhs[i], rhs[pivot] = rhs[pivot], rhs[i]
        diagonal = matrix[i][i]
        tail = matrix[i][i + 1:]
        for j in range(i + 1, n):
            factor = matrix[j][i] / diagonal
            matrix[j][i + 1:] = [a - factor*b for a, b in zip(matrix[j][i + 1:], tail)]
            rhs[j] -= factor*rhs[i]
    for i in reversed(range(n)):
        rhs[i] = (rhs[i] - fsum(a*b for a, b in zip(matrix[i][i + 1:], rhs[i + 1:]))) / matrix[i][i]
    return rhs


def deficit(vertices, subdivisions):
    """Harmonic trace q=(|x|^2-1)/4, with piecewise constant normal flux."""
    panels, area_terms, moments = [], [], []
    # Cluster panels at the corners, where the normal flux has reduced regularity.
    knots = [(1-cos(pi*j/subdivisions))/2 for j in range(subdivisions+1)]
    for edge_index, (a, b) in enumerate(zip(vertices, vertices[1:] + vertices[:1])):
        triangle_area = (a.conjugate()*b).imag / 2
        area_terms.append(triangle_area)
        # Exact integral of |grad q|^2 on the signed triangle with apex zero.
        moments.append(triangle_area*(abs(a)**2 + (a.conjugate()*b).real + abs(b)**2)/24)
        for start, end in zip(knots, knots[1:]):
            step = (b-a)*(end-start)
            middle = a + (b-a)*(start+end)/2
            panels.append((middle, step/abs(step), abs(step), edge_index))

    matrix, rhs, trace_integrals = [], [], []
    for x, _, size, x_edge in panels:
        qx = (abs(x)**2 - 1)/4
        trace_integrals.append(size * (qx + size**2/48))
        row, contributions = [], []
        for mid, tangent, length, edge_index in panels:
            local = (x-mid)*tangent.conjugate()
            left, right = -length/2-local.real, length/2-local.real
            height = 0.0 if x_edge == edge_index else local.imag
            # Single layer kernel log(4/|x-z|). Both layer operators
            # are multiplied by 2*pi. The self-panel singularity is integrated.
            log_left = log(hypot(left, height))
            log_right = log(hypot(right, height))
            angle = atan2(height*length, height**2 + left*right) if height else 0.0
            row.append(length*(1 + log(4)) + left*log_left - right*log_right - height*angle)
            if height:
                # Interior Green identity S*flux=(I/2+K)q. Subtract q(x)
                # using (I/2+K)1=0. Integrate the quadratic q(z)-q(x)
                # analytically against the double-layer kernel on the panel.
                foot = mid + local.real*tangent
                constant = (abs(foot)**2 - abs(x)**2)/4
                slope = (foot*tangent.conjugate()).real/2
                first = height*(log_right-log_left)
                second = height*length - height**2*angle
                contributions.append(-(constant*angle + slope*first + second/4))
        matrix.append(row + [1.0])
        rhs.append(fsum(contributions))
    # The harmonic flux integrates to zero. Border the single-layer system
    # by its constant potential mode to enforce this exact identity.
    matrix.append([panel[2] for panel in panels] + [0.0])
    rhs.append(0.0)
    flux = solve(matrix, rhs)
    energy = fsum(g*f for g, f in zip(flux, trace_integrals))
    torsion = fsum(moments) - energy
    return 1 - 8*pi*torsion/fsum(area_terms)**2


def regular(n):
    return [exp(2j*pi*j/n) for j in range(n)]


def cartesian_curvature(base, value, velocity, panels, step=0.001):
    values = [deficit([z + t*w for z, w in zip(base, velocity)], panels)
              for t in (step, -step)]
    return (fsum(values) - 2*value)/step**2


def check_pentagon(panels):
    n = 5
    base = regular(n)
    value = deficit(base, panels)

    def curvature(velocity):
        return cartesian_curvature(base, value, velocity, panels)

    # In mode 1 subtract the actual Cartesian mean. Compare both Rayleigh
    # quotients after normalizing by their individual Euclidean lengths.
    tangents = [1j*z*z.real for z in base]
    mean = sum(tangents)/n
    projected = [w-mean for w in tangents]
    scaled = curvature(projected) / fsum(abs(w)**2 for w in projected)
    tangent_rq = curvature(tangents) / fsum(abs(w)**2 for w in tangents)
    assert isclose(scaled, 2*tangent_rq, rel_tol=0.015)

    # Reflection splits mode 2 into two isospectral 2x2 blocks.
    norm = sqrt(2/n)
    radial = [norm*z*(z**2).real for z in base]
    angular = [norm*1j*z*(z**2).imag for z in base]
    rr, tt = curvature(radial), curvature(angular)
    rt = (curvature([r+t for r, t in zip(radial, angular)]) - rr - tt)/2
    gap = hypot((rr-tt)/2, rt)
    return (scaled, (rr+tt)/2-gap, (rr+tt)/2+gap)


def cyclic_curvature(n, k, panels, step):
    angles = [2*pi*j/n for j in range(n)]
    wave = [cos(k*x) for x in angles]
    value = deficit(regular(n), panels)
    moved = [deficit([exp(1j*(x+t*b)) for x, b in zip(angles, wave)], panels)
             for t in (-step, step)]
    return n**4*(fsum(moved) - 2*value)/(step**2*fsum(b*b for b in wave))


def mixed_cyclic(n, panels, step):
    # Test the C^2 law at an unequally spaced base. The two independent
    # parameter derivatives of g' are cos(x) and 2*cos(2x).
    angles = [2*pi*j/n for j in range(n)]
    results = []
    for i, j in ((1, 1), (-1, -1), (-1, 1), (1, -1)):
        vertices = [exp(1j*(x + (0.32+i*step)*sin(x) + j*step*sin(2*x))) for x in angles]
        results.append(i*j*deficit(vertices, panels))
    return n**3*fsum(results)/(4*step**2)


def main():
    # The exact equilateral torsion is 9*sqrt(3)/320 at circumradius one.
    triangle = regular(3)
    exact = 1 - 8*pi*(9*sqrt(3)/320)/(3*sqrt(3)/4)**2
    errors = [abs(deficit(triangle, m)-exact) for m in (12, 24, 48)]
    assert errors[2] < errors[1] < errors[0] and errors[2] < 0.001
    print("Triangle absolute deficit errors at 12, 24, 48 panels per edge:", errors)

    # Floating-point pentagon eigenvalues in Bogosel, arXiv:2609.14785,
    # eq. (87), converted from J/A^2 with J=T/2 to 1-8*pi*T/A^2.
    benchmark = [16*pi*x for x in (0.0035602324903, 0.0094961012757, 0.0151782231277)]
    for m in (10, 20):
        values = check_pentagon(m)
        print(f"Pentagon at {m} panels per edge:", *(f"{v:.7f}" for v in values))
    assert all(isclose(v, w, rel_tol=0.025) for v, w in zip(values, benchmark))

    # Odd and even polygons, including the alternating mode without a sine partner.
    for n in (7, 8):
        ks = (1, 2, n//2)
        values = [cyclic_curvature(n, k, 10, 0.001) for k in ks]
        assert 0 < 2*values[0] < values[1] < values[2]
        print(f"n={n} scaled pure tangential curvatures for {ks}:", *(f"{v:.3f}" for v in values))

    target = 192*ZETA3
    scaled = []
    for n in (24, 48):
        scaled.append(2*cyclic_curvature(n, 1, 7, 0.003))
    refined = 2*cyclic_curvature(48, 1, 10, 0.0015)
    print("Projected mode 1 at n=24,48, refined n=48, limit:", *scaled, refined, target)
    assert abs(refined-scaled[1]) < 0.02*target
    assert 0 < target-scaled[1] < target-scaled[0] and abs(refined-target) < 0.12*target

    # 96*zeta(3)*mean((1+.32*cos x)^2*cos x*2*cos(2x)).
    # The sole surviving product has mean .32.
    mixed_limit = 96*ZETA3*0.32
    mixed = [mixed_cyclic(n, 8, 0.003) for n in (24, 48, 64)]
    print("Nonuniform mixed derivative at n=24,48,64 and limit:", *mixed, mixed_limit)
    errors = [abs(x-mixed_limit) for x in mixed]
    assert errors[2] < errors[1] < errors[0]
    assert isclose(mixed[2], mixed_limit, rel_tol=0.15)


if __name__ == "__main__":
    main()
