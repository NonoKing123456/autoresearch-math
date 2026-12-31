"""Independent, standard-library checks. Run with python verify/audit_a_check.py.

Use binomial Laurent symbols, for which the full-line resolvent is explicit.
On the path a Dirichlet interval gives a lower bound computable at exponentially
large N without forming a matrix or subtracting nearly equal norms.
"""
import cmath
import math
import random


def cholesky(matrix):
    lower = []
    for i, row in enumerate(matrix):
        v = []
        for j in range(i):
            product = sum(a * b.conjugate() for a, b in zip(v, lower[j][:j]))
            v.append((row[j] - product) / lower[j][j])
        v.append(math.sqrt(row[i].real - math.fsum(abs(a)**2 for a in v)))
        lower.append(v)
    return lower


def quadratic(lower, b):
    y = []
    for row, rhs in zip(lower, b):
        y.append((rhs - sum(a*v for a, v in zip(row, y))) / row[-1])
    return math.fsum(abs(v)**2 for v in y)


def full_q(s, c, k, phase, b):
    # Fourier series of 1/(s^2 + 2|c|^2(1-cos(k(theta-phase)))).
    scale = math.hypot(s, 2*abs(c))
    radius = (2*abs(c)/(s+scale))**2
    coeff = sum(v*w.conjugate()*cmath.exp(1j*(i-j)*phase)*radius**(abs(i-j)//k)
                for i, v in b.items() for j, w in b.items() if (i-j) % k == 0)
    return coeff.real / (s*scale)


def finite_test(n, shift, k, c, phase, b):
    indices = range(-2*n, 2*n+1)
    d = {i: max(0, min(1, 2-abs(i)/n)) for i in indices}
    a = {shift: c, shift+k: -c*cmath.exp(-1j*k*phase)}
    rows = [{i-h: d[i]*v*d[i-h] for h, v in a.items() if i-h in d}
            for i in indices]
    gram = [[sum(v*q.get(j, 0).conjugate() for j, v in p.items())
             for q in rows] for p in rows]
    column = [b.get(i, 0) for i in indices]
    commutator = 2*sum(abs(h*v) for h, v in a.items())
    zeros = [phase + math.tau*h/k for h in range(k)]
    lead = sum(abs(sum(v*cmath.exp(1j*i*x) for i, v in b.items()))**2
               for x in zeros)/(2*k*abs(c))
    assert lead > 0
    tiny = 1e-10*abs(c)
    assert math.isclose(tiny*full_q(tiny, c, k, phase, b), lead, rel_tol=1e-7)

    for s in (0.15/n, 1/n, 1.0, 9.0):
        h = [[gram[i][j] + (s*s if i == j else 0) for j in range(len(rows))]
             for i in range(len(rows))]
        lower = cholesky(h)
        qn = quadratic(lower, column)
        q = full_q(s, c, k, phase, b)
        assert qn*(1+commutator/(n*s))**2 >= q*(1-2e-10)
        updated = [[v + column[i]*column[j].conjugate()/n for j, v in enumerate(row)]
                   for i, row in enumerate(h)]
        new_lower = cholesky(updated)
        log_ratio = 2*math.fsum(math.log(new[-1]/old[-1])
                                for new, old in zip(new_lower, lower))
        assert math.isclose(log_ratio, math.log1p(qn/n), abs_tol=2e-10)
        if shift > 4*n:
            assert math.isclose(qn, sum(abs(v)**2 for v in b.values())/s**2)

    # Independent quadrature at a scale where a uniform grid resolves the peaks.
    s = 0.19
    def integrand(theta):
        f = sum(v*cmath.exp(1j*h*theta) for h, v in a.items())
        g = sum(v*cmath.exp(1j*h*theta) for h, v in b.items())
        return abs(g)**2/(s*s+abs(f)**2)
    sampled = math.fsum(integrand(math.tau*j/4096) for j in range(4096))/4096
    assert math.isclose(sampled, full_q(s, c, k, phase, b), rel_tol=1e-11)


def path_green(s, n):
    # Central inverse entry on [-N+1,N-1] with zero Dirichlet boundary.
    return math.tanh(2*n*math.asinh(s/2))/(s*math.hypot(2, s))


def check_dirichlet():
    for n in (2, 5, 12):
        size = 2*n-1
        for s in (0.04/n, 1/n, 0.8, 3.2):
            h = [[2+s*s if i == j else int(abs(i-j) == 1) for j in range(size)]
                 for i in range(size)]
            actual = quadratic(cholesky(h), [int(i == n-1) for i in range(size)])
            assert math.isclose(actual, path_green(s, n), rel_tol=2e-13)


def path_scaled_lower(t):
    # Restrict the resolvent variational test to |i| < N. D is 1 there,
    # and D on the output of T* is contractive, so Q_N >= path_green.
    n = math.ceil(math.exp(4/t**2 + 8))
    height = math.log(n)
    panels = math.ceil(48*height)
    dx = height/panels
    def lower_integrand(j):
        # x=log(Ns). z*log(1+c/z) increases in both positive arguments.
        z = math.exp(j*dx)
        left, right = z/n, math.exp((j+1)*dx)/n
        c = math.tanh(2*n*math.asinh(left/2))/math.hypot(2, right)
        return z*math.log1p(c/z)
    gain_times_n = dx*math.fsum(lower_integrand(j) for j in range(panels))/math.pi
    # q_0=q_1=2/pi and sum (d_{j+1}-d_j)^2=2/N. The exact polar
    # test therefore costs 2/(pi*N). Here S/N=(8+1/N^2)/3.
    m = 4/math.pi
    excess_times_n = gain_times_n - 2/math.pi - m/(2*t*t)
    assert excess_times_n > 0
    return excess_times_n/((8+1/n**2)/3 + 1/(2*n**2*t*t))


def main():
    rng = random.Random(56302)
    # First case has b on the boundary of the inner plateau, second has X=0,
    # third cancels just one of the three circle zeros (including the seam).
    cases = [(2, 0, 1, 1, 0, {-1: 1j, 1: 2}),
             (4, 17, 2, 1-0.8j, 0.29, {-2: 1, 0: 2j}),
             (6, -2, 3, 0.3+1j, 0, {0: 1, 1: -1})]
    for _ in range(8):
        n = rng.randrange(3, 9)
        b = {i: complex(rng.uniform(-1, 1), rng.uniform(-1, 1))
             for i in range(-(n//2), n//2+1)}
        cases.append((n, rng.randrange(-8, 9), rng.randrange(1, 5),
                      complex(0.5, rng.uniform(-1, 1)), rng.uniform(-2, 2), b))
    for case in cases:
        finite_test(*case)
    print(f"{len(cases)} Laurent cases passed the resolvent and rank-one checks.")
    check_dirichlet()
    for t in (1.0, 0.6, 0.4, 0.25, 0.16):
        bound = path_scaled_lower(t)
        print(f"path t={t:.2f}, Dirichlet lower estimate for N^2*(gamma-m): {bound:.8f}")


if __name__ == "__main__":
    main()
