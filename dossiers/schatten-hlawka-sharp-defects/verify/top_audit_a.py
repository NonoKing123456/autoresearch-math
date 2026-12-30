"""Cold audit of contact bounds and the two-column extremal profiles.

Run with python verify/top_audit_a.py. Only the standard library is needed.
The numerical checks use explicit families and do not estimate a supremum.
"""

from decimal import Decimal as D, localcontext
from itertools import combinations
from math import hypot
from random import Random


def cyclic_gap(p):
    q = p / (p - 1)
    S = D(3) ** (1 / q)
    t = D(2).ln() / p
    for _ in range(15):
        mass = 2 + t**q
        residual = mass ** (1 / q) - 2 + (S - 2) * t
        slope = (t**q / mass) ** (1 / p) + S - 2
        t -= residual / slope
    assert abs((2 + t**q) ** (1 / q) - 2 + (S - 2) * t) < D('1e-290')

    negative_entry = t ** (q - 1)
    single = (2 + negative_entry**p) ** (1 / p)
    pair = (2**p + 2 * (1 - negative_entry)**p) ** (1 / p)
    total = D(3) ** (1 / p) * (2 - negative_entry)
    loss = 3 * single - total
    pair_defects = 6 * single - 3 * pair
    reference = (1 + t) / (S * t)
    assert abs(loss / (6 * single - 6) - reference) < D('1e-286')
    gap = loss / pair_defects - reference
    # Concavity at 2**p bounds the unnormalized improvement of each pair.
    u = (1 - negative_entry) / 2
    bound = reference * 12 * u**p / (p * pair_defects)
    assert 0 < gap < D('1.00001') * bound
    return gap


# A Hermitian 2-by-2 matrix in the Pauli basis is (scalar, x, y, z).
# Keeping y permits genuinely complex inputs. Inner products here are real.
def add(*matrices):
    return tuple(map(sum, zip(*matrices)))


def scale(c, matrix):
    return tuple(c * x for x in matrix)


def trace_product(first, second):
    return 2 * sum(a * b for a, b in zip(first, second))


def eigenvalues(matrix):
    radius = hypot(*matrix[1:])
    return matrix[0] + radius, matrix[0] - radius


def spectral(matrix, function):
    hi, lo = eigenvalues(matrix)
    if hi == lo:
        return function(hi), 0., 0., 0.
    f_hi, f_lo = function(hi), function(lo)
    slope = (f_hi - f_lo) / (hi - lo)
    return (0.5 * (f_hi + f_lo), *(slope * x for x in matrix[1:]))


def compression_check():
    rng = Random(197309)
    count = 0
    for p in (12., 39.5, 96.):
        q = p / (p - 1)
        theta = 1 / (p - 1)
        # (U6.5) is a variational bound for arbitrary positive summands and t.
        for case in range(80):
            y = tuple(rng.uniform(-1, 1) for _ in range(4))
            if case % 4 == 0:
                # Exact rank one before normalization, with a known kernel.
                y = (1., 0., 1., 0.)
            elif case % 4 == 1:
                y = (0., 0., 0., 1.)
            ynorm = sum(abs(x)**p for x in eigenvalues(y)) ** (1 / p)
            y = scale(1 / ynorm, y)
            signs = (-1, 1)
            ypart = {s: spectral(y, lambda x: max(s * x, 0.)) for s in signs}
            support = {s: spectral(y, lambda x: float(s * x > 0)) for s in signs}
            missing = tuple(rng.uniform(-1, 1) for _ in range(4))
            m = {s: spectral(missing, lambda x: max(s * x, 0.)) for s in signs}
            t = 10 ** rng.uniform(-4, -0.5)
            a = {}
            for s in signs:
                z = tuple(rng.uniform(-1, 1) for _ in range(4))
                observed = spectral(z, lambda x: max(x, 0.))
                a[s] = add(observed, scale(t, m[-s]))
            n = sum(max(x, 0.)**q for part in a.values()
                    for x in eigenvalues(part)) ** (1 / q)
            if n == 0:
                continue
            loss = n - trace_product(y, add(a[1], scale(-1, a[-1])))
            lower = 0.
            for s in signs:
                rank = round(2 * support[s][0])
                if rank == 2:
                    comp = sum(max(x, 0.)**q for x in eigenvalues(m[s]))
                elif rank == 1:
                    comp = max(0., trace_product(support[s], m[s]))**q
                else:
                    comp = 0.
                lower += t * (t / n)**theta * comp / q
                lower += t * trace_product(ypart[s], m[s])
            assert loss >= lower - 5e-14 * max(1., n), (p, case, loss, lower)
            count += 1
    return count


