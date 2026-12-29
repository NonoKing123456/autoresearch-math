from fractions import Fraction as F
from itertools import combinations, permutations


def require(condition, message):
    if not condition:
        print("FAIL", message)
        raise SystemExit(1)


def curve(owner, opponent, third, x):
    # Solve opponent/(1-x) + third/(1-y) = 1 for y, with a zero floor.
    cap = owner / (owner + opponent)
    require(x >= 0, ("negative opposing loss", x))
    if x >= cap:
        return F(0)
    return (owner - (owner + opponent) * x) / (1 - opponent - x)


def extreme_cost(count, budget, low, high, cost):
    if count == 0:
        return F(0)
    require(budget >= count * low, ("infeasible budget", count, budget, low))
    if high <= low or budget >= count * high:
        return count * cost(max(low, high))
    # All but one coordinate are at box endpoints at a vertex of the
    # fixed-budget polytope. Enumerate their multiplicities.
    candidates = []
    for at_high in range(count):
        at_low = count - at_high - 1
        free = budget - at_high * high - at_low * low
        if low <= free <= high:
            candidates.append(sum(
                (at_high * cost(high), at_low * cost(low), cost(free)), F(0)
            ))
    require(bool(candidates), ("missing budget vertex", count, budget, low, high))
    return min(candidates)


def loss(owner, opponent, third, count, budget, low=F(0)):
    return extreme_cost(
        count, budget, low, owner / (owner + opponent),
        lambda x: curve(owner, opponent, third, x),
    )


def fractions(entries, denominator):
    return tuple(F(entry, denominator) for entry in entries)


def pieces(low, high, interior):
    if low == high:
        return [(low, high)]
    marks = sorted({low, high, *(x for x in interior if low < x < high)})
    return list(zip(marks, marks[1:]))


def vertices(bounds):
    # Half-planes a*x+b*y <= c. Even for segments and singletons a vertex
    # of this bounded intersection has two linearly independent active rows.
    points = set()
    for (a, b, c), (d, e, f) in combinations(bounds, 2):
        determinant = a * e - b * d
        if determinant:
            x = (c * e - b * f) / determinant
            y = (a * f - c * d) / determinant
            if all(j * x + k * y <= l for j, k, l in bounds):
                points.add((x, y))
    return points


