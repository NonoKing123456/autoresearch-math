"""Finite exact checks for PROOF_NOTE.md. Run with Python 3.10+."""
from collections import Counter
from fractions import Fraction
from math import gcd, lcm

def totients(n):
    phi = list(range(n + 1))
    for p in range(2, n + 1):
        if phi[p] == p:
            for j in range(p, n + 1, p):
                phi[j] -= phi[j] // p
    return phi

def multiply(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            c[i+j] += x*y
    return c

def divide_exact(a, b):
    assert b[-1] == 1
    rem = a.copy()
    quotient = [0] * (len(a) - len(b) + 1)
    for i in reversed(range(len(quotient))):
        x = rem[i + len(b) - 1]
        quotient[i] = x
        for j, y in enumerate(b):
            rem[i+j] -= x*y
    assert not any(rem)
    return quotient

def check_all_subsets(phi):
    # Build cyclotomic polynomials by division, then keep the actual
    # monic LCM polynomial and test divisibility by each q-integer.
    cyclo = {}
    count = 0
    for n in range(1, 14):
        poly = [-1] + [0]*(n-1) + [1]
        for d in range(1, n):
            if n % d == 0:
                poly = divide_exact(poly, cyclo[d])
        cyclo[n] = poly
        assert len(poly)-1 == phi[n]
        if n < 6:
            continue
        upper = range(n//2+1, n+1)
        pairs = range(n//3+1, n//2+1)
        M = sum(phi[2:n+1])
        law_t, law_y = Counter(), Counter()
        for mask in range(1 << n):
            deleted = {k for k in range(1, n+1) if mask & (1 << (k-1))}
            kept = set(range(1, n+1)) - deleted
            orders = {d for k in kept for d in range(2, k+1) if k % d == 0}
            polynomial = [1]
            for d in orders:
                polynomial = multiply(polynomial, cyclo[d])
            for k in kept:
                divide_exact(polynomial, [1]*k)
            y = (M - len(polynomial) + 1)//2
            assert y == sum(phi[d]//2 for d in range(3, n+1)
                            if all(i in deleted for i in range(d,n+1,d)))
            assert (y == 0) == deleted.isdisjoint(upper)
            t = sum(phi[d]//2 for d in upper if d in deleted)
            t += sum(phi[d]//2 for d in pairs if {d, 2*d} <= deleted)
            assert y >= t
            # Integer numerators of probabilities with deletion rate 1/3.
            law_t[t] += 2**len(kept)
            law_y[y] += 2**len(kept)
            count += 1
        assert law_y[0] == 2**len(upper) * 3**(n-len(upper))
        # Expand the exact pair product as a generating polynomial.
        product = Counter({0: 3**(n-len(upper)-len(pairs))})
        for k in upper:
            w = phi[k]//2
            factor = [(0,2), (w,1)]
            if k % 2 == 0 and k//2 in pairs:
                factor = [(0,6), (w,2), (w+phi[k//2]//2,1)]
            updated = Counter()
            for a, mass in product.items():
                for j, c in factor:
                    updated[a+j] += c*mass
            product = updated
        assert product == law_t and sum(product.values()) == 3**n
    print(f"LCM, zero atom and pair product passed for {count:,} subsets")

def check_parity(phi):
    n = len(phi)-1
    expected = {4}
    for p in range(3, n+1, 4):
        if phi[p] != p-1:
            continue
        power = p
        while power <= n:
            expected.add(power)
            if 2*power <= n:
                expected.add(2*power)
            power *= p
    assert expected == {d for d in range(3,n+1) if phi[d] % 4 == 2}
    assert all(phi[d] % 16 == 0 for d in range(32,n+1,32))
    print(f"Parity and divisibility passed through {n:,}")

def check_sieve(phi):
    for z in [2, 9, 20, 45]:
        mu = {1:1}
        for k in range(2,z+1):
            mu[k] = -sum(mu[i] for i in range(1,k) if k%i == 0)
        for b in [1, 2, 3, 5, 6, 12, 31, 210]:
            D = [d for d in mu if mu[d] and gcd(d,b) == 1]
            G = sum(Fraction(1,phi[d]) for d in D)
            rho = {d:d*sum(Fraction(mu[h//d]*mu[h],phi[h])/G
                           for h in D if h%d == 0) for d in D}
            assert rho[1] == 1 and all(abs(rho[d]) <= d for d in D)
            assert sum(rho[d]*rho[f]/lcm(d,f) for d in D for f in D) == 1/G
            assert G >= Fraction(phi[b],b)*sum(Fraction(1,i) for i in range(1,z+1))
    print("Sieve coefficient and quadratic form checks passed for 32 cases")

if __name__ == "__main__":
    values = totients(250_000)
    check_all_subsets(values)
    check_parity(values)
    check_sieve(values)
