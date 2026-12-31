"""Run with python verify/check_main.py. Only the standard library is needed.

Check the proof's coefficients on perimeter-normalized graphs. Compute the
perturbed energy independently by integrating over the signed radial strip
between r=1 and r=R, without the perturbed flux identity.
"""
from cmath import exp as phase
from functools import lru_cache
from math import cos, cosh, exp, fsum, hypot, pi, sin

ANGLES = tuple(2*pi*i/1024 for i in range(1024))
# Eight-point Gauss-Legendre rule on [-1, 1].
RULE = [(sign*x, w) for sign in (-1, 1) for x, w in (
    (0.1834346424956498, 0.3626837833783620),
    (0.5255324099163290, 0.3137066458778873),
    (0.7966664774136267, 0.2223810344533745),
    (0.9602898564975363, 0.1012285362903763),
)]


def close(actual, expected, rtol, atol=0.0):
    if not abs(actual-expected) <= atol + rtol*abs(expected):
        raise AssertionError(f"got {actual!r}, expected {expected!r}")


@lru_cache(maxsize=None)
def d(m, k):
    # Integrate -k K'_m(k) and K_m(k) directly. Common factors exp(-k)
    # and the mesh width cancel. Check mesh and cutoff sensitivity for
    # the tested range 0 <= m <= 59, 0.01 <= k <= 40.
    def ratio(steps, end):
        weights = []
        moments = []
        last = round(steps*end)
        for i in range(last + 1):
            s = i/steps
            y = cosh(s)
            w = exp(-k*(y-1))*cosh(m*s)
            if i in (0, last):
                w *= 0.5
            weights.append(w)
            moments.append(y*w)
        return k*fsum(moments)/fsum(weights)

    value = ratio(32, 11)
    close(value, ratio(16, 10.75), 2e-12)
    return value


def graph(shape, t):
    rows = []
    for theta in ANGLES:
        f, fp = shape(theta)
        r = 1+t*f
        rows.append((theta, r, hypot(r, t*fp)))
    scale = fsum(speed for _, _, speed in rows)/len(rows)
    return [(theta, r/scale, speed/scale) for theta, r, speed in rows]


def harmonic(rows, n):
    # Fourier coefficient at -n.
    return sum((r-1)*phase(1j*n*theta) for theta, r, _ in rows)/len(rows)


@lru_cache(maxsize=None)
def coefficients(m, k):
    # Taylor coefficients of F_m(1+x) through degree 12 from
    # r^2 F'' + r F' = (m^2 + k^2 r^2) F. The two zeros pad c[-2], c[-1].
    c = [0.0, 0.0, 1.0, -d(m, k)]
    for i in range(11):
        c.append(((m*m+k*k-i*i)*c[-2] + k*k*(2*c[-3]+c[-4])
                  - (i+1)*(2*i+1)*c[-1])/((i+2)*(i+1)))
    return tuple(reversed(c[2:]))


def profile(m, r, k):
    x = r-1
    assert (1+k+m)*abs(x) < 0.02
    value = radial = 0.0
    for a in coefficients(m, k):
        radial = radial*x + value
        value = value*x + a
    return value, radial


def form(j, ell, rows, k, b):
    # The angular factor of the integrand is exp(i*(j-ell)*theta).
    m, p = abs(j), abs(ell)
    disk = d(m, k) if j == ell else 0.0
    terms = []
    for theta, r, speed in rows:
        half = (r-1)/2
        strip = 0.0
        for node, weight in RULE:
            z = 1 + (node+1)*half
            v, vr = profile(m, z, k)
            w, wr = profile(p, z, k)
            strip += weight*(z*vr*wr + (j*ell/z+k*k*z)*v*w)
        boundary = b*speed*profile(m, r, k)[0]*profile(p, r, k)[0]
        terms.append(phase(1j*(j-ell)*theta)*(half*strip + boundary))
    return disk - complex(fsum(t.real for t in terms),
                          fsum(t.imag for t in terms))/len(rows)


def check_mixed(k, b, D, T):
    # Frequencies 3 and 4 interact in the radial coupling.
    def shape(theta):
        return (cos(3*theta) + 0.6*sin(4*theta),
                -3*sin(3*theta) + 2.4*cos(4*theta))

    couplings = []
    for t in (0.002/(1+k), 0.001/(1+k)):
        rows = graph(shape, t)
        coeffs = {1: 1.0}
        predicted = 0.0
        for n in (3, 4):
            un = harmonic(rows, n)
            gap = d(n-1, k)-b
            coeffs[1-n] = -(n-T)*un/gap
            predicted += (2*(1+b*T-D*(n*n-1)/2)-(n-T)**2/gap)*abs(un)**2

        def q(j, ell):
            return form(j, ell, rows, k, b)

        energy = sum(x*y.conjugate()*q(j, ell)
                     for j, x in coeffs.items() for ell, y in coeffs.items())
        cross = sum(x*q(j, 0) for j, x in coeffs.items())
        couplings.append(cross/t**2)
        radial = q(0, 0).real
        assert radial < 0 and energy.real - abs(cross)**2/radial < 0
        close(energy, predicted, rtol=5e-4, atol=1e-12)
    close(*couplings, rtol=5e-4, atol=2e-6)


def wave(n):
    return lambda theta: (cos(n*theta+0.39), -n*sin(n*theta+0.39))


def check(k):
    b = d(1, k)
    D = b*b-1-k*k
    T = b-D
    assert D > 0 and 0 < T < 1 and d(0, k) < b
    for n in range(3, 61):
        gap = d(n-1, k)-b
        assert 0 < gap <= n-2 + 1e-12
        raw = 1+b*T-D*(n*n-1)/2
        assert raw - (n-T)**2/(2*gap) <= -D*n*n/3 + 1e-11
    h = 2e-5
    split = form(1, -1, graph(wave(2), h), k, b)
    close(split/h, (2-T)*phase(-0.39j)/2, rtol=2e-6)
    for n in (3, 4, 7, 12):
        h = 0.0007/(k+n)
        rows = graph(wave(n), h)
        m = 1-n
        uhat = harmonic(rows, n)
        coeff = -(n-T)*uhat/(d(abs(m), k)-b)
        q11 = form(1, 1, rows, k, b).real
        q1m = form(1, m, rows, k, b)
        qmm = form(m, m, rows, k, b).real
        qtrial = q11+2*(coeff.conjugate()*q1m).real+abs(coeff)**2*qmm
        raw = 1+b*T-D*(n*n-1)/2
        corrected = raw - (n-T)**2/(2*(d(abs(m), k)-b))
        close(q1m/uhat, n-T, rtol=5e-6)
        close(2*q11/h**2, raw, rtol=1e-5, atol=2e-5)
        close(2*qtrial/h**2, corrected, rtol=1e-5, atol=2e-5)
    check_mixed(k, b, D, T)
    print(f"k={k:g} b={b:.9g} D={D:.7g} T={T:.7g} passed")


if __name__ == "__main__":
    for k in (0.01, 0.2, 1.5, 10, 40):
        check(k)
