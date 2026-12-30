"""Independent exact tests for PROOF_NOTE.md. Run with python -IS."""

import re
from fractions import Fraction as R
from math import comb
from pathlib import Path


if not __debug__:
    raise RuntimeError("The audit requires assertions.")

A, B = R(11, 30), R(1, 7)
LEFT, RIGHT = R(7, 20), R(19, 50)


def potential(s):
    return s**4 * (R(15, 7) - 2*s)


def split(x, y):
    return 30 * (1-x-y) * (x*y)**2


def step(u, v):
    return potential(v-u) + split(1-v, v-u)


def terminal(v):
    return (1-v)**4 * (13+77*v) / 56


def interpolate(values):
    """Monomial coefficients by Newton interpolation at 0,1,...,n."""
    layer = list(map(R, values))
    result = [R(0)] * len(layer)
    basis = [R(1)]
    for k in range(len(result)):
        for i, weight in enumerate(basis):
            result[i] += layer[0] * weight
        layer = [v-u for u, v in zip(layer, layer[1:])]
        # binom(x,k+1) = binom(x,k) * (x-k)/(k+1).
        basis = [(a-k*b)/(k+1) for a, b in zip([R(0)]+basis, basis+[R(0)])]
    return result


def evaluate(coeff, x):
    value = R(0)
    for c in reversed(coeff):
        value = x*value+c
    return value


def derivative(f, x, degree=5, order=1):
    # Coefficient extraction after translation gives the exact derivative.
    coeff = interpolate(f(x+i) for i in range(degree+1))
    return coeff[1] if order == 1 else 2*coeff[2]


def normalized_step(r, v):
    return step(r*v, v)/v**3 if v else 30*r*(1-r)**2


q_coeff = [c/(1-A**(3+i)) for i, c in enumerate(
    interpolate(normalized_step(A, R(j)) for j in range(3)))]
assert q_coeff == [R(6270,1351), -R(2530515,293027), R(5382358,1270471)]


def q(v):
    return evaluate(q_coeff, v)


def excess(r, v):
    return normalized_step(r, v) + r**3*q(r*v) - q(v)


def quotient(r, v):
    if r in (A, 1):
        assert excess(r, v) == 0
        return derivative(lambda t: excess(t, v), r)/(2*r-1-A)
    return excess(r, v)/((r-1)*(r-A))


def outer(v):
    return terminal(v) + v**3*q(v)


def mixed(r, v):
    def along_ray(t):
        return derivative(lambda x: derivative(lambda y: step(x, y), t), r*t)
    if v:
        return along_ray(v)/v
    assert along_ray(v) == 0
    return derivative(along_ray, R(0), degree=3)


def controls(f, degree, low, high):
    """Homogenize using x=(low+high*t)/(1+t) and recover all coefficients.

    The coefficient of t^k is binom(degree,k) times the Bernstein control.
    Evaluate one extra node as a check on the stated interpolation degree.
    """
    def homogeneous(t):
        return (1+t)**degree * f((low+high*t)/(1+t))
    coeff = interpolate(homogeneous(R(i)) for i in range(degree+1))
    assert evaluate(coeff, degree+1) == homogeneous(R(degree+1))
    return [c/comb(degree,k) for k, c in enumerate(coeff)]


def check_rectangles():
    def rr(r,v):
        return derivative(lambda t: excess(t,v), r, order=2)

    def rv(r,v):
        return derivative(lambda t: derivative(lambda w: excess(t,w), v, 2), r)

    rows = [
        ("Q_r", lambda r,v: derivative(lambda t: quotient(t,v), r, 3), 2,2,20,35),
        ("Q(a,v)", lambda r,v: quotient(A,v), 0,2,0,R(3,50)),
        ("E_rr", rr, 3,2,-48,-28),
        ("E_rv", rv, 4,1,-2,2),
        ("E_vv", lambda r,v: derivative(lambda w: excess(r,w), v, 2, 2), 5,0,-R(1,10),R(1,10)),
        ("W''", lambda r,v: derivative(outer, v, order=2), 0,3,-9,-1),
        ("K", mixed, 3,2,9,18),
        ("q", lambda r,v: q(v), 0,2,3,R(47,10)),
        ("3q+vq'", lambda r,v: 3*q(v)+v*derivative(q,v,2), 0,2,9,14),
    ]
    count = 0
    for name, f, n, m, lower, upper in rows:
        low, high = (R(0),R(1)) if name == "Q_r" else (LEFT, RIGHT)
        for k in range(n+1):
            column = controls(lambda v: controls(lambda r: f(r,v), n, low, high)[k],
                              m, R(0), B)
            assert all(lower <= c <= upper for c in column), (name,k,column)
            count += len(column)
    assert count == 62
    assert derivative(outer, R(0)) == R(25,56)
    assert derivative(outer, B) < -R(1,10)
    # The strict exclusions at both ends of J, at 1/2, and arbitrarily near 1.
    for v in (R(0),R(1,10**20),B):
        for r in (R(0),LEFT,RIGHT,R(1,2),1-R(1,10**45)):
            penalty = R(1,3) if r >= R(1,2) else R(1,500)
            assert excess(r,v) <= -penalty*(1-r) < 0
        assert excess(R(1),v) == excess(A,v) == 0
    print("62 exact Bernstein coefficients, outer slopes and boundary exclusions passed.")


