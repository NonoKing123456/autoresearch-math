"""Standard-library checks for Sections 1-4 and 9. Searches are lower bounds only."""
from cmath import exp
from decimal import Decimal as D, localcontext
from math import hypot, isclose, pi, prod, sqrt
from random import Random

rng = Random(349123)
r = sqrt(2)-1
L = (1+sqrt(2))/2


def formula(n, q):
    return (1+q)*(1+q**n)/((1+q*q)*(1+q**(n-1)))


def peak(n):
    # Bracket the observed maximum by a grid, refine with the log derivative.
    k = max(range(101), key=lambda j: formula(n, j/100))
    lo, hi = (k-1)/100, (k+1)/100
    for _ in range(60):
        q = (lo+hi)/2
        slope = (1/(1+q) + n*q**(n-1)/(1+q**n) - 2*q/(1+q*q)
                 - (n-1)*q**(n-2)/(1+q**(n-1)))
        if slope > 0:
            lo = q
        else:
            hi = q
    return q, formula(n, q)


def cyclic(n, q):
    b = 1/(1+q*q)
    A = [b*(q*q+(1-q*q)/(1+q**(n-1-2*j))) for j in range(n)]
    ev = []
    for j in range(n):
        x, y = A[(j+1) % n], 1-A[j]
        gap = hypot(x-y, 2*b*q)
        ev.extend(((x+y-gap)/2, (x+y+gap)/2))
    assert min(ev) > -1.e-12
    assert abs(max(ev)-formula(n, q)) < 1.e-12


def evaluate(poly, z):
    value = 0j
    for c in reversed(poly):
        value = value*z+c
    return value


def data(p, poly):
    # Rational continuation R=P P^# / (D prod(z-p_i)).
    rev = [v.conjugate() for v in reversed(poly)]
    m = (poly[0]*rev[0]/prod(-z for z in p)).real
    h, c, d, s = [], [], [], []
    for i, z in enumerate(p):
        D = prod(1-z*w.conjugate() for w in p)
        derivative = prod(z-w for j, w in enumerate(p) if j != i)
        v = evaluate(poly, z)*evaluate(rev, z)/(z*D*derivative)
        q = abs(z)
        h.append(v)
        d.append((1-q*q)/(1+q*q))
        s.append(2*q/(1+q*q))
        c.append((v.real+s[-1]*abs(v))/d[-1])
    return m, h, c, d, s


def identities(n):
    p = [rng.uniform(.22, .76)*exp(2j*pi*(j+rng.uniform(-.2,.2))/n)
         for j in range(n)]
    poly = [complex(rng.gauss(0,1), rng.gauss(0,1)) for _ in range(n+1)]
    m, h, c, d, s = data(p, poly)
    t = prod(map(abs, p))
    tau = (1-t)/(1+t)
    E = m+tau*sum(v.real for v in h)
    assert E > -1.e-9
    samples = 512
    B, terms = [], [[], []]
    for k in range(samples):
        z = exp(2j*pi*k/samples)
        D = prod(1-z*w.conjugate() for w in p)
        H = evaluate(poly, z)/D
        residual = m+sum((v*(z+w)/(z-w)).real for v,w in zip(h,p))
        assert isclose(abs(H)**2, residual, abs_tol=1.e-8, rel_tol=1.e-10)
        B.append(t*prod(1-z/w for w in p)/D)
        reflected = B[-1]*H.conjugate()
        terms[0].append((H+reflected)/2)
        terms[1].append((H-reflected)/(2j))
    rhs = 0.
    for term in terms:
        mean = sum(term)/samples
        a, b = mean.real/(1+t), mean.imag/(1-t)
        Y = [f-a*(1+w)-1j*b*(1-w) for f,w in zip(term,B)]
        rhs += 4*a*a+tau*sum(abs(y)**2 for y in Y)/samples
    assert isclose(rhs, E, abs_tol=1.e-8, rel_tol=1.e-10)
    alpha = [u-e*v.real for u,e,v in zip(c,d,h)]
    for i in range(n):
        assert abs(alpha[i]-s[i]*hypot(c[i], h[i].imag)) < 1.e-9
    assert m+sum(c) > 0
    lam = peak(n)[1]
    J = m+sum((e*v.real+(lam-1)*u)/lam for e,v,u in zip(d,h,c))
    assert isclose(lam*J, lam*(m+sum(c))-sum(alpha), abs_tol=1.e-9)
    assert J >= -1.e-8


