"""Independent checks for the geodesic corner audit. Python standard library only."""

from fractions import Fraction as F
from math import ceil, comb, cos, exp, factorial, fsum, gamma, isclose, lgamma, log, pi, sin


def bernoulli(n, x):
    numbers = [1, -F(1, 2), F(1, 6), 0, -F(1, 30), 0, F(1, 42)]
    return sum(comb(n, k) * numbers[k] * x**(n-k) for k in range(n+1))


def lune(q):
    """Regular values of the shifted spectral zeta function, by residue classes."""
    a, b = q.numerator, q.denominator
    result = F(0)
    for r in range(1, b+1):
        for s in range(a):
            # omega = a*(l+j+x), with l,j >= 0. Group by l+j.
            x = F(r, b) + F(2*s+1, 2*a)
            for k, factor in [(0, F(1, 32)), (2, -F(1, 4)), (4, F(1, 2))]:
                # Hurwitz zeta at -m equals -B_(m+1)(x)/(m+1).
                zeta = -bernoulli(k+2, x)/(k+2) - (1-x)*bernoulli(k+1, x)/(k+1)
                result += factor * a**k * zeta
    # The omitted area pole cancels in lune(q) - lune(1)/q.
    return result


def test_spherical_lunes():
    hemi = lune(F(1))
    for q in map(F, ['1/2', '8/15', '2/3', '5/6', '1', '8/7', '2', '7/2', '9']):
        corner_pair = lune(q) - hemi/q
        expected = sum((q**(2*j-1)-1/q)/d
                       for j, d in [(1, 360), (2, 1440), (3, 5040)])
        assert corner_pair == 2*expected, (q, corner_pair, expected)


def test_radial_images():
    # In a pi/k wedge the k reflected Gaussian integrals, summed over angle,
    # cover a whole period. Their radial moment has only half-integer
    # powers of the damping. Each nonidentity rotation has a finite limit.
    for k in range(2, 34):
        moment = fsum(sin(pi*j/k)**-6 for j in range(1, k))/(4*k)
        q = F(k)
        prediction = 16*sum((q**(2*j-1)-1/q)/d
                            for j, d in [(1, 360), (2, 2880), (3, 30240)])
        assert isclose(moment, prediction, rel_tol=2e-14), (k, moment, prediction)


def constant_term(numerator, pole, exponent):
    """Constant of P(z) / (z**pole * (1+z)**exponent), coefficients low first."""
    def coefficient(i):
        if exponent == 0:
            return int(i == 0)
        return (-1)**i * comb(exponent+i-1, i)

    return sum(value * coefficient(pole-j) for j, value in enumerate(numerator)
               if j <= pole)


def test_quadrant_anisotropy():
    """Direct heat variation at the exceptional right angle, with no angular limit.

    Use g = dx^2 + (1+lambda*m)^2 dy^2 for m=x^3*y, understood as a
    local jet. Both axes stay geodesic. K'=-m_xx=-6xy, hence H0'(b,b)=-6.
    In flat measure L'=2*d_y(m*d_y) + 3xy. The geodesic-radius Gaussian
    w=exp(-z*r^2) has w'=-(2z/5)*x^3*y^3*w by first variation of length.

    At time one, let A=E_v w E_(1-v). For a diagonal image with signs X,Y,
    the Gaussian bridge gives 4*pi*A = X*Y/L * exp(-(b_x*x^2+b_y*y^2)/L),
    where c=v*(1-v), L=1+4*z*c, b_i=z+int(sign_i<0). Before restriction
    to the diagonal the mixed y,y' derivative multiplies the kernel by
    Y/(2L)+N*y^2/L^2, N=4*z^2*c + int(Y<0)*(1+2*z).
    Integrate 2*m*d_y*d_y' A - 3xy*A and include the varied weight.
    Dilation turns the t^2 coefficient into the constant term at z=0.
    Equivalently a Gaussian is a radial average of disk cutoffs. Here the
    integrated response is rational with only power divergences.
    """
    summed = F(0)
    mean_l = [1, F(2, 3)]  # integral in v of L
    for sign_x in [1, -1]:
        for sign_y in [1, -1]:
            def ct(p, nx, ny):
                pole = nx*(sign_x == 1) + ny*(sign_y == 1)
                return constant_term(p, pole, nx+ny-pole)

            # Integral of N*L uses integral(c)=1/6 and integral(c^2)=1/30.
            mean_nl = [0, 0, F(2, 3), F(8, 15)]
            if sign_y < 0:
                for j, value in enumerate([1, F(8, 3), F(4, 3)]):
                    mean_nl[j] += value
            mixed = F(sign_y, 4)*ct(mean_l, 2, 1) + F(1, 2)*ct(mean_nl, 2, 2)
            potential = -F(3, 4)*ct(mean_l, 1, 1)
            weight = -F(1, 10)*ct([0, 1], 2, 2)
            summed += sign_x*sign_y*(mixed + potential + weight)
    assert summed == -F(23, 20), summed  # 4*pi times the local variation
    assert summed/(-6) == 4*F(1449, 30240)
    return summed


