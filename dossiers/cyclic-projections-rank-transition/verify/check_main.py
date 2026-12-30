"""Standard-library checks for PROOF_NOTE.md. Run with python -S verify/check_main.py."""

from math import asin, atan, cos, fsum, log1p, pi, sin, sqrt


def bisect(fun, lo, hi):
    positive = fun(lo) > 0
    assert (fun(hi) > 0) != positive
    for _ in range(55):
        mid = (lo + hi) / 2
        if (fun(mid) > 0) == positive:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def continuum():
    # sin(theta) = sqrt(m) sin(u), dx/du = 1/(q cos(theta)).
    count = 2048
    du = pi / count
    angles = [(i + 0.5) * du - pi/2 for i in range(count)]
    squares = [sin(u)**2 for u in angles]

    def imbalance(m):
        return fsum((1 - 2*m*s) / sqrt(1 - m*s) for s in squares)

    m = bisect(imbalance, 0, 0.99)
    q = du * fsum(1 / sqrt(1 - m*s) for s in squares)
    lam = q*q / 2

    def profile(u):
        c = sqrt(1 - m*sin(u)**2)
        return 1/(q*c), q*sqrt(m)*cos(u), -2*lam*sqrt(m)*sin(u)*c, c

    samples = [profile(u) for u in angles]
    A = du * fsum(dx*p*p/2 for dx, p, a, c in samples)
    B = du * fsum(dx*(p**4/12 - a*a/24) for dx, p, a, c in samples)
    coeff = []
    for i in range(2*count + 1):
        dx, p, _, c = profile((i*du - pi)/2)
        coeff.append((du*dx, p*p/2 + lam*c*c))

    def shoot(eta):
        # RK4 for (f,f') in the variable u on the entire interval.
        y, v, nodes = 1.0, 0.0, 0
        for i in range(0, 2*count, 2):
            l, vl = coeff[i]
            t, vt = coeff[i+1]
            r, vr = coeff[i+2]
            a, b = l*v, 2*l*(eta-vl)*y
            c, d = t*(v+b/2), 2*t*(eta-vt)*(y+a/2)
            e, f = t*(v+d/2), 2*t*(eta-vt)*(y+c/2)
            g, j = r*(v+f), 2*r*(eta-vr)*(y+e)
            yn = y + (a + 2*c + 2*e + g)/6
            v += (b + 2*d + 2*f + j)/6
            nodes += yn*y < 0
            y = yn
        return v, nodes

    mu = bisect(lambda eta: shoot(eta)[0], -20, -5)
    residual, nodes = shoot(mu)
    assert abs(residual) < 1e-10 and nodes == 2
    assert abs(shoot(lam)[0]) < 1e-9 and abs(shoot(0)[0]) < 1e-9
    return asin(sqrt(m)), lam, A, B, mu


def solve_small(fun, x, y):
    # Newton iteration with a two-column centered difference Jacobian.
    step = 1e-5
    for _ in range(12):
        p, q = fun(x, y)
        if max(abs(p), abs(q)) < 2e-14:
            return x, y

        def column(dx, dy):
            plus, minus = fun(x+dx, y+dy), fun(x-dx, y-dy)
            return [(s-t)/(2*step) for s, t in zip(plus, minus)]

        a, c = column(step, 0)
        b, d = column(0, step)
        det = a*d - b*c
        x -= (p*d - q*b)/det
        y -= (a*q - c*p)/det
    raise AssertionError((x, y, fun(x, y)))