def search(n):
    q0, lam = peak(n)

    def ratio(x):
        p = [q*exp(1j*theta) for q,theta in zip(x[:n], [0]+x[n:2*n-1])]
        poly = [1]+[complex(a,b) for a,b in zip(x[2*n-1:3*n-1], x[3*n-1:])]
        if min(abs(w-z) for i,w in enumerate(p) for z in p[:i]) < 1.e-6:
            return 0.
        m, h, c, d, _ = data(p, poly)
        return sum(u-e*v.real for u,e,v in zip(c,d,h))/(m+sum(c))

    cyclic_x = ([q0]*n+[2*pi*j/n for j in range(1,n)]
                + [0.]*(n-1)+[1.]+[0.]*n)
    assert abs(ratio(cyclic_x)-lam) < 1.e-10
    best = 0.
    order = list(range(len(cyclic_x)))
    for k in range(5):
        x = [v+rng.gauss(0, .04+.09*k) for v in cyclic_x]
        x[:n] = [min(.85,max(.08,v)) for v in x[:n]]
        score, step = ratio(x), .08
        # Derivative-free coordinate ascent over radii, angles and polynomial.
        for _ in range(100):
            previous = score
            rng.shuffle(order)
            for i in order:
                old = x[i]
                for sign in (-1, 1):
                    trial = x.copy()
                    trial[i] = old+sign*step
                    if i < n and not .04 <= trial[i] <= .91:
                        continue
                    value = ratio(trial)
                    if value > score:
                        x, score = trial, value
            if score == previous:
                step /= 2
                if step < 1.e-7:
                    break
        best = max(best, score)
    assert best <= lam+1.e-8, (best, lam)
    print(f"n={n}   peak={lam:.12f}   best perturbed search={best:.12f}")


def weighted_discrepancy():
    """Resolve the order T^2 Taylor error even when T is below machine epsilon."""
    def tau(x):
        return (1-x)/(1+x)

    with localcontext() as ctx:
        ctx.prec = 150
        for n in (28, 29, 48, 96):
            lo, hi = D('.41420'), D('.41424')
            for _ in range(420):
                a = (lo+hi)/2
                slope = (1/(1+a)+n*a**(n-1)/(1+a**n)-2*a/(1+a*a)
                         -(n-1)*a**(n-2)/(1+a**(n-1)))
                if slope > 0:
                    lo = a
                else:
                    hi = a
            lam, T = formula(n,a), a**n

            def b(x):
                return (tau(x*x)+(lam-1)/tau(x))/lam

            for step in (T, D('.039')/n):
                radii = [a]+[a-step]*(n-1)
                t = prod(radii)
                # The product estimate alone misses this sign.
                assert b(a) < tau(t)
                for weights in ([D(1)]*n, [D(1)]+[D(0)]*(n-1),
                                [D(1)]+[D(1)-step]*(n-1)):
                    mass = sum(weights)
                    m = [w/mass for w in weights]
                    Z0 = sum(abs(n*w-1) for w in m)
                    var = sum(w*(x-a)**2 for w,x in zip(m,radii))
                    discrepancy = sum(w*b(x) for w,x in zip(m,radii))-tau(t)
                    lower = D('.9')*var-6*T*step*Z0-14*n*n*T*step**2
                    assert discrepancy >= lower


if __name__ == "__main__":
    for n in list(range(3, 30))+[48, 96]:
        for q in [.03, .15, r, .8, .99999, peak(n)[0]]:
            cyclic(n, q)
    assert abs(peak(3)[1]-9/8) < 1.e-14
    for n in range(3, 10):
        for _ in range(8):
            identities(n)
    print("Cyclic PSD and norm checks, residue identities and remainders passed.")
    for n in range(3, 7):
        search(n)
    for n in (8, 12, 16, 20):
        gap = L-peak(n)[1]
        print(f"n={n}   gap / leading term={gap/(L*(1-r)*r**(n-1)):.8f}")
    weighted_discrepancy()
    print("High-precision unequal-radius discrepancy checks passed.")
