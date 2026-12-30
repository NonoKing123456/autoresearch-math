"""Section 4. Check witnesses and search for extensions using audit_a_check."""

from itertools import product
from audit_a_check import feasible


def verify(singles):
    s = len(singles)
    k = s-1
    pool = {("P", j) for j in range(k)}
    large = {("A", i) for i in range(s)}
    small = set()
    rows, start, full = [], [], []
    unit = 1000*s

    def agent(row, floor, price, old, new):
        rows.append((row, floor, price))
        start.append(old)
        full.append(new)

    # Put all B goods with the first s_i, and omit a pool good from
    # the last anchor holder in this order.
    dest = singles.index(False)
    for i, single in enumerate(singles):
        a, nxt = ("A", i), ("A", (i+1) % s)
        prev = (i-1) % s
        shifted = {nxt}
        offset = (i-dest) % s
        if offset < k:
            shifted.add(("P", offset))
        if single:
            b1, b2 = ("B", i, 1), ("B", i, 2)
            small.update([b1, b2])
            agent({a: unit-20, nxt: unit-15, b1: 10, b2: 10},
                  unit, 16, {a, b1, b2}, shifted)
        else:
            b, c = ("B", i), ("C", i)
            small.add(b)
            large.add(c)
            row = {a: 9, b: 1, c: 11}
            if singles[prev]:
                row["B", prev, 1] = row["B", prev, 2] = 4
            if i == dest:
                receiver = len(rows)
            agent(row, 10, 0, {a, b}, {c})
            agent({c: unit, nxt: unit-15}, unit, 16, {c}, shifted)
    full[receiver].update(small)
    assert len(rows) == 2*s-sum(singles)
    assert len(large | small | pool) == 4*s-1
    for allocation, expected, unenvied in [(start, large | small, 0),
                                           (full, large | small | pool, receiver)]:
        assert set().union(*allocation) == expected
        assert sum(map(len, allocation)) == len(expected)
        for i, (row, floor, price) in enumerate(rows):
            w = {**row, **dict.fromkeys(pool, price)}
            own = sum(w.get(x, 0) for x in allocation[i])
            if allocation is start:
                assert own == floor
            for j, bundle in enumerate(allocation):
                vals = [w.get(x, 0) for x in bundle]
                assert sum(vals)-min(vals) <= own, (singles, i, j)
                if j == unenvied:
                    assert sum(vals) <= own
    return rows, large, k


def parameters():
    for n in range(1, 601):
        f = 2*n//3
        for m in range(4*n+3):
            upper = max(0, min(n-2, (m-n-1)//2, (m-3)//4))
            lower = max(0, min(upper, f-1))
            if m <= 4*f+2 or n <= 2:
                assert upper == lower
            if lower:
                s = lower+1
                r = max(0, 2*s-n)
                extra = n-(2*s-r)
                assert 0 <= 2*r <= s and extra >= 0
                assert 4*s-1+extra <= m
            if m <= 2*n:
                assert lower == max(0, min((m-n-1)//2, n//2-1))


if __name__ == "__main__":
    parameters()
    print("Sharp range and padding verified through n=600")
    total = searches = 0
    for s in range(2, 12):
        for singles in product((False, True), repeat=s):
            if any(x and singles[i-1] for i, x in enumerate(singles)):
                continue
            instance = verify(singles)
            total += 1
            # One representative per rotation class for the expensive check.
            if s <= 6 and all(singles <= singles[i:]+singles[:i] for i in range(s)):
                assert feasible(instance, 0)
                assert not feasible(instance, 1), singles
                searches += 1
    print(total, "cyclic patterns checked,", searches, "exact searches passed")
