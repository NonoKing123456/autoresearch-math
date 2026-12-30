"""Independent audit of the full row/edge certificate and the witness crossing.

Run with Python 3.11+ (standard library). Equal messages are grouped by their
integer multiplicity, so the degree in a test row can attain its stated bound.
"""

from dataclasses import dataclass
from decimal import Decimal as N, MAX_EMAX, MIN_EMIN, localcontext
from itertools import combinations_with_replacement
from random import Random


ONE = N(1)
TWO = N(2)
M = N(".999999")


@dataclass(frozen=True)
class Endpoint:
    r: N
    u: N
    allocation: N
    kind: str


def certificate_check():
    # A power of ten and its half are exactly representable even at this size.
    degree = ONE.scaleb(10**14)
    L = degree.ln()
    H = (L*L).to_integral_value(rounding="ROUND_CEILING")
    p = TWO - 4*TWO.ln() / (L - L.ln() + 40)
    q = p/2
    t = ONE / (degree*L).sqrt()
    eps = ONE / L.sqrt()
    c = 4 - 40/L
    tol = ONE.scaleb(-105)
    endpoints = set()
    rows = 0

    def inspect(groups):
        # Each pair gives a message count and the total mass in that group.
        nonlocal rows
        assert sum(count for count, _ in groups) <= degree
        s = sum(mass for _, mass in groups)
        assert s < 1 and all(mass > 0 for _, mass in groups)
        groups = [(count, mass/count) for count, mass in groups]
        m = max((r for _, r in groups), default=N(0))
        active = N(".25") <= s <= N(".75") and m <= N(".01")
        budget = 1-t if active else ONE
        spent = N(0)
        for count, r in groups:
            bottom = ONE-s+r
            top = min(ONE, bottom+ONE/H)
            if m > N(".5") and r != m:
                top = min(top, 2*H*(1-m), 3*(1-m).sqrt())
            assert bottom <= top
            for u in (bottom, top):
                a = r*u
                if active:
                    kind = "active-small" if r <= 1/L else "active-large"
                    allocation = t*t + (c if r <= 1/L else TWO)*a
                elif r == m and m > M:
                    kind, allocation = "exceptional", m**q
                else:
                    kind, allocation = "ordinary", (1+eps)*a**q
                endpoints.add(Endpoint(r, u, allocation, kind))
            spent += count*allocation  # top gives the largest allocation
        assert spent <= budget + tol, (s, m, spent, budget)
        rows += 1

    inspect([])
    for s in map(N, (".249999999", ".25", ".5", ".75", ".750000001", ".9999999")):
        inspect([(degree, s)])
        for mass in (1/L, (1-tol)/L, (1+tol)/L, N(".01"), N(".010000001"),
                     t*t/L, t*t, t*t*L):
            inspect([(ONE, mass), (degree/2, s-mass)])
    for delta in map(N, ("1e-5", ".00000100000001", "1e-6", ".00000099999999",
                         "1e-12", "1e-35", "1e-80")):
        inspect([(ONE, 1-delta), (degree/2, delta*(1-N("1e-8")))])
    inspect([(N(50), N(".5"))])

    # The upper and lower bounds on u suffice independently at each vertex.
    # Maximize the allowed weight over both directed inequalities. Try this
    # value and the negative extremum t/2 for p=2, clipped to that interval.
    # For 0<=w<=1 the residual decreases in p, so p and 2 suffice.
    rng = Random(95421)
    points = sorted(endpoints, key=lambda a: (a.kind, a.r, a.u, a.allocation))
    by_kind = {kind: [a for a in points if a.kind == kind]
               for kind in sorted({a.kind for a in points})}
    assert len(by_kind) == 4
    pairs = 0
    for left, right in combinations_with_replacement(by_kind.values(), 2):
        sample = [(l, r) for l in (left[0], left[-1]) for r in (right[0], right[-1])]
        sample.extend((rng.choice(left), rng.choice(right)) for _ in range(100))
        for l, r in sample:
            w = min(l.r*r.u, r.r*l.u).sqrt()
            correction = t if all(a.kind.startswith("active") for a in (l, r)) else N(0)
            limit = (l.allocation*r.allocation).sqrt()
            interior = min(w, correction/2)
            residual = max(w**p-correction*w, correction*interior-interior**2, N(0))
            assert residual <= limit*(1+tol), (l, r, residual/limit)
            pairs += 1
    print(f"{rows} compressed row budgets and {pairs} edge pairs passed (all 10 type pairs)")


def witness_crossing():
    # Solve the exact two-type eigenvalue equation directly as a function of p.
    # The constant term in the denominator at the crossing tests both log terms.
    B = 4*TWO.ln()
    limiting_shift = 2*TWO.ln() - 8/B
    for digits in (24, 96, 360, 640):
        with localcontext() as ctx:
            for fraction in (N(0), N(".75")):
                ctx.prec = digits + 45
                degree = ONE.scaleb(digits) + fraction
                L = degree.ln()
                k = N(int(degree/L))
                d = N(2*int((degree-k)/2))
                assert k <= degree/L < k+1 and k+d <= degree < k+d+2
                ratio = k/d
                a = (1-1/L)/(2*(k*(1+ratio)).sqrt())
                b = ratio*a
                assert 2*(k*a*a+d*b*b).sqrt()+2*a < 1
                ctx.prec = 70
                def eigenvalue(exponent):
                    return 1 + d*b**exponent - k*a**exponent
                lo = 2-B/(L-L.ln()-10)
                hi = 2-B/(L-L.ln()+40)
                assert eigenvalue(lo) < 0 < eigenvalue(hi)
                for _ in range(54):
                    mid = (lo+hi)/2
                    if eigenvalue(mid) < 0:
                        lo = mid
                    else:
                        hi = mid
                shift = B/(2-(lo+hi)/2) - (L-L.ln())
                assert abs(shift-limiting_shift) < 10*L.ln()/L
    print("Witness crossing bracketed for eight rounded integer and fractional degree bounds")


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 120
        context.Emax = MAX_EMAX
        context.Emin = MIN_EMIN
        certificate_check()
        witness_crossing()
