"""Adversarial audit of the exponentially small 3-by-3 gap (requires mpmath).

Besides the proposed trial, perturb x by X*t^2 and y/Y by U*t/sqrt(2-p).
Both perturbations have a nonzero limiting loss on the t^4 scale. Compute
the actual matrix ratio and the finite-p tangent majorant independently.
Run directly with Python; all samples and precision settings are deterministic.
"""
from random import Random

from mpmath import mp


def schatten_power(matrix, p):
    return mp.fsum(s**p for s in mp.svd(matrix, compute_uv=False))


def endpoint(m):
    # t^4 is of order 10^(-1.54*m). Leave guard digits for subtraction.
    with mp.workdps(2*m + 85):
        eps = 1 / mp.mpf(m)
        p = 2 - eps
        q = p / eps
        r = 1 + mp.sqrt(2)
        D = mp.sqrt(r / 2)
        xp = mp.findroot(lambda x: x/(x+1) + 1/(1+x**(-q))
                         - 2/(1+x**(-p)), (2, 3))
        t = xp**(-q/2)
        assert 2 < xp < 3 and mp.eps < t**4 * mp.mpf('1e-60')
        base = mp.sqrt(1 + 1/xp) * (1 + xp**(-q))**(1/(2*q)) / (1 + xp**(-p))**(1/p)
        cost = D**2 * r**2 - r
        k_opt = r*(r+1)/(2*cost)
        conversion = 2*D*(r**2+1)
        limit = (r*(r+1))**2 / (4*cost*conversion)

        def evaluate(X, U, K, J, alpha, phase, boundary=False):
            x = xp + X*t**2
            y_opt = mp.sqrt((1+x)/(1+x**q))
            y = y_opt * (1 + U*t/mp.sqrt(eps))
            # The symmetric rank-one input frame realizes this y and S
            # exactly, even when x and y both depart from their optima.
            S = mp.sqrt(x*(x+1-y*y))
            tangent = y*mp.sqrt(x)/S
            unused = mp.matrix([-tangent, 1, 0]) / mp.sqrt(1+tangent**2)
            z = alpha*mp.expj(phase)*unused + mp.matrix([0, 0, mp.sqrt(1-alpha**2)])
            delta = J if boundary else J*t
            h = K*t*t
            w = mp.matrix([-delta/mp.sqrt(1+x), delta*mp.sqrt(x/(1+x)),
                           mp.sqrt(1-delta**2)])
            N = mp.diag([S, y, 0])
            H = mp.diag([x, 1, 0])
            num = schatten_power(N + h*z*w.H, p)
            den = schatten_power(H + h*w*w.H, p)
            gain = ((num/den)**(1/p) - base) / t**4

            # Check (7) and (18) separately at their natural absolute scale.
            den_floor = x**p + 1 + p*h*(x**(p-1)*abs(w[0])**2 + abs(w[1])**2)
            den_floor += (h*(1-delta**2))**p
            ceiling = S**p + y**p + (h*abs(z[2]))**p
            for i, s in enumerate((S, y)):
                ceiling += p*h*s**(p-1)*mp.re(z[i].conjugate()*w[i])
                ceiling += (p/2)*h**2*s**(p-2)*abs(z[i])**2
            tol = t**4 * mp.mpf('1e-35')
            assert den >= den_floor - tol and num <= ceiling + tol
            if boundary:
                return gain, None

            # Curvature in x comes from (F_2^2)''(r). For the y loss,
            # g_p''(1)=p*eps and Y^p/t^2 tends to r*(r+1).
            loss = (r-1)/(r**2+1)*X**2 + r*(r+1)*U**2
            model = (2*mp.sqrt(r)*(r+1)*K*J*alpha*mp.cos(phase)
                     - (r+1)*K*J**2 + K**2*(r*alpha**2
                       + r**2*(1-alpha**2) - D**2*r**2) - loss) / conversion
            return gain, model

        centered, model = evaluate(0, 0, k_opt, mp.sqrt(r), 1, 0)
        assert abs(model-limit) < mp.mpf('1e-40')
        assert abs(evaluate(0, 0, 0, 1, 1, 0)[0]) < mp.mpf('1e-35')
        assert evaluate(0, 0, k_opt, 1, 1, 0, boundary=True)[0] < 0
        # The thin scalar-loss region, plus boundary and complex directions.
        cases = [(1, 0, 0, 0, 0, 0), (0, 1, 0, 0, 1, 0),
                 (0, -1, k_opt, 0, 0, 0), (0, 0, k_opt, 1, 1, mp.pi/2),
                 (0, 0, k_opt, 1, 1, mp.pi)]
        rng = Random(52317)
        for _ in range(12):
            cases.append((mp.mpf(rng.randint(-8, 8))/8, mp.mpf(rng.randint(-8, 8))/8,
                          k_opt*rng.randint(1, 16)/8, mp.mpf(rng.randint(0, 16))/8,
                          mp.mpf(rng.randint(0, 16))/16, mp.pi*rng.randint(-8, 8)/8))
        errors = []
        for args in cases:
            measured, predicted = evaluate(*args)
            assert predicted <= limit + mp.mpf('1e-35')
            errors.append(abs(measured-predicted))
        error = max(errors)
        assert abs(centered-limit) < eps and error < 20*eps
        print(f'p={mp.nstr(p, 12)}  trial={mp.nstr(centered, 15)}  '
              f'max scaled model error={mp.nstr(error, 7)}')
        return abs(centered-limit), error


if __name__ == '__main__':
    results = [endpoint(m) for m in (40, 100, 303, 1000)]
    assert all(c < a and d < b for (a, b), (c, d) in zip(results, results[1:]))
