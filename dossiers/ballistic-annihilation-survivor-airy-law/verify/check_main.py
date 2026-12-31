"""Run with python -I -S verify/check_main.py (standard library only).

The small systems use exhaustive gap permutations as a deterministic test.
The moderate-deviation checks use exact integers through coefficient extraction.
"""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import cos, exp, factorial, fsum, gamma, isclose, isqrt, pi, sqrt


def coefficient(n, left, still, right, p):
    """Lagrange formula using a differential recurrence in y = u**2."""
    D, c = p.denominator, p.numerator
    a, b = D - c, D + 2*c
    N, d, j = n+1, left+right, still+1
    if d+still > n or (n-d-still) % 2:
        return Fraction(0)
    h = (N-d-j)//2
    # F = P**N / W**(j+1), P = a + b*y - c*y**2, W = a - c*y.
    # Q F' = T F, Q = P W, T = N P' W - (j+1) P W'.
    Q = (a*a, a*(b-c), -c*(a+b), c*c)
    T = (a*(N*b+(j+1)*c), c*((j+1-N)*b-2*N*a), (2*N-j-1)*c*c)
    scale = a if N == j else 1  # Clear the denominator for all stationary.
    cur, prev, older = a**max(0, N-j-1), 0, 0
    for i in range(1, h+1):
        value = sum((T[t]-Q[t+1]*(i-1-t))*v
                    for t, v in enumerate((cur, prev, older)))
        new, rem = divmod(value, Q[0]*i)
        assert rem == 0
        cur, prev, older = new, cur, prev
    num = (d+j)*a*cur + (j-d)*c*prev
    return Fraction(D*(2*c)**j*num, scale*c*N*(2*D)**N)


def survivors(x, v):
    # All times multiplied by two. Equal times at disjoint places commute.
    events = sorted((2*(x[h]-x[i])//(v[i]-v[h]), i, h)
                    for h in range(len(x)) for i in range(h) if v[i] > v[h])
    alive = [True]*len(x)
    for _, i, h in events:
        if alive[i] and alive[h]:
            alive[i] = alive[h] = False
    return tuple(sum(ok and speed == t for speed, ok in zip(v, alive))
                 for t in (-1, 0, 1))


def small():
    for n in range(7):
        # Distinct powers of two preclude a tie between disjoint gap sums.
        counts = Counter()
        for gaps in permutations([2**i for i in range(n-1)]):
            x = [0] if n else []
            for gap in gaps:
                x.append(x[-1]+gap)
            for v in product((-1, 0, 1), repeat=n):
                counts[survivors(x, v), v.count(0)] += 1
        for p in (Fraction(1, 4), Fraction(2, 7), Fraction(1, 2)):
            q = (1-p)/2
            mass = Fraction()
            for triple in product(range(n+1), repeat=3):
                observed = sum(counts[triple, h]*p**h*q**(n-h)
                               for h in range(n+1))/factorial(max(n-1, 0))
                predicted = coefficient(n, *triple, p)
                assert observed == predicted, (n, p, triple, observed, predicted)
                mass += predicted
            assert mass == 1
        print("exhaustive check passed for n =", n, flush=True)


def airy_ai(h):
    """Evaluate Ai for the nonnegative arguments here via Section 4."""
    # Put z = sigma + i*u/sqrt(sigma) and pair the two conjugate halves.
    # After the real prefactor is removed the integrand is bounded by
    # exp(-u**2), with integral beyond 8 at most exp(-64)/16.
    def integrate(sigma, panels):
        scale = sqrt(sigma)
        step = 8 / panels

        def term(u):
            y = u / scale
            return exp(-u*u) * cos((sigma*sigma - h)*y - y**3/3)

        edges = (term(0) + term(8)) / 2
        integral = step * (edges + fsum(term(i*step) for i in range(1, panels)))
        return exp(sigma**3/3 - h*sigma) * integral / (pi*scale)

    sigma = max(1.0, sqrt(h))
    value = integrate(sigma, 512)
    repeat = integrate(sigma + 0.25, 256)
    assert value > 0 and isclose(value, repeat, rel_tol=1e-12), (h, value, repeat)
    return value


def moderate():
    assert isclose(airy_ai(0), 1/(3**(2/3)*gamma(2/3)), rel_tol=1e-12)
    c = (2/3)**(1/3)
    print("n lambda k j    exact / corrected    exact / uncorrected")
    for m in (12, 24):
        n = m**3
        K = 4*(isqrt(n)//4)
        for sign in (-1, 0, 1):
            p = Fraction(1, 4)+Fraction(sign, 2*m)
            lam = sign/2
            for k, j in ((2, 1), (2*m, 3), (K, 1), (K, K//2-1)):
                exact = coefficient(n, k-2*j, j-1, 0, p)
                assert 0 < exact < 1
                x = k/m
                airy = c*exp(-64*lam**3/27-4*lam*x/3)*airy_ai(c*(x+8*lam**2/3))
                base = 8*k*airy*exp(8*lam*j/m)/m**4
                correction = exp((6*j*k-k*k)/(6*n))
                ratio = float(exact)/base
                print(n, lam, k, j, f"{ratio/correction:.9g}", f"{ratio:.9g}", flush=True)


if __name__ == "__main__":
    small()
    moderate()
