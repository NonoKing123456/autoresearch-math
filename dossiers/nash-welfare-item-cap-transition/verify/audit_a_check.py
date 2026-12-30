"""Independent exact-arithmetic audit. Run with python verify/audit_a_check.py."""

from fractions import Fraction as Q
from itertools import product
from math import isqrt, prod
from random import Random


def optimum(c2):
    """Return F/c and all winners. Bound the infinite tail independently."""
    best, winners, j = Q(0), [], 1
    while j == 1 or 1 / ((j - 1) * c2) >= best:
        candidate = j / (1 + j * (j - 1) * c2)
        if candidate > best:
            best, winners = candidate, []
        if candidate == best:
            winners.append(j)
        j += 1
    return best, winners


def scalar_checks():
    # Eliminate x directly: if p is the fraction of the cap realized, the
    # least feasible x is c*p*(1-r)/r. Test the resulting ratio, including
    # equality at unequal partitions on the flat part at each transition.
    rng = Random(1459)
    checked = 0
    for b in (1, 2, 3, 5, 11, 37, 89):
        for perturb in (Q(1) - Q(1, 10**9), Q(1), Q(1) + Q(1, 10**9)):
            c2 = perturb / (b * (b + 1))
            bound, winners = optimum(c2)
            expected = [b, b + 1] if perturb == 1 else [b + (perturb < 1)]
            assert winners == expected
            a = c2 * bound
            for step in range(13):
                s = Q(step, 12 * (b + 1))
                shares = [(1 - s) / b] * b + ([s] if s else [])
                for adversarial in (True, False):
                    credits = [
                        Q(1) if r == 1 else min(Q(1), r / (2 * a * (1 - r)))
                        for r in shares
                    ] if adversarial else [Q(rng.randrange(18), 17) for _ in shares]
                    cost = sum(p*p * (1-r)/r for r, p in zip(shares, credits))
                    ratio = sum(credits) / (1 + c2 * cost)
                    assert ratio <= bound
                    if perturb == 1 and adversarial:
                        assert ratio == bound
                    checked += 1
    return checked


def all_winners(raw):
    # The common denominator of every product is the product of row sums.
    best, winners = 0, []
    for owners in product(range(len(raw)), repeat=len(raw[0])):
        pay = [0] * len(raw)
        for g, j in enumerate(owners):
            pay[j] += raw[j][g]
        score = prod(pay)
        if score > best:
            best, winners = score, []
        if score == best and score:
            winners.append(owners)
    return winners


def market_checks():
    # n=4 gives an exact square root. Lemma 2 permits an independent tau.
    tau = Q(1, 32)
    rng = Random(1499)
    profiles = [
        # Exact D cutoff, with both specialists tied for the personal good.
        [[1, 0, 0, 0], [2047, 1, 0, 0], [0, 1, 31, 0], [0, 1, 0, 31]],
        # Both specialists can gain a personal good at an exact product tie.
        [[1, 0, 0, 0, 0], [9998, 1, 1, 0, 0],
         [0, 1, 1, 1, 0], [0, 1, 1, 0, 1]],
        # A completely worthless good may be assigned anywhere.
        [[1, 0, 0, 0, 0], [0, 1, 0, 0, 0],
         [0, 0, 1, 0, 0], [0, 0, 0, 1, 0]],
    ]
    for _ in range(48):
        rows = [[rng.randrange(5) for _ in range(6)] for _ in range(4)]
        if all(map(sum, rows)):
            profiles.append(rows)

    totals = dict(winners=0, discounts=0, tied_credits=0, tied_welfares=0)
    for raw in profiles:
        v = [[Q(x, sum(row)) for x in row] for row in raw]
        agents, goods = range(4), range(len(raw[0]))
        w = [max(row[g] for row in v) for g in goods]
        top = [[i for i in agents if v[i][g] == w[g]] for g in goods]
        c = 2 * max(w)
        factor = 2 * c * optimum(c*c)[0]
        welfares = set()
        for owner in all_winners(raw):
            totals["winners"] += 1
            bundle = [[sum((v[i][g] for g in goods if owner[g] == j), Q(0))
                       for j in agents] for i in agents]
            u = [bundle[i][i] for i in agents]
            welfares.add(sum(u))
            # Maximize the left side minus the weighted term over every
            # subcollection AND every possible highest-valuer tie resolution.
            excess = sum(w[g] * max(0, 1 - factor * min(u[i] for i in top[g]))
                         for g in goods)
            assert excess <= factor
            small = {i for i in agents if u[i] <= tau**2 / 2}
            selected = []
            for g, j in enumerate(owner):
                share = v[j][g] / u[j]
                for i in agents:
                    assert (1 - share) * v[i][g] <= u[i] * share
                if j in small and w[g] and w[g] >= tau * share / 2:
                    selected.append(g)
            if any(len(top[g]) > 1 for g in selected):
                totals["tied_credits"] += 1
            for recipients in product(*(top[g] for g in selected)):
                credit = [Q(0)] * 4
                for g, i in zip(selected, recipients):
                    credit[i] += w[g]
                target = {i for i in agents if i not in small and credit[i] >= tau}
                totals["discounts"] += bool(target)
                discount = [16*tau if i in target else Q(1) for i in agents]
                q = [discount[i] * u[i] for i in agents]
                reached = set(small)
                edges = [{j for j in agents if discount[i] * bundle[i][j] > q[j]}
                         for i in agents]
                for _ in agents:
                    reached.update(set().union(*(edges[i] for i in reached)))
                sinks = {i for i in agents if not edges[i]}
                assert sinks - target and not (reached & sinks & target)
                assert sum(q) >= 1
                assert sum(u[i] for i in target) <= sum(u) - 1 + 16*tau*sum(u)
        totals["tied_welfares"] += len(welfares) > 1
    assert all(totals.values())
    return totals


def rounding_checks():
    checked = 0
    for c in (Q(1, 100), Q(1, 3), Q(1), Q(7)):
        for b in (1, 2, 5, 37):
            target = b*c / (1 + b*(b-1)*c*c)
            # Consecutive market sizes straddling a ceiling jump in k.
            for offset in (-1, 0, 1):
                n = (10**8 * c.numerator)**2 + offset
                t = n / (c*c)
                k = isqrt(t.numerator // t.denominator)
                k += k*k < t
                m = -((-b*n) // (k-b))
                p = n-k-m
                d, eta = Q(1, k), Q(1, n*n)
                e = eta if b == 1 else (b-1)*d
                assert p > 0 and 0 < eta <= d and d*d*n <= c*c
                assert (m-1)*(k-b) < b*n <= m*(k-b)
                assert b*p <= m*(k-b) and e+(k-b)*d <= 1
                welfare = 1 + b*p*eta + m*e
                optimum_welfare = 1 + b*p*d + m*e
                scaled2 = (optimum_welfare / welfare)**2 / n
                tol = Q(1, 10000)
                assert (target*(1-tol))**2 <= scaled2 <= (target*(1+tol))**2
                checked += 1
    return checked


if __name__ == "__main__":
    print("Scalar ratio checks:", scalar_checks())
    print("Exact four-agent market checks:", market_checks())
    print("Construction rounding checks:", rounding_checks())
