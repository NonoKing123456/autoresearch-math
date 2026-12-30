"""Independent finite tests for the optimal-bias proof. Run with standard Python."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import product
from math import comb


ORIGIN = (0, 0, 0)
FORWARD = (1, 0, 0)
BACKWARD = (-1, 0, 0)
EMPTY = frozenset()


def directions(d):
    return tuple(tuple(s if i == axis else 0 for i in range(3))
                 for axis in range(d) for s in (1, -1))


def translate(edge, move):
    return tuple(tuple(a + b for a, b in zip(site, move)) for site in edge)


def queried(move):
    return tuple(sorted((ORIGIN, move)))


def success_probability(word, p, mu):
    """Backward expectation on the physical environment just before a query.

    Monomials are products of centered bond states. Across one shared
    exponential gap a monomial of degree m is multiplied by 1/(1+m*mu).
    """
    expansion = {EMPTY: p, frozenset([queried(word[-1])]): Q(1)}
    for move in reversed(word[:-1]):
        edge = queried(move)
        updated = defaultdict(Q)
        for bonds, coefficient in expansion.items():
            weight = coefficient / (1 + len(bonds) * mu)
            if not bonds:
                updated[EMPTY] += weight
                continue
            shifted = frozenset(translate(e, move) for e in bonds)
            # F + eta(edge) * (F shifted by move - F).
            updated[bonds] += weight
            for term, factor in ((shifted, weight), (bonds, -weight)):
                if edge in term:
                    # eta*(eta-p) = (1-p)*eta on {0,1}.
                    updated[term - {edge}] += p * (1-p) * factor
                    updated[term] += (1-p) * factor
                else:
                    updated[term] += p * factor
                    updated[term | {edge}] += factor
        expansion = {key: value for key, value in updated.items() if value}
    return expansion.get(EMPTY, Q(0))  # product equilibrium


def audit_loss(d, n, p, mu):
    """Exact unsigned failure checks and signed, direction-weighted losses."""
    q, k = 1-p, 2*d-2
    r = 1 / (1+mu)
    losses = [Q(0)] * (2*n+1)
    for word in product(directions(d), repeat=n):
        success = success_probability(word, p, mu)
        assert 0 <= 1-success <= 1-p**n, (word, success)
        loss = word[-1][0] * (1-success)
        power = sum(1-move[0] for move in word)
        losses[power] += loss
        admissible = BACKWARD not in word and all(
            a[0] or b[0] for a, b in zip(word, word[1:])
        )
        if admissible:
            length = 0
            for move in reversed(word):
                if move != FORWARD:
                    break
                length += 1
            single = q*p**(n-1)*sum(r**i for i in range(length))
            # For these words both the one-zero and multiple-zero losses
            # are nonnegative, giving an exact one-sided residual bound.
            assert 0 <= loss-single <= 1-p**n-n*q*p**(n-1), word
    assert losses == [-a for a in reversed(losses)]
    for x in (Q(1,10000), Q(1,9), Q(1,2), Q(1)):
        denom = 1+k*x+x*x
        value = sum(a*x**i for i, a in enumerate(losses)) / denom**n
        diff = sum(i*a*x**(i-1) for i, a in enumerate(losses) if i) / denom**n
        diff -= n*(k+2*x)/denom*value
        assert diff**2 <= (n*q)**2 * n*(k+4)/x
    for z in (-0.009, -0.003+0.006j, 0.02j, 0.1+0.02j, 0.5):
        s = abs(z)
        den, real_den = 1+k*z+z*z, 1+k*s+s*s
        loss = sum(float(a)*z**i for i, a in enumerate(losses)) / den**n
        single = float(q*p**(n-1))*sum(float(r**i)/den**(i+1) for i in range(n))
        bad = n*s*s/real_den + (n-1)*(k*s/real_den)**2
        bound = (real_den/abs(den))**n * (
            float(q*q)*comb(n, 2) + 2*n*float(q*p**(n-1))*bad
        )
        assert abs(loss-single) <= bound + 2e-14
    h = p*mu/(mu+q)
    rho = p*r
    h_at = [h+(p-h)*rho**i for i in range(n)]
    assert 1-losses[0] == h_at[-1]
    slope = -k-losses[1]+n*k*losses[0]
    expected = -h_at[-1]
    for i in range(n-1):
        beta = p+q*r*(h_at[i]-p)
        expected += rho**(n-i-2)*(beta-h_at[i+1])
    assert slope == k*expected
    return (2*d)**n


def step(record, keep, move, now):
    """Good-block step. Store insertion times even when querying old edges."""
    new = {edge: entry for edge, entry in record.items() if edge in keep}
    opened, _ = new.setdefault(queried(move), (True, now))
    if opened:
        shift = tuple(-x for x in move)
        new = {translate(edge, shift): entry for edge, entry in new.items()}
    return new, opened


def audit_block(horizon):
    """Branch on all directions and permissible shared deletion masks.

    Keep the insertion ages in the simulator, but compare only observed
    bond states at coalescence. Ages have no effect on future updates.
    """
    seen = set()
    full_moves = directions(2)
    leaves = 0
    def visit(left, right, now):
        nonlocal leaves
        key = (now, frozenset(left.items()), frozenset(right.items()))
        if key in seen:
            return
        seen.add(key)
        # A mask retaining an overdue entry in either run violates the premise.
        eligible = sorted(e for e in left.keys() | right.keys()
                          if all(now-table[e][1] < horizon for table in (left, right)
                                 if e in table))
        for flags in product((False, True), repeat=len(eligible)):
            keep = {e for e, flag in zip(eligible, flags) if flag}
            for move in full_moves:
                a, jump_a = step(left, keep, move, now)
                b, jump_b = step(right, keep, move, now)
                if now > horizon:
                    assert jump_a and jump_b, (now, move)
                if now == 2*horizon:
                    assert {e:v[0] for e,v in a.items()} == {e:v[0] for e,v in b.items()}
                    leaves += 1
                else:
                    visit(a, b, now+1)
    # Initial records include common bonds in conflicting states, old entries,
    # untouched bonds away from the origin, and unequal starting supports.
    front, side = queried(FORWARD), queried((0,1,0))
    distant = translate(front, (1,1,0))
    for closed, other in product((False, True), repeat=2):
        visit({front:(closed,0), distant:(True,-1)},
              {front:(other,0), side:(False,0)}, 1)
        visit({front:(closed,0), side:(other,-1)}, {}, 1)
    return leaves


if __name__ == "__main__":
    leaves = sum(audit_block(h) for h in (1, 2, 3))
    print(f"Good-block coupling passed at {leaves} terminal transitions.")
    total = 0
    # At p=4/5 the critical refresh rate is exactly 2/5.
    for p, mu in ((Q(4,5), Q(399,1000)), (Q(4,5), Q(2,5)),
                  (Q(4,5), Q(401,1000)), (Q(9999,10000), Q(1,100))):
        for d, horizon in ((2,4), (3,3)):
            for n in range(1, horizon+1):
                total += audit_loss(d, n, p, mu)
    print(f"Physical environment operator passed for {total} parameter/word cases.")
    print("Signed losses, reflection, endpoint slope, score bound, and complex remainder passed.")
