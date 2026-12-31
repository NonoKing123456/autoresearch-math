"""Quadratic finite element diagnostic for (2), using only Python 3's standard library."""

from math import asinh, ceil, gamma, pi, sinh, sqrt


def quadrature():
    """Ten-point Gauss-Legendre rule on [0,1] with quadratic nodal basis."""
    for root, weight in (
        (0.1488743389816312, 0.2955242247147529),
        (0.4333953941292472, 0.2692667193099963),
        (0.6794095682990244, 0.2190863625159820),
        (0.8650633666889845, 0.1494513491505806),
        (0.9739065285171717, 0.0666713443086881),
    ):
        for x in (-root, root):
            phi = (x * (x - 1) / 2, 1 - x*x, x * (x + 1) / 2)
            derivative = (2*x - 1, -4*x, 2*x + 1)  # With respect to (1+x)/2.
            yield (1 + x) / 2, weight / 2, phi, derivative


def assemble(h, step):
    # Dirichlet conditions at 0 and 11. Resolve r ~ h and r ~ 1.
    end = asinh(11 / h)
    n = ceil(end / step)
    mesh = [h * sinh(end * i / n) for i in range(n + 1)]
    # Interleave a,b at each interior node. An element has six unknowns,
    # so row i stores columns i through at most i+5 of the upper triangle.
    size = 2 * (2*n - 1)
    energy = [[0.0] * min(6, size - i) for i in range(size)]
    mass = [[0.0] * len(row) for row in energy]
    rule = list(quadrature())
    for element, (left, right) in enumerate(zip(mesh, mesh[1:])):
        width = right - left
        points = [((left + width*x)**2, w*width, phi, deriv)
                  for x, w, phi, deriv in rule]
        for i in range(3):
            row = 2 * (2*element + i - 1)
            if row < 0 or row >= size:
                continue
            for j in range(i, 3):
                offset = 2 * (j - i)
                if row + offset >= size:
                    continue
                overlap = stiffness = potential = angular = 0.0
                for r2, w, phi, deriv in points:
                    product = w * phi[i] * phi[j]
                    overlap += product
                    stiffness += w * deriv[i] * deriv[j] / width**2
                    potential += product * r2
                    angular += product / r2
                mass[row][offset] += overlap
                mass[row+1][offset] += overlap
                energy[row][offset] += stiffness + 2*angular + potential
                energy[row+1][offset] += stiffness + 4*angular + h**(-4)*potential
                coupling = -sqrt(8) * angular
                energy[row][offset+1] += coupling
                if i != j:
                    energy[row+1][offset-1] += coupling
    return energy, mass


def positive_shift(energy, mass, trial):
    """Test H - trial*M for positive definiteness by banded elimination."""
    rows = [[a - trial*b for a, b in zip(e, m)] for e, m in zip(energy, mass)]
    for i, row in enumerate(rows):
        if row[0] <= 0:
            return False
        # Schur complement on the remaining nodes coupled to this pivot.
        for j in range(1, len(row)):
            target = rows[i+j]
            multiplier = row[j] / row[0]
            for k in range(j, len(row)):
                target[k-j] -= multiplier * row[k]
    return True


def radial_energy(h, step, coarse=None):
    # The mass matrix is positive definite, so the first loss of positive
    # definiteness of H - trial*M locates the lowest generalized eigenvalue.
    energy, mass = assemble(h, step)
    low, high = 2.9, 5.1
    if coarse is not None:
        # Try a narrower bracket on refinement. Test both ends on this mesh.
        radius = 0.05 * h**4
        low, high = coarse - radius, coarse + radius
    if not positive_shift(energy, mass, low) or positive_shift(energy, mass, high):
        raise ArithmeticError("Lowest eigenvalue outside the expected bracket")
    # Resolve the reported quartic coefficient to 0.0001 in the bisection,
    # subject to floating-point and mesh errors. Check h=1 separately.
    tolerance = 1e-10 if h == 1 else 1e-4 * h**4
    while high - low > tolerance:
        trial = (low + high) / 2
        if positive_shift(energy, mass, trial):
            low = trial
        else:
            high = trial
    return (low + high) / 2


def main():
    # At t = 0 the standard Gaussian times a constant vector has energy 3.
    unpenalized = radial_energy(1., .006)
    print(f'E(0) = {unpenalized:.10f} (exact 3)')
    assert abs(unpenalized - 3) < 1e-8
    a = 64 * gamma(.25) / (3 * pi**1.5 * gamma(.75))
    b = -64 / 3
    print(f'Target coefficients {a:.9f} and {b:.9f}')
    print('  1/h    gap/h^3      (gap-a*h^3)/h^4     mesh change/h^4')
    errors = []
    for k in (4, 8, 16, 32, 64, 128):
        h = 1 / k
        step = min(.006, .32 * h)
        coarse = radial_energy(h, 1.5 * step)
        fine = radial_energy(h, step, coarse)
        gap = 5 - fine
        estimate = (gap - a * h**3) / h**4
        print(f'{k:5d}   {gap/h**3:11.7f}   {estimate:16.7f}   '
              f'{(coarse-fine)/h**4:16.7f}')
        assert 3 < fine < 5
        assert abs(estimate - b) < 60*h
        errors.append(abs(estimate - b))
    assert errors[-1] < 0.5 and errors[-1] < errors[0] / 10


if __name__ == '__main__':
    main()
