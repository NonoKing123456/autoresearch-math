"""Integer interval certificate for the two-choice exponential cutoff. Run without -O."""
from math import comb, factorial

if not __debug__:
    raise RuntimeError("Run without -O")
S = 10**40
assert S * 10**101 < factorial(101)


def ceildiv(x, y):
    return -((-x) // y)


class I:
    # Closed interval [l/S, h/S]. All stored endpoints are integers.
    def __init__(self, l, h):
        assert type(l) is type(h) is int and l <= h
        self.l, self.h = l, h

    def __add__(x, y):
        return I(x.l + y.l, x.h + y.h)

    def __sub__(x, y):
        return I(x.l - y.h, x.h - y.l)

    def __mul__(x, y):
        p = [a*b for a in (x.l, x.h) for b in (y.l, y.h)]
        return I(min(p)//S, ceildiv(max(p), S))

    def __truediv__(x, d):
        assert type(d) is int and d > 0
        return I(x.l//d, ceildiv(x.h, d))

    def __pow__(x, k):
        assert type(k) is int and k >= 0
        y = one
        for _ in range(k):
            y = y*x
        return y

    def __lt__(x, y):
        return x.h < y.l


def R(a, b=1):
    return I(a*S, a*S)/b


zero, one, two = R(0), R(1), R(2)


def E(x):
    # exp(-x) by the degree 100 Taylor polynomial at each endpoint.
    assert 0 <= x.l <= x.h <= 10*S
    if x.h == 0:
        return one

    def poly(a):
        l = h = S
        for j in range(100, 0, -1):
            l, h = S-ceildiv(a*h, j*S), S-(a*l)//(j*S)
        return l, h

    return I(poly(x.h)[0]-1, poly(x.l)[1]+1)


def prophet(n, z):
    # Capped prophet at z = exp(-t), and its derivative in t.
    value = zero
    for j in range(1, n+1):
        coef = (2-j)*(-1)**(j+1)*comb(n, j)
        value = value + R(coef)*(one-z**j)/j
    slope = two-two*(one-z)**n-R(n)*z*(one-z)**(n-1)
    return value, slope


# Entry m stores a_m, c_m, exp(-a_m), exp(-c_m), b_m, P_m, K_m.
rows = []
a = c = J = K = H = zero
for m in range(101):
    p, q = E(a), E(c)
    rows.append((a, c, p, q, a+c, two*H-one, K))
    if m == 100:
        break
    a, c = a+p, c+q-p
    J, K = one+(one-p)*J, one+(one-q)*K+q*J
    H = H + R(1, m+1)
    if 24 <= m+1 <= 99:
        b, P = a+c, two*H-one
        assert R(1, 1000) < two*b-P*K*E(H-R(3, 2))

assert R(5187, 1000) < H < R(5188, 1000)
assert R(1, 100) < E(R(46, 10))
assert E(R(4616, 1000)) < R(1, 101)
assert E(R(7, 10)) < R(1, 2)
assert R(394, 1000) < E(R(93, 100))
assert E(R(5)) < R(1, 125)
print("Constants and single test for n = 24..99 passed")


def gain(d, p, t, z):
    # E[min(E_1,t) 1{E_1 >= d}], p = exp(-d), z = exp(-t).
    left, right = p*t, p*(one+d)-z
    if t < d:
        return left
    if d < t:
        return right
    return I(min(left.l, right.l), max(left.h, right.h))


for n in range(5, 24):
    b, P, K = rows[n][4:]
    assert R(1, 100) < R(19*n, 20)*b-P*K

for i in range(40):
    u, t = R(i, 8), R(i+1, 8)
    w, z = E(u), E(t)
    U = A = zero
    for n in range(1, 24):
        a, c, p, q = rows[n-1][:4]
        A = (one-q)*A+q*U+gain(c, q, t, z)
        U = (one-p)*U+gain(a, p, t, z)
        if n >= 5:
            b, P = rows[n][4:6]
            B, D = prophet(n, w)
            assert R(1, 1000) < P*A-b*(B+D/8)
print("Tail and 760 tangent tests for n = 5..23 passed")


def stoploss(x):
    assert x.l >= 0
    if x < R(3, 5):
        return E(x)-E(R(3, 5))/10
    assert R(3, 5) < x
    return R(9, 10)*E((R(10)*x-R(3, 5))/9)


v = f = zero
for n in range(1, 5):
    # With one draw the two values coincide exactly.
    d = zero if n == 2 else v-f
    f, v = f+stoploss(f), v+stoploss(d)
    if n >= 3:
        b, P = rows[n][4:6]
        Y = R(9, 10)*P+prophet(n, E(R(3, 5)))[0]/10
        assert R(1, 2000) < b*Y-v*P
print("Strict counterexamples at n = 3, 4 passed")
