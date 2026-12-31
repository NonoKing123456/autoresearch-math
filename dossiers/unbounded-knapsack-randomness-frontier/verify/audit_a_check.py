"""Adversarial finite-game checks and high-precision asymptotic checks."""

from decimal import Decimal as D, ROUND_CEILING, localcontext
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import prod


def check_threshold_histories():
    # Each law lists (first mass, subsequent masses). The cases include
    # an empty list, repeated thresholds at 1/2, and clipping at 1.
    cases = [
        (Fraction(2), (1,)),
        (Fraction(2), (1, 1)),
        (Fraction(11, 6), (3, 1)),
        (Fraction(9, 5), (10, 2, 2, 1, 1)),
        (Fraction(2), (12, 1, 1, 1, 1)),
    ]
    unit = 48
    checked = 0
    for r, weights in cases:
        total = sum(weights)
        thresholds = [Fraction(1, 2)]
        moment = thresholds[0] * weights[0] / total
        for weight in weights[1:]:
            t = min(1, r * moment)
            thresholds.append(t)
            moment += t * weight / total
        assert r * moment >= 1
        # A non-record large item leaves all tapes unchanged. Thus records
        # generate every reachable pre-refill state on this grid.
        initial = (0, (0,) * len(weights))
        stack = [initial]
        seen = {initial}
        while stack:
            record, loads = stack.pop()
            score = sum(w * v for w, v in zip(weights, loads))
            assert r * score >= total * record, (r, record, loads)
            for s in range(1, unit // 2 + 1):
                final = sum(w * (v + (unit - v) // s * s)
                            for w, v in zip(weights, loads))
                # Appending a unit-size item forces offline OPT to capacity.
                assert r * final >= unit * total, (r, record, loads, s)
                checked += 1
            for x in range(max(unit // 2, record) + 1, unit + 1):
                packed = tuple(x if v == 0 and x >= unit * t else v
                               for t, v in zip(thresholds, loads))
                state = (x, packed)
                if state not in seen:
                    seen.add(state)
                    stack.append(state)
    print(f"Checked {checked} reachable first-small-item transitions on the 1/{unit} grid.")


def check_weighted_stopping_game():
    # On a single ascending path, every tape can stop at an arbitrary
    # time. For each subset that has stopped, keep its largest weighted
    # load compatible with *all* prior prefixes. Any smaller load with
    # that same subset has exactly the same future choices.
    def feasible(weights, mass, r, m):
        full = len(mass) - 1
        states = {0: 0}
        for x in range(m + 1, 2 * m + 1):
            following = {}
            for old, load in states.items():
                available = full ^ old
                new = available
                while True:
                    score = load + x * mass[new]
                    if r.numerator * score >= r.denominator * sum(weights) * x:
                        mask = old | new
                        following[mask] = max(score, following.get(mask, 0))
                    if not new:
                        break
                    new = (new - 1) & available
            if not following:
                return False
            states = following
        return True

    games = 0
    for weights in [(1,), (1, 1), (2, 1, 1), (1, 1, 1, 1),
                    (4, 2, 1, 1), (2, 2, 2, 1, 1), (4, 1, 1, 1, 1)]:
        total = sum(weights)
        mass = [sum(w for j, w in enumerate(weights) if mask & (1 << j))
                for mask in range(1 << len(weights))]

        def admits_tree(r):
            for mask, a in enumerate(mass):
                if r * a < total:
                    continue
                factors = (1 + r * w / total for j, w in enumerate(weights)
                           if not mask & (1 << j))
                if r * a * prod(factors) >= 2 * total:
                    return True
            return False

        lo, hi = Fraction(3, 2), Fraction(2)
        assert not admits_tree(lo) and admits_tree(hi)
        for _ in range(24):
            mid = (lo + hi) / 2
            if admits_tree(mid):
                hi = mid
            else:
                lo = mid
        for m in (32, 257, 1024):
            # If the mesh could meet lo/(1+4 delta), scaling that ratio
            # to lo would absorb the mesh factor in the first factor of
            # (5) alone, making the rejected lo feasible in admits_tree.
            low_test = lo * m / (m + 2)
            assert feasible(weights, mass, hi, m), (weights, hi, m)
            assert not feasible(weights, mass, low_test, m), (weights, low_test, m)
            games += 2
    print(f"Checked {games} weighted stopping games with exact prefix feasibility.")


def check_small_item():
    # Sizes are in units of 1/240. With this choice the breakpoints
    # 1-t, t/2 and 1/3 are all representable on the small-item grid.
    unit = 240
    supports = [(120, 144, 168, 198, 224, 240), (120, 122, 160, 200, 202, 238)]
    tapes = 16
    checked = 0
    for thresholds in supports:
        # A previously occupied tape can have any large load >= its threshold.
        # Allow independently chosen prior loads, even across tapes. An empty
        # tape is another possible state. Compute the worst actual refill.
        refill = []
        for s in range(1, unit // 2 + 1):
            loads = []
            for t in thresholds:
                prior = [0, *range(max(unit // 2 + 1, t), unit + 1)]
                loads.append(min(y + (unit - y) // s * s for y in prior))
            refill.append(loads)
        # Also test the continuous lower envelope at all its breakpoints on
        # (1/3,1/2], including the right limit at 1/3. Below 1/3 the refill
        # alone guarantees at least 2/3.
        points = {unit // 3, unit // 2}
        points.update(t // 2 for t in thresholds)
        points.update(unit - t for t in thresholds)
        for s in points:
            if unit // 3 <= s <= unit // 2:
                refill.append([max(unit - s, min(t, 2 * s)) for t in thresholds])
        for tapes_at in combinations_with_replacement(range(len(thresholds)), tapes):
            counts = [tapes_at.count(i) for i in range(len(thresholds))]
            # Compute the largest rho=1/r admitted by (3), directly from the
            # left limits of the moment and its final value.
            moment = 0
            ratios = []
            for t, count in zip(thresholds, counts):
                if t > unit // 2:
                    ratios.append(Fraction(moment, tapes * t))
                moment += count * t
            ratios.append(Fraction(moment, tapes * unit))
            rho = min(ratios)
            if rho < Fraction(1, 2):
                continue
            assert rho <= Fraction(2, 3)
            for loads in refill:
                total = sum(k * v for k, v in zip(counts, loads))
                assert total * rho.denominator >= tapes * unit * rho.numerator, (
                    thresholds, counts, loads, rho
                )
            checked += 1
    assert checked > 100
    print(f"Small-item check passed for {checked} admissible threshold laws.")


def check_colored_trees(max_depth=4):
    # Enumerate both colors at every terminal node of every full binary tree
    # through max_depth. Coalesce only states with identical exact statistics.
    # Masses are integer counts out of 'unit', square sums use unit squared.
    unit = 1 << max_depth
    children = set()
    for depth in reversed(range(max_depth + 1)):
        width = unit >> depth
        states = {(width, depth * width, 0, 0), (0, 0, width**2, depth * width)}
        for left, right in combinations_with_replacement(children, 2):
            states.add(tuple(a + b for a, b in zip(left, right)))
        children = states
    min_first = {}
    for a, first_cost, squares, other_cost in children:
        min_first[a] = min(first_cost, min_first.get(a, first_cost))
        for n in range(max_depth + 2):
            assert unit * other_cost >= unit * (n + 2) * (unit - a) - (2 << n) * squares
    for a in range(unit + 1):
        digit_cost = sum(j * (unit >> j) for j in range(max_depth + 1) if a & (unit >> j))
        assert min_first[a] == digit_cost, (a, min_first[a], digit_cost)
    print(f"Leaf-cost checks passed for {len(children)} distinct colored-tree statistics.")


def check_two_bits():
    # A finite ascending mesh has optimum below 2 (all four tapes can take
    # the first item). Any improvement over 2 needs at least three tapes
    # initially. Exhaust the fourth tape's stopping time. Never stopping is
    # weakly dominated by stopping at the last item.
    for m in (1, 2, 3, 10, 31, 256, 4097, 32768):
        first = m + 1
        optimum = Fraction(2)
        for last_tape in range(first, 2 * m + 1):
            # Integer item sizes with capacity 2*m. Only the largest prefix
            # before and after the fourth tape accepts can be worst.
            before = Fraction(4 * (last_tape - 1), 3 * first) if last_tape > first else 0
            after = Fraction(8 * m, 3 * first + last_tape)
            optimum = min(optimum, max(before, after))
        # Test against the claimed algebraic number without floating point.
        def polynomial(r):
            return 3 * r**2 + 12 * r - 32

        assert polynomial(optimum) <= 0 <= polynomial(optimum + Fraction(4, m)), (m, optimum)
    print(f"Two-bit mesh optimum at m={m} is {optimum} ({float(optimum):.9f}).")


def check_expected_bits():
    # Compute numerical lower and upper bounds on B separately. On the upper
    # side search for the fewest splits passing the actual product constraint,
    # without using the proposed safety margin, phase, or collision target.
    with localcontext() as ctx:
        ctx.prec = 130
        two = D(2)
        c = 1 + two.ln()
        alpha = 1 / c
        q = 1 - alpha
        k_cost = sum((alpha * 2**j % 1) / 2**j for j in range(220))
        for level in (16, 32, 48, 80):
            errors = []
            for scale in (1 - two**-22, D(1), 1 + two**-22, D("0.75")):
                eps = q * c**2 * scale / (2 << level)
                r = c + eps
                allowance = eps + 2 * eps**2
                max_arg = (6 * allowance).sqrt()
                lo, hi = 1 / r, (1 + max_arg) / r
                max_squares = 2 * (1 + max_arg) * allowance / r**2
                # Bound each summand of H over the entire interval [lo,hi].
                # If it crosses a dyadic boundary, its minimum is zero.
                base = sum((lo * 2**j % 1) / 2**j for j in range(level + 1)
                           if int(lo * 2**j) == int(hi * 2**j))
                lower = base + max((n + 2) * (1 - hi) - (2 << n) * max_squares
                                   for n in range(level - 2, level + 3))
                candidates = []
                for d in range(level - 2, level + 3):
                    grid = 1 << d
                    units = int((alpha * grid).to_integral_value(rounding=ROUND_CEILING))
                    remaining = grid - units
                    start = (r * units / (2 * grid)).ln()
                    coarse = (1 + r / grid).ln()
                    fine = (1 + r / (2 * grid)).ln()

                    def log_product(splits):
                        return start + (remaining - splits) * coarse + 2 * splits * fine

                    if log_product(remaining) < 0:
                        continue
                    left, right = 0, remaining
                    while left < right:
                        mid = (left + right) // 2
                        if log_product(mid) >= 0:
                            right = mid
                        else:
                            left = mid + 1
                    cost_units = sum(j * (grid >> j) for j in range(1, d + 1)
                                     if units & (grid >> j))
                    candidates.append(D(cost_units + remaining * d + left) / grid)
                upper = min(candidates)
                assert lower <= upper
                # Find the adjacent dyadic scales by integer comparisons.
                # Avoid taking the logarithm of a value near a power of two.
                n = level if scale <= 1 else level - 1
                target = k_cost + q * (n + 2 - 2 * scale * two**(n - level))
                errors.extend((abs(upper - target), abs(lower - target)))
            print(f"At level {level} both bit-cost bounds are within {max(errors):.3E} of the formula.")
            if level >= 48:
                assert max(errors) < D("0.0001")


def solve_vertex(rows):
    """Solve independent active equalities with rational elimination."""
    matrix = [[Fraction(x) for x in row] for row in rows]
    for k in range(len(rows)):
        pivot = next((i for i in range(k, len(rows)) if matrix[i][k]), None)
        if pivot is None:
            return None
        matrix[k], matrix[pivot] = matrix[pivot], matrix[k]
        scale = matrix[k][k]
        matrix[k] = [x / scale for x in matrix[k]]
        for i, row in enumerate(matrix):
            if i != k and row[k]:
                matrix[i] = [x - row[k] * y for x, y in zip(row, matrix[k])]
    return tuple(row[-1] for row in matrix)


def check_arbitrary_probabilities():
    # Variables are the probabilities and rho=1/r. A bounded polytope
    # describes ALL choices on each support satisfying the moment condition
    # and rho >= 1/2. Test the refill guarantee at every vertex, including
    # degenerate faces where some support points have probability zero.
    f = Fraction
    grids = [(50, 51, 74, 99, 100), (50, 66, 75, 82, 98),
             (50, 55, 60, 65, 70), (50, 79, 81, 83, 85)]
    checked = 0
    for grid in grids:
        ts = [f(t, 100) for t in grid]
        count = len(ts)
        mass = [1] * count + [0, 1]
        constraints = [[int(i == j) for j in range(count)] + [0, 0]
                       for i in range(count)]
        constraints.append([0] * count + [1, f(1, 2)])
        # Coefficients followed by the RHS, using >= throughout. Approach
        # every positive jump from below, then separately test the endpoint.
        for x in ts[1:]:
            constraints.append([t if t < x else 0 for t in ts] + [-x, 0])
        constraints.append([*ts, -1, 0])
        vertices = set()
        for active in combinations(constraints, count):
            point = solve_vertex([mass, *active])
            if point is not None and all(sum(x*y for x, y in zip(row, point)) >= row[-1]
                                         for row in constraints):
                vertices.add(point)
        assert vertices
        # Allow the adversary to pick a different legal previous load per
        # branch. With s > 1/3 the worst empty load is 2s. The infimum over
        # occupied loads y >= t is max(t,1-s): y can approach 1-s from above
        # or equal t when t > 1-s. Taking the lesser allows both choices.
        # Include the one-sided value at 1/3. Smaller s leave <1/3 unused.
        points = {f(1, 3), f(1, 2), *(1-t for t in ts), *(t/2 for t in ts)}
        for vertex in vertices:
            rho = vertex[-1]
            assert rho <= f(2, 3)
            for s in sorted(x for x in points if f(1, 3) <= x <= f(1, 2)):
                loads = [min(2*s, max(t, 1-s)) for t in ts]
                assert sum(p*y for p, y in zip(vertex, loads)) >= rho, (ts, vertex, s)
                checked += 1
    print(f"Verified continuous probability polytopes at {checked} vertex/breakpoint pairs.")


def check_unrestricted_stopping_dual():
    # A finite zero-sum game: the adversary chooses prefix i, the tape
    # stops at j. Payoff is x_j/x_i for j <= i, and zero otherwise.
    # Equalize every prefix on the primal side and every stop on the dual
    # side. This checks optimality on the mesh without the product bound.
    for m in (1, 2, 3, 5, 17, 61, 127):
        sizes = [Fraction(m+i, 2*m) for i in range(1, m+1)]
        weights = [(x-prev)/x for prev, x in zip([0, *sizes[:-1]], sizes)]
        r = sum(weights)
        stops = [w/r for w in weights]
        prefixes = [(1-x/y)/r for x, y in zip(sizes, sizes[1:])] + [1/r]
        assert sum(stops) == sum(prefixes) == 1
        assert all(w > 0 for w in stops + prefixes)
        for i, x in enumerate(sizes):
            assert sum(p*y/x for p, y in zip(stops[:i+1], sizes[:i+1])) == 1/r
            assert sum(p*x/y for p, y in zip(prefixes[i:], sizes[i:])) == 1/r
        # Check (1) at the exact finite-game optimum, with no rounding.
        assert (1+Fraction(2,m))*r*stops[0]*prod(1+r*p for p in stops[1:]) >= 2
    print("Verified exact primal and dual certificates on seven unrestricted stopping games.")


def check_adaptive_tapes():
    # Assign the eight tapes of length three arbitrary stopping labels on
    # the ascending input (2/3,5/6,1). Label zero means never pack.
    # Delay each bit until the current cylinder's tapes disagree about
    # the current action. Count it once for each tape that must read it.
    m, tapes = 3, 8
    profiles = {}
    minimum_cost = {}
    for labels in product(range(m+1), repeat=tapes):
        histogram = tuple(labels.count(i) for i in range(m+1))
        if not histogram[1]:
            continue
        unresolved = [(0, tapes)]
        bits = 0
        for i in range(1, m+1):
            waiting = []
            while unresolved:
                start, end = unresolved.pop()
                yes = labels[start:end].count(i)
                if yes == 0:
                    waiting.append((start, end))
                elif yes < end-start:
                    bits += end-start
                    middle = (start+end)//2
                    unresolved.extend(((start, middle), (middle, end)))
            unresolved = waiting
        minimum_cost[histogram] = min(bits, minimum_cost.get(histogram, bits))
        if histogram in profiles:
            continue
        # Worst competitive ratio over all prefixes, computed from payouts.
        score = 0
        r = 0
        for i in range(1, m+1):
            score += histogram[i]*(m+i)
            r = max(r, Fraction(tapes*(m+i), score))
        # The cheapest tree for these categories uses binary digits of
        # their masses. Use its actual noninitial leaves in (1), including
        # never-pack leaves. Extra gratuitous splits increase the product.
        first = Fraction(histogram[1], tapes)
        volumes = [4, 2, 1]
        later = [Fraction(w, tapes) for i, count in enumerate(histogram)
                 if i != 1 for w in volumes if count & w]
        assert (1+Fraction(2,m))*r*first*prod(1+r*p for p in later) >= 2
        profiles[histogram] = sum(d*w for count in histogram
                                  for d, w in enumerate(volumes, 1) if count & w)
    assert minimum_cost == profiles
    print(f"Optimized delayed bit reads over all three-bit tapes for {len(profiles)} stopping histograms.")


if __name__ == "__main__":
    check_arbitrary_probabilities()
    check_unrestricted_stopping_dual()
    check_adaptive_tapes()
    check_threshold_histories()
    check_weighted_stopping_game()
    check_small_item()
    check_colored_trees()
    check_two_bits()
    check_expected_bits()
