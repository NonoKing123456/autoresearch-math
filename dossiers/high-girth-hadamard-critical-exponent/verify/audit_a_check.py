"""Independent stress tests for the high-girth critical-exponent proof.

Run with Python, mpmath and SymPy. No workspace data or network is needed.
"""
from functools import lru_cache
from itertools import product
from math import ceil, cos, exp, log, pi, sqrt

import mpmath as mp
import sympy as sp


def upper_envelope(points, target):
    """Maximize mean ordinate at a specified mean abscissa on a finite grid."""
    highest = {}
    for x, y in points:
        highest[x] = max(y, highest.get(x, 0.0))
    hull = []
    for x, y in sorted(highest.items()):
        while len(hull) >= 2:
            (a, b), (u, v) = hull[-2:]
            if (v-b)*(x-u) > (y-v)*(u-a):
                break
            hull.pop()
        hull.append((x, y))
    for (a, b), (u, v) in zip(hull, hull[1:]):
        if a <= target <= u:
            return b + (v-b)*(target-a)/(u-a)
    raise AssertionError("Target outside hull")


def row_grid(L, h, fraction):
    """Relax integer multiplicities, neighbor diagonals and matching constraints."""
    c = log(16)
    s = h - 1
    D = exp(L)
    a = fraction*(c/L + (c*(log(L)+1-log(c))-1)/L**2)
    R = ceil(8*sqrt(L)*log(L))
    alpha = 1/cos(pi/(1+R))
    delta = 2*log(alpha)/log(1.25)
    lam = 8*sqrt(c/(D*L))
    points = [(0.0, 0.0)]
    # For Z=D*z reweight each of the D slots by (1+Z)/(D*h).
    # These are probability weights, and E[Z/(1+Z)] is exactly s/h.
    # Include unused slots, both cutoffs, and a dense grid near D*z ~ L or 1/L.
    logs = {j/8 for j in range(-400, ceil(8*log(D*s)))}
    logs.update([log(D*s), -2*log(L), L-2*log(L), log(s)])
    for log_z_scaled in logs:
        Z = exp(log_z_scaled)
        z = Z/D
        if z > s*(1+1e-12):
            continue
        x = Z/(1+Z)
        for beta, cap in ((1.0, 1.0), (alpha, 0.8)):
            w2_over_z = beta**2*(1+z)
            log_w = (log_z_scaled-L+log(w2_over_z))/2
            neighbor = max(1+z, z*w2_over_z/(h*cap**2))
            power = x*w2_over_z*exp(-a*log_w)
            linear = 8*sqrt(c/L)*sqrt(Z*w2_over_z)/(1+Z)
            y = abs(power-linear)*(h/neighbor)**delta
            points.append((x, y))
    margin = h**(2-a)-lam*h-h*upper_envelope(points, s/h)
    assert margin > 1e-10*h*h, (L, h, fraction, margin)
    return L*margin


def check_rows():
    for L in (120, 300, 600):
        margins = [row_grid(L, h, frac)
                   for h in (1.001, 1.5, 1.97, 2, 2.03, 3, 70)
                   for frac in (0, 0.95, 1)]
        print(f"L={L}, least scaled row margin over the grid: {min(margins):.6f}")


def layer_offsets(n):
    """Find the failure boundary after varying the cross-layer degree allocation."""
    D, m = 1 << n, 1 << (2*n//3)
    assert n % 3 == 0
    L, c = n*mp.log(2), mp.log(16)
    center = c/L+c*(mp.log(L)+1-mp.log(c))/L**2
    gamma = 1-L**-2
    offsets, errors = [], []
    for num, den in ((1, 4), (1, 2), (1, 1), (2, 1), (4, 1)):
        ratio = mp.mpf(num)/den
        k = m*((D*num)//(m*n*den))
        d = (m-1)*((D-k)//(m-1))
        assert D-m < d+k <= D and d > k > 0
        x = gamma*mp.sqrt(mp.mpf(d)/(4*k*(d+k)))
        y = x*k/d
        assert k*x < m-1 and 2*(k*x*x+d*y*y)+4*x*x < mp.mpf('0.5')

        def gap(offset):
            p = 2-center-offset/L**2
            return k*x**p-d*y**p-1

        lo, hi = mp.mpf(-20), mp.mpf(30)
        assert gap(lo) < 0 < gap(hi)
        for _ in range(72):
            mid = (lo+hi)/2
            if gap(mid) > 0:
                hi = mid
            else:
                lo = mid
        actual = (lo+hi)/2
        # The offset predicted by an independent expansion at theta ~ ratio*c/(4L).
        prediction = c*(ratio-1-mp.log(ratio))
        offsets.append(actual)
        errors.append(abs(actual-prediction))
    assert offsets.index(min(offsets)) == 2
    print(f"log2 D={n}, optimal tested offset {float(offsets[2]):.6f}, "
          f"max error across degree allocations {float(max(errors)):.6f}")
    return max(errors)


def check_prescriptions():
    """Exact conditional polynomials on a graph with two disjoint prescribed cycles."""
    t = sp.symbols("t")
    # Weights have denominator 32. Seven parallels join 0 and 1, each of weight 5.
    # Two are prescribed. The triangle on 2,3,4 has all three signs prescribed.
    # The free bridges (0,2) and (1,3) also create cycles with the prescribed edges.
    assert 2*(7*5**2+3**2)+4*5**2 < 32**2/2

    @lru_cache(None)
    def characteristic(parallel, tri, bridge_a, bridge_b):
        adj = sp.zeros(5)
        for u, v, w in [(0,1,parallel), (2,3,4), (3,4,5), (4,2,3*tri),
                        (0,2,3*bridge_a), (1,3,2*bridge_b)]:
            adj[u,v] = adj[v,u] = w
        return sp.Poly((-adj).charpoly(t).as_expr(), t)

    def real_count(poly, left, right):
        return sum(mult*factor.count_roots(left, right) for factor, mult in poly.sqf_list()[1])

    leaves = tuple(product((-1, 1), repeat=7))
    bad_leaf_seen = False
    for prescribed_pair, tri in product((-1, 1), repeat=2):
        family = {s: characteristic(5*(1+prescribed_pair+sum(s[:5])), tri, s[5], s[6])
                  for s in leaves}
        fair = sum(family.values(), sp.Poly(0,t))
        assert fair.eval(32) > 0 and real_count(fair, -sp.oo, 32) == 5
        bad_leaf_seen |= any(poly.eval(32) < 0 for poly in family.values())
        # Follow the conditional signing argument. Check each biased mixture with
        # exact Sturm counts, and retain a child with all roots strictly below 32.
        for i in range(7):
            choices = [{s: p for s, p in family.items() if s[i] == sign} for sign in (-1, 1)]
            polys = [sum(part.values(), sp.Poly(0,t)) for part in choices]
            mixture = 3*polys[0]+7*polys[1]
            assert real_count(mixture, -sp.oo, sp.oo) == 5
            safe = [part for part, poly in zip(choices, polys)
                    if poly.eval(32) > 0 and real_count(poly, -sp.oo, 32) == 5]
            assert safe
            family = safe[0]
    assert bad_leaf_seen
    print("Both prescribed cycle products, biased mixtures and completions passed exact checks.")


if __name__ == "__main__":
    check_prescriptions()
    check_rows()
    with mp.workdps(55):
        errors = [layer_offsets(n) for n in (6000, 60000, 300000)]
        assert errors[0] > errors[1] > errors[2] and errors[2] < 0.01
