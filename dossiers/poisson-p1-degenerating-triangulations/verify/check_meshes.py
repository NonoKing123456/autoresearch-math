from collections import Counter
from fractions import Fraction as F
from itertools import combinations

from check_paths import determinant, length_squared, require, total


def build(n, periodic):
    # Work in units of the longitudinal step. Dividing by side restores the unit square.
    side = (12 if periodic else 8)*n
    s = F(1,side)
    a, b, y0 = side//4, 3*side//4, side//2
    m = b-a
    defect = 2*n+1
    if periodic:
        height = [F(min(j%6, 6-j%6),2)+2*s*s*(j%2) for j in range(m+1)]
    else:
        height = [F(j%2) if j != defect else s*s for j in range(m+1)]
    path = [(F(a+j), y0+y) for j,y in enumerate(height)]
    caps = [tuple(path[j-1:j+2]) for j in range(1,m)]
    background = []

    def trapezoid(xl, xr, bottom_l, bottom_r, top_l, top_r):
        ll, lr, ur, ul = [(F(x),F(y)) for x,y in
                         ((xl,bottom_l),(xr,bottom_r),(xr,top_r),(xl,top_l))]
        background.extend(((ll,lr,ur),(ll,ur,ul)))

    def rectangles(xs, ys):
        for xl,xr in zip(xs,xs[1:]):
            for yb,yt in zip(ys,ys[1:]):
                trapezoid(xl,xr,yb,yb,yt,yt)

    low_graph = path[::2]
    high_graph = [path[0],*path[1::2],path[-1]]
    low, high = (y0-2,y0+3) if periodic else (y0,y0+2)
    rectangles([p[0] for p in low_graph],range(low+1))
    if periodic:
        for (xl,yl),(xr,yr) in zip(low_graph,low_graph[1:]):
            trapezoid(xl,xr,low,low,yl,yr)
    for (xl,yl),(xr,yr) in zip(high_graph,high_graph[1:]):
        trapezoid(xl,xr,yl,yr,high,high)
    rectangles([p[0] for p in high_graph],range(high,side+1))
    skip = {y0-1,y0+1,y0+2} if periodic else {y0+1}
    ys = [y for y in range(side+1) if y not in skip]
    rectangles(range(a+1),ys)
    rectangles(range(b,side+1),ys)
    return side, s, path, caps, background


def check_family(n, periodic):
    side,s,path,caps,background = build(n,periodic)
    names = 'periodic' if periodic else 'single outlier'
    edge_count = Counter()
    direction = Counter()
    area2 = F(0)
    h2 = F(0)
    bounds = (16,32) if periodic else (9,F(27,2))
    for index, (p,q,r) in enumerate(caps+background):
        twice = determinant(p,q,r)
        require(twice != 0, f'{names} n={n}, degenerate triangle {index}')
        if twice < 0:
            q,r = r,q
            twice = -twice
        area2 += twice
        lengths = [length_squared(u,v) for u,v in ((p,q),(q,r),(r,p))]
        h2 = max(h2,*lengths)
        if index >= len(caps):
            require(twice >= 1, f'{names} n={n}, background area {index}')
            radius2 = lengths[0]*lengths[1]*lengths[2]/(4*twice**2)
            require(radius2 <= bounds[1]**2, f'{names} n={n}, background radius {index}')
        for u,v in ((p,q),(q,r),(r,p)):
            key = tuple(sorted((u,v)))
            edge_count[key] += 1
            direction[key] += 1 if (u,v)==key else -1
    require(area2 == 2*side**2 and 4 <= h2 <= bounds[0], f'{names} n={n}, total area or diameter')
    for (u,v),count in edge_count.items():
        boundary = any(u[d] == v[d] and u[d] in (0,side) for d in (0,1))
        require(count == (1 if boundary else 2) and abs(direction[u,v]) == int(boundary),
                f'{names} n={n}, oriented edge {(u,v)}')
    require(all(abs(p[1]-q[1]) <= q[0]-p[0] for p,q in zip(path,path[1:])), 'path slope')
    require(all(min(x,y,side-x,side-y) >= F(side,4) for x,y in path), 'path clearance')
    stiff = []
    for j, (p,q,r) in enumerate(caps,1):
        t = abs(q[1]-(p[1]+r[1])/2)
        if periodic:
            expected = (F(1,2) if j%3 == 0 else F(0))+2*s*s
            require(t == expected, f'periodic n={n}, height j={j}')
            if j%3:
                stiff.append(set(caps[j-1]))
                lengths = [length_squared(u,v) for u,v in combinations((p,q,r),2)]
                require(lengths[0]*lengths[1]*lengths[2]/(16*t*t) >= 1/(16*s**4),
                        f'periodic n={n}, stiff radius j={j}')
                require(any(1 <= k <= len(caps) and k%3 == 0 for k in range(j-2,j+3)),
                        f'periodic n={n}, nearby thick cap j={j}')
        else:
            defect = 2*n+1
            expected = s*s if j == defect else (1+s*s)/2 if abs(j-defect)==1 else F(1)
            require(t == expected, f'outlier n={n}, height j={j}')
            modified_weight = s**3 if j == defect else s**3/t
            require(s**3 <= modified_weight <= 2*s**3, f'outlier n={n}, modified weight j={j}')
            if j == defect:
                require(2/(t*h2*h2) >= 2/(81*s*s), f'outlier n={n}, mass ratio')
    if periodic:
        require(path[0] in stiff[0] and path[-1] in stiff[-1]
                and all(u&v for u,v in zip(stiff,stiff[1:])), f'periodic n={n}, stiff connectivity')
    print(f'PASS {names} n={n}, triangles={len(caps)+len(background)}, h^2/s^2={h2}, area=1')


def mapped_family(n):
    side,s,path,caps,background = build(n,False)
    bx = [F(0),F(side,4),F(3*side,4),F(side)]
    by = [F(0),F(3*side,8),F(5*side,8),F(side)]
    tx = [F(0),bx[1]-F(1,2),bx[2]-F(1,2),F(side)]
    ty = [F(0),by[1]+F(1,4),by[2]+F(1,4),F(side)]
    def remap(v,old,new):
        k = next(i for i in range(3) if old[i] <= v <= old[i+1])
        return new[k]+(v-old[k])*(new[k+1]-new[k])/(old[k+1]-old[k])
    def point(p):
        return remap(p[0],bx,tx)-F(side,2),remap(p[1],by,ty)-F(side,2)
    h2 = F(0)
    for triangle in caps+background:
        for axis,bounds in enumerate((bx,by)):
            coords = [p[axis] for p in triangle]
            require(any(l <= min(coords) <= max(coords) <= r for l,r in zip(bounds,bounds[1:])),
                    f'mapped n={n}, triangle crosses affine cell')
        mapped = tuple(map(point,triangle))
        require(abs(determinant(*mapped)) >= abs(determinant(*triangle))/4,
                f'mapped n={n}, area reduction')
        h2 = max(h2,*(length_squared(u,v) for u,v in combinations(mapped,2)))
    require(4 <= h2 <= 36, f'mapped n={n}, diameter')
    defect = tuple(map(point,caps[2*n]))
    require(defect == ((F(-1,2),F(1,4)),(F(1,2),F(1,4)+s*s),(F(3,2),F(1,4))),
            f'mapped n={n}, grazing geometry')
    print(f'PASS mapped grazing family n={n}, h^2/b^2={h2}, base=[-1/2,3/2] at y=1/4')


def meshes():
    for n in (4,8,16):
        check_family(n,False)
        check_family(n,True)
        mapped_family(n)
