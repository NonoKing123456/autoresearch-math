"""Independent exact certificates and finite checks for the Q3 proof note.

SciPy proposes dual multipliers. The bound is recomputed with Python integers
from the defining rows, including a correction for the worst dual residual.
"""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
from math import comb, lcm

from scipy.optimize import linprog
from scipy.sparse import csr_matrix


VERTICES = tuple(range(8))
FULL = (1 << len(VERTICES)) - 1
EDGES = tuple((u, u | axis) for axis in (1, 2, 4) for u in VERTICES if not u & axis)
EDGE_FULL = (1 << len(EDGES)) - 1
EDGE_BIT = {edge: 1 << index for index, edge in enumerate(EDGES)}
ODD = sum(1 << u for u in VERTICES if u.bit_count() % 2)
EVEN = FULL ^ ODD


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}", flush=True)
        raise SystemExit(1)


def submasks(mask):
    current = mask
    while current:
        yield current
        current = (current - 1) & mask
    yield 0


def vertex_mask(vertices):
    return sum(1 << u for u in vertices)


def component(start, edge_set, allowed):
    reached = 1 << start
    while True:
        grown = reached
        for index, (u, v) in enumerate(EDGES):
            if edge_set & (1 << index) and reached & ((1 << u) | (1 << v)):
                grown |= ((1 << u) | (1 << v)) & allowed
        if grown == reached:
            return reached
        reached = grown


def edge_vertices(edge_set, *, boundary=False):
    result = 0
    for index, (u, v) in enumerate(EDGES):
        if edge_set & (1 << index):
            endpoints = (1 << u) | (1 << v)
            result = result ^ endpoints if boundary else result | endpoints
    return result


SUPPORT = tuple(edge_vertices(mask) for mask in range(EDGE_FULL + 1))
CONNECTED = tuple(component(0, mask, FULL) == FULL for mask in range(EDGE_FULL + 1))
AVAILABLE = tuple(
    sum(1 << index for index, (u, v) in enumerate(EDGES) if not support & ((1 << u) | (1 << v)))
    for support in range(FULL + 1)
)


def swap_axes(u):
    return (u & 4) | ((u & 1) << 1) | ((u & 2) >> 1)


IMAGE_BITS = tuple(EDGE_BIT[tuple(sorted((swap_axes(u), swap_axes(v))))] for u, v in EDGES)
IMAGE = tuple(
    sum(bit for index, bit in enumerate(IMAGE_BITS) if mask & (1 << index))
    for mask in range(EDGE_FULL + 1)
)
REPRESENTATIVES = tuple(mask for mask in range(EDGE_FULL + 1) if mask <= IMAGE[mask])
INDEX = {rep: i for i, rep in enumerate(REPRESENTATIVES)}
COLUMN = tuple(INDEX[min(mask, IMAGE[mask])] for mask in range(EDGE_FULL + 1))
ORBIT_SIZE = tuple(1 if rep == IMAGE[rep] else 2 for rep in REPRESENTATIVES)
OBJECTIVE = tuple(size * CONNECTED[rep] for rep, size in zip(REPRESENTATIVES, ORBIT_SIZE))
ROOT = EDGE_BIT[(0, 1)] | EDGE_BIT[(0, 2)]


@cache
def moment_coefficients(event):
    return Counter(COLUMN[event | extra] for extra in submasks(EDGE_FULL ^ event))


class Rows:
    def __init__(self):
        self.rows = []

    def add(self, terms, rhs):
        rhs = Fraction(rhs)
        terms = [(event, Fraction(weight)) for event, weight in terms]
        divisor = lcm(rhs.denominator, *(weight.denominator for _, weight in terms))
        coefficients = Counter()
        for event, weight in terms:
            multiple = int(divisor * weight)
            for column, count in moment_coefficients(event).items():
                coefficients[column] += multiple * count
        self.rows.append((dict(coefficients), int(divisor * rhs), divisor))

    def approximate(self):
        data, columns, offsets, right_hand_side = [], [], [0], []
        for row, rhs, divisor in self.rows:
            for column, coefficient in row.items():
                if coefficient:
                    columns.append(column)
                    data.append(coefficient / divisor)
            offsets.append(len(data))
            right_hand_side.append(rhs / divisor)
        shape = (len(self.rows), len(ORBIT_SIZE))
        return csr_matrix((data, columns, offsets), shape=shape), right_hand_side