def discrete(n, a, lam):
    h = 1/n

    def shoot(start, L):
        phi, angle, p = [], -start, 0.0
        for _ in range(n):
            phi.append(angle)
            p -= h*L*sin(2*angle)
            angle += atan(h*p)
        return phi, p

    def residual(start, L):
        phi, p = shoot(start, L)
        return p, fsum(cos(t)**2 for t in phi)/n - 0.5

    start, L = solve_small(residual, a, lam)
    phi, _ = shoot(start, L)
    assert max(abs(t+s) for t, s in zip(phi, reversed(phi))) < 2e-12
    delta = [y-x for x, y in zip(phi, phi[1:])]
    energy = -n*fsum(log1p(-2*sin(t/2)**2) for t in delta)
    diag = [L*cos(t)**2 - n*n for t in phi]
    diag[0] += n*n/2
    diag[-1] += n*n/2
    off = [n*n/(2*cos(t)) for t in delta]

    def above(eta):
        # Inertia via scalar LDL^T pivots of T_n - eta I.
        pivot = diag[0] - eta
        total = int(pivot > 0)
        for t, b in zip(diag[1:], off):
            if pivot == 0:
                pivot = -1e-100
            pivot = t - eta - b*b/pivot
            total += pivot > 0
        return total

    tol = 1e-8
    assert [above(t) for t in (L+tol, L-tol, tol, -tol)] == [0, 1, 1, 2]
    nu = bisect(lambda t: above(t) - 2.5, -30, -1)
    assert above(nu-tol) == 3 and above(nu+tol) == 2
    w = [1.0]
    for i, b in enumerate(off):
        prev = off[i-1]*w[i-1] if i else 0
        w.append(((nu-diag[i])*w[i] - prev)/b)
    assert max(abs(x-y) for x, y in zip(w, reversed(w))) < 1e-8
    w = [(x+y)/2 for x, y in zip(w, reversed(w))]
    scale = sqrt(fsum(x*x for x in w)/n)
    w = [x/scale for x in w]
    for vector, eta in ((w, nu), ([cos(t) for t in phi], L), ([sin(t) for t in phi], 0)):
        for i in range(n):
            left = off[i-1]*vector[i-1] if i else 0
            right = off[i]*vector[i+1] if i+1 < n else 0
            assert abs(left + right + (diag[i]-eta)*vector[i]) < 1e-7
    return phi, L, nu, w, energy


def upper(phi, w, d):
    n = len(phi)
    rho = max(0, -2*d)

    def columns(t, u):
        rows = []
        for angle, value in zip(phi, w):
            psi = angle + t*sin(2*angle)
            z = (value + u*cos(angle))/sqrt(1 + u*u/2)
            r = sqrt(1 - rho*z*z)
            rows.append((r*cos(psi), r*sin(psi), z))
        return rows

    def mismatch(t, u):
        rows = columns(t, u)
        return (fsum(x*x for x, y, z in rows)/n - 0.5 - d,
                fsum(x*z for x, y, z in rows)/n)

    rows = columns(*solve_small(mismatch, 0, 0))
    U = [(x, y, sqrt(rho)*z) for x, y, z in rows]
    assert max(abs(x*x+y*y+z*z-1) for x, y, z in U) < 1e-13
    targets = [0.5+d, 0.5-d-rho, rho]
    assert min(targets) >= 0 and max(targets) <= 0.5+d+1e-15
    for i in range(3):
        for j in range(3):
            actual = fsum(v[i]*v[j] for v in U)/n
            assert abs(actual - (targets[i] if i == j else 0)) < 2e-11
    losses = [fsum((x-y)**2 for x, y in zip(r, s))/2 for r, s in zip(U, U[1:])]
    assert max(losses) < 0.5
    return -n*fsum(log1p(-loss) for loss in losses)


def main():
    a, lam, A, B, mu = continuum()
    print(f"A={A:.10f} B={B:.10f} lambda={lam:.10f} mu={mu:.10f}")
    print("  n    n^2(E0-A)    n^2(L-lam)    n^2(nu-mu)   n^4(E0-A-B/n^2)"
          "   max gap/d^2   max n^4 error")
    for n in (24, 33, 48, 65, 96, 129, 192, 257):
        phi, L, nu, w, E0 = discrete(n, a, lam)
        assert n**2 * max(abs(L-lam), abs(nu-mu)) < 50
        assert n**4 * abs(E0-A-B/n**2) < 15
        # Also test the bound (2) at distances independent of the mesh.
        for d in (-0.01, -0.001, 0.001, 0.01):
            low = E0 - L*d + 2*nu*min(0, d)
            gap = upper(phi, w, d) - low
            assert -5e-12 <= gap < 100*d*d, (n, d, gap)
        gaps, errors = [], []
        for tau in (-3, -1, -0.25, 0, 0.25, 1, 3):
            d = tau / n**2
            low = E0 - L * d + 2 * nu * min(0, d)
            high = upper(phi, w, d)
            predicted = A + (B - lam * tau + 2 * mu * min(0, tau)) / n**2
            assert high >= low - 5e-12
            if d:
                gaps.append((high - low) / d**2)
            else:
                assert abs(high - low) < 5e-12
            errors.append(n**4 * max(abs(high - predicted), abs(low - predicted)))
        print(f"{n:3} {n**2*(E0-A):13.7f} {n**2*(L-lam):13.6f}"
              f" {n**2*(nu-mu):13.6f} {n**4*(E0-A-B/n**2):17.6f}"
              f" {max(gaps):13.5f} {max(errors):15.5f}")
        assert max(gaps) < 100 and max(errors) < 500
    print("All checks passed.")


if __name__ == "__main__":
    main()
