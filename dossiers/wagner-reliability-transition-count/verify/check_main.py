"""Exact finite checks for PROOF_NOTE.md. Run with python verify/check_main.py."""
from itertools import combinations
from math import comb, prod
from fractions import Fraction as F
from pathlib import Path

W = [(i,(i+1)%8) for i in range(8)] + [(i,i+4) for i in range(4)]
cube = [(i,i^j) for i in range(8) for j in (1,2,4) if i < (i^j)]
K = [(0,3),(0,6),(0,7),(1,3),(1,4),(1,5),(2,3),(2,4),(2,5),(4,6),(5,7),(6,7)]
P = [(0,1),(0,6),(0,7),(1,2),(1,4),(2,5),(2,7),(3,4),(3,5),(3,6),(4,5),(6,7)]

note = Path(__file__).resolve().parents[1] / 'PROOF_NOTE.md'
lines = {s.strip() for s in note.read_text(encoding='utf-8-sig').splitlines()} if note.exists() else None


def csv(items):
    return ','.join(map(str,items))


def printed(*cells):
    row = '|' + '|'.join(map(str,cells)) + '|'
    if lines is not None:
        assert row in lines, row


def sets(E,k):
    for A in combinations(range(12),k):
        S = {0}
        for _ in range(7):
            for i,(a,b) in enumerate(E):
                if i not in A and (a in S or b in S):
                    S.update((a,b))
        if len(S) == 8:
            yield A


def tangents(E,points,bounds):
    for k,(x,b) in enumerate(zip(points,bounds),3):
        L = list(sets(E,k))
        f = sum(prod(x[i] for i in A) for A in L)
        m = max(sum(prod(x[i] for i in A if i!=j) for A in L if j in A)
                for j in range(12))
        upper = F((12*m)**k, k**k*f**(k-1))
        assert upper <= b
        if E == cube:
            label, params = 'cube','ones'
        elif E == K:
            label, params = 'K',csv(x[i] for i in [0,1,3])
        else:
            label, params = 'P',csv(x[i] for i in [0,1,2,3,9])
        printed(label,k,params,f,m,int(1000*upper))
        print(k,len(L),f,m,'floor(1000*upper)',int(1000*upper))


def control(f):
    # Coefficients of (5+5z)^n f((5+6z)/(5+5z))
    n = len(f)-1
    return [sum(c*5**(n-i)*comb(n-i,j-l)*comb(i,l)*6**l*5**(i-l)
                for i,c in enumerate(f) for l in range(max(0,j-n+i),min(i,j)+1))
            for j in range(n+1)]


def dot(d,M):
    return sum(d[i]*d[j]*M[i][j] for i in range(12) for j in range(12))


