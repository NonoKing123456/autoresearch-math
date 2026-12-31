"""Exact trajectory tests for the converse proofs in C and D. Standard library."""

from fractions import Fraction as F
from itertools import product


def affine(h, g, end=F(0)):
    """Scalar (gradient, residual point, t) with g constant, t = g*y."""
    data = []
    for i in range(len(h)+1):
        y = end + g*sum(h[i:])
        data.append((g, y, g*y))
    return data


def overshoot(h, cap):
    """Start at 1, use one positive step, and clip the negative slope at -cap."""
    assert sum(p > 0 for p in h) == 1
    assert 0 < cap <= sum(h)-1
    data = []
    for i in range(len(h)+1):
        x = 1-sum(h[:i])
        g = F(1) if x == 1 else -cap
        data.append((g, x-g, g*(x-g)))
    return data


def residual(d, i, j):
    _, y, t = d[i]
    g, v, b = d[j]
    return t-b-g*(y-v)


def excess(d, parameter, kind):
    g, y, t = d[-1]
    if kind == "K":
        assert y == t == 0
        lhs = (parameter*g)**2
    elif kind == "S":
        lhs = (y-parameter*g)**2+4*parameter*t
    else:
        assert kind == "F"
        lhs = parameter*(2*t+g*g)
    return lhs-(d[0][0]+d[0][1])**2


def restore(h, trial, background, kind, parameter, target):
    """Use (A.1) with a star, then check every ordered pair and the excess."""
    assert excess(background, parameter, kind) == 0
    assert target > 0
    for weight, data in trial + [(1, background)]:
        assert len(data) == len(h)+1 and weight > 0
        for i, p in enumerate(h):
            g, y, _ = data[i]
            assert y+(1-p)*g == data[i+1][0]+data[i+1][1]
    star = [(F(0), F(0), F(0))]
    pairs = []
    m = F(1)
    for i, j in product(range(len(h)+2), repeat=2):
        v = sum(w*residual(d+star, i, j) for w, d in trial)
        b = residual(background+star, i, j)
        assert b >= 0
        if v < 0:
            assert b > 0, (i, j, v, b)
            m = max(m, 1-v/b)
        pairs.append((v, b))
    assert all(v+m*b >= 0 for v, b in pairs)
    assert sum(w*excess(d, parameter, kind)
               for w, d in trial+[(m, background)]) == target
    return m > 1


def blocks(total):
    if total == 0:
        return [[], [F(0), F(0)]]
    return [[total], [F(0), total, F(0)]]


def f_cases():
    signs = set()
    for B, r in [(F(1), F(3)), (F(3), F(2)), (F(5), F(2)), (F(9), F(3, 2))]:
        s = B*(r-1)/2
        A, R = r*s, B*r*r
        # A >= 3 makes every positive cap violate S since |y-A*g|^2+4*A*t
        # equals (A-2+(A-1)*cap)^2 for this prefix. For B >= 5 the
        # right test with cap 1/8 gives B*2*f_end >= 5*(2/8-1/64) > 1.
        assert R == 2*A+B+2*s and R*s*s == A*A*B and A >= 3
        for a, b in product(blocks(A-1), blocks((B-1)/2)):
            h = a+[1+s]+b
            bg = affine(a, F(1))+affine(b, -s/B, -(B-1)*s/(2*B))
            if B >= 5:
                # C.2. The violating suffix starts at one.
                for cap in [sum(b)-1, F(1, 8)]:
                    suffix = overshoot(b, cap)
                    target = R/B*excess(suffix, B, "F")
                    trial = [(1, affine(a, -1/s)+suffix)]
                    yield "C.2", restore(h, trial, bg, "F", R, target)

            def extend(prefix):
                g, y, t = prefix[-1]
                z = (y/r-s*g)/B
                end = (1-1/r)*y+(B-1)*z/2
                return prefix+affine(b, z, end), z*y-t

            # C.3. Test zero residual, then both signs of the defect.
            for cap in [A-2, (A-2)/2, (A-2)/(2*(R-A+1))]:
                prefix = overshoot(a, cap)
                target = excess(prefix, A, "S")
                d, defect = extend(prefix)
                signs.add((defect > 0)-(defect < 0))
                trial = [(1, d)]
                if defect:
                    Y = (R-A)/2 if defect > 0 else 2*(R-A)
                    extra = affine(a, F(1), Y)
                    assert excess(extra, A, "S") == 0
                    aux, correction = extend(extra)
                    trial.append((-defect/correction, aux))
                k = len(a)
                assert sum(w*(d[k+1][0]*d[k][1]-d[k][2]) for w, d in trial) == 0
                yield "C.3", restore(h, trial, bg, "F", R, target)
    assert signs == {-1, 0, 1}


def k_cases():
    for small, s in [(F(1), F(3, 4)), (F(2), F(1)), (F(3), F(3, 2))]:
        large = s*(small+s)/(small-s)
        for left in [True, False]:
            C, D = (large, small) if left else (small, large)
            A = C+D+s
            assert A*s == C*D
            for a, b in product(blocks(C-1), blocks(D-1)):
                h = a+[1+s]+b
                bg = affine(a, F(1))+affine(b, -s/D)
                if left:
                    prefix = overshoot(a, C-2)
                    target = excess(prefix, C, "K")
                    d = prefix+affine(b, -s*prefix[-1][0]/D)
                else:
                    suffix = overshoot(b, D-2)
                    target = (A/D)**2*excess(suffix, D, "K")
                    d = affine(a, -1/s)+suffix
                yield "D left" if left else "D right", restore(h, [(1, d)], bg, "K", A, target)

            # Force negative cross residuals with nonzero interior residual points.
            if left:
                a, b = [C-1], [D-1]
                v = C-2-F(1, 8)
                prefix = [(F(1), F(1, 8), F(1, 8)), (-v, F(0), F(0))]
                d = prefix+affine(b, s*v/D)
                target = excess(prefix, C, "K")
            else:
                v = (1/D+min(1/s, D-2))/2
                p = (D-2-v)/(1+v)
                a, b = [C-1], [D-1-p, p]
                suffix = [(F(1), F(0), F(0))]+affine([p], -v)
                d = affine(a, -1/s)+suffix
                target = (A/D)**2*excess(suffix, D, "K")
            bg = affine(a, F(1))+affine(b, -s/D)
            repaired = restore(a+[1+s]+b, [(1, d)], bg, "K", A, target)
            yield "D left" if left else "D right", repaired


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    cases = list(f_cases())+list(k_cases())
    for label in ["C.2", "C.3", "D left", "D right"]:
        repairs = [fixed for case, fixed in cases if case == label]
        assert any(repairs)
        print(label, len(repairs), "lifts passed,", sum(repairs), "needed repair")
