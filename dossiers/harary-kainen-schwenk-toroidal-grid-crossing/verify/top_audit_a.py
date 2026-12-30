"""Cross-check the archived and current crossing-number certificates.

Run with Python 3.9+. Read only literal data from the two programs.
The first-round verifier and original audit are in round_1/consolidation.
"""

import ast
from functools import lru_cache
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, permutations, product
from math import comb
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def certificate(root, key):
    paper = (root / "MASTER_PROOF.md").read_text(encoding="utf-8")
    program = paper.split("~~~python\n", 1)[1].split("\n~~~", 1)[0]
    source = (root / "verify_master.py").read_text(encoding="utf-8")
    require(program.rstrip() == source.rstrip(), "Appendix B and the external verifier differ")
    data = next(node.value for node in ast.parse(program).body
                if isinstance(node, ast.Assign) and node.targets[0].id == key)
    table = paper.split("Exactly the following tuples survive", 1)[1].split("## 10.", 1)[0]
    tuples = [tuple(map(int, line.strip("|").split("|")))
              for line in table.splitlines() if line.startswith("| ") and line[2].isdigit()]
    require(len(tuples) == 8, "could not read the eight published survivors")
    require(len(set(tuples)) == 8, "duplicate survivor")
    data = ast.literal_eval(data)
    if key == 'words':
        return {k: tuple(decode(s) for s in line.split()) for k, line in data.items()}, tuples
    for pair in data:
        require(len(pair) == 2, pair)
        for tests in pair:
            for p, q, k, scheme, weight in tests:
                require(min(p, q, weight) > 0 and k in (1, 2, 3) and scheme in (0, 1), tests)
    return data, tuples


def decode(s):
    digits, _, multiplicity = s.partition('*')
    p, q, k, scheme = map(int, digits)
    weight = int(multiplicity or 1)
    require(min(p, q, weight) > 0 and k in (1, 2) and scheme in (0, 1), s)
    return p, q, k, scheme, weight


def round_two_lists(data, m, n):
    for v, red in ((n, True), (m, False)):
        if v < 6:
            continue
        if v <= 12:
            names = ('9a', '9b') if v == 9 else (str(v),)
        else:
            names = ('F',) if v == 15 or v >= 17 else ('D',)
        for name in names:
            yield (data[name], ()) if red else ((), data[name])


def partial_matchings(points):
    """All ways to choose an even subset and pair it."""
    if not points:
        yield ()
        return
    head, tail = points[0], points[1:]
    yield from partial_matchings(tail)
    for i, partner in enumerate(tail):
        for rest in partial_matchings(tail[:i] + tail[i + 1:]):
            yield ((head, partner),) + rest


def check_disk_parity():
    cases = 0
    for t in range(1, 6):
        matchings = list(partial_matchings(tuple(range(t))))
        masks = [sum(1 << j for pair in matching for j in pair) for matching in matchings]
        for signs in product((0, 1), repeat=t):
            minus = [[(2 * a + signs[a], 2 * b + signs[b]) for a, b in matching]
                     for matching in matchings]
            plus = [[(2 * a + 1 - signs[a], 2 * b + 1 - signs[b]) for a, b in matching]
                    for matching in matchings]
            # The endpoints in each chord are in increasing boundary order.
            parity = [[sum((a < c < b) != (a < d < b) for a, b in red for c, d in blue) % 2
                       for blue in plus] for red in minus]
            for i, x in enumerate(masks):
                for j, y in enumerate(masks):
                    require(parity[i][j] ^ parity[j][i] == bin(x & y).count("1") % 2,
                            (t, signs, matchings[i], matchings[j]))
                    cases += 1
    return cases


