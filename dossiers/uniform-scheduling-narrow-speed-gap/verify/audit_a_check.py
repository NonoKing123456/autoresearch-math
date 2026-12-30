"""Exact-real audit. Run directly, with or without z3-solver.

The nonlinear checks derive a parameter envelope from the original interval.
The transition checks allow *every* real state in that envelope, including
unreachable states and every subset-deficit update satisfying the stated bounds.
Without Z3 we use the rational parameter certificate in check_main and
eliminate variables in the same transition checks by Fourier-Motzkin.
"""
try:
    from z3 import And, If, Implies, Not, Or, RealVal, Reals, SolverFor, sat, unsat
    HAS_Z3 = True
except ModuleNotFoundError as exc:
    if exc.name != "z3":
        raise
    HAS_Z3 = False
    if __package__:
        from ._linear import And, If, Implies, Not, Or, RealVal, Reals, satisfiable
        from .check_main import table
    else:
        from _linear import And, If, Implies, Not, Or, RealVal, Reals, satisfiable
        from check_main import table


def linear_solver(*assumptions):
    if not HAS_Z3:
        return And(*assumptions)
    solver = SolverFor("QF_LRA")
    solver.add(*assumptions)
    return solver


def prove(name, solver, premises, conclusion):
    if not HAS_Z3:
        if satisfiable(And(solver, premises, Not(conclusion))):
            raise AssertionError(f"{name}: feasible counterexample")
        return 1
    solver.push()
    solver.add(premises, Not(conclusion))
    result = solver.check()
    if result != unsat:
        detail = solver.model() if result == sat else solver.reason_unknown()
        raise AssertionError(f"{name}: {result}, {detail}")
    solver.pop()
    return 1


s, r, fast_cap = Reals("s r fast_cap")
t, A, B = r - 1, 1 + s - fast_cap, 1 + s - r
C, c = 1 - A, A - t
b, D = C - A, s - r + c
h, a = D - b, t - D
k, ell = b - h, h - a
W, e = (ell - k) / 2, (2*k - A + b) / 3
v, z = h / 2 - a, h / 4 - a


def parameter_envelope():
    bounds = [(t,363,364), (A,383,385), (C,615,617), (c,20,22),
              (b,230,233), (D,351,354), (h,121,122), (a,"9.5",12),
              (k,108,112), (ell,109,112), (W,0,1), (e,20,24), (v,48,51)]
    return And(s > RealVal("1.6934"), s < RealVal("1.69628"),
               e >= c, c >= z + 7*W/4, Or(e == c, c == z + 7*W/4),
               *[And(RealVal(lo) < 1000*q, 1000*q < hi) for q,lo,hi in bounds])


def check_parameters():
    left = 15*s*s - 13*s - 21
    cross = 179*s*s - 151*s - 258
    right = 36*s*s - 31*s - 51
    f_gap = r*(16*s+7) - 18*s - 16
    g_gap = r*69*(s+1) - 100*s - 84
    solver = SolverFor("QF_NRA")
    solver.add(s > 0, left > 0, right < 0, fast_cap == s*r,
               f_gap >= 0, g_gap >= 0, Or(f_gap == 0, g_gap == 0))
    # Guard against vacuity, especially at the irrational crossing itself.
    for segment in (cross < 0, cross == 0, cross > 0):
        if solver.check(segment) != sat:
            raise AssertionError(f"Missing parameter segment {segment}")
    obligations = [
        parameter_envelope(), 3*(e-c) == f_gap, 8*(c-z-7*W/4) == g_gap,
        (f_gap == 0) == (cross <= 0), (g_gap == 0) == (cross >= 0),
        Implies(f_gap == 0, W*(16*s+7) == left),
        Implies(g_gap == 0, W*69*(s+1) == -right),
        Implies(cross > 0, And(f_gap > 0, r*(3*s+10) > 8*s+7)),
        Implies(cross <= 0, r*(3*s+10) >= 8*s+7)]
    return sum(prove(f"parameters {i}", solver, True, q)
               for i,q in enumerate(obligations))


