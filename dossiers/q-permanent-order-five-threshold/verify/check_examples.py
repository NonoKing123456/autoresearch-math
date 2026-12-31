"""Independent rational checks close to rho. No certificate code is used."""
from fractions import Fraction as Q
from itertools import permutations
from math import isqrt, prod


def expansion(A, q=None):
    """Leibniz determinant if q is omitted, derivative of P_q otherwise."""
    total = Q(0)
    for p in permutations(range(len(A))):
        k = sum(sum(t < v for t in p[i+1:]) for i, v in enumerate(p))
        term = prod(A[i][v] for i, v in enumerate(p))
        if q is None:
            total += (-1)**k * term
        elif k:
            total += k * q**(k-1) * term
    return total


def example(q):
    a, b, c = 3*q**2, 7*q**6, 6*q**5
    h = (1 - (a+c)/(2*(b+c)))/2
    x = Q(isqrt((h*10**40)//1), 10**20)
    s = 1-2*x*x
    A = [[Q(i == j) for j in range(5)] for i in range(5)]
    A[0][2] = A[2][0] = A[2][4] = A[4][2] = x
    A[0][4] = A[4][0] = -s
    assert expansion(A) == 0
    assert expansion(A, q) == (1-s)*(a-c*s)+b*s*s
    for i in range(5):
        for j in range(5):
            if i != j:
                A[i][j] *= 1-Q(1, 10**16)
    for n in range(1, 6):
        assert expansion([row[:n] for row in A[:n]]) > 0
    return expansion(A, q)


if __name__ == '__main__':
    for t, sign in [('1', 1), ('1.70044505966', 1), ('1.70044505967', -1), ('2', -1)]:
        q = Q(t)
        assert sign*((6*q**3-3)**2-84*q**4) < 0
        value = example(q)
        assert sign*value > 0
        print('q=%s   SPD verified   derivative approximately %.12g' % (t, float(value)))
