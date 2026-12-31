"""Run with python -S verify/check_main.py (standard library only).

Exact rational tests of Lemma 5, finite amplifier tests, and an independent
second-variation check for explicit projections and equal-area test sets.
These checks do not enter the proof.
"""
from fractions import Fraction
from itertools import accumulate, product
from math import comb, cos, exp, factorial, fsum, pi, sin, sqrt
from random import Random


def weights():
    cases = 0
    for n in (2, 3, 5, 10, 25, 50):
        for s in (Fraction(1, 200), Fraction(2, 3), Fraction(n - 1),
                  Fraction(n), Fraction(n + 1), Fraction(1000)):
            # Drop the common exp(-s), which cancels out of H_k / q_{N-1}.
            q = [Fraction(1)]
            for i in range(1, n + 4 * n + 1):
                q.append(q[-1] * s / i)
            pref = [Fraction(0)]
            for qi in q:
                pref.append(pref[-1] + qi)
            for k in sorted({1, 2, 3, n - 1, n, n + 1, 2 * n, 4 * n}):
                ratio = sum(q[j] * q[j + k] /
                            (pref[j + k + 1] - pref[j + 1])
                            for j in range(max(n - k, 0), n)) / q[n - 1]
                if k == 1:
                    assert ratio == 1
                else:
                    assert 0 < ratio < 1, (n, s, k, ratio)
                cases += 1
    print("Exact rational frequency checks:", cases)


def amplifier(x, g, dim):
    """Top left dim x dim block for input supported on the first len(x) modes."""
    out = [[0j] * dim for _ in range(dim)]
    for shift in range(dim):
        width = min(len(x), dim - shift)
        c = [sqrt(comb(j + shift, shift) * (1 - 1 / g)**shift
                  / g**(j + 1)) for j in range(width)]
        for i, j in product(range(width), repeat=2):
            out[shift+i][shift+j] += c[i] * c[j] * x[i][j]
    return out


def kernel(z, dim):
    """Here z is in units of sqrt(pi) times the paper coordinate."""
    values = [exp(-abs(z)**2 / 2)]
    for j in range(1, dim):
        values.append(values[-1] * z.conjugate() / sqrt(j))
    return values


def kernel_entry(x, z, w):
    a, b = kernel(z, len(x)), kernel(w, len(x))
    return sum(bi.conjugate() * sum(u * v for u, v in zip(row, a))
               for bi, row in zip(b, x))


def q_squared_integral(x):
    # Integrate Q_X^2 by angular orthogonality and the gamma integral.
    total = 0j
    for i, j, k in product(range(len(x)), repeat=3):
        ell = i + k - j
        if 0 <= ell < len(x):
            total += (x[i][j] * x[k][ell] * factorial(i + k)
                      / (2**(i + k + 1) * sqrt(factorial(i) * factorial(j)
                                               * factorial(k) * factorial(ell))))
    assert abs(total.imag) < 1e-12
    return total.real


def rotated_input(spec, rng):
    # Unitary rotations of the pairs (j,j+4) preserve the input spectrum.
    # The amplifier preserves diagonal offsets, leaving four tridiagonal blocks.
    x = [[0j] * 8 for _ in range(8)]
    padded = spec + [0.] * (8 - len(spec))
    for j in range(4):
        a, b = padded[j], padded[j+4]
        angle, phase = rng.random() * pi / 2, rng.random() * 2 * pi
        c, s = cos(angle), sin(angle)
        x[j][j] = a*c*c + b*s*s
        x[j+4][j+4] = a*s*s + b*c*c
        x[j][j+4] = (a-b) * c*s * complex(cos(phase), sin(phase))
        x[j+4][j] = x[j][j+4].conjugate()
    return x


def eigenvalues(a):
    # Bisect each eigenvalue using the negative pivot count of A - tI.
    # The trace bound 8 on these positive matrices brackets the spectrum.
    results = []
    for start in range(4):
        indices = range(start, len(a), 4)
        diag = [a[i][i].real for i in indices]
        off2 = [abs(a[i][i-4])**2 for i in indices[1:]]
        for j in range(len(diag)):
            lo, hi = -1., 9.
            for _ in range(60):
                t = (lo + hi) / 2
                pivot = diag[0] - t
                count = int(pivot <= 0)
                for d, e in zip(diag[1:], off2):
                    pivot = d - t - e / (pivot or -1e-200)
                    count += pivot <= 0
                if count <= j:
                    lo = t
                else:
                    hi = t
            results.append((lo + hi) / 2)
    return sorted(results, reverse=True)


