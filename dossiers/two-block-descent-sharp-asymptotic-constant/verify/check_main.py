"""Reproduce the constant checks and small direct simulations in PROOF_NOTE.md.

Run with Python 3 (standard library only). The simulations probe the algebra
below the theorem's horizon threshold. They are not used to infer the limit.
"""
from fractions import Fraction as Q
from math import fsum, sqrt
from random import Random


M = 10_000


def constants():
    # Divide (7), (9), (12)-(14) by n. All rounded bounds go outwards.
    h = Q(3, 1000 * M)
    assert (Q(1, 2**24) + Q(2, 1000 * M)) / (1 - Q(1, 2**50)) <= h
    total = Q(2, M)
    assert (1 + 51*h) / (M - 27) <= total
    y = Q(6, 1000 * M)
    assert (25*total + 50*h) / M <= y
    assert (Q(1, 5) + Q(1, 8))**2 <= Q(1, 8)
    x = Q(1, 25 * M)
    assert (Q(1, 20) - 2*total - 4*h) / (M+6) >= x
    diff = Q(1, 20 * M)
    assert 2*(x-y-h) >= diff
    slope = Q(1, 1000 * M)
    assert slope*diff - slope**2/2 >= Q(1, 25000 * M**2)
    last = 0
    for i in range(1, 151):
        first = 2**i // 4 + 1
        end = 2**i // 2
        assert first > last and 4*(end-first+1) >= 2**i
        last = end
    # Scalar comparison in the literature discussion.
    for k in (1, 2, 3, 64, 2**50, 2**150+1):
        a = Q(1, 4*k+1)
        t = 1 - 2*k*a
        assert t >= a and 2*a*t - a*a == a
    print("Rational constants, dyadic windows and scalar comparison passed.")


def dot(a, b):
    return fsum(x*y for x, y in zip(a, b))


def subtract(a, b):
    return [x-y for x, y in zip(a, b)]


def simulate(K):
    n = K.bit_length() - 1
    u = [2.0**(-i) for i in range(1, n+1)]
    theta = [sqrt(a) for a in u]
    rho = [sqrt(1-a) for a in u]
    eta, delta = 1/K, n/(1000*M*K)
    # Index 0 is e. In plane i the unit X axis is theta_i*q_i-rho_i*t_i
    # and the unit Y axis is t_i. Compute g in ambient coordinates first.
    x, y = [0.]*(n+1), [0.] + [1.]*n

    def ambient():
        wq = [t*a for t, a in zip(theta, x[1:])]
        wt = [b-r*a for r, a, b in zip(rho, x[1:], y[1:])]
        return x[0]+y[0], wq, wt

    def evaluate(first_block):
        we, wq, wt = ambient()

        def residual(lam):
            return (we + fsum(lam),
                    [q-t*l for q, t, l in zip(wq, theta, lam)],
                    [v+2*l for v, l in zip(wt, lam)])

        # Projected gradient for (1) with step 1/M, independent of (8).
        # The contraction factor is at most (n+5)/M at these sizes.
        lam = [0.]*n
        for _ in range(12):
            ge, gq, gt = residual(lam)
            new = [min(a/M, max(0., (t*q-2*v-ge-a/8)/M))
                   for a, t, q, v in zip(u, theta, gq, gt)]
            change = max(map(abs, subtract(new, lam)))
            lam = new
            if change < 1e-20:
                break
        assert change < 1e-18
        ge, gq, gt = residual(lam)
        s = y[0]-x[0]
        v = max(-delta, min(delta, eta*s))
        F = (ge*ge + dot(gq, gq) + dot(gt, gt) + M*dot(lam, lam))/2 + dot(u, lam)/8
        value = (1-eta)*F + v*s - v*v/(2*eta)
        if first_block:
            proj = [ge] + [t*q-r*b for t, r, q, b in zip(theta, rho, gq, gt)]
        else:
            proj = [ge] + gt
        step = [(1-eta)*a for a in proj]
        step[0] += -v if first_block else v
        return value, step, lam, subtract(proj, step)

    Lx = Ly = Db = Dz = H = 0.
    b = u.copy()
    alpha = sqrt(2)
    c = alpha*(2-alpha)
    f0, dx, lx, ex = evaluate(True)
    for k in range(K):
        energy = dot(x, x) + dot(y, y) - alpha*dot(dx, x) + 6*f0
        x = subtract(x, dx)
        f1, dy, ly, ey = evaluate(False)
        assert f1 <= f0 - dot(dx, dx)/2 + 1e-13
        _, wq, wt = ambient()
        for i, (t, r) in enumerate(zip(theta, rho)):
            assert abs(t*(r*wq[i]+t*wt[i])-b[i]) < 1e-13
        y = subtract(y, dy)
        _, wq, _ = ambient()
        for i, (a, t, r) in enumerate(zip(u, theta, rho)):
            z = r*b[i] + (1+r*(2-r))*a*lx[i] + a*ex[i+1]
            assert abs(t*wq[i]-z) < 1e-13
            baseline = a*(1-a)**k
            Db += abs(b[i]-baseline)
            Dz += abs(z-r*baseline)
            b[i] = r*z - 2*a*ly[i] + a*ey[i+1]
        Lx += fsum(lx)
        Ly += fsum(ly)
        H += fsum(map(abs, ex)) + fsum(map(abs, ey))
        f2, dx, lx, ex = evaluate(True)
        assert f2 <= f1 - dot(dy, dy)/2 + 1e-13
        new_energy = dot(x, x) + dot(y, y) - alpha*dot(dx, x) + 6*f2
        D = max(f0-f2, 0)
        assert new_energy-energy <= -2*alpha*f2+c*sqrt(D*energy)-3*D+1e-12
        f0 = f2
    assert H <= (eta*sqrt(2*K*(n+1)*n)+2*K*delta)/(1-eta) + 1e-12
    assert max(Db, Dz) <= 2*(Lx+Ly)+H+1e-12
    assert M*Lx <= n+Dz+20*Ly+48*H+1e-12
    assert M*Ly <= 2*Db+21*Lx+48*H+1e-12
    assert (M+6)*Lx >= n/20-Dz-3*H-1e-12
    diff = y[0]-x[0]
    assert diff >= 2*(Lx-Ly-H)-1e-12
    print(f"K={K:5d} n={n:2d} M*Lx/n={M*Lx/n:.5f} M*Ly/n={M*Ly/n:.5f}"
          f" M*diff/n={M*diff/n:.5f} K*f_normalized={K*f0/n:.6g}")


