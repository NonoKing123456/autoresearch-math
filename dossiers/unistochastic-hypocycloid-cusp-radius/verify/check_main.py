"""Standard-library checks for PROOF_NOTE.md. Run with python3 check_main.py.

Cusp coordinates, eigenpairs and trace errors use 85-digit Decimal arithmetic.
Only the auxiliary Hermitian eigenproblem uses binary floating point.
These are numerical checks, independent of the analytic proof.
"""
import math
import random
from decimal import Decimal as D, getcontext

getcontext().prec = 85
PI = D("3.141592653589793238462643383279502884197169399375105820974944592307816406286208998628034825342")


class Z:
    """Complex arithmetic with Decimal components."""

    __slots__ = ("real", "imag")

    def __init__(self, real, imag=0):
        self.real, self.imag = D(real), D(imag)

    def __complex__(self):
        return complex(float(self.real), float(self.imag))

    def conjugate(self):
        return Z(self.real, -self.imag)

    def norm2(self):
        return self.real**2 + self.imag**2

    def __abs__(self):
        return self.norm2().sqrt()

    def __add__(self, other):
        if isinstance(other, Z):
            return Z(self.real + other.real, self.imag + other.imag)
        return Z(self.real + other, self.imag)

    __radd__ = __add__

    def __neg__(self):
        return Z(-self.real, -self.imag)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        if isinstance(other, Z):
            return Z(self.real * other.real - self.imag * other.imag,
                     self.imag * other.real + self.real * other.imag)
        return Z(self.real * other, self.imag * other)

    __rmul__ = __mul__

    def __truediv__(self, other):
        if isinstance(other, Z):
            return self * other.conjugate() / other.norm2()
        return Z(self.real / other, self.imag / other)

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        result, base = Z(1), self
        while n:
            if n % 2:
                result *= base
            n //= 2
            base *= base
        return result


def cis(x):
    """exp(i*x) for |x| <= 2*pi."""
    term = total = Z(1)
    for k in range(1, 200):
        term = term * Z(0, x) / k
        total += term
        if abs(term) < D("1e-88"):
            return total
    raise ArithmeticError("Taylor series failed to converge")


def width(n, z):
    x = n * (1 - z.real)
    assert 0 < x <= D(1) / n
    k = n - 1
    t = (2 * x / (n * k)).sqrt()
    for _ in range(10):
        p, q = cis(t), cis(k * t)
        f = k * (1 - p.real) + (1 - q.real) - x
        if abs(f) < D("1e-75"):
            assert 0 < t < PI / n
            return k * p.imag - q.imag
        t -= f / (k * (p.imag + q.imag))
    raise ArithmeticError("Boundary residual too large")


def escape(n):
    angle = 2 * PI / n
    root = lam = cis(angle)
    for _ in range(10):
        residual = (2 * lam - 1) * lam**(n - 2) - 1
        if abs(residual) < D("1e-72"):
            break
        lam -= residual / (lam**(n - 3) * (2 * (n - 1) * lam - (n - 2)))
    assert abs((2 * lam - 1) * lam**(n - 2) - 1) < D("1e-70")
    z = lam / root
    ratio = n * z.imag / width(n, z)
    dist = n**3 * abs(z - 1)
    assert ratio > 1 and dist < 40
    assert abs(n * z.imag / angle**3 - 1) < 2 * angle
    if n >= 10000:
        assert abs(ratio - 3 / D(2).sqrt()) < D("0.001")
    print(f"n={n:6}  n^3 distance={dist:.10f}  y/F={ratio:.10f}")


def reference(n, theta, powers):
    # Fourier multipliers with consecutive ratios exp(i theta), exp(i beta), ...
    beta = -theta / (n - 1)
    nu = [Z(1)] + [cis(theta + j * beta) for j in range(n - 1)]
    col = [sum(nu[k] * powers[(j * k) % n] for k in range(n)) / n
           for j in range(n)]
    return [[col[(i - j) % n] for j in range(n)] for i in range(n)]


def rotate_rows(v, i, j, angle, phase):
    rotation = cis(angle)
    c, s = rotation.real, rotation.imag * cis(phase)
    u, w = v[i], v[j]
    v[i] = [c * a + s * b for a, b in zip(u, w)]
    v[j] = [-s.conjugate() * a + c * b for a, b in zip(u, w)]


def cycle_eigenpair(b, powers):
    # g_i = v_i / zeta^i with g_0 = 1. Iterate the cyclic difference equation.
    n = len(b)
    perturbation = [[b[i][j] * powers[(j-i) % n] - int(i == j)
                     for j in range(n)] for i in range(n)]
    g = [Z(1)] * n
    for _ in range(12):
        shifted = g[1:] + g[:1]
        error = [sum(a * x for a, x in zip(row, shifted)) for row in perturbation]
        z = 1 + sum(error) / sum(g)
        if max(abs(z * g[i] - shifted[i] - error[i])
               for i in range(n)) < D("1e-73"):
            return z, [g[i] * powers[i] for i in range(n)]
        updated = [Z(1)]
        for i in range(n - 1):
            updated.append(updated[-1] + (z - 1) * g[i] - error[i])
        g = updated
    raise ArithmeticError("Eigenpair residual too large")


