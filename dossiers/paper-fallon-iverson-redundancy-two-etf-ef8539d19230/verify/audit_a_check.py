"""Independent audit from nine spectral energies. Run with python -I -S."""
from decimal import Decimal as D, localcontext


def complement(value):
    return (1 - value * value).sqrt()


def norm2(vector):
    return sum(value * value for value in vector)


def add_scaled(left, factor, right):
    return tuple(x + factor * y for x, y in zip(left, right))


def spectral_data(m, s, a, f, c, h, C, H, v, w, T, x, z):
    """Use real triples (A, Re B, Im B) to evaluate each second-factor mode."""
    b, g = complement(a), complement(f)
    px, pt, pz = (complement(s * value) for value in (x, T, z))
    n = m.sqrt()
    target = 2 * m - s * s
    data = []
    for j, e in ((m - 1, 0), (-1, n), (-1, -n)):
        M = c*j + h*e, v[0] + C*j + H[0]*e, v[1] + H[1]*e
        P = x + T*(a*j + b*e), 0, z*(g*j + f*e)
        U = px + pt*(a*j + b*e), w[0] + pz*(f*j - g*e), w[1]
        constant = norm2(add_scaled(tuple(s*b0 for b0 in M), 1-s*s, P)) - target
        X = add_scaled(M, -s, P)
        signed = tuple(s*b0 for b0 in X)
        plus = norm2(add_scaled(signed, 1, U)) - target
        minus = norm2(add_scaled(signed, -1, U)) - target
        # The odd difference at s=0 is recovered by polarization.
        G = ((plus-minus)/(4*s) if s else
             (norm2(add_scaled(X, 1, U)) - norm2(add_scaled(X, -1, U)))/4)
        data.append((constant, plus, minus, G))
    W, plus, minus, G = zip(*data)
    F = [(p + n0)/2 for p, n0 in zip(plus, minus)]
    return W, F, G, [entry for row in data for entry in row[:3]]


def large_case(t, k, variables):
    alpha, beta, ell, u, y, T, x, delta = variables
    r = t*t
    m, s = 1/r**2, k*r
    h = 1/D(5).sqrt()
    w = 1-r*ell, t*(ell*(2-r*ell)).sqrt()
    W, F, G, nine = spectral_data(
        m, s, r*alpha, r*beta, 2*h, h, 0, (u, complement(u)),
        (y, complement(y)), w, T, x, r*delta)
    rows = (r**3*G[0], r*r*F[0], (F[1]-F[2])/4,
            r*r*(G[1]+G[2])/2, r*(G[1]-G[2])/2,
            r*r*(W[1]+W[2])/2, r*(W[1]-W[2])/4, r*r*W[0])
    return rows, nine


def fixed_case(m, s, variables):
    a, f, c, C, y, xi, lam, omega = variables
    n = m.sqrt()
    T = (2*m/omega).sqrt()
    W, F, G, nine = spectral_data(
        m, s, a, f, c, complement(c), C, (complement(C), 0),
        (y, complement(y)), (1, 0), T, T*xi, T*lam.sqrt())
    wav = (W[1]+W[2])/2
    rows = (F[0], (F[1]-F[2])/(2*n), G[0], (G[1]+G[2])/2,
            (G[1]-G[2])/(2*n), (W[1]-W[2])/(4*n*complement(a)*T*T),
            (W[0]-wav)/(m*T*T), wav/(T*T))
    return rows, nine


def jacobian(fun, point):
    step = D("1e-20")
    columns = []
    for i in range(len(point)):
        left, right = list(point), list(point)
        left[i] -= step
        right[i] += step
        columns.append([(a-b)/(2*step) for a,b in zip(fun(right)[0], fun(left)[0])])
    return list(zip(*columns))


def solve(matrix, rhs):
    """Partial-pivot elimination returns both the Newton step and determinant."""
    rows = [list(row) + [v] for row,v in zip(matrix, rhs)]
    det = D(1)
    for i in range(len(rows)):
        j = max(range(i, len(rows)), key=lambda j: abs(rows[j][i]))
        if i != j:
            rows[i], rows[j] = rows[j], rows[i]
            det = -det
        pivot = rows[i][i]
        det *= pivot
        rows[i] = [v/pivot for v in rows[i]]
        for j in range(len(rows)):
            if j != i:
                rows[j] = add_scaled(rows[j], -rows[j][i], rows[i])
    return [row[-1] for row in rows], det


def require_small(values, tol, label):
    error = max(abs(v) for v in values)
    if error > D(tol):
        raise AssertionError(f"{label} error {error}")


def check_root(fun, initial, m):
    point = initial
    for _ in range(10):
        residuals, nine = fun(point)
        if max(map(abs, residuals)) < D("1e-38"):
            require_small([v/(2*m) for v in nine], "1e-35", "all nine modes")
            return
        correction, _ = solve(jacobian(fun, point), residuals)
        point = add_scaled(point, -1, correction)
    raise AssertionError("Newton iteration failed")


def test_large():
    h = 1/D(5).sqrt()
    c = 2*h
    for k in map(D, ("0", "1e-20", "0.61", "1")):
        R = (2-k*k*c*c).sqrt()
        point = (D(0), -R, R, h, D(0), D(2).sqrt(), D(0), R)
        for t in map(D, ("-1e-8", "1e-8")):
            def fun(v):
                return large_case(t, k, v)
            require_small(fun(point)[0], "1e-7", "limiting zero")
            _, det = solve(jacobian(fun, point), [D(0)]*8)
            require_small([det/(-16*c*R*R)-1], "1e-6", "limiting determinant")
            # At the base zero a sign error multiplying a vanishing term can hide.
            probe = tuple(map(D, (".21", "-.76", "1.12", ".34", "-.13",
                                  "1.28", ".31", "1.46")))
            alpha, beta, ell, u, y, T, x, delta = probe
            expected = (c*alpha, alpha**2+beta**2+(k*c)**2-2,
                        beta-alpha+ell, h-u, h+u-c-y, T*T-2, T*x,
                        (k*c+T*alpha)**2+delta*delta-2)
            require_small(add_scaled(fun(probe)[0], -1, expected),
                          "1e-7", "off-root limiting rows")
        # Follow a finite perturbation and check even the omitted trace mode.
        t = D("0.015")
        check_root(lambda v: large_case(t, k, v), point, 1/t**4)


def test_fixed():
    for m in map(D, (3, 7, 27, 128, 1023)):
        n = m.sqrt()
        a = 1/(1+n)
        b = complement(a)
        c = ((1-a)/2).sqrt()
        lam = (b*b-m*a*a)/((m-2)*b*b+a*a)
        point = (a, a, c, -c, D(0), a*(1+lam), lam, (m+lam)*(b*b+lam*a*a))
        zero = lambda v: fixed_case(m, D(0), v)
        require_small(zero(point)[0], "1e-90", "fixed base point")
        matrix = jacobian(zero, point)
        require_small(matrix[0][2:] + matrix[1][2:] +
                      tuple(v for row in matrix[2:5] for v in row[5:]),
                      "1e-80", "upper blocks")
        solve(matrix, [D(0)]*8)
        for s in map(D, ("-0.0001", "0.0001")):
            check_root(lambda v: fixed_case(m, s, v), point, m)


if __name__ == "__main__":
    with localcontext() as ctx:
        ctx.prec = 150
        test_large()
        test_fixed()
    print("PASS: nine spectral energies, signed limits, four ratios and five fixed orders")
