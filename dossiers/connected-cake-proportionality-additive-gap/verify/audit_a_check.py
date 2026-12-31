"""Independent checks for Sections 3 and 4. z3-solver adds continuous searches."""

from fractions import Fraction as Q
from itertools import permutations
from math import lcm

try:
    import z3
except ModuleNotFoundError as ex:
    if ex.name != "z3":
        raise
    z3 = None


def expect(solver, expected, label):
    status = solver.check()
    if status != expected:
        detail = solver.reason_unknown() if status == z3.unknown else status
        if status == z3.sat:
            detail = solver.model()
        raise AssertionError((label, status, detail))


def finite_price(n, k):
    d, remainder = divmod(n - 1, k)
    background = Q(n - k, n)
    grid_sum = background + Q(k - remainder, d + 1) + Q(remainder, d + 2)
    return (k + background) / grid_sum


def check_cut_relaxation(n):
    price = max(finite_price(n, k) for k in range(1, n))
    # Start with n agents with zero cuts. Each positive count costs at least
    # one cut, so the budget already enforces the limit on the agent count.
    # For each d the only possible maximizing x-values are the two endpoints
    # and the kink of min(1,(d+1)x) - price*x.
    baseline = (1 - price) / n
    rewards = [Q(0)]
    for d in range(1, n):
        extrema = (Q(1, n), Q(1, d + 1), Q(1))
        best = max(min(1, (d + 1) * x) - price * x for x in extrema)
        rewards.append(best - baseline)
    best_gain = [Q(0)]
    for cuts in range(1, n):
        best_gain.append(max(best_gain[cuts - d] + rewards[d] for d in range(1, cuts + 1)))
    assert n * baseline + max(best_gain) == 0, (n, price)


def check_geometry(n):
    zero, one = z3.RealVal(0), z3.RealVal(1)
    cuts = [zero, *z3.Reals(" ".join(f"x{i}" for i in range(1, n))), one]
    grid = [zero, *z3.Reals(" ".join(f"g{i}" for i in range(1, n))), one]
    pieces = list(zip(cuts, cuts[1:]))
    cells = list(zip(grid, grid[1:]))
    solver = z3.SolverFor("QF_LRA")
    solver.add(*(lo < hi for lo, hi in pieces + cells))
    solver.add(z3.Or(*(x != y for x, y in zip(cuts, grid))))
    for left, right in pieces:
        for lo, hi in cells:
            solver.add(z3.Not(z3.And(left <= lo, right >= hi, right - left > hi - lo)))
    expect(solver, z3.unsat, "different grids without an enlarged cell")

    # Scale the specialist's uniform interior to [0,4], the minimum in
    # the rigidity argument. Allow arbitrary real cut positions, including
    # boundary ties, both partial exterior pieces and arbitrary cell widths.
    edges = [z3.RealVal(-1), *cuts[1:-1], z3.RealVal(5)]
    solver = z3.SolverFor("QF_LRA")
    contained = []
    for lo, hi in zip(edges, edges[1:]):
        solver.add(lo < hi)
        solver.add(z3.If(hi < 4, hi, 4) - z3.If(lo > 0, lo, 0) <= 1)
        contained.append(z3.And(lo >= 0, hi <= 4))
    solver.add(z3.Sum([z3.If(test, 1, 0) for test in contained]) <= 1)
    expect(solver, z3.unsat, "fewer than two whole pieces inside")


def ramp(t, lo, hi):
    """CDF of uniform probability on [lo,hi]."""
    return z3.If(t <= lo, 0, z3.If(t >= hi, 1, (t - lo) / (hi - lo)))


