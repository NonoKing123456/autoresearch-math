"""Exact cubic checks and numerical Fourier checks using only Python 3."""
from cmath import exp
from fractions import Fraction as Q
from math import pi, prod, sqrt
from random import Random


def cube_trace(X):
    size = range(len(X))
    return sum(X[i][j]*sum(X[j][k]*X[k][i] for k in size)
               for i in size for j in size if X[i][j])


def cubic():
    s = Q(5, 4)
    for k in (2, 3):
        value = s**3-k+(k-s)**3/(5-k)**2
        assert s > (k-s)/(5-k)
        assert (value == 0 if k == 2 else value > 0)
    assert Q(3, 2)**2 > 2 and (4-Q(3, 2))**3 > 4
    # The order-three cyclic example after multiplying M by eight.
    M = [[0]*6 for _ in range(6)]
    for j,a in enumerate((7,4,1)):
        M[j][j], M[3+j][3+j] = a, 8-a
        M[(j+1)%3][j+3] = M[j+3][(j+1)%3] = 2
    X = [[2*v-8*(i==j) for j,v in enumerate(row)] for i,row in enumerate(M)]
    assert sum(row[i] for i,row in enumerate(X)) == cube_trace(X) == 0
    v = [1,0,0,0,0,1]
    for i in range(6):
        for j in range(6):
            assert (sum(M[i][k]*M[k][j] for k in range(6))-5*M[i][j]
                    == 18*v[i]*v[j])
    # Characteristic polynomial of each two-dimensional summand.
    for j,roots in enumerate(((0,5),(0,5),(5,9))):
        x,y = M[(j+1)%3][(j+1)%3],M[3+j][3+j]
        assert sum(roots) == x+y and prod(roots) == x*y-4

    rng = Random(818)
    for n in (3, 4, 27, 28, 29):
        for _ in range(10):
            X = [[0]*(2*n) for _ in range(2*n)]
            for i in range(n):
                for j in range(i+1):
                    h = complex(rng.randrange(-7,8), rng.randrange(-7,8) if i!=j else 0)
                    X[i][j], X[j][i] = h, h.conjugate()
                    X[i+n][j+n], X[j+n][i+n] = -h, -h.conjugate()
                z = complex(rng.randrange(-7,8), rng.randrange(-7,8))
                X[i][i+n], X[i+n][i] = z, z.conjugate()
            assert cube_trace(X) == 0


def fourier():
    rng = Random(8534)
    size = 1024
    circle = [exp(2j*pi*j/size) for j in range(size)]

    def mean(f):
        return sum(f)/size

    for n in (3, 4, 27, 28, 29, 48):
        for repeat in (True, False):
            p = [rng.uniform(.412,.416)*exp(2j*pi*rng.random()) for _ in range(n)]
            if repeat:
                p[1] = p[0]
            t = prod(map(abs,p))
            B = [prod((abs(w)-z*(w/abs(w)).conjugate())/(1-z*w.conjugate())
                      for w in p) for z in circle]
            # H0 has a single pole, so it remains in the rational space.
            H0 = [(1+.7j*z)/(1-z*p[0].conjugate()) for z in circle]
            R = [abs(h)**2 for h in H0]
            F, rem = [0j]*size, [0.]*size
            C = D = 0.
            for phase in (1, -1j):
                H = [(phase*h+b*(phase*h).conjugate())/2 for h,b in zip(H0,B)]
                c = mean(H).real/(1+t)+1j*mean(H).imag/(1-t)
                Y = [h-c-c.conjugate()*b for h,b in zip(H,B)]
                C += abs(c)**2
                D += mean(abs(y)**2 for y in Y)
                assert abs(mean(Y)) < 1e-12
                assert abs(mean(y*b.conjugate() for y,b in zip(Y,B))) < 1e-12
                for j,(b,y) in enumerate(zip(B,Y)):
                    F[j] += c.conjugate()**2*b + 2*c.conjugate()*y
                    rem[j] += abs(y)**2
            # At negative frequencies R - conjugate(F) - rem has zero coefficients.
            difference = [r-f.conjugate()-d for r,f,d in zip(R,F,rem)]
            for k in range(1,n):
                assert abs(mean(v*z**k for v,z in zip(difference,circle))) < 1e-12
            assert mean(abs(f)**2 for f in F) <= C*C+4*C*D+1e-12
            assert mean(R)+1e-12 >= 2*(1-t)*C


def angular_estimates():
    """Test the recurrence and the projection in Sections 7-8."""
    rng = Random(379)
    a = sqrt(2)-1
    for n in (28, 29, 48, 63):
        for eps in (0, 1.e-7, 1.e-4, .005):
            units = [exp(1j*(2*pi*i+eps*rng.uniform(-1,1))/n) for i in range(n)]
            m = [1+eps*rng.uniform(-1,1) for _ in units]
            m = [v/sum(m) for v in m]
            radii = [a+eps*rng.uniform(-1,1)/n for _ in units]
            delta = max(abs(q-a) for q in radii)
            nu = [sum(w*u**j for w,u in zip(m, units)) for j in range(4*n)]
            # Row sum test ensures the minimum singular value hypothesis.
            assert 2*sum(map(abs, nu[1:n])) < .96
            Z = 2*sum((n-j)*abs(nu[j]) for j in range(1,n))
            assert sum(abs(n*w-1) for w in m) <= Z+1.e-12
            for j in range(3*n):
                assert abs(nu[n+j]-nu[n]*nu[j]) <= 5*Z+1.e-12
            sums = [sum(u**j for u in units) for j in range(4*n)]
            for j in range(n,4*n):
                if j % n:
                    assert abs(sums[j]) <= 7*j*Z+1.e-10
            # Independently integrate the product on a Fourier grid.
            grid = [exp(2j*pi*j/512) for j in range(512)]
            B = [prod((q-z/u)/(1-q*z/u) for q,u in zip(radii,units)) for z in grid]
            coeff = [sum(b*z**(-j) for b,z in zip(B,grid))/len(grid)
                     for j in range(1,n)]
            Y = sqrt(sum(abs(v)**2 for v in coeff))
            low = sqrt(2*sum((a**j*abs(sums[j])/j)**2 for j in range(1,n)))
            assert Y <= 6*n*delta+low+.001*Z+1.e-12


if __name__ == "__main__":
    cubic()
    fourier()
    angular_estimates()
    print("Cubic trace, rigidity, Fourier decomposition and angular estimates passed.")
