from fractions import Fraction
from itertools import product


# Independent exact checks of scalar reductions in the cone argument.
# This file does not simulate fields or claim to prove the analytic lemmas.

F = Fraction
ZERO = F(0)
ONE = F(1)


def require(condition, label):
    if not condition:
        print('FAILED', label)
        raise SystemExit(1)


def check_support_geometry():
    # K >= 1, J >= 1, b <= 1/100. The following variables are
    # u = 1/K, ell = d/R, p = KH/d and t = KbR/d.
    # Their enclosing box follows from the support inequalities,
    # d >= 2R/J and d <= 2 sqrt(2) R < 3R.
    # Each tested expression is affine separately in each variable,
    # so checking the vertices suffices on the entire closed box.
    require(F(3, 2) ** 2 > 2, 'sqrt(2) upper bound')
    require(ONE - F(1, 100) ** 2 > F(99, 100) ** 2,
            'transverse separation lower bound')
    box = ((ZERO, ONE), (ZERO, F(3)),
           (ZERO, F(1, 100)), (ZERO, F(1, 200)))
    count = 0
    for u, ell, p, t in product(*box):
        ideal_radius = F(3, 2) + ell * u * (p / 2 + F(1, 10))
        require(ideal_radius < 2, 'ideal apex inside radius 2R')
        require(ideal_radius + F(1, 100) < 3, 'rounded apex in grid box')
        require(F(3, 2) + ideal_radius + F(1, 100) < 5,
                'all path points left of the right axial end')
        # Multiply x_min >= 19 bR by K/d.
        require(F(1, 10) - t >= 19 * t, 'left axial clearance')
        # Multiply the selected-point x upper bound by K/d.
        require(F(1, 10) + p + t < F(1, 8),
                'selected points close enough to apex')
        # Divide the transverse clearance by d.
        require(F(99, 200) - t * u > F(1, 3),
                'transverse signs survive rounding')
        require(F(99, 200) - t * u > F(1, 10) + p + t,
                'selected points strictly outside opposite cone sides')
        count += 1
    require(count == 16, 'all support-box vertices visited')
    print('SUPPORT GEOMETRY', count, 'box vertices checked exactly')


def check_scales():
    # The bounds below are monotone in u=1/K and b.  Using their
    # maximum values also covers the correlations between b and K.
    b_max = F(1, 100)
    a_max = b_max / 4
    require(ONE - 2 * F(1, 4) >= F(1, 2),
            'b-2a >= b/2 after division by b')
    require(5 + 2 * a_max <= 6, 'right endpoint remains in original slab')
    require(2 * F(1, 4) <= ONE, '2aK <= b')
    # sqrt(1+K^2) <= 1+K and 2 sqrt(2) <= 3.
    # Dividing by 1+K and using 1/(1+K) <= 1 is conservative.
    require(5 + 3 * a_max <= 6, 'common localization disk')
    D_min = F(12)
    L_min = 1200 * D_min / a_max
    require(L_min >= 2, 'lacunary ratio at least two')
    require(ONE / (ONE - ONE / L_min) <= 2,
            'geometric displacement sum at most twice final term')
    require(2 * D_min / b_max >= 1, 'initial localization radius at least one')
    require(1200 >= 1120, 'next translation square is large enough')
    require(6 * F(2) == 12, 'ratio threshold coefficient')
    require(12 / b_max >= 2, 'small-ratio range includes its lower endpoint')
    print('SCALE AND LOCALIZATION inequalities checked exactly')


def check_regular_level_exponents():
    # Independent choice M=exp(r), h=exp(-6r), with a second-moment
    # supremum estimate. The three possible face dimensions exhaust
    # the face types of each nondegenerate planar quadrilateral.
    exponents = []
    for dimension in range(3):
        exponent = 7 * dimension - 6 * (dimension + 1)
        require(exponent <= -4, 'net exponent in dimension ' + str(dimension))
        exponents.append(exponent)
    require(exponents == [-6, -5, -4], 'all face exponents')
    require(-2 < -1, 'second-moment derivative exception has exponential slack')
    # Four unit-square integrands, each with second moment at most one.
    require(4 * sum((ONE for _ in range(4)), ZERO) == 16,
            'unit-square second-moment bound')
    print('FACE NET exponential coefficients', exponents)


def check_angular_tail():
    # e < 3 follows from 1/n! <= 1/2^(n-1) for n >= 2,
    # with a strict inequality from n=3 onward. Combining this with
    # j! >= (j/e)^j and j > 16r bounds each coefficient by 4^(-j).
    require(F(3, 16) < F(1, 4), 'angular coefficient bound')
    tail_factor = 2 * F(1, 4) / (ONE - F(1, 4))
    require(tail_factor == F(2, 3), 'two-mode geometric tail')
    require(tail_factor <= ONE, 'uniform L2 tail coefficient')
    # log(16)>1 since e<3<16. Thus exp(12r)*16^(-N)
    # is bounded by exp((12-16)r) for N >= 16r.
    require(3 < 16 and 12 - 16 <= -1, 'truncation error probability')
    # 2 ceil(16r)+1 <= 32r+3 <= 35r for r >= 1.
    require(2 * 16 + 3 <= 35, 'angular dimension bound')
    require(32 * 35 == 1120, 'translation threshold')
    print('ANGULAR TAIL normalized L2 coefficient', tail_factor)


def check_multiplier_and_transfer():
    # Independently use delta=1/(6D_N), where D_N=2N+1.
    # Near contribution <= D_N*delta, far contribution
    # <= 2/(T*delta)^2, and T >= 32D_N. Neither coefficient
    # depends on the number of tensor factors or on the other angles.
    near = F(1, 6)
    far = 2 * F(6, 32) ** 2
    ratio = sum((near, far), ZERO)
    require(ratio == F(91, 384), 'independent multiplier coefficient')
    require(ratio < F(1, 4), 'squared averaging norm below one quarter')
    # Check the manuscript's alternative delta as a separate scalar bound.
    original_ratio = sum((F(1, 8), 2 * F(8, 32) ** 2), ZERO)
    require(original_ratio == F(1, 4), 'alternative multiplier coefficient')
    norm_bound = F(1, 2)
    variance_coefficient = 2 * norm_bound ** 2
    error_coefficient = 2 * (ONE + norm_bound) ** 2
    require(variance_coefficient == F(1, 2), 'transferred variance coefficient')
    require(error_coefficient == F(9, 2), 'transferred squared-error coefficient')
    # For 0 < beta <= 1/2, theta=1-beta/2 is positive and
    # strictly below one. Check the affine identity and lower endpoint
    # at both vertices, allowing equality at beta=0 only in the closure.
    for beta in (ZERO, F(1, 2)):
        theta = ONE - beta / 2
        recurrence = variance_coefficient + (ONE - variance_coefficient) * (ONE - beta)
        require(recurrence == theta, 'recurrence identity')
        require(theta >= F(3, 4), 'positive contraction coefficient')
        require(ONE - theta == beta / 2, 'strict slack for every positive beta')
    print('MULTIPLIER squared norm bounds', ratio, original_ratio)
    print('TRANSFER variance and error coefficients', variance_coefficient,
          error_coefficient)


def main():
    check_support_geometry()
    check_scales()
    check_regular_level_exponents()
    check_angular_tail()
    check_multiplier_and_transfer()
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
