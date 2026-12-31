"""Finite test of joint conditioning in PROOF_NOTE.md, using only Python 3.9+.

The law is uniform on disjoint continuous boxes. We enumerate all exposed
labels. Values within a label carry no further information. This checks
the selection inequalities at finite scales, not the asymptotic hypotheses.
"""

from collections import Counter, defaultdict
from itertools import combinations, product
from math import fsum, isclose, log, sqrt


P, N, D = 11, 10, 0.25
INDICES = set(range(1, P))
BITS = {i: 1 << (min(i, P-i)-1) for i in INDICES}
# Three intervals of width .02, with endpoints in thousandths.
LEFT = (135, 250, 480)
RIGHT = (155, 270, 500)
BASE = log(0.25)


def boxes():
    # A product inequality fails throughout a label triple exactly for
    # high, high, low. This includes constraints with coincident inputs.
    for i, j, k in product(range(3), repeat=3):
        if (i, j, k) == (2, 2, 0):
            assert LEFT[i]*LEFT[j] > 1000*RIGHT[k]
        else:
            assert RIGHT[i]*RIGHT[j] <= 1000*LEFT[k]
    for high in combinations(sorted(INDICES), 2):
        excluded = set(high) | {(i+j) % P for i, j in product(high, repeat=2)}
        for low in combinations(sorted(INDICES-excluded), 2):
            yield tuple(2 if i in high else 0 if i in low else 1 for i in range(P))


def distance_bound(low, high):
    # For every b, contributions dominate low*sqrt((b^2-.155)_+)
    # plus high*sqrt((.48-b)_+). Between the two breakpoints this
    # is concave, outside it is monotone. Counts may be conditional means.
    return min(low*sqrt(.48**2-.155), high*sqrt(.48-sqrt(.155)))/N


def condition(states):
    # The full lower bound (17) holds everywhere. At b=1/2 only low
    # labels have nonzero distances, giving the companion upper bound.
    assert distance_bound(2, 2) >= (D/2)**1.5
    assert 2*sqrt(.25-.135)/N <= D**1.5
    rows = []
    for mask in range(1 << (N//2)):
        seen = sorted(i for i in INDICES if mask & BITS[i])
        rest = INDICES.difference(seen)
        triples = [(i, j, k) for i, j in product(rest, repeat=2)
                   if (k := (i+j) % P) in rest
                   and len({BITS[i], BITS[j], BITS[k]}) == 3]
        groups = defaultdict(list)
        for x in states:
            groups[tuple(x[i] for i in seen)].append(x)
        for labels, group in groups.items():
            size = len(group)
            counts = {i: Counter(x[i] for x in group) for i in rest}
            entropy = fsum(c/size*log(.02*size/c)
                           for row in counts.values() for c in row.values())
            excess = (entropy-len(rest)*BASE)/N
            assert excess <= 17*D
            y = sum(counts[i][2]*counts[j][2]*counts[k][0]
                    for i, j, k in triples)/(size**3*N**2*D**3)
            low, high = (2-labels.count(a) for a in (0, 2))
            bound = distance_bound(low, high)
            # Use a sufficient condition for the simultaneous moment event.
            good = bound >= (D/2)**1.5/2
            rows.append((mask.bit_count(), size/len(states), entropy, excess, y, good))
    return rows


def check(rows, t):
    weights = [q*t**m*(1-t)**(N//2-m) for m, q, *_ in rows]
    assert isclose(fsum(weights), 1)
    mean_y = fsum(w*r[4] for w, r in zip(weights, rows))
    eps = sqrt(mean_y)+1/N
    # Compute f by omitting the target block from the sampling pool.
    f = fsum(q*entropy*t**m*(1-t)**(N//2-1-m)
             for m, q, entropy, *_ in rows if m < N//2)/N
    mean_h = fsum(w*r[3] for w, r in zip(weights, rows))
    assert isclose(mean_h, (1-t)*(f-BASE), abs_tol=1e-12)
    selected = [(w, h) for w, (m, _, _, h, y, good) in zip(weights, rows)
                if good and y <= eps and 2*m <= N*sqrt(t)]
    mass = fsum(w for w, _ in selected)
    assert 0 < mass < 1 and mean_y > 0
    failure = fsum(w for w, r in zip(weights, rows) if not r[5])
    assert 1-mass <= failure + eps + sqrt(t) + 1e-12
    mean_selected = fsum(w*h for w, h in selected)/mass
    assert mean_selected >= (mean_h-17*D*(1-mass))/mass - 1e-12
    assert min(h for _, h in selected) < mean_selected < max(h for _, h in selected)
    print(f"t={t:.2f}  selected mass={mass:.6f}  conditional mean H={mean_selected:.6f}")


if __name__ == "__main__":
    states = list(boxes())
    rows = condition(states)
    print(f"{len(states)} feasible boxes, {len(rows)} conditioning classes")
    for rate in (.05, .1, .2):
        check(rows, rate)