def multiply(a, b):
    columns = list(zip(*b))
    return [[dot(row, col) for col in columns] for row in a]


def gram_complement(a, bound=1.):
    # bound*I - a a^T
    return [[(bound if i == j else 0.) - dot(row, other)
             for j, other in enumerate(a)] for i, row in enumerate(a)]


def positive_definite(a):
    # Cholesky test for the operator norm bound with a small tolerance.
    L = [[0.]*len(a) for _ in a]
    for i, row in enumerate(a):
        for j in range(i+1):
            pivot = row[j] - dot(L[i], L[j])
            if j == i:
                if pivot <= 0:
                    return False
                L[i][j] = sqrt(pivot)
            else:
                L[i][j] = pivot/L[j][j]
    return True


def quadratics():
    rng = Random(31241)

    def contraction(size):
        a = [[rng.gauss(0, 1) for _ in range(size-1)] for _ in range(size)]
        # Bracket the squared spectral norm starting with the Frobenius bound.
        lo, hi = 0., fsum(dot(row, row) for row in a)
        for _ in range(40):
            mid = (lo+hi)/2
            if positive_definite(gram_complement(a, mid)):
                hi = mid
            else:
                lo = mid
        return [[v/sqrt(hi) for v in row] for row in a]

    for k in (1, 2, 3, 10, 64, 1024):
        s = 1-1/(2*k)
        target = (1-s)*s**(2*k-1)/2
        for size in (2, 3, 5, 10):
            if size == 2:
                U, V = [[1.], [0.]], [[sqrt(s)], [sqrt(1-s)]]
            else:
                U, V = contraction(size), contraction(size)
            power = multiply(gram_complement(V), gram_complement(U))
            C = [a+b for a, b in zip(U, V)]
            exponent = k
            while exponent:
                if exponent & 1:
                    C = multiply(power, C)
                exponent //= 2
                if exponent:
                    power = multiply(power, power)
            assert positive_definite(gram_complement(C, 2*(target+1e-12)))
            if size == 2:
                assert abs(fsum(row[1]**2 for row in C)/2-target) < 1e-12
    print("Quadratic norm bounds and attainment passed.")


if __name__ == "__main__":
    constants()
    quadratics()
    for K in (2, 3, 4, 8, 15, 16, 63, 128, 512, 1024, 4097, 8192):
        simulate(K)