def spectral_tests():
    rng = Random(20261229)
    dim = 110
    cases = 0
    for n in (2, 4, 7):
        for spec in ([1.] * n, [1 - .9*i/(n-1) for i in range(n)]):
            x = rotated_input(spec, rng)
            assert max(abs(u-v) for u, v in zip(eigenvalues(x), spec + [0.]*(8-n))) < 1e-13
            q2 = q_squared_integral(x)
            for g in (1.01, 1.5, 2., 3.):
                a = amplifier(x, g, dim)
                vals = eigenvalues(a)
                passive = [sum(comb(i, j) * (1 / g)**(j + 1)
                               * (1 - 1 / g)**(i-j) * spec[j]
                               for j in range(min(i + 1, n)))
                           for i in range(dim)]
                assert all(u + 1e-12 >= v for u, v in zip(passive, passive[1:]))
                assert max(accumulate(u-v for u, v in zip(vals, passive))) < 2e-12
                # Account for the trace outside the finite compression.
                lost = fsum(spec) - fsum(vals)
                assert -1e-12 < lost < 1e-8
                moment = fsum(v*v for v in vals)
                assert abs(moment - fsum(abs(v)**2 for row in a for v in row)) < 1e-12
                variance = g * moment - q2
                assert -1e-8 < variance < q2 / (g - 1) + 1e-12
                z, w = 0.7 - 0.32j, -0.5 + 0.06j
                lhs = abs(g * kernel_entry(a, z, w))**2
                rhs = (exp(-(1 - 1 / g) * abs(z - w)**2)
                       * abs(kernel_entry(x, z / sqrt(g), w / sqrt(g)))**2)
                assert abs(lhs - rhs) < 1e-12
                cases += 1
    print("Amplifier spectrum, kernel and second moment checks:", cases)


def second_variation():
    # Rotate e_j to cos(h)e_j + sin(h)e_{j+k}. Integrate its density
    # and the other unchanged modes over t < s + h * 2 sqrt(q_j q_{j+k})
    # cos(k theta)/q_{N-1}. This has the optimal first-order displacement.
    theta = [i * 2 * pi / 64 for i in range(64)]
    for n, s, j, k in ((2, 1.3, 1, 1), (2, 1.3, 0, 2), (3, 2., 2, 4),
                       (5, 5.2, 3, 2), (8, 8., 1, 9)):
        def q(i, t):
            return exp(-t) * t**i / factorial(i)

        m = j + k
        coeff = (sum(q(i, s) for i in range(j + 1, m + 1))
                 - q(j, s) * q(m, s) / q(n - 1, s))
        amplitude = 2 * sqrt(q(j, s) * q(m, s)) / q(n-1, s)

        def integral(h):
            c, b = cos(h), sin(h)
            # Use t = x^2 to smooth the odd harmonics at the origin.
            # Integrate in x by composite Simpson quadrature on each ray.
            rays = []
            for angle in theta:
                phase = complex(cos(k * angle), sin(k * angle))
                step = sqrt(s + h * amplitude * phase.real) / 256
                samples = []
                for r in range(257):
                    x = r * step
                    t = x * x
                    density = sum(q(i, t) for i in range(n) if i != j)
                    density += abs(c * sqrt(q(j, t)) + b * phase * sqrt(q(m, t)))**2
                    weight = 1 if r in (0, 256) else 4 if r % 2 else 2
                    samples.append(weight * 2 * x * density)
                rays.append(fsum(samples) * step / 3)
            return fsum(rays) / len(rays)

        base = integral(0.)

        def estimate(h):
            return (base - (integral(h) + integral(-h)) / 2) / h**2

        observed = (4 * estimate(0.002) - estimate(0.004)) / 3
        assert abs(observed - coeff) < 2e-8, (observed, coeff)
        print(f"N={n}, s={s}, j={j}, k={k}: predicted {coeff:.9f}, "
              f"quadrature {observed:.9f}")


if __name__ == "__main__":
    weights()
    spectral_tests()
    second_variation()