def compression_tangency():
    # Y = M_+ = A_+ is a rank-one projection, A_- = tY.
    # Both terms on the right of (U6.5) contribute on the same line.
    p = D('53.5')
    q = p / (p - 1)
    for t in (D('1e-4'), D('1e-30'), D('1e-90')):
        n = (1 + t**q) ** (1 / q)
        loss = n - (1 - t)
        lower = t + t**q * n**(1-q) / q
        # The tangent remainder has quadratic coefficient (q-1)/(2q**2).
        residual = (loss - lower) / t**(2*q)
        target = (q - 1) / (2 * q**2)
        assert abs(residual / target - 1) < 3 * t**q


def weak_line_overlaps():
    """Test (U4.1) and (N.6) at the small eigenvalue of U+V."""
    def excess(x, y, q):
        return (x+y)**q - x**q - y**q

    count = 0
    for theta in map(D, ('0.5', '0.001', '1e-14')):
        q = 1 + theta
        for R in map(D, (2, 32, 2**30)):
            for z in map(D, ('0', '1e-52', '1e-9', '0.25', '1')):
                # U,V are unit projections with cosine 1-z. The weak
                # eigenvector has squared overlap z/2 with each range.
                for y in (z/2, z, 2*z, D(1)/R, D(3)):
                    penalty = (1-z)**2 / R**q
                    separate = z * min(1, y)**q
                    assert min(y, z)**q <= 128*(R*separate + penalty)
                    assert excess(y, z, q) <= (64*R*z*excess(y, 1, q)
                                               + 8*theta*penalty)
                    count += 1
    return count


def two_column_ratio(p, masses, k=1):
    """All seven norms from the Gram trace and determinant, with unequal weights."""
    r = 1 / p
    d = 1 - k * p.ln() * r
    a = 1 - (1 + d) * r
    b2 = (1 + d)**2 * r * (1 - r)
    c = d - (1 + d) * r

    def norm(weights):
        # Z is the weighted sum of the three cube roots of unity.
        w = sum(weights)
        real = weights[0] - (weights[1] + weights[2]) / 2
        imag_sq = 3 * ((weights[1] - weights[2]) / 2)**2
        z_sq = real**2 + imag_sq
        real_cube = real * (real**2 - 3 * imag_sq)
        trace = (a * w)**2 + (2 * b2 + c**2) * z_sq
        det_sq = ((a*c*w)**2 * z_sq + b2**2 * z_sq**2
                  + 2 * a*c*w * b2 * real_cube)
        largest = ((trace + (trace**2 - 4*det_sq).sqrt()) / 2).sqrt()
        relative = det_sq.sqrt() / largest**2
        return largest * (1 + relative**p) ** r

    def subset(indices):
        return norm([masses[j] if j in indices else D(0) for j in range(3)])

    single_sum = sum(subset((i,)) for i in range(3))
    pair_sum = sum(subset(ij) for ij in combinations(range(3), 2))
    loss = single_sum - norm(masses)
    defects = 2 * single_sum - pair_sum
    assert defects > 0 and loss > 0
    return r * p.ln() * loss / defects


def angular_gap(p, power):
    # Rank-one projections with squared sine p**(-power) on both sides.
    sine_sq = p ** (-power)
    cosine = (1 - sine_sq).sqrt()
    theta = 1 / (p - 1)
    q = 1 + theta
    pair_norm = ((1 + cosine)**q + (1 - cosine)**q) ** (1 / q)
    delta = 2 - pair_norm
    z = sine_sq / (2 * (1 + cosine))
    tangent = 2 * z * ((1 - z)**theta - z**theta)
    assert delta >= tangent > 0
    # On these pairs (3.7) is sharp for power one, and has slack for power > 1.
    scaled = 2 * delta / (theta * p.ln() * sine_sq)
    assert abs(scaled - power) < 3 / p.ln()
    return scaled


def gram_norm(aa, ab, bb, p):
    """Schatten norm from a real symmetric positive 2-by-2 Gram matrix."""
    high = (aa + bb + ((aa - bb)**2 + 4*ab**2).sqrt()) / 2
    low = (aa*bb - ab**2) / high
    assert 0 <= low <= high
    return high.sqrt() * (1 + (low/high)**(p/2))**(1/p)


