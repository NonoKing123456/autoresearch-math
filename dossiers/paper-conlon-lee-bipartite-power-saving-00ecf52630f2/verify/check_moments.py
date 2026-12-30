"""Exact finite checks of (2) and the passage from (5) to (6).

No large-n conclusion is inferred from these tests. Run with Python 3.10+.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from math import comb, prod


def check_restricted():
    # All 3 by 3 bipartite graphs. Rows are witness-neighbourhood masks
    # of bases. Use no conflicts, so the greedy threshold is M = m*h.
    # Test the triangle subdivision and a single triple with m=1,2.
    cases = 0
    for rows in product(range(8), repeat=3):
        triangle = any(
            all(rows[i] & rows[(i + 1) % 3] & (1 << p[i]) for i in range(3))
            for p in permutations(range(3))
        )
        triple = (rows[0] & rows[1] & rows[2]).bit_count()
        for t, M, present in [(2, 3, triangle), (3, 1, triple >= 1),
                              (3, 2, triple >= 2)]:
            if present:
                continue
            Q = comb(3, t)
            for mask in range(1, 8):
                U = [x for x in range(3) if mask & (1 << x)]
                counts = Counter()
                for xs in product(U, repeat=t):
                    common = 7
                    for x in xs:
                        common &= rows[x]
                    counts[common] += 1
                for j in range(1, t + 1):
                    lhs = error = 0
                    for T in range(1, 8):
                        if T.bit_count() != j:
                            continue
                        d = sum(row & T == T for row in rows)
                        size = sum(rows[x] & T == T for x in U)
                        low = sum(v for c, v in counts.items()
                                  if c & T == T and c.bit_count() < M)
                        if size**t > Q * (low + comb(t, 2) * d**(t-1)):
                            raise ValueError((rows, t, M, mask, T))
                        lhs += size**t
                        error += d**(t-1)
                    direct = sum(v * comb(c.bit_count(), j) for c, v in counts.items())
                    if lhs != direct or lhs > Q * (M**j * len(U)**t + comb(t, 2)*error):
                        raise ValueError((rows, t, M, mask, j))
                    cases += 1
    print("PASS: restricted moment cases", cases)


def check_products():
    # X has four possible groups. Each witness is encoded by a mask of
    # the groups it serves. Such masks can be realized using disjoint
    # groups. Use two arbitrary witnesses plus some universal ones.
    # Test the abstract implication with B=b=1, delta=1/(100t), so
    # size >= 4/e means size >= 2. This only tests Lemma 3, independently
    # of the preceding construction of B,b,X. Use exact powers for (5).
    X = 15
    subsets = range(1, 16)
    large = [u for u in subsets if u.bit_count() >= 2]
    systems = rejected = mixed = nonconstant = 0
    for t, m in product([2, 3], [1, 2]):
        theta = Fraction(1, 100*t*t)
        for a, b in combinations_with_replacement(range(16), 2):
            for n in (0, 80, 2048):
                # Count m-sets by the intersection of their service masks.
                weights = Counter({X: comb(n, m)})
                weights[a] += comb(n, m-1)
                weights[b] += comb(n, m-1)
                if m == 2:
                    weights[a & b] += 1
                weights = {c: v for c, v in weights.items() if c and v}
                if not weights:
                    continue
                phi = {u: {c: Fraction((c & u).bit_count(), u.bit_count())
                           for c in weights} for u in subsets}
                D = {u: sum(v * phi[u][c]**t for c, v in weights.items())
                     for u in subsets}
                if any((D[u]/D[X])**(100*t) > Fraction(4, u.bit_count())
                       for u in large):
                    rejected += 1
                    continue
                systems += 1
                nonconstant += int(any(c != X for c in weights))
                mu = {c: v * phi[X][c]**t / D[X] for c, v in weights.items()}
                for u in subsets:
                    z = {c: phi[u][c] / phi[X][c] for c in weights}
                    mean = sum(mu[c]*z[c] for c in weights)
                    if mean < 1 - theta:
                        raise ValueError(("mean", t, m, weights, u))
                    if u in large:
                        error = sum(mu[c]*(z[c]-1)**2 for c in weights)
                        if error > Fraction(1, 25*t):
                            raise ValueError(("second moment", t, m, weights, u))
                # Permuting the factors leaves the mixed sum invariant.
                for sides in combinations_with_replacement(large, t):
                    total = sum(v * prod((c & u).bit_count() for u in sides)
                                for c, v in weights.items())
                    denominator = prod(u.bit_count() for u in sides)
                    if total * 2**(t+1) < denominator * D[X]:
                        raise ValueError(("product", t, m, weights, sides))
                    mixed += 1
    if not (nonconstant and rejected and mixed):
        raise ValueError("Missing cases")
    print("PASS: systems satisfying (5)", systems, "nonconstant", nonconstant,
          "excluded by (5)", rejected, "mixed products", mixed)


if __name__ == "__main__":
    check_restricted()
    check_products()