@lru_cache(None)
def placements(size, p, q):
    """Pin one row or bundle at zero and count actual local uses of each point.

    Both orders are counted, including twice for equal lengths. Each table
    entry is for a physical crossing, including both choices of its backward
    strand if applicable. This uses no distance-fold or convolution formula.
    """
    require(p + q < size, (size, p, q))
    center_end, end_end, bundle, mixed = ([0] * size for _ in range(4))
    for back, forward in ((p, q), (q, p)):
        for center in range(size):
            left = (center - back) % size
            right = (center + forward) % size
            for a, b, array in ((left, center, center_end), (center, right, center_end),
                                (left, right, end_end)):
                if a == 0:
                    array[b] += 1
                if b == 0:
                    array[a] += 1
            minus = [(center - step) % size for step in range(1, back + 1)]
            plus = [(center + step) % size for step in range(forward)]
            if 0 in minus:
                for d in plus:
                    bundle[d] += 1
            if 0 in plus:
                for d in minus:
                    bundle[d] += 1
            if right == 0:
                for d in minus:
                    mixed[d] += 1
            if left == 0:
                for d in plus:
                    mixed[d] += 1
    require(bundle[0] == 0, "a bundle was used on both arms")
    return center_end, end_end, bundle, mixed


@lru_cache(None)
def axis(size, tests):
    excess, first_two, columns, mixed = ([0] * size for _ in range(4))
    mass = constant = 0
    for p, q, k, scheme, coefficient in tests:
        w = 6 * coefficient
        mass += w
        constant += (k + 1) * w
        a, b, z, t = placements(size, p, q)
        for d in range(size):
            # Entries scaled by four for averaging the orders and for (5).
            excess[d] += w * (k + 1) * (a[d] + 2 * b[d])
            first_two[d] += w * (k + 1) * (a[d] if scheme else 2 * b[d])
            columns[d] += (2 * w // k) * z[d]
            mixed[d] += 2 * w * t[d]
    maxima = tuple(map(max, (excess, first_two, columns, mixed)))
    require(all(v % 4 == 0 for v in maxima), (size, maxima))
    return (mass, constant) + tuple(v // 4 for v in maxima)


def coefficients(m, n, pair):
    r, dr, ar, tr, lr, fr = axis(n, tuple(pair[0]))
    b, db, ab, tb, lb, fb = axis(m, tuple(pair[1]))
    return r + b, fr + fb, dr, db, ar + lb, ab + lr, tr + lb, tb + lr


@lru_cache(None)
def triple_numerator(v, x):
    low, extra = divmod(x, v)
    wedges = (v - extra) * comb(low, 2) + extra * comb(low + 1, 2)
    return max(0, 6 * (comb(v, 3) - (x // 2) * (v - 2)) + 4 * wedges)


@lru_cache(None)
def hit_columns(u, y):
    largest = max(i for i in range(u + 1) if comb(i, 2) - i * i // 4 <= y // 2)
    return u - largest


def excess_bound(v, u, x, y):
    capacity = comb(v - 1, 2)
    if u <= 2 * v - 5:
        capacity -= x // 2
    require(capacity > 0, (v, u, x))
    total = hit_columns(u, y) * triple_numerator(v, x)
    return 2 * (-(-total // (6 * capacity)))


def check_small_graphs():
    count = 0
    for v in range(3, 7):
        pairs = list(combinations(range(v), 2))
        flags = {edge: 1 << k for k, edge in enumerate(pairs)}
        triples = [(vertices, sum(flags[e] for e in combinations(vertices, 2)))
                   for vertices in combinations(range(v), 3)]
        vertices = [sum(flags[e] for e in pairs if i in e) for i in range(v)]
        for mask in range(1 << len(pairs)):
            edges = bin(mask).count("1")
            incidence = [0] * v
            for row_triple, inner_edges in triples:
                if mask & inner_edges == 0:
                    for i in row_triple:
                        incidence[i] += 1
            require(triple_numerator(v, 2 * edges) <= 2 * sum(incidence), (v, mask))
            if all(bin(mask & star).count("1") <= v - 3 for star in vertices):
                require(max(incidence) <= comb(v - 1, 2) - edges, (v, mask, incidence))
            count += 1
    return count


def check_six_cycle_minors():
    """Test Lemma 4 after the grid vertex of a twice-crossed pair is separated.

    On simple curves a mixed pair now gives either one mark or two. In the
    two-mark case the side argument puts all third-curve marks in one of the
    two gaps, on each curve. Orient each curve so its three blocks are in
    increasing cyclic order. Name the two visits by their order on red.
    Either order is possible on blue. No rotations at the marks are imposed.
    """
    # Branch sets of a K3,3 in the 3-by-3 grid, in row-major cell numbering.
    branch_cells = ((0,), (1,), (5,), (2,), (3, 4), (6, 7, 8))
    count = 0
    for states in product(range(3), repeat=9):
        red = [[] for _ in range(3)]
        blue = [[] for _ in range(3)]
        cells = []
        for cell, state in enumerate(states):
            i, j = divmod(cell, 3)
            visits = [2 * cell] if state == 0 else [2 * cell, 2 * cell + 1]
            red[i].extend(visits)
            blue[j].extend(reversed(visits) if state == 2 else visits)
            cells.append(visits)
        neighbors = [set() for _ in range(18)]
        for circuit in red + blue:
            for a, b in zip(circuit, circuit[1:] + circuit[:1]):
                neighbors[a].add(b)
                neighbors[b].add(a)
        branches = [{v for cell in group for v in cells[cell]} for group in branch_cells]
        for branch in branches:
            reached = {next(iter(branch))}
            stack = list(reached)
            while stack:
                more = (neighbors[stack.pop()] & branch) - reached
                reached.update(more)
                stack.extend(more)
            require(reached == branch, (states, branch))
        for left in branches[:3]:
            adjacent = set().union(*(neighbors[v] for v in left))
            require(all(adjacent & right for right in branches[3:]), (states, left))
        count += 1
    require(count == 3**9, count)
    return count


def check_six_rectangle_controls():
    """Actual plane drawings for Lemma 4, including nesting as a negative control.

    Fix three disjoint horizontal red strips of equal x extent. The three
    blue rectangular boundaries span all strips vertically. Enumerate the
    orders of their twelve endpoints (six on each axis) and both red x cuts.
    All coordinates at red-blue intersections are in general position.
    """
    def contains(outer, inner):
        return (outer[0] < inner[0] and inner[1] < outer[1]
                and outer[2] < inner[2] and inner[3] < outer[3])

    def disjoint(a, b):
        return (a[1] < b[0] or b[1] < a[0] or a[3] < b[2] or b[3] < a[2]
                or contains(a, b) or contains(b, a))

    admissible = separating_violations = 0
    # Rank the six distinct blue x endpoints. Pair them into x intervals,
    # then permute the ranks of the three bottoms and three tops separately.
    for spans in partial_matchings(tuple(range(2, 13, 2))):
        if len(spans) != 3:
            continue
        for bottom, top in product(permutations((-3, -2, -1)), permutations((11, 12, 13))):
            blue = [(*span, low, high) for span, low, high in zip(spans, bottom, top)]
            if not all(disjoint(a, b) for a, b in combinations(blue, 2)):
                continue
            same_face = all(len({contains(a, b) for b in blue if b != a}) == 1 for a in blue)
            for left, right in combinations(range(1, 14, 2), 2):
                # Each vertical side inside the x cuts crosses both horizontal
                # sides of every strip. Mark one meeting as the grid vertex.
                meetings = [2 * sum(left < x < right for x in rect[:2]) for rect in blue]
                if min(meetings) == 0:
                    continue
                if same_face:
                    require(max(meetings) - 1 >= 3, (left, right, blue, meetings))
                    admissible += 1
                elif max(meetings) - 1 < 3:
                    separating_violations += 1
    require(min(admissible, separating_violations) > 0, (admissible, separating_violations))
    return admissible, separating_violations


def check_short_intervals():
    """Allow every placement stopping by the previous contact with p+q <= floor(v/2).

    The geometric choice of end rows can only remove placements. Group alternatives
    by center because a contact uses a single placement in a given drawing.
    """
    patterns = boundary_uses = 0
    for v in range(4, 12):
        half = v // 2
        directions = {}
        for mask in range(1, 1 << v):
            backward_owner = {}
            mixed_owner = {}
            for center in range(v):
                if not mask & (1 << center):
                    continue
                previous = next(p for p in range(1, v + 1)
                                if mask & (1 << ((center - p) % v)))
                for p in range(1, min(previous, half - 1) + 1):
                    left = (center - p) % v
                    back = [(center - step) % v for step in range(1, p + 1)]
                    for a in back:
                        require(backward_owner.setdefault(a, center) == center,
                                ("shared backward edge", v, mask, center, a))
                    for q in range(1, half - p + 1):
                        right = (center + q) % v
                        front = [(center + step) % v for step in range(q)]
                        boundary_uses += 2 * (p + q) == v
                        for end, edges in ((left, front), (right, back)):
                            for edge in edges:
                                key = (end, edge)
                                require(mixed_owner.setdefault(key, center) == center,
                                        ("shared mixed crossing", v, mask, center, key))
                        for a in back:
                            for b in front:
                                key = tuple(sorted((a, b)))
                                require(directions.setdefault(key, a) == a,
                                        ("reversed crossing charge", v, center, a, b))
            patterns += 1
    require(boundary_uses > 0, "half-circumference placements were skipped")
    return patterns, boundary_uses


def check_weighted_placements():
    """Test pairs of charges for every possible common positive weight vector.

    Two proper sets can each have at most half the mass iff their union omits
    a label or they are disjoint. In the first case give the omitted label
    enough mass. For a disjoint partition give both parts equal total mass.
    An overlapping cover necessarily counts some positive mass twice.
    """
    checked = compatible = partitions = 0
    for v in range(3, 15):
        full = (1 << v) - 1
        placements = []
        for start in range(v):
            labels = [(start + j) % v for j in range(v)]
            for p in range(1, v - 1):
                back = sum(1 << j for j in labels[:p])
                for s in range(p + 1, v):
                    front = sum(1 << j for j in labels[p:s])
                    placements.append((start, labels[p], labels[s], back, front))

        # Rotate the first start to zero. A second placement may coincide
        # with the first since different columns may use identical intervals.
        for left, center, right, back, front in placements:
            if left:
                continue
            for a, i, z, other_back, other_front in placements:
                checked += 1
                first, second = back | front, other_back | other_front
                if (first | second) == full:
                    if first & second:
                        continue
                    partitions += 1
                compatible += 1
                case = (v, left, center, right, a, i, z)
                require((left, center) != (i, a), ("reversed row pair", case))
                require(not (back & other_front and front & other_back),
                        ("reversed column crossing", case))
                if center == i:
                    continue
                # On a single column a backward arm may reach the previous
                # contact as its endpoint, but cannot go past that contact.
                if ((back & ~(1 << left)) & (1 << i)
                        or (other_back & ~(1 << a)) & (1 << center)):
                    continue
                require(not back & other_back, ("shared backward edge", case))
                for row, labels1 in ((left, front), (right, back)):
                    for other_row, labels2 in ((a, other_front), (z, other_back)):
                        require(row != other_row or not labels1 & labels2,
                                ("reused mixed crossing", case, row))
    require(0 < partitions < compatible < checked, (checked, compatible, partitions))
    return checked, compatible, partitions


def matching_threshold_bounds(v):
    """Compute D_* at all budgets from its three disjoint edge classes."""
    best = [0] * (comb(v, 2) + 1)
    for low in range(v + 1):
        for high in range(v - low + 1):
            # Match nonedges of the low set. Count the unmatched clique,
            # edges out of each matched pair and edges between pairs.
            cost = min(comb(low - 2*p, 2) + p*(v - high - 2*p) + 2*comb(p, 2)
                       for p in range(low // 2 + 1))
            best[cost] = max(best[cost], low - 2*high)
    for e in range(1, len(best)):
        best[e] = max(best[e], best[e-1])
    return best


def check_matching_thresholds():
    """Attack (A6) by eliminating the high set without selecting a matching.

    For a fixed graph and low set, every common nonneighbor of a nonedge
    in the low set must be high. Their union is the minimum possible high
    set for this necessary condition, unless it meets the low set itself.
    """
    threshold_cases = density_cases = 0
    for v in range(3, 36):
        best = matching_threshold_bounds(v)
        for edges in range(1, len(best)):
            if 8*edges < v*(v-2):
                clique = max(j for j in range(v+1) if comb(j, 2) <= edges)
                require(best[edges] == clique, ("density bound", v, edges, best[edges], clique))
                density_cases += 1
        if v > 6:
            continue
        full = (1 << v) - 1
        size = [bin(mask).count("1") for mask in range(full + 1)]
        pairs = [(1 << i, 1 << j) for i, j in combinations(range(v), 2)]
        supersets = [[s for s in range(full + 1) if (s & (i | j)) == (i | j)]
                     for i, j in pairs]
        for mask in range(1 << len(pairs)):
            closed = {1 << k: 1 << k for k in range(v)}
            edges = 0
            for k, (i, j) in enumerate(pairs):
                if mask & (1 << k):
                    edges += 1
                    closed[i] |= j
                    closed[j] |= i
            high = [0] * (full + 1)
            for k, (i, j) in enumerate(pairs):
                if not mask & (1 << k):
                    common = full & ~(closed[i] | closed[j])
                    for low in supersets[k]:
                        high[low] |= common
            worst = max(size[low] - 2*size[h] for low, h in enumerate(high) if not low & h)
            require(worst <= best[edges], ("threshold graph", v, mask, worst, best[edges]))
            threshold_cases += full + 1
    return threshold_cases, density_cases


def section_eight_bound(subdivisions=8):
    """Check (15) on the continuum by exact cubic Bernstein bounds in z.

    At feasible t,z the expression is concave in a. At either endpoint of a
    it is affine in t. Thus four corner cubics suffice, including infeasible
    endpoint values of t. This check uses neither of the published tangents.
    """
    def phi(a, t, z):
        return (Fraction(57, 2) * a * z**2
                + (Fraction(76, 3) - 28 * a**2 * z**2) * (1 - t - z)
                - 12 - (95 * a - 60) * t)

    lower = []
    for a, t in product((Fraction(1, 2), Fraction(1)), (Fraction(0), Fraction(1, 21))):
        for left in range(subdivisions):
            first, inner1, inner2, last = (
                phi(a, t, Fraction(3 * left + offset, 3 * subdivisions)) for offset in range(4))
            # Recover the two interior Bernstein coefficients from p(1/3), p(2/3)
            # in local interval coordinates. The four basis functions sum to one.
            twice_b1_plus_b2 = (27 * inner1 - 8 * first - last) / 6
            b1_plus_twice_b2 = (27 * inner2 - first - 8 * last) / 6
            b1 = (2 * twice_b1_plus_b2 - b1_plus_twice_b2) / 3
            b2 = (2 * b1_plus_twice_b2 - twice_b1_plus_b2) / 3
            lower.append(min(first, b1, b2, last))
    require(min(lower) > 0, ("Section 8 nonpositive Bernstein coefficient", min(lower)))
    return min(lower)


def reduced_matrix_possible(rows, cols, contacts):
    if min(rows, cols) < 3:
        return True
    for r, c in ((rows, cols), (cols, rows)):
        # Add contacts to the rows in round-robin order for the minimum.
        used = sum(comb((max(0, contacts) + j) // r, 3) for j in range(r))
        if used > 2 * comb(c, 3):
            return False
    return True


def finite(data):
    survivors = []
    sizes = candidates = 0
    for m in range(3, 21):
        for n in range(m, 2 * m - 2):
            if n > m and n // 2 - 1 > 2 * ((m - 3) // 2):
                continue
            sizes += 1
            N, D = n * m, 2 * n + 1
            incidence_gap = n if m == n else 3 * n
            lists = round_two_lists(data, m, n) if isinstance(data, dict) else data
            tests = [coefficients(m, n, pair) for pair in lists
                     if all(p + q < v for rows, v in zip(pair, (n, m))
                            for p, q, k, scheme, weight in rows)]
            budget_tests = []
            for H, F, dr, db, cr, cb, pr, pb in tests:
                price = max(cr, cb)
                budget_tests.append((price - H - F, H, price - pr, price - pb,
                                     F * N + n * dr + m * db - price * D))
            # Loop in units of unordered pairs, with counts of crossings added later.
            for red_pairs in range(n // 2 - 1, (N - incidence_gap) // 4 + 1):
                X = 2 * red_pairs
                for blue_pairs in range(m // 2 - 1, (N - m) // 4 + 1):
                    Y = 2 * blue_pairs
                    candidates += 1
                    E = max(excess_bound(n, m, X, Y), excess_bound(m, n, Y, X))
                    q_min = max(D + X + Y, incidence_gap + 2 * X, m + 2 * Y)
                    q_max = N - E
                    if q_min > q_max:
                        continue
                    # Maximize the slack of each necessary budget bound over the
                    # entire interval of Q. This also handles negative a in (14).
                    if any(rhs + slope * (q_max if slope > 0 else q_min)
                           < H * E + red * X + blue * Y
                           for slope, H, red, blue, rhs in budget_tests):
                        continue
                    for R in range(X, (q_max - incidence_gap) // 2 + 1, 2):
                        for B in range(Y, min((q_max - m) // 2, q_max - D - R) + 1, 2):
                            Q = max(D + R + B, incidence_gap + 2 * R, m + 2 * B)
                            S = Q + E
                            if any(H * S > F * (N - Q) + n * dr + m * db + pr * X + pb * Y
                                   + cr * (R - X) + cb * (B - Y)
                                   for H, F, dr, db, cr, cb, pr, pb in tests):
                                continue
                            rows, cols = n - (R - X) // 2, m - (B - Y) // 2
                            if reduced_matrix_possible(rows, cols, S - N + rows * cols):
                                survivors.append((m, n, X, Y, E, Q, R, B))
    return sizes, candidates, survivors


def large(pair, lo, hi, margin):
    """Cover the (x,y) square with rational boxes and compare roots by squaring."""
    coeff = coefficients(21, 21, pair)
    require(all(p + q <= 10 for tests in pair for p, q, *rest in tests), "large span")
    require(all(coefficients(v, v, pair) == coeff for v in (22, 23, 35, 101)), coeff)
    H, F, dr, db, cr, cb, pr, pb = coeff
    C = max(cr, cb)
    a = H + F - C
    require(min(a, C - pr, C - pb) >= 0, coeff)
    rhs = F + max(0, dr + db / lo - 2 * C - a / hi) * Fraction(1, 21)
    half = Fraction(1, 2)
    boxes = [(Fraction(0), half, Fraction(0), half, 0)]
    accepted = 0
    while boxes:
        x0, x1, y0, y1, depth = boxes.pop()
        base = 2 * a * max(x0, y0) + (C - pr) * x0 + (C - pb) * y0
        factor = Fraction(2 * H, 3) * max(0, 1 - 2 * x1 / (lo - Fraction(2, 21)))
        radicand = 2 * hi * y1 + Fraction(1, 21 ** 2)
        # Need base + factor * (20/21 - sqrt(radicand))_+ > rhs + margin.
        deficit = rhs + margin - base
        numerator = Fraction(20, 21) * factor - deficit
        if deficit < 0 or (numerator > 0 and numerator ** 2 > factor ** 2 * radicand):
            accepted += 1
            continue
        require(depth < 40, ("uncertified box", x0, x1, y0, y1, margin))
        if x1 - x0 >= y1 - y0:
            mid = (x0 + x1) / 2
            boxes.extend(((x0, mid, y0, y1, depth + 1), (mid, x1, y0, y1, depth + 1)))
        else:
            mid = (y0 + y1) / 2
            boxes.extend(((x0, x1, y0, mid, depth + 1), (x0, x1, mid, y1, depth + 1)))
    return accepted


def excludes_seven_square(required):
    # No heavy pairs. Enumerate ordered degree profiles up to permutation.
    for profile in combinations_with_replacement(range(8), 7):
        if sum(profile) < required or sum(comb(w, 3) for w in profile) > 2 * comb(7, 3):
            continue
        require(profile == (5,) * 7, profile)
        masks = [sum(1 << j for j in cols) for cols in combinations(range(7), 5)]
        masks.sort()

        def extend(rows, lower):
            if len(rows) == 7:
                return True
            for idx in range(lower, len(masks)):
                mask = masks[idx]
                if all(bin(mask & a & b).count("1") <= 2 for a, b in combinations(rows, 2)):
                    if extend(rows + (mask,), idx):
                        return True
            return False

        # Rename columns to make the first row the lexicographically smallest mask.
        if extend((masks[0],), 0):
            return False
    return True


def check_residuals(tuples):
    five = list(combinations(range(5), 2))
    # Minimum number of heavy pairs hitting all triples in five columns.
    forced = min(len(edges) for k in range(11) for edges in combinations(five, k)
                 if all(any(a in tri and b in tri for a, b in edges)
                        for tri in combinations(range(5), 3)))
    for m, n, X, Y, E, Q, R, B in tuples:
        if m == n == 7:
            require((X, Y) == (R, B) and excludes_seven_square(Q + E), "7-square")
        elif m == n == 6:
            require(R - X == B - Y == 2, "6-square heavy pairs")
            # Remove one heavy column. Either heavy row can now be deleted.
            for common in combinations_with_replacement(range(6), 4):
                for a, b in combinations_with_replacement(range(6), 2):
                    if a + b + sum(common) < Q + E - 6:
                        continue
                    require(sum(comb(w, 3) for w in common) + max(comb(a, 3), comb(b, 3))
                            > 2 * comb(5, 3), ("6-square row profile", common, a, b))
        else:
            degree = (m - 3) // 2
            require(n > m and n // 2 - 1 == 2 * degree and 3 + 2 * degree == m
                    and degree >= 2 and R == X and (B - Y) // 2 < forced, ("rectangle", m, n))


def main():
    print("Round 1, archived certificate")
    data, expected = certificate(ROOT / 'round_1' / 'consolidation', 'lists')
    print("Paired-exit configurations checked for Lemma 1:", check_disk_parity())
    print("Simple graphs checked for the triple bounds:", check_small_graphs())
    sizes, candidates, remaining = finite(data)
    require(remaining == expected, ("finite survivors", remaining))
    print("Dimensions, pair counts, and matching survivors:", sizes, candidates, len(remaining))
    for pair, lo, hi, margin in ((data[0], Fraction(1), Fraction(3, 2), 494),
                                 (data[1], Fraction(3, 2), Fraction(2), 213)):
        boxes = large(pair, lo, hi, margin)
        print(f"Ratio [{lo}, {hi}]: gap > {margin} on {boxes} rational boxes")
    check_residuals(remaining)
    print("All eight residual exclusions checked.")
    print("Round 2, direct placements, wider pair ranges and the original budget filter")
    current, published = certificate(ROOT, 'words')
    # axis() scales the average by 6. The paper adds both orders.
    for name, row in [('L', (76, 196, 72, 26, 60, 24)), ('T', (44, 116, 47, 16, 33, 14))]:
        require(all(p+q <= 10 for p, q, *_ in current[name]), name)
        for size in (21, 22, 23, 35, 101):
            require(axis(size, current[name]) == tuple(3*x for x in row), (size, name))
    sizes, candidates, rows = finite(current)
    require(rows == remaining, (rows, remaining))
    require([(m,n,R,B,X,Y,E+Q) for m,n,X,Y,E,Q,R,B in rows] == published, published)
    check_residuals(rows)
    print("Dimensions, pair counts, and matching survivors:", sizes, candidates, len(rows))
    print("Both sets of weights give the same eight excluded tuples.")
    patterns, boundary = check_short_intervals()
    print(f"Lemma 3 charge uniqueness: {patterns} contact patterns, {boundary} exact-half placements.")
    print("Section 8 rational Bernstein lower bound for Phi:", section_eight_bound())
    print("Lemma 4 simple-curve block orders with explicit K3,3 minors:", check_six_cycle_minors())
    good, separating = check_six_rectangle_controls()
    print("Lemma 4 rectangle controls, admissible and separating counterexamples:", good, separating)
    checked, compatible, partitions = check_weighted_placements()
    print("All-positive-weight placement pairs, feasible pairs, and exact partitions:",
          checked, compatible, partitions)
    require(all(n-X//2 > 3 for m,n,X,Y,E,Q,R,B in rows), "component exclusion")
    sharp = section_eight_bound(32)
    require(sharp > Fraction(7, 8), ("claimed Phi margin", sharp))
    print("Refined rational Bernstein lower bound for Phi:", sharp)
    graph_sets, budgets = check_matching_thresholds()
    print("Matching thresholds, graph/subset cases and sparse edge budgets:", graph_sets, budgets)
    print("PASS")


if __name__ == "__main__":
    main()
