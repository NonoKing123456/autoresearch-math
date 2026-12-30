"""Audit with Python 3.10+. Optional z3-solver adds an independent LRA check.

Without Z3, enumerate the patterns by cuts and run the appendix's exact
certificate verifier on each. The arithmetic and schedule checks always run.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product

try:
    import z3
except ModuleNotFoundError as exc:
    if exc.name != "z3":
        raise
    z3 = None
    if __package__:
        from . import check_main
    else:
        import check_main


def blocks(total, machines):
    """All ordered positive compositions, represented by contiguous ranges."""
    for cuts in combinations(range(1, total), machines - 1):
        bounds = (0, *cuts, total)
        yield tuple(range(a, b) for a, b in zip(bounds, bounds[1:]))


def finite_system(starts, bins, alpha, compressed):
    """Direct real inequalities with critical size fixed at one."""
    n = sum(map(len, bins))
    h = len(bins)
    x, y, z = (z3.RealVector(name, n) for name in ("start", "end", "bin"))
    solver = z3.SolverFor("QF_LRA")
    first = [x[s[0]] for s in starts]
    totals = [sum(z[j] for j in b) for b in bins]
    g = 2 - z3.RealVal(str(Fraction(2, 3) ** (h - 1)))

    def descending(values):
        solver.add([a >= b for a, b in zip(values, values[1:])])

    descending(first)
    descending(totals)
    solver.add(x[-1] == 1, sum(y) == sum(z))
    for start, end, size in zip(x, y, z):
        solver.add(1 <= end, end <= start, start <= first[0],
                   1 <= size, size <= first[0])
        solver.add(z3.Or([end <= z[b[0]] for b in bins]))
        solver.add(z3.Or([size == v for v in y]))
        if compressed:
            solver.add(z3.Implies(start != end, (alpha - 1) * start < 1))
        else:
            solver.add(start == end)

    singletons = []
    for i, (s, b) in enumerate(zip(starts, bins)):
        descending([x[j] for j in s])
        descending([z[j] for j in b])
        workload = sum(x[j] for j in s)
        solver.add(workload + 1 > alpha * totals[i])
        if len(s) >= len(b):
            solver.add(z3.Or([z[k] > x[j] for j, k in zip(s, b)]))
        if compressed and len(s) == 1:
            singletons.append(i)
            solver.add(y[s[0]] > g)
        elif compressed:
            last = x[s[-1]]
            heavy = (alpha - 1) * workload >= 1
            for start, end in zip(x, y):
                solver.add(z3.Implies(z3.And(heavy, start >= last), end >= last))
            for k in range(i + 1, h):
                solver.add(z3.Implies(z3.And(heavy, first[k] < last), totals[k] < last))
    if singletons:
        last_index = singletons[-1]
        prefix = sum(y[s[0]] for s in starts[:last_index + 1])
        solver.add(prefix > g + last_index * (2 * alpha - 1))
    return solver


def check_finite_lemma():
    groups = [(False, 2, 4), (False, 2, 5)]
    groups.extend((True, 2, h) for h in range(1, 4))
    groups.extend((True, 3, h) for h in range(2, 6))
    checked = []
    if z3 is None:
        check_main.counts = Counter()
    for compressed, d, h in groups:
        if z3 is not None:
            alpha = z3.RealVal("1.474" if compressed else {4: "1.432", 5: "1.459"}[h])
        count = 0
        for starts, bins in product(blocks(h + d - 1, h), blocks(h + d, h)):
            if compressed and any(len(s) == len(b) == 1 for s, b in zip(starts, bins)):
                continue
            if z3 is None:
                b = tuple(map(len, bins))
                l = tuple(map(len, starts))
                dim, rows, clauses = check_main.system(b, l, 0 if compressed else h)
                check_main.refute((1, [-1] + list(range(dim)), {}), rows, clauses)
            else:
                solver = finite_system(starts, bins, alpha, compressed)
                result = solver.check()
                if result != z3.unsat:
                    details = solver.model() if result == z3.sat else solver.reason_unknown()
                    raise ValueError((compressed, starts, bins, result, details))
            count += 1
        checked.append(count)
    if checked != [40, 75, 1, 4, 3, 10, 27, 28, 10]:
        raise ValueError(checked)
    if z3 is None:
        if check_main.counts != Counter(calls=1705, closed=1041):
            raise ValueError(check_main.counts)
        print("Z3 unavailable. Appendix verifier certified 1041 leaves in 1705 calls.")
    else:
        print("Independent Z3 real arithmetic check passed.")
    print(f"{sum(checked)} UNSAT, group counts {checked}")


def polynomial(m, x):
    return 2 * x**m - sum(x**j for j in range(1, m)) - 2


def check_constants():
    numerators = (1280, 1383, 1432, 1459, 1474)
    expected = (-3200, -5191226, -8999989248, -2426169058402, -15444007781560448)
    for m, (p, value) in enumerate(zip(numerators, expected), 2):
        x = Fraction(p, 1000)
        if 1000**m * polynomial(m, x) != value or value >= 0:
            raise ValueError(("root bound", m))
        if m < 6:
            bound = (m - 1) / (x - 1) - m - 2 * (x - 1)
            if bound >= (2 if m <= 3 else 3):
                raise ValueError(("small-machine cutoff", m, bound))
    delta = Fraction(11, 100)
    if 1 / (Fraction(1474, 1000) - 1) >= 2 + delta:
        raise ValueError("fixed-point cutoff")
    if (1 - delta)**2 <= Fraction(3, 2) * delta * (1 + delta):
        raise ValueError("one-core contradiction")
    print("All five root substitutions and the analytic cutoffs agree")


def final_loads(speeds, jobs, greedy):
    states = {(0,) * len(speeds)}
    for job in jobs:
        successors = set()
        for loads in states:
            machines = range(len(speeds))
            if greedy:
                finish = [Fraction(w + job, s) for w, s in zip(loads, speeds)]
                best = min(finish)
                machines = [i for i, value in enumerate(finish) if value == best]
            for i in machines:
                successors.add(loads[:i] + (loads[i] + job,) + loads[i + 1:])
        states = successors
    return states


def check_schedules():
    count = 0
    for m in (2, 3):
        for speeds in combinations_with_replacement(range(1, 4), m):
            def makespan(loads):
                return max(Fraction(w, s) for w, s in zip(loads, speeds))
            for n in range(1, m + 4):
                for ascending in combinations_with_replacement(range(1, 4), n):
                    jobs = ascending[::-1]
                    benchmark = min(makespan(w) for w in final_loads(speeds, jobs, False)
                                    if n - sum(load > 0 for load in w) <= 3)
                    worst = max(map(makespan, final_loads(speeds, jobs, True)))
                    # The polynomial has the sign of x - rho_m on x > 0.
                    if polynomial(m, worst / benchmark) > 0:
                        raise ValueError((speeds, jobs, worst, benchmark))
                    count += 1
    print(f"All tie outcomes satisfy the bound on {count} small scheduling instances")


def check_deletion():
    """Try every displacement of up to four precritical jobs on three bins.

    Machine 0 is removed. Capacities equal the original benchmark loads,
    which tests feasibility at the tightest possible speeds. Search for a
    surviving placement from scratch, without using the proof's matching.
    """
    count = emptied = critical_displaced = overlapping = 0
    for jobs in combinations_with_replacement(range(1, 4), 5):
        sizes = jobs[::-1]
        for allocation in product(range(3), repeat=len(sizes)):
            if len(set(allocation)) != 3:
                continue
            capacities = tuple(sum(p for p, k in zip(sizes, allocation) if k == i)
                               for i in range(3))
            bin_jobs = [p for p, k in zip(sizes, allocation) if k == 0]
            for mask in range(1 << (len(sizes) - 1)):
                deleted = [bool(mask & (1 << j)) for j in range(len(sizes))]
                lpt_jobs = [p for p, drop in zip(sizes, deleted) if drop]
                if len(lpt_jobs) < len(bin_jobs) or any(
                    x < z for x, z in zip(lpt_jobs, bin_jobs)
                ):
                    continue
                loads = [sum(p for p, k, drop in zip(sizes, allocation, deleted)
                             if k == i and not drop) for i in (1, 2)]
                homeless = [p for p, k, drop in zip(sizes, allocation, deleted)
                            if k == 0 and not drop]
                most_occupied = -1
                for placement in product(range(2), repeat=len(homeless)):
                    result = loads.copy()
                    for target, size in zip(placement, homeless):
                        result[target] += size
                    if all(w <= s for w, s in zip(result, capacities[1:])):
                        most_occupied = max(most_occupied, sum(w > 0 for w in result))
                if most_occupied < 0 or 2 - most_occupied > len(lpt_jobs) - len(bin_jobs):
                    raise ValueError(("deletion", sizes, allocation, deleted))
                count += 1
                emptied += most_occupied < 2
                critical_displaced += allocation[-1] == 0
                overlapping += any(k == 0 and drop for k, drop in zip(allocation, deleted))
    if not (emptied and critical_displaced and overlapping):
        raise ValueError("deletion boundary cases were missed")
    print(f"{count} deletions feasible, including {emptied} with unavoidable bin loss")


def check_near_equality():
    """Round a sharp benchmark to integer speeds and test both sides of ties.

    Work backwards from the last unit by rational iteration. Give each
    singleton its own speed and the two units a speed of twice the unit.
    Scaled total size equals total speed, so the benchmark remains optimal.
    """
    scale = 10**12
    for m in (2, 3, 5, 6, 7, 12, 24, 48):
        lo, hi = Fraction(1), Fraction(3, 2)
        for _ in range(60):
            mid = (lo + hi) / 2
            if polynomial(m, mid) > 0:
                hi = mid
            else:
                lo = mid
        sizes = [Fraction(1)]
        for _ in range(m - 1):
            sizes.append((sizes[-1] + 1) / mid)
        for upward in (False, True):
            other = tuple((v.numerator * scale + (v.denominator - 1 if upward else 0))
                          // v.denominator for v in reversed(sizes[1:]))
            speeds = (2 * scale, *other)
            jobs = (*other, scale, scale)
            # Directly enumerate each attainable load vector at every tied step.
            for state in final_loads(speeds, jobs, True):
                ratio = max(Fraction(w, s) for w, s in zip(state, speeds))
                if polynomial(m, ratio) > 0 or ratio < lo - Fraction(1, 10**9):
                    raise ValueError(("near equality", m, upward, ratio))
    print("Both rational roundings of eight near-sharp benchmarks passed through m=48")


if __name__ == "__main__":
    check_constants()
    check_schedules()
    check_deletion()
    check_near_equality()
    check_finite_lemma()