def sylvester(M,b):
    # U^T(5M-bI)U, then fraction-free symmetric elimination.
    I = [i for i in range(11) if i!=7]
    T = [[5*M[i][j]-b*(i==j) for j in range(12)] for i in range(12)]
    def entry(i,j):
        a,b = (7 if i<8 else 11),(7 if j<8 else 11)
        return T[i][j]-T[a][j]-T[i][b]+T[a][b]
    R = [[entry(i,j) for j in I] for i in I]
    prev = 1
    while R:
        pivot = R[0][0]
        assert pivot>0
        nxt = [[pivot*x-row[0]*y for x,y in zip(row[1:],R[0][1:])] for row in R[1:]]
        assert all(v%prev==0 for row in nxt for v in row)
        R = [[x//prev for x in row] for row in nxt]
        prev = pivot
    return prev


def rotations(R,G):
    return {(tuple(sorted((i+h)%8 for i in R)),tuple(sorted((i+h)%4 for i in G)))
            for h in range(8)}


def verify(k):
    L = list(sets(W,k))
    f = [sum(sum(i>=8 for i in A)==r for A in L) for r in range(k+1)]
    derivative = [sum(c*(a+b)*comb(k-r,a)*(-1)**a*comb(r,b)*2**b
                      for r,c in enumerate(f) for a in range(k-r+1)
                      for b in range(r+1) if a+b==j+1) for j in range(k)]
    print('k',k,'f',f,'derivative',derivative)
    if lines is not None:
        assert str(k)+'&'+csv(f)+(r'\\' if k<5 else '') in lines
    assert derivative == [[0,-24],[0,-192,-24],[8,-672,-48,64],
                          [56,-1088,-96,640,-160]][k-2]
    H = [[[0]*12 for i in range(12)] for _ in range(k-1)]
    for A in L:
        for i,j in combinations(A,2):
            h = H[sum(m>=8 for m in A if m not in (i,j))]
            h[i][j] -= 1
            h[j][i] -= 1
    V = [-1]*8+[2]*4
    assert all(dot(V,h)%8==0 for h in H)
    B = [dot(V,h)//8 for h in H]
    C = [[control([h[i][j] for h in H]) for j in range(12)] for i in range(12)]
    dets = [sylvester([[col[r] for col in row] for row in C],b)
            for r,b in enumerate(control(B))]
    print('B',B,'last determinants',dets)
    def energy(R,G):
        d = [-int(i in R) for i in range(8)]+[int(i in G) for i in range(4)]
        return [dot(d,h) for h in H]
    reps = [((0,4),(0,1)),((0,2,4,6),range(4)),((0,1,3,6),range(4))]
    X,A,D = [energy(*r) for r in reps]
    printed(k,csv(B),csv(X),csv(A),csv(D))
    assert [d-a for d,a in zip(D,A)] == [[0],[0,2],[-8,8,2],[-16,-24,8,4]][k-2]
    print('X,A,D',X,A,D)
    def check(v):
        return min(control(v))
    def diff(*terms):
        return check([sum(c*v[i] for c,v in terms) for i in range(k-1)])
    geom = [check(X),diff((1,A),(-2,X)),diff((1,D),(-2,X)),
            diff((2,B),(1,X),(-1,A)),diff((2,B),(1,X),(-1,D))]
    assert min(geom)>=0 and (k<4 or min(geom)>0)
    print('geometry',geom)
    printed(k,*geom)
    # Compare against 0, X/2, X, (X+D)/2, D.
    bounds = [[0]*(k-1),X,[2*x for x in X],[x+d for x,d in zip(X,D)],[2*d for d in D]]
    unbalanced = []
    balanced = []
    for q in range(1,5):
        # 40 * (q^2/8 + (2q-3q^2/8+2)/5)
        unbalanced.append(diff((2*q*q+16*q+16,B),(-20,bounds[q])))
        vals = []
        for R in combinations(range(8),q):
            for G in combinations(range(4),q):
                if any((R,G) in rotations(*r) for r in reps):
                    continue
                vals.append(diff((2,energy(R,G)),(-1,bounds[q])))
        balanced.append((len(vals),min(vals)))
    print('unbalanced',unbalanced,'balanced',balanced)
    printed(k,csv(unbalanced),csv(m for n,m in balanced))
    assert [n for n,m in balanced] == [32,164,224,60]
    assert min(unbalanced)>0 and all(m>=0 and (k<4 or m>0) for n,m in balanced)
    assert geom[0]>0 and min(geom[3:])>0


if __name__ == '__main__':
    tangents(cube,[[1]*12]*3,[212,408,384])
    tangents(K,[[a,b,b]+[c]*6+[a,a,b] for a,b,c in
                [(925,1030,1022),(815,1093,1046),(10,18,16)]],[212,408,384])
    tangents(P,[[a,b,c,d,a,a,a,b,b,e,c,b] for a,b,c,d,e in
                [(951,1054,1041,1060,841),(888,1124,1102,1128,622),(4,6,6,6,2)]],
             [212,408,384])
    for k in range(2,6):
        verify(k)
    print('All checks passed.', 'Proof tables matched.' if lines else 'No note present.')

