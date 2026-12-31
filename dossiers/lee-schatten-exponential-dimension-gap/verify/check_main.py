"""High-precision checks of the trial and changes in its left direction.

Only the Python standard library is required. Compute both trace powers
from the actual matrices, using Decimal throughout.
"""

from decimal import Decimal as Dec, localcontext
from itertools import combinations


def power_sum(matrix, power, tol):
    """Trace power of a real symmetric positive matrix by Jacobi rotations."""
    a = [row[:] for row in matrix]
    indices = range(len(a))
    pairs = list(combinations(indices, 2))
    for _ in range(200):
        i, j = max(pairs, key=lambda pair: abs(a[pair[0]][pair[1]]))
        off = a[i][j]
        if abs(off) < tol:
            values = [a[k][k] for k in indices]
            assert min(values) > -tol
            assert abs(sum(values) - sum(matrix[k][k] for k in indices)) < tol
            return sum(max(value, Dec(0)) ** power for value in values)
        tau = (a[j][j] - a[i][i]) / (2 * off)
        t = Dec(1).copy_sign(tau) / (abs(tau) + (1 + tau*tau).sqrt())
        c = 1 / (1 + t*t).sqrt()
        s = t*c
        for k in indices:
            if k != i and k != j:
                x, y = a[k][i], a[k][j]
                a[k][i] = a[i][k] = c*x - s*y
                a[k][j] = a[j][k] = s*x + c*y
        a[i][i] -= t*off
        a[j][j] += t*off
        a[i][j] = a[j][i] = Dec(0)
    raise ArithmeticError("Jacobi iteration did not converge")


def dot(u, v):
    return sum(a*b for a, b in zip(u, v))


def check(p_string):
    with localcontext() as ctx:
        p = Dec(p_string)
        q = int(p / (2 - p))
        assert q * (2 - p) == p
        ctx.prec = 80 + q
        tol = Dec(10) ** (10 - ctx.prec)
        return evaluate(p, q, tol)


def evaluate(p, q, tol):
    r = 1 + Dec(2).sqrt()
    D = (r / 2).sqrt()
    h0 = r * (r + 1) / (2 * (D**2 * r**2 - r))
    target = (r * (r + 1))**2 / (8 * D * (r**2 + 1) * (D**2 * r**2 - r))

    def derivative(x):
        return x / (x + 1) + 1 / (1 + x**(-q)) - 2 / (1 + x**(-p))

    # Secant iteration for the stationary point near r.
    prev, x = r, r + 1
    for _ in range(30):
        fx = derivative(x)
        if abs(fx) < tol:
            break
        prev, x = x, x - fx * (x - prev) / (fx - derivative(prev))
    assert 2 < x < 4 and abs(derivative(x)) < tol
    t = (x**(-q)).sqrt()
    assert tol / t**4 < Dec('1e-50')
    base = (x + 1).sqrt() * (x**q + 1)**(Dec(1)/(2*q)) / (x**p + 1)**(1/p)
    a = (x + 1) / 2
    left, right = (1 + t*t).sqrt(), (x + 1).sqrt()
    u, ub = [1/left, t/left, 0], [1/left, -t/left, 0]
    v, vb = [x.sqrt()/right, 1/right, 0], [x.sqrt()/right, -1/right, 0]
    z0 = [-u[1], u[0], 0]
    w0 = [-v[1], v[0], 0]
    idx = range(3)
    N = [[a*(u[i]*v[j] + ub[i]*vb[j]) for j in idx] for i in idx]
    H = [[a*(v[i]*v[j] + vb[i]*vb[j]) for j in idx] for i in idx]

    def scaled_gain(k, d, alpha, phase):
        h, delta = k * t*t, d * t
        # The phases 1, -1 and i have integral real and imaginary parts.
        re, im = int(phase.real), int(phase.imag)
        z = [alpha*re*b for b in z0]
        z[2] = (1 - alpha**2).sqrt()
        zi = [alpha*im*b for b in z0]
        w = [delta*w0[0], delta*w0[1], (1 - delta**2).sqrt()]
        assert abs(dot(z, u)) + abs(dot(zi, u)) < tol
        assert abs(dot(w, v)) < tol
        assert abs(dot(z, z) + dot(zi, zi) - 1) < tol
        M = [[N[i][j] + h*z[i]*w[j] for j in idx] for i in idx]
        G = [[H[i][j] + h*w[i]*w[j] for j in idx] for i in idx]
        if im:
            # Represent X+iY on real coordinates by [[X,-Y],[Y,X]].
            # This repeats each singular value twice.
            Y = [[h*zi[i]*w[j] for j in idx] for i in idx]
            M = ([M[i] + [-b for b in Y[i]] for i in idx]
                 + [Y[i] + M[i] for i in idx])
        gram = [[dot(row, other) for other in M] for row in M]
        num = power_sum(gram, p/2, tol) / (2 if im else 1)
        ratio = (num / power_sum(G, p, tol))**(1/p)
        return (ratio - base) / t**4

    assert abs(scaled_gain(0, 0, Dec(1), 1)) < Dec('1e-45')
    gain = scaled_gain(h0, r.sqrt(), Dec(1), 1)
    assert gain > 0
    worst = Dec('-Infinity')
    for value, phase in [('0', 1), ('0.5', 1), ('0.9', 1),
                         ('1', 1j), ('1', -1), ('1', 1)]:
        alpha = Dec(value)
        for k, d in [(h0, r.sqrt()), (h0 / 2, alpha * r.sqrt()), (h0, 0)]:
            model = (2 * r.sqrt() * (r + 1) * alpha * int(phase.real) * k * d
                     - (r + 1) * k * d**2
                     + (r * alpha**2 + r**2 * (1 - alpha**2) - D**2 * r**2) * k**2)
            model /= 2 * D * (r**2 + 1)
            assert model < target + Dec('1e-45')
            worst = max(worst, scaled_gain(k, d, alpha, phase) - model)
    print(p, *(format(value, '.12g') for value in (x, gain, target, worst)))
    return abs(gain - target), worst


if __name__ == "__main__":
    print("p  x_p  trial_gain/t^4  limit  max_sampled_excess_over_limit_model")
    results = [check(p) for p in ("1.90", "1.95", "1.98", "1.99", "1.995")]
    assert all(b[0] < a[0] for a, b in zip(results, results[1:]))
    assert results[-1][0] < Dec("0.003")
    assert results[-1][1] < Dec("0.01")