def eigenangles(v, chi):
    """Apply complex Jacobi rotations to the Hermitian sine of W."""
    n = len(v)
    # Q V* = W - I. Compute Q accurately before converting to complex.
    q = [[complex(x * y) for x, y in zip(row, phases)]
         for row, phases in zip(v, chi)]
    vc = [[complex(x).conjugate() for x in row] for row in v]
    w = [[sum(x * y for x, y in zip(row, col)) for col in vc] for row in q]
    h = [[(w[i][j] - w[j][i].conjugate()) / 2j for j in range(n)]
         for i in range(n)]
    norm = math.sqrt(sum(abs(x)**2 for row in h for x in row))
    for _ in range(30):
        changed = False
        for i in range(n):
            for j in range(i + 1, n):
                r = abs(h[i][j])
                if r <= 1e-17 * norm:
                    continue
                changed = True
                gap = (h[j][j].real - h[i][i].real) / (2 * r)
                t = math.copysign(1, gap) / (abs(gap) + math.hypot(1, gap))
                c = 1 / math.hypot(1, t)
                s = c * t * h[i][j] / r
                for k in range(n):
                    if k == i or k == j:
                        continue
                    a, b = h[k][i], h[k][j]
                    h[k][i] = c * a - s.conjugate() * b
                    h[k][j] = s * a + c * b
                    h[i][k], h[j][k] = h[k][i].conjugate(), h[k][j].conjugate()
                h[i][i] -= t * r
                h[j][j] += t * r
                h[i][j] = h[j][i] = 0j
        if not changed:
            assert abs(sum(h[i][i].real**2 for i in range(n)) / norm**2 - 1) < 1e-12
            angles = [D(math.asin(h[i][i].real)) for i in range(n)]
            assert abs(sum(angles)) < D(norm) * D("1e-12")
            return sorted(angles, key=abs, reverse=True)
    raise ArithmeticError("Jacobi iteration failed to converge")


def local(mode, factor, n=64):
    powers = [cis(2 * PI * j / n) for j in range(n)]
    scale = D("8e-7") / n
    if mode == "random":
        v = [[Z(int(i == j)) for j in range(n)] for i in range(n)]
        rng = random.Random(217)
        for _ in range(24):
            i, j = rng.sample(range(n), 2)
            rotate_rows(v, i, j, scale * D(rng.uniform(-0.15, 0.15)),
                        PI * D(rng.uniform(-1, 1)))
    else:
        theta = scale if mode == "positive" else -scale
        v = reference(n, theta, powers)
        rotate_rows(v, 0, n // 3, scale * D(factor), PI / 5)
    b = [[entry.norm2() for entry in row] for row in v]
    z, vec = cycle_eigenpair(b, powers)
    assert n**3 * abs(z - 1) < D("1e-12")
    r = [abs(entry) for entry in vec]
    phase = [vec[i] / r[i] for i in range(n)]
    rmax = max(r)
    r = [x / rmax for x in r]
    spread = 1 - min(r)
    delta = sum((x - r[i-1])**2 for i, x in enumerate(r)).sqrt()
    shifted = [phase[(j+1) % n] / powers[1] for j in range(n)]
    chi = [[e / p - 1 for e in shifted] for p in phase]
    entries = [[x * y for x, y in zip(row, phases)]
               for row, phases in zip(b, chi)]
    rows = [1 + sum(row) for row in entries]
    cols = [1 + sum(col) for col in zip(*entries)]
    tau = sum(cols) / n
    assert abs(sum(rows) - n * tau) < D("1e-74")
    discrepancy = n * abs(z - tau)
    slack = width(n, z) - n * abs(z.imag)
    angles = eigenangles(v, chi)
    a = sum(x**2 for x in angles).sqrt()
    d = sum((x + angles[0] / (n-1))**2 for x in angles[1:]).sqrt() / a
    assert n * a < D("3.2e-6")
    exact = factor == "0"
    # The reference diagonal phases do not affect squared moduli.
    v0 = reference(n, theta if exact else angles[0], powers)
    s2 = D(0)
    flux = Z(0)
    for i in range(n):
        weight = D(0)
        for j in range(n):
            if i == j:
                continue
            c0 = v0[i][j].norm2() * (powers[(j-i) % n] - 1)
            diff = entries[i][j] - c0
            weight += abs(chi[i][j]) * abs(diff)
            flux += diff * (r[(j+1) % n] - r[(i+1) % n])
        s2 += weight**2
    row_error = sum((x - tau) * (r[(i+1) % n] - min(r)) for i, x in enumerate(rows))
    assert abs((z - tau) * sum(r) - row_error - flux) < D("1e-70")
    if exact:
        assert d < D("1e-13")
        assert max(abs(slack), spread, delta, s2.sqrt(), discrepancy) < D("1e-68")
    else:
        assert d > D("1e-10")
        assert spread <= 6 * D(n).sqrt() * a**2 * d
        assert delta <= 5 * a**2 * d
        assert s2.sqrt() <= 43 * a**2 * d
        assert abs(row_error) <= 25 * n * a**4 * d**2
        assert abs(flux) <= 717 * n * a**4 * d**2
        assert discrepancy <= 1500 * n * a**4 * d**2
        assert slack >= a**3 * d**2 / 300
    print(f"{mode:8}  rotation/scale={factor:>5}  d={d:.3e}  "
          f"F-|y|={slack:.4e}  n|z-tau|={discrepancy:.4e}")


if __name__ == "__main__":
    for size in (64, 100, 200, 1000, 10000, 100000):
        escape(size)
    for direction, amount in [("positive", "0"), ("negative", "0"),
                              ("negative", "1e-7"), ("positive", "1e-3"),
                              ("negative", "0.2"), ("random", "mixed")]:
        local(direction, amount)
    print("All checks passed.")
