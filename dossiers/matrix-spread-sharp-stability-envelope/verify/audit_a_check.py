"""Cold audit. Run with ordinary Python 3, without third-party packages."""

from decimal import Decimal as D, localcontext
from fractions import Fraction
from itertools import combinations, permutations, product
from math import comb, lcm
from random import Random


def determinant(matrix):
    """Fraction-free elimination with row pivoting, including singular inputs."""
    a = [row[:] for row in matrix]
    sign = previous = 1
    for k in range(len(a) - 1):
        pivot = next((i for i in range(k, len(a)) if a[i][k]), None)
        if pivot is None:
            return 0
        if pivot != k:
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        for i in range(k + 1, len(a)):
            for j in range(k + 1, len(a)):
                num = a[k][k] * a[i][j] - a[i][k] * a[k][j]
                a[i][j], rem = divmod(num, previous)
                assert rem == 0
        previous = a[k][k]
    return sign * a[-1][-1]


def independent_gap_product(graph, w):
    # On skew tensors, (M tensor I - I tensor M)^2 has one eigenvalue
    # (lambda_i-lambda_j)^2 per pair. Zero weights follow by continuity.
    n = len(w)
    m = [[edge*w[j] for j, edge in enumerate(row)] for row in graph]
    m2 = [[sum(m[i][h]*m[h][j] for h in range(n)) for j in range(n)]
          for i in range(n)]

    def tensor_entry(i, j, a, b):
        return m2[i][a]*(j == b) + (i == a)*m2[j][b] - 2*m[i][a]*m[j][b]

    pairs = list(combinations(range(n), 2))
    scale = 4*sum(w)**2
    matrix = [[scale*((i, j) == (a, b)) -
               3*(tensor_entry(i, j, a, b) - tensor_entry(i, j, b, a))
               for a, b in pairs] for i, j in pairs]
    return determinant(matrix)


def check_certificate():
    # Only the polynomial under test is imported. Build the reference graphs
    # from their edges and compute expected values without any trace recurrence.
    from check_global import G1, G2, gap_polynomial

    rng = Random(2601)
    cases = 0
    for supplied, loops, edges in [
        (G1, (0, 1), ((0, 1), (0, 2), (0, 4), (1, 2), (1, 3), (2, 4), (3, 4))),
        (G2, (0, 1, 2), ((0, 1), (0, 2), (0, 4), (1, 2), (1, 3), (1, 4),
                         (2, 3), (3, 4))),
    ]:
        graph = [[int((i == j and i in loops) or tuple(sorted((i, j))) in edges)
                  for j in range(5)] for i in range(5)]
        poly = gap_polynomial(supplied)
        samples = [[rng.randrange(1, 10) if mask >> i & 1 else 0 for i in range(5)]
                   for mask in range(1, 32)]
        for i in loops:
            for j in set(range(5)).difference(loops):
                if graph[i][j]:
                    for bump in (-1, 0, 1):
                        w = [0]*5
                        w[i], w[j] = 2*10**5+bump, 10**5
                        samples.append(w)
        for w in samples:
            powers = [[weight**k for k in range(21)] for weight in w]
            actual = 0
            for key, coefficient in poly.items():
                value = coefficient
                for i in range(5):
                    value *= powers[i][(key >> (5*i)) & 31]
                actual += value
            expected = independent_gap_product(graph, w)
            support = [i for i in range(5) if w[i]]
            split = (3*sum(w[i] for i in support if i not in loops) == sum(w)
                     and all(graph[i][j] == (i in loops or j in loops)
                             for i in support for j in support))
            assert expected == actual and expected >= 0 and (expected == 0) == split, w
            cases += 1
    print(f"Exact squared-gap determinant agrees on {cases} weighted supports.")


PATTERN = ((1, 1, 0), (1, 0, 1), (0, 1, 0))


def check_zero_mode():
    # Split matrix with n=3. A zero-eigenvalue vector can vary within X.
    labels = (0, 0, 1)
    vector = (1, -1, 0)
    product = [sum(PATTERN[row][col]*v for col, v in zip(labels, vector))
               for row in labels]
    assert product == [0, 0, 0] and vector[0] != vector[1]
    print("Nonconstant within-block zero mode confirmed for n=3.")


