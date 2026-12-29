"""Reconstruct both low-moment certificates solely from coefficient data.

For the moment error, the comparison function (h^2-y^2)/2 on the
enclosing strip solves -Delta f=1 and is nonnegative on the boundary.
For the eigenvalue error, expand the even-even trial function in the
Dirichlet eigenbasis: the residual-to-norm ratio dominates the distance
from the trial value to the even-even spectrum. Zero extension and
min-max compare the second such eigenvalue to the containing rectangle.
Simplicity and reflection symmetry put the ground state in this sector.
"""

from fractions import Fraction
from math import isqrt
from pathlib import Path
import json

from exact_tools import (
    certify_box, combine, decimal_bound, endpoint_substitution, evaluate,
    laplacian, multiply, pi_interval, require,
)

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / (
    "next_level_research/2026-11-18_problem_sweep/session_0920/"
    "overview/t19/square_variations"
)
ONE = {(0, 0): 1}
U = {(1, 0): 1}
V = {(0, 1): 1}


def shifted_chebyshev(degree, coordinate):
    argument = combine((-1, ONE), (2, coordinate))
    basis = [ONE, argument]
    for _ in range(2, degree+1):
        basis.append(combine((2, multiply(argument, basis[-1])), (-1, basis[-2])))
    return basis


def monomial_basis(degree, axis):
    return [{(i, 0) if axis == 0 else (0, i): 1} for i in range(degree+1)]


def from_coefficients(values, denominator, degree, x_basis, y_basis):
    indices = [(i, total-i) for total in range(degree+1) for i in range(total+1)]
    require(len(values) == len(indices), "triangular coefficient count")
    expansion = combine(*(
        (value, multiply(x_basis[i], y_basis[j]))
        for (i, j), value in zip(indices, values)
    ))
    return {key: Fraction(value, denominator) for key, value in expansion.items()}


def magnitude_bound(poly, u_of_z, h_of_z, eta, label):
    box = endpoint_substitution(poly, u_of_z, h_of_z)
    low, high, leaves = certify_box(box, -eta, eta, label)
    bound = max(-low, high)
    print(f"{label}: <= {decimal_bound(bound, 12, upward=True)}"
          f" (target {eta}, {leaves} boxes)", flush=True)


