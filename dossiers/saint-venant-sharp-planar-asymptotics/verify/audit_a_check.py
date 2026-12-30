"""Independent checks for equations (16)-(17), (23), and (27)-(30).

Run with standard Python 3. No stored results or project helpers are used.
"""
from cmath import exp, phase
from math import ceil, cos, cosh, fsum, log, pi, sin, sinh
from random import Random


def boundary_data(alpha, angle, zeros):
    """Jumps of +1 on the inverse image of the arc (-alpha,alpha).

    Use the circle map induced by e^(i angle) z^2 times Blaschke factors.
    Its lifted argument increases by 2*pi per factor, including each z.
    """
    degree = 2 + len(zeros)

    def lift(theta):
        unit = exp(-1j * theta)
        return angle + degree * theta + 2 * fsum(phase(1 - a * unit) for a in zeros)

    first = lift(0)
    jumps = []
    for edge, jump in [(-alpha, 2), (alpha, -2)]:
        for turn in range(ceil((first - edge) / (2*pi)),
                          ceil((first - edge) / (2*pi)) + degree):
            target = edge + turn * 2*pi
            lo, hi = 0.0, 2*pi
            for _ in range(55):
                mid = (lo + hi) / 2
                if lift(mid) < target:
                    lo = mid
                else:
                    hi = mid
            jumps.append(((lo + hi) / 2, jump))
    jumps.sort()
    mean = fsum(jump/2 * ((jumps[(i+1) % len(jumps)][0] - theta) % (2*pi))
                for i, (theta, jump) in enumerate(jumps)) / (2*pi)
    assert abs(mean - (2*alpha/pi - 1)) < 2e-13
    return jumps, mean


def check_subordination():
    # Arc integration gives continuous Fourier coefficients without sampling
    # a sign discontinuity. Include an almost lost zero and a pure rotation.
    rng = Random(2138)
    products = [[], [0j], [0.997*exp(0.6j)], [0.13+0.2j, -0.5j]]
    products += [[rng.uniform(0.1, 0.9)*exp(2j*pi*rng.random())
                  for _ in range(k)] for k in (1, 3, 5)]
    alpha_values = (0.008, 0.37, pi/2 - 0.025, pi/2, 2.8, pi-0.007)
    radii = (0.24, 0.69, 0.97)
    cutoff = 2304
    sharp_dual = 16/pi * (pi/2 + log(2) - pi*pi/8)
    radial_tests = 0
    for alpha in alpha_values:
        for zeros in products:
            jumps, mean = boundary_data(alpha, 0.843, zeros)
            power = [0.0]
            for n in range(1, cutoff + 1):
                moment = sum(jump*exp(-1j*n*theta) for theta, jump in jumps)
                power.append(abs(moment / (2j*pi*n))**2)
            assert power[1] < 2e-26
            for radius in radii:
                observed = 4*fsum(power[n]*radius**(2*n) for n in range(2, cutoff+1))
                bound = 16/pi**2 * fsum((sin(j*alpha)/j)**2 * radius**(4*j)
                                         for j in range(1, cutoff//2+1))
                if zeros:
                    assert observed < bound*(1 - 1e-8), (alpha, zeros, radius)
                else:
                    assert abs(observed/bound - 1) < 1e-9
                radial_tests += 1
            energy = 4*pi*fsum(power[n]/(n-1) for n in range(2, cutoff+1))
            # Parseval for a sign function bounds all omitted frequencies.
            tail = 2*pi*max(0, 1-mean**2-2*fsum(power))/cutoff
            if alpha == pi/2 and not zeros:
                assert energy < sharp_dual < energy + tail + 2e-13
            else:
                assert energy + tail < sharp_dual
    print(f"{radial_tests} radial subordination checks, R* = {sharp_dual:.12f}")


def check_radial_intervals():
    # Piecewise-linear nonnegative profiles, including interior point zeros,
    # flat gaps, and a final positive interval truncated at the right endpoint.
    rng = Random(4041)
    lo, hi = -0.04, 0.08
    max_fraction = 0.0
    for case in range(2500):
        points = [lo] + sorted(rng.uniform(lo, hi) for _ in range(7)) + [hi]
        values = [rng.uniform(0.001, 0.08) if rng.random() < 0.6 else 0
                  for _ in points]
        values[0] = 0.027
        if case % 5 == 0:
            # Slope -1 until the first zero, then a short triangular component.
            points = [lo, lo+0.027, 0.0, 0.036, hi]
            values = [0.027, 0, 0, 0.036*rng.random(), 0]
        if case == 1:
            points, values = [lo, lo+0.027, hi], [0.027, 0, 0]
        first_zero = next((i for i, v in enumerate(values) if not v), len(points)-1)
        error_integral = energy = extra = 0.0
        for i in range(len(points)-1):
            length = points[i+1] - points[i]
            positive = max(values[i:i+2]) > 0
            error = (values[i+1]-values[i])/length + positive
            energy += length*error**2
            if i < first_zero:
                error_integral += length*error
            elif positive:
                extra += length
        predicted = min(hi, max(lo, values[0]+lo+error_integral))
        assert abs(predicted - points[first_zero]) < 1e-12
        assert extra <= energy + 1e-13
        if energy > 0:
            max_fraction = max(max_fraction, extra/energy)
    assert max_fraction > 0.99
    print(f"2500 radial interval profiles, largest extra length / energy = {max_fraction:.8f}")


def check_remote_mass():
    # Ellipse of area pi*(1-b) and disk of area pi*b centered at (1/tau,0).
    # No unit disk meets both components. The central disk maximizes ellipse
    # overlap by aligning the horizontal and then the vertical slice centers.
    count = 16384
    cosines = [cos(4*pi*(k+0.5)/count) for k in range(count)]
    for coefficient in (0.0, 0.5, 5.0, 20.0, None):
        for tau in (0.01, 0.001, 0.0001):
            b = tau if coefficient is None else coefficient*tau*tau
            # Radial height (R^2-1)/2 expressed without cancellation.
            shifts = [sinh(2*tau)*c - 2*sinh(tau)**2 for c in cosines]
            heights = [(shift-b)/(2*(1-shift)) for shift in shifts]
            a = 2*pi*fsum(abs(h) for h in heights)/count + pi*b
            moment = 2*pi*fsum(h*h for h in heights)/count + pi*b
            deficit = pi/2 * ((2*sinh(tau)**2 + 2*b - b*b)/cosh(2*tau) - b*b)
            if tau == 0.0001:
                if coefficient is None:
                    assert a*a/moment < 0.01
                    assert abs(deficit/moment - 1) < 0.001
                else:
                    assert abs(a/tau - 4) < 0.008
                    assert abs(moment/tau**2 - pi*(1+coefficient)) < 1e-4
                    target = pi**2*(1+coefficient)/8
                    assert abs((2*pi*deficit/a**2)/target - 1) < 0.004
    print("15 disconnected/elliptical domains, including quadratic and linear escaping mass")


if __name__ == "__main__":
    check_radial_intervals()
    check_subordination()
    check_remote_mass()