def test_quadrant_normal():
    """Same metric jet, smooth-boundary subtraction before integration.

    Subtract the two half-plane kernels and add the plane kernel on the
    observation quadrant. Each axis is the inward normal geodesic from
    the other axis's endpoint for every lambda. Restriction to the quadrant
    therefore introduces a step only in the foot's arclength, with no
    normal derivatives at that endpoint. This implements the normal convention.

    With unit weight, Duhamel and inclusion-exclusion factor the time-one
    insertion kernel into two 1D differences B. In units of (4*pi)^(-1/2),
    the diagonal of B at insertion coordinate s is
        H(s)-Phi(s) - H(s)*exp(-s^2).
    H is the positive-half-line indicator, and Phi the N(0,2c) cdf. The
    Phi term is the full-line bridge with positive observation point.
    Before going on the diagonal its cdf argument is (1-v)*s+v*s'.
    The mixed derivative of B on the diagonal, in the same units, is
        (H-Phi)/2 - H*(s^2-1/2)*exp(-s^2) - c*Phi''.
    For odd m the moment of H-Phi is E[Z^(m+1)]/(m+1), Z~N(0,2c).
    The insertion 2*x^3*y*d_y*d_y' - 3*x*y thus uses only three moments.
    """
    # All polynomials below are in c=v*(1-v).
    def product(p, q):
        coeff = [F(0)]*(len(p)+len(q)-1)
        for i, a in enumerate(p):
            for j, b in enumerate(q):
                coeff[i+j] += a*b
        return coeff

    def integrate(p):
        return sum(a*F(factorial(i)**2, factorial(2*i+1)) for i, a in enumerate(p))

    first = [-F(1, 2), 1]
    third = [-F(1, 2), 0, 3]
    derivative_first = [-F(1, 4), F(3, 2)]
    value = 2*integrate(product(third, derivative_first)) - 3*integrate(product(first, first))
    assert value == -F(47, 140), value
    assert value/(-6) == 4*F(2*2**6+21*2**4-41, 30240)
    return value


