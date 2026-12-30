"""Independent adversarial checks for PROOF_NOTE.md. Run with assertions enabled."""

from fractions import Fraction as Q
from itertools import product
from math import hypot, sqrt
from random import Random

M = 10_000


def box_solution(scores, scales):
    """Enumerate faces and solve the free normal equations in exact arithmetic."""
    caps = [u / M for u in scales]
    diagonals = [M + 4 + u for u in scales]
    linear = [s - u / 8 for s, u in zip(scores, scales)]
    for face in product((-1, 0, 1), repeat=len(scales)):
        fixed = sum(c for c, side in zip(caps, face) if side == 1)
        free = [i for i, side in enumerate(face) if side == 0]
        total = (fixed + sum((linear[i] / diagonals[i] for i in free), Q())) / (
            1 + sum((1 / diagonals[i] for i in free), Q()))
        point = [Q() if side == -1 else cap if side == 1 else (b-total)/a
                 for side, cap, b, a in zip(face, caps, linear, diagonals)]
        residual = [a*v + total - b for a, v, b in zip(diagonals, point, linear)]
        if (all(0 <= v <= cap for v, cap in zip(point, caps))
                and all(side*g <= 0 for side, g in zip(face, residual))):
            assert sum(point) == total
            return point
    raise AssertionError("no feasible KKT face")


def test_box():
    scales = [Q(1, 2**i) for i in (1, 2, 3)]
    for factors in product((-2, 0, Q(1, 8), Q(1, 8) + Q(1, M), 1, 3), repeat=3):
        scores = [a*b for a, b in zip(factors, scales)]
        point = box_solution(scores, scales)
        total = sum(point)
        for u, s, v in zip(scales, scores, point):
            assert v == min(u/M, max(0, s-u/8-total)/(M+4+u))
            assert min(u, max(0, s-u/8)) <= (M+6)*total
        # The smallest admissible sum(a_i)+16D is attained at a knot.
        for d in {Q(), *(s for s in scores if s >= 0)}:
            assert M*total <= sum(max(0, s-d) for s in scores) + 16*d
    # Ties at both endpoints of the active interval, with nonzero coupling.
    point = [Q(), scales[1]/(2*M), scales[2]/M]
    scores = [u/8+(M+4+u)*v+sum(point) for u, v in zip(scales, point)]
    assert box_solution(scores, scales) == point


def test_threshold():
    k0 = 2**50
    for exponent in (50, 51, 135, 1200):
        for k in (2**exponent-1, 2**exponent, 2**exponent+1):
            if k < k0:
                continue
            n = k.bit_length()-1
            prev = 0
            for i in range(1, n+1):
                scale = 2**i
                first, last = scale//4+1, scale//2
                assert prev < first <= last < k
                assert 4*(last-first+1) >= scale
                # Square the Bernoulli lower bound for bar_z/u >= 1/5+1/8.
                assert (scale-1)*(scale-last+1)**2 * 40**2 >= 13**2*scale**3
                prev = last
    # All quantities below are per initial plane. Use the proof's rounded
    # intermediates, so the checks also cover its published chain of bounds.
    h = Q(3, 1000*M)
    assert (Q(2, 2**25) + Q(2, 1000*M))/(1-Q(1,k0)) <= h
    total, ly, lx = Q(2,M), Q(6,1000*M), Q(1,25*M)
    assert 1+51*h <= (M-27)*total
    assert 25*total+50*h <= M*ly
    assert Q(1,20)-2*total-4*h >= (M+6)*lx
    drift = Q(1,20*M)
    slope = Q(1,1000*M)
    assert 2*(lx-ly-h) >= drift
    assert slope*drift-slope*slope/2 >= Q(1,25000*M*M)


def test_perturbations():
    # Project actual ambient coordinates. Inject signed errors and arbitrary
    # feasible coefficients independently of the optimizer to stress (8)-(11).
    rng = Random(723501)
    for n, steps in ((1,1), (2,3), (6,129), (50,89)):
        scales = [2.0**(-i) for i in range(1,n+1)]
        roots = [(sqrt(u),sqrt(1-u)) for u in scales]
        q, t = [0.]*n, [1.]*n
        x_e = y_e = 0.
        lx = ly = h = db = dz = 0.
        last_y = error_drift = 0.
        for k in range(steps):
            for is_x in (True,False):
                lam = [rng.choice((0., rng.random(), 1.))*u/M for u in scales]
                total = sum(lam)
                errors = [rng.uniform(-1e-4,1e-4) for _ in scales]
                ee = rng.uniform(-1e-4,1e-4)
                h += abs(ee)+sum(map(abs,errors))
                if is_x:
                    x_e = -y_e-total+ee
                    lx += total
                    error_drift -= 2*ee
                else:
                    y_e = -x_e-total+ee
                    ly += total
                    last_y = total
                    error_drift += ee if k == steps-1 else 2*ee
                for i, ((a,r), u, v, err) in enumerate(zip(roots,scales,lam,errors)):
                    if is_x:
                        b = a*(r*q[i]+a*t[i])
                        # The X axis within this plane is (-a,r).
                        axis_score = -u-2*r
                        change = axis_score*v - (-a*q[i]+r*t[i]) + err
                        q[i] -= a*change
                        t[i] += r*change
                        z = a*q[i]
                        assert abs(z-(r*b+(1+r*(2-r))*u*v-u*err)) < 1e-14
                        expected = -(2-r)*b+axis_score**2*v+total+axis_score*err-ee
                        db += abs(b-u*(1-u)**k)
                        dz += abs(z-r*u*(1-u)**k)
                    else:
                        z = a*q[i]
                        t[i] = -2*v+err
                        b_next = a*(r*q[i]+a*t[i])
                        assert abs(b_next-(r*z-2*u*v+u*err)) < 1e-14
                        expected = z+4*v+total-2*err-ee
                    score = a*q[i]-2*t[i]-x_e-y_e
                    assert abs(score-expected) < 3e-14
        assert max(db,dz) <= 2*(lx+ly)+h+1e-13
        assert abs(y_e-x_e-(2*(lx-ly)+last_y+error_drift)) < 2e-13


