from fractions import Fraction
from itertools import combinations, product
from math import comb

from sympy import Poly, symbols

from finite_fields import Field, require


def binary_cover():
    b, c, X, Y, Z, x, y = symbols("b c X Y Z x y")
    def zero(expression):
        return Poly(expression,b,c,X,Y,Z,x,y,modulus=2).is_zero

    s = b*b
    u = 1+c
    D = X*X+X
    P = X**4+s+u*D*(X+s)
    require(zero(P.diff(X)-u*(X-b)**2), "quartic derivative")
    require(zero(P.subs(X,b)-c*(b+s)**2), "quartic discriminant factor")
    a1 = u*(1+s)
    C = u*u*s*(1+s)*(1+u)
    A = u*u*(1+s+s*s)
    resolvent = Y**3 + a1*Y*Y + u*u*s*Y + u*u*s*(1+s)
    require(zero(resolvent.subs(Y,Z+a1)-(Z**3+A*Z+C)), "depressed resolvent")
    z = x+y
    alpha = x*x*y+y*y*z+z*z*x
    beta = y*y*x+z*z*y+x*x*z
    a = x*x+x*y+y*y
    constant = x*y*z
    require(zero(alpha+beta-constant), "sign resolvent trace")
    require(zero(alpha*beta-(a**3+constant**2)), "sign resolvent norm")
    require(zero(A**3-(c*c+1)*(1+s+s*s)**3*u**4),
            "sign-field coefficient before canceling the denominator")
    require(zero(C**2-u**4*s*s*(1+s)**2*c*c), "sign-field denominator")

    # Derive the transformation at infinity with b representing the
    # fourth root of r^2. Multiplication by Z^4 clears denominators.
    r = b*b
    scaled_D = (1+b*Z)**2+(1+b*Z)*Z
    scaled_linear = 1+(b+r*r)*Z
    target = Z*(1+Z+(r+b)*Z**2)*(1+(b+r*r)*Z)
    require(zero(Z*scaled_D*scaled_linear-target), "quartic at infinity")

    def polynomial(f):
        return Poly(f,b,modulus=2)

    def valuation(f, at):
        g = polynomial(b+at)
        n = 0
        while f.rem(g).is_zero:
            f = f.exquo(g)
            n += 1
        return n

    ratios = [(b,1),(b*b,1),(b+b*b,1),(1+b*b,b),(b*b,1+b)]
    functions = []
    orders = []
    for n,d in ratios:
        numerator = polynomial((d*d+n*d+n*n)**3)
        denominator = polynomial(d*d*n*n*(d+n)**2)
        require(numerator.degree()<=12 and denominator.degree()<=12,"binary sign degree")
        order = tuple(valuation(denominator,i)-valuation(numerator,i) for i in (0,1))
        orders.append(order+(numerator.degree()-denominator.degree(),))
        functions.append((numerator,denominator))
    require(orders==[(2,2,2),(4,4,4),(2,2,4),(2,4,2),(4,2,2)],"binary pole table")
    for (a,b),(c,d) in combinations(functions,2):
        numerator = a*d+b*c
        require(not numerator.is_zero and numerator.degree()<=24,"binary sign pair separation")
    print(f"binary cover: quartic, resolvent, sign and infinity identities verified; poles {orders}")


def contained_planes():
    # Work in F_4 and F_8. Each nonzero 2x2 binary block describes
    # the restrictions of two basis vectors of P to one direct summand.
    for h in ([1,1,1],[1,1,0,1]):
        k = Field(2,h)
        k.check_irreducible()
        Q = k.size
        parameters = tuple(range(2,Q))
        blocks = []
        for a,b,c,d in product((0,1),repeat=4):
            if not (a or b or c or d):
                continue
            row_mask = frozenset(v for v in ((a,c),(b,d)) if any(v))
            directions = []
            for scalar in parameters:
                x = a ^ k.mul(b,scalar)
                y = c ^ k.mul(d,scalar)
                require(x or y,"nonzero block row")
                directions.append(k.quot(y,x) if x else "infinity")
            blocks.append((row_mask,directions))
        cases = 0
        for s in (2,3):
            for active in product(blocks,repeat=s):
                if len(set.union(*(set(rows) for rows,_ in active))) < 2:
                    continue
                observed = sum(len(set(values))==1 for values in
                               product(*(directions for _,directions in active)))
                expected = Q-2 if all(len(rows)==2 for rows,_ in active) else 0
                require(observed==expected,f"block direction rank law Q={Q}, s={s}")
                cases += 1
        bound = Fraction(1,Q**3) + Fraction(Q**3-1,Q**5)  # uniform vector-pair dependence
        require(bound / (1-Fraction(1,Q**3))**2 <= Fraction(2,Q**2),
                f"nonzero-restriction cost Q={Q}")
        print(f"first dependent plane: Q={Q}, {cases} block patterns satisfy the rank-one law")


def signed_completions():
    def plane(a,b):
        return (1<<a)|(1<<b)|(1<<(a^b))
    selected = [plane(a,b) for a,b in (
        (1,2),(4,8),(16,32),(1,4),(2,8),(1,16),(2,32),(4,16),(8,32),(5,10))]
    require(len(set(selected))==len(selected),"distinct sample planes")

    def span(planes):
        points = {0}
        for mask in planes:
            before = points.copy()
            for i in range(1,64):
                if (mask>>i)&1:
                    points.update(x^i for x in before)
        return points

    arrays = []
    for mask in range(1<<len(selected)):
        current = [p for i,p in enumerate(selected) if (mask>>i)&1]
        points = span(current)
        if len(points) == 4**len(current):
            blocked = [i for i,p in enumerate(selected) if not ((mask>>i)&1)
                       and any(x and ((p>>x)&1) for x in points)]
            arrays.append((mask,len(current),sum(1<<i for i in blocked)))

    for roots,r in (([1,2,3],2),([1,3,4],3),([1,4,5,6,7],4)):
        L = len(roots)
        def delta(j,s):
            return sum(((-1)**(j-i)*comb(j,i)*product_value(s+i,roots)
                        for i in range(j+1)),Fraction(0))
        w = [delta(j,0) for j in range(L+1)]
        v = [Fraction(0)]
        for j in range(1,L+1):
            a = max(Fraction(0),*( -delta(j+1,u) for u in range(r)))
            b = max(Fraction(0),*(delta(j-u,u) for u in range(j))) if j<r else Fraction(0)
            v.append(a+b)
        require(all(product_value(s,roots)<=0 for s in range(1,r))
                and all(delta(j,r)<=0 for j in range(L+1)),"sample signed hypotheses")
        for mask in range(1<<len(selected)):
            lower = sum((w[j]-v[j]*(mask&blocked).bit_count()
                         for subset,j,blocked in arrays if subset&mask == subset),Fraction(0))
            require(lower <= (mask==0),f"signed completion pointwise inequality for roots {roots}")
    print("signed completions: 3,072 exact tests on subfamilies of ten planes in F_2^6")


def product_value(x,roots):
    out = Fraction(1)
    for u in roots:
        out *= Fraction(u-x,u)
    return out


def main():
    binary_cover()
    contained_planes()
    signed_completions()


if __name__ == "__main__":
    main()
