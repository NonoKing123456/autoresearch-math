from fractions import Fraction as F
from itertools import combinations, permutations, product

from check_paths import determinant, require, total


def score(triangles):
    """Project with exact Gram-Schmidt on all nodal gradients, including dependent ones."""
    areas = [abs(determinant(*triangle))/2 for triangle in triangles]
    def inner(u,v):
        return total(areas[k//2]*a*b for k,(a,b) in enumerate(zip(u,v)))
    def hat_gradient(nodes, hat):
        p,q,r = nodes
        v,w = F(q==hat)-F(p==hat),F(r==hat)-F(p==hat)
        det = determinant(p,q,r)
        return (v*(r[1]-p[1])-w*(q[1]-p[1]))/det, ((q[0]-p[0])*w-(r[0]-p[0])*v)/det
    def residual(vector,basis):
        for ortho,norm2 in basis:
            scale = inner(vector,ortho)/norm2
            vector = [v-scale*w for v,w in zip(vector,ortho)]
        return vector
    basis = []
    for hat in sorted(set().union(*map(set,triangles))):
        vector = [v for nodes in triangles for v in hat_gradient(nodes,hat)]
        ortho = residual(vector,basis)
        norm2 = inner(ortho,ortho)
        if norm2:
            basis.append((ortho,norm2))
    centroids = [tuple(total(coordinate)/3 for coordinate in zip(*t)) for t in triangles]
    modes = (lambda x,y:(x,F(0)),lambda x,y:(F(0),y),lambda x,y:(y,x))
    columns = [residual([v for x,y in centroids for v in mode(x,y)],basis) for mode in modes]
    require(all(inner(v,w)==0 for v in columns for w,_ in basis), 'Gram-Schmidt orthogonality')
    return [[inner(a,b) for b in columns] for a in columns]


def threshold(gram, level):
    scale = (1,1,2)
    matrix = [[(level*scale[i] if i==j else 0)-g for j,g in enumerate(row)] for i,row in enumerate(gram)]
    minors = []
    for k in (1,2,3):
        for axes in combinations(range(3), k):
            def term(order):
                inversions = sum(a>b for a,b in combinations(order,2))
                result = F((-1)**inversions)
                for row,col in zip(axes,order):
                    result *= matrix[row][col]
                return result
            minors.append(total(term(order) for order in permutations(axes)))
    return all(x>=0 for x in minors)


def sign_sqrt2(a,b):
    if not a:
        return (b>0)-(b<0)
    if not b or (a>0)==(b>0):
        return 1 if a>0 else -1
    diff = a*a-2*b*b
    return ((diff>0)-(diff<0))*(1 if a>0 else -1)


def patches():
    p,q,r,s = [tuple(map(F,x)) for x in ((0,0),(2,0),(0,1),(1,'-1/7'))]
    gram = score(((p,q,r),(p,q,s)))
    ell = [F(-1,3),F(0),F(8,21)]
    require(gram == [[a*b/8 for b in ell] for a in ell], 'two-triangle Gram')
    iso = total(gram[i][j] for i,j in product(range(2),repeat=2))/2
    require(iso==F(1,144) and threshold(gram,F(9,392)) and not threshold(gram,F(9,392)-F(1,10000)),
            'two-triangle score or isotope')
    print(f'PASS two-triangle patch S=9/392, S0={iso}')
    side = 12
    admissible = []
    for k in range(13):
        factor = 2**k
        if 2*(8*factor)**2>side**2:
            break
        for i,j in product(range(side+1),repeat=2):
            if all(a>=4*factor and sign_sqrt2(side,-a-4*factor)>=0 for a in (i,j)):
                admissible.append((i,j,factor))
    require(admissible == [(4,4,1)], f'irrational admissible patch list {admissible}')
    i,j,factor = admissible[0]
    triangles = {}
    for x,y in product(range(side),repeat=2):
        a,b,c,d = [(F(u),F(v)) for u,v in ((x,y),(x+1,y),(x+1,y+1),(x,y+1))]
        for k,t in enumerate(((a,b,c),(a,c,d))):
            u,v = [total(values)/3 for values in zip(*t)]
            if sign_sqrt2(u*u+v*v+2*(i*i+j*j-factor*factor),-2*(u*i+v*j))<0:
                triangles[x,y,k] = t
    both = [(4,5),(5,4),(5,5),(5,6),(6,5),(6,6)]
    expected = {(x,y,k) for x,y in both for k in (0,1)} | {(4,6,0),(6,4,1)}
    require(triangles.keys() == expected, 'irrational centroid membership')
    gram = score(triangles.values())
    a,b,c,d = F(2009,12240), F(-241,12240), F(13,45), F(52,45)
    require(gram == [[a,b,c],[b,a,c],[c,c,d]], f'irrational Gram {gram}')
    require(threshold(gram,F(4)) and not threshold(gram,F(1,2)), 'irrational spectral thresholds')
    print(f'PASS irrational patch count={len(admissible)}, triangles={len(triangles)}, 1/2 < S <= 4')