def direct_spread(pattern, masses):
    # Bracket the extreme roots near the split point. Evaluate det(tI-PW)
    # by its six permutations, independently of the stated polynomial/jet.
    weighted = [[pattern[i][j]*masses[j] for j in range(3)] for i in range(3)]

    def char(t):
        (a, b, c), (d, e, f), (g, h, i) = weighted
        return ((t-a)*(t-e)*(t-i) - b*f*g - c*d*h -
                c*(t-e)*g - b*d*(t-i) - (t-a)*f*h)

    def root(lo, hi):
        assert char(lo) < 0 < char(hi)
        for _ in range(195):
            mid = (lo+hi)/2
            if char(mid) < 0:
                lo = mid
            else:
                hi = mid
        return (lo+hi)/2

    return root(D('0.5'), D('1.1')) - root(D('-1'), D('-0.1'))


def selection_cost(masses, selected):
    return sum((selected[i]*selected[j] if PATTERN[i][j] else
                masses[i]*masses[j] - selected[i]*selected[j])
               for i in range(3) for j in range(3))


def vertex_distance(masses, k):
    # For fixed Y count the cost decreases as Z replaces X. On the other
    # polygon edges (fixed X or Z count) the cost is concave in the Y count.
    # Thus some optimum fills the parts in one of the six possible orders.
    costs = []
    for order in permutations(range(3)):
        selected = [0]*3
        remaining = k
        for i in order:
            selected[i] = min(remaining, masses[i])
            remaining -= selected[i]
        costs.append(selection_cost(masses, selected))
    return min(costs)


def check_distances():
    cases = 0
    for k in (1, 4, 8, 12):
        for y in range(3*k+1):
            for z in range(3*k-y+1):
                x = 3*k-y-z
                masses = (x, y, z)
                d = min(selection_cost(masses, (k-q-t, q, t))
                        for q in range(min(y, k)+1)
                        for t in range(max(0, k-q-x), min(z, k-q)+1))
                assert d == vertex_distance(masses, k)
                if y >= k or (4*y >= 3*k and 4*z <= k):
                    a = abs(y-k)
                    quadratic = (a*a-2*a*z-z*z if y >= k else
                                 -3*a*a+2*a*z-z*z+2*max(a-z, 0)**2)
                    assert d == 2*k*(a+2*z)+quadratic, (masses, d)
                cases += 1
    print(f"Discrete distance oracle agrees on {cases} triples, including empty parts.")


def check_local_spectra():
    with localcontext() as ctx:
        ctx.prec = 70
        k = D(1)/3
        maximum = 2/D(3).sqrt()
        t = D('1e-10')
        # Move t mass from X to one exceptional type with arbitrary row and loop.
        first_variations = 0
        for u in (D(0), k, D(1)):
            for v in (D(0), 2*k, D(1)):
                for loop in (D(0), k, D(1)):
                    pattern = ((1, 1, u), (1, 0, v), (u, v, loop))
                    slope = (direct_spread(pattern, (1-k-t, k, t))-maximum)/t
                    assert abs(slope-maximum*(u*u-u*v+v*v-1)) < 100*t
                    first_variations += 1

        # Use the same distance on both branches. Compute it from comparison
        # sets, and the spread from the matrix entries, independently.
        r = D('1e-10')
        deficits = []
        for sign, cubic in [(1, -2448), (-1, 612)]:
            def masses(scale):
                y, z = k+sign*5*scale, 3*scale
                return (1-y-z, y, z)

            lo, hi = D(0), r
            assert vertex_distance(masses(lo), k) < r < vertex_distance(masses(hi), k)
            for _ in range(180):
                mid = (lo+hi)/2
                if vertex_distance(masses(mid), k) < r:
                    lo = mid
                else:
                    hi = mid
            deficit = maximum-direct_spread(PATTERN, masses((lo+hi)/2))
            observed = (deficit/r**2 - 135*D(3).sqrt()/176)/r
            expected = D(3).sqrt()*cubic/(4*(22*k)**3)
            assert abs(observed-expected) < D('1e-7'), (sign, observed, expected)
            deficits.append(deficit)
        assert deficits[0] < deficits[1]
        print(f"{first_variations} exceptional-row slopes and both cubic branch coefficients agree.")