def transverse_rows(p, sigma, mass, strong, weak):
    """Lift each output coordinate into its own input-specific extra row.

    Lift the first and second output basis vectors of each input isometrically
    with respective sines strong/p and weak/sqrt(p). The appended coordinates
    of different inputs are orthogonal. Cyclic symmetry gives equal pair norms.
    """
    s = sigma / (2*p)
    d = 1 - (p/mass).ln()/p
    a = 1 - (1+d)*s
    b = (1+d)*(s*(1-s)).sqrt()
    c = d - (1+d)*s
    single = gram_norm(a*a+b*b, b*(c-a), b*b+c*c, p)
    first, second = (strong/p)**2, weak**2/p
    assert first < 1 and second < 1

    # For each output row, the lift replaces a fraction of the Gram matrix
    # of its sum by the same fraction of the sum of its Gram matrices.
    pair = gram_norm(4*a*a+b*b - 2*first*a*a + second*b*b,
                     b*(2*a+c) - first*a*b - 2*second*b*c,
                     b*b+c*c + first*b*b + second*c*c, p)
    total = gram_norm(9*a*a - 6*first*a*a + 3*second*b*b, D(0),
                      3*first*b*b + 3*second*c*c, p)
    loss = 1 - total/(3*single)
    defects = 2 - pair/single
    assert loss > 0 and defects > 0
    return p*defects/(3*loss), p*loss, p*(d/single)**p


def check_transverse_costs():
    def psi(z):
        return z - 1 - z.ln()

    for exponent in ('1000000.5', '1e12', '1e24'):
        p = D(exponent)
        ell = p.ln()
        max_error = D(0)
        for sigma, mass in [('1', '1.5'), ('0.5', '0.75'), ('2', '1')]:
            sigma, mass = D(sigma), D(mass)
            base, _, _ = transverse_rows(p, sigma, mass, D(0), D(0))
            prediction = ell + 2 - D('1.5').ln() + psi(sigma) + psi(2*mass/(3*sigma))
            assert abs(base - prediction) < 25*ell**2/p
            for strong, weak in [(2, 0), (0, 1), (1, 2)]:
                strong, weak = D(strong), D(weak)
                value, scaled_loss, scaled_mass = transverse_rows(p, sigma, mass, strong, weak)
                # The leading pair vector is proportional to (1,b+o(b)).
                # Its Gram eigenvalue loses 2*strong^2/p^2 from the first
                # row and 4*sigma*weak^2/p^2 from the second. Taking the
                # square root at 4 and forming J gives the following cost.
                extra = strong**2/(6*sigma) + weak**2/3
                error = abs(value - base - extra)
                assert error < 30*ell**2/p, (p, sigma, strong, weak, error)
                assert abs(scaled_loss-sigma) < 15*ell/p
                assert abs(scaled_mass-mass) < 5*ell**2/p
                max_error = max(max_error, error)
        print(f'p={p}  maximum transverse cost error {max_error:.3E} (9 rectangular triples)')


def unequal_mass_quotient(p, sigma, masses, weights):
    """Evaluate the seven Schatten norms with a different weak mass per input."""
    sine_squared = sigma / (2*p)
    roots = [(D(1), D(0)), (-D(1)/2, D(3).sqrt()/2), (-D(1)/2, -D(3).sqrt()/2)]
    entries = []
    for mass, weight, (x, y) in zip(masses, weights, roots):
        d = (mass/p)**(1/p)
        amplitude = weight / (1 + mass/p)**(1/p)
        shift = (1+d)*sine_squared
        b = amplitude*(1+d)*(sine_squared*(1-sine_squared)).sqrt()
        c = amplitude*(d-shift)
        entries.append((amplitude*(1-shift), b*x, b*y, c*x, c*y))

    def norm(indices):
        a, bx, by, cx, cy = map(sum, zip(*(entries[i] for i in indices)))
        # The matrix has rows (a, -conj(b)) and (conj(b), c).
        trace = a*a + 2*(bx*bx+by*by) + cx*cx+cy*cy
        det_squared = (a*cx+bx*bx-by*by)**2 + (a*cy-2*bx*by)**2
        high = (trace + (trace**2-4*det_squared).sqrt())/2
        return high.sqrt()*(1 + (det_squared/high**2)**(p/2))**(1/p)

    singles = [norm((i,)) for i in range(3)]
    assert max(abs(n-w) for n, w in zip(singles, weights)) < D('1e-120')
    full_loss = sum(singles) - norm(range(3))
    pair_loss = 2*sum(singles) - sum(norm(ij) for ij in combinations(range(3), 2))
    assert full_loss > 0 and pair_loss > 0
    return p*pair_loss/(3*full_loss)


