"""Exact independent audit. Run with python verify/audit_a_check.py."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import gcd


def claimed_ratio(speed):
    # Integrating each slot's indicator {y < a_k} and summing the
    # geometric tail gives 1/R = integral q**N(y) dy. For speed a/b,
    # N(y+b) = N(y)+a+b. Grid cells of width 1/a contain no interior jump.
    a, b = speed.numerator, speed.denominator
    q = 1 - 1 / speed
    area = sum(q ** (i // a + i // b) for i in range(a * b)) / a
    return (1 - q ** (a + b)) / area


def completion_rows(assignment, speed):
    # Job indices increase with processing time, then with tie priority.
    # Each row gives one job's completion time scaled by speed.numerator.
    return tuple(
        tuple((speed.denominator if fast else speed.numerator)
              if i <= j and assignment[i] == fast else 0
              for i in range(len(assignment)))
        for j, fast in enumerate(assignment)
    )


def dot(left, right):
    return sum(a * b for a, b in zip(left, right))


@lru_cache(maxsize=16384)
def determinant(rows):
    if not rows:
        return 1
    return sum((-1) ** i * entry * determinant(
        tuple(row[:i] + row[i + 1:] for row in rows[1:]))
        for i, entry in enumerate(rows[0]) if entry)


def vertex_rays(normals, n):
    # Normalize the largest job to 1. Every vertex of the resulting bounded
    # polytope has n-1 independent active homogeneous rows. Their signed
    # minors give its ray exactly. Zero-size initial jobs include smaller n.
    rays = set()
    for active in combinations(normals, n - 1):
        direction = tuple((-1) ** i * determinant(
            tuple(row[:i] + row[i + 1:] for row in active)) for i in range(n))
        if direction[-1] == 0:
            continue
        scale = gcd(*direction) * (1 if direction[-1] > 0 else -1)
        jobs = tuple(x // scale for x in direction)
        if jobs not in rays and all(dot(row, jobs) >= 0 for row in normals):
            rays.add(jobs)
    return rays


def audit(speed, n):
    profiles = list(product((False, True), repeat=n))
    times = {m: completion_rows(m, speed) for m in profiles}
    costs = {m: tuple(map(sum, zip(*rows))) for m, rows in times.items()}
    order = [tuple(int(i == j) - int(i == j - 1) for i in range(n))
             for j in range(n)]
    ratio = claimed_ratio(speed)
    count = 0
    seen_equal_jobs = seen_indifference = False
    for m in profiles:
        deviations = []
        for j in range(n):
            other = m[:j] + (not m[j],) + m[j + 1:]
            deviations.append(tuple(a - b for a, b in zip(times[other][j], times[m][j])))
        for jobs in vertex_rays(order + deviations, n):
            count += 1
            opt = min(dot(cost, jobs) for cost in costs.values())
            actual = dot(costs[m], jobs)
            # Each comparison to an alternative schedule is linear in jobs,
            # so checking all vertices certifies the entire polytope.
            if actual * ratio.denominator > opt * ratio.numerator:
                raise AssertionError((speed, jobs, m, actual, opt, ratio))
            seen_equal_jobs |= any(x == y > 0 for x, y in zip(jobs, jobs[1:]))
            seen_indifference |= any(p > 0 and dot(row, jobs) == 0
                                     for p, row in zip(jobs, deviations))
    assert count and seen_equal_jobs
    if speed <= n:
        assert seen_indifference
    return count


def uniform_ratio_lower_bound(lo, hi, terms=80):
    """A rational lower bound on the proposed R(s) throughout [lo, hi]."""
    # Each slot decreases with speed, while the geometric factor increases.
    # For omitted slots use a_k(s) <= k/lo and sum the arithmetico-geometric tail.
    q = 1 - 1 / hi
    slots = sorted([Fraction(k) for k in range(1, terms + 1)]
                   + [k / lo for k in range(1, terms + 1)])[:terms]
    bound = sum(slot * q**i for i, slot in enumerate(slots))
    bound += q**terms * hi * (terms + hi) / lo
    return lo / bound


def audit_speed_interval(lo, hi, n):
    """Certify every real speed in the interval by checking literal deviations."""
    bound = uniform_ratio_lower_bound(lo, hi)
    equilibria = singleton = 0
    for jobs in combinations_with_replacement((1, 2, 4), n):
        schedules = []
        for mask in range(1 << n):
            loads = [0, 0]
            costs = [0, 0]
            first, last = lo, hi
            for j, p in enumerate(jobs):
                # Fast is a best response precisely at speeds >= switch_speed.
                # Both closed half-intervals contain the indifference point.
                switch_speed = Fraction(loads[1] + p, loads[0] + p)
                machine = (mask >> j) & 1
                if machine:
                    first = max(first, switch_speed)
                else:
                    last = min(last, switch_speed)
                loads[machine] += p
                costs[machine] += loads[machine]
            schedules.append((first, last, *costs))
        # Every schedule's cost decreases with speed, even when it ceases to
        # be an equilibrium. The exhaustive minimum at hi lower bounds OPT.
        opt_lower = min(slow + fast / hi for _, _, slow, fast in schedules)
        for first, last, slow, fast in schedules:
            if first <= last:
                upper = slow + fast / first
                assert upper <= bound * opt_lower, (jobs, first, last, upper, opt_lower, bound)
                equilibria += 1
                singleton += int(first == last)
    return equilibria, singleton


def main():
    speeds = list(map(Fraction, ("101/100", "4/3", "3/2", "8/5", "5/3",
                                 "199/100", "2", "201/100", "5/2", "4", "17")))
    assert claimed_ratio(Fraction(2)) == Fraction(7, 6)
    count = sum(audit(s, 5) for s in speeds)
    print(f"Passed {count} equilibrium-vertex checks at {len(speeds)} exact speeds "
          "for all ordered real job sizes with at most 5 jobs.")

    # The first and fourth intervals contain sqrt(2) and the golden ratio.
    # Others cross changes in the slot order or include machine-choice ties.
    intervals = [("1.41421", "1.41422"), ("1.4999", "1.5001"),
                 ("1.58595", "1.58615"), ("1.61803", "1.61804"),
                 ("1.9999", "2.0001"), ("2.9999", "3.0001"),
                 ("1.000099", "1.000101"), ("7.9999", "8.0001")]
    counts = [audit_speed_interval(Fraction(lo), Fraction(hi), 8)
              for lo, hi in intervals]
    equilibria = sum(x for x, _ in counts)
    singletons = sum(x for _, x in counts)
    assert singletons > 0
    print(f"Certified {equilibria} equilibrium profiles, including {singletons} "
          f"supported at a single speed, over {len(intervals)} real-speed intervals "
          "for all 8-job multisets with sizes in {1, 2, 4}.")


if __name__ == "__main__":
    main()
