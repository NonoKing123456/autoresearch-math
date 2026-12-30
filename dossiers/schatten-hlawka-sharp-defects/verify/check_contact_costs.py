"""Finite tests of the contact costs in Appendix T using two-column Gram matrices."""
from mpmath import mp

mp.dps = 165


def inner(v, w):
    return (v.H * w)[0]


def psi(t):
    return t - 1 - mp.log(t)


def spectral(X, p):
    """Schatten norm and paired leading vectors of a matrix with two columns."""
    G = X.H * X
    a, d, b = G[0, 0].real, G[1, 1].real, G[1, 0]
    h = mp.sqrt((a - d)**2 + 4 * abs(b)**2)
    top = (a + d + h) / 2
    low = (a * d - abs(b)**2) / top
    assert low >= -mp.eps * 100 and top > d
    v = mp.matrix([top - d, b])
    v = v / mp.norm(v)
    norm = mp.sqrt(top) * (1 + (max(0, low) / top)**(p / 2))**(1 / p)
    return norm, X * v / mp.sqrt(top), v


def check(p, scale, orientation, masses, tilt):
    ell, q = mp.log(p), p / (p - 1)
    s = scale / (2 * p)
    inputs = []
    for i, mass in enumerate(masses):
        d = (scale * mass / p)**(1 / p)
        w = mp.exp(orientation * 2 * mp.pi * mp.j * i / 3)
        B = (1 + d) * mp.sqrt(s * (1 - s))
        a = (1 + d) * s
        T = mp.matrix([[1 - a, -B / w], [B / w, (d - a) * w]])
        phase = mp.exp(mp.j * tilt * (i - 1) * mp.sqrt(scale) / p)
        inputs.append(T * phase / spectral(T, p)[0])
    total = sum(inputs, mp.zeros(2))
    loss = 1 - spectral(total, p)[0] / 3
    x = p * loss
    D = mp.zero
    left, right = [], []
    for Y in inputs:
        norm, u, v = spectral(total - Y, p)
        D += (2 - norm) / 3
        z = inner(v, right[0]) if right else mp.one
        left.append(u * (z / abs(z)))
        right.append(v * (z / abs(z)))

    e2, R2, scalar, Q, F, alt = (mp.zero,) * 6
    for i, Y in enumerate(inputs):
        j, k = (i + 1) % 3, (i + 2) % 3
        g = inner(right[j], right[k])
        gp = inner(left[j], left[k])
        e2 += abs((g - gp) / loss - orientation * 2 * mp.j * mp.sqrt(3))**2
        Z = left[j] * right[j].H + left[k] * right[k].H
        norm = spectral(Z, q)[0]
        pairing = sum(inner(left[b], Y * right[b]).real for b in (j, k))
        F += norm - pairing
        alt += 2 - pairing
        for b in (j, k):
            R2 += mp.norm(Y * right[b] - left[b])**2 / 6
            scalar += (1 - mp.norm(Y * right[b])**2) / 6
        h = (1 - abs(g)) / 2
        power = p / (p - 2)
        Q += (1 - ((1 - h)**power + h**power)**(1 / power)) / 3
    # In these examples the operator and p-norm pair sums agree to working precision.
    assert abs(D - alt / 3) < mp.mpf("1e-135")
    assert abs(D - R2 - scalar) < mp.mpf("1e-135")
    mass_cost = sum(psi(2 * m / 3) for m in masses) / 3
    phase_cost = mp.mpf(tilt)**2 / 6
    residuals = (
        p * D / (3 * loss) - ell - 2 + mp.log(mp.mpf(3) / 2) - psi(x) - mass_cost - phase_cost,
        p * (scalar - Q) / (3 * loss) - mass_cost,
        p * R2 / (3 * loss) - x - phase_cost,
        x * e2 / 36 - phase_cost / 4,
        p * F / (9 * loss) - mass_cost - 3 * phase_cost / 4,
    )
    err = max(abs(z) for z in residuals)
    assert err < 100 * ell**3 / p, tuple(mp.nstr(z, 8) for z in residuals)
    return x, err


def main():
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for n in (10, 20, 38):
        p = mp.mpf(10)**n + mp.mpf("0.5")
        ell = mp.log(p)
        records = [check(p, scale, sign, tuple(map(mp.mpf, masses)), tilt)
                   for scale in (1 / ell, mp.one, mp.sqrt(ell))
                   for sign in (-1, 1)
                   for masses in ((1.5, 1.5, 1.5), (0.5, 1.5, 2.5))
                   for tilt in (0, 1)]
        x, errors = zip(*records)
        print(f"p=10^{n}+0.5, {len(records)} trials, pL in "
              f"[{mp.nstr(min(x), 6)}, {mp.nstr(max(x), 6)}], "
              f"max profile residual {mp.nstr(max(errors), 6)}")


if __name__ == "__main__":
    main()
