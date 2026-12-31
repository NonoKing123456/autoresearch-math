"""Independent finite tests for Lemmas 3 and 5. Run with Python and SciPy.

The first check compares two integer uniformizations on a graph with a wired
vacant exterior. The second computes actual vertex cuts in unions of cubes.
Neither uses a sample from the lattice process as evidence for a tail bound.
"""

from collections import Counter
from functools import cache
from itertools import product

from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_flow


SITES = tuple((x, y) for x in range(5) for y in range(2) if (x, y) != (2, 1))
NEIGHBORS = tuple(
    tuple(j for j, (xx, yy) in enumerate(SITES) if abs(x - xx) + abs(y - yy) == 1)
    for x, y in SITES
)
# Reflecting side walls and a permanently vacant reservoir at both left ports.
PORTS = {i for i, (x, _) in enumerate(SITES) if x == 0}
WEAK, FAST = 1, 2


@cache
def frontier(state):
    exterior = {i for i in PORTS if not state[i]}
    queue = list(exterior)
    while queue:
        for i in NEIGHBORS[queue.pop()]:
            if not state[i] and i not in exterior:
                exterior.add(i)
                queue.append(i)
    border = tuple((i, color) for i, color in enumerate(state) if color
                   and (i in PORTS or exterior.intersection(NEIGHBORS[i])))
    return frozenset(exterior), border


@cache
def marks(state):
    exterior, _ = frontier(state)
    result = []
    for i, color in enumerate(state):
        if color:
            for j in NEIGHBORS[i]:
                if not state[j]:
                    after = state[:j] + (color,) + state[j + 1:]
                    result.append((i, j, color, after, j in exterior))
    return result


# Rate units are 1/8, ordinary weak and fast rates are 8 and 12 units.
# A common Poisson proposal rate bounds all total rates, including hidden ones.
PROPOSAL = 16 * sum(map(len, NEIGHBORS))


def advance(law, gap, threshold, budget, numerator, exterior_weight):
    updated = Counter()
    for (state, low, nfast), mass in law.items():
        low_now = sum(color == FAST for _, color in frontier(state)[1]) <= threshold
        spent = min(budget, low + gap * low_now)
        factor = numerator if low_now and spent < budget else 4
        ordinary_total = compensator = tilted_total = 0
        for _, _, color, after, visible in marks(state):
            base = 12 if color == FAST else 8
            tilted = base * factor // 4 if color == FAST else base
            ordinary_total += base
            tilted_total += tilted
            if visible:
                compensator += tilted - base
            # One generator tilts every fast edge. For the other, weight each
            # visible fast mark and subtract its compensator on the diagonal.
            weight = base if exterior_weight and not visible else tilted
            updated[after, spent, nfast + int(visible and color == FAST)] += mass * weight
        stay = PROPOSAL - (ordinary_total + compensator if exterior_weight else tilted_total)
        assert stay > 0
        updated[state, spent, nfast] += mass * stay
    return updated


def project(law):
    out = Counter()
    for (state, low, nfast), weight in law.items():
        out[frontier(state), low, nfast] += weight
    return out


def check_exterior_likelihood():
    # Conditional on proposal times, uniformization evaluates a rate rule
    # at each proposal. A budget can expire strictly between two proposals.
    comparisons = differences = pocket_closures = hidden_fast = 0
    visited = set()
    for weak, fast in [((1, 1), (4, 0)), ((3, 0), (1, 0)), ((0, 0), (4, 1))]:
        state = tuple(WEAK if p == weak else FAST if p == fast else 0 for p in SITES)
        for threshold, budget, numerator in product((0, 1, 2), (3, 9, 100), (2, 5)):
            full = weighted = Counter({(state, 0, 0): 1})
            for step, gap in enumerate((1, 3, 2, 1, 4, 2, 1), 1):
                full = advance(full, gap, threshold, budget, numerator, False)
                weighted = advance(weighted, gap, threshold, budget, numerator, True)
                assert project(full) == project(weighted), (weak, fast, threshold, budget, step)
                assert sum(full.values()) == sum(weighted.values()) == PROPOSAL ** step
                differences += full != weighted
                comparisons += 1
                visited.update(s for s, _, _ in full)
    for state in visited:
        exterior, _ = frontier(state)
        for _, _, color, after, visible in marks(state):
            hidden_fast += not visible and color == FAST
            pocket_closures += visible and len(frontier(after)[0]) + 1 < len(exterior)
    assert min(differences, pocket_closures, hidden_fast) > 0
    print(f"{comparisons} exact projected laws agree, {differences} full laws differ, "
          f"{pocket_closures} pocket-closing marks, {hidden_fast} hidden fast marks")


def cube_cut(d, r, legs):
    center = [0] * d
    offsets = list(product(range(-r, r + 1), repeat=d))
    first = set(offsets)
    vertices = first.copy()
    last = first
    for axis, distance in legs:
        for _ in range(abs(distance)):
            center[axis] += 1 if distance > 0 else -1
            last = {tuple(a + b for a, b in zip(center, v)) for v in offsets}
            vertices.update(last)
    ids = {v: i for i, v in enumerate(vertices)}
    source = 2 * len(ids)
    sink = source + 1
    unlimited = len(ids) + 1
    rows, cols, capacities = [], [], []

    def arc(x, y, capacity):
        rows.append(x)
        cols.append(y)
        capacities.append(capacity)

    for v, i in ids.items():
        arc(2*i, 2*i+1, 1)  # Endpoints can also be deleted.
        if v in first:
            arc(source, 2*i, unlimited)
        if v in last:
            arc(2*i+1, sink, unlimited)
        for axis in range(d):
            neighbor = v[:axis] + (v[axis] + 1,) + v[axis+1:]
            if neighbor in ids:
                j = ids[neighbor]
                arc(2*i+1, 2*j, unlimited)
                arc(2*j+1, 2*i, unlimited)
    graph = csr_matrix((capacities, (rows, cols)), shape=(sink+1, sink+1))
    cut = int(maximum_flow(graph, source, sink).flow_value)
    assert 10*d*cut >= (2*r+1)**(d-1), (d, r, legs, cut)
    return cut


def check_cube_cuts():
    for d, r in [(3, 3), (3, 8), (4, 2)]:
        side = 2*r + 1
        straight = [(0, side + 1)]
        bends = straight + [(1, side), (0, -side), (2, -side)]
        retrace = [(0, side), (0, -side), (1, -side)]
        same = cube_cut(d, r, [])
        tube = cube_cut(d, r, straight)
        assert same == side**d and tube == side**(d-1)
        cuts = [cube_cut(d, r, path) for path in (bends, retrace)]
        print(f"d={d} r={r} exact vertex cuts (one cube, straight, bent, retraced): "
              f"{[same, tube, *cuts]}")


if __name__ == "__main__":
    check_exterior_likelihood()
    check_cube_cuts()
