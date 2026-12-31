"""Local algebra over rational function fields; no numerical evaluation."""
from sympy import symbols, diff, cancel, fraction, Poly, Rational, Integer, QQ

def require(condition, detail):
    if not condition:
        print("FAILED", detail)
        raise SystemExit(1)

def same(left, right, label):
    residue = cancel(left - right)
    require(residue == 0, (label, residue))

def hyper(y):
    return (y-1/y)/2, (y+1/y)/2

# First step defect for a directed endpoint and its reverse.
r, b, j, l, H, S, f, a, avg, u = symbols('r b j l H S f a avg u')
A = r*j+b*l
gap = (1-r)*j/(1-A)
same(gap, j*(1-r+r*gap)+b*l*gap, 'two point resolvent')
jp, jm = (a+H*f)/2, (a-H*f)/2
same((f*jp*(f-S)-f*jm*(-f-S))/(1-a),
     f**2*(a-H*S)/(1-a), 'paired contraction')
phi = (u-H*S)/(1-u)
same(phi - phi.subs(u,avg) - (u-avg)*diff(phi,u).subs(u,avg),
     (1-H*S)*(u-avg)**2/((1-u)*(1-avg)**2), 'convex remainder')

x, y, dx, dy = symbols('x y dx dy')
ax, ay = H*x+dx, H*y+dy
same(x**3*y+y**3*x-2*x**2*y**2, x*y*(x-y)**2, 'moment off-diagonal')
same(x*x*(ax-H*S)/(1-ax), (x*x*dx+H*x*x*(x-S))/(1-ax), 'split defect')
same(x*x*y*(x-y)/(1-ax)+y*y*x*(y-x)/(1-ay),
     x*y*(x-y)*(x-y+y*dx-x*dy)/((1-ax)*(1-ay)), 'density pair')
print('B3-B4/C2a: resolvent, contraction, tangent remainder, moment and density identities exact')

# Differentiate an arbitrary ordered term s_i^2 in N and c_j in Z.
# Recover the two-index numerator of N Z (log w)'.
v, t = symbols('v t')
sx, cx = hyper(x)
sy, cy = hyper(y)
def rate(expr):
    return v*x*diff(expr,x)+t*y*diff(expr,y)
same(rate(sx**2)*cx/2-sx**2*rate(cx), v*sx, 'diagonal')
same(rate(sx**2)*cy/2+rate(sy**2)*cx/2-sx**2*rate(cy)-sy**2*rate(cx),
     v*sx*cy/cx+t*sy*cx/cy+(sx**2*cy-sy**2*cx)*(v*sx/cx-t*sy/cy),
     'covariance pair')
d, k = symbols('d k')
same(x*diff(sx/(cx+d-1),x), (1+(d-1)*cx)/(cx+d-1)**2, 'axis')
same(x*diff(sx/cx,x)/d, 1/(d*cx**2), 'all coordinates equal')
same(1/k-k*sx**2/(k*cx+d-k)**2,
     (k**2+2*k*(d-k)*cx+(d-k)**2)/(k*(k*cx+d-k)**2), 'equal support')
print('C1/C3: diagonal and unordered pair derivatives, axis, diagonal and k-support formulas exact')

z, m, h = symbols('z m h')
def ds(expr):
    return -z*diff(expr,z)
square = (m+z*z)/(m+z)**2
# Differentiate log and inverse square root directly as functions of square.
log2 = cancel((square*ds(ds(square))-ds(square)**2)/(2*square**2))
inv2 = cancel((3*ds(square)**2-2*square*ds(ds(square)))/(4*square**2))
D = m*z/(m+z)**2
same(log2/D, 2*z*((m+z)/(m+z*z))**2-1, 'log curvature')
same((inv2+log2)/D, m*z*(1-z)**2/(m+z*z)**2, 'inverse curvature')
for point, sign in ((Rational(3,4), 1), (Rational(1,4), -1)):
    for name, expr in [('log',sign*log2),('reciprocal',-sign*inv2)]:
        num, den = fraction(cancel(expr.subs({z:point, m:1+h})))
        for part in (num,den):
            poly = Poly(part,h,domain=QQ)
            coeffs = poly.all_coeffs()
            require(poly.eval(0)>0 and all(c>=0 for c in coeffs), (point,name,poly))
        print('z=%s m=1+h h>=0 %s sign=%+d degrees=%d/%d positive constants, nonnegative coefficients' %
              (point,name,sign if name=='log' else -sign,Poly(num,h).degree(),Poly(den,h).degree()))
print("ALL CHECKS PASSED")
