"""Independent exact check of finite killed ARW. No input files."""
from fractions import Fraction as Q
from itertools import product
from functools import cache
from math import prod

def require(ok, detail):
    if not ok:
        print("FAIL:", detail)
        raise SystemExit(1)

def subsets(bits):
    m = bits
    while True:
        yield m
        if not m:
            break
        m = (m - 1) & bits

def determinant(a):
    if not a:
        return Q(1)
    return sum(((-1)**j * x * determinant([r[:j]+r[j+1:] for r in a[1:]])
                for j,x in enumerate(a[0]) if x), Q(0))

def run(vertices, rate):
    n = len(vertices)
    full = (1 << n) - 1
    p = Q(rate, rate + 1)
    t = Q(1, rate)
    indices = range(n)
    targets = [[vertices.index((i+di,j+dj)) if (i+di,j+dj) in vertices else -1
                for di,dj in ((0,1),(1,0),(0,-1),(-1,0))] for i,j in vertices]
    def occupied(state):
        m = 0
        for i in indices:
            if state[i]:
                m |= 1 << i
        return m
    def add(d,k,v):
        if v:
            d[k] = d.get(k,Q(0)) + v
    def combine(d,e,c):
        for k,v in e.items():
            add(d,k,c*v)

    @cache
    def minor(mask, alpha, beta):
        # principal minor of alpha*I - beta*P, no matrix inversion
        ix = [i for i in indices if mask >> i & 1]
        return determinant([[alpha*(i==j) - beta*Q(targets[i].count(j),4)
                             for j in ix] for i in ix])

    @cache
    def r(mask,x):
        return (1-minor(mask,Q(1),p)/minor(mask^(1<<x),Q(1),p))/p

    # +k = k active, -1 = sleeping or reserved.  Sleep is omitted on crowded sites.
    def deliver(state,j):
        new = list(state)
        if j != -1:
            new[j] = abs(new[j])+1
        return tuple(new)
    def transitions(state,f):
        i = next((j for j in reversed(indices) if state[j]>0),None)
        if i is None:
            return {}
        mass = state[i]
        nxt = list(state)
        out = {}
        jump = Q(1)
        if mass==1:
            nxt[i] = -1
            rest = Q(1) if f >> i & 1 else p
            add(out,tuple(nxt),rest)
            jump -= rest
        if jump:
            nxt[i] = mass-1
            for j in targets[i]:
                add(out,deliver(nxt,j),jump/4)
        return out

    # Include preexisting sleepers off the marked active set. Enumerate these
    # as distinct inputs, even when their occupied masks coincide.
    inputs = [s for s in product(range(-1,n+1),repeat=n) if sum(map(abs,s))<=n]

    @cache
    def solve(f):
        # Solve the sparse absorbing equations by eliminating states. Each operation
        # is a substitution in the linear equations for the entire terminal law.
        roots = inputs.copy()
        for mask in range(1<<n):
            stable = tuple(-((mask>>i)&1) for i in indices)
            roots.extend(deliver(stable,j) for j in indices)
        pending = list(roots)
        graph = {}
        solution = {}
        while pending:
            s = pending.pop()
            if s in graph or s in solution:
                continue
            moves = transitions(s,f)
            if not moves:
                solution[s] = {occupied(s):Q(1)}
            else:
                require(sum(moves.values(),Q(0))==1,"transition mass")
                graph[s] = moves
                pending.extend(moves)
        # Maintain reverse edges as variables are removed. Eliminate least incoming
        # times outgoing degree first to limit fill-in.
        back = {s:set() for s in graph}
        for s,row in graph.items():
            for u in row:
                if u in back:
                    back[u].add(s)
        tape = []
        while graph:
            s = min(graph,key=lambda u: (len(back[u])*len(graph[u]),u))
            row = graph.pop(s)
            parents = back.pop(s)
            parents.discard(s)
            denom = 1-row.pop(s,Q(0))
            require(denom>0,"nonabsorbing class")
            row = {u:c/denom for u,c in row.items()}
            for u in row:
                if u in back:
                    back[u].discard(s)
                    back[u].update(parents)
            for a in parents:
                combine(graph[a],row,graph[a].pop(s))
            tape.append((s,row))
        for s,row in reversed(tape):
            val = {}
            for u,c in row.items():
                combine(val,solution[u],c)
            require(sum(val.values(),Q(0))==1 and all(e>0 for e in val.values()),
                    "terminal law")
            solution[s] = val
        return solution

    @cache
    def trial(fx,x,w,jmode):
        # A permanently reserved x records whether any return happened. The
        # off-site law needs no choices tied to a preselected first-return path.
        state = tuple(-((w>>i)&1) for i in indices)
        if jmode:
            return solve(fx)[deliver(state,x)]
        rem = list(state)
        rem[x] = 0
        out = {}
        for j in targets[x]:
            a = deliver(rem,j)
            # dispatched exterior step can leave only a stable state
            if not any(v>0 for v in a):
                add(out,occupied(a),Q(1,4))
            else:
                combine(out,solve(fx)[a],Q(1,4))
        return out

    def apply(fx,x,law,jmode=False):
        out = {}
        for w,c in law.items():
            combine(out,trial(fx,x,w,jmode),c)
        return out

    full_start = (1,)*n
    field = {f:solve(f)[full_start] for f in subsets(full)}
    countD = countC = countE = countJ = countA = 0
    referenceD = referenceE = sleeperD = 0
    for f in subsets(full):
        pi = field[f]
        normalizer = sum((t**a.bit_count()/minor(full^a,Q(1),Q(1))
                          for a in subsets(full^f)), Q(0))*minor(full,Q(1),Q(1))
        require(normalizer*pi[full]==1,("full mass",f))
        countA += 1
        for x in indices:
            u = 1 << x
            if f & u:
                continue
            fx = f|u
            nu = field[fx]
            b = t*(1-r(full,x))
            alpha = {a:v for a,v in pi.items() if a&u}
            mixed = apply(fx,x,alpha,True)
            require(apply(fx,x,nu,True)==nu,"J invariance")
            for w in subsets(full^fx):
                w |= fx
                vacancy = pi.get(w^u,Q(0))
                require(mixed.get(w,Q(0))+vacancy==nu.get(w,Q(0)),"J identity")
                countJ += 1
                require(vacancy <= min(b*pi.get(w,Q(0)),b/(1+b)*nu.get(w,Q(0))),
                        ("both configuration odds",f,x,w))
                countE += 1
                referenceE += int(f==0)
            for state in inputs:
                active = sum(1<<i for i in indices if state[i]>0)
                if active&fx != fx:
                    continue
                base = solve(fx)[state]
                returning = apply(fx,x,base)
                prob = sum((v for a,v in solve(f)[state].items() if not a&u),Q(0))
                for aa in subsets(active^u):
                    A = aa | u
                    rr = r(A,x)
                    for a,v in base.items():
                        require(returning.get(a,Q(0))>=rr*v,("C",f,state,x,A,a))
                    countC += 1
                    bb = t*(1-rr)
                    require(prob <= bb/(1+bb),("D",f,state,x,A))
                    countD += 1
                    referenceD += int(f==0 and -1 not in state)
                    sleeperD += int(-1 in state)
    odds = [t*(1-r(full,x)) for x in indices]
    if n==4:
        require(referenceD==384 and referenceE==32,"reference counts")
        require(set(odds)=={Q(31,68) if rate==2 else Q(379,4340)},"reference odds")
    # For the asymmetric graph find a rational tilt forcing different local choices.
    k = next((j for j in range(1,10001)
              if 1+min(odds) < (1+Q(j,10000))**2 < 1+max(odds)),None) if n==3 else 200
    require(k is not None,"mixed branch search")
    root = Q(k,10000)
    C = (1+root)**2
    a = root**2/t
    pref = minor(full,1+a,Q(1))/minor(full,Q(1),Q(1))/C**n
    v = [min(b,C*b/(1+b)) for b in odds]
    for vacancies in subsets(full):
        rhs = pref*prod((v[i] for i in indices if vacancies>>i&1),start=Q(1))
        require(field[0].get(full^vacancies,Q(0))<=rhs,"coefficient bound")
    print(f"sites={n} lambda={rate} A={countA} C={countC} D={countD} E={countE} "
          f"J={countJ} D0={referenceD} E0={referenceE} odds0={odds[0]} "
          f"with_sleepers={sleeperD} mixed={n==3} root={root}")

if __name__ == "__main__":
    for domain in ([(0,0)],[(0,0),(1,0)],[(0,0),(1,0),(0,1),(1,1)],[(0,0),(1,0),(0,1)]):
        for rate in (2,10):
            run(domain,rate)
    print("ALL CHECKS PASSED")