def polygon_minimum(a, b, c):
    panels = points = 0
    results = []
    # Inclusive upper floor bounds are intentional for the limiting argument.
    for p in range(1, 1 // a + 1):
        p_low, p_high = max(c, p * a), min(F(1), (p + 1) * a)
        if p_low > p_high:
            continue
        for q in range(1, 1 // b + 1):
            q_low, q_high = max(c, q * b), min(F(1), (q + 1) * b)
            if q_low > q_high:
                continue
            x_pieces = pieces(p_low, p_high, (1 - j * b / (a + b) for j in range(1, q + 1)))
            y_pieces = pieces(q_low, q_high, (1 - j * a / (a + b) for j in range(1, p + 1)))
            for x0, x1 in x_pieces:
                for y0, y1 in y_pieces:
                    corners = vertices([
                        (-1, 0, -x0), (1, 0, x1), (0, -1, -y0), (0, 1, y1),
                        (-1, -1, -1 - c),
                    ])
                    panels += bool(corners)
                    points += len(corners)
                    for x, y in corners:
                        value = loss(a, b, c, p, 1 - y) + loss(b, a, c, q, 1 - x)
                        results.append((value, p, q, x, y))
    require(bool(results), ("empty polygon domain", a, b, c))
    return panels, points, min(results)


def cutoff(reference, other):
    return max(F(0), 1 - reference * (1 - other) / (1 - 2 * other))


def loss_breaks(owner, opponent, count, lower):
    cap = owner / (owner + opponent)
    if cap > lower:
        return [count * lower + j * (cap - lower) for j in range(1, count + 1)]
    return []


def pool_cells(u, v, w, s, t):
    total = 1 - w
    # Cut at all integer levels of each affine budget/requirement ratio.
    marks = {F(0), total}
    for offset, slope, unit in ((w, 1, u), (1, -1, v), (0, 1, s), (total, -1, t)):
        if unit:
            for index in range(1, 1 // unit + 1):
                point = (index * unit - offset) / slope
                if 0 < point < total:
                    marks.add(point)
    ordered = sorted(marks)
    for left, right in zip(ordered, ordered[1:]):
        mid = (left + right) / 2
        p, q = (w + mid) // u, (1 - mid) // v
        left, right = max(left, p * s), min(right, total - q * t)
        if s:
            covering = max(1, -(-mid // s))
            right = min(right, covering * u - w)
        if t:
            covering = max(1, -(-(total - mid) // t))
            left = max(left, 1 - covering * v)
        if left <= right:
            yield left, right, p, q


def refined_cells(u, v, w, s, t):
    for left, right, p, q in pool_cells(u, v, w, s, t):
        breaks = loss_breaks(u, v, p, s)
        breaks += [1 - w - x for x in loss_breaks(v, u, q, t)]
        for lo, hi in pieces(left, right, breaks):
            yield lo, hi, p, q


def loss_sum(u, v, w, s, t, p, q, point):
    return loss(u, v, w, p, point, s) + loss(v, u, w, q, 1 - w - point, t)


def shifted(u, v, w, s, t, lo, hi, p, q, report=False):
    if p < 1 or q < 2 or lo + w < p * u or 1 - hi < q * v or 1 - lo > (q + 1) * v:
        return False
    a_budget = 1 - w - lo
    c_budget = 1 - loss(u, v, w, p, hi, s)
    if c_budget < 0:
        return True
    c_cap = curve(v, u, w, t)
    a_minimum = extreme_cost(
        q, c_budget, F(0), c_cap, lambda y: max(t, curve(v, w, u, y))
    )
    tail_budget = a_budget - a_minimum
    if tail_budget < 0:
        return True
    short_length = (q + 1) * v - 1 + hi
    c_cost = curve(u, v, w, short_length)
    a_opposite, c_opposite = a_budget - u, c_budget - c_cost
    extraction = None
    if a_opposite >= 0 and c_opposite >= 0:
        if a_opposite >= 1 or c_opposite >= 1:
            return False
        extraction = u / (1 - a_opposite) + w / (1 - c_opposite)
        if extraction > 1:
            return False
    middle = a_budget - (q - 1) * t
    end = min(middle, u + tail_budget)
    third_loss = 2 * curve(v, u, w, end) + (q - 2) * curve(v, u, w, middle)
    if report:
        require(end == u + tail_budget, ("fixed end bound", end))
        return a_budget, c_budget, a_minimum, short_length, c_cost, extraction, third_loss
    return third_loss > c_budget


def relabeling_certifies(u, v, w, depth):
    s, t = cutoff(v, max(u, w)), cutoff(u, max(v, w))

    def check(lo, hi, p, q, remaining):
        if min(loss_sum(u, v, w, s, t, p, q, x) for x in (lo, hi)) > 1:
            return True
        if remaining is None or q < 2:
            return False
        if shifted(u, v, w, s, t, lo, hi, p, q):
            return True
        if not remaining or lo == hi:
            return False
        mid = (lo + hi) / 2
        return check(lo, mid, p, q, remaining - 1) and check(mid, hi, p, q, remaining - 1)

    return all(check(lo, hi, p, q, depth) for lo, hi, p, q in refined_cells(u, v, w, s, t))


def verify_polygons():
    rows = [
        ((4, 7, 9), 20, 9, 29, F(541, 520)),
        ((1, 12, 12), 25, 77, 284, F(444, 325)),
        ((6, 7, 12), 25, 11, 40, F(1456, 1425)),
        ((7, 7, 11), 25, 8, 31, F(259, 225)),
    ]
    for entries, denominator, panels, points, minimum in rows:
        observed_panels, observed_points, witness = polygon_minimum(*fractions(entries, denominator))
        actual = witness[0]
        require((observed_panels, observed_points, actual) == (panels, points, minimum) and actual > 1,
                ("polygon minimum", entries, observed_panels, observed_points, witness))
        print(f"Residual {entries}/{denominator}: {panels} polygons, {points} vertices, min={actual} > 1")
    vector = fractions((12, 12, 12, 7, 7), 50)
    certified = {fractions(row[0], row[1]) for row in rows[1:]}
    observed = set()
    for a, b in combinations(vector, 2):
        require(a + b < F(1, 2), ("five-agent pair sum", a, b))
        observed.add(tuple(sorted((2 * a, 2 * b, 1 - 2 * (a + b)))))
    require(observed == certified, ("five-agent side triples", observed))
    print("Five-agent seam: all 10 pairs have sum < 1/2 and give one of the three certified side triples")


def verify_fixed_rows():
    u, v, w = fractions((25, 33, 42), 100)
    s, t = cutoff(v, max(u, w)), cutoff(u, max(v, w))
    require((s, t) == (0, F(3, 32)), ("fixed opposing cutoffs", s, t))
    rows = [
        (F(0), F(1, 100), 1, 3, F(718301, 479050)),
        (F(1, 100), F(1, 40), 1, 2, None),
        (F(1, 40), F(2, 25), 1, 2, F(4737, 4730)),
        (F(2, 25), F(33, 100), 2, 2, F(592377, 432820)),
        (F(33, 100), F(17, 50), 3, 2, F(66739, 38525)),
        (F(17, 50), F(389, 800), 3, 1, F(27418904, 23890525)),
    ]
    # For the neighbourhood, use the count closures and tile budgets alone.
    for p in range(1, 1 // u + 1):
        for q in range(1, 1 // v + 1):
            lo = max(F(0), p * u - w, 1 - (q + 1) * v, p * s)
            hi = min(1 - w, (p + 1) * u - w, 1 - q * v, 1 - w - q * t)
            if lo <= hi:
                matching = [(left, right) for left, right, i, j, _ in rows if (i, j) == (p, q)]
                require(bool(matching) and matching[0][0] <= lo and matching[-1][1] >= hi
                        and all(x[1] == y[0] for x, y in zip(matching, matching[1:])),
                        ("fixed count closure not covered", p, q, lo, hi))
    minima = []
    for lo, hi, p, q, expected in rows:
        if expected is None:
            values = shifted(u, v, w, s, t, lo, hi, p, q, report=True)
            targets = (F(57, 100), F(273, 430), F(13971, 25120), F(3, 200), F(2413, 6550),
                       F(6604387, 7024196), F(1111427, 1526575))
            require(values == targets and values[-2] < 1 and values[-1] > values[1],
                    ("shifted fixed row", values))
            print(f"Shifted fixed row: extraction={values[-2]} < 1, loss={values[-1]} > {values[1]}")
        else:
            marks = loss_breaks(u, v, p, s) + [1 - w - x for x in loss_breaks(v, u, q, t)]
            coords = {lo, hi, *(x for x in marks if lo < x < hi)}
            minimum = min(loss_sum(u, v, w, s, t, p, q, x) for x in coords)
            require(minimum == expected and minimum > 1, ("fixed row minimum", lo, hi, minimum))
            minima.append(str(minimum))
    print("Fixed endpoint rows cover the count closures, with minima " + ", ".join(minima) + " > 1")


def verify_small_neighbourhood():
    a, b, c = fractions((5, 6, 7), 18)
    s, t = cutoff(b, c), cutoff(a, c)
    l1, y1, l2, y2 = 1 - 2 * t - c, 1 - c - s - t, 1 - c - t, 2 * b - c
    require(s > 0 and t > 0 and 1 - 2 * b + c > 2 * a and l2 > 2 * s,
            ("small neighbourhood hypotheses", s, t, l2))

    def raw_loss(opponent, x):
        require(0 < x < 1 - opponent, ("small neighbourhood argument", x, opponent))
        return 1 - c * (1 - x) / (1 - opponent - x)

    first = raw_loss(b, l1) + 2 * raw_loss(a, y1)
    second = sum((raw_loss(b, s), raw_loss(b, l2 - s), raw_loss(a, y2)), F(0))
    require((first, second) == (F(11513, 10602), F(1325, 1296)) and min(first, second) > 1,
            ("small neighbourhood margins", first, second))
    print(f"Small-share neighbourhood: both case bounds {first}, {second} > 1")


def verify_grid():
    grid = [(a, b, 100 - a - b) for a in range(1, 50) for b in range(a, 50)
            if b <= 100 - a - b < 50]
    old, added, remaining = [], [], []
    for row in grid:
        orderings = sorted(set(permutations(fractions(row, 100))))
        if any(relabeling_certifies(*order, None) for order in orderings):
            old.append(row)
        elif any(relabeling_certifies(*order, 9) for order in orderings):
            added.append(row)
        else:
            remaining.append(row)
    require((len(grid), len(old), len(added), len(remaining)) == (208, 188, 5, 15),
            ("grid totals", len(grid), len(old), added, remaining))
    require(added == [(23, 33, 44), (23, 34, 43), (24, 33, 43), (25, 33, 42), (26, 32, 42)],
            ("shifted grid additions", added))
    print(f"Grid: {len(old) + len(added)}/{len(grid)} certified over the complete pool intervals")
    print(f"Grid: {len(old)} endpoint certificates and {len(added)} shifted additions {added}")


if __name__ == "__main__":
    verify_polygons()
    verify_small_neighbourhood()
    verify_fixed_rows()
    verify_grid()
    print("ALL CHECKS PASSED")
