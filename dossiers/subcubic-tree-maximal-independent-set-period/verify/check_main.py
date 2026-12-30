"""Check the finite inequalities in PROOF_NOTE.md with integer arithmetic only."""
from itertools import combinations_with_replacement

if not __debug__:
    raise RuntimeError("Run this checker without -O so assertions are active.")

# Each tuple gives the child indices of one rooted tree.
recipes = [
    (), (0,), (1,1), (2,), (3,), (2,2), (4,4), (6,), (7,),
    (4,8), (6,6), (8,8), (6,10), (10,12), (12,12), (10,14),
    (14,14), (6,16), (14,16), (18,18), (10,19), (18,19),
    (19,19), (14,22), (14,23), (14,21), (14,25),
]


def attach(*children):
    """Return size plus one, and the raw (a,s,t)."""
    if not children:
        return 2, (1,1,1)
    n, (a,s,t) = children[0]
    if len(children) == 1:
        return n+1, (t, t+a, s)
    m, (b,v,w) = children[1]
    return n+m, (t*w, t*w+a*v+(s-a)*b, s*v)


trees = []
for recipe in recipes:
    trees.append(attach(*(trees[i] for i in recipe)))
print('Weights:', [n for n, z in trees])
D = 10**15
L = 1331058509485776
nE, (aE,sE,tE) = trees[14]
assert nE == 96 and 0 < aE < sE and tE > 0


def characteristic(k):
    r, h = k**96, D**96
    return r**3 - aE*r**2*h - sE*tE*r*h**2 - (sE-aE)*sE*tE*h**3


assert characteristic(L) < 0 < characteristic(L+1)
print('Root bracket verified')


def lower(tree):
    n, z = tree
    return tuple(c*D**(n+1)//(L+1)**n for c in z)


def upper(tree):
    n, z = tree
    return tuple(1+c*D**(n+1)//L**n for c in z)


lo = list(map(lower, trees))
hi = list(map(upper, trees))


def dot(v,w):
    return sum(a*b for a,b in zip(v,w))


a,s,_ = lo[14]
b,v,_ = hi[14]
assert 0 < a < b < s < v < D
row_lo = (s*(s-b), D*s, D*(D-b))
row_hi = (v*(v-a), D*v, D*(D-a))
Plo = [dot(row_lo,z) for z in lo]
Phi = [dot(row_hi,z) for z in hi]
assert max(Phi[:21])*10**6 < 999974*Plo[22]
assert Plo[21]*10**7 > 9999912*Phi[22]
assert Phi[21]*10**7 < 9999913*Plo[22]
print('Left eigenvector comparisons verified')


def det(x,y,z):
    a,b,c = x
    d,e,f = y
    g,h,i = z
    return a*(e*i-f*h) + b*(f*g-d*i) + c*(d*h-e*g)


def transitions():
    for arity in (1,2):
        for recipe in combinations_with_replacement(range(27), arity):
            if recipe not in recipes and recipe not in [(14,24),(14,26)]:
                yield recipe, upper(attach(*(trees[i] for i in recipe)))


columns = lo + [(-D,0,0)]


def covers(triple,y):
    """Cramer's rule with a free negative first coordinate at index 27."""
    i,j,k = triple
    u,v,w = columns[i],columns[j],columns[k]
    den = det(u,v,w)
    if den == 0:
        return False
    sign = 1 if den > 0 else -1
    r = sign*det(y,v,w)
    if r < 0:
        return False
    s = sign*det(u,y,w)
    if s < 0:
        return False
    t = sign*det(u,v,y)
    if t < 0:
        return False
    mass = (i<27)*r + (j<27)*s + (k<27)*t
    return mass*10**6 <= 999991*abs(den)


triples = [
    (2,10,19), (1,13,27), (1,6,10), (14,15,18), (2,7,10),
    (6,10,18), (2,5,15), (4,13,14), (12,14,23), (1,6,27),
    (0,2,7), (4,19,24), (0,1,2), (1,10,18), (12,14,18),
    (1,13,20), (6,14,20), (16,22,23), (1,2,4), (1,5,10),
    (4,13,20), (10,14,18), (12,13,14),
]
cases = list(transitions())
assert len(cases) == 377 and sum(len(r) == 1 for r,y in cases) == 22
counts = []
for triple in triples:
    remaining = [(r,y) for r,y in cases if not covers(triple,y)]
    counts.append(len(cases)-len(remaining))
    cases = remaining
print('First successful triple counts:', counts)
assert not cases, [r for r,y in cases]
assert counts == [92,89,43,42,26,18,11,9,9,8,5,5,3,3,3,2,2,2,1,1,1,1,1]
print('All 22 unary and 355 binary inequalities verified.')


def path_count(left, right, steps):
    """Unnormalized count and order check for L_steps(left,right)."""
    branch = trees[left]
    for _ in range(steps):
        branch = attach(branch, trees[14])
    n, (a,s,t) = branch
    m, (b,v,w) = trees[right]
    return n+m-2, a*w+t*b+(s-a)*(v-b)


for k in range(4):
    n1, first = path_count(22,22,k)
    n2, second = path_count(22,21,k+3)
    n3, third = path_count(21,21,k+6)
    assert n1 == n2 == n3 == 96*k+2302
    if k == 0:
        assert second > third > first
    else:
        assert first > second > third
print('Initial comparisons verified for k = 0, 1, 2, 3.')

