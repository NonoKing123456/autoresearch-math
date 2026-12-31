"""Independent cusp audit. Run with Python 3 and mpmath."""
from mpmath import mp

mp.dps = 110
TOL = mp.mpf("1e-95")


def section_height(n, loss):
    """Invert the real loss on the first boundary arc, including the cusp."""
    if loss == 0:
        return mp.zero
    assert 0 < loss <= 1 / mp.mpf(n)
    lo, hi = mp.zero, mp.pi / n
    for _ in range(365):
        t = (lo + hi) / 2
        x = 2 * ((n - 1) * mp.sin(t / 2)**2 + mp.sin((n - 1) * t / 2)**2)
        if x < loss:
            lo = t
        else:
            hi = t
    t = (lo + hi) / 2
    return (n - 1) * mp.sin(t) - mp.sin((n - 1) * t)


def trace_tests():
    count = 0
    for n in (64, 65, 257):
        lead = mp.sqrt(mp.mpf(n - 1) / n)
        u = [lead] + [-lead / (n - 1)] * (n - 1)
        moment = mp.fsum(v**3 for v in u)
        # One transverse direction. Also test a tie of opposite leading angles.
        for sign in (-1, 1):
            for d0 in map(mp.mpf, ("0", "1e-20", ".49999999", ".5", ".50000001", ".8", "1")):
                q = [sign * mp.sqrt(1 - d0**2) * v for v in u]
                q[1] += d0 / mp.sqrt(2)
                q[2] -= d0 / mp.sqrt(2)
                i = max(range(n), key=lambda k: abs(q[k]))
                beta = -q[i] / (n - 1)
                dsq = mp.fsum((q[k] - beta)**2 for k in range(n) if k != i)
                assert abs(mp.fsum(v**3 for v in q)) <= moment - dsq / 12 + TOL
                for a in map(mp.mpf, ("1e-8", "1e-5")):
                    xb = 2 * mp.fsum(mp.sin(a*v/2)**2 for v in u)
                    x = 2 * mp.fsum(mp.sin(a*v/2)**2 for v in q)
                    yb = -mp.fsum(mp.sin(a*v) for v in u)
                    y = abs(mp.fsum(mp.sin(a*v) for v in q))
                    assert abs(x - xb) <= a**4 * dsq + TOL
                    assert y <= yb - a**3 * dsq / 72 + a**5 * dsq + TOL
                    count += 1
    print(f"{count} signed trace estimates passed")


def local_tests(n, sign):
    # The Fourier multipliers of U are unit phases with an arithmetic progression.
    # A two-row rotation changes |U|^2 by a rank-one matrix g * delta^T.
    phi = sign * mp.mpf("1e-6") / n**2
    roots = [mp.expjpi(mp.mpf(2*k)/n) for k in range(n)]
    row = [mp.fsum(mp.expj(k*phi) * roots[(k*(1-j)) % n]
                   for k in range(n)) / n for j in range(n)]
    probs = [abs(v)**2 for v in row]
    spectrum = [mp.fsum(p * roots[(k*j) % n] for j, p in enumerate(probs))
                for k in range(n)]
    assert abs(mp.fsum(probs) - 1) < TOL
    assert abs(spectrum[1]/roots[1] -
               ((n-1)*mp.expj(phi) + mp.expj(-(n-1)*phi))/n) < TOL

    for sep, factor, phase in [(1, "0", 0), (1, "1e-18", 0),
                                (n-1, "-.07", 2), (n//2, ".08", 1)]:
        angle = mp.mpf(factor) * mp.mpf("1e-6") / n
        first = [mp.cos(angle)*row[j] + mp.expj(phase)*mp.sin(angle)*row[(j-sep) % n]
                 for j in range(n)]
        delta = [abs(v)**2 - p for v, p in zip(first, probs)]
        delta_hat = [mp.fsum(delta[j]*roots[(j*k) % n] for j in range(n))
                     for k in range(n)]
        g_hat = [(1-roots[(-k*sep) % n])/n for k in range(n)]
        # Fix the Fourier coefficient of mode 1 to 1 and solve for delta^T v.
        def coupling(lam):
            regular = mp.fsum(delta_hat[k]*g_hat[k]/(lam-spectrum[k])
                              for k in range(n) if k != 1)
            return delta_hat[1]/(1-regular)

        lam = spectrum[1]
        for _ in range(10):
            lam = spectrum[1] + g_hat[1]*coupling(lam)
        strength = coupling(lam)
        coeff = [1 if k == 1 else g_hat[k]*strength/(lam-spectrum[k])
                 for k in range(n)]
        v = [mp.fsum(coeff[k]*roots[(k*j) % n] for k in range(n)) for j in range(n)]
        # Check the eigenpair in site coordinates, squaring the second rotated
        # row independently of delta and of the determinant calculation.
        for i in range(n):
            entries = [row[(j-i) % n] for j in range(n)]
            if i == 0:
                entries = first
            if i == sep:
                entries = [mp.cos(angle)*v0 - mp.expj(-phase)*mp.sin(angle)*w0
                           for v0, w0 in zip(entries, row)]
            result = mp.fsum(abs(entry)**2 * value for entry, value in zip(entries, v))
            assert abs(result - lam*v[i]) < TOL

        z = lam / roots[1]
        assert n**3 * abs(z-1) <= mp.mpf("1e-12")
        slack = section_height(n, n*(1-z.real)) - n*abs(z.imag)
        if angle == 0:
            assert abs(slack) < TOL
        else:
            assert slack > TOL, (n, sign, sep, factor, slack)
        print(f"local n={n}, sign={sign}, separation={sep}, factor={factor}, "
              f"boundary slack={mp.nstr(slack, 6)}")


def escapes(n):
    root = mp.expjpi(mp.mpf(2)/n)
    # Solve the single-card characteristic polynomial in lambda itself.
    def poly(lam):
        return lam**(n-2) * (2*lam-1) - 1
    lam = mp.findroot(poly, root, df=lambda w: w**(n-3)*(2*(n-1)*w-(n-2)),
                      solver="newton")
    assert abs(poly(lam)) < mp.mpf("1e-80")
    z = lam/root
    height = section_height(n, n*(1-z.real))
    ratio = n*z.imag/height
    dist = n**3 * abs(lam-root)
    assert ratio > 1 and 0 < dist < 40
    print(f"escape n={n}, scaled distance={mp.nstr(dist, 14)}, "
          f"height ratio={mp.nstr(ratio, 14)}")
    return ratio, dist


if __name__ == "__main__":
    trace_tests()
    assert section_height(64, 0) == 0
    for size in (64, 65):
        for direction in (-1, 1):
            local_tests(size, direction)
    for size in (64, 65, 1024, 10**7):
        final_ratio, final_dist = escapes(size)
    assert abs(final_ratio - 3/mp.sqrt(2)) < mp.mpf("1e-6")
    assert abs(final_dist - 4*mp.pi**2) < mp.mpf("1e-10")
