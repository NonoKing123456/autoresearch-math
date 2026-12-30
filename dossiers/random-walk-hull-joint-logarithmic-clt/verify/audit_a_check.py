"""Independent audit of PROOF_NOTE.md. Run with Python 3.8+ (standard library)."""

from itertools import accumulate, product
from math import comb, exp, fsum, hypot, log, isclose
from random import Random


def signed_hull_excess(heights, sign):
    # Enumerate globally supporting lines. Count a collinear face only between
    # its extreme points, including when every vertex lies on the same line.
    segments = []
    for left in range(len(heights) - 1):
        for right in range(left + 1, len(heights)):
            width = right - left
            rise = heights[right] - heights[left]
            for k, y in enumerate(heights):
                gap = sign * (rise * (k - left) - width * (y - heights[left]))
                if gap < 0 or (gap == 0 and not left <= k <= right):
                    break
            else:
                segments.append((width, rise))
    assert sum(w for w, _ in segments) == len(heights) - 1
    return fsum(h*h / (hypot(w, h) + w) for w, h in segments)


def marginal_transforms():
    # The cycle containing label 1 has uniform length j in [1,n]. Its
    # removal gives the recursion n T_n = sum_j E[exp(-t H_j)] T_{n-j}.
    atoms = {-1: 3, 0: 4, 3: 1}
    t_values = (0.125, 1.0, 7.0)
    transforms = {t: [1.0] for t in t_values}
    marks = {t: [None] for t in t_values}
    counts = {0: 1}
    total = 0
    for n in range(1, 8):
        new_counts = {}
        for old, ways in counts.items():
            for dx, multiplicity in atoms.items():
                new_counts[old+dx] = new_counts.get(old+dx, 0) + ways*multiplicity
        counts = new_counts
        for t in t_values:
            marks[t].append(fsum(ways * exp(-t*y*y/(n+hypot(n, y)))
                                 for y, ways in counts.items()) / 8**n)
            transforms[t].append(fsum(marks[t][j] * transforms[t][n-j]
                                      for j in range(1, n+1)) / n)
        actual = {(sign, t): [] for sign, t in product((-1, 1), t_values)}
        for path in product(atoms, repeat=n):
            total += 1
            heights = list(accumulate(path, initial=0))
            mass = 3**path.count(-1) * 4**path.count(0) / 8**n
            for sign in (-1, 1):
                excess = signed_hull_excess(heights, sign)
                for t in t_values:
                    actual[sign, t].append(mass * exp(-t*excess))
        for (sign, t), terms in actual.items():
            assert isclose(fsum(terms), transforms[t][n], rel_tol=2e-14), (n, sign, t)
    print(f"Marginal Laplace transforms agree on {total} weighted paths, both signs.")


def window_inequalities():
    # b=1/B and r=log(R) make all test inequalities integer comparisons.
    rng = Random(4448)
    n = 257
    spikes = (1, 15, 16, 17, 63, 64, 65, 80, 81, 82, 255, 256, 257)
    paths = [[x if k == i else 0 for k in range(1, n+1)]
             for x, i in product((-16, -9, 4, 16, 24), spikes)]
    paths.extend(rng.choices((-9, -1, 0, 1, 4, 9), k=n) for _ in range(24))
    for path in paths:
        truncated = [x if x*x <= i else 0 for i, x in enumerate(path, 1)]
        q = list(accumulate(truncated, initial=0))
        raw = list(accumulate(path, initial=0))
        assert max(abs(x-y) for x, y in zip(q, raw)) <= sum(
            abs(x-y) for x, y in zip(path, truncated))
        for B, R in product((1, 2, 4, 8), (1, 2, 4)):
            d, u = B*B // (R*R), B*B*R*R
            if u > n:
                continue
            for sign in (-1, 1):
                objective = [B*sign*y-k for k, y in enumerate(q)]
                full = max(objective)
                initial = max(objective[:u+1])
                local = max(obj - B*sign*q[min(k, d)] for k, obj
                            in enumerate(objective[:u+1]))
                assert abs(initial-local) <= B*max(map(abs, q[:d+1]))
                tail_bound = 0
                start = u
                while start < n:
                    end = min(2*start, n)
                    peak = max(map(abs, q[:end+1]))
                    tail_bound = max(tail_bound, B*peak-start)
                    start *= 2
                assert 0 <= full-initial <= tail_bound
    print(f"Truncation and both localization inequalities agree on {len(paths)} paths.")


def bridge_survival(width, start, end, steps):
    # Count nearest-neighbour bridges by a killed-walk recurrence. Rows keep
    # integer counts, so the final conditional probability has an exact ratio.
    counts = [0]*(width+1)
    counts[start] = 1
    for _ in range(steps):
        counts = [0] + [left+right for left, right in zip(counts[:-2], counts[2:])] + [0]
    assert (steps+end-start) % 2 == 0
    return counts[end] / comb(steps, (steps+end-start)//2)


def wedge_probability(a, x, y):
    return fsum(exp(-2*j*((j*(1+a)+a)*x+(j*(1+a)-1)*y)) -
                exp(-2*(j*x+(j+1)*y)*(j+(j+1)*a)) for j in range(-40, 41))


def compare_bridges():
    # Unit interval. u and v are the two interior endpoints. The time is
    # tau=T/ell^2. The discrete bridge converges under diffusive scaling.
    largest_error = 0.0
    for u, v, tau in ((1/8, 7/8, 1/4), (7/8, 1/8, 1/4), (1/8, 1/8, 1/8),
                      (1/2, 1/2, 1/16), (3/8, 5/8, 1), (3/4, 1/4, 1/2)):
        a = v/(1-v)
        ell = 1/((1+a)*tau)
        claimed = wedge_probability(a, (1-u)*ell, u*ell)
        values = [bridge_survival(w, int(w*u), int(w*v), int(w*w*tau))
                  for w in (16, 32, 64)]
        # Extrapolate the mesh-squared error and require improvement upon
        # halving the mesh, as well as a direct absolute comparison.
        coarse = (4*values[1]-values[0])/3
        fine = (4*values[2]-values[1])/3
        assert abs(fine-claimed) < abs(coarse-claimed), (u, v, tau, values)
        largest_error = max(largest_error, abs(fine-claimed))
    assert largest_error < 2e-5, largest_error
    print(f"Six killed lattice-bridge comparisons passed (max extrapolated error {largest_error:.2g}).")


def perimeter_coefficient():
    # Power-series expansion at q=1/k cancels the q^4 terms. Summation over
    # k first then gives weights of zeta(m)-1 for m>=5, all positive.
    # This avoids subtracting two nearly equal original summands.
    contributions = []
    omitted = []
    for m in range(5, 65):
        weight = m-3 - (0 if m % 2 else 2/(m-2))
        cutoff = 2
        while weight*cutoff**(1-m)/(m-1) > 1e-18:
            cutoff *= 2
        contributions.append(weight * fsum(k**(-m) for k in range(2, cutoff+1)))
        omitted.append(weight*cutoff**(1-m)/(m-1))
    # For m>=65, zeta(m)-1 <= 2^-m + integral from 2 to infinity < 2^(1-m).
    series_tail = fsum(omitted) + 2*(65+1)*2**(1-65)
    estimate = 1.5-log(2)-fsum(contributions)
    assert series_tail < 1e-15
    assert abs(estimate-0.609649435511) < 5e-13
    print(f"Perimeter coefficient from the zeta expansion {estimate:.15f}.")


if __name__ == "__main__":
    marginal_transforms()
    window_inequalities()
    compare_bridges()
    perimeter_coefficient()
