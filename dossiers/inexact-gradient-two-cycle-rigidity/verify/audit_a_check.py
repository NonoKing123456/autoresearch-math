"""Independent cold audit. Run with Python 3, with no third-party packages.

All comparisons are exact. The main trajectory search projects onto a triangle,
giving a smooth convex function with multiple nonseparable quadratic pieces.
"""

from fractions import Fraction as Q
from itertools import product
from math import ceil
from random import Random


def dot(x, y):
    return sum(a*b for a, b in zip(x, y))


def norm2(x):
    return dot(x, x)


def add(x, y, scale=1):
    return tuple(a + scale*b for a, b in zip(x, y))


def parameters(delta, r, t):
    # t is supplied by independently parameterizing the two branches.
    h = 2/(1+r)
    assert 0 < t <= delta < r and delta < 1
    beta = r*r-t*(2-t)
    assert beta >= 0 and (t == delta or beta == 0)
    u = (delta**2-t**2)/(r**2-t**2)
    # Use the cost of the explicit path for comparison to the scalar objective.
    D = h*(1-u)*(1-t)
    assert D == h*(1-t/2-delta**2/(2*t)) and D > 0
    A = (1-t)*(t+r)/(2*t*(1+r))
    eta = h*(1/(1+delta)-h/2)*(1-delta)**2
    rho = min(D, eta)
    m = max(1, ceil(2*A/rho))
    L = 2*(1+m*D)/rho
    B = (1+D+A*L)/h
    alpha, lam = 1-t, r/t-1
    C = 8*(1+h*(1+delta)/2)**2*L + (16/(alpha*lam)+32*t/alpha**2)*B
    return h, u, D, A, eta, rho, m, C


def scalar_and_witness(delta, r, t):
    h, u, D, *_ = parameters(delta, r, t)
    # s=b/a rationalizes the original interval, including both endpoints.
    for s in [delta*Q(i, 32) for i in range(33)] + [t]:
        v = (delta**2-s**2)/(r**2-s**2)
        assert 0 <= v <= (delta/r)**2
        cost = h*(1-v)*(1-s)
        assert cost >= D and ((cost == D) == (v == u))

    # Coordinates in units of a and sqrt(u) avoid square-root rounding.
    # When u=0 the second component is absent from the Euclidean norm.
    for N in [1, 2, 11]:
        x, y = 1+N*h*(1-t), 1
        initial = (1-u)*(x-Q(1, 2))+u*y*y/2
        for k in range(N):
            ex, ey = -t, r*y
            assert x >= 1 and (1-u)+u*y*y == 1
            assert (1-u)*ex**2+u*ey**2 == delta**2
            x, y = x-h*(1+ex), y-h*(y+ey)
            assert y == (-1)**(k+1)
        assert x == 1 and initial == N*D+Q(1, 2)


def triangle_function(x):
    # f(x) = max_{p in T} (<x,p> - ||p||^2/2). Its gradient is proj_T(x).
    # The vertices are counterclockwise and contain the origin in their hull.
    vertices = [(Q(-2), Q(-1)), (Q(3), Q(-1)), (Q(0), Q(2))]
    candidates = []
    inside = True
    for a, b in zip(vertices, vertices[1:]+vertices[:1]):
        edge, offset = add(b, a, -1), add(x, a, -1)
        inside &= edge[0]*offset[1] >= edge[1]*offset[0]
        s = min(1, max(0, dot(offset, edge)/norm2(edge)))
        candidates.append(add(a, edge, s))
    g = x if inside else min(candidates, key=lambda p: norm2(add(x, p, -1)))
    return dot(g, x)-norm2(g)/2, g


