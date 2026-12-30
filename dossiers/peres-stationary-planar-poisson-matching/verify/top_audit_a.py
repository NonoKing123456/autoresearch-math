"""Cold audit of (2.5), the pasted bound in (6.9), (7.4), and Section 7.6.

Run with Python 3. All checks use exact arithmetic. Periodic strips test the
mass-transport calculation on finite data. They do not model Poisson limits.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import isqrt


def check_strip_weights():
    period = 3
    wrong_weights_detected = 0
    cases = 0
    for widths in product((1, 2, 5), repeat=3):
        for lost_width in (0, 1, 4):
            height = sum(widths) + lost_width
            outgoing = Counter()
            stack = Counter()
            typical_gap = Counter()
            for gap, width in enumerate(widths):
                # The missing band carries no finite labels. Jitter the red
                # abscissae so the density in a unit window varies with phase.
                origins = []
                for col, row in product(range(period), range(width)):
                    x = col + Fraction(1 + (2*row + 3*col + gap) % 5, 7)
                    label = (gap, (row + col) % 3)
                    origins.append((x, label))
                    outgoing[label] += Fraction(1, height * period)

                # Integrate the incoming density independently by sweeping
                # every interval on which all rectangle-hit indicators agree.
                breaks = {0, period}
                for x, _ in origins:
                    breaks.update((x, (x + 1) % period))
                cuts = sorted(breaks)
                for left, right in zip(cuts, cuts[1:]):
                    phase = Fraction(left + right, 2)
                    for x, label in origins:
                        if (phase - x) % period < 1:
                            density = Fraction(right - left, period * width)
                            stack[label] += Fraction(width, sum(widths)) * density
                            typical_gap[label] += density / len(widths)
            mass = Fraction(sum(widths), height)
            assert sum(outgoing.values()) == mass
            assert all(outgoing[key] == mass * stack[key] for key in outgoing)
            if len(set(widths)) > 1:
                assert typical_gap != stack
                wrong_weights_detected += 1
            cases += 1
    return cases, wrong_weights_detected


def l1(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def check_pasted_discrepancy():
    # Four side-5 squares. Sites include near neighbours on opposite sides
    # of seams and sites at different distances from their own boundaries.
    sites = ((3, 2), (4, 2), (6, 2), (8, 3),
             (2, 6), (3, 8), (6, 6), (7, 7))
    cells = tuple(tuple(range(i, i + 2)) for i in range(0, len(sites), 2))
    depths = tuple(min(x % 5, 5 - x % 5, y % 5, 5 - y % 5) for x, y in sites)
    test_values = []
    for i, j in cells:
        # These values extend with zero boundary data by Lipschitz extension.
        # Integer data suffice for this finite check (the difference
        # constraints have integer right hand sides).
        test_values.append([
            (a, b) for a in range(-depths[i], depths[i] + 1)
            for b in range(-depths[j], depths[j] + 1)
            if abs(a - b) <= l1(sites[i], sites[j])
        ])

    def best_cost(reds, blues, pairs, pay_unused):
        if pairs == 0:
            return sum(depths[i] for i in reds + blues) if pay_unused else 0
        return min(
            sum(l1(sites[i], sites[j]) for i, j in zip(chosen, targets))
            + (sum(depths[i] for i in reds if i not in chosen)
               + sum(depths[j] for j in blues if j not in targets)
               if pay_unused else 0)
            for chosen in combinations(reds, pairs)
            for targets in permutations(blues, pairs)
        )

    cases = penalty_needed = 0
    for signs in product((-1, 0, 1), repeat=len(sites)):
        reds = tuple(i for i, v in enumerate(signs) if v == 1)
        blues = tuple(i for i, v in enumerate(signs) if v == -1)
        if not (1 <= len(reds) <= len(blues) <= 2 * len(reds)):
            continue
        gain = sum(max(signs[i] * a + signs[j] * b for a, b in values)
                   for (i, j), values in zip(cells, test_values))
        for omitted in range(len(reds) // 2 + 1):
            pairs = len(reds) - omitted
            raw = best_cost(reds, blues, pairs, False)
            charged = best_cost(reds, blues, pairs, True)
            assert gain <= charged
            unused = len(reds) + len(blues) - 2 * pairs
            assert charged <= raw + max(depths) * unused
            penalty_needed += gain > raw
            cases += 1
    assert penalty_needed > 0
    return cases, penalty_needed


def check_calibration():
    # Squaring rational points on the unit circle gives rational chords:
    # |z^2-w^2| = 2 |det(z,w)| for unit complex z,w.
    def point(t):
        t = Fraction(t)
        a, b = (1 - t*t) / (1 + t*t), 2*t / (1 + t*t)
        return a, b, a*a - b*b, 2*a*b

    points = tuple(map(point, ('0', '3/5', '7/4', '1/3', '11/10', '4')))
    n = len(points)
    cases = three_cycle_witnesses = 0
    for tilt in (0, Fraction(1, 8), Fraction(1, 4), 1):
        # Positive tilts give strictly convex norms with a nondifferentiable
        # direction, g(x,y) = hypot(x,y) + tilt*abs(x).
        distance = {}
        for (i, a), (j, b) in product(enumerate(points), repeat=2):
            chord = 2 * abs(a[0] * b[1] - a[1] * b[0])
            assert chord**2 == (a[2] - b[2])**2 + (a[3] - b[3])**2
            distance[i, j] = chord + tilt * abs(a[2] - b[2])
        costs = {p: sum(distance[i, j] for i, j in enumerate(p))
                 for p in permutations(range(3, 6))}
        for p, cost in costs.items():
            # Difference constraints on all six point values. Force
            # f(b) <= f(r)-g(r-b) along the three selected edges.
            arcs = [(i, j, d) for (i, j), d in distance.items()]
            arcs.extend((i, j, -distance[i, j]) for i, j in enumerate(p))
            f = [0] * n
            for _ in range(n):
                old = f.copy()
                for i, j, bound in arcs:
                    f[j] = min(f[j], old[i] + bound)
            feasible = all(f[j] <= f[i] + bound for i, j, bound in arcs)
            assert feasible == (cost == min(costs.values()))
            if tilt == Fraction(1, 8) and p == (3, 4, 5):
                transpositions = (q for q in costs if sum(a != b for a, b in zip(p, q)) == 2)
                assert all(cost < costs[q] for q in transpositions)
                assert costs[5, 3, 4] < cost and not feasible
                # Each of the original pairs is a side of the convex hull.
                for i, j in enumerate(p):
                    x, y = points[i][2:]
                    dx, dy = points[j][2] - x, points[j][3] - y
                    turns = [dx * (pt[3] - y) - dy * (pt[2] - x)
                             for k, pt in enumerate(points) if k not in (i, j)]
                    assert min(turns) > 0 or max(turns) < 0
                three_cycle_witnesses += 1
            cases += 1
    assert three_cycle_witnesses == 1
    return cases


def check_subsegment_loss():
    """Clip two crossed diameters and compare their residual with an actual swap."""
    def point(t, direction):
        return tuple(t * v for v in direction)

    def exact_hypot(dx, dy):
        square = Fraction(dx * dx + dy * dy)
        length = Fraction(isqrt(square.numerator), isqrt(square.denominator))
        assert length * length == square
        return length

    def assignment_cost(reds, blues, distance):
        return sum(distance(r, b) for r, b in zip(reds, blues))

    # Euclidean arclength is rational along these two Pythagorean directions.
    # Both original blue partners are on the far side of the centre.
    cases = near_opposite = 0
    for m in (2, 3, 5, 10, 32, 100):
        for a, b in ((m*m - 1, 2*m), (2*m, m*m - 1)):
            radius = m*m + 1
            directions = tuple((Fraction(x, radius), Fraction(b, radius))
                               for x in (a, -a))
            reds = [point(-radius, w) for w in directions]
            blues = [point(radius, w) for w in directions]
            for tilt in (0, Fraction(1, 8), 1, None):
                def distance(p, q):
                    dx, dy = p[0] - q[0], p[1] - q[1]
                    if tilt is None:
                        return abs(dx) + abs(dy)
                    return exact_hypot(dx, dy) + tilt * abs(dx)

                def potential(p):
                    if tilt is None:
                        # The shortest-path prices in (3.1) are both zero.
                        # This potential changes slope inside the disk.
                        return min(distance(p, blue) for blue in blues)
                    return -p[1]

                def residual(p, q):
                    return distance(p, q) - potential(p) + potential(q)

                original = assignment_cost(reds, blues, distance)
                optimum = min(assignment_cost(reds, order, distance)
                              for order in permutations(blues))
                assert original > optimum == sum(map(potential, reds)) - sum(map(potential, blues))

                for rho in (Fraction(1, 4), 1, Fraction(radius - 1, 2)):
                    assert all(x*x + y*y > rho*rho for x, y in reds + blues)
                    entries = [point(-rho, w) for w in directions]
                    exits = [point(rho, w) for w in directions]
                    assert all(x*x + y*y == rho*rho for x, y in entries + exits)
                    window_loss = outside_loss = 0
                    for red, entry, end, blue in zip(reds, entries, exits, blues):
                        before = residual(red, entry)
                        left = residual(entry, (0, 0))
                        right = residual((0, 0), end)
                        after = residual(end, blue)
                        assert min(before, left, right, after) >= 0
                        assert before + left + right + after == residual(red, blue)
                        if tilt is None:
                            assert left > 0 and right == 0
                        window_loss += left + right
                        outside_loss += before + after
                    local_saving = (assignment_cost(entries, exits, distance)
                                    - assignment_cost(entries, exits[::-1], distance))
                    assert 0 < window_loss == local_saving
                    assert window_loss + outside_loss == original - optimum
                    u, v = directions
                    det = abs(u[0]*v[1] - u[1]*v[0])
                    oriented_squared = sum((x-y)**2 for x, y in zip(u, v))
                    if tilt is not None and det < Fraction(1, 10) and oriented_squared > 3:
                        # Neither an endpoint charge in the disk nor a lower
                        # bound on the determinant detects this loss.
                        assert window_loss >= rho * oriented_squared / 2
                        near_opposite += 1
                    cases += 1
    assert near_opposite > 0
    return cases, near_opposite


if __name__ == "__main__":
    print("Gap laws and failures of equal-gap weighting:", *check_strip_weights())
    print("Pasted discrepancy bounds and cases requiring endpoint charges:",
          *check_pasted_discrepancy())
    print("Permutation/calibration equivalences:", check_calibration())
    print("A planar matching for a nonsmooth strictly convex norm saves on a three-cycle only.")
    print("Clipped segment losses and near-opposite strict-norm cases:",
          *check_subsegment_loss())