def check_mesh(n, k, a):
    b = n - k
    width = 2 * lcm(b, k, n)
    ends = range(2 * width + 1)

    def cdf(i, t):
        if i >= b:
            return Q(min(width, max(0, k * (t - width) - (i - b) * width)), width)
        private_share = Q(min(width, max(0, b * t - i * width)), width)
        suffix_share = Q(max(0, t - width), width)
        return private_share * a / n + suffix_share * (1 - a / n)

    rows = [[cdf(i, t) for t in ends] for i in range(n)]
    # A state is a subset of owners and the right endpoint of their union.
    # Keep the best proportional welfare on that prefix over all their orders.
    states = [{0: Q(0)}] + [{} for _ in range((1 << n) - 1)]
    for mask, layer in enumerate(states):
        for i, row in enumerate(rows):
            if mask & (1 << i):
                continue
            target = states[mask | (1 << i)]
            for left, welfare in layer.items():
                for right in range(left + 1, len(row)):
                    gain = row[right] - row[left]
                    if gain >= Q(1, n):
                        target[right] = max(target.get(right, 0), welfare + gain)
    achieved = states[-1][2 * width]
    if a == 1:
        assert achieved == k + Q(b, n)
    else:
        assert 1 <= achieved <= Q(k * k) / (n - a) + Q(b, n)


def check_prefix(n, k, a):
    # Use [-1,0] for the prefix and [0,1] for the suffix. Build actual
    # utilities from their CDFs, without constraining who crosses the prefix.
    b = n - k
    cuts = [z3.RealVal(-1), *z3.Reals(" ".join(f"c{i}" for i in range(1, n))), z3.RealVal(1)]
    cdfs = []
    for i in range(b):
        lo, hi = Q(i, b) - 1, Q(i + 1, b) - 1
        cdfs.append([ramp(t, lo, hi) * (a / n) + ramp(t, 0, 1) * (1 - a / n) for t in cuts])
    for i in range(k):
        cdfs.append([ramp(t, Q(i, k), Q(i + 1, k)) for t in cuts])
    solver = z3.SolverFor("QF_LRA")
    solver.add(*(lo <= hi for lo, hi in zip(cuts, cuts[1:])))
    private_welfare = k + b * a / n
    prop_bound = Q(k * k) / (n - a) + Q(b, n)
    reachable = False
    for order in permutations(range(n)):
        own = [cdfs[agent][j + 1] - cdfs[agent][j] for j, agent in enumerate(order)]
        welfare = z3.Sum(own)
        solver.push()
        solver.add(welfare > private_welfare)
        expect(solver, z3.unsat, ("OPT", n, a, order))
        solver.pop()
        solver.push()
        solver.add(*(value >= Q(1, n) for value in own))
        solver.push()
        solver.add(welfare > (prop_bound if a < 1 else private_welfare))
        expect(solver, z3.unsat, ("PROP", n, a, order))
        solver.pop()
        if not reachable:
            # At a=1 require a proportional optimum as well as feasibility.
            if a == 1:
                solver.add(welfare == private_welfare)
            status = solver.check()
            if status == z3.unknown:
                raise AssertionError(solver.reason_unknown())
            reachable = status == z3.sat
        solver.pop()
    assert reachable
    if a == 1:
        assert private_welfare - prop_bound == Q(k * (b - 1), n - 1)


if __name__ == "__main__":
    for n in (*range(2, 41), 63, 64, 65, 99, 100, 101):
        check_cut_relaxation(n)
    print("Cut relaxation attained the balanced formula for all 45 tested n.")
    profiles = [(n, 2, a) for n in (3, 4, 5) for a in (Q(1, 997), Q(996, 997), Q(1))]
    for profile in profiles:
        check_mesh(*profile)
    print("Exact mesh welfare passed on all 9 profiles.")
    if z3 is None:
        print("Continuous-cut searches skipped (z3-solver unavailable).")
        raise SystemExit(0)
    for n in (6, 11, 12):
        check_geometry(n)
    print("Both rigidity obstructions were unsatisfiable for real cuts at n=6,11,12.")
    for profile in profiles:
        check_prefix(*profile)
    print("All orders and all real cuts passed on 9 prefix profiles, including a=1.")