def gauss_legendre(order):
    """Nodes and weights on (0,1) by the Legendre recurrence."""
    nodes = []
    for k in range(1, order // 2 + 1):
        x = cos(pi * (k - 0.25) / (order + 0.5))
        for _ in range(12):
            last, poly = 1.0, x
            for j in range(2, order + 1):
                last, poly = poly, ((2*j-1)*x*poly - (j-1)*last) / j
            slope = order * (last-x*poly) / (1-x*x)
            step = poly / slope
            if abs(step) < 2e-16:
                break
            x -= step
        weight = 1 / ((1-x*x)*slope*slope)
        nodes.extend([((1-x)/2, weight), ((1+x)/2, weight)])
    return nodes


def scaled_bessel(order, x):
    """Positive power series for exp(-x) I_order(x), no transform."""
    term = exp(-x + order*log(x/2) - lgamma(order+1))
    total = term
    j = 0
    while term:
        j += 1
        term *= (x/2)**2 / (j*(order+j))
        total += term
        if term <= 3e-18*total:
            break
    return total


def sinc(x):
    return sin(x)/x if x else 1.0


def disk_moments(q, radius, quadrature_order):
    """Sharp-disk moments for 1, cos(2 theta), cos(4 theta) at time one."""
    alpha = pi/q
    indices = range(1, ceil((14*radius+40)/q)+1)
    modes = []
    for n in indices:
        # Product integration without division by (n*q)**2-m**2.
        modes.append([sinc(m*alpha) - (-1)**n *
                      (sinc(m*alpha-pi*n)+sinc(m*alpha+pi*n))/2
                      for m in range(3)])
    integrals = [[], [], []]
    for node, weight in gauss_legendre(quadrature_order):
        r = node*radius
        bessel = [scaled_bessel(n*q, r*r/2) for n in indices]
        for m in range(3):
            angular = fsum(value * row[m] for value, row in zip(bessel, modes))
            integrals[m].append(radius*weight*r**5*angular/2)
    return [fsum(values) for values in integrals]


def smooth_disk_primitive(alpha, m, radius):
    """Large-radius primitive with zero constant, in the sharp-disk variable.

    Each reflected Gaussian uses v = sin(distance in angle from the ray).
    Its density in v is cos(m*alpha-2*m*asin(v))/sqrt(1-v*v).
    The even numerator is a polynomial in v*v. The odd part of the full
    density is a cubic or lower, so integrating its tail generates no log.
    """
    even = ([1], [1, -2], [1, -8, 8])[m]
    odd = ({}, {1: 2}, {1: 4, 3: -8})[m]
    terms = [alpha*sinc(m*alpha)*radius**6/(24*pi)]
    for j in range(25):
        if j == 5:
            continue
        if j % 2:
            coeff = sin(m*alpha)*odd.get(j, 0)
        else:
            k = j//2
            coeff = cos(m*alpha)*fsum(a*comb(2*(k-i), k-i)/4**(k-i)
                                     for i, a in enumerate(even) if i <= k)
        terms.append(-coeff*gamma((j+1)/2)*radius**(5-j)/(4*pi*(5-j)))
    return fsum(terms)


def test_undamped_disks():
    # Separate harmonic moments probe the exact resonances where the proof's
    # geodesic conformal test is singular. Near the smooth and slit limits,
    # a sign-only check of the combined moment would be poorly conditioned.
    angles = (0.5003, 0.59, 2/3, 0.79, 0.9997, 1, 1.0003, 1.37, 2, 2.71, 3.8)
    worst = 0
    for q in angles:
        alpha = pi/q
        d1, d2, d3 = (q**(2*j-1)-1/q for j in (1, 2, 3))
        predicted = [16*(d3/30240+d2/2880+d1/360),
                     sinc(alpha)*(q**5/1890+q**3/225+3733/(9450*q)),
                     sinc(2*alpha)*(q**5/1890+q**3/900-60511/(18900*q))]
        for radius, order in [(11., 56), (15., 80)]:
            observed = disk_moments(q, radius, order)
            for m, target in enumerate(predicted):
                observed[m] -= smooth_disk_primitive(alpha, m, radius)
                error = abs(observed[m]-target)
                assert error < 1e-7, (q, radius, m, observed[m], target)
                worst = max(worst, error)
    print(f'PASS: 66 undamped sharp-disk moments, max absolute error {worst:.2e}.')


def test_polar_dihedral_variations():
    """Direct localized variation, with both insertions inside the trace.

    On a pi/k wedge unfold the radial observation exp(-eta*r^2) across
    the dihedral images. For an image let D = |x-image(x)|^2/(4*r^2).
    Write z = eta*t and I(z) = sum sign * integral h/(D+z)^3 dtheta.
    Radial integration gives 4*pi*Tr(w*f*E_t) = t^2 I(z). A bridge to
    the image at time fraction v has mean of squared length (1-4*c*D)r^2
    and component variance 2*c*t, c=v*(1-v). Gaussian integration then
    replaces t^2 I by t^3 (1+4*c*z)^2 I in the time convolution, before
    averaging over v. The varied distance in w contributes (2/5)z I'.
    There is no constant in z times the derivative of a log-free expansion.
    Thus only three Laurent coefficients of I enter the polar variation.

    Gaussian localization gives the sharp-radius constant here by writing
    the Gaussian as an average of disks. For a homogeneous quartic jet,
    a power divergence averages to a power divergence, and the bounded
    remainder converges to the same constant. This test never computes an
    unsmeared smooth-edge density or uses the sector Bessel expansion.
    """
    nodes = gauss_legendre(64)

    def integrate(func, lo, hi):
        return (hi-lo)*fsum(weight*func(lo+(hi-lo)*x) for x, weight in nodes)

    largest_error = 0.0
    for k in range(3, 18):
        alpha = pi/k
        harmonic_weight = -1/(4*cos(alpha))

        def h(phi):
            theta = phi - alpha/2
            return cos(2*theta) + harmonic_weight*cos(4*theta)

        # Identity contributes only z^-3. Other rotations are regular.
        rotations = integrate(h, 0, alpha)*fsum(
            sin(j*alpha)**-6 for j in range(1, k))
        regular_reflections = fsum(
            integrate(lambda phi: h(phi)/sin(phi-j*alpha)**6, 0, alpha)
            for j in range(2, k))

        # On either adjacent reflection, beta is measured from the side.
        # For the even numerator the integral up to pi/2 has only half-
        # integral powers: reduce the numerator to a quadratic in sin^2
        # and differentiate pi/(2*sqrt(z*(1+z))) in z. Subtract the
        # regular integral from alpha to pi/2 to recover its constant.
        def even_tail(beta):
            numerator = (cos(alpha)*cos(2*beta)
                         + harmonic_weight*cos(2*alpha)*cos(4*beta))
            return numerator/sin(beta)**6

        # The odd numerator times d(beta) is (p0+p1*y)dy, y=sin^2(beta).
        # Integrate directly from zero to sin^2(alpha) against (z+y)^-3.
        p0 = sin(alpha) + 2*harmonic_weight*sin(2*alpha)
        p1 = -4*harmonic_weight*sin(2*alpha)
        upper = sin(alpha)**2
        adjacent = -integrate(even_tail, alpha, pi/2) - p0/(2*upper**2) - p1/upper
        constant = rotations - regular_reflections - 2*adjacent
        pole_one, pole_two = -p1, -p0  # already summed over both reflections
        observed = -4*constant - 8*pole_one - 16*pole_two/5
        predicted = -96*sin(alpha)*(2*k**6+21*k**4+985)/30240
        relative_error = abs(observed/predicted-1)
        assert relative_error < 2e-12, (k, observed, predicted)
        largest_error = max(largest_error, relative_error)
    print(f'PASS: 15 direct polar dihedral variations, max relative error {largest_error:.2e}.')


if __name__ == '__main__':
    test_spherical_lunes()
    test_radial_images()
    quadrant = test_quadrant_anisotropy()
    normal = test_quadrant_normal()
    print('PASS: 9 rational lune checks and 32 radial image checks.')
    print(f'PASS: right-angle polar variation gives 4*pi*(-6)*C = {quadrant}.')
    print(f'PASS: right-angle normal variation gives 4*pi*(-6)*C_normal = {normal}.')
    test_undamped_disks()
    test_polar_dihedral_variations()