def test_energy():
    # Averages of squared distances to disks after linear maps. The disks
    # contain zero and each map is an isometry on either individual block.
    rng = Random(141423)
    alpha = sqrt(2)
    c = alpha*(2-alpha)
    for trial in range(45):
        terms = []
        for _ in range(1+trial%4):
            cx,cy = rng.uniform(-1,1),rng.uniform(-1,1)
            rc,rs = rng.choice(((1.,0.),(.6,.8),(-.8,.6),(0.,-1.)))
            terms.append((cx,cy,hypot(cx,cy)*rng.choice((1.,1.25)),rc,rs))

        def evaluate(z):
            x,y,v,w = z
            value, grad = 0., [0.]*4
            for cx,cy,radius,rc,rs in terms:
                a,b = x+rc*v-rs*w-cx, y+rs*v+rc*w-cy
                length = hypot(a,b)
                if length > radius:
                    value += (length-radius)**2/2
                    p,q = (1-radius/length)*a,(1-radius/length)*b
                    for i,g in enumerate((p,q,rc*p+rs*q,-rs*p+rc*q)):
                        grad[i] += g
            return value/len(terms), [g/len(terms) for g in grad]

        z = [rng.uniform(-1,1) for _ in range(4)]
        norm = hypot(*z)
        z = [v/norm for v in z]
        history = []
        for j in range(39):
            offset = 2*(j%2)
            f,grad = evaluate(z)
            d = grad[offset:offset+2]
            pair = sum(a*b for a,b in zip(z[offset:offset+2],d))
            energy = sum(a*a for a in z)-alpha*pair+6*f
            history.append((energy,f))
            for i,g in enumerate(d,offset):
                z[i] -= g
        for j,((e,f),(en,fn)) in enumerate(zip(history,history[2:])):
            drop = f-fn
            assert e >= 0 and drop >= -2e-15
            assert en-e+2*alpha*fn+3*drop <= c*sqrt(max(0.,drop)*e)+3e-14
            if j == 0:
                assert en+3*fn <= 15
            elif j%2 == 0:
                k = j//2
                assert en+3*(k+1)*fn <= (1+(3-2*alpha)/(3*k))*(e+3*k*f)+3e-14


def test_quadratic():
    # Noncommuting rank-one and full-rank block factors with rational entries.
    # Check every start simultaneously via the exact two-dimensional CC*.
    rotations = [(Q(1),Q()), (Q(3,5),Q(4,5)), (Q(20,101),Q(99,101))]
    for k in (1,2,7,17):
        s = 1-Q(1,2*k)
        bound = s**(2*k-1)*(1-s)
        for (c,t),a,b in product(rotations,(Q(),Q(2,3),Q(1)),(Q(),Q(4,5),Q(1))):
            # U=diag(1,a), V=rotation(c,t) diag(1,b).
            cols = [(1,0),(0,a),(c,t),(-b*t,b*c)]
            for _ in range(k):
                updated = []
                for _,y in cols:
                    y = (1-a*a)*y  # Residual after x is (0,y).
                    scale = (1-b*b)*c*y
                    updated.append((-t*scale,c*scale))
                cols = updated
            p = bound-sum(x*x for x,_ in cols)
            q = bound-sum(y*y for _,y in cols)
            cross = sum(x*y for x,y in cols)
            assert p >= 0 and q >= 0 and p*q >= cross*cross
        # Attaining Hessian has diagonal 1 and off-diagonal sqrt(s).
        # Store sqrt(s)*x to keep the true two block updates rational.
        v,y = Q(),Q(1)
        for _ in range(k):
            v -= v+s*y
            y -= v+y
        assert v*v/s+2*v*y+y*y == bound


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with Python assertions enabled")
    test_box()
    test_threshold()
    test_perturbations()
    test_energy()
    test_quadratic()
    print("Independent box, dyadic threshold, perturbed dynamics, energy and quadratic checks passed.")
