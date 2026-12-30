"""Independent audit of PROOF_NOTE.md. Run with Python 3, standard library only."""
from cmath import exp as cexp
from itertools import product
from math import cos, exp, expm1, fsum, log, log1p, pi, prod, sin, sqrt, tanh


def small_matrices():
    worst_inverse = worst_gram = 0.0
    count = 0
    for n in (3, 5, 7, 9):
        # A negative lift cuts through the usual coordinates at zero.
        grid = list(range(-n // 3, -n // 3 + n))
        for mask in range(1, (1 << n) - 1):
            selected = [j for t, j in enumerate(grid) if mask & (1 << t)]
            for h in (.25, .5, .75):
                def fourier(j, k):
                    shift = h / 2 if j in selected else -h / 2
                    return cexp(2j * pi * (j + shift) * k / n) / sqrt(n)

                F = [[fourier(j, k) for k in range(n)] for j in grid]
                C = [[sin(pi*h) / (n*sin(pi*(i-j+h)/n))
                      for j in selected] for i in selected]

                def weight(i, shift):
                    ratios = [sin(pi*(i-j+shift)/n) / sin(pi*(i-j)/n)
                              for j in selected if j != i]
                    return n*sin(pi*h/n) / sin(pi*h) * prod(ratios)

                P = [weight(i, h) for i in selected]
                Q = [weight(i, -h) for i in selected]
                assert min(P + Q) > 0
                for a, i in enumerate(selected):
                    for b, j in enumerate(selected):
                        inverse_product = Q[a]*fsum(C[t][a]*P[t]*C[t][b]
                                                    for t in range(len(P)))
                        worst_inverse = max(worst_inverse, abs(inverse_product-(a == b)))
                        # G = F F*. The selected block of 2G-G^2 must equal
                        # C C^T in the row phase gauge, including its unit modes.
                        fi, fj = F[i-grid[0]], F[j-grid[0]]
                        def dot(u, v):
                            return sum(x*y.conjugate() for x, y in zip(u, v))
                        gram_poly = 2*dot(fi, fj) - sum(dot(fi, row)*dot(row, fj) for row in F)
                        phase = cexp(-1j*pi*(i-j)/n)
                        expected = phase * fsum(x*y for x, y in zip(C[a], C[b]))
                        worst_gram = max(worst_gram, abs(gram_poly-expected))
                count += 1
    assert max(worst_inverse, worst_gram) < 3e-13
    print(f"{count} mixed grids: inverse error {worst_inverse:.2e}, Gram error {worst_gram:.2e}")


def log_sine(n, m):
    m %= n
    return log(sin(pi*(min(m, n-m)/n)))


def log_weight_bounds(n, gaps, index, shift):
    """Bound the finite complementary product without approximating its integral.

    For g(m)=log(sin(pi*m/n)), concavity brackets (g(m+t)-g(m))/t
    between the slopes on [m,m+1] and [m-1,m] for |t|<=1. Summing
    on each gap telescopes both bounds. Sample indices avoid the poles.
    """
    ranges = []
    for first, stop in gaps:
        low = (index-stop+1) % n
        high = (index-first) % n
        assert 1 < low <= high < n-1
        forward = log_sine(n, high+1) - log_sine(n, low)
        backward = log_sine(n, high) - log_sine(n, low-1)
        ranges.append(sorted((-shift*forward, -shift*backward)))
    return tuple(map(fsum, zip(*ranges)))


def check_weight_bounds():
    # Grid-aligned endpoints and one wrap-around gap. Evaluate the original
    # selected-set product, while the two bounds use only gap endpoints.
    n = 255
    blocks = [(-31, 24), (28, 99), (146, 177)]
    gaps = [(24, 28), (99, 146), (177, 224)]
    selected = [k for first, stop in blocks for k in range(first, stop)]
    checks = 0
    for first, stop in blocks:
        for i in range(first+1, stop-1):
            for h, sign in product((.25, .5, .75), (-1, 1)):
                shift = sign*h
                direct = log(n*sin(pi*h/n)/sin(pi*h)) + fsum(
                    log(sin(pi*((i-k+shift)/n))/sin(pi*((i-k)/n)))
                    for k in selected if k != i)
                low, high = log_weight_bounds(n, gaps, i, shift)
                assert low-2e-13 <= direct <= high+2e-13
                checks += 1
    print(f"{checks} independently computed log weights inside concavity bounds")


def log_kernel_samples(bits, tau):
    n = (1 << bits) + 1
    h = .5 + tau/log(n)
    # Unequal lengths, a block crossing zero, and both half-open conventions.
    numerators = [(-6, 3), (6, 13), (17, 22)]
    den = 32
    arcs = [(a/den, b/den) for a, b in numerators]
    blocks = [((a*n)//den+1, (b*n)//den+1) if p == 1
              else (-((-a*n)//den), -((-b*n)//den))
              for p, (a, b) in enumerate(numerators)]
    starts, stops = zip(*blocks)
    gaps = list(zip(stops, starts[1:] + (starts[0]+n,)))

    left, right = zip(*arcs)
    def residue(t, zeros, poles):
        return prod(abs(sin(pi*(t-z))) for z in zeros) / prod(
            abs(sin(pi*(t-p))) for p in poles if p != t)
    O = [[sqrt(residue(a, right, left)*residue(b, left, right))/sin(pi*(b-a))
          for b in right] for a in left]
    for i, j in product(range(len(arcs)), repeat=2):
        assert abs(fsum(row[i]*row[j] for row in O) - (i == j)) < 2e-14

    cells = {}
    for p, (start, stop) in enumerate(blocks):
        for quarter in (-3, -1, 1, 3):
            # For n=2^bits+1, floor(n^(1-|x|)) is this exact integer.
            d = 1 << (bits*(4-abs(quarter))//4)
            assert d <= n*3//(10*den)
            i = start+d-1 if quarter > 0 else stop-d
            cells[p, quarter/4] = (i, d, log_weight_bounds(n, gaps, i, h),
                                   log_weight_bounds(n, gaps, i, -h))

    worst = width = 0.
    for (p, x), (q, y) in product(cells, repeat=2):
        if abs(x) == abs(y):
            continue
        j, d, _, Q = cells[p, x]
        i, e, P, _ = cells[q, y]
        if x*y > 0 and p == q:
            assert abs(d.bit_length() - e.bit_length()) >= 2
        # Subtract exact integers before converting a difference to float.
        denom = sin(pi*((i-j+h)/n))
        scale = (log(sin(pi*h)) - log(n) - log(abs(denom))
                 - .5*(log(log1p(1/d)) + log(log1p(1/e))))
        bounds = [exp(scale+lp+lq) * (1 if denom > 0 else -1)
                  for lp, lq in zip(P, Q)]
        coefficient = O[p][q] if y < 0 < x else float(p == q and y < x and x*y > 0)
        expected = coefficient * exp(tau*(x-y))/pi
        width = max(width, abs(bounds[1]-bounds[0]))
        worst = max(worst, *(abs(z-expected) for z in bounds))
    return worst, width


def continuum_check():
    # Integrating the ODE for a cellwise constant input gives the right-end
    # value u_j = a*u_(j-1) + b*f_j. Its inverse is bidiagonal. Sturm counts
    # for the tridiagonal Gram bracket eigenvalues without using Volterra modes.
    cells = 8192
    dx = 2/cells
    cases = [(0., k, ((2*k-1)*pi/4)**2) for k in (1, 2, 5)]
    cases += [(.5, 1, .25), (1/tanh(2), 1, 1/tanh(2)**2-1)]
    for k, w in [(1, 3*pi/8), (2, 7*pi/8)]:
        tau = w*cos(2*w)/sin(2*w)
        cases.append((tau, k, tau*tau+w*w))
    for tau, k, eigenvalue in cases:
        a = exp(tau*dx)
        b = expm1(tau*dx)/tau if tau else dx
        def count_below(z):
            pivot = 1 + a*a - b*b*z
            count = int(pivot < 0)
            for i in range(1, cells):
                diagonal = 1 if i == cells-1 else 1 + a*a
                pivot = diagonal - b*b*z - a*a/pivot
                count += pivot < 0
            return count
        tolerance = .001
        assert count_below(eigenvalue*(1-tolerance)) == k-1
        assert count_below(eigenvalue*(1+tolerance)) == k
    print(f"{len(cases)} ordered continuum modes bracketed, including the Robin transition")


if __name__ == "__main__":
    small_matrices()
    check_weight_bounds()
    continuum_check()
    for bits in (32, 128, 512):
        results = [log_kernel_samples(bits, t/4) for t in range(-4, 5)]
        error = max(e for e, _ in results)
        width = max(w for _, w in results)
        width_text = f"{width:.2g}" if width else "unresolved in double precision"
        print(f"n=2^{bits}+1: maximum sampled kernel error {error:.6g}, bound width {width_text}")
        # Finite-sample regression thresholds, not rates claimed by the theorem.
        assert error < {32: .3, 128: .08, 512: .02}[bits]