def check_bounded_excess():
    # At equal weights, sigma=1 and mean mass 3/2, both the limiting
    # scale derivative and simultaneous log-mass derivative vanish.
    # Independent log-mass derivatives still detect a noncritical triple.
    sigma = D(1)
    masses = list(map(D, ('0.5', '1.5', '2.5')))
    balanced = [D(1)/3]*3
    h = D('1e-8')
    for p in (D('1e12') + D('0.5'), D('1e48') + D('0.25')):
        measured = []
        for i in range(3):
            plus, minus = masses.copy(), masses.copy()
            plus[i] *= h.exp()
            minus[i] *= (-h).exp()
            slope = (unequal_mass_quotient(p, sigma, plus, balanced)
                     - unequal_mass_quotient(p, sigma, minus, balanced))/(2*h)
            expected = 2*masses[i]/(9*sigma) - D(1)/3
            assert abs(slope-expected) < 50*p.ln()**2/p + h*h
            measured.append(slope)
        print(f'p={p:g}  independent log-mass slopes: '
              + ', '.join(f'{s:.8f}' for s in measured))

    # At the equilateral shape L_0=9*sigma/sum(1/w_i), so that the
    # logarithmic coefficient P is sum(1/w_i)/9. Three unequal singular
    # masses and weight perturbations of order 1/sqrt(log p) test (9.1).
    weights_direction = list(map(D, ('0.2', '-0.15', '-0.05')))
    sigma = D('1.4')
    for p in (D('1e12') + D('0.5'), D('1e48') + D('0.25')):
        ell = p.ln()
        weights = [D(1)/3 + v/ell.sqrt() for v in weights_direction]
        measured = unequal_mass_quotient(p, sigma, masses, weights)
        inverse_sum = sum(1/w for w in weights)
        scaled_loss = 9*sigma/inverse_sum
        # Before taking w -> (1/3,1/3,1/3), the single terms in the pair
        # variances count each input twice. The squared longitudinal phase
        # difference is 12*sigma**2 in every pair.
        pair_terms = 2*sum(w*(m-3*sigma*m.ln()/2) for w, m in zip(weights, masses))
        pair_terms += 6*sigma**2*sum(w*v/(w+v) for w, v in combinations(weights, 2))
        prediction = ell*inverse_sum/9 + pair_terms/(3*scaled_loss)
        assert abs(measured-prediction) < 100*ell**2/p, (measured, prediction)
        limiting = (3*sum(v*v for v in weights_direction) + sigma
                    + 2*sum(masses)/(9*sigma) - sum(m.ln() for m in masses)/3)
        assert abs(measured-ell-limiting) < 1/ell.sqrt()
        print(f'p={p:g}  unequal-weight and mass profile error {abs(measured-prediction):.3E}')


def inverse_scale_coordinate(z):
    """Solve exp(u)-1-u=z^2/2 on the branch with sign(u)=sign(z)."""
    if not z:
        return D(1)
    target = z*z/2
    sign = D(1) if z > 0 else D(-1)
    low, high = D(0), target + abs(z) + 2
    for _ in range(250):
        middle = (low + high)/2
        u = sign * middle
        if u.exp() - 1 - u > target:
            high = middle
        else:
            low = middle
    return (sign * (low + high)/2).exp()


