"""Numerical cross-checks for PROOF_NOTE.md. Run with standard Python 3."""
from math import cos, fsum, log, pi, sin


S = pi / 2 + log(2) - pi**2 / 8
C = pi**2 / (8 * S)


def check_mean():
    # Bound the omitted tail by sum_{j>N} j^-3 <= 1/(2N^2).
    n = 100_000
    odd_sum = fsum(1 / (j * j * (2 * j - 1)) for j in range(1, n + 1, 2))
    assert 0 < S - odd_sum < 0.5 / n**2
    samples = [
        fsum(sin(j * k * pi / 128) ** 2 / (j * j * (2 * j - 1))
             for j in range(1, 4097))
        for k in range(129)
    ]
    assert max(range(len(samples)), key=samples.__getitem__) == 64
    assert max(abs(a - b) for a, b in zip(samples, reversed(samples))) < 1e-14
    assert all(samples[k] < samples[k+1] for k in range(64))
    print(f"Sharp quotient {C:.12f}, ellipse {pi**2 / 8:.12f}")


def polynomial_test(order, count=8192):
    # Use v=2u=(1-r^2)/2 + tau sum a_j r^(2j) cos(2j theta).
    # Find the nearby zero in rho=r^2, integrate v/2 exactly on each
    # ray, and dilate to area pi. Use the centered symmetric difference.
    modes = [(j, 4 * (-1)**(j//2) / (pi * j * (2*j-1)))
             for j in range(1, order + 1, 2)]
    rays = [[(j, a * cos(4*pi*j*(k+0.5)/count)) for j, a in modes]
            for k in range(count)]
    norm = 2*pi * fsum(abs(fsum(c for j, c in ray)) for ray in rays) / count
    q = pi * fsum((2*j - 1) * a**2 for j, a in modes)
    predicted = 2*pi * q / norm**2
    assert predicted >= C - 1e-6
    if order == 1:
        assert abs(predicted - pi**2/8) < 1e-6

    def quotient(tau):
        radii_squared, integrals = [], []
        assert tau * sum(j * abs(a) * 1.05**(j-1) for j, a in modes) < 0.5
        for ray in rays:
            rho = 1.0
            for _ in range(5):
                v = (1-rho)/2 + tau * fsum(c * rho**j for j, c in ray)
                dv = -0.5 + tau * fsum(j*c*rho**(j-1) for j, c in ray)
                rho -= v / dv
            assert 0.95 < rho < 1.05
            assert abs((1-rho)/2 + tau*fsum(c*rho**j for j, c in ray)) < 1e-14
            radii_squared.append(rho)
            integrals.append(rho/2 - rho**2/4 + tau * fsum(
                c * rho**(j+1)/(j+1) for j, c in ray))
        mean = fsum(radii_squared) / count
        asymmetry = fsum(abs(rho/mean - 1) for rho in radii_squared) / count
        deficit = 1 - 4 * fsum(integrals) / (count * mean**2)
        return deficit / asymmetry**2

    values = [quotient(t) for t in (0.008, 0.002, 0.0005)]
    print(f"N={order:2d}  linearized {predicted:.9f}  "
          + "  ".join(f"{v:.9f}" for v in values))
    assert abs(values[-1] - predicted) < 1e-5
    assert abs(values[-1] - predicted) < abs(values[0] - predicted)


def check_distant_disk():
    # Squared radii 1-d and d, centers ten apart. A unit disk can meet
    # only one component. Center at the larger disk. The missing annulus
    # contributes pi*d^2/2 to t^2, and the distant disk contributes pi*d.
    for d in (0.1, 0.01, 0.0001):
        torsion = pi/8 * ((1-d)**2 + d**2)
        deficit = pi/2 - 4*torsion
        moment = pi * (d + d*d/2)
        area_difference = 2*pi*d
        assert abs(deficit/moment - 1) < 1.51*d
        assert 2*pi*deficit / area_difference**2 > C
    print("Distant component checks passed.")


if __name__ == "__main__":
    check_mean()
    for degree in (1, 3, 7, 15):
        polynomial_test(degree)
    check_distant_disk()