def positive_inertia(matrix):
    """Exact symmetric elimination. Each Schur complement is scaled positively."""
    count = 0
    while matrix:
        indices = range(len(matrix))
        pivot = next((i for i in indices if matrix[i][i]), None)
        if pivot is not None:
            p = matrix[pivot][pivot]
            count += int(p > 0)
            sign = 1 if p > 0 else -1
            rest = [i for i in indices if i != pivot]
            matrix = [[abs(p)*matrix[i][j] - sign*matrix[i][pivot]*matrix[pivot][j]
                       for j in rest] for i in rest]
            continue
        edge = next(((i, j) for i, j in combinations(indices, 2) if matrix[i][j]), None)
        if edge is None:
            break
        a, b = edge
        p = matrix[a][b]
        sign = 1 if p > 0 else -1
        count += 1
        rest = [i for i in indices if i not in edge]
        matrix = [[abs(p)*matrix[i][j] - sign*(
            matrix[i][a]*matrix[b][j] + matrix[i][b]*matrix[a][j])
                   for j in rest] for i in rest]
    return count


def induced_patterns():
    # Generate all labelled principal restrictions by their upper triangles.
    graphs = [
        ("11101", "11110", "11001", "01001", "10110"),
        ("11101", "11111", "11110", "01101", "11010"),
    ]
    patterns = set()
    for graph in graphs:
        for size in range(1, 6):
            for order in permutations(range(5), size):
                patterns.add(tuple(graph[i][j] == "1" for k, i in enumerate(order)
                                   for j in order[k:]))
    return patterns


def check_threshold_reduction():
    allowed = induced_patterns()
    tested = excluded = 0
    for size in range(1, 8):
        for include_zero in (False, True):
            for word in product(range(4), repeat=size-int(include_zero)):
                # Assign successively larger |log_2 |h||. The four choices
                # at each rank vary the sign and whether the magnitude exceeds 1.
                ratios = [(0, 1)] if include_zero else []
                for rank, kind in enumerate(word, start=1):
                    sign = (-1)**(kind % 2)
                    ratios.append((sign*2**rank, 1) if kind < 2 else (sign, 2**rank))
                # Clear denominators by a diagonal congruence, preserving inertia.
                score = [[max(0, b*d - a*c) for c, d in ratios] for a, b in ratios]
                rows = [tuple(j for j, value in enumerate(row) if value) for row in score]
                if len(set(rows)) < size:
                    continue
                reached = {0}
                pending = [0]
                while pending:
                    for j in rows[pending.pop()]:
                        if j not in reached:
                            reached.add(j)
                            pending.append(j)
                if len(reached) < size:
                    continue
                key = tuple(score[i][j] > 0 for i in range(size) for j in range(i, size))
                inertia = positive_inertia(score)
                if key not in allowed:
                    assert inertia > 2, (ratios, key, inertia)
                    excluded += 1
                tested += 1
    assert excluded > 0
    print(f"Threshold reduction checked on {tested} connected profiles with distinct rows. "
          f"All {excluded} outside the two patterns have at least three positive eigenvalues.")


def check_ternary_cube():
    # If t^3 + a*t^2 + b*t + c has real roots, the squared gaps have
    # polynomial q(w) = w*(w - (a^2-3b))^2 - discriminant.
    # A positive Taylor expansion of q above a cutoff bounds every gap.
    tested = splits = 0
    for aa, ab, ac, bb, bc, cc in product(range(3), repeat=6):
        matrix = ((aa, ab, ac), (ab, bb, bc), (ac, bc, cc))
        cost = min(sum(abs(matrix[i][j] - 2*int((i, j) != (k, k)))
                       for i in range(3) for j in range(3)) for k in range(3))
        a = -(aa+bb+cc)
        b = aa*bb + bb*cc + aa*cc - ab**2 - ac**2 - bc**2
        c = -(aa*bb*cc + 2*ab*bc*ac - aa*bc**2 - bb*ac**2 - cc*ab**2)
        disc = a*a*b*b - 4*b**3 - 4*a**3*c - 27*c*c + 18*a*b*c
        h = a*a - 3*b
        if cost:
            # S = max gap / 6, d = cost / 18 and 15/13 < 2/sqrt(3).
            # Certify the stronger finite-grid margin Delta > d/20.
            cutoff = (6*(Fraction(15, 13) - Fraction(cost, 360)))**2
            assert cutoff*(cutoff-h)**2 > disc, matrix
        else:
            cutoff = 48
            assert cutoff*(cutoff-h)**2 == disc, matrix
            splits += 1
        assert (cutoff-h)*(3*cutoff-h) > 0 and 3*cutoff-2*h > 0, matrix
        tested += 1
    assert splits == 3
    print(f"All {tested} ternary matrices in dimension three passed the exact spread "
          f"and distance check, including the {splits} labelled equality cases.")


