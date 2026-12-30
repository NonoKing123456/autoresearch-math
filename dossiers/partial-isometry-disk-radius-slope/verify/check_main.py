"""Numerical checks of (3) and (12) and the support pencil. Standard library only."""
from decimal import Decimal as D, getcontext

getcontext().prec = 90
s = D(2).sqrt()
base = tuple(map(D, (4, 0, -5, -1, 1, 4*s, 1)))  # h,g,m,ell,n,b,d


def gram(A, B):
    return [[sum(x*y for x, y in zip(c, d)) for d in zip(*B)] for c in zip(*A)]


def complement_root(A):
    # Positive square root of M = I - A^t A by Cayley-Hamilton.
    (p, q), (_, r) = gram(A, A)
    p, q, r = 1-p, -q, 1-r
    t = (p*r-q*q).sqrt()
    scale = (p+r+2*t).sqrt()
    return [[(p+t)/scale, q/scale], [q/scale, (r+t)/scale]]


def build(a, h, g, m, ell, n, b, d):
    Z = [[a*h, a*b], [D(0), a*g]]
    Y = [[a*a*m, 4*a], [a**3*n, a*a*ell]]
    U = complement_root(Z)
    (p, q), (_, r) = U
    den = p*r-q*q
    X = gram([[-r/den, q/den], [q/den, -p/den]], gram(Z, Y))
    B = complement_root(X+Y)  # vertical stacking
    O = [[D(0)]*2]*2
    V = [o+brow+urow for o, brow, urow in zip(O*3, B+X+Y, O+U+Z)]
    return V, s+2*a*d


def det(M):
    # Subset expansion avoids dividing by small pivots in a singular pencil.
    terms = {0: D(1)}
    for row in M:
        nxt = {}
        for mask, t in terms.items():
            for j, entry in enumerate(row):
                if mask & (1 << j) or not entry:
                    continue
                key = mask | (1 << j)
                sign = (-1)**bin(mask >> j).count("1")
                nxt[key] = nxt.get(key, 0) + sign*t*entry
        terms = nxt
    return terms.get((1 << len(M))-1, D(0))


def equations(a, params):
    V, twice_r = build(a, *params)

    def P(u):
        f = a*(1+u*u)+twice_r*u
        return det([[f*(i == j)-V[i][j]-u*u*V[j][i] for j in range(6)]
                    for i in range(6)])

    return [P(a*i/s)/a**6 for i in range(5)] + [P(1)/a**2, P(-1)/a**2]


def limit(params):
    h, g, m, ell, n, b, d = params

    def F(q):
        delta = D(q*q+2*q-1)/2
        w = q*(2*q-1)
        return (w-delta*h-q*m)*(w-delta*g-q*ell)-4*q*q*n

    def G(x):
        return (8*d+2*x*(4-h))*(8*d+2*x*(4-g))-(x*b+4*s)**2

    return [F(q) for q in range(1, 6)] + [G(1), G(-1)]


def jacobian(fun, params):
    step = D('1e-28')
    columns = []
    for j in range(7):
        above, below = list(params), list(params)
        above[j] += step
        below[j] -= step
        columns.append([(u-v)/(2*step) for u, v in zip(fun(above), fun(below))])
    return list(zip(*columns))


def newton(a):
    params = base
    for _ in range(15):
        residual = equations(a, params)
        if max(map(abs, residual)) < D('1e-48'):
            return params
        J = jacobian(lambda p: equations(a, p), params)
        # Cramer's rule with the same small determinant routine.
        denom = det(J)
        update = []
        for j in range(7):
            replaced = [row[:j]+(value,)+row[j+1:] for row, value in zip(J, residual)]
            update.append(det(replaced)/denom)
        params = [p-du for p, du in zip(params, update)]
    raise AssertionError(f"Newton iteration failed at a={a}")


def count_below(V, twice_r, a, x, y, shift):
    # Inertia of S(x+iy)-shift*I. Realification doubles each eigenvalue.
    c = twice_r+2*a*x-shift
    real = [[c*(i == j)-x*(V[i][j]+V[j][i]) for j in range(6)] for i in range(6)]
    imag = [[y*(V[j][i]-V[i][j]) for j in range(6)] for i in range(6)]
    M = [r+[-t for t in p] for r, p in zip(real, imag)]
    M += [p+r for r, p in zip(real, imag)]
    negative = 0
    for k in range(12):
        pivot = M[k][k]
        assert abs(pivot) > D('1e-60'), (x, y, shift, k)
        negative += pivot < 0
        for i in range(k+1, 12):
            factor = M[i][k]/pivot
            for j in range(k+1, i+1):
                M[i][j] -= factor*M[j][k]
    assert negative % 2 == 0
    return negative//2


def main():
    assert max(map(abs, limit(base))) < D('1e-80')
    jac_det = det(jacobian(limit, base))
    print("Limiting Jacobian determinant", format(jac_det, '.15g'))
    assert abs(jac_det*s+9437184) < D('1e-48')
    trial = tuple(p + D(i+1)/100 for i, p in enumerate(base))
    err = max(abs(x-y) for x, y in zip(equations(D('1e-12'), trial), limit(trial)))
    print("Off-solution scaling error at 1e-12", format(err, '.5g'))
    assert err < D('1e-6')
    eps = D('1e-38')
    for a in map(D, ['0.00001', '0.0001', '0.001', '0.005']):
        sol = newton(a)
        V, twice_r = build(a, *sol)
        assert max(abs(v-int(i == j and i >= 2)) for i, row in enumerate(gram(V, V))
                   for j, v in enumerate(row)) < D('1e-80')
        # Rational parametrization includes +1, i and -1. Conjugation
        # gives the same spectrum on the lower semicircle for real V.
        for k in range(65):
            p, q = D(64-k), D(k)
            x, y = (p*p-q*q)/(p*p+q*q), 2*p*q/(p*p+q*q)
            for shift, expected in ((-eps, 0), (eps, 1), (a, 1)):
                count = count_below(V, twice_r, a, x, y, shift)
                assert count == expected, (a, k, shift, count)
        print(f"a={a}, slope={sol[6]:.12f}, 65 directions: |lambda1| < {eps}, lambda2 >= a")


if __name__ == '__main__':
    main()