def cube_constraints():
    connected_sets = set()
    for mask in range(1, EDGE_FULL + 1):
        support = SUPPORT[mask]
        start = (support & -support).bit_length() - 1
        if mask.bit_count() >= 2 and component(start, mask, support) == support:
            connected_sets.add(mask)
    paths = tuple(mask for mask in sorted(connected_sets) if mask.bit_count() == 2)
    products = tuple(
        (a, b)
        for a in sorted(connected_sets)
        for b in submasks(AVAILABLE[SUPPORT[a]])
        if a < b and b in connected_sets and (a, b) <= tuple(sorted((IMAGE[a], IMAGE[b])))
    )
    equalities = tuple(
        (e, m)
        for e in EDGE_BIT.values()
        for m in submasks(AVAILABLE[SUPPORT[e]])
        if (e, m) <= (IMAGE[e], IMAGE[m])
    )
    require(len(EDGES) == 12 and len(paths) == 24 and ROOT in paths, "cube edge or path counts")
    require(sum(ORBIT_SIZE) == 4096, "orbits partition the cube configurations")
    require(all(CONNECTED[m] == CONNECTED[IMAGE[m]] for m in range(EDGE_FULL + 1)), "orbit connectivity")
    return paths, products, equalities


def floor_equalities(p, edge_equalities):
    rows = Rows()
    rows.add([(0, 1)], 1)
    for edge, disjoint in edge_equalities:
        rows.add([(edge | disjoint, 1), (disjoint, -p)], 0)
    return rows


def floor_inequalities(p, lo, hi, paths, products):
    rows = Rows()
    boxes = {path: (lo if path == ROOT else 2 * p - 1, hi) for path in paths}
    for path, (lower, upper) in boxes.items():
        rows.add([(path, -1)], -lower)
        rows.add([(path, 1)], upper)
        if path != ROOT:
            rows.add([(path, 1), (ROOT, -1)], 0)

    def bounds(mask):
        return boxes.get(mask, (max(Fraction(0), 1 - mask.bit_count() * (1 - p)), p))

    for a, b in products:
        la, ua = bounds(a)
        lb, ub = bounds(b)
        union = a | b
        for x, y, sign in ((la, lb, 1), (ua, ub, 1), (ua, lb, -1), (la, ub, -1)):
            rows.add([(a, sign * y), (b, sign * x), (union, -sign)], sign * x * y)
    return rows