def check_trees():
    # Integer scale 56*n^5 for the relaxed scores. Compare optimizations over
    # arbitrary trees and over spines. Independently maximize actual copy counts.
    small_maxima = []
    for n in list(range(5,36)) + [69,70,71,127,140,251]:
        scale = 56*n**5
        relaxed, copies = [0]*(n+1), [0]*(n+1)
        spine = {}
        for k in range(1,n+1):
            s = R(k,n)
            balanced = scale*potential(s)
            assert balanced.denominator == 1
            relaxed[k] = int(balanced)
            if s > 6*B:
                spine[k] = scale*terminal(1-s)
            for i in range(1,k//2+1):
                j = k-i
                gain = 1680*(n-k)*(i*j)**2
                relaxed[k] = max(relaxed[k], relaxed[i]+relaxed[j]+gain)
                count = (n-k)*comb(i,2)*comb(j,2)
                copies[k] = max(copies[k], copies[i]+copies[j]+count)
                if j in spine:
                    spine[k] = max(spine[k], spine[j]+scale*step(1-s,1-R(j,n)))
            if s <= 6*B:
                assert relaxed[k] == balanced
            else:
                assert relaxed[k] <= spine[k]
            assert 56*120*copies[k] <= relaxed[k]
        assert relaxed[n] < scale*R("0.2471550276057823466394336")
        if n <= 11:
            small_maxima.append(copies[n])
    assert small_maxima == [1,3,9,22,46,84,150]
    assert terminal(B) == potential(1-B)
    print("Exact-count and relaxed tree recursions passed on 37 grids through 251 leaves.")


def check_enclosure():
    note = (Path(__file__).resolve().parents[1]/"PROOF_NOTE.md").read_text(encoding="utf-8")
    block, = re.findall(r"~~~text\s*\n([\s\d]+)~~~", note)
    z = [R(int(s),10**19) for s in block.split()]
    assert len(z) == 21 and R(1,10**10) < z[-1] < R(2,10**10) and z[0] < B
    assert all(LEFT < u/v < RIGHT for v,u in zip(z,z[1:]))

    def value(xs):
        return terminal(xs[0]) + sum(step(u,v) for v,u in zip(xs,xs[1:]))

    score = value(z)
    gradients = [derivative(lambda t: value(z[:i]+[t]+z[i+1:]), x)
                 for i,x in enumerate(z)]
    residual = sum(map(abs, gradients)) + 20*z[-1]**2
    assert score*10**27//1 == 247155027605782346639433549
    assert residual*10**20//1 == 87
    # Recompute the per-step loss in reverse with the sharper factor 18/25
    # from (13)-(14). Also test the manuscript's common residual bound.
    propagated = 20*z[-1]**2
    loss = 5*z[-1]**3
    for i in range(len(z)-2,-1,-1):
        grad_bound = abs(gradients[i+1])+propagated
        loss += grad_bound**2/(50*z[i])
        propagated = R(18,25)*grad_bound
    loss += (abs(gradients[0])+propagated)**2
    common = 5*z[-1]**3 + residual**2*(1+sum(1/(50*v) for v in z[:-1]))
    assert 0 < loss <= common < R(5,10**27)
    assert R("0.2471550276057823466394335") < score
    assert score+common < R("0.2471550276057823466394336")
    print(f"Both decimal endpoints passed. Uniform loss <= {float(common):.9e} (rounded).")


if __name__ == "__main__":
    check_rectangles()
    check_trees()
    check_enclosure()
