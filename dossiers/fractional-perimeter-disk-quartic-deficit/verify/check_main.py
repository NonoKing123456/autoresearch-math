"""Check the rational identities by exact interpolation, using standard Python."""
from fractions import Fraction as F
from math import comb


def ellipse(q):
    # Expand (cosh(2t) + z sinh(2t))^(q/2) through t^4.
    # Keys are powers of t and z. Average z=cos(2 theta) after multiplying.
    delta = {(1, 1): 2, (2, 0): 2, (3, 1): F(4, 3), (4, 0): F(2, 3)}
    power = {(0, 0): 1}
    coefficient = F(1)
    out = [F(1)] + [F(0)]*4
    for j in range(1, 5):
        coefficient *= (q/2-j+1)/j
        new = {}
        for (i, k), c in power.items():
            for (l, m), v in delta.items():
                key = (i+l, k+m)
                if i+l <= 4:
                    new[key] = new.get(key, 0) + c*v
        power = new
        for (i, k), c in power.items():
            if k % 2 == 0:
                out[i] += c*coefficient*F(comb(k, k//2), 2**k)
    assert out[:4] == [1, 0, q*(q+2)/4, 0]
    assert out[4] == q*(q+2)*(3*q*q+6*q-8)/192
    return out[4]


def check(s):
    p = 2-s
    a = s*(s+2)/3
    lam = [F(0), s*p/2]
    for k in range(1, 4):
        lam.append(lam[k]+(lam[k]-lam[k-1])*(2*k+s)/(2*k-s))
    assert lam[2] == 2*s and lam[2]-lam[1] == 3*a/2
    g = 15*a/2 - (lam[4]-lam[1])
    L = (-s*p*(p-1)/2 - s*(lam[4]+2*lam[2])/2 + 6*a)/4
    beta = (s*s-6*s+72)/(16*(12-s))
    assert g == 2*s*(s+2)*(1-s)*(12-s)/((4-s)*(6-s))
    assert L == g*beta
    assert beta-F(3, 4) == -(s+12)*(6-s)/(16*(12-s))
    A = ellipse(s) - a*ellipse(F(1)) + g*(beta-F(3, 4))**2/2
    K = s*(s+2)*(1-s)*(288+34*s*s-5*s**3)/(144*(4-s)*(12-s))
    assert 16*A == 9*K
    return beta, K


# Since j1=s(s+2)/2, lambda_4 and g have denominator dividing
# (4-s)(6-s), ignoring constants. Multiplying the differences above
# by (4-s)(6-s)(12-s)^2 gives polynomials of degree at most 8
# (the largest terms are the ellipse quartic and g times beta^2).
# Nine distinct exact values suffice for polynomial identity.
for i in range(1, 10):
    check(F(i, 10))
print("Eigenvalue, ellipse, optimizer and K identities passed.")

for s in map(F, ["0.00001", "0.2", "0.5", "0.8", "0.99999"]):
    increment = previous = s*(2-s)/2
    for k in range(1, 101):
        increment *= (2*k+s)/(2*k-s)
        ratio = increment/(2*k+1)
        assert 0 < ratio < previous
        previous = ratio
    beta, K = check(s)
    assert K > 0
    print(f"s={float(s):.5f}   beta={float(beta):.9f}   K={float(K):.10g}")
