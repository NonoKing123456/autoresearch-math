"""Cold audit. Run with python verify/audit_a_check.py (standard library only)."""

from collections import deque
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import factorial
from random import Random


def mixed_instance(q, t):
    """Use a separate integer scale per observer. The pool is interchangeable."""
    length = q*q
    s = length+t
    k = s-2*q-2
    large = {("A", i) for i in range(s)}
    classes = {i: ((i-1)//q, i % 2) if i else (-1, 0) for i in range(length)}
    rows = []

    def agent(weights, floor, pool=0):
        rows.append((weights, floor, pool))

    unit = 1000*s
    for i in range(s):
        own, successor = ("A", i), ("A", (i+1) % s)
        if i < length:
            row = {own: unit-20, successor: unit-15, ("B", i, 1): 10, ("B", i, 2): 10}
            if i == 0:
                row.update({("H", a): 2*unit for a in range(2)})
            agent(row, unit, 16)
        else:
            c = ("C", i)
            large.add(c)
            agent({own: 1, ("B", i, 1): 1, c: 4}, 2)
            agent({c: unit, successor: unit-15}, unit, 16)

    for group in sorted(set(classes.values())):
        indices = [i for i in classes if classes[i] == group]
        scale = 10**(max(indices)+2)
        d = ("D", group)
        large.add(d)
        row = {d: scale}
        for i in indices:
            eps = scale // 10**(i+2)
            row["A", (i+1) % s] = scale-eps
            row["B", i, 1] = row["B", i, 2] = 2*eps
        agent(row, scale)
    for a in range(2):
        h = ("H", a)
        large.add(h)
        agent({h: 1, **{d: 2 for d in large if d[0] == "D"}}, 1)
    return rows, large, k


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length()-1
        mask -= bit


def feasible(instance, require_pool):
    """Exact feasibility from utilities and one-good deletions.

    Delete nonpool small goods worth zero to their owner. Such deletions
    preserve every own utility, only relax EFX, and retain every pool good.
    No graph, position-propagation or stolen-anchor rule is imposed.
    """
    rows, large, k = instance
    goods = sorted({g for row, _, _ in rows for g in row})
    masks = {g: 1 << idx for idx, g in enumerate(goods)}
    assert len(large) == len(rows)
    choices = []
    for i, (row, floor, pool) in enumerate(rows):
        small = sorted(row.keys()-large)
        # With one necessary positive large good per agent, disjointness
        # forces a bijection. Each generated bundle therefore uses exactly one.
        assert sum(row[g] for g in small)+pool*k < floor
        domain = []
        for anchor in sorted(row.keys() & large):
            for size in range(len(small)+1):
                for subset in combinations(small, size):
                    bundle = (anchor, *subset)
                    mask = sum(masks[g] for g in bundle)
                    for count in range(k+1):
                        own = sum(row[g] for g in bundle)+pool*count
                        if own < floor:
                            continue
                        envy_thresholds = []
                        for observer, _, price in rows:
                            values = [observer.get(g, 0) for g in bundle]
                            minimum = min(values)
                            if count:
                                minimum = min(minimum, price)
                            envy_thresholds.append(sum(values)+price*count-minimum)
                        domain.append((mask, count, own, envy_thresholds))
        assert domain, i
        # Sorting by pool count makes each count interval a contiguous bit mask.
        choices.append(sorted(domain, key=lambda x: x[1]))

    n = len(rows)
    # Binary relations enforce disjoint nonpool goods and both directed EFX comparisons.
    relations = {}
    for i, j in combinations(range(n), 2):
        forward = [0]*len(choices[i])
        reverse = [0]*len(choices[j])
        for a, (ma, ca, ua, ea) in enumerate(choices[i]):
            for b, (mb, cb, ub, eb) in enumerate(choices[j]):
                if ma & mb or ca+cb > k or ua < eb[i] or ub < ea[j]:
                    continue
                forward[a] |= 1 << b
                reverse[b] |= 1 << a
        relations[i, j], relations[j, i] = forward, reverse

    pool_counts = [[choice[1] for choice in domain] for domain in choices]
    at_most = [[sum(1 << a for a, count in enumerate(counts) if count <= b)
                for b in range(k+1)] for counts in pool_counts]
    large_mask = sum(masks[g] for g in large)
    anchor_options = []
    for domain in choices:
        groups = {}
        for a, choice in enumerate(domain):
            anchor = choice[0] & large_mask
            groups[anchor] = groups.get(anchor, 0) | 1 << a
        anchor_options.append(list(groups.values()))

    @lru_cache(maxsize=16384)
    def supports(j, domain):
        # Union of possible choices for each neighbor, computed once per
        # distinct domain of j, irrespective of how that domain was reached.
        indices = tuple(bits(domain))
        result = []
        for i in range(n):
            if i == j:
                continue
            row = relations[j, i]
            allowed = 0
            for a in indices:
                allowed |= row[a]
            result.append((i, allowed))
        return result

    def search(domains, changed):
        # Enforce arc consistency and bounds on the sum of pool counts.
        # Recursive calls inherit a fixed point except at the branched agent.
        queue = deque(changed)
        pending = set(queue)
        while True:
            while queue:
                j = queue.popleft()
                pending.remove(j)
                for i, allowed in supports(j, domains[j]):
                    keep = domains[i] & allowed
                    if not keep:
                        return False
                    if keep != domains[i]:
                        domains[i] = keep
                        if i not in pending:
                            pending.add(i)
                            queue.append(i)
            lo = [pool_counts[i][(d & -d).bit_length()-1] for i, d in enumerate(domains)]
            hi = [pool_counts[i][d.bit_length()-1] for i, d in enumerate(domains)]
            min_total, max_total = sum(lo), sum(hi)
            if min_total > k or max_total < require_pool:
                return False
            for i, d in enumerate(domains):
                low = require_pool-max_total+hi[i]
                high = k-min_total+lo[i]
                keep = d & at_most[i][high]
                if low > 0:
                    keep &= ~at_most[i][low-1]
                if not keep:
                    return False
                if keep != d:
                    domains[i] = keep
                    pending.add(i)
                    queue.append(i)
            if not queue:
                break
        undecided = [i for i, d in enumerate(domains) if d.bit_count() > 1]
        if not undecided:
            return True
        # Partition by large good first, to share propagation across bundles
        # that differ only by their small goods. All choices remain eligible.
        partitions = {i: [d & domains[i] for d in anchor_options[i] if d & domains[i]]
                      for i in undecided}
        ambiguous = [i for i in undecided if len(partitions[i]) > 1]
        if ambiguous:
            i = min(ambiguous, key=lambda j: len(partitions[j]))
            parts = partitions[i]
        else:
            i = min(undecided, key=lambda j: domains[j].bit_count())
            parts = [1 << a for a in bits(domains[i])]
        for part in parts:
            branch = domains.copy()
            branch[i] = part
            if search(branch, [i]):
                return True
        return False

    result = search([(1 << len(domain))-1 for domain in choices], range(n))
    supports.cache_clear()
    return result


def mixed_feasible(q, t, require_pool):
    return feasible(mixed_instance(q, t), require_pool)


def equality_maps(roots):
    """Classify no-rainbow-cycle systems directly by checking distinct-label walks."""
    maps = list(product(*[[j for j in range(roots) if i != j] for i in range(roots)]))
    count = 0
    for fs in product(maps, repeat=roots-1):
        if any(f[g[i]] == i for f, g in combinations(fs, 2) for i in range(roots)):
            continue
        # With four vertices, only length-three cycles remain to be tested.
        # Starting vertex is arbitrary, so two cyclic orderings suffice.
        if len(fs) == 3:
            f, g, h = fs
            if any(f[g[h[i]]] == i or f[h[g[i]]] == i for i in range(roots)):
                continue
        assert all(f == fs[0] for f in fs)
        i, orbit = 0, set()
        while i not in orbit:
            orbit.add(i)
            i = fs[0][i]
        assert len(orbit) == roots and i == 0
        count += 1
    assert count == factorial(roots-1)
    return len(maps)**(roots-1), count


def charity_by_utility(rows):
    """Reference oracle with a separate charity owner, including zero-valued goods."""
    n = len(rows)
    m = len(rows[0])
    masks = range(1 << m)
    goods_in = [[g for g in range(m) if mask & (1 << g)] for mask in masks]
    values = [[sum(row[g] for g in goods) for goods in goods_in] for row in rows]
    deletion = [[max((v[mask ^ (1 << g)] for g in goods), default=0)
                 for mask, goods in zip(masks, goods_in)] for v in values]
    best = {}
    for owners in product(range(n + 1), repeat=m):
        bundles = [0] * (n + 1)
        for g, owner in enumerate(owners):
            bundles[owner] |= 1 << g
        own = tuple(v[bundles[i]] for i, v in enumerate(values))
        if all(deletion[i][bundle] <= own[i]
               for i in range(n) for bundle in bundles[:n]):
            best[own] = min(best.get(own, m), bundles[n].bit_count())
    return best


def audit_all_floors(rows, witness=None):
    """Check all starting floors while allowing any old good to move or leave."""
    n, m = len(rows), len(rows[0])
    bound = max(0, min(n - 2, (m - n - 1) // 2, (m - 3) // 4))
    best = charity_by_utility(rows)
    eligible = [u for u, k in best.items() if k <= bound]
    for floors, k in best.items():
        if k > bound:
            assert any(all(x >= f for x, f in zip(u, floors)) for u in eligible), (
                rows, floors, bound)
    if witness is not None:
        assert witness in best
        assert min(best.values()) == 0
        assert min(k for u, k in best.items()
                   if all(x >= f for x, f in zip(u, witness))) == bound == 1
    return len(best)


def audit_profiles():
    cases = 0
    floors = 0
    for n, m in ((1, 0), (1, 4), (2, 3), (3, 3), (4, 2)):
        for rows in product(product(range(2), repeat=m), repeat=n):
            floors += audit_all_floors(rows)
            cases += 1
    rng = Random(727011)
    for n, m in ((2, 7), (3, 6), (3, 7), (4, 6), (4, 7)):
        for _ in range(5):
            rows = [[rng.choice((0, 0, 1, 2, 3, 8)) for _ in range(m)]
                    for _ in range(n)]
            floors += audit_all_floors(rows)
            cases += 1
    # Lemma 3 with s=2, r=1, all weights scaled by 2000, with and without a zero.
    sparse = ((1980, 10, 10, 1985, 0, 0, 16),
              (0, 800, 800, 1800, 200, 2200, 0),
              (1985, 0, 0, 0, 0, 2000, 16))
    for extra in ((), (0,)):
        floors += audit_all_floors([row + extra for row in sparse], (2000,) * 3)
        cases += 1
    print(f"All EFX starting floors checked: {floors} utility vectors in {cases} profiles")


def appendix_interval(original, pools):
    """Intersect all exact floor and single-deletion half-lines with [11,13]."""
    lower, upper = Fraction(11), Fraction(13)
    bundles = [[g for g, j in enumerate(original) if j == i] for i in range(4)]
    counts = [pools.count(i) for i in range(4)]
    for i in range(4):
        value = [1] * 8
        value[2*i:2*i+2] = [30, 20]
        value[2*((i+1) % 4)] = 40
        base = [sum(value[g] for g in bundle) for bundle in bundles]
        # Each pair represents intercept + slope*p >= 0.
        constraints = [(base[i] - 50, counts[i])]
        for j, bundle in enumerate(bundles):
            slope = counts[i] - counts[j]
            margin = base[i] - base[j]
            constraints.extend((margin + value[g], slope) for g in bundle)
            if counts[j]:
                constraints.append((margin, slope + 1))
        for intercept, slope in constraints:
            if slope > 0:
                lower = max(lower, Fraction(-intercept, slope))
            elif slope < 0:
                upper = min(upper, Fraction(-intercept, slope))
            elif intercept < 0:
                return None
            if lower > upper:
                return None
    return lower, upper


def audit_appendix_interval():
    initial = tuple(g // 2 for g in range(8))
    checked = 0
    # The two pool goods have identical values to everyone, so owners can be sorted.
    pool_owners = [(i, j) for i in range(4) for j in range(i, 4)]
    for moved in range(4):
        for goods in combinations(range(8), moved):
            choices = [[i for i in range(4) if i != initial[g]] for g in goods]
            for new in product(*choices):
                original = list(initial)
                for g, owner in zip(goods, new):
                    original[g] = owner
                for pools in pool_owners:
                    interval = appendix_interval(original, pools)
                    assert interval is None or interval[1] <= 11 or interval[0] >= 13, (
                        original, pools, interval)
                    checked += 1
    shifted = tuple((owner - 1) % 4 if g % 2 == 0 else owner
                    for g, owner in enumerate(initial))
    assert appendix_interval(shifted, (0, 1)) == (11, 13)
    print(f"Appendix open interval verified exactly against {checked} allocations with at most three transfers")


if __name__ == "__main__":
    audit_profiles()
    audit_appendix_interval()
    for roots in (2, 3, 4):
        cases, survivors = equality_maps(roots)
        print(f"{roots} roots: {cases} loopless systems, {survivors} rainbow-free", flush=True)
    for q, t in ((4, 0), (4, 1)):
        assert mixed_feasible(q, t, require_pool=0)
        assert not mixed_feasible(q, t, require_pool=1)
        print(f"q={q}, t={t}: floors and EFX feasible, assigning any pool good infeasible", flush=True)
