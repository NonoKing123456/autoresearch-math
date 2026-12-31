"""Independent arithmetic checks for PROOF_NOTE.md. Python 3, standard library.

The numerical part solves stationarity on symmetric paths, with y_1=1.
It does not certify optimality. No numerical values are used in the proof.
"""
from decimal import Decimal as D, getcontext
from fractions import Fraction as F
from itertools import product


def exact_checks():
    # Include internal zeros, plateaus, nearby peaks and asymmetric valleys.
    q = F(9, 7)
    for m in range(2, 8):
        for x in product(range(3), repeat=m):
            y = (0,) + x + (0,)
            d = [0] + [v-u for u, v in zip(y, y[1:])]
            den = sum((v*v-u*u)**2 for u, v in zip(y, y[1:]))
            num = sum(y[i]**2*(y[i+1]-y[i-1])**2 for i in range(1, m+1))
            edges = sum(((4*q-2)*y[i-1]*y[i]+(q-1)*d[i]**2)*d[i]**2
                        for i in range(1, m+2))
            cross = sum(2*y[i]**2*d[i]*d[i+1] for i in range(1, m+1))
            assert q*den-num == edges-cross
    for r in (F(1, 8), F(1, 3), F(3, 8)):
        h = 1/r-r
        for g in (0, 1):
            beta = r**(1+g)
            assert h*beta**2+(r+1-g)*(1-beta)**2 == h*beta
            for u, w in product(range(1, 7), repeat=2):
                v, z = (u-r*w, w-r*u) if not g else ((1-r*r)*u, (1-r*r)*w)
                cost = h*((v-u)**2+(z-w)**2)+r*(v*v+z*z)+2*(1-g)*v*z
                assert cost == (2*r*h*u*w if not g else h*r*r*(u*u+w*w))
    print("Exact edge and terminal identities passed.")


def solve(a, b):
    """Gaussian elimination with pivoting."""
    n = len(b)
    rows = [row+[rhs] for row, rhs in zip(a, b)]
    for i in range(n):
        k = max(range(i, n), key=lambda k: abs(rows[k][i]))
        rows[k], rows[i] = rows[i], rows[k]
        for j in range(i+1, n):
            if rows[j][i]:
                t = rows[j][i]/rows[i][i]
                for k in range(i+1, n+1):
                    rows[j][k] -= t*rows[i][k]
    z = [D(0)]*n
    for i in reversed(range(n)):
        z[i] = (rows[i][-1]-sum(rows[i][j]*z[j] for j in range(i+1, n)))/rows[i][i]
    return z


def equations(m, unknowns):
    # Rows 0,...,L-2 are the free height derivatives of E=qD-N.
    # Last row enforces E=0. Last unknown is q.
    n = m+1
    L = n//2
    q = unknowns[-1]
    y = [D(0), D(1)] + unknowns[:-1]
    residual = [D(0)]*L
    jac = [[D(0)]*L for _ in range(L)]

    def add(terms, denominator):
        # Add weight * P^2 where P is a sum of signed height products.
        weight = q if denominator else -1
        p = D(0)
        dp = {}
        second = []
        for sign, i, j in terms:
            i, j = min(i, n-i), min(j, n-j)
            p += sign*y[i]*y[j]
            for a, b in ((i, j), (j, i)):
                if a >= 2:
                    dp[a-2] = dp.get(a-2, 0) + sign*y[b]
                    if b >= 2:
                        second.append((a-2, b-2, sign))
        residual[-1] += weight*p*p
        if denominator:
            jac[-1][-1] += p*p
        for a, v in dp.items():
            residual[a] += 2*weight*p*v
            jac[-1][a] += 2*weight*p*v
            if denominator:
                jac[a][-1] += 2*p*v
            for b, w in dp.items():
                jac[a][b] += 2*weight*v*w
        for a, b, sign in second:
            jac[a][b] += 2*weight*p*sign

    for i in range(1, n+1):
        add([(1, i, i), (-1, i-1, i-1)], True)
    for i in range(1, n):
        add([(1, i, i+1), (-1, i, i-1)], False)
    return residual, jac, y


def stationary(m):
    L = (m+1)//2
    z = [1+D(".27")*(1-D(".35")**j)/D(".65") for j in range(1, L)]
    z.append(D("1.29"))
    for _ in range(20):
        residual, jac, y = equations(m, z)
        if max(map(abs, residual)) < D("1e-74"):
            assert all(v > u for u, v in zip(y, y[1:]))
            return z[-1], [v/y[-1] for v in y]
        z = [u-v for u, v in zip(z, solve(jac, residual))]
    raise ArithmeticError("Newton failed to converge")


def check_gap():
    getcontext().prec = 90
    q, y = stationary(150)
    r = 2*q-1-2*(q*(q-1)).sqrt()
    i = 42
    A = (y[i]-y[i-1])/r**(i-1)
    den = sum((v*v-u*u)**2 for u, v in zip(y, y[1:]))
    predicted = (1/r-r)*A*A/den
    print(f"Reference m=150   q={q:.18f}   r={r:.18f}")
    print(f"A={A:.15f}   D={den:.15f}   predicted={predicted:.15f}")
    print("m    scaled gap         absolute error")
    for m in (9, 10, 19, 20, 39, 40, 59, 60, 79, 80):
        value, _ = stationary(m)
        observed = (q-value)/r**m
        err = abs(observed-predicted)
        print(f"{m:2d}   {observed:.13f}   {err:.3E}")
        assert observed > 0
        if m >= 59:
            assert err < D("1e-10")


if __name__ == "__main__":
    exact_checks()
    check_gap()
