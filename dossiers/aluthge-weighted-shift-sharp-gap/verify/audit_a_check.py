"""Independent numerical audit. Run with Python 3, NumPy and SciPy.

The finite alphabet search uses exact Python integers. The Bellman and
continuous finite-path computations are numerical checks of the proof.
"""
from fractions import Fraction
from itertools import product

import numpy as np
from scipy.interpolate import CubicHermiteSpline
from scipy.optimize import brentq, minimize


def bellman(q, grid, depth):
    """Compute each iterate from its value and envelope derivative."""
    a, b = 4*q - 2, q - 1
    r = 2/(a + np.sqrt(a*a - 4))
    value = CubicHermiteSpline(grid, r*grid**2, 2*r*grid)
    for _ in range(depth):
        lo, hi = np.zeros_like(grid), np.ones_like(grid)
        for _ in range(54):
            t = (lo + hi)/2
            y = 1 + t
            s = t/y
            slope = a*t*(2 + 3*t) + 4*b*t**3 - 4*y**3*value(s) - y**2*value(s, 1)
            lo, hi = np.where(slope < 2*grid, t, lo), np.where(slope < 2*grid, hi, t)
        t = (lo + hi)/2
        t[0] = 0
        y = 1 + t
        reward = 2*grid*t - a*y*t**2 - b*t**4 + y**4*value(t/y)
        value = CubicHermiteSpline(grid, reward, 2*t)
    return value


def half_line(cells, depth):
    # Tail states accumulate at zero, where a uniform mesh biases V''(0).
    grid = np.linspace(0, 1, cells + 1)**2
    q = brentq(lambda trial: bellman(trial, grid, depth)(1) - (trial - 1),
               1.25, 1.5, xtol=2e-15)
    value = bellman(q, grid, depth)
    a, b = 4*q - 2, q - 1
    r = 2/(a + np.sqrt(a*a - 4))
    states = np.r_[0, 1e-8, np.linspace(0.001, 1, 151)]
    opt = value(states, 1)/2
    assert np.all(opt >= 0) and np.all(opt <= r*states + 2e-11)
    # Test the residual in the interior, at optimal controls and beyond the cutoff.
    for s, best in zip(states, opt):
        t = np.r_[0, best, np.linspace(0, 1, 65), 1.001, 1.5, 3.0, 20.0]
        y = 1 + t
        residual = value(s) + a*y*t*t + b*t**4 - y**4*value(t/y) - 2*s*t
        inside = t <= 1
        square = (t[inside] - best)**2
        tol = 1e-9
        assert np.all(residual[inside] >= square/r - tol)
        assert np.all(residual[inside] <= (1/r + 20*np.maximum(t[inside], best))*square + tol)
        assert np.all(residual[~inside] >= (q + 1)*t[~inside]**3 - tol)
    # Start with height one and rescale at the end. Store increments directly
    # to avoid loss of the small tail through subtraction of close heights.
    height = step = den = 1.0
    for _ in range(24):
        step = height*value(step/height, 1)/2
        assert step > 0
        den += (step*(2*height + step))**2
        height += step
    amp = step/(r**24*height)
    den /= height**4
    return q, r, (1/r - r)*amp**2/den


def quotient(y):
    heights = np.r_[0, y, 0]
    span = heights[2:] - heights[:-2]
    squares = heights**2
    diff = np.diff(squares)
    den = diff @ diff
    if den == 0:
        raise ValueError("zero path")
    num = (y*span) @ (y*span)
    q = num/den
    adjacent = y**2*span
    grad_num = 2*(y*span**2 + np.r_[0, adjacent[:-1]] - np.r_[adjacent[1:], 0])
    grad_den = 4*y*(diff[:-1] - diff[1:])
    return -q, (q*grad_den - grad_num)/den


def finite_estimate(m, rng):
    # Homogeneity leaves a free scale. Bounds on individual heights retain
    # all path shapes, including those with an interior zero.
    starts = [np.ones(m), np.resize([0., .95, .25, .6], m)]
    starts.extend(rng.uniform(.1, 1, size=m) for _ in range(6))
    best = 0.
    for start in starts:
        fit = minimize(quotient, start, jac=True, method="L-BFGS-B",
                       bounds=[(0, 1)]*m,
                       options={"ftol": 1e-15, "gtol": 1e-11, "maxiter": 1000})
        best = max(best, -quotient(fit.x)[0])
    return best


def grid_maximum(m, levels, q):
    """Exact max of denominator(q)*N - numerator(q)*D over all grid paths."""
    p, d = q.numerator, q.denominator
    pairs = {(0, b): -p*b**4 for b in levels}
    for j in range(1, m + 1):
        next_pairs = {}
        for (a, b), reward in pairs.items():
            for c in ((0,) if j == m else levels):
                score = reward + d*b*b*(c-a)**2 - p*(c*c-b*b)**2
                key = (b, c)
                if key not in next_pairs or score > next_pairs[key]:
                    next_pairs[key] = score
        pairs = next_pairs
    return max(pairs.values())


def exact_grid_checks():
    levels = (0, 1, 32, 70, 88, 96, 98, 99, 100)
    for q in (Fraction(6, 5), Fraction(13, 10)):
        direct = []
        for inner in product(levels, repeat=3):
            y = (0, *inner, 0)
            num = sum(b*b*(c-a)**2 for a, b, c in zip(y, y[1:], y[2:]))
            den = sum((a*a-b*b)**2 for a, b in zip(y, y[1:]))
            direct.append(q.denominator*num - q.numerator*den)
        assert grid_maximum(3, levels, q) == max(direct)
    assert grid_maximum(2, levels, Fraction(1)) == 0
    assert grid_maximum(2, levels, Fraction(999, 1000)) > 0
    for m in range(2, 21):
        assert grid_maximum(m, levels, Fraction(1286874, 1000000)) == 0
    assert grid_maximum(20, levels, Fraction(5, 4)) > 0
    print("Exact full-grid checks passed for m=2 through 20, including internal zeros and flats.")


if __name__ == "__main__":
    exact_grid_checks()
    q0, _, coarse = half_line(256, 12)
    q, r, coeff = half_line(512, 16)
    assert abs(q0 - q) < 1e-10 and abs(coarse - coeff) < 1e-5
    print(f"Half-line q={q:.13f}, r={r:.13f}, predicted coefficient={coeff:.8f}")
    rng = np.random.default_rng(41367)
    for m in (2, 3, 12, 13, 16, 17):
        value = finite_estimate(m, rng)
        if m <= 3:
            exact = 1 if m == 2 else (1 + np.sqrt(2))/2
            assert abs(value - exact) < 5e-14
        else:
            scaled = (q - value)/r**m
            assert abs(scaled - coeff) < 3e-4, (m, scaled, coeff)
            print(f"m={m:2d}  scaled finite gap={scaled:.8f}")
