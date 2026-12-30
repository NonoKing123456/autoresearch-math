"""Numerical cross-check of both parameter families with only the standard library."""
from cmath import exp
from math import pi, sqrt


def require_small(label, error, tol=1e-10):
    if not error < tol:
        raise ArithmeticError(f"{label}: error {error}")
    return error


def initial(m, q, large):
    if large:
        R = sqrt(2 - 0.8*m/q)
        return [0, -R, R, 1/sqrt(5), 0, sqrt(2), 0, R]
    a = 1/(1+sqrt(m))
    b2 = 1-a*a
    c = sqrt((1-a)/2)
    lam = (b2-m*a*a)/((m-2)*b2+a*a)
    T = sqrt(2*m/((m+lam)*(b2+lam*a*a)))
    return [a, a, c, -c, 0, T, T*a*(1+lam), T*sqrt(lam)]


def blocks(m, q, large, params):
    s = q**-0.5

    def phase(t):
        return t + 1j*sqrt(1-t*t)

    def p(t):
        return sqrt(1-(s*t)**2)

    if large:
        alpha, beta, ell, u, y, T, x, delta = params
        r = m**-0.5
        a, f, z = r*alpha, r*beta, r*delta
        c, h, C, H, w = 2/sqrt(5), 1/sqrt(5), 0, phase(u), phase(1-r*ell)
    else:
        a, f, c, C, y, T, x, z = params
        h, H, w = sqrt(1-c*c), sqrt(1-C*C), 1
    b, g = sqrt(1-a*a), sqrt(1-f*f)

    def evaluate(j, e, J, F):
        A = c*j+h*e+s*(x+T*(a*j+b*e))*J+(p(x)+p(T)*(a*j+b*e))*F
        B = phase(y)+C*j+H*e+s*1j*z*(g*j+f*e)*J+(w+p(z)*(f*j-g*e))*F
        return A, B

    return evaluate


def solve(matrix, rhs):
    """Solve a small dense linear system by pivoted elimination."""
    rows = [row+[value] for row, value in zip(matrix, rhs)]
    n = len(rows)
    for i in range(n):
        k = max(range(i,n), key=lambda j: abs(rows[j][i]))
        rows[i], rows[k] = rows[k], rows[i]
        pivot = rows[i][i]
        rows[i] = [z/pivot for z in rows[i]]
        for j in range(n):
            if j != i:
                rows[j] = [z-rows[j][i]*w for z,w in zip(rows[j],rows[i])]
    return [row[-1] for row in rows]


def dot(u, v):
    return sum(a*b for a,b in zip(u,v))


def fit(residual, seed, lower, upper):
    """Damped Gauss-Newton on all nine modes, with strict admissibility bounds."""
    params = seed[:]
    for _ in range(60):
        errors = residual(params)
        if max(map(abs,errors)) < 1e-14:
            return params
        columns = []
        for i,value in enumerate(params):
            step = min(1e-5, (upper[i]-value)/2, (value-lower[i])/2)
            if step <= 0:
                raise ValueError("outside admissible parameter range")
            left, right = params[:], params[:]
            left[i] -= step
            right[i] += step
            columns.append([(a-b)/(2*step) for a,b in zip(residual(right),residual(left))])
        direction = solve([[dot(a,b) for b in columns] for a in columns],
                          [-dot(a,errors) for a in columns])
        for backtrack in range(30):
            trial = [v+dv*2**(-backtrack) for v,dv in zip(params,direction)]
            if all(lo<v<hi for lo,v,hi in zip(lower,trial,upper)):
                next_errors = residual(trial)
                if dot(next_errors,next_errors) < dot(errors,errors):
                    params = trial
                    break
        else:
            break
    return params


def modes(n):
    return ((n-1,0), (-1,sqrt(n)), (-1,-sqrt(n)))


