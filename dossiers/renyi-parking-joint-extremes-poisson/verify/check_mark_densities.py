"""Numerical cross-check of Sections 5 and 6 using only the standard library.

Integrate the scaled densities in z and compare with the masses computed
in the original time coordinates. These checks do not enter the proof.
"""

from math import exp, expm1, fsum, isclose


RATE = exp(-2 * 0.5772156649015328606)
MESH = 512
END = 48


def simpson(func, left, right, n):
    assert n > 0 and n % 2 == 0
    step = (right - left) / n
    interior = fsum((2 if i % 2 == 0 else 4) * func(left + step * i)
                    for i in range(1, n))
    return step * (func(left) + interior + func(right)) / 3


def kernel(t):
    return -expm1(-t) / t if t else 1.0


def F_from_tail(t):
    if t >= END:
        return RATE  # neglected exponential tail is below double precision
    tail = simpson(lambda v: exp(-v) / v, t, t + 40, 8192)
    return RATE * exp(-2 * tail)


def check_close(x, y):
    assert isclose(x, y, rel_tol=0, abs_tol=2e-9), (x, y)


def main():
    # Compute f from its defining integral, independently of Euler's constant.
    times = [i / MESH for i in range(END * MESH + 1)]
    f = [1.0]
    integral = 0.0
    for left, right in zip(times, times[1:]):
        integral += simpson(kernel, left, right, 2)
        f.append(exp(-2 * integral))

    def time_integral(weight, lo=0, hi=END):
        return simpson(lambda t: weight(t) * f[round(t * MESH)],
                       lo, hi, (hi - lo) * MESH)

    for t in (1, 2, 4, 8, 16, 48):
        check_close(t * t * f[t * MESH], F_from_tail(t))
        for length in (2, 2.125, 3, 5):
            excess = length - 2
            gain = time_integral(
                lambda v: exp(-excess * v) * (excess + 2 * kernel(v)), hi=t)
            check_close(gain + exp(-excess * t) * f[t * MESH], 1)

    def gap_density(g):
        return time_integral(lambda t: 2 * t * exp(-g * t))

    check_close(gap_density(1), RATE)
    for length, a, b in ((12, 3, 12), (16, 2, 8), (64, 2, 8), (256, 2, 8)):
        threshold = length // b
        assert threshold * b == length
        neg = simpson(lambda z: gap_density(1 + z / length), -a, 0, 64)
        pos = simpson(lambda z: F_from_tail(length / z) if z else RATE,
                      0, b, 256)
        # Integrate the gap creation density in g first. For the car
        # time integral use f(t) = RATE/t^2 to numerical precision past END.
        check_close(neg, time_integral(
            lambda t: 2 * length * exp(-t) * expm1(a * t / length)))
        check_close(pos, length * (time_integral(lambda t: 1, lo=threshold)
                                   + RATE / END))
        gap_error, car_error = neg - RATE * a, RATE * b - pos
        assert -2e-9 <= gap_error <= 2 * a**2 / (0.75**3 * length) + 2e-9
        assert -2e-9 <= car_error <= 2 * RATE * b * exp(-threshold) / threshold + 2e-9
        print(f"L={length} A={a} B={b} gap error {gap_error:.10g}, "
              f"car error {car_error:.10g}")


if __name__ == "__main__":
    main()
