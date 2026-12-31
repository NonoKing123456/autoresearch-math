"""Exact rational checks for the flat-floor three-point maximum. Python 3."""
from fractions import Fraction as F
from decimal import Decimal, getcontext

getcontext().prec = 30

def dec(x):
    return Decimal(x.numerator) / Decimal(x.denominator)

# Coefficient lists in ascending powers of z=(2x-1)^2.
def add(*args):
    out = [F(0)] * max(map(len, args))
    for p in args:
        for i, a in enumerate(p):
            out[i] += a
    return out

def scale(c, p):
    return [c * a for a in p]

def mul(p, q):
    out = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            out[i + j] += a * b
    return out

def avg(p):
    return sum(a / (2*i + 1) for i, a in enumerate(p))

def B(p):
    terms = [a / (4*i + 4) for i, a in enumerate(p)]
    return [avg(p)/2 + sum(terms)] + scale(-1, terms)

def adj(p):
    return [avg(p)/2] + [a / (4*i + 2) for i, a in enumerate(p)]

def evaluate(p):
    twice_a = [F(1, 3), F(-1, 6)]
    p2 = mul(p, p)
    m = add(B(p), scale(-1, mul(twice_a, p)))
    grad = add(mul(twice_a, p2), scale(-2, mul(p, B(p))), scale(-1, adj(p2)))
    value = 1 + avg(mul(p, grad))/2
    centered = add(grad, [-avg(grad)])
    return value, avg(mul(centered, centered)), m

assert evaluate([F(1)])[0] == F(5, 36)

# Independent check of (6) on symmetric piecewise-linear examples.
# Here the variable is s=|2x-1|, so the integral of s^j is 1/(j+1).
def linear_roof_value(a, b):
    p = [a, b]
    assert a + b/2 == 1
    bp = [F(1, 2) + a/4 + b/6, F(0), -a/4, -b/6]
    coeff = [F(1, 6), F(0), -F(1, 12)]
    poly = mul(mul(p, p), add(mul(coeff, p), scale(F(-3, 2), bp)))
    return 1 + sum(c/(i+1) for i, c in enumerate(poly))

assert linear_roof_value(F(1), F(0)) == F(5, 36)
assert linear_roof_value(F(6, 5), F(-2, 5)) == F(5, 36) + F(1, 500)

q = [F(0)] + [F(a, 10**10) for a in
              (-2619467570, -11592441, -14723067, -19136, -289736, -30750)]
q[0] = 1 - avg(q)
assert avg(q) == 1 and all(a < 0 for a in q[1:]) and sum(q) > F(4,5)
value, variance, m = evaluate(q)
m_lower = m[0] + sum(min(a, 0) for a in m[1:])
print("m lower bound", dec(m_lower))
print("Q(q)", dec(value))
print("variance", dec(variance))
print("upper bound", dec(value + F(9,8)*variance / (2*m_lower - F(645,1000))))

# Every assertion uses rational arithmetic. Decimal output is for display only.
assert F(11, 240) < F(43, 200)**2
assert 2*F(13, 40) - 3*F(43, 200) == F(1, 200)
assert m_lower > F(9, 25)
assert 2*F(9, 25) - 3*F(43, 200) == F(3, 40)
assert F(9, 8) / F(3, 40) == 15
assert F(0) <= variance < F(6, 10**21)
assert F(1417923157813867870, 10**19) < value < F(1417923157813867871, 10**19)
assert value + 15*variance < F(1417923157813867872, 10**19)

# Check the tent moment identities as polynomials in t via interpolation.
# mean and mean-square of rows have degree <= 3, squared centered norm <= 4.
for t in map(F, ('0', '1/8', '1/4', '3/8', '1/2', '2/3', '1')):
    z = t*(1-t)
    def row_moment(a, power):
        row = [F(1), 1-a, a]
        poly = row if power == 1 else mul(row, row)
        return a * sum(c/(i+1) for i, c in enumerate(poly))
    mean = row_moment(t, 1) + row_moment(1-t, 1)
    moment = row_moment(t, 2) + row_moment(1-t, 2)
    cross = 4*(1-F(2, 4)+F(1, 9))
    square = 2*(t*t+(1-t)**2) + 2*z*cross
    assert mean == (4+z)/3
    assert moment == (56+27*z)/30
    assert square - 2*moment + mean**2 == (2-z+5*z*z)/45
print("All exact checks passed.")