def core_modes(n, orientation):
    """Verify a prime core and evaluate its eigenvalues on the Fourier basis."""
    residues = {j*j % n for j in range(1,n)}
    signs = [0]+[orientation*1j*(1 if j in residues else -1) for j in range(1,n)]
    core = [[signs[i-j] for j in range(n)] for i in range(n)]
    for i,row in enumerate(core):
        require_small("row sum",abs(sum(row)))
        for j in range(n):
            require_small("Hermitian",abs(row[j]-core[j][i].conjugate()))
            require_small("entries",abs(abs(row[j])-(i != j)))
            require_small("square",abs(dot(row, [r[j] for r in core])-(n*(i == j)-1)))
    for k in range(n):
        v = [exp(2j*pi*((k*j) % n)/n)/sqrt(n) for j in range(n)]
        e = dot(core[0],v)/v[0]
        require_small("real eigenvalue",abs(e.imag))
        require_small("eigenvector",max(abs(dot(row,v)-e*u) for row,u in zip(core,v)))
        yield (n-1 if k == 0 else -1), e.real, v


def check_frame(m, q, evaluate):
    d = m*q
    scale = sqrt(2*d-1)
    frame = []
    right = list(core_modes(q,-1))
    for j,e,u in core_modes(m,1):
        for J,F,v in right:
            A,B = evaluate(j,e,J,F)
            # Pick the longer column of S+scale*I in this two-dimensional mode.
            a,b = (scale+A,B.conjugate()) if A >= 0 else (B,scale-A)
            require_small("positive mode",max(abs(A*a+B*b-scale*a),
                                              abs(B.conjugate()*a-A*b-scale*b))/scale**2)
            factor = sqrt(2/(abs(a)**2+abs(b)**2))
            frame.append([factor*(coef*x*y).conjugate() for coef in (a,b) for x in u for y in v])

    def gram_error(vectors, target):
        error = 0
        for i,row in enumerate(vectors):
            conjugates = [x.conjugate() for x in row]
            for j in range(i+1):
                error = max(error, target(dot(conjugates,vectors[j]), i == j))
        return error

    operator = gram_error(frame,lambda x,diag: abs(x-2*diag))
    gram = gram_error(list(zip(*frame)),lambda x,diag: abs(x-1) if diag else abs((2*d-1)*abs(x)**2-1))
    err = require_small("frame",max(operator,gram))
    print(f"  frame shape ({d}, {2*d}), max normalized error {err:.2e}")


def check(m, q, large, dense=False, reverse=False):
    d, s = m*q, q**-0.5
    seed = initial(m, q, large)

    def residual(params):
        evaluate = blocks(m,q,large,params)
        errors = []
        for j,e in modes(m):
            for J,F in modes(q):
                A,B = evaluate(j,e,J,F)
                errors.append((A*A+abs(B)**2)/(2*d-1)-1)
        return errors

    root = sqrt(m)
    if large:
        upper = [root, root, 2*root, 1, 1, 1/s, 1/s, root/s]
        lower = [-v for v in upper]
        lower[2] = 0
    else:
        upper = [1, 1, 1, 1, 1, 1/s, 1/s, 1/s]
        lower = [-v for v in upper]
        lower[5] = lower[7] = 0
        if reverse:
            # At s=0 the simultaneous sign flip of T and x preserves P^2.
            seed[5], seed[6] = -seed[5], -seed[6]
            lower[5], upper[5] = -1/s, 0
    params = fit(residual,seed,lower,upper)
    err = require_small("spectral",max(map(abs,residual(params))))
    print(f"m={m}, q={q}, large={large}, max relative spectral error {err:.2e}")
    if dense:
        check_frame(m,q,blocks(m,q,large,params))


if __name__ == "__main__":
    check(3, 43, False, dense=True)
    for q in (7, 47, 59, 79):
        check(7, q, False, reverse=True)
    check(7, 127, False)
    check(11, 11, True, dense=True)
    check(127, 127, True)
    check(127, 8191, True)
