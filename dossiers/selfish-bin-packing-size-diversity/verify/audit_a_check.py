"""Independent exact checks for the size-diversity theorem. Run with plain Python."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement
from random import Random


def denominator(k):
    m = (k - 2) // 2
    return 3 * (2 ** (m + 1) - 1) if k % 2 else 4 * 2**m - 3


def check_weight_certificate():
    # Size unit 1/120. Use integer weights in units of 1/(8D).
    # Enumerate feasible OPT bins and all nonsingletons compatible with a
    # marked singleton. No population-count restrictions on these bins.
    capacity = 120
    counts = Counter()
    for q in (61, 62, 65, 69, 71, 72, 75, 79):
        r = capacity - q
        grid = sorted({21, 22, 24, 27, 29, 30, 31, 32, r-21, r-22, r-24,
                       r, r+1, 40, 59, 60, 80, 120} - {q})
        for others in combinations([s for s in grid if 6*s > capacity], 4):
            sizes = (*others, q)
            a_sizes = [s for s in sizes if 30 < s <= r]
            b_sizes = [s for s in sizes if s <= 30]
            d = denominator(len(sizes))
            # Solve all dependencies by simultaneous relaxation, without sorting keys.
            u = dict.fromkeys(a_sizes, 0)
            v = dict.fromkeys(b_sizes, 0)
            for _ in range(len(sizes)):
                u, v = (
                    {a: max((v[b]+1 for b in v if a+b <= r), default=0) for a in u},
                    {b: max((2*u[a] for a in u if a+b > r), default=0) for b in v},
                )
            assert all(3*x <= d for x in u.values())
            assert all(2*x <= d-1 for x in v.values())
            for a in u:
                for b in v:
                    if a+b == r:
                        counts['threshold ties'] += 1
                    assert (u[a] >= v[b]+1) if a+b <= r else (v[b] >= 2*u[a])
            weight = {s: 6*d if s > 60 else 4*d for s in sizes}
            weight.update({a: 3*d-u[a] for a in u})
            weight.update({b: 2*d+v[b] for b in v})
            for length in range(1, 6):
                for block in combinations_with_replacement(sizes, length):
                    load = sum(block)
                    if load > capacity:
                        continue
                    w = sum(weight[s] for s in block)
                    # Test the heaviest legal marking: a large item at least q
                    # may be marked, even if an equal-sized unmarked item exists.
                    marked = any(s >= q for s in block)
                    assert w + (2*d if marked else 0) <= 13*d-1, (q, block)
                    counts['feasible bins'] += 1
                    if length > 1 and all(q+s > capacity or q+s <= load for s in block):
                        assert w >= 8*d, (q, block)
                        counts['eligible equilibrium bins'] += 1
                        if any(q+s == load for s in block):
                            counts['indifference cases'] += 1
                        if q in block:
                            counts['unmarked copies of q'] += 1
    assert min(counts[name] for name in ('threshold ties', 'indifference cases',
                                        'unmarked copies of q')) > 0
    return counts


def audit_instance(sizes):
    # All labelled feasible partitions by anchoring a block on the first
    # remaining item. Compute OPT with a separate minimum-cover DP.
    full = (1 << len(sizes)) - 1
    loads = [0] * (full+1)
    members = [()] * (full+1)
    for mask in range(1, full+1):
        bit = mask & -mask
        s = sizes[bit.bit_length()-1]
        loads[mask] = s + loads[mask ^ bit]
        members[mask] = (s,) + members[mask ^ bit]

    @lru_cache(None)
    def blocks(mask):
        pivot = mask & -mask
        rest = mask ^ pivot
        subset = rest
        choices = []
        while True:
            block = pivot | subset
            if loads[block] <= 120:
                choices.append(block)
            if subset == 0:
                return choices
            subset = (subset-1) & rest

    @lru_cache(None)
    def opt(mask):
        if not mask:
            return 0
        return 1 + min(opt(mask ^ group) for group in blocks(mask))

    def can_improve(source, destination):
        return any(loads[source] < loads[destination]+s <= 120 for s in members[source])

    def equilibrium_counts(remaining, chosen):
        if not remaining:
            yield len(chosen)
            return
        for group in blocks(remaining):
            if all(not can_improve(group, other) and not can_improve(other, group)
                   for other in chosen):
                yield from equilibrium_counts(remaining ^ group, (*chosen, group))

    d = denominator(max(3, len(set(sizes))))
    counts = list(equilibrium_counts(full, ()))
    assert counts and max(counts)*8*d <= (13*d-1)*opt(full)+16*d, sizes
    return len(counts)


def check_small_instances():
    rng = Random(863753)
    grid = (21, 24, 27, 30, 31, 32, 35, 40, 41, 58, 59, 60, 61, 62, 79, 80, 81, 120)
    instances = set(combinations_with_replacement((21, 30, 31, 59, 60, 61, 80), 6))
    for _ in range(450):
        alphabet = rng.sample(grid, rng.randint(2, 6))
        instances.add(tuple(sorted(rng.choices(alphabet, k=rng.randint(3, 10)))))
    equilibria = sum(audit_instance(sizes) for sizes in sorted(instances))
    return len(instances), equilibria


def check_constructions():
    # Common integer denominator. Scale the bin multiplicities by four.
    for k in range(3, 97):
        m = (k-2)//2
        scale = 4000 * 3**m
        c = 23*scale//100
        large = scale//2 + 3
        final = 3*2**m if k % 2 else 2**(m+1)
        d = denominator(k)
        packing = {(large,): 4*d, (c,)*4: final}
        for i in range(0 if k % 2 else 1, m+1):
            delta = 12 * 3**(m-i)
            a = 27*scale//100 - delta
            if i == 0:
                packing[(a,)*3] = 4
            else:
                b = c + 5*delta//2
                n = 3*2**(i-1) if k % 2 else 2**i
                packing[(a, a, b)] = 4*n
        items = Counter()
        for source, count in packing.items():
            assert sum(source) <= scale
            for s in source:
                items[s] += count
                for target, copies in packing.items():
                    if target != source or copies >= 2:
                        assert not sum(source) < sum(target)+s <= scale
        assert len(items) == k and 6*min(items) > scale
        large_bins = items.pop(large)
        assert 2*large > scale
        # Discover a matching by pairing the two extremes in bulk.
        # This supplies a feasible witness independent of the proposed pairs.
        pairs = 0
        while items:
            lo, hi = min(items), max(items)
            assert large+lo+hi <= scale
            if lo == hi:
                assert items[hi] % 2 == 0
                pairs += items.pop(hi)//2
            else:
                n = min(items[lo], items[hi])
                pairs += n
                for s in (lo, hi):
                    items[s] -= n
                    if not items[s]:
                        del items[s]
        assert pairs == large_bins
        assert sum(packing.values())*8*d == large_bins*(13*d-1)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    counts = check_weight_certificate()
    print(', '.join(f'{n} {name}' for name, n in counts.items()))
    instances, equilibria = check_small_instances()
    print(f'{instances} small instances, {equilibria} labelled equilibria checked against exact OPT')
    check_constructions()
    print('Exact deviations, optimal pairings and ratios verified for k=3..96')
