"""Exact arithmetic checks for the conditional theorem. Run with Python 3."""
from fractions import Fraction as Q
from itertools import product


def multiply(f, g, degree):
    out = [0] * (degree + 1)
    for i, x in enumerate(f):
        for j, y in enumerate(g):
            if i + j <= degree:
                out[i + j] += x * y
    return out


def check_theta():
    # Compute in w = exp(pi*i*tau), discarding w^9 and higher.
    theta2 = [int(i in {m * (m + 1) for m in range(4)}) for i in range(9)]
    theta3 = [sum(i == m*m for m in range(-3, 4)) for i in range(9)]
    theta4 = [(-1)**i * a for i, a in enumerate(theta3)]
    g = multiply(multiply(theta2, theta3, 8), theta4, 8)
    assert g == [1, 0, -3, 0, 0, 0, 5, 0, 0]
    denominator = [1]
    for _ in range(40):
        denominator = multiply(denominator, g[::2], 4)
    inv = [1]
    for n in range(1, 5):
        inv.append(-sum(denominator[j] * inv[n-j] for j in range(1, n+1)))
    assert inv == [1, 120, 7380, 309760, 9971610]
    # Each row represents a horizontal squared norm, per vector in that shell.
    coeff = {}
    for norm2 in (0, 11, 15, 16, 19, 20):
        row = [0] * 6
        for m in range(-5, 6):
            n, rem = divmod(norm2 + m*m, 4)
            if rem == 0 and n <= 5:
                row[n] += 30*m*m - n
        coeff[norm2] = sum(row[5-j] * inv[j] for j in range(5))
    const = coeff[0] + 14280 * coeff[11]
    assert coeff[20] == -5
    assert [const, coeff[16], coeff[15], coeff[19]] == [
        5*x for x in (1614358284, -50, 1248, 10)]
    print("Theta relation verified", coeff)


def E(j):
    return Q(j**4 - j**2, 12)


def W(r):
    return Q(45*r*r - 330*r, 12)


def check_projections():
    assert all((W(Q(k, 3)).denominator == 1) ==
               (k % 2 == 0 and k % 3 in (0, 1)) for k in range(12))
    assert [W(r) for r in (8, 10)] == [20, 100]
    for norm2, cap, target in [(11, 11, 840), (15, 5, 360), (19, 7, 240)]:
        r = Q(norm2, 2)
        excess = 330*r - Q(7140, 4)
        cost = 45*r*r - Q(5, 2)*330*r + Q(9*7140, 16)
        assert cost == target
        if norm2 == 11:
            assert excess == 30 and cost + 2*excess == excess**2
            continue
        assert norm2 + 11 - 2*cap == 16
        # Exhaust the possibilities for projections 5/2 and 7/2.
        rows = []
        for n5, n7 in product(range(16), range(4)):
            if n7 and cap < 7:
                continue
            n3 = (excess - 6*n5 - 12*n7) / 2
            if n3 >= 0 and n3.denominator == 1 and 24*n5 + 120*n7 == cost:
                rows.append((int(n3), n5, n7))
        if norm2 == 15:
            assert rows == [(300, 15, 0)]
        else:
            assert sorted(rows) == [(645, 10, 0), (654, 5, 1), (663, 0, 2)]
    # Count marked projections, using basis (constant, a, c, d).
    for i in range(4):
        one, a, c, d = (int(i == j) for j in range(4))
        b = 1614358284*one - 50*a + 1248*c + 10*d
        n8_2 = 20*a - E(3)*15*c
        n10_3 = 10*d - 5*n8_2
        n10_4 = 300*c
        n10_5 = 14280*7139*one
        upper = n10_3 + n10_4 + n10_5//2
        assert upper == (50972460, -100, 750, 10)[i]
        assert b - upper == (1563385824, 50, 498, 0)[i]
    assert 1563385824 == 2*781692912
    assert 7140 - 100 - (3300 - 4*100) == 4140
    print("Projection and support counts verified")


def check_overlap():
    for t, k in product(range(7), range(51, 101)):
        r = 20 - 2*t
        for m in range(k+1):
            if 32*m*m > r*(10*m + m*m):
                continue
            if m and k - m > 30:
                continue
            assert m == 0
            if 32*k*k > (20 + 2*t)*(10*k + k*k):
                continue
            size = 200 - 2*k
            for n3 in range(size+1):
                n2 = 20*r - size - 2*n3
                if 0 <= n2 <= size - n3:
                    assert (18*n3*n3 > r*(10*n3 + n3*n3)
                            or n2 + E(3)*n3 > W(r))
    print("All overlaps from 51 through 100 excluded by the necessary inequalities")


if __name__ == "__main__":
    check_theta()
    check_projections()
    check_overlap()
