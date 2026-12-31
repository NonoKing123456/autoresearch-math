"""Independent numerical audit. Run with python verify/audit_a_check.py.

Flatten the entire polygon radially onto a disk and keep its FULL periodic
boundary trace. No independent cells, matching assumptions or crossover
formula enter the enclosure. For boundary trace v the disk's least
Dirichlet energy is 2*pi*sum |k| |v_hat[k]|^2 by harmonic extension.
The resulting Robin minimum for data q has multiplier lambda*|k|/(lambda+|k|).

Bounds include angular sampling and Fourier truncation errors. The floating
point FFT, geometry and elementary functions are not interval arithmetic.
Requires NumPy and SciPy.
"""
from math import ceil, log2, pi, sqrt, tan
import numpy as np
from scipy.optimize import brentq


def full_circle_interval(half_gaps, beta, samples_per_side=256):
    a = np.asarray(half_gaps, dtype=float)
    n = len(a)
    assert np.all(a > 0) and max(a) < pi / 2 and abs(sum(a) - pi) < 1e-10
    tangents = np.tan(a)
    r = sqrt(pi / tangents.sum())
    lam = beta * r
    c = r*r * (1 + sum(tangents**3) / (3*tangents.sum()))
    endpoints = np.r_[0., 2*np.cumsum(a)]
    endpoints[-1] = 2*pi
    m = 1 << ceil(log2(n*samples_per_side))
    angles = (np.arange(m) + 0.5) * (2*pi/m)
    j = endpoints.searchsorted(angles) - 1
    x = np.minimum(angles-endpoints[j], endpoints[j+1]-angles)
    q = -0.25*r*r*np.tan(x)**2

    # q_h is constant on each sampling bin. Use exact magnitudes of its
    # low Fourier coefficients. Parseval bounds ALL omitted modes, including
    # the Nyquist mode. A constant shift costs zero and improves subtraction.
    q -= q.mean()
    k = np.arange(1, m//2)
    power = 2 * abs(np.fft.rfft(q)[1:-1] / m * np.sinc(k/m))**2
    tail = np.mean(q*q) - power.sum()
    assert tail >= -1e-14*np.mean(q*q)
    low = 2*pi * np.dot(lam*k/(lam+k), power)
    high = low + 2*pi*lam*max(0., tail)

    # sqrt(minimum) is a seminorm in the target modulo constants, bounded
    # by sqrt(lambda)*L2. Q is globally Lipschitz even across vertex rays.
    t = tangents.max()
    lipschitz = 0.5*r*r*t*(1+t*t)
    error = sqrt(2*pi*lam/3) * lipschitz*pi/m
    # Squared largest singular value of the shear in log-polar coordinates.
    # This also dominates the boundary Jacobian sec(x)^2 after removing r.
    distortion = ((sqrt(4+t*t)+t)/2)**2
    base = pi*(1-r)/(2*beta) + pi*(1-c)/8
    return np.array([base + max(0., sqrt(low)-error)**2/distortion,
                     base + distortion*(sqrt(high)+error)**2])


def density(s, b):
    k = np.arange(1, 20001, dtype=float)
    t = b/s
    return pi**3/(12*b*s*s) + pi/s**3 * np.sum(t/(k**3*(k+t)))


def square_reference(beta, count=120):
    """Separate variables on (-r,r)^2 using the even Robin modes in x."""
    r = sqrt(pi)/2
    value = 0.
    for j in range(count):
        z = brentq(lambda z: z*np.sin(z) - beta*r*np.cos(z), j*pi, (j+.5)*pi)
        wave = z/r
        projection = (2*r*np.sin(z)/z)**2 / (r*(1+np.sin(2*z)/(2*z)))
        h = np.tanh(z)
        value += projection * 2*r/wave**2 * (1-beta*h/(z*(wave*h+beta)))
    # Each omitted positive torsion term is <= 8*r^4/(j*pi)^4.
    tail = 8*r**4 / (3*pi**4*(count-1)**3)
    deficit = pi/8 + pi/(2*beta) - value
    return deficit-tail, deficit


def check_square():
    for beta in (.03, 1., 40., 500.):
        lo, hi = full_circle_interval(np.full(4, pi/4), beta, 2048)
        left, right = square_reference(beta)
        assert lo <= left <= right <= hi, (beta, lo, left, right, hi)
    print("Square enclosures contain the separated Robin solution for four parameters.")


def gaps(n, family):
    if family == "regular":
        return np.full(n, pi/n)
    if family == "two blocks":
        # Equal length semicircles with densities 1/2 and 3/2.
        return np.r_[np.full(n//4, 2*pi/n), np.full(3*n//4, 2*pi/(3*n))]
    if family == "atom":
        # n/2 tiny gaps adjacent to 0; the other n/2 fill the circle.
        return np.r_[np.full(n//2, pi/n**5), np.full(n//2, 2*pi/n-pi/n**5)]
    if family == "alternating":
        # Same weak limit as regular, but alternating wide and collapsed gaps.
        return np.tile([pi/n**5, 2*pi/n-pi/n**5], n//2)
    raise ValueError(family)


def check_limits():
    for b in (.1, 1., 5.):
        targets = {"regular": density(1,b),
                   "two blocks": (density(.5,b)+density(1.5,b))/2,
                   "atom": density(.5,b)}
        for family, target in targets.items():
            for n in (128, 512, 1024):
                scaled = n**3 * full_circle_interval(gaps(n,family), b*n, 512)
                assert 0 < scaled[0] <= scaled[1]
                err = max(abs(scaled/target-1))
                if n == 128:
                    initial = err
            assert err < .04 and err < initial, (family, b, scaled, target)
            print(f"{family}, b={b:g}, N={n}: [{scaled[0]:.6f}, "
                  f"{scaled[1]:.6f}], target {target:.6f}")
        n = 512
        scaled = n**3 * full_circle_interval(gaps(n,"alternating"), b*n, 512)
        assert scaled[0] > 2*density(1,b)
        print(f"Alternating gaps, b={b:g}: lower bound {scaled[0]:.6f}, "
              f"uniform weak-limit cost {density(1,b):.6f}")


if __name__ == "__main__":
    check_square()
    check_limits()
