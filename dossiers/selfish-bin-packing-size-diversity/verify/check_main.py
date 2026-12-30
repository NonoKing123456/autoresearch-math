"""Exact finite checks for PROOF_NOTE.md. Run with python verify/check_main.py."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations_with_replacement, product


def denominator(k):
    if k % 2:
        return 3 * (2 ** ((k - 1) // 2) - 1)
    return 4 * 2 ** ((k - 2) // 2) - 3


def inventory(packing):
    items = Counter()
    for pattern, count in packing.items():
        assert count > 0 and sum(pattern) <= 1
        for size in pattern:
            items[size] += count
    return items


def check_construction(k):
    odd = k % 2
    m = (k - 2 - odd) // 2
    d = [F(3, 1000 * 3**i) for i in range(m + 1)]
    a = [F(27, 100) - x for x in d]
    c = F(23, 100)
    b = [c + F(5, 2) * x for x in d]
    large = F(1, 2) + d[m] / 4
    # Four copies make every multiplicity integral, including when m = 0.
    eq = Counter({(large,): 4 * denominator(k)})
    opt = Counter()
    if odd:
        eq[(a[0],) * 3] = 4
    for i in range(1, m + 1):
        copies = 4 * (3 * 2 ** (i - 1) if odd else 2**i)
        eq[(a[i], a[i], b[i])] = copies
        if not odd and i == 1:
            opt[(large, b[1], b[1])] = copies // 2
        else:
            opt[(large, a[i - 1], b[i])] = copies
    final = inventory(eq)[a[m]]
    assert final % 4 == 0
    eq[(c,) * 4] = final // 4
    opt[(large, a[m], c)] = final
    items = inventory(eq)
    assert items == inventory(opt)
    assert len(items) == k and min(items) > F(1, 6)
    assert sum(opt.values()) == items[large] and large > F(1, 2)
    loads = {p: sum(p) for p in eq}
    for src, dst in product(eq, repeat=2):
        if src == dst and eq[src] < 2:
            continue
        for s in set(src):
            new_load = loads[dst] + s
            assert new_load > 1 or new_load <= loads[src], (k, src, dst, s)
    ratio = F(sum(eq.values()), sum(opt.values()))
    assert ratio == F(13, 8) - F(1, 8 * denominator(k))
    # Compute (7) from the actual sizes, without using the level indices.
    r = 1 - large
    g = F(1, 8 * denominator(k))
    A = [s for s in items if F(1, 4) < s <= r]
    B = [s for s in items if s <= F(1, 4)]
    entries = [(r - s, 1, s) for s in A] + [(s, 0, s) for s in B]
    u, v, weights = {}, {}, {large: 1}
    for _, is_a, s in sorted(entries):
        if is_a:
            u[s] = max((v[x] + g for x in B if s + x <= r), default=0)
            weights[s] = F(3, 8) - u[s]
        else:
            v[s] = 2 * max((u[x] for x in A if s + x > r), default=0)
            weights[s] = F(1, 4) + v[s]
    for packing, target in [(eq, 1), (opt, ratio)]:
        for pattern in packing:
            assert sum(weights[s] for s in pattern) == target, (k, pattern)
    return ratio


def check_orders(k):
    # In units of g, the two updates are 1 + max(v) and 2 max(u).
    # Every shorter order occurs as a prefix and updates only use the past.
    D = denominator(k)
    best_u = best_v = 0
    for word in product("AB", repeat=k - 1):
        us, vs = [], []
        for letter in word:
            if letter == "A":
                u = max((1 + v for v in vs), default=0)
                assert 0 <= 3 * u <= D
                assert all(u >= v + 1 for v in vs)
                us.append(u)
                best_u = max(best_u, u)
            else:
                v = 2 * max(us, default=0)
                assert 0 <= 2 * v <= D - 1
                assert all(v >= 2 * u for u in us)
                vs.append(v)
                best_v = max(best_v, v)
    assert max(3 * best_u, 2 * best_v + 1) == D


def check_patterns(k):
    # Independent interval relaxation for all multisets of up to five items.
    # S is the marked singleton class. Every listed lower size bound is strict.
    g = F(1, 8 * denominator(k))
    E = F(5, 8) - g
    lower_size = dict(S=F(1, 2), H=F(1, 2), J=F(1, 3), A=F(1, 4), B=F(1, 6))
    lo = dict(S=1, H=F(3, 4), J=F(1, 2), A=F(1, 3), B=F(1, 4))
    hi = dict(lo, A=F(3, 8), B=E / 2)
    for n in range(1, 6):
        for p in combinations_with_replacement("SHJAB", n):
            if sum(lower_size[x] for x in p) >= 1:
                continue
            if "S" in p and "J" in p:
                continue  # singleton residual at most r
            upper = sum(hi[x] for x in p)
            if p == tuple("SAB"):
                upper = 1 + E  # tested by the B-before-A inequality
            assert upper <= 1 + E, (k, p, upper)
            if n == 1 or "S" in p:
                continue
            if n == 2 and "H" not in p and ("A" in p or "B" in p):
                continue  # companion would have to be at least q
            if n == 3 and "J" not in p and "H" not in p and p.count("B") >= 2:
                continue  # companion sum would be at most 1/2
            lower = sum(lo[x] for x in p)
            if p == tuple("AAB"):
                lower = 1  # tested by the A-before-B inequality
            assert lower >= 1, (k, p, lower)


if __name__ == "__main__":
    for k in range(3, 81):
        value = check_construction(k)
        check_patterns(k)
        if k <= 10:
            print(f"k={k}, D={denominator(k)}, ratio={value}")
    print("Packings, deviations, tight weights and category checks passed for k=3..80.")
    for k in range(3, 19):
        check_orders(k)
    print("All binary threshold orders through k=18 passed.")