def check_upper():
    x,y,p,n,nn,u = Reals("x y p n nn u")
    X,Y = x+p,y+p
    deficit = And(0 <= nn, nn <= n, n <= c, n >= c-x-y, nn >= n-p,
                  Implies(p >= c, nn == n))
    solver = linear_solver(parameter_envelope(), deficit, x >= 0, y >= 0,
                           p > 0, p <= s, x+y+p <= 1+s)
    q = r-x
    def core(i, x, y, n):
        shape = [And(x >= W, x <= y+a+n, y <= b+x),
                 2*x >= y+A-b, And(x < W, y+n >= ell, y <= b+x),
                 And(x < W, y+n >= v+x/2, y <= k+2*x),
                 And(x < W, y <= e+2*x, Or(y == 0, y >= c+W-a))]
        return And(x >= 0, x < h, y >= 0, shape[i])

    def big_pair(x,y,u):
        return And(u > r+y-s, u < x-t)

    def high(y):
        return And(D <= y, y <= C)

    def near(x,y,n):
        return And(x <= t, y < D, y+n >= D)

    pending = []
    def check(label, given, goal):
        pending.append((label, given, goal))

    check("origin", True, core(4,RealVal(0),RealVal(0),c))
    check("slow finish", And(x>=A,x<=r), 1+s-x <= fast_cap)
    check("fast finish", And(y>=B,y<=fast_cap), 1+s-y <= r)
    check("large job separation", x<A, And(2*q > s, 2*q > 1))
    pair, residuals = big_pair(x,y,u), And(1-u>q,s-x-y+u>q)
    check("pair residuals", x<A, And(Implies(pair,residuals), Implies(residuals,pair)))
    check("cannot take large job offline slow", x<=t, q>=1)
    check("first large job fits", y<=C, Y<=fast_cap)
    check("second-stage overflow with remaining jobs bounded",
          And(x<A,y<B,Y>fast_cap,p<=q), And(X>=A,X<=r))
    check("case 1 large", And(x<A,high(y),X>r), And(Y>=B,Y<=fast_cap))
    check("case 2 fast", And(t<x,X<A,y<D),Y<=C)
    # Dropping the new job from a hypothetical violating subset, if present,
    # would give a violating subset in the old prefix.
    for new_sum in (u,u+p):
        check("pair persists absent",big_pair(x,Y,new_sum),big_pair(x,y,u))
    check("case 3 fast",And(near(x,y,n),X<A,Y<=C),Or(high(Y),near(x,Y,nn)))
    check("case 3 slow", And(near(x,y,n),X<A,Y>C),
          And(p>c, If(X<=t, near(X,y,nn),
                      And(X-t<c, r+y-s>=c-n))))
    check("case 4 fast",And(h<=x,x<=t,y<D,X<A), Y<=C)
    for i in range(5):
        source = core(i,x,y,n)
        check(f"row {i+1} size", source, And(x<t,y<=b+x,y<D))
        check(f"row {i+1} medium slow",And(source,h<=X,X<=t),y<D)
        after = core(0,x,Y,nn) if i==1 else Or(high(Y), near(x,Y,nn))
        check(f"row {i+1} medium fast",And(source,t<X,X<A),And(Y<=C,after))
        F = [core(j,x,Y,nn) for j in range(5)]
        S = [core(j,X,y,nn) for j in range(5)]
        slow_I = X<=y+a+nn
        slow_II = 2*X>=y+A-b
        dest = [If(Y<=b+x,F[0],S[0]), S[1],
                If(Y<=b+x,F[2],If(X<W,S[2],S[0])),
                If(X<W,If(Y<=k+2*x,F[3],S[3]),If(slow_I,S[0],F[2])),
                If(X<W,S[4],If(slow_I,S[0],If(slow_II,S[1],If(p<c,F[4],F[3]))))]
        check(f"row {i+1} small", And(source,X<h),dest[i])
    return sum(prove(label,solver,given,goal) for label,given,goal in pending)