def rational_bound(eq, ub, dual_eq, dual_ub):
    denominator = 10**12
    residual = [denominator * cost for cost in OBJECTIVE]
    rhs_total = 0
    for rows, dual, inequality in ((eq, dual_eq, False), (ub, dual_ub, True)):
        require(len(rows.rows) == len(dual), "dual dimensions")
        for (coefficients, rhs, divisor), proposal in zip(rows.rows, dual):
            multiplier = round(float(proposal) * denominator / divisor)
            if inequality:
                multiplier = min(0, multiplier)
            if multiplier:
                rhs_total += multiplier * rhs
                for column, coefficient in coefficients.items():
                    residual[column] -= multiplier * coefficient

    # Each variable is the probability of ONE state in its orbit. Dividing
    # by orbit size converts the residual to a coefficient on orbit mass.
    worst = min(value * (2 // size) for value, size in zip(residual, ORBIT_SIZE))
    return Fraction(2 * rhs_total + worst, 2 * denominator)


def check_floor(p, bound, constraints):
    paths, products, edge_equalities = constraints
    endpoints = [2 * p - 1, *(Fraction(k, 100) for k in range(31, 41)), p]
    intervals = list(zip(endpoints, endpoints[1:]))
    require(len(intervals) == 11 and intervals[0][0] == 2 * p - 1 and intervals[-1][1] == p
            and all(left < right for left, right in intervals)
            and all(a[1] == b[0] for a, b in zip(intervals, intervals[1:])),
            f"interval cover at p={p}")
    eq = floor_equalities(p, edge_equalities)
    a_eq, b_eq = eq.approximate()
    bounds = []
    for lo, hi in intervals:
        ub = floor_inequalities(p, lo, hi, paths, products)
        a_ub, b_ub = ub.approximate()
        proposal = linprog(OBJECTIVE, A_eq=a_eq, b_eq=b_eq, A_ub=a_ub, b_ub=b_ub, method="highs")
        require(proposal.success, f"multiplier search p={p} interval=[{lo},{hi}]: {proposal.message}")
        certificate = rational_bound(eq, ub, proposal.eqlin.marginals, proposal.ineqlin.marginals)
        require(certificate >= bound, f"p={p} interval=[{lo},{hi}] exact lower bound {certificate} < {bound}")
        bounds.append(certificate)
    return f"Floor p={p}: 11/11 exact interval bounds, minimum={min(bounds)} >= {bound}"


def check_floors():
    constraints = cube_constraints()
    _, products, edge_equalities = constraints
    print(f"Cube LP: {len(ORBIT_SIZE)} orbit columns, {len(edge_equalities)} independence rows, "
          f"{len(products)} disjoint product pairs", flush=True)
    claims = ((Fraction(583, 1000), Fraction(493, 10000)),
              (Fraction(5829, 10000), Fraction(4919, 100000)),
              (Fraction(1457, 2500), Fraction(2453, 50000)))
    with ProcessPoolExecutor(max_workers=len(claims)) as pool:
        jobs = [pool.submit(check_floor, p, bound, constraints) for p, bound in claims]
        for job in jobs:
            print(job.result(), flush=True)


@cache
def internal_routes(u, v, spare):
    return tuple(extra for extra in submasks(spare)
                 if component(u, EDGE_FULL, extra | (1 << u) | (1 << v)) & (1 << v))


def routable(pairs, spare):
    if not pairs:
        return True
    (u, v), *others = pairs
    return any(routable(others, spare ^ used) for used in internal_routes(u, v, spare))


def pairings(vertices):
    if not vertices:
        yield ()
        return
    first, *rest = vertices
    for i, second in enumerate(rest):
        for other_pairs in pairings(rest[:i] + rest[i + 1:]):
            yield ((first, second), *other_pairs)


def check_routing():
    for size in (4, 6, 8):
        count = 0
        for vertices in combinations(VERTICES, size):
            spare = FULL ^ vertex_mask(vertices)
            require(any(routable(pairs, spare) for pairs in pairings(vertices)), f"no pairing for {vertices}")
            count += 1
        print(f"Routing: {count}/{comb(8, size)} subsets of size {size} admit a disjoint-path pairing", flush=True)

    even = [u for u in VERTICES if EVEN & (1 << u)]
    odd = [u ^ 7 for u in even]
    for i, j, k in permutations(range(4), 3):
        spare = FULL ^ vertex_mask((even[i], even[j], odd[i], odd[k]))
        require(routable(((even[i], odd[k]), (even[j], odd[i])), spare)
                and routable(((even[i], odd[i]), (even[j], odd[k])), spare),
                f"antipodal comparison indices {(i, j, k)}")
    for i, j in combinations(range(4), 2):
        spare = FULL ^ vertex_mask((even[i], even[j], odd[i], odd[j]))
        require(routable(((even[i], odd[j]), (even[j], odd[i])), spare)
                and routable(((even[i], even[j]), (odd[i], odd[j])), spare),
                f"within-parity comparison indices {(i, j)}")
    count = 0
    for vertices in combinations(VERTICES, 4):
        mask = vertex_mask(vertices)
        if (mask & EVEN).bit_count() in (1, 3):
            for pairs in pairings(vertices):
                require(routable(pairs, FULL ^ mask), f"3+1 pairing {pairs}")
                count += 1
    print(f"Routing: both pairings in 24 antipodal and 6 within-parity comparisons, plus {count} 3+1 pairings", flush=True)


def character(negative, support):
    return (-1) ** ((negative & support).bit_count() % 2)


def gaussian_coefficient(support):
    degree = support.bit_count()
    if degree % 2:
        return 0
    return (-1) ** ((degree // 2 + (support & ODD).bit_count()) % 2)


def check_cutoff(weights):
    # C_d(r) = Re((1 + i sqrt(r))**d). Its first positive zero for d=8
    # is tan(pi/16)**2 since the argument of 1 + i sqrt(r) increases from 0.
    real_parts = {d: [(-1)**k * comb(d, 2 * k) for k in range(d // 2 + 1)]
                  for d in range(0, 9, 2)}
    cap = Fraction(1, 25)
    outer = real_parts[8]
    value_at_cap = sum((c * cap**k for k, c in enumerate(outer)), Fraction(0))
    derivative_upper = outer[1] + sum((k * c * cap**(k - 1)
                                       for k, c in enumerate(outer) if k > 1 and c > 0), Fraction(0))
    require(outer[0] > 0 and value_at_cap < 0 and derivative_upper < 0, "first cutoff root bracket")
    for d in (0, 2, 4, 6):
        lower = real_parts[d][0] + sum((c * cap**k for k, c in enumerate(real_parts[d]) if c < 0), Fraction(0))
        require(lower > 0, f"positivity of C_{d} on the cutoff bracket")

    for negative, polynomial in enumerate(weights):
        conjugate_count = (negative ^ ODD).bit_count()
        pairs = min(conjugate_count, 8 - conjugate_count)
        expected = [0] * 9
        for k, coefficient in enumerate(real_parts[8 - 2 * pairs]):
            for j in range(pairs + 1):
                expected[2 * (k + j)] += coefficient * comb(pairs, j)
        require(polynomial == expected, f"cutoff factorization for signing {negative}")
    print(f"Cutoff: all 256 mass polynomials nonnegative through the first root of C_8, "
          f"C_8(1/25)={value_at_cap}<0, C_8' <= {derivative_upper}<0 on [0,1/25]", flush=True)


def check_spins():
    weights = []
    cut_fibres = Counter()
    for negative in range(FULL + 1):
        closed = sum(EDGE_BIT[u, v] for u, v in EDGES if character(negative, (1 << u) | (1 << v)) < 0)
        cut_fibres[closed] += 1
        require(CONNECTED[EDGE_FULL ^ closed] == (negative in (0, FULL)), f"cut connectivity {negative}")
        # Polynomial in x = sqrt(r), with masses scaled by 256.
        polynomial = [0] * 9
        for support in range(FULL + 1):
            polynomial[support.bit_count()] += character(negative, support) * gaussian_coefficient(support)
        weights.append(polynomial)
    require(len(cut_fibres) == 128 and set(cut_fibres.values()) == {2}, "two signs per cut")
    for support in range(FULL + 1):
        recovered = [0] * 9
        for negative, polynomial in enumerate(weights):
            for degree, coefficient in enumerate(polynomial):
                recovered[degree] += character(negative, support) * coefficient
        expected = [0] * 9
        expected[support.bit_count()] = 256 * gaussian_coefficient(support)
        require(recovered == expected, f"Walsh moment at support {support}")

    boundary = tuple(edge_vertices(mask, boundary=True) for mask in range(EDGE_FULL + 1))
    for e in EDGE_BIT.values():
        require(boundary[e].bit_count() == 2 and gaussian_coefficient(boundary[e]) == 1,
                f"edge moment {e}")
    count = 0
    for a in range(EDGE_FULL + 1):
        for b in submasks(AVAILABLE[SUPPORT[a]]):
            require(boundary[a | b].bit_count() == boundary[a].bit_count() + boundary[b].bit_count()
                    and gaussian_coefficient(boundary[a | b])
                    == gaussian_coefficient(boundary[a]) * gaussian_coefficient(boundary[b]),
                    f"edge-moment factorization on disjoint masks {a} and {b}")
            count += 1
    require(weights[0] == weights[FULL] == [1, 0, 4, 0, 6, 0, 4, 0, 1], "constant-signing mass")
    signs = [comb(8, 2 * k) for k in range(5)]
    difference = [a - b for a, b in zip(signs, weights[0][::2])]
    require(difference == [0, 24, 64, 24, 0], "strict signs-law gap polynomial")
    print(f"Spins: 128 two-signing cuts, 256 exact Walsh moments, {count} edge-moment factorizations", flush=True)
    print("Spins: 128*(signs connectivity - constructed connectivity) = 24*r + 64*r^2 + 24*r^3", flush=True)
    check_cutoff(weights)


def check_corollary_arithmetic():
    p, bound = Fraction(1457, 2500), Fraction(2453, 50000)
    a = Fraction(16181, 10000)
    gap = bound - a * (1 - p)**4
    phi_gap = (2 * a - 1)**2 - 5
    require(gap > 0 and 2 * a - 1 > 0 and phi_gap > 0, "strict renormalization threshold")
    require(p < Fraction(5847, 10000), "comparison to stated prior bound")
    print(f"Corollary arithmetic: P - a*(1-p)^4 = {gap} > 0, (2*a-1)^2 - 5 = {phi_gap} > 0", flush=True)


if __name__ == "__main__":
    check_routing()
    check_spins()
    check_corollary_arithmetic()
    check_floors()
    print("ALL CHECKS PASSED", flush=True)
