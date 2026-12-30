"""Cold audit. Explore one newly active frog at a time with exact probabilities."""

from fractions import Fraction as Q
from functools import cache


def audit_law(law, limit=7):
    # The finite identities require no small-T assumption. The entries are
    # (mass, exp(-T)), including highly mobile and nearly immobile frogs.
    @cache
    def stay(i, j):
        if min(i, j) == 0:
            return Q(0)
        return sum(mass * (1 - x**i) * (1 - x**j) / (1 + x**(i+j))
                   for mass, x in law)

    q, total = [Q(1)], [Q(1)]
    for k in range(1, limit + 1):
        q.append(q[-1] * (1 - sum(mass * x**k for mass, x in law)))
        total.append(total[-1] + q[-1])

    @cache
    def ranges(site, n):
        outcomes = []
        for left in range(site + 1):
            for right in range(site, n):
                i, j = site - left + 1, right - site + 1
                mass = stay(i, j) - stay(i-1, j) - stay(i, j-1) + stay(i-1, j-1)
                assert mass > 0
                outcomes.append((left, right, mass))
        assert sum(mass for _, _, mass in outcomes) == stay(site+1, n-site)
        return outcomes

    @cache
    def explore(left, right, processed, n, confined):
        # Return the subdistribution of final intervals inside 0..n-1.
        # Escapes are discarded. When confined, each frog's range law is
        # conditioned on staying in this box, even for sites never explored.
        interval = ((1 << (right-left+1)) - 1) << left
        pending = interval & ~processed
        if not pending:
            return {(left, right): Q(1)}
        bit = pending & -pending
        site = bit.bit_length() - 1
        normalizer = stay(site+1, n-site) if confined else Q(1)
        transitions = {}
        for lo, hi, mass in ranges(site, n):
            bounds = min(left, lo), max(right, hi)
            transitions[bounds] = transitions.get(bounds, 0) + mass
        result = {}
        for (lo, hi), mass in transitions.items():
            next_law = explore(lo, hi, processed | bit, n, confined)
            for final, probability in next_law.items():
                result[final] = result.get(final, 0) + mass / normalizer * probability
        return result

    checks = 0
    near_weight = [Q(0) for _ in range(limit+1)]
    for n in range(1, limit+1):
        prefix = [Q(1)]
        for i in range(1, n+1):
            prefix.append(prefix[-1] * stay(i, n+1-i))
        for left in range(n):
            for right in range(left, n):
                raw = explore(left, right, 0, n, False)
                confined = explore(left, right, 0, n, True)
                assert sum(confined.values()) == 1
                assert raw.keys() == confined.keys()
                for (lo, hi), probability in raw.items():
                    # Check P(C=J, box closed) in both conditioning orders.
                    a, b = lo, n-1-hi
                    exterior = prefix[a] * prefix[b]
                    assert prefix[n] * confined[lo, hi] == probability * exterior
                    assert exterior <= q[a] * q[b]
                    checks += 1
        for m in range(1, n+1):
            if n <= 2*m:
                near_weight[m] += sum(prefix[a] * prefix[n-m-a]
                                      for a in range(n-m+1)) / total[n]**2
    assert all(0 < weight <= 1 for weight in near_weight[1:])
    return checks


if __name__ == "__main__":
    laws = [
        [(Q(1), Q(1, 2))],
        [(Q(1, 100), Q(1, 100)), (Q(99, 100), Q(99, 100))],
        [(Q(99, 100), Q(1, 100)), (Q(1, 100), Q(99, 100))],
    ]
    count = sum(audit_law(law) for law in laws)
    print(f"Passed {count} exact joint-closure checks and all short-extension bounds.")
