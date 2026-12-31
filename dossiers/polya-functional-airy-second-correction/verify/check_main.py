"""Sanity checks for PROOF_NOTE.md using only the Python 3 standard library.

The spectral check solves the reduced one-dimensional problem only.
All bounds in the note are analytic and independent of these checks.
"""

from fractions import Fraction as F
from math import fsum, pi
from random import Random


def kernel(b, s):
    return F(1) if b == 1 else min(F(1), (1 - s) / (1 - b))


def check_mixture(atoms):
    # Each entry gives the side, location and unnormalized mass.
    total = sum(w for _, _, w in atoms)
    atoms = [(side, b, F(w, total)) for side, b, w in atoms]
    mean = sum(b * w for _, b, w in atoms)
    second = sum(b**2 * w for _, b, w in atoms)
    excess = sum(w * b**2 * (1 + b) for _, b, w in atoms) / (1 + mean)
    assert mean**2 <= second <= 2 * excess
    points = sorted({F(0), F(1), F(1, 2)} | {b for _, b, _ in atoms})
    for i in [0, 1]:
        group = [(b, w) for side, b, w in atoms if side == i]
        mass = sum(w for b, w in group)
        slope = sum(w * (1 + b + 10 * b**2) for b, w in group)
        offset = sum(w * b**2 * (1 + b) / 2 for b, w in group if b > F(1, 2))
        # Piecewise linear functions attain the extreme differences at knots.
        for s in points:
            length = sum(w * kernel(b, s) for b, w in group)
            assert length <= slope * (1 - s) + offset
            assert mass - length >= mass * s - mean

    def length(s):
        return sum(w * kernel(b, s) for _, b, w in atoms)

    # Simpson integration is exact on each polynomial piece, including
    # the left limit at 1 for a positive plateau.
    def moment(k):
        def integrand(s):
            return k * s ** (k - 1) * length(s)

        return sum((r - l) * (integrand(l) + 4 * integrand((r + l) / 2)
                              + integrand(r)) / 6
                   for l, r in zip(points, points[1:]))

    assert moment(1) == (1 + mean) / 2
    assert 2 * moment(3) / moment(1) == 1 + excess


def check_levels():
    rng = Random(37821)
    near = F(1, 10**8)
    special = [F(0), near, F(1, 2) - near, F(1, 2),
               F(1, 2) + near, 1 - near, F(1)]
    for b in special:
        check_mixture([(0, b, 1), (1, b, 10**9)])
    for _ in range(150):
        atoms = [(0, F(0), 1), (1, F(0), rng.choice([1, 10**9]))]
        for i in range(7):
            b = rng.choice(special + [F(rng.randrange(1001), 1000)])
            atoms.append((rng.randrange(2), b, rng.randrange(1, 200)))
        check_mixture(atoms)
    print("157 exact rational mixture checks passed")


def shoot(root, samples=None):
    """Integrate y''=x*y backwards from y(12)=0 by fourth-order Runge-Kutta."""
    n = 6000
    h = (root - 12) / n
    y, dy = 0.0, -1.0
    for i in range(n):
        x = 12 + i*h
        k1, l1 = dy, x*y
        k2, l2 = dy + h*l1/2, (x + h/2)*(y + h*k1/2)
        k3, l3 = dy + h*l2/2, (x + h/2)*(y + h*k2/2)
        k4, l4 = dy + h*l3, (x + h)*(y + h*k3)
        y += h*(k1 + 2*k2 + 2*k3 + k4)/6
        dy += h*(l1 + 2*l2 + 2*l3 + l4)/6
        if samples is not None:
            # Simpson weights, omitting y(12)=0 and a common factor.
            weight = 1 if i+1 == n else (4 if i % 2 == 0 else 2)
            samples.append(((i+1-n)*h, weight*y*y))
    return y, dy


def first_root(component, lo, hi):
    left = shoot(lo)[component]
    assert left * shoot(hi)[component] < 0
    for _ in range(44):
        mid = (lo + hi)/2
        if left * shoot(mid)[component] > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi)/2


def grid_energy(potential, step):
    """Lowest centered-difference energy for an even potential on (-6,6)."""
    # The positive ground state is even. In the orthonormal even basis
    # the scaled off-diagonals are -sqrt(2) at the origin and -1 elsewhere.
    # Eliminate from the outer edge, testing positive definiteness of H-E.
    h2 = step**2
    outer = potential[:0:-1]

    def below_ground(e):
        # If the previous pivot is 1+r, then 1-1/(1+r) = r/(1+r).
        correction = 1.0
        for value in outer:
            r = correction + (value-e)*h2
            if r <= -1:
                return False
            correction = r/(1+r)
        return 2*correction + (potential[0]-e)*h2 > 0

    lo, hi = 0.0, 40.0
    assert below_ground(lo) and not below_ground(hi)
    for _ in range(46):
        mid = (lo + hi)/2
        if below_ground(mid):
            lo = mid
        else:
            hi = mid
    return (lo + hi)/2


def check_airy():
    scale = (4 * pi**2) ** (1 / 3)
    root = first_root(1, -1.5, -0.5)
    mu = -root * scale**2
    half_line = -first_root(0, -2.5, -2.0) * (2 * pi**2) ** (2 / 3)
    assert half_line > mu
    samples = []
    shoot(root, samples)

    def raw_moment(k):
        return fsum((x/scale)**k * mass for x, mass in samples)

    norm = raw_moment(0)
    assert abs(4 * pi**2 * raw_moment(1) / norm - 2 * mu / 3) < 1e-10
    B = 12 * pi**2 * raw_moment(2) / norm
    c_star = mu / (3 * pi**2)
    print(f"mu={mu:.9f}  half-line={half_line:.9f}  c_star={c_star:.9f}")
    print(f"B={B:.9f}  corrected B={B - mu**2 / (9 * pi**2):.9f}")

    # Centered differences on (-6,6) after Airy rescaling. Subtract
    # the discrete Airy value to suppress the leading mesh error.
    step = 0.0005
    n = round(6 / step)
    grid = [step*i for i in range(n)]
    mu_grid = grid_energy([4 * pi**2 * t for t in grid], step)
    assert abs(mu_grid - mu) < 1e-5
    estimates = []
    for c in [0, c_star, 2 * c_star]:
        target = B - 2 * mu * c / 3 + pi**2 * c**2
        values = []
        for q in [0.02, 0.005, 0.00125, 0.0003125]:
            b = c * q
            slopes = [2 * (1 - b) * t for t in grid]
            assert q * slopes[-1] < 1
            potential = [pi**2 * s * (2-q*s) / (1-q*s)**2 for s in slopes]
            e = grid_energy(potential, step)
            values.append((e - mu_grid) / q + c**2 * (pi**2 + q * e))
        print(f"c={c:.6f}  " + "  ".join(f"{x:.6f}" for x in values)
              + f"  predicted={target:.6f}")
        assert abs(values[-1] - target) < 0.01
        assert abs(values[-1] - target) < abs(values[0] - target)
        estimates.append(values[-1])
    assert estimates[1] < min(estimates[0], estimates[2])
    assert abs(estimates[0] - estimates[1] - mu**2/(9*pi**2)) < 0.002


if __name__ == "__main__":
    check_levels()
    check_airy()
