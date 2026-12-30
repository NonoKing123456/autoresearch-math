"""Independent arclength-energy enclosures for rectangles and bodies with caps.

Run with python verify/audit_a_check.py. Only the standard library is needed.
The boundary consists of two unit horizontal sides and two outward caps.
The calculation uses neither diameter coordinates nor the proof's cap lemma.
"""

from dataclasses import dataclass
from decimal import Decimal as D, localcontext
from random import Random


ZERO = D(0)
ONE = D(1)
PI = D("3.14159265358979323846264338327950288419716939937510582097494459230781640628620899")


@dataclass(frozen=True)
class Cap:
    # Each cap is specified at unit strip width. Moment integrates the
    # distance outward from its base against arclength.
    depth: D
    length: D
    moment: D
    area: D


def wedge(depth, tip_height):
    # Base endpoints (0,0), (0,1), apex (depth, tip_height).
    length = (depth**2 + tip_height**2).sqrt() + (depth**2 + (1-tip_height)**2).sqrt()
    return Cap(depth, length, depth * length / 2, depth / 2)


def long_sides_energy(w):
    # Ordered same-side pairs give 2/3. Opposite sides give
    # 4 times the integral of (1-x)*sqrt(x*x+w*w) from 0 to 1.
    hyp = (1 + w*w).sqrt()
    first = (hyp + w*w * ((1+hyp)/w).ln()) / 2
    moment = (hyp**3 - w**3) / 3
    return D(2)/3 + 4*(first - moment)


def finite_part_bounds(w, left, right):
    assert ZERO < w < ONE
    energy = long_sides_energy(w)
    slack = ZERO
    # For one point on a cap and one on a long side, horizontal
    # separation is x+u, where u is its outward coordinate. The mean
    # over x in [0,1] is 1/2+u. Integrate the upper error w on x<w
    # and w*w/(2*x) on x>=w. Each cap meets four ordered side pairs.
    kernel_bound = w*w * (1 - w.ln()/2)
    for cap in (left, right):
        length = w * cap.length
        energy += 4*(length/2 + w*w*cap.moment)
        slack += 4*length*kernel_bound
        # Both points on this cap lie in a box of size w by w*depth.
        slack += length**2 * w * (1 + cap.depth**2).sqrt()

    # Opposite caps have horizontal separation at least 1. Integrate
    # that distance exactly, with at most w*w/2 extra per ordered pair.
    pair_mass = 2*w*w*left.length*right.length
    energy += pair_mass + 2*w**3*(left.moment*right.length + right.moment*left.length)
    slack += pair_mass*w*w/2
    perimeter = 2 + w*(left.length + right.length)
    area = w + w*w*(left.area + right.area)
    a = area/perimeter**2
    low = (energy - perimeter**3/6)*perimeter/area**2 + 4*a.ln()
    high = low + slack*perimeter/area**2
    # Numerical padding dominates 140-digit decimal roundoff, including
    # cancellation at the smallest tested w, and the quoted pi precision.
    return low - D("1e-65"), high + D("1e-65")


def predicted_offset(left, right):
    # Expanding the perimeter cube in the original coordinates and
    # collecting the cap masses and first moments gives this difference
    # from the rectangle constant. For a stadium this is 12-pi^2.
    return 2*sum(1 - cap.length**2 + 4*cap.moment for cap in (left, right))


def run():
    rectangle = Cap(ZERO, ONE, ZERO, ZERO)
    semicircle = Cap(ONE/2, PI/2, ONE/2, PI/8)
    target = -6 - 4*D(2).ln()
    cases = [
        ("rectangle", rectangle, rectangle, ZERO),
        ("stadium", semicircle, semicircle, 12 - PI**2),
        ("one semicircle", rectangle, semicircle, (12 - PI**2)/2),
    ]
    # Include maximal asymmetry, flat caps, very steep wedges, and
    # unrelated cap slopes at opposite ends.
    rng = Random(88025)
    wedges = [wedge(ONE, ZERO), wedge(ONE, ONE), wedge(D("1e-9"), ONE/2)]
    wedges += [wedge(D(rng.randrange(2001))/1000, D(rng.randrange(1001))/1000)
               for _ in range(72)]
    for i, left in enumerate(wedges):
        right = wedges[-1-i]
        offset = predicted_offset(left, right)
        assert offset >= -D("1e-65"), (i, offset)
        cases.append((f"wedges {i}", left, right, offset))

    for bits in (24, 56, 100):
        w = D(2)**(-bits)
        worst = ZERO
        for name, left, right, offset in cases:
            low, high = finite_part_bounds(w, left, right)
            goal = target + offset
            error = max(abs(low-goal), abs(high-goal))
            # The entire energy enclosure must be close to the predicted
            # constant. Merely containing the prediction is insufficient.
            assert low <= high and error < 500*w*(1-w.ln()), (name, bits, low, high, goal)
            if name == "stadium":
                assert low > target + 2
            worst = max(worst, error)
        print(f"2^-{bits}: {len(cases)} enclosures, largest deviation {worst:.4e}")

    lo, hi = finite_part_bounds(w, semicircle, semicircle)
    limit = 12 - PI**2
    error = max(abs(lo-target-limit), abs(hi-target-limit))
    print(f"Stadium offset at 2^-{bits}: {limit:.16f} to within {error:.4e}")
    print("All checks passed.")


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 140
        run()
