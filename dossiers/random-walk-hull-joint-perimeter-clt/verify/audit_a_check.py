"""Cold audit. Run with python -I -S verify/audit_a_check.py."""

from itertools import accumulate, product
from math import ceil, exp, fsum, hypot, isclose, pi, prod, sin, sqrt
from random import Random


def hull_excess(path, sign):
    """Upper slice endpoint at each integer, found by enumerating all chords."""
    heights = list(accumulate((sign * x for x in path), initial=0))
    top = heights.copy()
    for left in range(len(path)):
        for right in range(left + 2, len(heights)):
            for t in range(left + 1, right):
                numerator = (right - t) * heights[left] + (t - left) * heights[right]
                top[t] = max(top[t], numerator / (right - left))
    return fsum((b - a)**2 / (1 + hypot(1, b - a)) for a, b in zip(top, top[1:]))


def check_cycle_transform(law, n):
    """Test marginal laws via Laplace transforms and the cycle containing label 1."""
    mass = sum(law.values())
    assert sum(x * w for x, w in law.items()) == 0
    for rate in (0.03, 1.7):
        prediction = [1.0]
        transforms = []
        sums = {0: 1}
        for j in range(1, n + 1):
            updated = {}
            for total, count in sums.items():
                for x, weight in law.items():
                    updated[total + x] = updated.get(total + x, 0) + count * weight
            sums = updated
            transforms.append(fsum(count * exp(-rate * total**2 / (j + hypot(j, total)))
                                   for total, count in sums.items()) / mass**j)
            # The distinguished cycle has uniform size on 1,...,j.
            prediction.append(fsum(a * b for a, b in zip(transforms, reversed(prediction))) / j)
        for sign in (-1, 1):
            observed = fsum(prod(law[x] for x in path) * exp(-rate * hull_excess(path, sign))
                            for path in product(law, repeat=n)) / mass**n
            assert isclose(observed, prediction[n], rel_tol=3e-13), (law, n, sign, rate)


def wedge_cdf(x, y, r):
    terms = [1.0]
    for k in range(1, 3 + ceil(sqrt(49 / (x + y)))):
        a = k + (k - 1) * r
        b = k - 1 + k * r
        terms.extend((
            -exp(-2 * a * (k * x + (k - 1) * y)),
            -exp(-2 * b * ((k - 1) * x + k * y)),
            exp(-2 * k * ((k + (k + 1) * r) * x + b * y)),
            exp(-2 * k * (a * x + (k + 1 + k * r) * y)),
        ))
    return fsum(terms)


def spectral_bridge_cdf(v, w, z):
    """Dirichlet heat kernel / free kernel on (0,1) at duration 1/z.

    Divide the distance above the lower line by the wedge width. In time
    u=(1+r)t/(x+y+(1+r)t), this is a Gaussian bridge from v to w
    with covariance (min(u,s)-u*s)/z.
    """
    time = 1 / z
    free = exp(-(w - v)**2 / (2 * time)) / sqrt(2 * pi * time)
    modes = ceil(sqrt(180 / (pi**2 * time)))
    killed = 2 * fsum(sin(k * pi * v) * sin(k * pi * w) * exp(-k*k*pi*pi*time / 2)
                      for k in range(1, modes + 1))
    return killed / free


def check_wedges():
    rng = Random(197007)
    cases = list(product((0.0001, 0.1, 0.5, 0.97, 0.9999),
                         (0.001, 0.2, 0.5, 0.999), (0.1, 0.7, 2, 9, 20)))
    cases.extend((rng.random(), rng.random(), 10**rng.uniform(-1, 1.3))
                 for _ in range(120))
    for v, w, z in cases:
        r = w / (1 - w)
        width = z / (1 + r)
        observed = wedge_cdf(width * (1 - v), width * v, r)
        expected = spectral_bridge_cdf(v, w, z)
        assert abs(observed - expected) < 3e-11, (v, w, z, observed, expected)
    return len(cases)


def bridge_density(v, cutoff):
    """Contribution to c after integrating the bridge images over z and w.

    z=(x+y)(1+r), v=y/(x+y), w=r/(1+r), so dx dy dr=z dz dv dw.
    In units of 2z the direct and reflected heat-kernel image rates are
    m(m+w-v) and (m+v)(m+w). The product of the two single-wall
    exponentials has rate vw+(1-v)(1-w). Integration in z gives
    1/(4 rate^2). Integration in w uses int_0^1 (a+bw)^-2=1/(a(a+b)).
    After the marginal terms cancel, pair the direct images +/-1 with
    the product term before taking either endpoint limit in v.
    """
    def image_pair(k):
        left, right = k - v, k - 1 + v
        direct = (1 / (left * (left + 1)) + 1 / (right * (right + 1))) / k**2
        reflected = (1 / left**2 + 1 / right**2) / (k * (k - 1))
        return direct - reflected

    first = -1 / (2 - v) - 1 / (1 + v)
    return (first + fsum(image_pair(k) for k in range(2, cutoff + 1))) / 4


def integrated_covariance(cutoff, levels):
    # Romberg quadrature. The integrand has removable endpoint singularities.
    row = [(bridge_density(0, cutoff) + bridge_density(1, cutoff)) / 2]
    for level in range(1, levels + 1):
        panels = 2**level
        new_nodes = fsum(bridge_density(i / panels, cutoff) for i in range(1, panels, 2))
        updated = [row[0] / 2 + new_nodes / panels]
        for j, previous in enumerate(row, start=1):
            updated.append(updated[-1] + (updated[-1] - previous) / (4**j - 1))
        row = updated
    return row[-1]


if __name__ == "__main__":
    for law in ({0: 1}, {-1: 1, 1: 1}, {-3: 2, 0: 7, 2: 3}, {-1: 997, 997: 1}):
        for n in (1, 3, 6):
            check_cycle_transform(law, n)
    print("Both hull transforms agree with the cycle recursion for 12 laws and sizes.")
    print(f"Dirichlet heat kernel agrees with the wedge formula in {check_wedges()} cases.")
    rough = integrated_covariance(1500, 5)
    mixed = integrated_covariance(6000, 7)
    assert abs(mixed - rough) < 4e-11, (mixed, rough)
    perimeter = 1.5 + 2 * mixed
    assert abs(perimeter - 0.6096494355112) < 4e-13, perimeter
    print(f"Integrated bridge covariance {mixed:.14f}, perimeter coefficient {perimeter:.14f}")