def check_scalar_chart_hessian():
    """Test (7.3)-(7.4) using seven matrix norms, including mixed curvatures."""
    weights = [D(1)/3]*3
    h = D('1e-5')
    expected_diagonal = [D(1)] + weights
    directions = ((0, 0, 0, 0), (-1, 2, -2, 1), (2, -1, 1, -2))
    for p in (D('1e12') + D('0.5'), D('1e22') + D('0.25')):
        radius_unit = p.ln().sqrt()/6
        max_row_error = D(0)
        with localcontext() as ctx:
            ctx.prec = 150
            for direction in directions:
                center = [radius_unit*k for k in direction]
                # Only three values per axis occur in all the stencils.
                levels = [{k: inverse_scale_coordinate(z + k*h) for k in (-1, 0, 1)}
                          for z in center]

                def value(steps):
                    x, *weak = [table[k] for table, k in zip(levels, steps)]
                    # Invert (5.6) and (8.5) on the equilateral frame.
                    sigma = 2*p*x/(2*p+x)
                    n = [3*x*t/(2*p) for t in weak]
                    assert all(0 < n_i < D('0.5') for n_i in n)
                    masses = [p*n_i/(1-n_i) for n_i in n]
                    return unequal_mass_quotient(p, sigma, masses, weights)

                steps = [0]*4
                base = value(steps)
                errors = [D(0)]*4
                for i in range(4):
                    steps[i] = 1
                    plus = value(steps)
                    steps[i] = -1
                    minus = value(steps)
                    steps[i] = 0
                    curvature = (plus - 2*base + minus)/h**2
                    errors[i] += abs(curvature - expected_diagonal[i])
                    for j in range(i):
                        mixed = D(0)
                        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
                            steps[i], steps[j] = a, b
                            mixed += a*b*value(steps)
                        steps[i] = steps[j] = 0
                        error = abs(mixed)/(4*h**2)
                        errors[i] += error
                        errors[j] += error
                max_row_error = max(max_row_error, *errors)

        # A finite-instance tolerance. The smallest predicted curvature is 1/3.
        assert max_row_error < D('1e-5'), (p, max_row_error)
        print(f'p={p:g}  maximum scalar Hessian row error {max_row_error:.3E}')


def check_weighted_phase_minimum():
    """Recover the phase cost in (10.5) from norms at three trial phases."""
    root_imag = D(3).sqrt() / 2
    roots = [(D(1), D(0)), (-D('0.5'), root_imag), (-D('0.5'), -root_imag)]

    def product(z, w):
        return z[0]*w[0] - z[1]*w[1], z[0]*w[1] + z[1]*w[0]

    def squared(z):
        return z[0]**2 + z[1]**2

    for w1 in map(D, ('0.01', '0.8', '0.999')):
        w2 = (1-w1)/2
        weights = (w1, w2, w2)
        reciprocal_sum = sum(1/w for w in weights)
        # Equilateral contact triangle at fixed unequal weights, t=1.
        # In the sum-of-squared-sides 18 convention L0=9/sum(1/w),
        # P=1/L0, Q_min=1, and all optimal b_i are 3/2.
        P = reciprocal_sum/9
        phase_min = D(3).sqrt()*(3/(w2*reciprocal_sum) - 1)
        # Phase differences for (0, phase, -phase) have slopes 2, -1, -1.
        pair_cost = 4*(w2/2) + 2*w1*w2/(w1+w2)
        expected_curvature = P**2 * pair_cost/3
        for p in (D('1e14') + D('0.5'), D('1e30') + D('0.25')):
            h2 = P/p
            s = h2/(2+h2)
            weak_mass = D('1.5')*h2
            d = (weak_mass/(1-weak_mass))**(1/p)
            single = (1+d**p)**(1/p)
            A = 1-(1+d)*s
            B2 = (1+d)**2*s*(1-s)
            C = d-(1+d)*s

            def observed(phase):
                # The Cayley factor has exact modulus one and agrees with
                # exp(i*h²*phase) through quadratic order in h²*phase.
                u = h2*phase/2
                c, v = (1-u*u)/(1+u*u), 2*u/(1+u*u)
                coeff = [(w1, D(0)), (w2*c, w2*v), (w2*c, -w2*v)]

                def norm(indices):
                    def fourier(k):
                        terms = [product(coeff[i], roots[(k*i) % 3]) for i in indices]
                        return tuple(map(sum, zip(*terms)))

                    z0, zp, zm = (fourier(k) for k in (0, 1, -1))
                    trace = A*A*squared(z0) + C*C*squared(zp) + 2*B2*squared(zm)
                    det = tuple(A*C*a + B2*b for a, b in
                                zip(product(z0, zp), product(zm, zm)))
                    det2 = squared(det)
                    top = (trace + (trace*trace - 4*det2).sqrt())/2
                    return top.sqrt()*(1 + (det2/top**2)**(p/2))**(1/p)

                singles = sum(norm((i,)) for i in range(3))
                assert abs(singles-single) < D('1e-200')
                loss = singles - norm(range(3))
                deficit = 2*singles - sum(norm(pair) for pair in combinations(range(3), 2))
                assert loss > 0 and deficit > 0
                return p*deficit/(3*loss)

            left, center, right = (observed(D(k)) for k in (-1, 0, 1))
            curvature = left - 2*center + right
            assert curvature > 0
            fitted_phase = (left-right)/(2*curvature)
            measured = observed(fitted_phase)
            target = P*(p.ln() + 2 - (D('1.5')*P).ln())
            error = max(abs(fitted_phase-phase_min), abs(curvature/expected_curvature-1),
                        abs((measured-target)/P))
            print(f'w1={w1} p={p:g}  fitted phase={fitted_phase:.8f}  '
                  f'maximum phase, curvature and scaled value error {error:.3E}')
            assert error < 2000*p.ln()**2/p, (w1, p, error)