def audit(name, file_name, a, half_height_sq, torsion, sig, e_eta, targets,
          benchmark, rounded, pi_lower):
    data = json.loads((DATA / file_name).read_text(encoding="utf-8"))
    degree = data["degree"]
    if rounded:
        radius = Fraction(1, 4)
        # t=sqrt(4u+r^2)=r+2(1-r)z, z in [0,1]. Then h(u)=1+u-t.
        t = {(0, 0): radius, (1, 0): 2*(1-radius)}
        u_of_z = combine((Fraction(1, 4), multiply(t, t)),
                         (-radius**2/4, ONE))
        h_of_z = combine((1, ONE), (1, u_of_z), (-1, t))
        boundary_factor = combine(
            (1, multiply(combine((1, ONE), (-1, U), (-1, V)),
                         combine((1, ONE), (-1, U), (-1, V)))),
            (-4, multiply(U, V)),
            (-radius**2, ONE),
        )
        require(evaluate(u_of_z, 0, 0) == 0
                and evaluate(u_of_z, 1, 0) == 1-radius
                and all(coefficient >= 0 for coefficient in u_of_z.values()),
                "diamond parameter spans the horizontal support")
        # The vertical limit is positive and decreasing from 1-r to zero.
        require(h_of_z == {(0, 0): Fraction(3, 4),
                            (1, 0): Fraction(-21, 16),
                            (2, 0): Fraction(9, 16)}
                and evaluate(h_of_z, 1, 0) == 0 and half_height_sq == 1-radius,
                "diamond vertical support")
        x_basis, y_basis = shifted_chebyshev(degree, U), shifted_chebyshev(degree, V)
    else:
        require(Fraction(data["semiaxes_parameter"]) == a, "oval parameter")
        h_of_z = multiply(combine((1, ONE), (-1, U)),
                          combine((1, ONE), (Fraction(-1, 2), U)))
        u_of_z = U
        boundary_factor = combine((1, h_of_z), (-1, V))
        x_basis, y_basis = monomial_basis(degree, 0), monomial_basis(degree, 1)

    require(torsion == half_height_sq/2, f"{name} strip torsion")
    quotients = {
        key: from_coefficients(values, data["denominator"], degree, x_basis, y_basis)
        for key, values in data["functions"].items()
    }
    polys = {key: multiply(boundary_factor, poly) for key, poly in quotients.items()}
    boundary = endpoint_substitution(boundary_factor, u_of_z, h_of_z)
    trace = combine(*((value, {(i, 0): 1}) for (i, _), value in boundary.items()))
    require(not trace, f"{name}: boundary factor has zero trace")
    # Both coordinate reflections preserve u and v. At the two tip points
    # the same trace identity holds at z=1, where h(z)=0.
    print(f"{name}: zero boundary trace for {len(polys)} factored polynomials")

    error = Fraction(0)
    previous = ONE
    for moment, eta in enumerate(targets, 1):
        poly = polys[f"moment{moment}"]
        residual = combine((-1, laplacian(poly, a)), (-1, previous))
        magnitude_bound(residual, u_of_z, h_of_z, eta,
                        f"{name} moment {moment} residual")
        error = torsion * (eta + error)
        previous = poly

    eigenfunction = polys["eigenfunction"]
    residual = combine((-1, laplacian(eigenfunction, a)), (-sig, eigenfunction))
    magnitude_bound(residual, u_of_z, h_of_z, e_eta, f"{name} eigen residual")
    if rounded:
        # The small rectangle is within the open diamond, and the following
        # bound uses 0<=u,v<=1/16, independently of the parametrization.
        require(Fraction(1, 4)+Fraction(1, 4) < 1
                and Fraction(7, 8)**2-4*Fraction(1, 16)**2-radius**2 > 0,
                "diamond contains the small rectangle")
    else:
        require(evaluate(h_of_z, Fraction(1, 16), 0) > Fraction(1, 16),
                "oval contains the small rectangle since H decreases")
    inner = {(i, j): value / Fraction(16)**(i+j)
             for (i, j), value in eigenfunction.items()}
    inner_min, _, inner_leaves = certify_box(inner, Fraction(1, 2), None,
                                            f"{name} inner eigenfunction")
    print(f"{name} inner eigenfunction: >= {decimal_bound(inner_min)}"
          f" > 1/2 ({inner_leaves} boxes)")

    # (max area)/(inner area * (1/2)^2) <= 64, so spectral distance <= 8 eta.
    require(4*a / ((a/4)*Fraction(1, 2)**2) == 64, f"{name} L2 factor")
    eig_lower = sig - 8*e_eta
    eig_upper = sig + 8*e_eta
    # Both first even excitations are tested on the enclosing rectangle.
    half_width_sq = a**2 * half_height_sq if rounded else a**2
    second_even_lower = pi_lower**2/4 * min(
        9/half_width_sq+1/half_height_sq, 1/half_width_sq+9/half_height_sq
    )
    require(0 < eig_lower < eig_upper < second_even_lower,
            f"{name} spectral enclosure isolates ground state")
    print(f"{name}: lambda_1 in [{decimal_bound(eig_lower)}, "
          f"{decimal_bound(eig_upper)}], second even-even eigenvalue >= "
          f"{decimal_bound(second_even_lower)}")
    moment_lower = evaluate(previous, 0, 0)-error
    require(moment_lower > 0, f"{name} moment lower bound positive")
    normalized = eig_lower**len(targets) * moment_lower
    require(normalized > benchmark, f"{name} B_{len(targets)} threshold")
    print(f"{name}: B_{len(targets)} >= {decimal_bound(normalized)}"
          f" > {decimal_bound(benchmark)}")


def main():
    pi_lower, _ = pi_interval()
    audit("rounded diamond", "rounded_diamond_certificate.json",
          Fraction(11, 5), Fraction(3, 4), Fraction(3, 8),
          Fraction("5.91328"), Fraction("0.0002"),
          (Fraction("0.00012"), Fraction("0.000027")),
          Fraction("1.5835"), True, pi_lower)
    audit("quartic oval", "oval_certificate.json",
          Fraction(27, 10), Fraction(1), Fraction(1, 2),
          Fraction("3.35094"), Fraction(1, 20000),
          (Fraction(1, 20000), Fraction(1, 100000), Fraction(1, 1000000)),
          Fraction("1.6170"), False, pi_lower)
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
