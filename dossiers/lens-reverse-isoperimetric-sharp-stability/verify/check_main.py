"""Independent quadrature for the symmetric four-ball cuts. Python 3, stdlib."""
from math import gamma, log2, pi, sqrt


def sphere(j):
    return 2 * pi ** ((j+1)/2) / gamma((j+1)/2)


def simpson(count):
    return [(i/count, (1 if i in (0, count) else 4 if i % 2 else 2)/(3*count))
            for i in range(count+1)]


def losses(n, b, h, grid):
    # Work in z=x_n>=0, x=x_1>=0. Let y be the length of the
    # remaining n-2 coordinates. The graphs for x are X and Y-d.
    # X^2 = q^2-2bz-z^2-y^2, Y^2 = 1-z^2-y^2.
    # The cut is active when X > q-p+(b/d)z.
    q = sqrt(1-b*b)
    d = 1-q+h
    assert 0 < d < b
    p = (2*h+h*h)/(2*d)
    assert q > p
    # ymax^2 = A-B*z-C*z^2.
    A = p*(2*q-p)
    B = 2*b + 2*(q-p)*b/d
    C = 1+(b/d)**2
    zmax = 2*A/(B+sqrt(B*B+4*A*C))
    assert zmax < 1-b
    area = volume = 0.0
    for u, wu in grid:
        # This substitution removes the square root at z=zmax.
        z = zmax*(1-u*u)
        ymax = u*sqrt(zmax*(B+C*(zmax+z)))
        jac = wu*2*zmax*u*ymax**(n-2)
        for v, wv in grid:
            y = v*ymax
            X = sqrt(q*q-2*b*z-z*z-y*y)
            Y = sqrt(1-z*z-y*y)
            weight = jac*wv*v**(n-3)
            # Area element of either unit sphere graph is 1 over
            # the axial distance from its center along x.
            area += weight*(1/X-1/Y)
            volume += weight*(X-Y+d)
    factor = 4*sphere(n-3)
    return area*factor, volume*factor


def lens_gains(n, b, a, grid):
    # Integrate the difference of the two uncut lenses directly.
    scale = 2*sphere(n-2)*(a-b)
    vals = [(1-(b+(a-b)*u)**2, w) for u, w in grid]
    return (scale*sum(w*x**((n-3)/2) for x, w in vals),
            scale*sum(w*x**((n-1)/2) for x, w in vals)/(n-1))


def equal_area(n, a, h, grid):
    def balance(b):
        ds, dv = lens_gains(n, b, a, grid)
        ls, lv = losses(n, b, h, grid)
        return ds-ls, dv-lv, ls, lv

    lo, hi = a-h, a
    assert balance(lo)[0] > 0 > balance(hi)[0]
    for _ in range(55):
        b = (lo+hi)/2
        if b in (lo, hi):
            break
        if balance(b)[0] > 0:
            lo = b
        else:
            hi = b
    b = min((lo, hi), key=lambda x: abs(balance(x)[0]))
    residual, gap, area_loss, vol_loss = balance(b)
    assert abs(residual) < 1e-13 + 1e-6*area_loss
    assert 0 < vol_loss < (1-b*b)/(n-1)*area_loss
    assert gap > 0 and b < a
    return a-b, gap, area_loss, vol_loss


def main():
    grid = simpson(32)
    for n in (3, 4, 7):
        for a in (0.2, 0.5, 0.85):
            hs = [0.001/2**k for k in range(3)]
            vals = [equal_area(n, a, h, grid) for h in hs]
            fine = equal_area(n, a, hs[-1], simpson(64))
            for x, y in zip(vals[-1], fine):
                assert abs(x/y-1) < 0.001
            slopes = [log2(x/y) for x, y in zip(vals[-2], vals[-1])]
            targets = (n/2, n/2, n/2, n/2+1)
            assert all(abs(s-t) < 0.1 for s, t in zip(slopes, targets))
            print(f"n={n} a={a:.2f}  powers for a-b, volume gap, area cut, volume cut:",
                  *(f"{s:.4f}" for s in slopes))
    print("All checks passed.")


if __name__ == "__main__":
    main()
