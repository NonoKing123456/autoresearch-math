"""Cold audit. Run with Python 3 and mpmath. The ray test uses exact arithmetic."""

from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import lcm

from mpmath import mp


def check_ray(k, h):
    # Both rays contain k predicted shared intervals, followed by unequal
    # numbers of unit intervals. Subdivide some of these into unequal atoms.
    # A competitor can group ANY nonempty subset of atoms in a single cell.
    q = (1 / h**2 - 1) / (4 * k**2 - 1)
    target = Q(k, 6) - k * h / 3
    assert 0 < q < 1 and target < 0
    j = 1
    while j * j * q < 1:  # Higher indices have F_j >= 0.
        bound = (Q(j, 2) - 3 * target)**2 * (1 + (4 * j**2 - 1) * q)
        assert j**2 <= bound and (j**2 == bound) == (j == k)
        j += 1

    atoms = []
    expected_cells = {}
    for arm, tail in enumerate((1, 2)):
        start = Q(0)
        for i, length in enumerate([h] * k + [Q(1)] * tail):
            end = start + length
            cuts = [start, end]
            if i == arm or i == k:
                # Resolves a possible cell taking only a sliver on one arm.
                cuts.insert(1, start + length / (997 if arm else 3))
            label = (i, -1 if i < k else arm)
            for left, right in zip(cuts, cuts[1:]):
                mask = 1 << len(atoms)
                expected_cells[label] = expected_cells.get(label, 0) | mask
                first = (right**2 - left**2) / 2
                atoms.append((right - left, first if arm == 0 else 0,
                              first if arm == 1 else 0, (right**3 - left**3) / 3))
            start = end

    # Integrate squared Euclidean distance on every subset at its own centroid.
    size = 1 << len(atoms)
    moments = [(0, 0, 0, 0)] * size
    costs = [Q(0)] * size
    for mask in range(1, size):
        bit = mask & -mask
        moments[mask] = tuple(x + y for x, y in
                              zip(moments[mask ^ bit], atoms[bit.bit_length() - 1]))
        mass, x, y, second = moments[mask]
        norm = x*x + y*y + 2*(1 - 2*q)*x*y
        costs[mask] = second - norm / mass - mass / 4 + Q(1, 6)
    # Avoid rational arithmetic in the exponential partition search.
    denominator = lcm(*(c.denominator for c in costs))
    weights = [c.numerator * (denominator // c.denominator) for c in costs]

    @cache
    def minimum(mask):
        if not mask:
            return 0, 1
        # Choose the cell containing the first remaining atom. This enumerates
        # each unordered partition once, with no count or order restriction.
        bit = mask & -mask
        others = mask ^ bit
        subset = others
        best, ways = None, 0
        while True:
            rest, count = minimum(others ^ subset)
            value = weights[bit | subset] + rest
            if best is None or value < best:
                best, ways = value, count
            elif value == best:
                ways += count
            if not subset:
                break
            subset = (subset - 1) & others
        return best, ways

    value, ways = minimum(size - 1)
    assert sum(costs[s] for s in expected_cells.values()) == target
    assert Q(value, denominator) == target and ways == 1, (k, h, value, ways)
    print(f"Exact unrestricted partition minimum on {len(atoms)} atoms: k={k}, unique")


def arc_variance(length, curvature):
    # Distortion about the mean of a single circular arc, independent of start.
    return length * (1 - mp.sinc(curvature * length / 2)**2) / curvature**2


def arc_mean(start, length, tangent, curvature):
    # Integrate (exp(i*c*t)-1)/(i*c) in the frame of the initial tangent.
    mid = start + length / 2
    return tangent * (mp.expj(curvature * mid) * mp.sinc(curvature * length / 2)
                      - 1) / (1j * curvature)


def check_tied_lens():
    mp.dps = 65
    def radius(k, q):
        return k / mp.sqrt(1 + (4 * k*k - 1) * q)

    q = mp.findroot(lambda x: radius(2, x) - radius(1, x) - mp.mpf("0.5"),
                    (mp.mpf(".065"), mp.mpf(".07")))
    theta = 2 * mp.asin(mp.sqrt(q))
    assert mp.mpf("30.0006048") < mp.degrees(theta) < mp.mpf("30.0006049")
    radii = {k: radius(k, q) for k in (1, 2)}
    f = (1 - 2*radii[1]) / 6
    assert abs((2 - 2*radii[2]) / 6 - f) < mp.mpf("1e-60")

    # Two circular arcs on opposite sides of a common unit chord. At the left
    # endpoint their tangents make angles alpha and -beta with the chord.
    # Reflection across the perpendicular bisector exchanges the two vertices.
    alpha = theta / 7
    beta = theta - alpha
    raw = [1 / mp.sinc(angle) for angle in (alpha, beta)]
    perimeter = sum(raw)
    lengths = [x / perimeter for x in raw]
    tangents = [mp.expj(alpha), mp.expj(-beta)]
    signed = [-2*perimeter*mp.sin(alpha), 2*perimeter*mp.sin(beta)]
    bulk = -sum(ell*c*c for ell, c in zip(lengths, signed)) / 360
    trials = 0
    worst = mp.mpf(0)
    for n in (10001, 1000003, 1000033):
        numerical_min = predicted_min = mp.inf
        for pair in product((1, 2), repeat=2):
            shared_span = sum(radii[k] for k in pair)
            pure_count = n - sum(pair)
            targets = [n*ell - shared_span for ell in lengths]
            # Complete the constrained two-variable square. The best integer
            # is one of the neighbours of this real minimizer.
            real = targets[0] + lengths[0]*(pure_count - sum(targets))
            corner_cost = mp.mpf(0)
            predicted_corner = mp.mpf(0)
            for k in pair:
                h = radii[k] / k
                predicted_corner -= (sum(map(abs, signed)) * mp.sin(theta)
                                     * radii[k]**4 * (3 - mp.mpf(1)/k**2) / 24)
                for i in range(k):
                    means = [arc_mean(i*h, h, u, c/n) for u, c in zip(tangents, signed)]
                    corner_cost += sum(arc_variance(h, c/n) for c in signed)
                    corner_cost += h * abs(means[1] - means[0])**2 / 2

            for first in (int(mp.floor(real)), int(mp.ceil(real))):
                counts = [first, pure_count - first]
                dist = corner_cost
                predicted = bulk + predicted_corner
                for ell, c, target, m in zip(lengths, signed, targets, counts):
                    dist += m * arc_variance(target/m, c/n)
                    predicted += (target - m)**2 / (4*ell)
                observed = n*(dist - mp.mpf(n)/12 - 2*f)
                error = abs(observed - predicted)
                assert error < 20/mp.mpf(n), (n, pair, counts, error)
                worst = max(worst, error) if n > 10**6 else worst
                numerical_min = min(numerical_min, observed)
                predicted_min = min(predicted_min, predicted)
                trials += 1
        assert abs(numerical_min - predicted_min) < 20/mp.mpf(n)
    print(f"{trials} doubly tied lens trials; largest bracket error at n > 1e6: "
          f"{mp.nstr(worst, 4)}")


if __name__ == "__main__":
    for count, width in [(1, Q(50001, 100000)), (1, Q(4, 5)),
                         (2, Q(3, 4)), (3, Q(4, 5))]:
        check_ray(count, width)
    check_tied_lens()
