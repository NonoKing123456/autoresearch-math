"""Independent exact-arithmetic audit of the biased-coin linear search proof."""

from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import product
from math import factorial
from random import Random


def scalar_numerators(x):
    """Sample (11) itself, using common denominators only for interpolation."""
    w, z = 5 + 5*x, 5 + 2*x
    norm = w*w + z*z
    b_num = 2*w*(w-z)
    r_num = 2*w*(w+z)
    a_num = 2*norm - b_num
    b, r = Fraction(b_num, norm), Fraction(r_num, norm)
    a = 2 - b
    delta = 3*b/(1+4*b)
    u = 1 + (1+1/r)*b
    v = r*r*(1+4*b)/(4+4*b)  # continuous extension at x=0

    def h(y):
        return 2*(y-1)/(y+1)

    def upper(y):
        t = (y-1)/(y+1)
        return 2*t + 2*t**3/(3*(1-t*t))

    shared = (a-delta)*h(a/(a-delta)) - 2*upper(u)
    g = (b+delta)*h(v) + 2*b*(h(1+delta)-delta) + shared
    j = (delta+2*b)*h(r) - (1+a-delta)*upper((1+a)/(1+a-delta)) + shared

    # Clear the denominators of h and U at their actual arguments.
    d = norm + 4*b_num
    e = 3*b_num
    t = (norm+a_num)*d
    u_den = norm*r_num
    u_num = u_den + (norm+r_num)*b_num
    shared_den = (2*a_num*d-e*norm) * 6*u_num*u_den*(u_num+u_den)
    g_den = shared_den * (r_num*r_num*d + norm**2*(d+3*norm)) * (2*d+e)
    j_den = shared_den * (r_num+norm) * 6*t*(t-e*norm)*(2*t-e*norm)
    out = [g*norm*d*g_den, j*norm*d*j_den]
    assert all(n.denominator == 1 for n in out)
    return [int(n) for n in out]


def monomial_coefficients(values):
    """Newton interpolation on consecutive integer nodes, then change basis."""
    divided = []
    for order in range(len(values)):
        value, remainder = divmod(values[0], factorial(order))
        assert remainder == 0
        divided.append(value)
        values = [b-a for a, b in zip(values, values[1:])]

    coeff = [divided[-1]]
    for node in reversed(range(len(divided)-1)):
        times_x = [0] + coeff
        for i, value in enumerate(coeff):
            times_x[i] -= node*value
        times_x[0] += divided[node]
        coeff = times_x
    return coeff


def check_certificate():
    # The denominator products have degrees <=24 and <=30. After
    # clearing, each term of (11) gains at most deg(norm*d)=4.
    samples = [scalar_numerators(x) for x in range(38)]
    for column, degree, order in [(0, 28, 2), (1, 34, 1)]:
        coeff = monomial_coefficients([s[column] for s in samples[:degree+1]])
        for x in range(degree+1, len(samples)):
            assert sum(c*x**i for i, c in enumerate(coeff)) == samples[x][column]
        assert coeff[:order] == [0]*order and min(coeff[order:]) > 0
        print(f"Interpolated degree {degree}, order {order}, minimum {min(coeff[order:])}")


def first_cost(vertices, target):
    total = start = 0
    for end in vertices:
        if min(start, end) <= target <= max(start, end):
            return total + abs(start-target)
        total += abs(end-start)
        start = end
    return None


def reduce_path(vertices, threshold):
    peaks = []
    peak = 0
    for end in (*vertices, 0):
        if peak and peak*end <= 0:
            peaks.append(peak)
            peak = 0
        if abs(end) > abs(peak):
            peak = end

    runs = []
    records = [threshold-1, threshold-1]
    for peak in peaks:
        side = peak > 0
        if abs(peak) <= records[side]:
            continue
        records[side] = abs(peak)
        if runs and runs[-1]*peak > 0:
            runs[-1] = peak
        else:
            runs.append(peak)
    return [v for peak in runs for v in (peak, 0)]


def check_reduction():
    tested = 0
    # Four units represent distance one. Odd probes include an interior
    # point between every pair of successive possible eligible vertex radii.
    for vertices in product((-8, -4, -2, 0, 2, 4, 8), repeat=5):
        original = (*vertices, 0)
        reduced = reduce_path(original, 4)
        for radius in range(4, 10):
            for target in (-radius, radius):
                before, after = first_cost(original, target), first_cost(reduced, target)
                if before is None:
                    assert after is None
                else:
                    assert after is not None and after <= before, (original, target)
        tested += 1
    print(f"Excursion reduction checked on {tested} polygonal paths")


def best_steps(indices, first, last):
    candidates = sorted((indices[j+1], indices[j]+2, j) for j in range(first, last)
                        if indices[j+1]-indices[j] >= 3)
    ends, solutions = [], [(0, [])]
    for end, start, j in candidates:
        gain, chosen = solutions[bisect_right(ends, start)]
        take = (gain+2*(end-start), chosen+[j])
        solutions.append(max(solutions[-1], take, key=lambda ans: ans[0]))
        ends.append(end)
    return solutions[-1]


