"""Cold audit of (3) and the localization argument. Standard library only."""

from collections import defaultdict
from fractions import Fraction
from math import asinh, exp, fsum, hypot, lgamma, log, pi, sqrt


def log_green(x, y, q):
    """Sum ordinary endpoint probabilities, bounding discarded mass by q^(n+1)/p."""
    m, d = abs(x + y), abs(x - y)
    first = max(m, d)

    def log_term(n):
        # The two diagonal coordinates are independent sign walks at time n.
        value = n * log(q / 4) + 2 * lgamma(n + 1)
        for endpoint in (m, d):
            value -= lgamma((n + endpoint) // 2 + 1)
            value -= lgamma((n - endpoint) // 2 + 1)
        return value

    # Even the first admissible time supplies a rigorous lower bound on G.
    # Choose the endpoint without using the candidate asymptotic formula.
    last = max(first, int((log_term(first) + log(1e-14 * (1 - q))) / log(q)) + 1)
    terms = [log_term(n) for n in range(first, last + 1, 2)]
    peak = max(terms)
    return peak + log(fsum(exp(value - peak) for value in terms))


def prediction(x, y, q, log_g0):
    # Solve U + V = c and V^2-1 = (y/x)^2 (U^2-1), with U=cosh(theta_1).
    # Rationalization also handles y/x = 1 exactly.
    c = 2 / q
    slope = abs(y / x)
    delta = 1 - slope**2
    u = (c*c - delta) / (c + hypot(c*slope, delta))
    sx = sqrt((u - 1) * (u + 1))
    sy = slope * sx
    tx, ty = asinh(sx), asinh(sy)
    radius = abs(x) * tx + abs(y) * ty
    w = sx*sx*hypot(1, sy) + sy*sy*u
    log_a = log(c) - log_g0 + 0.5 * log((tx*sx + ty*sy) / (2*pi*w))
    return radius, log_a - radius - 0.5 * log(radius)


def check_green():
    for q in (63/64, 1/2, 1/64):
        log_g0 = log_green(0, 0, q)
        errors = []
        sizes = (64, 256, 1024, 4096)
        for m in sizes:
            # Include directions approaching the axes and diagonals with m.
            shell = []
            for l in (0, 1, m//7, m//2, m-1, m):
                r, predicted = prediction(m, -l, q, log_g0)
                exact = log_green(m, -l, q) - log_g0
                shell.append(abs(exact - predicted))
                assert r > 0
            errors.append(max(shell))
        print(f"p={1-q:g}, max absolute log-prefactor errors at m={sizes}: "
              + ", ".join(f"{e:.6g}" for e in errors))
        # Test decay on the last two refinements. The lemma allows the
        # onset of its asymptotic regime to depend on the reset probability.
        assert errors[2] < errors[1] / 2 and errors[3] < errors[2] / 2
        assert errors[-1] < 0.01


MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))
LEFT = ((-2, 0), (-2, 1))
RIGHT = ((2, 0), (2, -1))
MARKS = LEFT + RIGHT


def retained_classes(q, cutoff):
    """Exact probabilities for subsets of four marked sites in a diamond annulus."""
    # Before first entry into 2 <= |x|_1 <= 3, a two-step surviving run
    # either returns to 0 or enters the annulus. Sum the geometric series
    # of returns. Each ordered two-step entry has this unconditional mass.
    entry_path_mass = (q/4)**2 / (1 - q*q/4)
    classes = defaultdict(Fraction)

    def walk(x, y, mask, left, mass):
        if (x, y) in MARKS:
            mask |= 1 << MARKS.index((x, y))
        if left == 0:
            classes[mask] += mass
            return
        classes[mask] += mass * (1-q)
        for dx, dy in MOVES:
            walk(x+dx, y+dy, mask, left-1, mass*q/4)

    for ax, ay in MOVES:
        for bx, by in MOVES:
            if (ax+bx, ay+by) != (0, 0):
                walk(ax+bx, ay+by, 0, cutoff, entry_path_mass)
    assert sum(classes.values()) == 12 * entry_path_mass
    classes[0] += 1 - 12 * entry_path_mass
    return classes


def check_independence():
    comparisons = 0
    for q in (Fraction(1, 64), Fraction(1, 2), Fraction(63, 64)):
        for cutoff in range(5):
            classes = retained_classes(q, cutoff)
            # For a subset S the Poisson vacancy exponent divided by -t is
            # its single-excursion hit probability. Additivity for all subset
            # pairs is equivalent to independence of the two indicator vectors.
            hit = [sum(weight for seen, weight in classes.items() if seen & mask)
                   for mask in range(16)]
            for left in (1, 2, 3):
                for right in (4, 8, 12):
                    overlap = hit[left] + hit[right] - hit[left | right]
                    expected = any(abs(x-u)+abs(y-v) <= cutoff
                                   for i, (x, y) in enumerate(LEFT) if left & (1 << i)
                                   for j, (u, v) in enumerate(RIGHT, 2) if right & (1 << j))
                    assert overlap >= 0 and (overlap > 0) == expected
                    comparisons += 1
            if cutoff == 4:
                # The only retained segment covering both distance-four axis
                # points starts at one and takes four straight steps across 0.
                assert hit[1] + hit[4] - hit[5] == 2 * (q/4)**6 / (1 - q*q/4)
    print(f"Poisson vacancy exponent comparisons: {comparisons} exact, "
          "including first dependence at the cutoff distance")


if __name__ == "__main__":
    check_green()
    check_independence()
