"""Independent checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""

from collections import Counter
from math import exp, log, pi, sqrt


def factor(poly, step, sign, divide=False):
    """In place multiplication or division by 1 + sign*q^step, truncated."""
    if divide:
        for i in range(step, len(poly)):
            poly[i] -= sign * poly[i - step]
    else:
        for i in range(len(poly) - 1, step - 1, -1):
            poly[i] += sign * poly[i - step]


def gaussian(poly, a, b, step):
    """Multiply by the Gaussian binomial [a+b choose b] in q^step."""
    for i in range(1, b + 1):
        factor(poly, step * (a + i), -1)
        factor(poly, step * i, -1, True)


def counts(limit, h, odd):
    # Euler's product for the unrestricted background in either model.
    background = [1] + [0] * limit
    for k in range(1, limit + 1):
        factor(background, k, 1)
    out = [0] * (limit + 1)
    for arm in range(h):
        leg = h - 1 - arm
        p = background.copy()
        if odd:
            # k is odd, j=k-arm, a the first odd >= j, k=a+2*m.
            # Remove unrestricted parts in [a,k). The leg is a multiset
            # of leg elements in {a,a+2,...,k}, with k counting equal
            # rows below the marked row. Rows of size k above it are free.
            m = arm // 2
            a = 1 + 2 * (arm % 2)
            k = a + 2 * m
            for i in range(a, k, 2):
                factor(p, i, -1)
            gaussian(p, m, leg, 2)
            shift = k + leg * a
        else:
            # Force k=j+arm, choose the leg as a subset of [j,k).
            if leg > arm:
                continue
            j, k = 1, 1 + arm
            for i in range(j, k + 1):
                factor(p, i, 1, True)
            gaussian(p, arm - leg, leg, 1)
            shift = k + leg * j + leg * (leg - 1) // 2
        while shift <= limit:
            for i in range(limit - shift + 1):
                out[i + shift] += p[i]
            shift += (leg + 1) * (2 if odd else 1)
            if shift > limit:
                break
            del p[limit - shift + 1:]
            if odd:
                factor(p, a, -1, True)
                factor(p, k, -1)
                a, k = a + 2, k + 2
            else:
                factor(p, j, 1)
                factor(p, k + 1, 1, True)
                j, k = j + 1, k + 1
    return out


def direct(limit, odd):
    totals = [[0] * (limit + 1) for _ in range(limit + 1)]
    sources = Counter()
    targets = Counter()

    def visit(rows, n, cap):
        # Check the two sides of the size-refined deletion identity (8).
        # A target of size n corresponds to a source of size n+k.
        multiplicities = Counter(rows)
        for j in range(1, limit + 1):
            r = 0
            for k in range(j, limit + 1):
                if r >= limit:
                    break
                for pos in range(multiplicities[k] + 1):
                    if r >= limit:
                        break
                    active = (k % 2 == 1) if odd else (pos == 0)
                    hit = pos < multiplicities[k]
                    if hit:
                        assert active
                        sources[n, j, r, k] += 1
                    if active and (odd or not hit) and n + k <= limit:
                        targets[n + k, j, r, k] += 1
                    r += 1
        for i, k in enumerate(rows):
            for j in range(1, k + 1):
                h = 1 + k - j + sum(b >= j for b in rows[i + 1:])
                totals[h][n] += 1
        for k in range(1, min(cap, limit - n) + 1, 2 if odd else 1):
            visit(rows + [k], n + k, k if odd else k - 1)

    visit([], 0, limit)
    assert sources == targets, odd
    return totals


def check_fixed_hooks():
    """Integrate the fixed-h recurrence before solving it, using w=exp(-x)."""
    mesh, last = 4096, 128
    odd = [0.0] * (last + 1)
    distinct = [0.0] * (last + 1)
    for i in range(mesh):
        w = (i + 0.5) / mesh
        f_odd, f_distinct = 0.5, 1.0  # average the odd-model starting parity
        for h in range(1, last + 1):
            # The factor 1/w from dx cancels w in each hit probability.
            odd[h] += f_odd / mesh
            distinct[h] += f_distinct / ((1 + w) * mesh)
            f_odd = 1 - (1 - w) * f_odd
            f_distinct = 1 - w * f_distinct / (1 + w)
    ratios = [odd[h] / distinct[h] for h in range(1, last + 1)]
    assert ratios[0] < 1 < min(ratios[1:])
    assert abs(ratios[1] - 1.5) < 1e-7
    assert abs(ratios[2] - (2 / 3) / (log(2) - 1 / 8)) < 1e-7
    target = log(4) / log(3)
    assert ratios[-2] < target < ratios[-1]
    assert max(abs(value - target) for value in ratios[-2:]) < 4e-5
    print(f"Fixed-hook ratios checked through h={last}, iterated limit={target:.10f}.")


def check_integrals():
    lo, hi = 0.0, 1.0
    for _ in range(60):
        z = (lo + hi) / 2
        if z**3 + 2*z*z + 2*z > 1:
            hi = z
        else:
            lo = z
    rho = (lo + hi) / 2
    c = pi**2 / (12 * log(rho)**2)
    assert abs(c - 0.7594052005) < 1e-10
    print(f"rho={rho:.13f}, C={c:.13f}")
    m = 100000
    for z in [1.0, 0.8, 0.5, rho, 0.3, 0.1, 0.05]:
        # Midpoint quadrature in x, solving the two endpoint equations.
        a = b = 0.0
        dx = 32 / m
        for i in range(m):
            u = exp((i + 0.5) * dx)
            v = (1 + sqrt(1 + 4*u*(u-1)/z**2)) / 2
            w = u*u/(z*(u+1))
            y = (w + sqrt(w*w + 4*w)) / 2
            a += 1/(2*v-1)
            b += 1/(y+2)
        exact_a = log(1+z)
        exact_b = log((1+2*z+sqrt(1+8*z))/2)/2
        assert abs(a*dx - exact_a) < 5e-6
        assert abs(b*dx - exact_b) < 1e-8
        if z == rho:
            assert abs(exact_a - exact_b) < 1e-14
        else:
            assert (z-rho)*(exact_a-exact_b) > 0
    print("Both integrals and bias signs checked at seven points.")


if __name__ == "__main__":
    check_fixed_hooks()
    check_integrals()
    for odd in [False, True]:
        table = direct(24, odd)
        for h in range(1, 25):
            assert counts(24, h, odd) == table[h], (odd, h)
    print("Deletion identities and direct cell counts checked for n,h <= 24.")
    for h, expected in [(30, 664), (40, 1200), (42, 1325)]:
        a = counts(1500, h, True)
        b = counts(1500, h, False)
        last = max(n for n in range(1, 1501) if a[n] < b[n])
        print(f"h={h}, last reversal through n=1500 at {last}")
        assert last == expected
