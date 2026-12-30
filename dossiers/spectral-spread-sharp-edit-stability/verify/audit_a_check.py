"""Independent adversarial checks for the sharp edit profile. Standard library only."""

from decimal import Decimal as D, getcontext
from itertools import combinations_with_replacement, product
from random import Random


getcontext().prec = 66
ZERO, ONE = D(0), D(1)
ROOT = D(3).sqrt()
M = 2 / ROOT
P = ((1, 1, 0), (1, 0, 1), (0, 1, 0))


def spread(entries, masses):
    """Jacobi diagonalization of the symmetric compression, without a cubic formula."""
    n = len(masses)
    roots = [mass.sqrt() for mass in masses]
    a = [[entries[i][j] * roots[i] * roots[j] for j in range(n)] for i in range(n)]
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    for _ in range(40 * n * n):
        i, j = max(pairs, key=lambda pair: abs(a[pair[0]][pair[1]]))
        cross = a[i][j]
        if abs(cross) < D('1e-55'):
            values = [a[k][k] for k in range(n)]
            return max(values) - min(values)
        tau = (a[j][j] - a[i][i]) / (2 * cross)
        tangent = (ONE if tau >= 0 else -ONE) / (abs(tau) + (1 + tau*tau).sqrt())
        cosine = 1 / (1 + tangent*tangent).sqrt()
        sine = tangent * cosine
        a[i][i] -= tangent * cross
        a[j][j] += tangent * cross
        a[i][j] = a[j][i] = ZERO
        for k in range(n):
            if k != i and k != j:
                left, right = a[k][i], a[k][j]
                a[i][k] = a[k][i] = cosine*left - sine*right
                a[j][k] = a[k][j] = sine*left + cosine*right
    raise AssertionError("Jacobi iteration did not converge")


def check_fractional_matrices():
    # For n=3 the target omits just one diagonal entry. Enumerate without
    # reducing by permutations and retain all three eigenvalues, even for A>0.
    positions = list(combinations_with_replacement(range(3), 2))
    masses = [ONE/3] * 3
    targets = [[[int(i != j or i != v) for j in range(3)] for i in range(3)]
               for v in range(3)]
    ties = 0
    for half_entries in product((ZERO, ONE/2, ONE), repeat=6):
        a = [[ZERO] * 3 for _ in range(3)]
        for (i, j), entry in zip(positions, half_entries):
            a[i][j] = a[j][i] = entry
        d = min(sum(abs(a[i][j] - t[i][j]) for i, j in product(range(3), repeat=2))
                for t in targets) / 9
        excess = spread(a, masses) + d/100 - M
        if d == 0:
            assert abs(excess) < D('1e-50')
            ties += 1
        else:
            assert excess < 0, (half_entries, excess)
    assert ties == 3
    print("729 fractional 3-by-3 matrices, exactly three labeled penalized maximizers")


def predicted_count(c, b, z):
    leading = 2*c*abs(b) + 4*c*z
    if b >= 0:
        return leading + b*b - 2*b*z - z*z
    if b >= -z:
        return leading - 3*b*b - 2*b*z - z*z
    return leading - b*b + 2*b*z + z*z


def check_edit_counts():
    cases = 0
    for n in (3, 30, 60, 90, 120, 150, 210):
        c = n//3
        all_bits = (1 << n) - 1
        for b in range(-(n//30), n//30 + 1):
            for z in range(n//30 - abs(b) + 1):
                sizes = (2*c-b-z, c+b, z)
                x, y, _ = sizes
                starts = (0, x, x+y)
                masks = [((1 << size)-1) << start for size, start in zip(sizes, starts)]
                rows = [sum(mask for mask, bit in zip(masks, row) if bit) for row in P]
                best = n*n
                for w in range(z+1):
                    for v in range(min(y, c-w)+1):
                        amounts = (c-v-w, v, w)
                        if amounts[0] > x:
                            continue
                        # Exchangeability lets one bit mask represent each orbit of S.
                        chosen = sum(((1 << a)-1) << k for a, k in zip(amounts, starts))
                        cost = 0
                        for row, size, a in zip(rows, sizes, amounts):
                            cost += a * (row ^ (all_bits ^ chosen)).bit_count()
                            cost += (size-a) * (row ^ all_bits).bit_count()
                        best = min(best, cost)
                assert best == predicted_count(c, b, z), (n, b, z, best)
                cases += 1
    print(f"{cases} exact finite Hamming distances, including b=0, b=-z and z=0")


def check_heterogeneous_rows():
    # The exceptional vertex sees two independent weights in each bulk class.
    rng = Random(1977)
    profiles = list(product((ZERO, ONE), repeat=4))
    profiles += [tuple(D(rng.randrange(101))/100 for _ in range(4)) for _ in range(24)]
    for n in (60000, 6000000):
        m = n//6
        counts = (2*m-1, 2*m, m, m, 1)
        masses = [D(count)/n for count in counts]
        bulk = [[int(i < 2 or j < 2) for j in range(4)] for i in range(4)]
        largest = ZERO
        for weights in profiles:
            p, q = (weights[0]+weights[1])/2, (weights[2]+weights[3])/2
            for diagonal in (ZERO, D('0.39'), ONE):
                a = [row + [weight] for row, weight in zip(bulk, weights)]
                a.append(list(weights) + [diagonal])
                # Replacing the whole row and column by ones recovers the split.
                gain = n * (M - spread(a, masses))
                largest = max(largest, abs(gain - M*(1-p*p+p*q-q*q)))
        assert largest < D(30)/n, (n, largest)
        print(f"120 heterogeneous rows at n={n}, maximum scaled gain error {largest:.4E}")


def cost_on_ray(h, sign):
    # Raw XOR mass for the optimal target amounts on b=+/-5h, z=3h.
    b, z = sign * 5*h, 3*h
    c = ONE/3
    masses = (1-c-b-z, c+b, z)
    selected = (ZERO, c, ZERO) if sign > 0 else (2*h, c+b, z)
    cost = ZERO
    for i, j in product(range(3), repeat=2):
        inside = selected[i] * selected[j]
        cost += inside if P[i][j] else masses[i]*masses[j] - inside
    return cost, masses


def check_fixed_distances():
    # The tangent ray of the positive branch suffices through cubic order:
    # deviations of the optimal direction of order t change the cost by O(t^4).
    k = 135*ROOT/176
    cubic = -4131*ROOT/2662
    for t in map(D, ('1e-4', '1e-6', '1e-9')):
        observed = []
        for sign in (1, -1):
            lo, hi = ZERO, t
            assert cost_on_ray(hi, sign)[0] > t
            for _ in range(145):
                mid = (lo+hi)/2
                if cost_on_ray(mid, sign)[0] < t:
                    lo = mid
                else:
                    hi = mid
            cost, masses = cost_on_ray(hi, sign)
            assert abs(cost-t) < t*D('1e-41')
            observed.append((M - spread(P, masses) - k*t*t) / t**3)
        assert abs(observed[0] - cubic) < 100*t, (t, observed)
        assert observed[1] - observed[0] > 3, (t, observed)
        print(f"t={t}, positive-ray cubic {observed[0]:.10f}, "
              f"reflected-ray excess {(observed[1]-observed[0]):.8f} t^3")


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit("Verification requires assertions enabled")
    check_fractional_matrices()
    check_edit_counts()
    check_heterogeneous_rows()
    check_fixed_distances()
