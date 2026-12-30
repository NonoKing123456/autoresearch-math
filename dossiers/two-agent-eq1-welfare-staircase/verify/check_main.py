"""Exact integer checks for PROOF_NOTE.md. Run with Python 3, without -O."""

from collections import Counter


def instances(n):
    """All multisets of nonzero pairs summing to (n,n), in lexical order."""
    def extend(x, y, least):
        if x == y == 0:
            yield ()
            return
        for i in range(least[0], x + 1):
            low = least[1] if i == least[0] else 0
            for j in range(low, y + 1):
                for tail in extend(x - i, y - j, (i, j)):
                    yield ((i, j),) + tail

    yield from extend(n, n, (0, 1))


def optimum_eq1(goods):
    """Independent enumeration of all allocations, using the original definition."""
    def search(i, u, v, largest_a, largest_b):
        if i == len(goods):
            return u + v if u - largest_a <= v and v - largest_b <= u else -1
        a, b = goods[i]
        return max(search(i + 1, u + a, v, max(largest_a, a), largest_b),
                   search(i + 1, u, v + b, largest_a, max(largest_b, b)))

    return search(0, 0, 0, 0, 0)


def construct(goods, n, d, k, reverse, cases):
    # Assign ties to the first agent, then rename the richer agent as a.
    left = [(a, b) for a, b in goods if a >= b]
    right = [(a, b) for a, b in goods if a < b]
    if sum(a for a, b in left) < sum(b for a, b in right):
        left, right = ([(b, a) for a, b in right], [(b, a) for a, b in left])
    assert sum(a - b for a, b in left) == d
    gap = sum(a + b for a, b in left) - n
    assert 0 <= gap <= sum(b for a, b in left) <= n - d
    if reverse:
        left.reverse()
    left.sort(key=lambda g: k * g[1] < sum(g))
    bins = [[] for _ in range(k)]
    loads = [0] * k
    for i, g in enumerate(left):
        j = min(range(k), key=loads.__getitem__)
        bins[j].append(i)
        loads[j] += sum(g)

    def suffices(s):
        return (sum(sum(left[i]) for i in s)
                + max((a for i, (a, b) in enumerate(left) if i not in s), default=0)
                >= gap)

    def cost(s):
        return sum(left[i][0] - left[i][1] for i in s)

    for j, group in enumerate(bins):
        assert suffices(group), (goods, bins, j)
        if loads[j] < gap:
            last = [h[-1] for m, h in enumerate(bins) if m != j and h]
            early = [i for i in last if k * left[i][1] >= sum(left[i])]
            if early:
                i = min(early)
                p = sum(sum(left[r]) for h in bins if h and h[-1] == i for r in h[:-1])
                assert sum(left[r][1] for r in range(i)) >= p
                assert sum(left[r][1] for r in last) <= sum(b for a, b in left) - p
                cases["early last"] += 1
            else:
                cases["all late or empty"] += 1

    s = set(min(bins, key=cost))
    assert k * cost(s) <= d
    for i in sorted(s):
        if suffices(s - {i}):
            s.remove(i)
    assert suffices(s) and all(not suffices(s - {i}) for i in s)
    first = [a for i, (a, b) in enumerate(left) if i not in s]
    second = [b for a, b in right] + [left[i][1] for i in s]
    u, v = sum(first), sum(second)
    assert u - max(first, default=0) <= v and v - max(second, default=0) <= u
    assert u + v == n + d - cost(s)
    return u + v


def check(goods, brute, cases):
    n = sum(a for a, b in goods)
    assert n == sum(b for a, b in goods)
    d = sum(abs(a - b) for a, b in goods) // 2
    if d == n:
        assert all(a * b == 0 for a, b in goods)
        result = 2 * n
    else:
        k = 1 + n // (n - d)
        result = max(construct(goods, n, d, k, reverse, cases)
                     for reverse in (False, True))
        assert k * result >= k * (n + d) - d
    assert 5 * (n + d) <= 6 * result
    if brute:
        best = optimum_eq1(goods)
        assert result <= best <= n + d
        return best


def main():
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    cases = Counter()
    for n, count in [(8, 8406), (10, 59521)]:
        seen = 0
        for goods in instances(n):
            check(goods, n == 8, cases)
            seen += 1
        assert seen == count
        print(f"denominator {n}: {seen} instances, brute force = {n == 8}")
    check(((0, 0), (0, 0), (1, 1)), True, cases)
    # At t=1/(k-1), just below this value, and just above 1/k.
    examples = 0
    for k in range(2, 15):
        m = 100 * k * (k - 1)
        for r in (m // (k - 1), m // (k - 1) - 1, m // k + 1):
            assert 1 + m // r == k
            goods = ((m, r),) * k + ((0, k * (m - r)),)
            assert check(goods, True, cases) == k * m + (k - 1) * (m - r)
            examples += 1
    print(f"{examples} sharp examples passed, branch counts = {dict(cases)}")
    assert len(cases) == 2


if __name__ == "__main__":
    main()
