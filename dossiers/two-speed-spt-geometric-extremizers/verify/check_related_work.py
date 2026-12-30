"""Check the comparisons in PROOF_NOTE.md with exact rational arithmetic."""

from fractions import Fraction as Q
from math import ceil


def slots(speed, n):
    return sorted([i / v for v in (Q(1), speed) for i in range(1, n + 1)])[:n]


def check_construction(speed, n):
    q = 1 - 1 / speed
    r = ceil(speed)
    assert n >= r
    jobs = [Q(1)]
    total = jobs[0]
    while len(jobs) < n:
        job = max(jobs[-1], total / (speed - 1))
        total += job
        assert total / speed <= job
        jobs.append(job)

    sizes = [job / jobs[-1] for job in reversed(jobs)]
    m = n - r + 1
    assert sizes[:m] == [q**i for i in range(m)]
    assert all(p <= q**(n - r) for p in sizes[m:])
    costs = []
    for weights in ([k / speed for k in range(1, n + 1)], slots(speed, n)):
        terms = [p * w for p, w in zip(sizes, weights)]
        assert sum(terms[m:]) <= (r - 1) * (n / speed) * q**(n - r)
        costs.append(sum(terms))
    return costs[0] / costs[1]


def main():
    for s, expected in [(Q(3, 2), Q(121, 102)), (Q(2), Q(7, 6))]:
        a, b = s.numerator, s.denominator
        length = a + b
        q = 1 - 1 / s
        block = slots(s, length)
        assert slots(s, 2 * length) == block + [v + b for v in block]
        first = sum(v * q**i for i, v in enumerate(block))
        series = (first + b * s * q**length) / (1 - q**length)
        assert s / series == expected

    for s in map(Q, ("101/100", "3/2", "2", "201/100", "3", "7/2", "10")):
        for n in (ceil(s), ceil(s) + 1, 50):
            check_construction(s, n)
    ratio = check_construction(Q("1.58605"), 250)
    assert Q("1.18795") < ratio < Q("1.18805")
    print(f"Passed exact comparisons and recurrence checks. Table 5.1 ratio {float(ratio):.10f}")


if __name__ == "__main__":
    main()