def check_lower():
    x,y = Reals("x y")
    solver = linear_solver(parameter_envelope(), x>=0, y>=0)
    def T1(x,y): return And(y>=C,x+y<=1)
    def T2(x,y): return And(t<=x,x<=A,y<=s-r)
    def T3(x,y): return And(x==A,y<=D)
    def C1(x,y): return And(x<=h,b+x<=y,y<=D)
    def C2(x,y): return And(y+a<=x,x<=h,2*x<=y+A-b)
    def C3(x,y): return And(x<=W,k+2*x<=y,y<=ell)
    def C4(x,y): return And(x<=W,e+2*x<=y,y<=v+x/2)
    def special(x,y): return And(x==W,y==c-W)
    def fork(label,given,p,slow,fast):
        def valid(job):
            return And(job>0, slow(x+job,y), fast(x,y+job))
        if isinstance(p, tuple):
            # The adversary takes the maximum of the two job sizes.
            a,b = p
            goal = If(a>=b, valid(a), valid(b))
        else:
            goal = valid(p)
        return prove(label,solver,given,goal)
    count = 0
    for label, region, p, q, old_slow, added_slow in [
            ("T1", T1(x,y), s, 1-x-y, x+y, 1-x-y),
            ("T2", T2(x,y), 1, s-x-y, 0, 1),
            ("T3", T3(x,y), 1-c, s-x-y+c, c, 1-c)]:
        count += prove(label,solver,region,
                       And(p>0,q>=0,x+y+p+q==1+s,old_slow+added_slow==1,
                           *[Or(x+d>=r,y+p+q-d>=fast_cap) for d in (0,p,q,p+q)]))
    count += fork("claim 1",C1(x,y),A-x,T3,T1)
    count += fork("claim 2",C2(x,y),(t-x,b+x-y),T2,C1)
    count += fork("claim 3",C3(x,y),h-x,C2,C1)
    count += fork("claim 4",C4(x,y),(k+2*x-y,y+a-x),C2,C3)
    count += fork("f opening",And(x==0,y==0,e==c),c,C2,C4)
    count += fork("g special",And(e>c,special(x,y)),y+a-x,C2,C4)
    # y ranges over a real interval containing all possible run lengths times W.
    # On a first slow response the next job completes the entire prefix to c.
    small_run = And(e>c,x==W,y<e-c)
    filler = c-W-y
    count += prove("subset from full prefix",solver,small_run,x+y+filler==c)
    count += fork("g run interrupted",small_run,filler,C2,special)
    count += fork("g threshold",And(e>c,x==0,e-c<=y,y<e-c+W),c,C2,C4)
    return count


