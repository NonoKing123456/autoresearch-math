"""Quadrature check for the normalization, phase and cut density in Lemma 1.

Uses composite Gauss-Legendre quadrature. Integrating in log
coordinates resolves the long tails for small alpha. Neither the computed
values nor the quadrature tolerances are used in the proof.
"""
from math import cos, exp, expm1, fsum, log, pi, sin, sqrt
from standard_library import quadrature


rule = list(quadrature(0, 20))


def panels(points):
    for a, b in zip(points, points[1:]):
        half = (b-a) / 2
        for x, w in rule:
            yield a + (1+x)*half, w*half


inner = [(v, w/pi, exp(-v)/(1+exp(-2*v)))
         for v, w in panels(range(0, 53, 4))]


def check(alpha):
    s = alpha / 2
    b = sqrt(s)
    theta = (2 - alpha) * pi / 8

    def log_d(y):
        # log d(exp(y)), avoiding cancellation and overflow
        u = abs(y)
        if u == 0:
            return log(s)
        return log(expm1(-alpha * u) / expm1(-2 * u)) + (alpha - 2) * max(y, 0)

    def phase_integrand(v):
        if v == 0:
            return (alpha - 2) / 2
        return (log_d(v) - log_d(-v)) * exp(-v) / (-expm1(-2 * v))

    phase = fsum(w * phase_integrand(v) for v, w, _ in inner)

    def log_h(y):
        # Substitute u=exp(y+v) in J(exp(y)), and fold at v=0.
        return fsum(w * kernel * (log_d(y+v) + log_d(y-v))
                    for v, w, kernel in inner)

    def moments(y):
        u = alpha * abs(y)
        denom = expm1(-u)**2 + 4 * exp(-u) * sin(pi * s / 2)**2
        log_rho = log(b * sin(pi * s) / pi) + log_h(y) - u - log(denom)
        # Integrate rho(r) dr and rho(r) dr / r, r = exp(y).
        return exp(log_rho + y), exp(log_rho)

    points = [0, 1, 2, 4]
    while points[-1] < 48/s:
        points.append(min(2*points[-1], 48/s))
    samples = [(w, moments(sign*y)) for y, w in panels(points) for sign in (-1, 1)]
    values = [fsum(w * pair[i] for w, pair in samples) for i in (0, 1)]
    residuals = [phase + theta, values[0] - sin(theta), values[1] - cos(theta) + b]
    print(f"{alpha:5.2f}", *(f"{v:+12.3e}" for v in residuals))
    assert max(map(abs, residuals)) < 1e-10


if __name__ == "__main__":
    print("alpha   phase err    G(0) err    mass err")
    for order in (0.05, 0.1, 0.3, 0.75, 1.0, 1.5, 1.8, 1.99):
        check(order)

