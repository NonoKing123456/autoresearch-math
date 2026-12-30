"""Cold audit of every formal join. Run with plain Python 3, from any directory."""

from collections import defaultdict
from itertools import combinations, product
from pathlib import Path


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def index(digits):
    value = 0
    for digit in reversed(digits):
        value = 6 * value + digit
    return value


def read_certificate():
    table = {}
    for line in Path(__file__).with_name("potential.txt").read_text().splitlines():
        name, *values = line.split()
        shape = () if name == "-" else tuple(map(int, name))
        require(shape not in table, ("duplicate", shape))
        table[shape] = tuple(map(int, values))
    shapes = {tuple(b - a for a, b in zip((0,) + ends, ends))
              for size in range(6) for ends in combinations(range(1, 6), size)}
    require(set(table) == shapes and table[()] == (0,), "shape set or root")
    for shape, values in table.items():
        require(len(values) == 6 ** len(shape), ("table size", shape))
        for digits in product(range(6), repeat=len(shape)):
            address = index(digits)
            for i, d in enumerate(digits):
                if d:
                    require(values[address] >= values[address - 6 ** i],
                            ("monotonicity", shape, digits))
    return table


def side_profiles(table):
    # First prescribe the degrees in the newly completed graph. A shape with
    # these degrees is recovered by adding the residual copies pointwise.
    by_degree = defaultdict(list)
    for shape in table:
        for degree in product(*(range(d + 1) for d in shape)):
            residual = tuple(s - d for s, d in zip(shape, degree))
            by_degree[degree].append((residual, sum(residual), table[shape]))
    return by_degree


def edge_sets(left, right):
    # Exact degrees at every child group. Corner degrees are unrestricted.
    split = len(left) + 1
    end = split + len(right) + 1

    def rows(i, remaining, chosen):
        if i == split:
            if all(x <= 1 for x in remaining):
                edges = chosen + tuple((0, split + j + 1)
                                       for j, x in enumerate(remaining) if x)
                yield edges
                yield edges + ((0, end),)
            return
        neighbors = [j for j, d in enumerate(remaining) if d] + [len(right)]
        for selected in combinations(neighbors, left[i - 1]):
            rest = list(remaining)
            for j in selected:
                if j < len(right):
                    rest[j] -= 1
            yield from rows(i + 1, rest, chosen + tuple(
                (i, split + j + 1) for j in selected))

    yield from rows(1, right, ())


def check_boxes(left, right, parent, split, offsets, residual, limits, gain,
                active, high, lower):
    # Bisect integer boxes. On raising one lower bound, propagate it through
    # incident constraints. All feasible points remain within the new caps.
    end = len(residual) - 1
    if left[index(high[1:split])] + right[index(high[split+1:end])] + gain <= lower:
        return
    boxes = [([0] * len(high), high)]
    while boxes:
        low, high = boxes.pop()
        # A non-surviving coordinate can stay at its upper value when no
        # constraint involving it fails at the upper corner.
        candidates = active.copy()
        for i, j, limit in limits:
            if high[i] + high[j] > limit:
                candidates.extend((i, j))
        v = max(candidates, key=lambda x: high[x] - low[x], default=0)
        require(high[v] > low[v], ("potential violation", residual, limits, low, gain))
        mid = (low[v] + high[v]) // 2
        high1, low2 = high.copy(), low.copy()
        high1[v], low2[v] = mid, mid + 1
        for i, j, limit in limits:
            if v == i:
                high[j] = min(high[j], limit - low2[v])
            if v == j:
                high[i] = min(high[i], limit - low2[v])
        # Before the split high[v] was compatible with every other lower
        # bound. Both new lower corners are therefore feasible.
        for lo, hi in ((low, high1), (low2, high)):
            upper = left[index(hi[1:split])] + right[index(hi[split+1:end])] + gain
            lower = parent[index([lo[u] + offsets[u] for u in active])]
            if upper > lower:
                boxes.append((lo, hi))


