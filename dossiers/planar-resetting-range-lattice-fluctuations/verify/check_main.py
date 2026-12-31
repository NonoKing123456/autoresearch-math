"""Finite-sum diagnostics for PROOF_NOTE.md using only the standard library.

Run with python -S verify/check_main.py. We use q=0.1 for visible
oscillations and store log probabilities so that R=880 is accessible.
"""
import cmath
from math import (asinh, comb, cos, cosh, exp, expm1, fsum, hypot, log,
                  log1p, pi, sin, sinh, sqrt, tau)
from statistics import mean, pstdev

q = 0.1
c = 2 / q
radius = 350
steps = 560
euler_gamma = 0.5772156649015329


def log_green_table():
    # The two diagonal coordinates are independent sign walks at time j.
    # Their absolute endpoints m >= l have the same parity. The term is
    # (q/4)^j * C(j,(j+m)/2) * C(j,(j+l)/2). Scale by its value at j=m
    # and multiply by the ratio of successive terms two time steps apart.
    values = [[None] * (radius + 1) for _ in range(radius + 1)]
    for m in range(radius + 1):
        ratios = [(j*j, (q*j*(j-1))**2 / (j*j-m*m))
                  for j in range(m+2, steps+1, 2)]
        for l in range(m % 2, m+1, 2):
            first = m*log(q/4) + log(comb(m, (m+l)//2))
            term = total = 1.0
            for j2, factor in ratios:
                term *= factor / (j2-l*l)
                total += term
            values[m][l] = values[l][m] = first + log(total)
    return values


table = log_green_table()
G0 = exp(table[0][0])


def log_h(x, y):
    return table[abs(x+y)][abs(x-y)] - table[0][0]


def boundary(th1, th2):
    s1, s2 = sinh(th1), sinh(th2)
    d = th1*s1 + th2*s2
    W = s1**2*cosh(th2) + s2**2*cosh(th1)
    b = log(c/G0 * sqrt(d / (tau*W)))
    rho = hypot(s1, s2)/d
    curvature = (d / hypot(th1, th2))**3 / W
    return rho, b, curvature


def solve_increasing(f):
    lo, hi = 0., 2*c
    assert f(lo) < c < f(hi)
    for _ in range(60):
        a = (lo+hi)/2
        if f(a) < c:
            lo = a
        else:
            hi = a
    return (lo+hi)/2


def radial(x, y):
    norm = hypot(x, y)
    e1, e2 = x/norm, y/norm
    a = solve_increasing(lambda t: hypot(1, t*e1) + hypot(1, t*e2))
    return boundary(asinh(a*e1), asinh(a*e2))


def check_hits():
    # Sample the axis, near axis and diagonal.
    for m in (60, 120, 240):
        errors = []
        for x, y in [(m, j) for j in range(m//3+1)] + [(m//2, m//2)]:
            rho, b, _ = radial(x, y)
            r = hypot(x, y)/rho
            errors.append(r*abs(log_h(x, y) - (b-r-0.5*log(r))))
        scaled = max(errors)
        print(f"m={m:3d}  max sampled r |log(h/h_approx)|={scaled:.5f}")
        assert scaled < 20

    # Check the resolvent equation, rescaled by h(x,y) to avoid underflow.
    for x, y in ((0, 0), (1, 0), (4, 3), (10, 10), (200, 1)):
        nbr = [log_h(x+dx, y+dy) for dx, dy in
               [(1, 0), (-1, 0), (0, 1), (0, -1)]]
        ratio = q/4 * fsum(exp(a-log_h(x, y)) for a in nbr)
        if x == y == 0:
            ratio += 1/G0
        assert abs(ratio - 1) < 1.e-10


def gamma_transform(freq):
    # Direct trapezoidal quadrature of the Fourier transform of g.
    mesh = 1/32
    grid = (j*mesh for j in range(-6*32, 40*32+1))
    return mesh * sum(exp(-w-exp(-w))*cmath.exp(-1j*freq*w) for w in grid)


def multiplicity(i, j):
    if i == 0:
        return 1
    return 4 if j in (0, i) else 8


def constants():
    angles = (tau*j/8192 for j in range(8192))
    data = [radial(cos(phi), sin(phi)) for phi in angles]
    area = pi*mean(rho**2 for rho, _, _ in data)
    B = tau*mean(rho**2*(b+euler_gamma) for rho, b, _ in data)
    assert area > pi*q/(4*(1-q))
    assert abs(gamma_transform(0)-1) < 1e-13
    coeff = []
    for i in range(1, 16):
        for j in range(i+1):
            norm = hypot(i, j)
            nx, ny = i/norm, j/norm
            t = solve_increasing(lambda a: cosh(a*nx)+cosh(a*ny))
            _, shift, curv = boundary(t*nx, t*ny)
            lam = tau*norm
            freq = lam/t
            amp = (multiplicity(i, j)*2*sqrt(tau/curv)*lam**(-1.5)
                   * cmath.exp(0.75j*pi - 1j*freq*shift)*gamma_transform(freq))
            coeff.append((freq, amp))

    def F(R):
        return fsum((amp*cmath.exp(-1j*freq*R)).real for freq, amp in coeff)

    return area, B, F


def intensity(log_a):
    # Above this cap both the vacancy and covariance are negligible.
    return exp(min(log_a, 10.))


def check_mean(area, B, F):
    # Sum over the diamond |x|_1 <= 330 by symmetry. Beyond it
    # tau(x) >= acosh(c/2) * |x|_1.
    sites = [(multiplicity(i, j), log_h(i, j))
             for i in range(331) for j in range(min(i, 330-i)+1)]
    for start in (220, 880):
        osc, remainder = [], []
        for k in range(32):
            R = start + 0.3*k
            log_t = R+0.5*log(R)
            actual = fsum(-mult*expm1(-intensity(log_t+h)) for mult, h in sites)
            osc.append(sqrt(R)*F(R))
            remainder.append(actual - area*R**2 - B*R - osc[-1])
        err = pstdev(remainder)/pstdev(osc)
        print(f"R near {start}  relative rms oscillation error={err:.5f}"
              f"  mean remaining bias={mean(remainder):.5f}")
        assert min(osc) < 0 < max(osc)
        assert pstdev(osc) > 0.1
        assert err < 0.09
        assert abs(mean(remainder)) < 5


def check_variance(area):
    for R in (220, 880):
        # Use the full shell in x and apply symmetry only to displacement z.
        log_t = R+0.5*log(R)
        shell = []
        for x in range(-330, 331):
            span = 330-abs(x)
            for y in range(-span, span+1):
                log_a = log_t+log_h(x, y)
                if abs(log_a) < 40:
                    shell.append((x, y, intensity(log_a)))
        total, predicted = 0., 0.
        for i in range(11):
            for j in range(i+1):
                mult = multiplicity(i, j)
                h = exp(log_h(i, j))
                cov = []
                for x, y, ax in shell:
                    a = ax + intensity(log_t + log_h(x+i, y+j))
                    cov.append(exp(-a/(1+h)) * (-expm1(-a*h/(1+h))))
                total += mult * fsum(cov)/R
                predicted += mult * 2*area*log1p(h)
        print(f"R={R}  truncated variance/R={total:.7f}  prediction={predicted:.7f}")
        assert abs(total/predicted-1) < 0.035


if __name__ == "__main__":
    area, B, F = constants()
    print(f"p={1-q}  area={area:.8f}  B={B:.8f}")
    check_hits()
    check_mean(area, B, F)
    check_variance(area)