def central_derivatives(function, point, step):
    """Centered derivatives in independent real coordinates at a single point."""
    center = function(point)
    count = len(point)
    gradient = [D(0)] * count
    hessian = [[D(0)] * count for _ in range(count)]

    def displaced(*changes):
        trial = list(point)
        for index, direction in changes:
            trial[index] += direction * step
        return function(trial)

    for i in range(count):
        plus, minus = displaced((i, 1)), displaced((i, -1))
        gradient[i] = (plus - minus) / (2 * step)
        hessian[i][i] = (plus - 2*center + minus) / step**2
        for j in range(i):
            mixed = sum(a*b*displaced((i, a), (j, b))
                        for a, b in ((1, 1), (-1, -1), (1, -1), (-1, 1)))
            hessian[i][j] = hessian[j][i] = mixed / (4 * step**2)
    return gradient, hessian


def positive_solve(matrix, rhs):
    """Eliminate successive positive pivots and solve the symmetric system."""
    rows = [list(row) + [entry] for row, entry in zip(matrix, rhs)]
    count = len(rows)
    for k in range(count):
        assert rows[k][k] > 0, ("nonpositive curvature pivot", k, rows[k][k])
        for i in range(k+1, count):
            factor = rows[i][k] / rows[k][k]
            for j in range(k+1, count+1):
                rows[i][j] -= factor * rows[k][j]
    answer = [D(0)] * count
    for i in reversed(range(count)):
        upper = sum(rows[i][j]*answer[j] for j in range(i+1, count))
        answer[i] = (rows[i][-1]-upper)/rows[i][i]
    return answer