def completed(path, start_side, side, target, strict):
    total = 0
    for j, radius in enumerate(path):
        if (start_side ^ (j % 2)) == side:
            if radius > target or (radius == target and not strict):
                return total
        total += radius
    raise AssertionError("missing terminal excursion")


def check_geometric_boundaries():
    # At equal probabilities c=r for every r. The negative-index B
    # excursion of radius one makes x=1 on the left an endpoint case.
    r = Fraction(239, 99)
    cases = [(r, r, Fraction(1, 2), r*(1+r)/(2*(r-1)))]
    for bits in (2, 12, 120):
        z = 1 - Fraction(1, 2**bits)
        b = 2*(1-z)/(1+z*z)
        a = 2-b
        r = 2+z*b
        c = 1+(1+1/r)*b
        alpha, beta = (h/(r+(1+r)*h) for h in (a, b))
        H = 1/(alpha+beta)
        cases.append((r, c, H*alpha, H))
    for r, c, p, H in cases:
        paths = [[scale*r**j for j in range(12)] for scale in (1, c)]
        for side in range(2):
            turns = {x for path in paths for x in path[side:8:2]}
            points = sorted({Fraction(1), *turns})
            probes = points + [(x+y)/2 for x, y in zip(points, points[1:])]
            for x in probes:
                costs = [sum(w*completed(path, 0, side, x, strict)
                             for w, path in zip((p, 1-p), paths)) for strict in (False, True)]
                assert costs[0] <= costs[1] <= H*x
                if x in turns:
                    assert H*x-costs[1] == (p+(1-p)*c)/(r-1)
    print("Exact biased and fair first-visit costs and right limits passed")


def check_records(paths, starts, counts):
    length = len(paths[0])
    terminal = 1 + max(map(max, paths))
    extended = [path+[terminal, terminal] for path in paths]
    weights = (17, 3)  # a common positive scaling of all v cancels
    pred, values, indices = {}, {}, {}
    for side in range(2):
        events = sorted((x, g, j) for g, path in enumerate(paths)
                        for j, x in enumerate(path) if starts[g] ^ (j % 2) == side)
        last_event = last_a = last_radius = None
        for x, g, j in events:
            counts["ties"] += x == last_radius
            e = (g, j)
            pred[e] = last_event
            # Compute v from actual first visits, including the intermediate
            # tie value by taking a right limit just for paths up through g.
            values[e] = sum(weights[h]*completed(extended[h], starts[h], side, x, h <= g)
                            for h in range(2))
            if last_event is not None and j+1 < length:
                assert values[e]-values[last_event] == weights[g]*(x+paths[g][j+1])
            if g == 0:
                last_a = j
            elif last_a is not None:
                indices[j] = last_a
            last_event, last_radius = e, x

    first = 0
    while first < length and any(j not in indices for j in range(first, length)):
        first += 1
    if first >= length:
        return
    record = indices[first]
    for n in range(first+1, length-1):
        i = indices[n]
        counts["backward steps"] += i < indices[n-1]
        assert (i-indices[n-1]) % 2 == 1
        if i <= record:
            continue
        record = i
        if i+2 >= length:
            break
        counts["record prefixes"] += 1
        gain, chosen = best_steps(indices, first, n)
        assert gain >= i-indices[first]-(n-first)
        counts["adjacent selections"] += sum(j+1 in chosen for j in chosen)
        s, t = Counter(), Counter()
        for j in chosen:
            begin, end = indices[j]+2, indices[j+1]
            t[1, j] += 1
            s[1, j+1] += 1
            s[0, begin] += 1
            for k in range(begin, end):
                t[0, k] -= 1
                assert t[0, k] == -1
        # Exponentiate the aggregate change divided by delta, including
        # any B events modified by both adjacent selections.
        factor = Fraction(1)
        for e in s.keys() | t.keys():
            g, j = e
            assert j <= (i, n)[g] and pred[e] is not None
            if s[e]:
                factor *= Fraction(values[e], values[pred[e]])**s[e]
            if t[e]:
                factor *= Fraction(values[e], values[g, j+1])**t[e]
        assert factor <= 1


def check_compensation():
    rng = Random(20261230)
    counts = Counter()
    check_records([[j+1 for j in range(48)], [3*j+1 for j in range(48)]], (0, 0), counts)
    for trial in range(120):
        starts = (trial % 2, (trial//2) % 2)
        paths = []
        for g in range(2):
            radii = [rng.randrange(1, 5) for _ in range(2)]
            stride = [rng.randrange(2, 16) for _ in range(2)]
            path = []
            for j in range(48):
                side = starts[g] ^ (j % 2)
                path.append(radii[side])
                radii[side] += rng.randrange(1, stride[side])
            paths.append(path)
        check_records(paths, starts, counts)
    assert all(counts[k] > 0 for k in ("ties", "backward steps", "adjacent selections", "record prefixes"))
    print("Record-prefix tests:", dict(counts))


if __name__ == "__main__":
    check_certificate()
    check_reduction()
    check_geometric_boundaries()
    check_compensation()
