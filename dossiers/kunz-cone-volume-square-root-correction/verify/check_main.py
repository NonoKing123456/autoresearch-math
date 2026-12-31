"""Finite sanity checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""

from collections import Counter, defaultdict
from itertools import product
from math import comb, isclose, log
from random import Random


def block(p, i):
    return min(i, p - i)


def triples(p, residues):
    return {(i, j, k) for i in residues for j in residues
            if (k := (i + j) % p) in residues
            and len({block(p, z) for z in (i, j, k)}) == 3}


def six(p, e):
    i, j, k = e
    seq = [(i, j, k), (j, p - k, p - i), (p - k, i, p - j)]
    return seq + [tuple(p - z for z in q) for q in seq]


def check_counts():
    cases = 0
    for p in (3, 5, 7, 11, 13, 17, 19, 23):
        all_res = set(range(1, p))
        constraints = [(i, j, (i+j) % p) for i in all_res for j in all_res
                       if (i+j) % p != 0]
        for r in all_res:
            assert sum(i == j and r in (i, j, k) for i,j,k in constraints) == 2
            assert sum(i != j and r in (i, j, k) for i,j,k in constraints) <= 3*(p-1)
        for mask in range(1 << (p//2)):
            R = {i for i in all_res if mask & (1 << (block(p, i)-1))}
            T = triples(p, R)
            images = [set() for _ in range(6)]
            uses = [Counter() for _ in range(3)]
            degrees = [Counter() for _ in range(3)]
            for e in T:
                i,j,k = e
                uses[0][i,block(p,j)] += 1
                uses[1][k,block(p,i)] += 1
                uses[2][k,block(p,j)] += 1
                for d,z in zip(degrees,e):
                    d[z] += 1
                L = six(p, e)
                for image,q in zip(images,L):
                    image.add(q)
                outputs = Counter(c for a,b,c in L)
                assert len(outputs) == 6
                assert Counter(r for a,b,c in L for r in (a,b)) == {
                    r: 2 for r in outputs}
            assert all(image == T for image in images)
            assert all(max(c.values(), default=0) <= 2 for c in uses)
            assert all(d[r] >= p-2*(p-len(R))-5 for d in degrees for r in R)
            cases += 1
    print("Symmetric residue subsets checked:", cases)


def check_box():
    rng = Random(20261229)
    L = six(7, (1, 2, 3))
    for _ in range(5000):
        upper = {r: rng.uniform(.41, .59) for r in range(1,7)}
        lower = {k: rng.uniform(upper[i]*upper[j], .4) for i,j,k in L}
        deficit = 6*log(.25) - sum(log(upper[i]-lower[i]) for i in upper)
        slack = sum(log(lower[k]/(upper[i]*upper[j])) for i,j,k in L)
        penalty = sum(-log(4*r*(1-r)) for r in
                      (lower[i]/upper[i] for i in upper))
        assert deficit >= 0 and isclose(deficit, slack + penalty, abs_tol=1e-12)
    print("Feasible six-coordinate boxes checked: 5000")


def entropy(counts):
    total = sum(counts)
    return log(total) - sum(c*log(c) for c in counts if c)/total


def check_exposure(p):
    # Levels .20, .35, .50. The only violation has levels (2,2,0).
    n = p-1
    m = n//2
    R = set(range(1,p))
    constraints = [(i,j,(i+j) % p) for i in R for j in R
                   if i <= j and (i+j) % p]
    states = []
    for x in product(range(3), repeat=n):
        u = (-1,) + x
        if all(u[i] != 2 or u[j] != 2 or u[k] != 0 for i,j,k in constraints):
            states.append(u)
    N = len(states)
    bits = {i:1 << (block(p,i)-1) for i in R}
    h = {}
    violations = {}
    for mask in range(1 << m):
        exposed = sorted(i for i in R if mask & bits[i])
        remaining = R.difference(exposed)
        T = triples(p,remaining)
        groups = defaultdict(list)
        for u in states:
            groups[tuple(u[i] for i in exposed)].append(u)
        violations[mask] = 0.
        for i in remaining:
            h[mask,i] = 0.
        for group in groups.values():
            size = len(group)
            counts = {i:Counter(u[i] for u in group) for i in remaining}
            for i,c in counts.items():
                h[mask,i] += size/N * entropy(c.values())
            violations[mask] += sum(counts[i][2]*counts[j][2]*counts[k][0]
                                    for i,j,k in T)/(size**2*N)
    integral = sum(v/(m*comb(m-1,s.bit_count())) for (s,i),v in h.items())/n
    assert integral + 1e-10 >= log(N)/n
    assert violations[0] > 0
    for t in (.01, .1, .25, .5, .76, .95):
        deriv = 0.
        summed_info = 0.
        for (s,i),v in h.items():
            a = s.bit_count()
            b = m-1-a
            deriv += v*t**a*(1-t)**b*(a/t-b/(1-t))
            for j in range(m):
                bit = 1 << j
                if bit == bits[i] or s & bit:
                    continue
                info = v-h[s | bit,i]
                assert info >= -1e-10
                summed_info += info*t**a*(1-t)**(b-1)
        assert isclose(-deriv,summed_info,abs_tol=1e-9)
        lhs = sum(v*t**s.bit_count()*(1-t)**(m-s.bit_count())
                  for s,v in violations.items())
        assert lhs <= (4+2/t)*summed_info + 1e-9
    print(f"Exposure checked for p={p}, {N} feasible ternary states, {2**m} subsets")


if __name__ == "__main__":
    check_counts()
    check_box()
    for prime in (7,11):
        check_exposure(prime)
