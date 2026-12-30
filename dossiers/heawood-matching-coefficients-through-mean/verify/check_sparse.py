"""Exact comparisons in Section 7 when both the tilt and gap approach zero."""
from fractions import Fraction
from functools import lru_cache


def matchings(edges, n):
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    assert all(len(s) == 3 and i not in s for i, s in enumerate(adj))
    for i, s in enumerate(adj):
        for j in range(i):
            assert len(s & adj[j]) <= int(j not in s)  # No 3- or 4-cycle.

    @lru_cache(None)
    def count(mask):
        if not mask:
            return (1,)
        v = (mask & -mask).bit_length() - 1
        rest = mask ^ (1 << v)
        poly = list(count(rest))
        for u in adj[v]:
            if rest & (1 << u):
                for k, a in enumerate(count(rest ^ (1 << u)), 1):
                    if k == len(poly):
                        poly.append(0)
                    poly[k] += a
        return tuple(poly)

    answer = count((1 << n) - 1)
    count.cache_clear()
    return answer


def cyclic(size):
    return matchings(((i, size + (i + d) % size)
                      for i in range(size) for d in (0, 1, 3)), 2 * size)


def multiply(a, b):
    c = [0] * (len(a) + len(b) - 1)
    for i, u in enumerate(a):
        for j, v in enumerate(b):
            c[i+j] += u*v
    return c


def coefficients(f, m, g, r, k):
    # For U=f^m g^r use (fg)U'=(m f'g + r fg')U.
    h = multiply(f, g)
    d = [0] * len(h)
    for i, a in enumerate(f):
        for j, b in enumerate(g):
            d[i+j] += (m*i + r*j)*a*b
    out = [1]
    for l in range(1, k+1):
        total = sum((d[j] - (l-j)*h[j])*out[l-j]
                    for j in range(1, min(l+1, len(h))))
        x, rem = divmod(total, l)
        assert rem == 0 and x >= 0
        out.append(x)
    return out


def scaled(poly, q):
    return [a*q**(14-i) for i, a in enumerate(poly)]


def main():
    p = cyclic(7)
    ref = multiply(p, p)
    odd = matchings((edge for i in range(7) for edge in
                     ((i, (i+1) % 7), (i, i+7), (i+7, 7+(i+2) % 7))), 14)
    cases = (multiply(odd, odd), cyclic(14))
    assert cases[0][5] < ref[5] and cases[1][5] == ref[5] and cases[1][6] < ref[6]
    checks = 0
    for q in (16, 64, 256):
        # Activity 1/q. Choose k within 1/2 of the reference mean.
        blocks = q*q//8
        weights = scaled(ref, q)
        k = round(Fraction(blocks*sum(i*x for i, x in enumerate(weights)), sum(weights)))
        assert 6 <= k <= 695*28*blocks//2308
        a = coefficients(ref, blocks, [1], 0, k)
        for case in cases:
            x = 1 - Fraction(sum(scaled(case, q)), sum(weights))
            for r in (1, q, blocks):
                b = coefficients(ref, blocks-r, case, r, k)
                assert a[:5] == b[:5] and a[5] >= b[5]
                assert all(a[j] > b[j] for j in range(6, k+1))
                checks += k+1
                # Bound 1-B(lambda)/A(lambda)=1-(1-x)^r by two binomial bounds.
                hi = r*x
                lo = hi - r*(r-1)//2*x*x
                relative = Fraction(a[k]-b[k], a[k])
                assert 0 < lo <= hi < 1
                print(f"q={q} k={k} first difference={5 if a[5]>b[5] else 6} "
                      f"r={r} relative deficit={float(relative):.5g} "
                      f"normalized range=[{float(relative/hi):.6g}, {float(relative/lo):.6g}]")
                if q == 256:
                    assert 95*hi < 100*relative < 105*lo
    print(f"Passed {checks} exact sparse coefficient comparisons.")


if __name__ == "__main__":
    main()
