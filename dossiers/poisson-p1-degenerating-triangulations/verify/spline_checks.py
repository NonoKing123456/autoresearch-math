from functools import lru_cache
from itertools import product
from math import comb, factorial

from exact_common import Q, require, total


@lru_cache(maxsize=None)
def box_spline(d, x):
    # Repeated convolution of a unit box via the divided-difference recurrence.
    if d == 0:
        return Q(0 <= x < 1)
    if not 0 < x < d+1:
        return Q(0)
    return (x*box_spline(d-1,x)+(d+1-x)*box_spline(d-1,x-1))/d


def power_spline_derivative(d, k, x):
    return total((-1)**j*comb(d+1,j)*max(Q(0),x-j)**(d-k)
                 for j in range(d+2))/factorial(d-k)


def hessian_checks():
    # On each open unit interval every expression below has degree at most d.
    # Use d+1 distinct interior nodes per interval to certify a polynomial
    # identity. Integer knots follow from continuity for the identities used
    # in the assembly, and periodicity reduces the two translate defects to
    # one interval.
    cell_checks = 0
    for d in range(1,5):
        for k in range(-1,d+2):
            for m in range(1,d+2):
                x = k+Q(m,d+2)
                require(box_spline(d,x) == power_spline_derivative(d,0,x),
                        ('whole-cell spline formula',d,k,x))
                if d >= 2:
                    require(power_spline_derivative(d,1,x)
                            == box_spline(d-1,x)-box_spline(d-1,x-1),
                            ('whole-cell spline derivative',d,k,x))
                if k == 0:
                    translates = [(i,box_spline(d,x-i)) for i in range(-d,1)]
                    require(total(v for _,v in translates) == 1
                            and total((i+Q(d+1,2))*v for i,v in translates) == x,
                            ('whole-cell reproduction',d,x))
                cell_checks += 1
    for d,m in product(range(1,5),range(-32,97)):
        x = Q(m,16)
        ids = range(x//1-d-1,x//1+1)
        values = [box_spline(d,x-i) for i in ids]
        require(values == [power_spline_derivative(d,0,x-i) for i in ids]
                and total(values) == 1 and total((i+Q(d+1,2))*v for i,v in zip(ids,values)) == x,
                ('spline translate moments',d,x,values))
    points = [Q(x,4) for x in (-9,-5,-2,1,3,5,9,15,19)]
    coeffs = {(i,j):Q(2*i**2-3*i*j+j**3+5,7) for i,j in product(range(-2,3),repeat=2)}
    degrees = ((2,0),(0,2),(1,1))
    for dx,dy in degrees:
        differences = {}
        for i,j in product(range(-2,5),repeat=2):
            differences[i,j] = total((-1)**(m+n)*comb(dx,m)*comb(dy,n)*
                                     coeffs.get((i-m,j-n),Q(0))
                                     for m,n in product(range(dx+1),range(dy+1)))
        for x,y in product(points,repeat=2):
            direct = total(a*power_spline_derivative(4,dx,x-i)*power_spline_derivative(4,dy,y-j)
                           for (i,j),a in coeffs.items())
            shifted = total(a*box_spline(4-dx,x-i)*box_spline(4-dy,y-j)
                            for (i,j),a in differences.items())
            require(direct == shifted, ('spline Hessian',x,y,dx,dy,direct,shifted))
    print(f'Spline polynomial identities: {cell_checks} exact interpolation nodes; '
          '516 translate cases; direct versus differenced Hessian: 243 entries')


def moments_checks():
    # On the contributing piece, X1=z/sqrt(2), X2=(1/2-z)/sqrt(2).
    # All three degree pairs have total degree six, so the radicals cancel.
    endpoint = Q(1,2)
    def integral(p,q):
        coefficients = [(-1)**k*comb(q,k)*endpoint**(q-k) for k in range(q+1)]
        return total(c*(endpoint**(p+k+2)/(p+k+2)+Q(1,4)*endpoint**(p+k+1)/(p+k+1))
                     for k,c in enumerate(coefficients))
    pairs = ((2,4,Q(1,2)),(4,2,Q(1,2)),(3,3,Q(-1)))
    scaled_row = [t*integral(p,q)/(2*8*factorial(p)*factorial(q)) for p,q,t in pairs]
    require(scaled_row[0] == Q(1,47185920) and total(scaled_row) == 0,
            ('scale-independent grazing coefficients',scaled_row))
    for s in map(Q,(2,3,6,12)):
        row = [t*integral(p,q)/(2*8*s**6*factorial(p)*factorial(q))
               for p,q,t in pairs]
        require(row == [v/s**6 for v in scaled_row],
                ('grazing chord',s,row))
        # On the full base, each rotated coordinate is < s, since its
        # unrotated absolute upper bound is 7/4 and s >= 2.
        require(Q(7,4) < s, ('grazing shifted supports',s))

    # Verify the signed forward/backward adjoint with uneven finite support.
    coeffs = {(i,j):Q(2*i*i-3*i*j+j**3+5,7) for i,j in product(range(-2,3),repeat=2)}
    stencil = ((2,0),(0,2),(1,1))
    numbers = {(i,j,d):Q(3*i**3-2*i*j+j*j+d,11+d)
               for i,j,d in product(range(-3,4),range(-3,4),range(3)) if (i-j+d)%3}
    def row(i,j):
        return total((-1)**(m+n)*comb(dx,m)*comb(dy,n)*numbers.get((i+m,j+n,d),Q(0))
                     for d,(dx,dy) in enumerate(stencil)
                     for m,n in product(range(dx+1),range(dy+1)))

    forward = total(a*row(i,j) for (i,j),a in coeffs.items())
    backward = total(v*total((-1)**(m+n)*comb(dx,m)*comb(dy,n)*coeffs.get((i-m,j-n),Q(0))
                            for m,n in product(range(dx+1),range(dy+1)))
                     for (i,j,d),v in numbers.items() for dx,dy in (stencil[d],))
    span = list(product(range(-5,4),repeat=2))
    require(forward == backward and forward != 0
            and all(total(row(i,j)*f(i,j) for i,j in span) == 0
                    for f in (lambda i,j: 1,lambda i,j:i,lambda i,j:j)),
            ('S19 signed adjoint and affine annihilation',forward,backward))

    # Coefficient arrays are indexed by degree in x. Check S9's leading term
    # by differentiating the actual quartic product, including +phi*A.
    for quadratic, fit in product(((Q(1,3),Q(2),Q(1,2)), (Q(3),Q(-1),Q(-1))),
                                  ((Q(1),Q(2),Q(-1,2)), (Q(-3),Q(4),Q(-1,2)))):
        quartic = [total(u*v for i,u in enumerate(quadratic) for j,v in enumerate(fit) if i+j==k)
                   for k in range(5)]
        direct = [Q((k+1)*(k+2))*quartic[k+2]+quadratic[k] for k in range(3)]
        dphi = (quadratic[1],2*quadratic[2])
        dfit = (fit[1],2*fit[2])
        expanded = [2*quadratic[2]*fit[k]+2*total(u*v for i,u in enumerate(dphi)
                                                  for j,v in enumerate(dfit) if i+j==k)
                    for k in range(3)]
        require(direct == expanded and direct[2] == -5*quadratic[2],
                ('S9 Hessian residual',quadratic,fit,direct,expanded))
    mean, moment4 = Q(1,12),Q(1,80)
    require(moment4-mean**2 == Q(1,180),'quadratic projection constant')
    print(f"Grazing chord: scaled modes {scaled_row}; 4 scales; S19 adjoint {forward}; "
          "Hessian leading coefficient -5A and squared residual 1/180")