def check_weight_value_curvature():
    """Differentiate the locally minimized values at equal prescribed norms."""
    zero, one = D(0), D(1)
    third = one / 3
    step = D("1e-62")
    for p in (D("1e9") + D("0.5"), D("1e18") + D("0.25")):
        def model(parameters):
            sigma, mass = parameters
            s = sigma/(2*p)
            d = (mass/p)**(1/p)
            shift = (1+d)*s
            a, b, c = 1-shift, (1+d)*(s*(1-s)).sqrt(), d-shift
            return s, d, a, b, c

        def scalar_value(parameters):
            _, _, a, b, c = model(parameters)
            disc = ((2*a-c)**2+4*b*b).sqrt()
            hi, lo = (2*a+c+disc)/2, (2*a+c-disc)/2
            pair = hi*(1+(abs(lo)/hi)**p)**(1/p)
            single = (1+parameters[1]/p)**(1/p)
            return p*(2*single-pair)/(3*(single-a))

        stationary = [one, D("1.5")]
        for _ in range(5):
            gradient, hessian = central_derivatives(scalar_value, stationary, step)
            direction = positive_solve(hessian, gradient)
            stationary = [u-v for u, v in zip(stationary, direction)]

        s, d, a, b, c = model(stationary)
        # Multiply all three inputs on the right by diag(1,-1), then
        # conjugate by the real rotation that diagonalizes the first one.
        # Each entry of the second symmetric matrix is stored as a real pair.
        cs = (s*(1-s)).sqrt()
        root_imag = D(3).sqrt()/2
        def entry(diagonal, offdiag, bottom):
            # diagonal + offdiag * conjugate(omega) + bottom * omega
            return (diagonal-(offdiag+bottom)/2, root_imag*(bottom-offdiag))

        raw = (*entry((1-s)*a, 2*cs*b, -s*c),
               *entry(-cs*a, (1-2*s)*b, -cs*c),
               *entry(s*a, -2*cs*b, -(1-s)*c))
        assert raw[0] > 0
        base = [zero, d] + [v/raw[0] for v in raw[1:]]

        def norm(matrix):
            ar, ai, br, bi, cr, ci = matrix
            trace = ar*ar + ai*ai + 2*(br*br+bi*bi) + cr*cr + ci*ci
            det_re = ar*cr-ai*ci-br*br+bi*bi
            det_im = ar*ci+ai*cr-2*br*bi
            det_sq = det_re**2+det_im**2
            top = (trace + (trace**2-4*det_sq).sqrt())/2
            return top.sqrt()*(1+(det_sq/top**2)**(p/2))**(1/p)

        def matrix_value(point):
            z, d1, *free_entries = point
            first = (one, zero, zero, zero, -d1, zero)
            second = (one, *free_entries)
            first = scale((third+2*z)/norm(first), first)
            second = scale((third-z)/norm(second), second)
            other_pair = tuple(2*v if i % 2 == 0 else zero
                               for i, v in enumerate(second))
            loss = 1-norm(add(first, other_pair))
            pair_loss = 2-2*norm(add(first, second))-norm(other_pair)
            assert loss > 0 and pair_loss > 0
            return p*pair_loss/(3*loss)

        def shape_value(point):
            z, leg = point
            w, v = third+2*z, third-z
            weight_sum, dual_sum = w*leg+2*v, leg/w+2/v
            reciprocal_sum, area = 1/w+2/v, leg*(4-leg)
            correction = ((reciprocal_sum*weight_sum/(2*area)).ln()
                          + w*leg*leg.ln()/weight_sum)
            return weight_sum*dual_sum*(p.ln()+2-correction)/(3*area)

        def minimized_curvature(function, point):
            gradient, hessian = central_derivatives(function, point, step)
            assert max(map(abs, gradient)) < D("1e-35")
            coupling = hessian[0][1:]
            response = positive_solve([row[1:] for row in hessian[1:]], coupling)
            # The tangent (2,-1,-1) has squared length six.
            return (hessian[0][0]-sum(x*y for x, y in zip(coupling, response)))/6

        # At equal weights transposition and conjugation combined with the
        # swap 2 <-> 3 fix this weight tangent. Averaging a first variation
        # preserves its weights and cannot increase the PSD second variation.
        # The fixed triples have first entry real symmetric and third entry
        # conjugate to the second. Real rotation diagonalizes the first entry.
        assert abs(matrix_value(base)-scalar_value(stationary)) < D("1e-120")
        matrix_curve = minimized_curvature(matrix_value, base)
        shape_curve = minimized_curvature(shape_value, [zero, one])
        gap = abs(matrix_curve-shape_curve)
        assert matrix_curve > 0 and gap < p**(-one/3), (matrix_curve, shape_curve, gap)
        print(f'p={p:g}  optimized weight curvatures {matrix_curve:.9f} and '
              f'{shape_curve:.9f}, absolute difference {gap:.3E}')


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    with localcontext() as ctx:
        ctx.prec = 310
        compression_tangency()
        print(f'{weak_line_overlaps()} weak-line checks of (U4.1) and (N.6) passed')
        for exponent in ('12', '23.5', '64', '127.5'):
            gap = cyclic_gap(D(exponent))
            print(f'p={exponent}  measured cyclic ratio minus P* = {gap:.6E}')
        for exponent in (8, 24, 48):
            p = D(10)**exponent
            equal = [D(1)] * 3
            balanced = two_column_ratio(p, equal)
            perturbed = two_column_ratio(p, list(map(D, (2, 3, 5))))
            narrower = two_column_ratio(p, equal, k=2)
            # Numerical tolerances on these families, not universal constants.
            assert abs(3 * balanced - 1) < 4 / p.ln()
            assert abs(6 * narrower - 1) < 3 / p.ln()
            assert 0 < perturbed < balanced
            print(f'p=1e{exponent}  scaled ratios, equal / unequal / k=2: '
                  f'{balanced:.9f} / {perturbed:.9f} / {narrower:.9f}')
            costs = [angular_gap(p, power) for power in (1, 2, 4)]
            print('  angular costs at squared sines p^-1, p^-2, p^-4: '
                  + ', '.join(f'{cost:.7f}' for cost in costs))
        check_transverse_costs()
        check_bounded_excess()
        check_scalar_chart_hessian()
        check_weighted_phase_minimum()
        check_weight_value_curvature()
    print(f'{compression_check()} signed-compression checks passed')


if __name__ == '__main__':
    main()