def gap_invariants(u, v, t):
    """Form the squared-gap polynomial from principal minors of the quotient."""
    y = Fraction(1, 3) + u*t
    z = v*t
    masses = (1-y-z, y, z)
    m = [[edge*w for edge, w in zip(row, masses)] for row in PATTERN]
    a = -sum(m[i][i] for i in range(3))
    b = sum(m[i][i]*m[j][j]-m[i][j]*m[j][i] for i, j in combinations(range(3), 2))
    # The coefficient of degree zero is minus the three-by-three determinant.
    c = sum(m[0][i]*m[1][(i+2)%3]*m[2][(i+1)%3]
            - m[0][i]*m[1][(i+1)%3]*m[2][(i+2)%3] for i in range(3))
    return a*a-3*b, a*a*b*b-4*b**3-4*a**3*c-27*c*c+18*a*b*c


def squared_spread_series(u, v):
    # For cubic eigenvalues, the three squared gaps solve
    # q(w) = w*(w-h)^2 - discriminant = 0. The largest is simple at t=0.
    w0 = Fraction(4, 3)
    h0, disc0 = gap_invariants(u, v, 0)
    assert w0*(w0-h0)**2 == disc0
    derivative = (w0-h0)*(3*w0-h0)
    assert derivative > 0
    series = [w0]
    samples = [gap_invariants(u, v, i) for i in range(1, 11)]
    for degree in (1, 2, 3):
        # The lower residual coefficients already vanish. Divide by t^degree,
        # then extrapolate its constant term using a vanishing tenth difference.
        # Before the last update the trial w has degree two and q(w) degree <= 6.
        residual = 0
        for i, (h, disc) in enumerate(samples, 1):
            trial = sum(c*i**j for j, c in enumerate(series))
            residual += (-1)**(i+1)*comb(10, i)*(trial*(trial-h)**2-disc)/i**degree
        series.append(-residual/derivative)
    return series


def distance_quadratic_on_ray(u, v):
    # Hold the integer changes in the three block sizes fixed while doubling n.
    # Count ordered disagreements for every feasible choice of the three counts.
    units = lcm(u.denominator, v.denominator)
    coefficients = []
    for n in (300*units, 600*units):
        k = n//3
        y, z = k+int(units*u), int(units*v)
        x = n-y-z
        zero_total = y*y + z*z + 2*x*z
        best_inside = max(
            q*q + s*s + 2*s*(k-q-s)
            for s in range(z+1)
            for q in range(max(0, k-s-x), min(k-s, y)+1)
        )
        cost = zero_total + k*k - 2*best_inside
        # The ray has unit linear distance. Extract the quadratic correction.
        coefficients.append(Fraction(cost-n*units, units**2))
    assert coefficients[0] == coefficients[1], (u, v, coefficients)
    return coefficients[0]


def check_constrained_gap_series():
    # Compute in the original distance coordinate. This route uses neither
    # the middle-eigenvalue expansion nor a floating-point root approximation.
    def coefficients(sign, v):
        u = sign*(Fraction(3, 2)-2*v)
        _, linear, quadratic, cubic = squared_spread_series(u, v)
        assert linear == 0
        correction = distance_quadratic_on_ray(u, v)
        # Since the linear term is zero, taking the square root just scales
        # both jets through order three. Return deficit coefficients / sqrt(3).
        return -quadratic/4, -(cubic-2*correction*quadratic)/4

    # Recover the leading quadratic in v from three values, then check it on
    # both branches, their endpoints, and the distance kink at v = 1/2.
    c, mid, end = [coefficients(1, Fraction(i, 4))[0] for i in range(3)]
    a = 8*(end-2*mid+c)
    b = 4*(mid-c)-a/4
    assert a > 0
    optimum = -b/(2*a)
    assert 0 < optimum < Fraction(3, 4)
    for v in [Fraction(i, 8) for i in range(7)] + [optimum]:
        for sign in (-1, 1):
            assert coefficients(sign, v)[0] == a*v*v+b*v+c
    plus, minus = [coefficients(sign, optimum) for sign in (1, -1)]
    ell = Fraction(22, 3)
    assert optimum == Fraction(9, 22)
    assert plus[0] == minus[0] == Fraction(135, 176)
    assert 4*ell**3*plus[1] == -2448 and 4*ell**3*minus[1] == 612
    print("Exact squared-gap expansion and integer distance optimization recover "
          "the minimizing direction, sharp coefficient, and signed cubic difference.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O so all audit assertions are active.")
    check_constrained_gap_series()
    check_threshold_reduction()
    check_ternary_cube()
    check_zero_mode()
    check_certificate()
    check_distances()
    check_local_spectra()
