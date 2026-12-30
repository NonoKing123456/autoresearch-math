"""Standard library checks for PROOF_NOTE.md. Run with python verify/check_main.py.

Small matrix checks use rational arithmetic. The projection checks sample
pairs and truncate exponentially small tails, so are diagnostics only.
"""
from fractions import Fraction as F
from math import ceil, exp, fsum, sqrt


def dot(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def check_matrix(n):
    # Form T from B and the two diagonal weights.
    b = [[F(i + 1, 2) * (int(j == i) - int(j == i - 1))
          for j in range(n + 1)] for i in range(1, n + 1)]
    t = [[sum(x[k] * y[k] * F(2, k + 1) for k in range(n + 1))
          + (F(i + 2, i + 1) if i == j else 0)
          for j, y in enumerate(b)] for i, x in enumerate(b)]
    weights = [F(i + 2, 2) for i in range(1, n)]
    for i, row in enumerate(t):
        assert sum(row) == 1 + F(3, 2*i+2) + (i == 0) + (i == n-1)*F(n+2, 2)
        for j in range(i + 1, n):
            assert row[j] == (-weights[i] if j == i+1 else 0)
    aug = [r + [F(i == j) for j in range(n)] for i, r in enumerate(t)]
    for i, row in enumerate(aug):
        pivot = row[i]
        assert pivot > 0
        row[:] = [x / pivot for x in row]
        for j, other in enumerate(aug):
            if j != i:
                other[:] = [x - other[i] * y for x, y in zip(other, row)]
    inv = [r[n:] for r in aug]
    u = [sum(r) for r in inv]
    assert min(map(min, inv)) >= 0 and max(u) <= 1
    x = [(-1)**i * (i+3)**2 for i in range(n)]
    lx = [u[i]*x[i] - dot(r, x) for i, r in enumerate(inv)]
    assert dot(lx, [dot(r, lx) for r in t]) + dot(x, lx) == sum(
        w*u[i]*u[i+1]*(x[i+1]-x[i])**2 for i, w in enumerate(weights))
    return sum(r[i] for i, r in enumerate(inv))


def trace(n):
    # Diagonal of the inverse via bidiagonal elimination.
    pivots = []
    for i in range(1, n+1):
        diag = i + 2.5 + 1.5/i
        pivots.append(diag - ((i+1)/2)**2/pivots[-1] if i > 1 else diag)
    total = entry = 0.
    for i in range(n, 0, -1):
        pivot = pivots[i-1]
        entry = 1/pivot + ((i+2)/(2*pivot))**2 * entry
        total += entry
    return total


lam = sqrt(2)
d = a = 0.25
I, N = 4096, 131072


def profile(i, b):
    scale = lam/(i*(i+1))
    rate = lam/sqrt(i)
    shift = b/sqrt(i)

    def coords(l):
        g = scale*l*((0.5 if l <= i else -0.5) + shift)*exp(-rate*abs(l-i-0.5))
        return g, (scale*l if l <= i else 0) - g

    return coords


def construction(delta):
    b = 9/(16*lam) + delta
    cut = ceil(N**0.75)
    indices = sorted({I, I+1, I+2, I+64, I+640, cut-1, cut, cut+1,
                      2*I, 3*I, N//2, N-1024, N-2, N-1, N})
    profiles = {i: profile(i, b) for i in indices}
    alpha, norm2, heights, q = {}, {}, {}, {}
    windows = {}
    for i, coords in profiles.items():
        width = ceil(30*sqrt(i))
        data = [(l, *coords(l)) for l in range(max(1, i-width), i+width+1)]
        windows[i] = data
        s = fsum(g*r for _, g, r in data)
        assert s > 0
        alpha[i] = 2*s/(d+sqrt(d*d+4*s))
        norm2[i] = fsum(g*g for _, g, _ in data) + alpha[i]**2
        assert abs(s-alpha[i]**2-d*alpha[i]) < 1e-18
        q[i] = 0 if i < cut else d*alpha[i]
        heights[i] = (0.5-b/sqrt(i))*exp(-lam/(2*sqrt(i)))/i + q[i]
    common = I**(-1.5) + d*alpha[I] + norm2[I]
    assert common < a*a/(2*I)
    assert common - a*a/4 < 0
    for k in range(1, I):
        chosen = common - 2*a*a*k/(k+1)**2
        assert chosen < min(0, common - (a*a/4 if k == 1 else 0))
    closest = float('inf')
    for i, data in windows.items():
        for j, coords in profiles.items():
            if i != j:
                diff = fsum(g*(coords(l)[1]-r) for l, g, r in data)
                diff += alpha[i]*(alpha[i]-alpha[j])
                assert diff < 0, (i, j, diff)
                if abs(j-i) == 1:
                    closest = min(closest, -diff*i**2.5/2)
            if i < N and j < N:
                score = heights[j] + profiles[i](j+1)[0]/lam
                assert score >= q[i]-1e-17, (i, j, score, q[i])
                if i == j:
                    assert abs(score-q[i]) < 1e-17
                assert q[i] <= min(d*alpha[i], I**(-1.5))
    print(f"delta={delta}, {len(indices)} projection indices, "
          f"least scaled adjacent margin={closest:.8f}, "
          f"N^1.5 ||p_N||^2={N**1.5*norm2[N]:.8f}")


if __name__ == "__main__":
    for n in range(3, 15):
        assert abs(float(check_matrix(n))-trace(n)) < 1e-12
    print("Exact rational matrix identities passed for n=3,...,14")
    for n in (256, 4096, 65536, 1048576):
        print(f"n={n}, trace/sqrt(n)={trace(n)/sqrt(n):.8f}")
    for delta in (0.01, 0.08, 0.17):
        construction(delta)
