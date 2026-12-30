"""Exact certificates for PROOF_NOTE.md. Run with Python 3.10+ without -O."""
from itertools import combinations, product
from math import isqrt

if not __debug__:
    raise RuntimeError("Run with assertions enabled")
a = (1, 1, -1, 1)
b = a + (-1, 1)
na = tuple(-s for s in a)
nb = tuple(-s for s in b)
background, first, other = a+na, b+na, a+nb


def screen():
    p, q = 56233, 20000

    def step(state, t):
        A, B, C, d = state
        E, rem = divmod(A*C-B*B, d)
        assert not rem
        return E, -q*A+q*t*B, p*A-q*q*d, A

    def positive(z):
        A, B, C, _ = z
        return A > 0 and A*C > B*B

    initial = (p, -q, p, 1)
    words = {(): (initial, initial)}
    for k in range(1, 57):
        new = {}
        for w, (u, v) in words.items():
            for t in (1, -1):
                f, g = step(u, t), step(v, -t)
                if positive(f) and positive(g):
                    new[w+(t,)] = f, g
        words = new
        if k in (46, 54):
            n = k+4
            cycles = {w+tail for w in words for tail in product((1, -1), repeat=4)
                      if all(((w+tail)*2)[i:i+k] in words for i in range(1, n))}
            model = first + background*((n-10)//8)
            orbit = {tuple(s*t for t in model[i:]+model[:i])
                     for i in range(n) for s in (1, -1)}
            print("length, paths, cycles", k, len(words), len(cycles))
            assert len(words) == {46: 342, 54: 378}[k]
            assert cycles == orbit and len(orbit) == 2*n
    centers = {w[10:-10] for w in words}
    print("length, paths, centers", k, len(words), len(centers))
    assert (len(words), len(centers)) == (406, 74)
    for w in centers:
        D = [i for i in range(35) if w[i] == w[i+1]]
        gaps = [j-i for i, j in zip(D, D[1:])]
        assert D[0] <= 5 and D[-1] >= 29
        assert set(gaps) <= {4, 6} and gaps.count(6) <= 1


def eye(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def mul(A, B):
    cols = list(zip(*B))
    return [[sum(a*b for a, b in zip(row, col)) for col in cols] for row in A]


def shift(A, t):
    return [[a+t if i == j else a for j, a in enumerate(row)]
            for i, row in enumerate(A)]


def trace(A):
    return sum(row[i] for i, row in enumerate(A))


def trprod(A, B):
    return sum(a*B[j][i] for i, row in enumerate(A) for j, a in enumerate(row))


def transfer(w, x, change=False):
    M = eye(4)
    for i, s in enumerate(w):
        y = x + int(change and i == 3)
        M = mul([[0,1,1,0], [0,0,s,0], [0,0,0,1], [-s,0,s*y,-s]], M)
    return M


def compound(M):
    pairs = list(combinations(range(4), 2))
    return [[M[i][k]*M[j][l]-M[i][l]*M[j][k] for k, l in pairs]
            for i, j in pairs]


def det(A):
    # Fraction-free elimination with row swaps
    M = [row[:] for row in A]
    n = len(M)
    sign = d = 1
    for i in range(n-1):
        if not M[i][i]:
            j = next((j for j in range(i+1, n) if M[j][i]), None)
            if j is None:
                return 0
            M[i], M[j] = M[j], M[i]
            sign = -sign
        for j in range(i+1, n):
            for k in range(i+1, n):
                M[j][k], rem = divmod(M[i][i]*M[j][k]-M[i][k]*M[j][i], d)
                assert not rem
        d = M[i][i]
    return sign*M[-1][-1]


def background_check():
    M = shift([[0]*8 for _ in range(8)], 281)
    for i, s in enumerate(background):
        for j, t in [((i+1)%8, 1), ((i+2)%8, s)]:
            M[i][j] = M[j][i] = -100*t
    minors = [det([r[:i] for r in M[:i]]) for i in range(1, 9)]
    print("background minors", minors)
    assert minors == [281, 68961, 11758041, 1162789521, 257605035401,
                      32511242527681, 752283030248361, 68282065394549441]


def direct_checks():
    """Independent finite examples for the determinant conventions at a rational x."""
    from fractions import Fraction
    x = Fraction(281164886, 10**8)
    den = x.denominator

    def compare(word, h, change=False):
        # h = 0 means an open path. Construct den*(xI - A) directly.
        n = len(word)
        K = shift([[0]*n for _ in word], x.numerator)
        for i, t in enumerate(word):
            for j, sign in ((i+1, 1), (i+2, t)):
                entry = -den*sign*(h if j >= n else 1)
                K[i][j % n] = K[j % n][i] = entry
        if change:
            K[3][3] += den
        direct = det(K)
        M = transfer(word, x, change)
        # These cycles have product -1 and the selected paths product +1.
        predicted = (2*h*trace(M)-2-trace(compound(M)) if h
                     else compound(M)[-1][-1])
        assert direct == predicted*den**n
        return direct

    for s in (5, 6):
        word = first + background*s
        assert compare(word, -1) < 0 < compare(word, 1) < compare(word, 1, True)
    for y, pad in ((first, 2), (other, 3)):
        word = background*pad + first + background*2 + y + background*pad
        assert compare(word, 0) < 0
    print("direct matrix comparisons passed")


def poly(coeff, x):
    y = 0
    for t in coeff:
        y = y*x+t
    return y


def tc(x):
    y = x*x
    return 2*y*y-16*y+13, poly([1,-16,80,-128,40], y)


p10 = [4,-4,-63,64,304,-320,-436,544,-112,-128,16]


def identities():
    for x in range(369):
        P = transfer(background, x)
        H = compound(P)
        B = compound(transfer(first, x))
        t, c = tc(x)
        assert trace(P) == t and trace(H) == c
        g = [1, 2-c, t*t-2*c+2, 2-c, 1]
        d = [u-v for u,v in zip(g+[0], [0]+g)]
        V = eye(6)
        f = [trprod(V, B)]
        for coef in d[1:5]:
            V = shift(mul(H, V), coef)
            f.append(trprod(V, B))
        syl = [[0]*i+row+[0]*(3-i) for row in (g, f) for i in range(4)]
        value = (t*t*poly([1,-16,68,-32,52], x*x)
                 *poly([9,-144,708,-1056,404], x*x)*poly(p10, x)*poly(p10, -x))
        assert det(syl) == value
    print("polynomial identities checked")


# Intervals with integer endpoints in units of 10^-90
S = 10**90


class I:
    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi
        assert self.lo <= self.hi

    def __add__(self, other):
        y = interval(other)
        return I(self.lo+y.lo, self.hi+y.hi)

    __radd__ = __add__

    def __neg__(self):
        return I(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-other)

    def __rsub__(self, other):
        return other + (-self)

    def __mul__(self, other):
        y = interval(other)
        a = [u*v for u in (self.lo, self.hi) for v in (y.lo, y.hi)]
        return I(min(a)//S, -(-max(a)//S))

    __rmul__ = __mul__

    def __truediv__(self, other):
        y = interval(other)
        assert y.lo*y.hi > 0
        return self*I(S*S//y.hi, -((-S*S)//y.lo))

    def __rtruediv__(self, other):
        return interval(other)/self

    def __abs__(self):
        return I(0, max(abs(self.lo), abs(self.hi)))

    def __repr__(self):
        # Display only, truncated outwards to 6 places.
        h = S//10**6
        return f"[{self.lo//h},{-(-self.hi//h)}]e-6"


def interval(x):
    if isinstance(x, I):
        return x
    assert isinstance(x, int)
    return I(x*S)


def sqrt(x):
    return I(isqrt(x.lo*S), isqrt(x.hi*S)+1)


def projectors(A, eig):
    out = []
    for i, u in enumerate(eig):
        F = eye(len(A))
        for j, v in enumerate(eig):
            if i != j:
                F = [[x/(u-v) for x in row] for row in mul(F, shift(A, -v))]
        out.append(F)
    return out


def root():
    L = "2811648859943276596063468205494573571467449920870701067399176"
    lo = int(L)*10**(91-len(L))
    hi = lo+10**(91-len(L))
    x = I(lo, hi)
    dp = [a*(10-i) for i, a in enumerate(p10[:-1])]
    assert poly(p10, I(lo)).hi < 0 < poly(p10, I(hi)).lo
    assert poly(dp, x).lo > 13000*S
    print('root bracket', L, len(L)-1, 'places')
    return x


def check(values, bounds, scale=1):
    assert len(values) == len(bounds)
    for z, (a, b) in zip(values, bounds):
        assert a*S < z.lo*scale <= z.hi*scale < b*S, (z, a, b)


def certify():
    x = root()
    t, c = tc(x)
    w = sqrt(t*t-4*(c-2))
    u, v = (t+w)/2, (t-w)/2
    assert u.lo > v.hi and v.lo > 2*S
    A, B = (u+sqrt(u*u-4))/2, (v+sqrt(v*v-4))/2
    lam = [A, B, 1/B, 1/A]
    mu = [A*B, A/B, interval(1), B/A, 1/(A*B)]
    P = transfer(background, x)
    Q = transfer(first, x)
    Z = transfer(first, x, True)
    F = projectors(P, lam)
    E = projectors(compound(P), mu)
    D = compound(Q)
    print("eigenvalues", lam, mu)
    check([A, B], [(817, 818), (285, 286)], 100)
    for projs, M, N in [(F, Q, Z), (E, D, compound(Z))]:
        a0 = [trprod(G, M) for G in projs]
        a1 = [trprod(G, N)-y for G, y in zip(projs, a0)]
        print("coefficients", a0, a1)
        if projs is F:
            check(a0, [(20,21), (-14,-13), (0,1), (0,1)])
            check(a1, [(5,6), (16,17), (-3,-2), (0,1)])
        else:
            check(a0[1:], [(-19,-18), (7,8), (-2,-1), (0,1)])
            check(a1, [(-469,-468), (68,69), (-8,-7), (-1,0), (0,1)])
    for W, extra in [(D, 0), (compound(transfer(other, x)), 1)]:
        total = interval(0)
        parts = [interval(0) for _ in mu]
        for i,j,k in product(range(5), repeat=3):
            if j == k == 0:
                continue
            row = mul(mul(mul([E[i][-1]], W), E[j]), D)
            coef = mul(row, E[k])[0][-1]
            if (i,j,k) == (0,1,0):
                print("leading", coef)
                check([coef], [(-128,-127) if extra else (-2835,-2834)])
                continue
            pad = (mu[i]/mu[0])*(mu[k]/mu[0])
            ratio = pad*(mu[j]/mu[1])
            term = abs(coef)*ratio*ratio
            if extra:
                term = term*pad
            total += term
            parts[j] += term
        print("error", total, parts)
        assert total.hi < (91 if extra else 736)*S
        # Match the upward rounding to six decimal places in Section 7.
        assert -(-total.hi*10**6 // S) == (90691366 if extra else 735218130)
        limits = (21233,2485,59988,6985,2) if extra else (89309,171212,456777,17918,5)
        assert all(z.hi*1000 < limit*S for z, limit in zip(parts, limits))


if __name__ == "__main__":
    screen()
    background_check()
    direct_checks()
    identities()
    certify()
