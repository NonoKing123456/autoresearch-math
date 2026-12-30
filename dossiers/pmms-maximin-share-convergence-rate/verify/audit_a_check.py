"""Cold audit. Run with Python 3, using only the standard library."""

from decimal import Decimal as D, localcontext
from fractions import Fraction as F
from functools import cache
from itertools import combinations_with_replacement, product


def allocations(goods, n):
    for owners in product(range(n), repeat=len(goods)):
        parts = [[] for _ in range(n)]
        for owner, value in zip(owners, goods):
            parts[owner].append(value)
        yield parts


@cache
def mms(goods, n):
    return max(min(map(sum, parts)) for parts in allocations(goods, n))


def reductions():
    cases = 0
    weaker_only = 0
    for count in range(6):
        for goods in combinations_with_replacement((0, 1, 2, 6), count):
            for n in range(1, 4):
                share = mms(goods, n)
                for own, *peers in allocations(goods, n):
                    s = sum(own)
                    pmms = all(mms(tuple(sorted(own + peer)), 2) <= s
                               for peer in peers)
                    deletion = all(sum(peer) - g <= s
                                   for peer in peers for g in peer if g > 0)
                    assert not pmms or deletion
                    if not deletion or not share:
                        continue
                    cases += 1
                    weaker_only += not pmms
                    assert s > 0
                    kept = [[x for x in own if x]]
                    for peer in peers:
                        positive = [g for g in peer if g]
                        if len(positive) >= 2:
                            kept.append(positive)
                    remainder = tuple(sorted(x for part in kept for x in part))
                    assert max(remainder) <= s
                    assert mms(remainder, len(kept)) >= share
                    assert 10 * share < 17 * s
    assert weaker_only > 0
    return cases, weaker_only


def partitions(total, least=1):
    if total == 0:
        yield ()
    for first in range(least, total + 1):
        for tail in partitions(total - first, first):
            yield (first,) + tail


def reference(x):
    if x <= F(1, 2):
        return min(F(19, 20) * x, x / (1 + x))
    return min(F(1, 2), x / (2 - x))


def equality_cases():
    # All local bundles on the grid arise by adding a minimum to a tail
    # whose sum is at most 30. This enumeration imposes no length cutoff.
    weight = [reference(F(i, 30)) for i in range(31)]
    critical = set()
    for total in range(1, 31):
        for tail in partitions(total):
            cost = sum(weight[x] for x in tail)
            for smallest in range(1, tail[0] + 1):
                bundle = (smallest,) + tail
                value = cost + weight[smallest]
                assert value <= 1, bundle
                if value == 1 and (6 in bundle or 15 in bundle):
                    critical.add(bundle)
    assert critical == {(6,) * 6, (15,) * 3}
    tight = []
    for part in partitions(21):
        if part[-1] <= 20:
            cost = sum(weight[x] for x in part)
            assert cost >= F(1, 2), part
            if cost == F(1, 2):
                tight.append(part)
    assert tight == [(6, 15)]


def shifted_inequalities():
    # Work in signed weight differences. Subtracting the bundle weight
    # from one would hide the very small errors being tested here.
    with localcontext() as ctx:
        ctx.prec = 100
        p = D(10).ln() / D(4).ln()
        eta = D('0.01')
        # A feasible saturated sextuple has five largest deviations of
        # sum zero. Repeating their minimum maximizes the sixth weight.
        tails = [v for v in combinations_with_replacement(range(-6, 7), 5)
                 if sum(v) == 0]
        checks = 0
        for L in map(D, ('1000', '1e8', '1e20')):
            low, high = D(2) / 3, D(3) / 4
            cuts = {c: (c / (p * L)) ** (1 / (p - 1)) for c in (low, high)}

            def clipped(z, c):
                r = cuts[c]
                return L * min(z, r) ** p + c * max(D(0), z - r)

            for shift in (D(0), D('1e-50'), cuts[low] / 4,
                          cuts[high], 1 / L):
                a, b = 2 * shift / 3, 5 * shift / 3

                @cache
                def half(dx):
                    t = abs(dx)
                    loss = min(t / (D('1.5') * (D('1.5') - t)),
                               L * (t + b) ** p / 2)
                    return 2 * loss if dx > 0 else -loss

                @cache
                def fifth(dx):
                    ref = dx / (D('1.2') * (D('1.2') + dx))
                    if dx >= 0:
                        return min(ref, 5 * clipped(dx / 4 + a, low))
                    return max(ref, -clipped(a - dx, high))

                error = L * shift ** p
                # Absolute Decimal rounding budget, below the smallest
                # nonzero L*shift**p used here.
                rounding = D('1e-94')
                for step in (eta / 6, cuts[low] / 2, cuts[high],
                             D('1e-51'), shift / 3):
                    values = [fifth(j * step) for j in range(-6, 7)]
                    for tail in tails:
                        gain = values[tail[0] + 6] + sum(values[j + 6] for j in tail)
                        assert gain <= 30 * error + rounding, (L, shift, step, tail)
                        checks += 1
                # Include both sides of the tangent joins and the case
                # changes at zero, -delta, and s = 5*delta.
                for center in (D(0), -shift, 5 * shift, a - cuts[high],
                               4 * (cuts[low] - a), eta, -eta):
                    for span in (shift, cuts[low], cuts[high], eta):
                        for k in (-8, -1, 0, 1, 8):
                            dy = center + k * span / 8
                            dx = -shift - dy
                            if max(abs(dx), abs(dy)) <= eta:
                                assert half(dx) + fifth(dy) >= -64 * error - rounding, (
                                    L, shift, dx, dy)
                                checks += 1
        return checks


def direct_block_pmms():
    # The integer unit is 1/[60*(4**depth-1)], so Delta is three ticks.
    # Evaluate every bipartition from its definition for each peer type.
    for depth in (1, 2, 5, 15):
        unit = 60 * (4**depth - 1)
        types = [(unit, unit), (unit // 5,) * 6, (unit // 6,) * 7, (2 * unit,)]
        previous_e = None
        for j in range(1, depth + 1):
            t = 2 * (4**j - 1) - 3
            a, b = unit // 2 + t, unit // 2 - t
            c, e = unit // 5 + t - 3, unit // 5 - t - 3
            types.append((a, b, b))
            if previous_e is not None:
                types.append((c,) + (previous_e,) * 5)
            previous_e = e
            assert unit + a + e == unit + b + c == 17 * unit // 10 - 3
        for peer in types:
            assert mms(tuple(sorted((unit,) + peer)), 2) == unit


if __name__ == '__main__':
    cases, weaker = reductions()
    print(f'Exact MMS pruning passed for {cases} allocations, including {weaker} deletion-only cases.')
    equality_cases()
    print('Exact reference inequalities and equality cases passed on the 1/30 grid.')
    count = shifted_inequalities()
    print(f'{count} high-precision sextuple and pair checks passed.')
    direct_block_pmms()
    print('Direct bipartition PMMS and certificate-value checks passed at depths 1, 2, 5, 15.')
