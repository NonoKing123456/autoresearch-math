"""Independent adversarial checks for the closed-cone proof. Standard library only."""
from fractions import Fraction as Q
from itertools import product
from math import ceil, cos, hypot, pi, sin
from random import Random


def recentering():
    # A stationary field on a cyclic group is obtained by uniformly translating
    # one configuration. Use different, asymmetric laws at different levels.
    weights = [{-2: 1, 0: 2, 1: 1}, {-1: 1, 3: 2}, {0: 1, 2: 2, 3: 1}]
    rng = Random(271828)
    cases = 0
    saw_pointwise_difference = False
    for period, depth in product((5, 9, 17), range(4)):
        for _ in range(16):
            tests = [[rng.randrange(2) for _ in range(period)] for _ in range(depth + 1)]
            values = list(tests[0])
            for i, law in enumerate(weights[:depth], 1):
                values = [tests[i][x] * sum(w * values[(x+d) % period]
                                             for d, w in law.items()) for x in range(period)]
            shifted = [0] * period
            for steps in product(*(law.items() for law in weights[:depth])):
                offsets = [0]
                weight = 1
                for d, w in steps:
                    weight *= w
                    offsets.append(offsets[-1] - d)
                for x in range(period):
                    if all(test[(x+z) % period] for test, z in zip(tests, offsets)):
                        shifted[x] += weight
            # Integer numerators have the same product-law denominator.
            assert sum(values) == sum(shifted)
            saw_pointwise_difference |= values != shifted
            cases += 1
    assert saw_pointwise_difference
    return cases


def orient(p, q, r):
    return (q[0]-p[0])*(r[1]-p[1]) - (q[1]-p[1])*(r[0]-p[0])


def meet(p, q, r, s):
    for axis in (0, 1):
        if max(min(p[axis], q[axis]), min(r[axis], s[axis])) > min(
                max(p[axis], q[axis]), max(r[axis], s[axis])):
            return False
    return orient(p, q, r)*orient(p, q, s) <= 0 and orient(r, s, p)*orient(r, s, q) <= 0


def barrier_paths():
    # Compute the selected placement from a path with repeated corner visits,
    # then intersect the actual segments against axial paths in that frame.
    rng = Random(1618033)
    cases = 0
    for K, trial in product((1.0001, 2.0, 7.5), range(12)):
        J = ceil(100*pi*K)
        b = 1/(100*K*J)
        if trial < 2:
            path = [(-1, (-1)**trial), (1, (-1)**trial)]
        else:
            corners = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
            middle = [(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(8)]
            path = [corners[trial%2], *middle, corners[trial%4], *reversed(middle),
                    corners[2+trial%2]]
        frames = [(cos(j*pi/J), sin(j*pi/J)) for j in range(J)] + [(-1, 0)]
        supports = [min(path, key=lambda p: p[0]*ux+p[1]*uy) for ux, uy in frames]
        j = max(range(J), key=lambda i: hypot(supports[i+1][0]-supports[i][0],
                                             supports[i+1][1]-supports[i][1]))
        p, q = supports[j:j+2]
        ux, uy = frames[j]
        dx, dy = q[0]-p[0], q[1]-p[1]
        d = hypot(dx, dy)
        assert d >= 2/J
        offset = (ux*dx+uy*dy)/2 + d/(10*K)
        ox = b*round(((p[0]+q[0])/2-offset*ux)/b)
        oy = b*round(((p[1]+q[1])/2-offset*uy)/b)
        assert max(abs(ox), abs(oy)) <= 3
        local = [((x-ox)*ux+(y-oy)*uy, (y-oy)*ux-(x-ox)*uy) for x,y in path]
        assert all(b < x < 5 for x,y in local)
        for start, end in product((-1, 0, 1), repeat=2):
            for xs in ([], [4.9, b, 5, 0.1]):
                axial = [(b, start*K*b)]
                axial.extend((x, rng.choice((-1, 0, 1))*K*x) for x in xs)
                axial.append((5, end*5*K))
                assert any(meet(a,c,e,f) for a,c in zip(axial,axial[1:])
                           for e,f in zip(local,local[1:]))
                cases += 1
    return cases


def trace_enclosure(u, T, dimension):
    # Rational parametrization of each quarter circle. Its speed is at most
    # two, so each t interval of length h has normalized measure at most h/3.
    # Enclose the multiplier on the entire interval, including between samples.
    def bound(lo, hi, quarter, depth):
        t = (lo+hi)/2
        x, y = (1-t*t)/(1+t*t), 2*t/(1+t*t)
        for _ in range(quarter):
            x, y = -y, x
        width = hi-lo
        lower_x = max(0, abs(x+u[0])-width)
        lower_y = max(0, abs(y+u[1])-width)
        scale = max(1, T*lower_x)*max(1, T*lower_y)
        # Early stopping only makes the upper enclosure more conservative.
        if depth == 0 or scale >= 128:
            return width/(3*scale**2)
        return bound(lo,t,quarter,depth-1) + bound(t,hi,quarter,depth-1)

    # In the normalized Fourier basis each diagonal element equals the
    # circle mean of |m|^2. The trace dominates every unit-vector quotient.
    return dimension*sum(bound(Q(0), Q(1), quadrant, 13) for quadrant in range(4))


def check_multiplier():
    cases = 0
    largest = 0
    for r in (Q(1), 1+Q(1,10**18), Q(25,12)):
        T = 1120*r
        dimension = 2*ceil(12*r)+1
        for direction in ((1,0), (Q(3,5), Q(4,5)), (-Q(7,25), Q(24,25))):
            for radius in (0, 1-4/T, 1-1/T, 1, 1+1/T, 1+4/T, 3):
                u = tuple(radius*v for v in direction)
                upper = trace_enclosure(u, T, dimension)
                assert upper < Q(31,140), (r,u,upper)
                largest = max(largest, upper)
                cases += 1
    return cases, float(largest)


if __name__ == "__main__":
    print(f"Finite stationary recentering identities: {recentering()}")
    print(f"Closed axial paths intersecting selected barriers: {barrier_paths()}")
    count, largest = check_multiplier()
    print(f"Rational multiplier trace enclosures: {count}, largest upper bound {largest:.6f}")
