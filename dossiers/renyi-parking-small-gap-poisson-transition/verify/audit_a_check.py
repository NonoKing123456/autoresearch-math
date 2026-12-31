"""Independent finite-gap audit. Run with Python 3 and SciPy."""

from bisect import insort
from fractions import Fraction
from functools import lru_cache
from math import floor, log, sqrt
from random import Random

from scipy.integrate import quad


def records_at_saturation(starts, epochs, diameter, cutoff):
    """Assign each short final gap to its younger car, with epoch zero for guards."""
    owners = set()
    for left, right in zip(starts, starts[1:]):
        if right - left - diameter <= cutoff:
            owners.add(max(epochs[left], epochs[right]))
    owners.discard(0)
    return len(owners)


def enumerate_histories(boundary, diameter, cutoff):
    # All currently feasible lattice sites have the same arrival rate.
    histogram = {}
    leaves = 0

    def visit(history, feasible, mass):
        nonlocal leaves
        if not feasible:
            starts = sorted([0, boundary, *history])
            epochs = {z: i for i, z in enumerate(history, start=1)}
            epochs[0] = epochs[boundary] = 0
            k = records_at_saturation(starts, epochs, diameter, cutoff)
            histogram[k] = histogram.get(k, 0) + mass
            leaves += 1
            return
        branch_mass = mass / len(feasible)
        for z in feasible:
            visit(history + (z,), [x for x in feasible if abs(z-x) > diameter],
                  branch_mass)

    visit((), range(diameter+1, boundary-diameter), Fraction(1))
    assert sum(histogram.values()) == 1
    return (sum(k*p for k, p in histogram.items()),
            sum(k*(k-1)*p for k, p in histogram.items()), leaves)


def split_moments(slack, diameter, cutoff):
    # Lattice forms of (5) and (6). Positive-integer offsets exclude contact.
    @lru_cache(maxsize=None)
    def moments(s):
        if s <= 1:
            return 0, 0
        offsets = range(1, s)
        f = Fraction(min(s-1, 2*cutoff)) + 2*sum(moments(u-diameter)[0] for u in offsets)
        g = 2*sum(moments(u-diameter)[1] for u in offsets)
        g += 2*sum(moments(u-diameter)[0]*moments(s-u-diameter)[0] for u in offsets)
        if s > diameter:
            g += 4*sum(moments(s-u-diameter)[0] for u in range(1, cutoff+1))
        return f/(s-1), Fraction(g, s-1)

    return moments(slack)


def check_exact():
    cases = leaves = 0
    for diameter, cutoff in ((5, 1), (9, 2)):
        for boundary in range(diameter+1, 5*diameter+7):
            f, g, n = enumerate_histories(boundary, diameter, cutoff)
            assert (f, g) == split_moments(boundary-2*diameter, diameter, cutoff), (
                boundary, diameter, cutoff, f, g)
            cases += 1
            leaves += n
    print(f"{cases} exact lattice moment comparisons across {leaves} terminal histories")


def continuous_moments(s, eps):
    """Integrate (5)-(6) up to slack 3, splitting at singularities and kinks."""
    def primitive(t):
        # Integral up to t of the one-insertion probability.
        if t <= 0:
            return 0.
        return t if t <= 2*eps else 2*eps*(1+log(t/(2*eps)))

    def daughter(t):
        if t <= 0:
            return 0., 0.
        if t <= 1:
            return min(1., 2*eps/t), 0.
        assert t <= 2
        f = (2*eps + 2*primitive(t-1))/t
        g = 4*(primitive(t-1)-primitive(t-1-eps))/t
        return f, g

    if s <= 0:
        return 0., 0.
    # u-1 and s-u-1 can cross any of the daughter breakpoints.
    knots = (0., 2*eps, 1., 1.+eps, 1.+2*eps, 1.+3*eps)
    points = {k+1 for k in knots} | {s-k-1 for k in knots} | {eps, s-eps}
    def integral(func):
        return quad(func, 0, s, points=sorted(p for p in points if 0 < p < s),
                    epsabs=1e-12)[0]

    f = min(1., 2*eps/s) + 2/s*integral(lambda u: daughter(u-1)[0])
    if s <= 1:
        return f, 0.
    def pair_density(u):
        left, pair = daughter(u-1)
        right, _ = daughter(s-u-1)
        return 2*pair + 2*left*right + 4*(u <= eps)*right
    return f, integral(pair_density)/s


def sample_continuous(slack, eps, rng):
    boundary = 2.+slack
    starts = [0., boundary]
    epochs = {0.: 0, boundary: 0}
    while True:
        feasible = [(a+1, b-a-2) for a,b in zip(starts, starts[1:]) if b-a > 2]
        if not feasible:
            return records_at_saturation(starts, epochs, 1., eps)
        pos = rng.random()*sum(width for _,width in feasible)
        for lo, width in feasible:
            if pos < width:
                z = lo+pos
                insort(starts, z)
                epochs[z] = len(epochs)-1
                break
            pos -= width
        else:
            raise ArithmeticError("feasible length lost to rounding")


def check_continuous():
    rng = Random(19780102)
    cases = 0
    runs = 16000
    for eps in (.0125, .2):
        for s in (0., eps, 2*eps, 2.01*eps, 1., 1.+eps/2,
                  1.+3*eps, 2., 2.+eps, 3.):
            f, g = continuous_moments(s, eps)
            observed = [sample_continuous(s, eps, rng) for _ in range(runs)]
            cap = floor(1+s)
            for total, mean, bound in ((sum(observed), f, cap),
                                       (sum(k*(k-1) for k in observed), g, cap*(cap-1))):
                # Bernstein, Var(X) <= E[X](bound-E[X]), log tail parameter 16.
                variance = max(0., mean*(bound-mean))
                allowance = sqrt(32*runs*variance) + 32*bound/3 + 1e-8
                if mean == 0:
                    assert total == 0
                assert abs(total-runs*mean) <= allowance, (eps, s, total, mean, allowance)
            cases += 1
    print(f"{2*cases} continuous moment checks across {cases*runs} saturated gaps")


if __name__ == "__main__":
    check_exact()
    check_continuous()
