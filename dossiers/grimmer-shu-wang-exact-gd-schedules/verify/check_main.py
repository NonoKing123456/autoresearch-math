"""Exact sanity checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""
from fractions import Fraction as F
from itertools import product
from random import Random


class Quad:
    """a + b sqrt(2), with rational a and b."""
    def __init__(self, a, b=0):
        self.a, self.b = F(a), F(b)

    def __add__(self, other):
        if not isinstance(other, Quad):
            other = Quad(other)
        return Quad(self.a + other.a, self.b + other.b)

    __radd__ = __add__

    def __neg__(self):
        return Quad(-self.a, -self.b)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __mul__(self, other):
        if not isinstance(other, Quad):
            other = Quad(other)
        return Quad(self.a * other.a + 2 * self.b * other.b,
                    self.a * other.b + self.b * other.a)

    __rmul__ = __mul__

    def __truediv__(self, denominator):
        return self * F(1, denominator)

    def __pow__(self, power):
        assert power >= 0
        out = Quad(1)
        for _ in range(power):
            out = out * self
        return out

    def sign(self):
        if self.a * self.b < 0 and self.a**2 < 2 * self.b**2:
            return 1 if self.b > 0 else -1
        value = self.a if self.a else self.b
        return (value > 0) - (value < 0)


def section9():
    d = Quad(0, 1)
    u, q, t, Z = d-1, 1-d/2, 2*d-F(1, 2), (1+d)/2
    assert (q*q*(6+4*d)-1).sign() == 0
    assert (u*d/2-q).sign() == 0
    assert (2*u*Z-1).sign() == 0
    assert ((2*u)**2-q*q*(5+2*(t-2*u))).sign() == 0
    assert (Z-q*(3+t-Z)).sign() == 0
    assert (t-2*u-Z-q).sign() == 0
    assert (q*(2+u)-d/2).sign() == 0
    # Degree at most four, so six distinct points suffice for identities.
    for j in range(6):
        x = Quad(j)
        z = (d-x)/2
        y = t-x-z
        assert (x*y*z-q-(x-2-d)*(x-2*u)*(x-u)/4).sign() == 0
        assert (x*Z*(t-x-Z)-q+Z*(x-q)*(x-2*u)).sign() == 0
        P = x*x+3*x+1
        gap = x*y*y-q*q*(P*(3+2*z-x*y)+y)
        rhs = (F(3, 4)-d/2)*(x-u)*(15+10*d-(9*d+16)*x+(4*d+2)*x*x-x**3)
        assert (gap-rhs).sign() == 0
    assert (Z-q*q*(F('4.51')*(2+2*q)+Z)).sign() > 0
    assert (F('.9')**2-2*q*q*(3+2*q*F('2.9'))).sign() > 0
    assert (F('.447')**2*F('1.11')**2/2-q*q).sign() > 0
    # Section 8 alone separates the reverse.
    x, y, z = Quad(F(1, 2)), d, u
    assert (x*y*y-q*q*((x*x+3*x+1)*(3+2*z-x*y)+y)).sign() > 0
    for y, z, target, limits in [
        (d, u, q*q, (None, '.008', '.084', '.056', '.029', '.004', None, '.052')),
        (Quad('1.42'), Quad('.41'), Quad(F(50, 583)),
         (None, '.008', '.0845', '.055', '.029', '.004', '.0848', '.052')),
    ]:
        rows = [(Quad(1), 7+2*x+2*y+2*z),
                (z*z, (3+x+y)**2),
                (y*y, (2+x)**2*(3+2*z)),
                ((y*z)**2, (2+x)**2),
                (x*x, 5+2*y+2*z),
                ((x*z)**2, (2+y)**2),
                ((x*y*z)**2, Quad(1)),
                ((x*y)**2, (1+(1+x)*y)**2)]
        for (num, den), limit in zip(rows, limits):
            assert den.sign() > 0
            if limit is None:
                assert (num-target*den).sign() == 0
            else:
                assert (num-F(limit)*den).sign() < 0 and (target-F(limit)).sign() > 0
    assert (q*q-F(50, 583)).sign() > 0
    print("Three-step identities and strict comparisons passed.")


def trajectory(h, start, gradients, values=None):
    assert len(gradients) == len(h)+1
    points = [start]
    for step, g in zip(h, gradients):
        points.append(points[-1]-step*g)
    residual_points = [p-g for p, g in zip(points, gradients)]
    if values is None:
        values = [g*y for g, y in zip(gradients, residual_points)]
    return list(zip(gradients, residual_points, values))


def residual(data, i, j):
    _, yi, ti = data[i]
    gj, yj, tj = data[j]
    return ti-tj-gj*(yi-yj)


def section8():
    count = 0
    blocks = [[], [0], [F(1, 2)], [0, 2], [F(5, 3), 0, F(1, 3)]]
    for a, b, x, y in product(blocks, blocks, map(F, ['.25', '.5', '1', '2']),
                               map(F, ['.5', '1', '1.5', '2', '4'])):
        A, B = 1+sum(a), 1+2*sum(b)
        c = x*y/B
        if c > 1:
            continue
        M = x*(B-x*y)/(B+y)
        h = a+[1+x, 1+y]+b
        trial = trajectory(h, A, [1]*(len(a)+1)+[-x]+[c]*(len(b)+1))
        bg = trajectory(h, A+1+x, [1]*(len(a)+2)+[-y/B]*(len(b)+1))
        def value(data):
            g, _, t = data[-1]
            return 2*t+g*g
        obj = value(trial)+M*value(bg)
        assert obj == (x*x+M)*y*y/B
        if not a:
            P = x*x+3*x+1
            assert obj*(P*(B-x*y)+y) == x*y*y*(1+M*(2+x)**2)
        trial.append((0, 0, 0))
        bg.append((0, 0, 0))
        for i, j in product(range(len(trial)), repeat=2):
            assert residual(trial, i, j)+M*residual(bg, i, j) >= 0
        count += 1
    print(count, "two-coordinate witnesses passed including all ordered pairs.")


def energy(h, data):
    n = len(h)
    A = 1+sum(h)
    G, Y, T = data[-1]
    E = -(A*A-1)*G*G
    U = 0
    correction = 2*(A+1)*(G*Y-T)
    for i, step in enumerate(h):
        g, y, t = data[i]
        E += step*(2*(t-T)+(2-step)*g*g)
        U += step*residual(data, n, i)
        correction += 2*step*(g*y-t)
    start = data[0][0]+data[0][1]
    assert E+correction == start**2-(Y-A*G)**2-4*A*T
    assert E+2*U == (start-Y)**2-A*A*G*G
    return E, U


def sections3and10():
    rng = Random(1701)
    def draw():
        return F(rng.randint(-8, 8), rng.randint(1, 4))
    # Rational balanced S bridges, plus left-right reflections.
    count = 0
    for D, s in [(F(1), F(1, 2)), (F(2), F(1)), (F(3), F(2))]:
        C = s*(D+s)/(D-s)
        for C0, D0 in [(C, D), (D, C)]:
            assert s*(C0+D0+s) == C0*D0
            mu = 2*(C0+s)/(D0-s)
            def choices(H):
                return [[H], [H/3, 0, 2*H/3]] + ([[]] if H == 0 else [])
            for a, b in product(choices(C0-1), choices(D0-1)):
                h = a+[1+s]+b
                n, k = len(h), len(a)
                for _ in range(24):
                    data = trajectory(h, draw(), [draw() for _ in range(n+1)],
                                      [draw() for _ in range(n+1)])
                    def r(i, j):
                        return residual(data, i, j)
                    E, U = energy(h, data)
                    Ea, _ = energy(a, data[:k+1])
                    Eb, Ub = energy(b, data[k+1:])
                    Q = sum(h[j]*r(k, j) for j in range(k+1, n))+r(k, n)+s*r(n, k)
                    J = sum(h[i]*r(n, i) for i in range(k+1))
                    theta = abs(draw())
                    assert E+theta*U == Ea+(1+mu)*Eb+(mu+theta)*Ub+mu*Q+theta*J
                    count += 1
    print(count, "balanced energy decompositions passed on formal data.")
    for p in (F(0), F(1), F(3, 2), F(5, 2)):
        for _ in range(50):
            g, G, theta = draw(), draw(), abs(draw())
            data = trajectory([p], draw(), [g, G], [draw(), draw()])
            E, U = energy([p], data)
            assert E+theta*U == ((2*p+2)*residual(data, 0, 1)
                                 +(theta*p+2)*residual(data, 1, 0)+(2-p*p)*(g-G)**2)
            y = data[0][1]
            assert ((g+y)**2-(1+2*p)*(g*y+(y/2+(1-p)*g)**2)
                    == (3-2*p)*(y-2*p*g)**2/4)
    print("200 pairs of leaf identities passed.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to enable checks.")
    section9()
    section8()
    sections3and10()
