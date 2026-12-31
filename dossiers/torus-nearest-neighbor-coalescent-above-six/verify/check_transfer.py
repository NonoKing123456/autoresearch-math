"""Exact finite checks for the combined density change and survival in §21.

Run python verify/check_transfer.py. The checks concern graph identities only.
All components are bit masks. The two parameters of the label coupling are
1/3 and 2/3, so every nested pair of edge sets has equal probability.
"""
from collections import Counter
from fractions import Fraction as F
from functools import lru_cache
from itertools import product


def check(n, steps):
    edges = sorted({tuple(sorted((i, (i + j) % n))) for j in steps for i in range(n)})
    m = len(edges)
    bits = [(1 << a) | (1 << b) for a, b in edges]
    sizes = [i.bit_count() for i in range(1 << n)]
    m0, m1, cap = 4, n - 1, 2
    p, q = F(1, 3), F(1, 4)
    base = q*q/p + (1-q)**2/(1-p)
    qp = q*q/(p*base)

    def components(mask):
        labels = [1 << i for i in range(n)]
        for j, (a, b) in enumerate(edges):
            if mask >> j & 1:
                joined = labels[a] | labels[b]
                labels = [joined if label & joined else label for label in labels]
        return tuple(labels)

    parts = [components(mask) for mask in range(1 << m)]

    @lru_cache(None)
    def contacts(a, b, u):
        return sum(1 for x in range(n) if a >> x & 1 and b >> ((x+u) % n) & 1)

    def survive(a, b, end):
        r = end[(a & -a).bit_length()-1]
        s = end[(b & -b).bit_length()-1]
        return r != s and max(sizes[r], sizes[s]) <= m1

    @lru_cache(None)
    def conditional(a, b):
        # Contract the two sets, independently sample the exterior at 2/3
        # and boundary edges at 1/2. Internal bits are irrelevant.
        internal = sum(1 << j for j, e in enumerate(bits) if e & a == e or e & b == e)
        active = [j for j in range(m) if not internal >> j & 1]
        outside = [j for j in active if not bits[j] & (a | b)]
        hits = 0
        for answers in product(range(2), repeat=len(active)):
            mask = internal + sum(x << j for x, j in zip(answers, active))
            if survive(a, b, parts[mask]):
                hits += 2**sum(mask >> j & 1 for j in outside)
        return F(hits, 2**(len(active)-len(outside))*3**len(outside))

    def prob(z, k, total):
        return z**k * (1-z)**(total-k)

    nested = [[] for _ in parts]
    for trits in product(range(3), repeat=m):
        start = sum(1 << i for i, t in enumerate(trits) if t == 2)
        end = sum(1 << i for i, t in enumerate(trits) if t)
        nested[start].append(end)

    tests = Counter()
    for u in range(1, n):
        # Omit the same factor v^-2 in all weights.
        mean = Counter()
        second = Counter()
        observed, retained = Counter(), Counter()
        kept = 0
        for mask, part in enumerate(parts):
            k = mask.bit_count()
            law = prob(p, k, m)
            a, b = part[0], part[u]
            if a != b and sizes[a]+sizes[b] <= m0 and contacts(a, b, u) <= cap:
                # The transcript queries precisely the edges touching the union.
                queried = [j for j, e in enumerate(bits) if e & (a | b)]
                pos = sum(mask >> j & 1 for j in queried)
                total = len(queried)
                ratio = prob(q, pos, total)/prob(p, pos, total)
                w = sizes[a]*sizes[b]*conditional(a, b)
                mean["p"] += law*w
                mean["q"] += prob(q, k, m)*w
                mean["linear"] += law*w*ratio
                mean["square"] += law*w*ratio**2
                mean["changed"] += prob(qp, k, m)*w*base**total
                tests["transcripts"] += 1

            weights = {}
            for a, b in product(set(part), repeat=2):
                h = contacts(a, b, u)
                if a != b and sizes[a]+sizes[b] <= m0 and 1 <= h <= cap:
                    weights[a, b] = sizes[a]*sizes[b]*h
            for (a, b), z in weights.items():
                actual = sum(survive(a, b, parts[end]) for end in nested[mask])
                # The exterior is fresh conditional on these two components.
                # Average over all other edges in the starting configuration.
                observed[a, b] += len(nested[mask])
                retained[a, b] += actual
                kept += z*actual
                for (c, d), y in weights.items():
                    shared = len({a, b} & {c, d})
                    second[shared] += law*z*y
                    if shared == 2:
                        assert y <= m0*m0*cap
            mean["total"] += law*sum(weights.values())
            mean["total2"] += law*sum(weights.values())**2

            # Group surviving contacts at the terminal parameter. Work with
            # raw counts. The target is at most 1/2 on all selected pairs.
            for end in nested[mask]:
                grouped = Counter()
                for (a, b), z in weights.items():
                    if survive(a, b, parts[end]):
                        r = parts[end][(a & -a).bit_length()-1]
                        s = parts[end][(b & -b).bit_length()-1]
                        grouped[r, s] += z
                for (r, s), z in grouped.items():
                    h, mass = contacts(r, s, u), sizes[r]*sizes[s]
                    assert z <= mass*h
                    diff = h - F(mass, 2*m1*m1)
                    assert 2*mass*diff >= z and 4*mass*diff**2 >= z
                    tests["grouped"] += 1
        for (a, b), count in observed.items():
            assert F(retained[a, b], count) == conditional(a, b)
            tests["conditional"] += 1
        assert mean["q"] == mean["linear"] > 0
        assert mean["q"]**2 <= mean["p"]*mean["square"]
        assert mean["square"] == mean["changed"]
        assert F(kept, n*3**m) == mean["p"]
        assert sum(second.values()) == mean["total2"]
        assert second[2] <= 2*m0*m0*cap*mean["total"]
        t1 = sum(prob(p, mask.bit_count(), m)*min(sizes[h[0]], m0)
                 for mask, h in enumerate(parts))
        t3 = sum(prob(p, mask.bit_count(), m)*min(sizes[h[0]], m0)**3
                 for mask, h in enumerate(parts))
        assert second[0] <= n*t1**2*mean["total"]
        assert second[1] <= 4*n*t1**2*t3
    print(f"n={n}, steps={steps}, {3**m} nested states, all shifts, {dict(tests)}")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    for graph in ((5, (1,)), (6, (1,)), (6, (1, 3))):
        check(*graph)
