"""Cold audit. Run with python verify/audit_a_check.py (standard library only)."""

from fractions import Fraction
from itertools import combinations_with_replacement, product
from random import Random


def subset_data(row):
    """Total and largest item for every bundle in integer units."""
    data = [(0, 0)]
    for item in row:
        data += [(total + item, max(largest, item)) for total, largest in data]
    return data


def submasks(mask):
    sub = mask
    while True:
        yield sub
        if not sub:
            break
        sub = (sub - 1) & mask


def check_instance(a, b):
    unit = sum(a)
    assert sum(b) == unit > 0
    left, right = subset_data(a), subset_data(b)
    full = len(left) - 1
    welfare, fair = [], []
    for s, (u, ma) in enumerate(left):
        v, mb = right[full ^ s]
        welfare.append(u + v)
        fair.append(u - ma <= v and v - mb <= u)
    opt = max(welfare)
    best = max(w for w, ok in zip(welfare, fair) if ok)
    delta = sum(abs(x - y) for x, y in zip(a, b))
    assert 2 * (opt - unit) == delta
    assert 5 * opt < 6 * best, (a, b, opt, best)
    if delta == 2 * unit:
        assert best == 2 * unit
    else:
        k = 1 + 2 * unit // (2 * unit - delta)
        assert 2 * k * (opt - best) <= delta, (a, b, best, k)

    # Check every welfare-maximizing tie resolution and every richer donor.
    # For each eligible set, look for a fair subtransfer independently.
    for s, w in enumerate(welfare):
        if w != opt:
            continue
        for donor, recipient, bundle in ((left, right, s), (right, left, full ^ s)):
            gap = donor[bundle][0] - recipient[full ^ bundle][0]
            if gap < 0:
                continue
            for pool in submasks(bundle):
                recipient_after = (full ^ bundle) | pool
                donor_after = bundle ^ pool
                if donor[donor_after][0] - donor[donor_after][1] > recipient[recipient_after][0]:
                    continue
                pool_cost = donor[pool][0] - recipient[pool][0]
                for transfer in submasks(pool):
                    u, ma = donor[bundle ^ transfer]
                    v, mb = recipient[(full ^ bundle) | transfer]
                    if u - ma <= v and v - mb <= u and opt - u - v <= pool_cost:
                        break
                else:
                    raise AssertionError((a, b, s, bundle, pool))
    return best


def cuts(total, length):
    for inner in combinations_with_replacement(range(total + 1), length - 1):
        positions = (0,) + inner + (total,)
        yield tuple(y - x for x, y in zip(positions, positions[1:]))


def partition_paths(items, k, rng=None):
    # Input order resolves all within-class permutations. Track identities
    # even when different groups have equal loads or contain zero goods.
    ordered = sorted(items, key=lambda g: k * g[1] < sum(g))
    groups = [[] for _ in range(k)]
    loads = [0] * k
    total_a = sum(x for x, y in items)
    total_w = sum(map(sum, items))

    def visit(i):
        if i == len(ordered):
            for j, load in enumerate(loads):
                h = max((x for m, group in enumerate(groups) if m != j for x in group), default=0)
                assert k * (load + h) >= total_w or (k - 1) * (load + h) >= total_a, (
                    ordered, k, groups, j)
            return 1
        low = min(loads)
        choices = [j for j, load in enumerate(loads) if load == low]
        if rng is not None:
            choices = [rng.choice(choices)]
        x, y = ordered[i]
        paths = 0
        for j in choices:
            loads[j] += x + y
            groups[j].append(x)
            paths += visit(i + 1)
            groups[j].pop()
            loads[j] -= x + y
        return paths

    return visit(0)


def check_boundary(d, k):
    # Enumerate both owners of the special item and all multiplicities of
    # the repeated item. Use integer weights even for extremely close probes.
    p, q = d.numerator, d.denominator
    assert k == 1 + q // (q - p)
    values = []
    for first_count in range(k + 1):
        for first_gets_special in (False, True):
            second_count = k - first_count
            special_b = 0 if first_gets_special else k * p
            u = first_count * q
            v = second_count * (q - p) + special_b
            after_a = u - (q if first_count else 0)
            after_b = v - max(special_b, q - p if second_count else 0)
            if after_a <= v and after_b <= u:
                values.append(u + v)
    assert max(values) == k * q + (k - 1) * p, (d, k, max(values))
    return Fraction(max(values), k * q)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are active")
    rng = Random(860332)
    cases = 0
    for unit, length in ((1, 1), (6, 3), (4, 5)):
        rows = list(cuts(unit, length))
        for a, b in product(rows, repeat=2):
            check_instance(a, b)
            cases += 1
    for _ in range(500):
        length = rng.randrange(2, 10)
        unit = rng.choice((7, 37, 10**15 + 37))
        rows = []
        for _ in range(2):
            positions = [0] + sorted(rng.randrange(unit + 1) for _ in range(length - 1)) + [unit]
            rows.append(tuple(y - x for x, y in zip(positions, positions[1:])))
        check_instance(*rows)
        cases += 1
    print(f"Allocation oracle and transfer checks passed on {cases} instances.")

    paths = 0
    for k in (2, 3, 4):
        alphabet = ((0, 0), (0, 2), (k - 2, 1), (k - 1, 1), (k, 1), (4, 0))
        for length in range(5):
            for items in product(alphabet, repeat=length):
                paths += partition_paths(items, k)
    for _ in range(1000):
        k = rng.randrange(2, 13)
        items = [(rng.randrange(10), rng.randrange(10)) for _ in range(rng.randrange(35))]
        paths += partition_paths(items, k, rng)
    print(f"Partition inequality passed on {paths} greedy paths.")

    assert check_boundary(Fraction(0), 2) == 1
    eps = Fraction(1, 10**60)
    tested = 1
    for n in (*range(2, 51), 127, 4096):
        d = 1 - Fraction(1, n)
        left = check_boundary(d - eps, n)
        at = check_boundary(d, n + 1)
        right = check_boundary(d + eps, n + 1)
        assert at - (left + eps * (1 - Fraction(1, n))) == d / (n * (n + 1))
        assert right - at == eps * (1 - Fraction(1, n + 1))
        tested += 3
    assert check_instance((913, 0, 0), (0, 913, 0)) == 1826
    print(f"Sharpness passed at {tested} rational distances below 1 and at distance 1.")


if __name__ == "__main__":
    main()