def trajectory(delta, r, t, N, rng):
    h, _, D, A, eta, rho, m, C = parameters(delta, r, t)
    x = (Q(rng.randint(-15, 15)), Q(rng.randint(-15, 15))+Q(1, 7))
    values, grads, errors, points = [], [], [], []
    for k in range(N+1):
        value, g = triangle_function(x)
        values.append(value)
        grads.append(g)
        points.append(x)
        if k < N:
            # Rational rotation and dilation of the current gradient.
            v = Q(rng.randint(-12, 12), 5)
            co, si = (1-v*v)/(1+v*v), 2*v/(1+v*v)
            # A zero error at h=1 can land exactly at the minimizer.
            scale = delta*rng.choice([1, -1, Q(1, 2)])
            e = (scale*(co*g[0]-si*g[1]), scale*(si*g[0]+co*g[1]))
            errors.append(e)
            x = add(x, add(g, e), -h)
    n = list(map(norm2, grads))
    p = min(n[1:])
    alpha, lam, beta = 1-t, r/t-1, r*r-t*(2-t)
    z, c, q = [], [], []
    for i, e in enumerate(errors):
        g, b = grads[i:i+2]
        y = add(points[i], g, -1)
        yn = add(points[i+1], b, -1)
        d = tuple(coord/h for coord in add(y, yn, -1))
        z.append(tuple(coord/2 for coord in add(g, b)))
        w = tuple(coord/2 for coord in add(g, b, -1))
        q.append(add(add(e, z[i], t), w, -r))
        c.append(dot(w, d))
        drop = values[i]-values[i+1]
        s = (drop-(n[i]-n[i+1])/2)/h-dot(b, d)
        ell = delta**2*n[i]-norm2(e)
        assert 0 <= s <= 2*c[i] and ell >= 0 and drop >= eta*n[i]
        R = s+lam*c[i]+(norm2(q[i])+ell+beta*norm2(w))/(2*t)
        assert drop == D*n[i]-A*(n[i]-n[i+1])+h*R
    variation = Q(0)
    for i in range(N-1):
        v2 = norm2(add(grads[i], grads[i+2], -1))
        assert alpha*v2/8 <= (alpha*(norm2(z[i])-norm2(z[i+1]))
                              +2*c[i]+2*norm2(q[i+1])/alpha)
        variation += v2
    excess = max(0, values[0]-N*D*p)
    assert values[0] >= (N-m)*D*p+rho*n[0]/2
    assert variation <= C*(p+excess)
    # At p=0 the homogeneous inequalities still apply, but scaling to unit
    # minimum is impossible. Count these stationary hits separately.
    return p, n[0] < p


def endpoint_relaxation(delta, r, t, N):
    # Fix the norm sequence, minimize each drop allowed by (3) and (5),
    # and discard all terminal information. Test even non-realizable sequences.
    _, _, D, A, eta, rho, m, _ = parameters(delta, r, t)
    if N <= 4:
        sequences = product([1, 3, 100], repeat=N)
    else:
        sequences = []
        for j in {0, 1, min(N-1, m-1), N-1}:
            tail = [Q(100)]*N
            tail[j] = Q(1)
            sequences.append(tail)
    count = 0
    for tail in sequences:
        for start in [Q(0), Q(1, 4), Q(1), Q(101), Q(10**12)]:
            n = [start, *tail]
            drops = sum(max(eta*a, D*a+A*(b-a)) for a, b in zip(n, n[1:]))
            assert drops >= (N-m)*D+rho*start/2
            count += 1
    return count


def main():
    eps = Q(1, 10**10)
    cases = [(Q(1, 5), Q(3, 5), Q(1, 5)),  # exact branch transition
             (Q(1, 5), Q(3, 5)+eps, Q(1, 5)),
             (1-eps, Q(1), 1-eps), (eps, 1/eps, eps)]
    for s in [eps, Q(1, 10), Q(1, 3), Q(3, 4), 1-eps]:
        r = 2*s/(1+s*s)
        t = s*r
        for delta in [t+(r-t)*eps, (t+r)/2, r-(r-t)*eps]:
            cases.append((delta, r, t))
    for case in cases:
        scalar_and_witness(*case)
    print(f"Exact scalar and attaining-path checks passed for {len(cases)} parameter pairs.")

    rng = Random(7246901)
    count = small_start = stationary = 0
    for case in [cases[0], (Q(1, 2), Q(3, 5), Q(1, 5)),
                 (Q(1, 8), Q(3), Q(1, 8)), (Q(3, 4), Q(1), Q(3, 4))]:
        m = parameters(*case)[-2]
        # Long exact rational trajectories need only be tested at moderate m.
        horizons = {1, 2, 3, 9}
        if m <= 24:
            horizons.update([max(1, m-1), m, m+1])
        for N in sorted(horizons):
            for _ in range(6):
                p, small = trajectory(*case, N, rng)
                small_start += small
                stationary += p == 0
                count += 1
    assert small_start > 0
    print(f"Exact triangle trajectories passed: {count} ({stationary} stationary hits, {small_start} subunit normalized starts).")

    total = 0
    for case in [cases[0], (Q(1, 2), Q(3, 5), Q(1, 5)),
                 (Q(1, 8), Q(3), Q(1, 8))]:
        m = parameters(*case)[-2]
        for N in sorted({1, 2, 3, 4, m-1, m, m+1, 2*m}):
            total += endpoint_relaxation(*case, N)
    print(f"Exact endpoint relaxation checks passed: {total}.")


if __name__ == "__main__":
    main()