def independent_minimax_audit():
    """Solve finite promise games from job sequences alone, with exact arithmetic.

    The generator uses the proposed job sizes. The game solver never sees
    the generator's states, intended responses, or offline partitions.
    """
    from fractions import Fraction
    from functools import lru_cache
    from math import isqrt, lcm

    def bracket(a, b, d, digits):
        # Grid points straddling the positive root of a*s^2-b*s-d.
        scale = 10**digits
        low = (b*scale + isqrt((b*b + 4*a*d)*scale**2)) // (2*a)
        return Fraction(low, scale), Fraction(low+1, scale)

    def parameters(speed):
        target = max((18*speed+16)/(16*speed+7), (100*speed+84)/(69*(1+speed)))
        t = target-1
        A = 1-speed*t
        c = A-t
        b = 1-2*A
        h = speed-target+c-b
        a = t-b-h
        k = b-h
        W = (h-a-k)/2
        e = (2*k-A+b)/3
        return target, t, A, c, b, h, a, k, W, e

    def streams(speed):
        target, t, A, c, b, h, a, k, W, e = parameters(speed)
        zero = Fraction(0)

        def grow(stage, x, y, history):
            if stage == "full":
                tail = (speed, 1-x-y)
            elif stage == "unit":
                tail = (1, speed-x-y)
            elif stage == "subset":
                tail = (1-c, speed-x-y+c)
            else:
                if stage == "start" and y < e-c:
                    job, slow, fast = W, "fill", "start"
                elif stage == "start":
                    job, slow, fast = c, "two", "four"
                elif stage == "fill":
                    job, slow, fast = c-x-y, "two", "special"
                elif stage == "special":
                    job, slow, fast = y+a-x, "two", "four"
                elif stage == "four":
                    job, slow, fast = max(k+2*x-y, y+a-x), "two", "three"
                elif stage == "three":
                    job, slow, fast = h-x, "two", "one"
                elif stage == "two":
                    job, slow, fast = max(t-x, b+x-y), "unit", "one"
                elif stage == "one":
                    job, slow, fast = A-x, "subset", "full"
                else:
                    raise ValueError(stage)
                assert job > 0
                history = history + (job,)
                yield from grow(slow, x+job, y, history)
                yield from grow(fast, x, y+job, history)
                return
            assert tail[0] > 0 and tail[1] >= 0
            yield history + tuple(p for p in tail if p)

        return set(grow("start", zero, zero, ()))

    def solve(speed):
        target = parameters(speed)[0]
        sequences = streams(speed)
        unit = lcm(speed.denominator, target.denominator, (speed*target).denominator,
                   *(p.denominator for jobs in sequences for p in jobs))

        def ticks(q):
            n = q*unit
            assert n == int(n)
            return int(n)

        edges = [{}]
        totals = [0]
        for jobs in sequences:
            node = 0
            reachable = {0}
            for p in map(ticks, jobs):
                reachable |= {q+p for q in reachable if q+p <= unit}
                if p not in edges[node]:
                    edges[node][p] = len(edges)
                    totals.append(totals[node]+p)
                    edges.append({})
                node = edges[node][p]
            assert totals[node] == ticks(1+speed) and unit in reachable

        # For each possible next job there must exist a safe response.
        # All jobs have positive integer sizes on this common lattice.
        def can_schedule(strict):
            slow_cap = ticks(target)-int(strict)
            fast_cap = ticks(speed*target)-int(strict)

            @lru_cache(maxsize=None)
            def win(node, slow):
                if slow > slow_cap or totals[node]-slow > fast_cap:
                    return False
                return all(win(child, slow+p) or win(child, slow)
                           for p, child in edges[node].items())

            return win(0, 0)

        assert can_schedule(False), ("failed at the claimed ratio", speed)
        assert not can_schedule(True), ("a smaller ratio suffices on this family", speed)
        return len(sequences)

    _, inside_left = bracket(15, 13, 21, 14)
    cross_lo, cross_hi = bracket(179, 151, 258, 14)
    speeds = (inside_left, cross_lo, cross_hi, Fraction(339, 200), Fraction(212, 125))
    count = sum(solve(speed) for speed in speeds)

    # Check termination without expanding extremely long equal-job prefixes.
    previous = 0
    for digits in (6, 12, 24, 48):
        inside_right, _ = bracket(36, 31, 51, digits)
        _, _, _, c, _, _, _, _, W, e = parameters(inside_right)
        assert e > c and W > 0
        run = -((c-e)//W)
        assert (run-1)*W < e-c <= run*W and run > previous
        previous = run
    print(f"Independent minimax games passed at {len(speeds)} speeds on {count} distinct "
          "streams across the games. Four near-endpoint run lengths checked exactly.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run the audit with assertions enabled.")
    independent_minimax_audit()
    if HAS_Z3:
        print(f"parameters: {check_parameters()} exact implications passed (Z3)")
    else:
        print("Using standard-library rational certificates and Fourier-Motzkin elimination.")
        table()
        for segment in (e == c, e > c, And(e == c, c == z + 7*W/4)):
            if not satisfiable(And(parameter_envelope(), segment)):
                raise AssertionError("Missing parameter segment")
    for name, run in [("upper bound",check_upper), ("lower bound",check_lower)]:
        print(f"{name}: {run()} exact implications passed")