def profiles_for_count(table, left, right, split, end, offsets):
    # At given group degrees and edge count, the spanning counts are
    # fixed. Prepare the boxes, including every possible middle multiplicity.
    cases = []
    total = 0
    for lrem, nl, lvals in left:
        for rrem, nr, rvals in right:
            for middle in range(6 - nl - nr):
                total += 1
                residual = (0,) + lrem + (middle,) + rrem + (0,)
                active = [v for v in range(1, end) if residual[v]]
                if any(offsets[v] > 5 for v in active):
                    continue
                parent = table[tuple(residual[v] for v in active)]
                lower = parent[index([offsets[v] for v in active])]
                caps = [5] * len(residual)
                caps[0] = caps[split] = caps[end] = 0
                for v in active:
                    caps[v] = min(caps[v], 5 - offsets[v])
                prefix = [0]
                for r in residual:
                    prefix.append(prefix[-1] + r)
                cases.append((lvals, rvals, parent, residual, active, caps, lower, prefix))
    return total, cases


def check_joins(table):
    profiles = side_profiles(table)
    total = feasible = 0
    for ld, rd in product(profiles, repeat=2):
        split = len(ld) + 1
        end = split + len(rd) + 1
        prepared = {}
        for edges in edge_sets(ld, rd):
            # All new edges bridge the split. Two such chords alternate
            # exactly when their left and right endpoints increase together.
            q = len(edges)
            if q not in prepared:
                # On the left h_v = q minus degrees at left groups >= v.
                # On the right subtract degrees at right groups <= v.
                offsets = [sum(i < v < j for i, j in edges) for v in range(end + 1)]
                size, cases = profiles_for_count(table, profiles[ld], profiles[rd],
                                                 split, end, offsets)
                prepared[q] = offsets, size, cases
            offsets, size, cases = prepared[q]
            total += size
            if not cases:
                continue
            budgets = [(i, j, 5 - sum((i-k)*(j-l) > 0 for k, l in edges))
                       for i, j in edges]
            for lvals, rvals, parent, residual, active, caps, lower, prefix in cases:
                high = caps.copy()
                limits = []
                for i, j, b in budgets:
                    limit = b - (prefix[j] - prefix[i+1])
                    if limit < 0:
                        break
                    if high[i] > limit:
                        high[i] = limit
                    if high[j] > limit:
                        high[j] = limit
                    limits.append((i, j, limit))
                else:
                    feasible += 1
                    check_boxes(lvals, rvals, parent, split, offsets, residual,
                                limits, 10*q - 27, active, high, lower)
    require((total, feasible) == (5793060, 2142173), (total, feasible))
    print(f"{total} joins, {feasible} with admissible loads. All inequalities hold.")


def geometric_crossing(first, second):
    # Put vertex i at (i,i²). Every point is exposed by its tangent.
    def orientation(i, j, k):
        return (j-i) * (k*k-i*i) - (k-i) * (j*j-i*i)

    a, b = first
    c, d = second
    return (orientation(a, b, c) * orientation(a, b, d) < 0
            and orientation(c, d, a) * orientation(c, d, b) < 0)


def exact_small_maximum(n):
    # Hull edges can all be present. Search the crossing graph of the
    # diagonals for a largest induced subgraph of maximum degree five.
    chords = [e for e in combinations(range(n), 2) if 1 < e[1]-e[0] < n-1]
    neighbors = [sum(1 << j for j, f in enumerate(chords) if geometric_crossing(e, f))
                 for e in chords]
    best = 0
    visited = set()

    def search(mask):
        nonlocal best
        if mask.bit_count() <= best or mask in visited:
            return
        visited.add(mask)
        pivot = max((i for i in range(len(chords)) if mask & (1 << i)),
                    key=lambda i: (neighbors[i] & mask).bit_count())
        hits = mask & neighbors[pivot]
        if hits.bit_count() <= 5:
            best = mask.bit_count()
            return
        search(mask ^ (1 << pivot))
        # If the pivot stays, any feasible solution keeps at most five of
        # its current neighbors. They fit inside one of these five-subsets.
        others = mask ^ hits
        if others.bit_count() + 5 > best:
            bits = [1 << i for i in range(len(chords)) if hits & (1 << i)]
            for keep in combinations(bits, 5):
                search(others | sum(keep))

    search((1 << len(chords)) - 1)
    return n + best


def check_small_extrema():
    maxima = [exact_small_maximum(n) for n in range(3, 10)]
    for n, edges in enumerate(maxima, 3):
        require(10 * edges <= 37 * n - 64, ("small counterexample", n, edges))
    print("Independent exact maxima for n=3 through 9:", maxima)


if __name__ == "__main__":
    check_small_extrema()
    check_joins(read_certificate())
