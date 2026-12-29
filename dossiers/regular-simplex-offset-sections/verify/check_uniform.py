"""Test the continuous multiplicity relaxation in Uniform Comparison."""
from fractions import Fraction as Q
from math import comb
from dyadic import Interval as I, bounds, cover, require


def compact_constants():
    moment = lambda v: (8 - 10*v)**2 / (8 + 10*v*v)
    kernel = lambda v: comb(16, 9)*Q(14, 5)*v**7/(1+v)**17
    comparisons = (
        Q(9, 16)/(Q(1, 20)+Q(1, 400)+Q(1, 32)) > 4,
        1+Q(9, 16)+Q(4, 20) < 2,
        1+Q(16, 20)+(1+Q(18, 20))*Q(19, 320) < 2,
        2+1+Q(1, 32)**2/2 < Q(7, 4)**2,
        Q(5, 1024) < Q(1, 64),
        moment(Q(1, 5)) > 4, moment(Q(1, 2)) < Q(119, 100)**2,
        moment(Q(7, 25)) > 3, Q(14, 5)**2 < 8,
        kernel(Q(1, 5)) > Q(1, 64), kernel(Q(7, 25)) > Q(7, 128),
        Q(19, 20)**3-Q(19, 20)+Q(2, 9)-Q(3, 800)-Q(1, 16000) > Q(1, 8),
        Q(9, 16)/(Q(1, 20)+Q(1, 400)+Q(1, 320)) > 10,
        Q(59, 80)**2/((Q(1, 20)+Q(1, 400))/16+Q(1, 20)) > 10,
        18**2*2 < 26**2, 49*20 > 29**2,
    )
    for j, comparison in enumerate(comparisons, 1):
        require(comparison, f"compact-range rational comparison {j}")
    print(f"PASS {len(comparisons)} compact-range rational comparisons", flush=True)


def tester(k, reflected):
    lower = I.of(2 if reflected else Q(119, 100)**2)
    upper = 10 if reflected else 4
    base_mean = I.of(Q(2, k+3))
    sequence = [(j, I.of(Q(j+1, j*(k+2+j))), I.of(Q(j+2, k+3+j)))
                for j in range(1, 7)]
    inv_k = I.of(Q(1, k))
    one_over_count = I.of(Q(k+1, k))
    factor_constant = I.of(Q(1-k, k))

    def mean_floor(d, e, ratio):
        shift = e * (ratio-d)
        answer = (2 / (k+3+shift.nonnegative_part())).lo
        if shift.hi < 0:
            g = I(-shift.hi, -shift.hi)
            low_e = I(e.lo, e.lo)
            term, numerator, denominator = I.of(1), base_mean, I.of(1)
            for j, multiplier, mean in sequence:
                term = (term * (g+(j-1)*low_e)) * multiplier
                numerator += term*mean
                denominator += term
            answer = max(answer, (numerator/denominator).lo)
        return I(answer, answer)

    def classify(box):
        u, y, h = box
        x = u*h
        e, eta = 1-y, y-u
        A = k+y-u
        if (reflected and A.lo > 0) or (not reflected and A.hi < 0):
            return None
        y2 = y.square()
        remainder = y2+u*x
        H = k+remainder
        A2 = A.square()
        if A2.hi < (lower*H).lo or A2.lo > (upper*H).hi:
            return None
        J = 3*(A2-H)
        Z = (-k*(k-1)*(k-2)+3*k*(1-k)*eta
             + (3*A*remainder-((3*k+eta)*eta.square()+2*(y*y2-u*x.square()))))
        if (Z-y*J).hi < 0 or ((y+base_mean*e)*J-Z).hi < 0:
            return None
        v, f = x+y, 1+x
        q = v/f
        a = q.square()*inv_k
        quotient = q/(u*f)
        b = e*quotient
        if v.lo <= 0:
            weak_test = ((k+1)*a-2) + ((u*e*inv_k/f.square())*v + ((k+3)*b+(e/f).square()))
            return None if weak_test.hi < 0 else box

        ratio, tilt = u/v, x/v
        rho = e*tilt
        M = (ratio-4).nonnegative_part()
        residual = M*a + (k+3+e*(M-2*tilt))*quotient - one_over_count*(q+1)/f
        if (residual if k == 1 else factor_constant+e*residual).hi < 0:
            return None
        if (a+b-(1+a+rho*b)*mean_floor(4, e, ratio)).hi < 0:
            return None
        if (Z*(1-e*mean_floor(3, e, ratio))-y*J).hi < 0:
            return None
        C = e.square()/(u*f.square())
        if (y*(1+a+x*C)*J-Z*(1+y*(a-C))).hi < 0:
            return None
        return box

    return classify


def main():
    compact_constants()
    count = total = most_visits = deepest = 0
    for reflected in (False, True):
        for k in range(1 if reflected else 2, 20):
            low, high = (k, 20*(k+1)) if reflected else (Q(1, 32), k+1)
            l_min = max(3 if reflected else 2, 17-k)
            rectangle = (bounds(low, high), bounds(0, 1), bounds(0, Q(1, l_min)))
            visits, depth = cover(f"reflected={reflected}, k={k}", rectangle,
                                  tester(k, reflected), (1, 1, 4), visit_cap=600_000)
            count += 1
            total += visits
            most_visits, deepest = max(most_visits, visits), max(deepest, depth)
    require(count == 37, "uniform rectangle count")
    print(f"PASS {count} uniform rectangles including h=0, {total} visits, "
          f"maximum per rectangle {most_visits}, maximum depth {deepest}")
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
