"""Independent exact audit using only the Python 3.10+ standard library."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import isqrt, prod


def cut_mask(edges, shore):
    return sum(1 << i for i, (v, w) in enumerate(edges)
               if ((shore >> v) ^ (shore >> w)) & 1)


def check_loop_split():
    # Incidences 2i and 2i+1 belong to the same loop in the five-loop bouquet.
    sizes = {True: [], False: []}
    for pair in combinations(range(10), 2):
        split = [(int(2*i in pair), int(2*i+1 in pair)) for i in range(5)]
        split.append((0, 1))
        sizes[pair[0] // 2 == pair[1] // 2].append(cut_mask(split, 2).bit_count())
    assert sizes[True] == [1] * 5 and sizes[False] == [3] * 40
    print("Five-loop bouquet: all 5 same-loop pairs create a bridge;"
          " all 40 distinct-loop pairs give cut size 3.")


W = [(i, (i+1) % 8) for i in range(8)] + [(i, i+4) for i in range(4)]


def deletions_from_trees():
    """A surviving graph is connected precisely when it contains a spanning tree."""
    valid = set()
    full_mask = (1 << len(W)) - 1
    for edges in combinations(range(len(W)), 7):
        labels = list(range(8))
        for i in edges:
            left, right = (labels[v] for v in W[i])
            if left == right:
                break
            labels = [left if label == right else label for label in labels]
        else:
            complement = full_mask ^ sum(1 << i for i in edges)
            mask = complement
            while mask:
                valid.add(mask)
                mask = (mask - 1) & complement
            valid.add(0)
    return valid


VALID = deletions_from_trees()
DEGREE = [mask.bit_count() if mask in VALID else -1 for mask in range(1 << 12)]


def directional_coefficients(direction):
    """Record the constant and quadratic coefficients of the subdivision polynomial.

    The symbolic rail and rung lengths are distinct. A quadratic term chooses
    two displaced edges of the deleted set, leaving an ordinary length factor
    for each other deleted edge.
    """
    constant, quadratic = Counter(), Counter()
    for mask in VALID:
        k = mask.bit_count()
        if k < 2:
            continue
        edges = [i for i in range(12) if mask & (1 << i)]
        rungs = sum(i >= 8 for i in edges)
        rails = k - rungs
        constant[k, rails, rungs] += 1
        for i, j in combinations(edges, 2):
            removed_rungs = int(i >= 8) + int(j >= 8)
            key = (k, rails - 2 + removed_rungs, rungs - removed_rungs)
            quadratic[key] += direction[i] * direction[j]
    return constant, quadratic


def multiply(a, b):
    """Integer polynomial product, with coefficients in ascending order."""
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i+j] += x*y
    return out


def resultant(f, g):
    """Sylvester determinant in u. Row i of each input is [t^i] in ascending u."""
    def rows(poly, copies):
        columns = list(zip(*poly))[::-1]
        return [[[0]]*i + columns + [[0]]*(copies-1-i) for i in range(copies)]

    m, n = len(f[0])-1, len(g[0])-1
    matrix = rows(f, n) + rows(g, m)

    def determinant(cols):
        if not cols:
            return [1]
        row = matrix[len(matrix) - len(cols)]
        total = Counter()
        for i, col in enumerate(cols):
            if any(row[col]):
                minor = determinant(cols[:i] + cols[i+1:])
                for j, c in enumerate(multiply(row[col], minor)):
                    total[j] += (-1)**i * c
        return [total[i] for i in range(max(total, default=0)+1)]

    return determinant(list(range(m+n)))


def expand(counts, loss):
    """Expand each degree k at lengths 1-u and 1+2u, with loss missing factors."""
    table = [[0] * (6-loss) for _ in range(4)]
    for (k, a, b), c in counts.items():
        assert a + b == k-loss
        term = [c]
        for factor in [[1, -1]]*a + [[1, 2]]*b:
            term = multiply(term, factor)
        for i, v in enumerate(term):
            table[k-2][i] += v
    return table


def check_switch():
    def four_transfer(rails):
        return [-int(i in rails) for i in range(8)] + [1]*4

    constant, qa = directional_coefficients(four_transfer({0, 2, 4, 6}))
    _, qd = directional_coefficients(four_transfer({0, 1, 3, 6}))
    # Differentiate the constant term in the displacement and divide by 8.
    stationarity = []
    for row in expand(constant, 0):
        derivative = [i*v for i, v in enumerate(row) if i]
        assert all(v % 8 == 0 for v in derivative)
        stationarity.append([v//8 for v in derivative])
    assert stationarity[0] == [0, -3, 0, 0, 0]
    # The second factor is 10(1-u)^2 - 9, with smaller root alpha.
    assert stationarity[3] == multiply([7, 4, -2], [1, -20, 10])

    # The quadratic coefficients are minus half the corresponding losses.
    # Preserve negative entries in the difference and remove the t=0 tie.
    qa.subtract(qd)
    rows = expand(qa, 2)
    assert not any(rows[0])
    difference = [[2*v for v in row] for row in rows[1:]]
    assert difference == [[2, 4, 0, 0], [2, 32, -16, 0], [-28, 96, 72, -32]]
    # alpha is in (0, 1/16), so the leading t coefficient there is negative.
    bound = Fraction(1, 16)
    assert 10*(1-bound)**2 < 9
    tail = difference[2]
    assert tail[0] + sum(max(0, v)*bound**i for i, v in enumerate(tail) if i) < 0

    # A common u forces this determinant to vanish. After division by t^10
    # it decreases strictly from +infinity to -infinity with negative derivative.
    det = resultant(stationarity, difference)
    assert len(det) == 18  # degree bound 3*3 + 4*2, including leading zeros
    assert det[:6] == [0]*6 and all(c > 0 for c in det[6:11])
    assert all(c < 0 for c in det[11:16]) and det[16:] == [0, 0]
    print("Graph-derived stationarity and four-transfer equations have exactly "
          "one possible positive switch parameter, of multiplicity one.")


def evaluation_grid(base, step, k):
    """Evaluate the homogeneous deletion polynomial on a 12-dimensional box."""
    values = [int(degree == k) for degree in DEGREE]
    for i, (length, change) in enumerate(zip(base, step)):
        bit = 1 << i
        for start in range(0, len(values), 2*bit):
            for low in range(start, start+bit):
                high = low+bit
                constant, linear = values[low], values[high]
                values[low] = constant+length*linear
                values[high] = constant+(length+change)*linear
    return values


def local_polynomials(s, period):
    # Include every balanced unit transfer within four transfers of each
    # center, also at the neighboring periods and in the reverse direction.
    by_total = {}
    for h in range(period-1, period+3):
        base = [s-h]*8 + [s+2*h]*4
        for sign in (-1, 1):
            step = [-sign]*8 + [sign]*4
            grids = [evaluation_grid(base, step, k) for k in range(2, 6)]
            for mask in range(1 << 12):
                q = (mask >> 8).bit_count()
                if (mask & 255).bit_count() != q:
                    continue
                curve = tuple(grid[mask] for grid in grids)
                total = 8*h+sign*q
                by_total.setdefault(total, set()).add(curve)
    return by_total


def best(curves, odds):
    # Discard common constant/linear terms, divide by odds squared,
    # and multiply by the common denominator cubed.
    n, d = odds.as_integer_ratio()
    weights = (d**3, n*d*d, n*n*d, n**3)
    return max(sum(v*w for v, w in zip(curve, weights)) for curve in curves)


def check_four_totals(s, j):
    curves = local_polynomials(s, j)
    crossings = []
    for q in (-2, 0, 2, 4, 6):
        left, right = curves[8*j+q], curves[8*j+q+2]
        lo, hi = Fraction(0), Fraction(1)
        assert best(left, lo) > best(right, lo)
        assert best(left, hi) < best(right, hi)
        for _ in range(56):
            mid = (lo+hi)/2
            if best(left, mid) > best(right, mid):
                lo = mid
            else:
                hi = mid
        crossings.append((lo, hi))
    for q, (previous, following) in enumerate(zip(crossings, crossings[1:])):
        assert previous[1] < following[0]
        odds = (previous[1]+following[0])/2
        target = 8*j+2*q
        value = best(curves[target], odds)
        assert all(best(other, odds) < value for n, other in curves.items() if n != target)
    print(f"s={s}, j={j}: strict exact witnesses for 4 totals among "
          f"{sum(map(len, curves.values()))} (total, polynomial) pairs.")


def square_minimum(total, size):
    """Least sum of squares for size integers with the given sum."""
    quotient, remainder = divmod(total, size)
    return (size - remainder)*quotient**2 + remainder*(quotient + 1)**2


def bounded_offsets(size, total, cap, base):
    """All ordered offsets of sum total with square sum <= cap and base+x >= 0."""
    if cap < square_minimum(total, size):
        return
    if size == 1:
        if total >= -base:
            yield (total,)
        return
    radius = isqrt(cap)
    for head in range(max(-base, -radius), radius+1):
        for tail in bounded_offsets(size-1, total-head, cap-head**2, base):
            yield (head,) + tail


def certify_global_total(s, scaled_odds, seed):
    """Certify a finite optimum over all weak compositions, without localization.

    Rotational averaging bounds each degree >= 3 for a fixed rung sum.
    Keep the EXACT norm penalty from degree 2. This gives an integer norm
    budget for each class sum. Enumerate every vector inside that budget.
    """
    cuts = {cut_mask(W, shore) for shore in range(1, 128)}
    by_degree = {}
    counts = {}
    for k in range(2, 6):
        terms = []
        for subset in combinations(range(12), k):
            removed = sum(1 << i for i in subset)
            if all(removed & cut != cut for cut in cuts):
                terms.append(subset)
        by_degree[k] = terms
        counts[k] = Counter(sum(i >= 8 for i in subset) for subset in terms)

    odds = scaled_odds / s
    n, d = odds.as_integer_ratio()
    weights = {k: n**(k-2)*d**(5-k) for k in by_degree}

    def score(lengths):
        return sum(weight * sum(prod(lengths[i] for i in subset)
                                for subset in by_degree[k])
                   for k, weight in weights.items())

    size = 12*s
    target = sum(seed[8:])
    assert sum(seed) == size and min(seed) > 0
    incumbent = score(seed)
    scale = 8**5
    equal = tested = 0
    for rungs in range(size+1):
        rails = size - rungs
        # Multiplication by 8 clears both class-mean denominators.
        upper = sum(weights[k] * 8**(5-k)
                    * sum(count * rails**(k-h) * (2*rungs)**h
                          for h, count in counts[k].items()) for k in (3, 4, 5))
        # score >= incumbent implies norm^2 <= cap, including equality.
        cap = size**2 + 2*(upper - scale*incumbent)//(scale*weights[2])
        rail_base, rail_extra = divmod(rails, 8)
        rung_base, rung_extra = divmod(rungs, 4)
        offset_cap = (cap - 8*rail_base**2 - 2*rail_base*rail_extra
                      - 4*rung_base**2 - 2*rung_base*rung_extra)
        for rr in bounded_offsets(8, rail_extra, offset_cap-rung_extra, rail_base):
            remaining = offset_cap - sum(x*x for x in rr)
            for gg in bounded_offsets(4, rung_extra, remaining, rung_base):
                lengths = tuple(rail_base+x for x in rr) + tuple(rung_base+x for x in gg)
                value = score(lengths)
                tested += 1
                assert value <= incumbent, (s, scaled_odds, lengths)
                if value == incumbent:
                    assert rungs == target, (rungs, target, lengths)
                    equal += 1
    assert equal > 0
    print(f"s={s}, t={scaled_odds}: global integer optimum has transfer total "
          f"{target-4*s}; {equal} labeled ties, {tested} vectors after norm pruning.")


def check_global_winners():
    certify_global_total(1, Fraction(1, 100), (1,)*12)
    s = 8192
    center = (s-1,)*8 + (s+2,)*4
    unit = (-1,)*8 + (2,)*4
    pair = (-1, 0, 0, 0, -1, 0, 0, 0, 1, 1, 0, 0)
    alternating = (-1, 0)*4 + (1,)*4
    witnesses = [
        ("0.019", (0,)*12),
        ("0.022449", pair),
        ("0.024", alternating),
        ("0.025158", tuple(v-x for v, x in zip(unit, pair))),
    ]
    for t, displacement in witnesses:
        seed = tuple(b+x for b, x in zip(center, displacement))
        certify_global_total(s, Fraction(t), seed)


if __name__ == "__main__":
    check_loop_split()
    # Independently cross-check tree-based connectivity against every cut.
    cuts = {cut_mask(W, shore) for shore in range(1, 128)}
    assert VALID == {m for m in range(4096) if all(m & c != c for c in cuts)}
    assert [DEGREE.count(k) for k in range(6)] == [1, 12, 66, 212, 409, 392]
    check_switch()
    for case in [(80, 2), (8192, 1), (8192, 100), (8192, 400), (8192, 419)]:
        check_four_totals(*case)
    check_global_winners()
