"""Exact checks of Sections 4 and 5. Run with python -S verify/check_revision.py."""
from fractions import Fraction as F
from math import comb, factorial


def ucar():
    """Specialize (3.114) at nu=2 and separate the three D_j."""
    bernoulli = [1, F(1, 6), -F(1, 30), F(1, 42)]
    rows = []
    for ell in range(3):
        row = [F(0)] * 3
        for j in range(1, ell + 2):
            k = ell + 1 - j
            at_half = (F(2, 4**k) - 1)*bernoulli[k]
            factor = F((-4)**ell, 16 * factorial(2-ell))
            factor *= F(comb(2*ell+2, 2*j), 4*factorial(ell+1)*(2*ell+1))
            row[j-1] = factor * at_half * bernoulli[j]
        rows.append(row)
    assert rows == [[F(1, 768), 0, 0],
                    [F(1, 1152), F(1, 2880), 0],
                    [F(7, 11520), F(1, 2880), F(1, 5040)]]
    assert list(map(sum, zip(*rows))) == [F(1, 360), F(1, 1440), F(1, 5040)]


def beta(j):
    """Integral of (v*(1-v))**j."""
    return F(factorial(j)**2, factorial(2*j+1))


def folded(m, l, order=0):
    """Average c**order I_ml computed from the crossing and conditional moments."""
    assert m % 2 and l in (0, 2)
    k = (m+l+1)//2
    crossing = F(factorial(m)*factorial(l), factorial(k))*beta(order+k)

    def half(power):
        return F(factorial((power-1)//2), 2)

    if l == 0:
        reflected = half(m)*beta(order)
    else:
        reflected = (half(m+2)*(beta(order)-4*beta(order+1))
                     + 2*half(m)*beta(order+1))
    return crossing - reflected


def step_density(left, width, p):
    """Polynomial coefficients of a unit mass cutoff derivative on [left,left+width]."""
    result = [F(0)]*(2*p+1)
    for i in range(p+1):
        coefficient = F((-1)**i * comb(p, i), 1)/(beta(p)*width**(p+i+1))
        for j in range(p+i+1):
            result[j] += coefficient*comb(p+i, j)*(-left)**(p+i-j)
    return result


def moment(poly, a, b, power=0, derivative=0):
    value = F(0)
    for j in range(derivative, len(poly)):
        k = j-derivative+power+1
        value += poly[j]*F(factorial(j), factorial(j-derivative))*(b**k-a**k)/k
    return value


def subtractions():
    # All variations here are per ray, multiplied by 4*pi and divided by a_i.
    # rho falls from 1 to 0 between 1 and 2. Compute the cutoff integrals.
    drop = step_density(F(1), F(1), 12)
    q_int = -moment(drop, 1, 2)/2
    p2_int = -2*moment(drop, 1, 2) - moment(drop, 1, 2, 1, 1)
    assert (q_int, p2_int) == (-F(1, 2), -1)

    bulk = beta(3)*(12*p2_int + 120*q_int)
    edge = (-2-6*folded(5, 0))*q_int - 6*folded(3, 0, 1)*p2_int
    normal = bulk + edge - p2_int/20
    radial_moment = (-2-6*folded(3, 2))/2
    assert (bulk, edge, normal) == (-F(18, 35), -F(68, 35), -F(337, 140))

    # psi is the weight of the complement. For the sharp disk its derivatives
    # are delta_R and delta'_R. For smooth transitions integrate the actual
    # profiles, including the variation of the distance in the observation weight.
    profiles = [(F(1), -F(1))]
    for p in (12, 14):
        for a, width in [(F(1, 7), F(1, 9)), (F(2, 5), F(1, 10)),
                         (F(1, 10**4), F(1, 20**4))]:
            rise = step_density(a, width, p)
            profiles.append((moment(rise, a, a+width), moment(rise, a, a+width, 1, 1)))

    for first, second in profiles:
        polar = bulk + edge + radial_moment*first - (first+second)/10
        assert polar == -2
        # Recover C - C_normal in units of sin(alpha)/pi from the two rays.
        difference = 8*(normal-polar)/(4*(-24))
        assert difference == F(57, 1680) == F(985+41, 30240)
    print(f"PASS: {len(profiles)} sharp and smooth complements, C difference = {difference} sin(alpha)/pi.")


if __name__ == "__main__":
    ucar()
    print("PASS: Ucar (3.114) at order two gives all three coefficients of A.")
    subtractions()
