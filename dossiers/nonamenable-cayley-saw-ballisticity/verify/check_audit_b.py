"""Exact finite checks of Sections 6 and 8. Uses only Python's standard library."""
from collections import Counter
from functools import lru_cache
from itertools import product


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def quotient(cutoff=6):
    # F(a,b) x Z with two lifts of a and one of b. Delete the Z coordinate.
    lifts = {1: (0, 1), -1: (0, -1), 2: (0,), -2: (0,)}
    steps = [(a, i) for a, shifts in lifts.items() for i in shifts] + [(0, 1), (0, -1)]
    measured, total = [0]*(cutoff+1), [0]*(cutoff+1)

    def visit(path, moving_trace):
        n = len(path)-1
        total[n] += 1
        measured[n] += len(set(moving_trace)) == len(moving_trace)
        if n == cutoff:
            return
        x, y = path[-1]
        for a, i in steps:
            u = x
            if a:
                u = x[:-1] if x and x[-1] == -a else x+(a,)
            v = (u, y+i)
            if v not in path:
                visit(path+(v,), moving_trace+(u,) if a else moving_trace)

    visit((((), 0),), ((),))
    # Independently compute [z^n] sum_k h_k z^k ((1+z)/(1-z))^(k+1).
    predicted = [0]*(cutoff+1)
    runs = [1]+[2]*cutoff
    ending = {}
    for k in range(cutoff+1):
        hk = sum(ending.values()) if k else 1
        for j in range(cutoff-k+1):
            predicted[k+j] += hk*runs[j]
        ending = {a: len(lifts[a])*(hk-ending.get(-a, 0)) for a in lifts}
        runs = [runs[j]+2*sum(runs[:j]) for j in range(cutoff+1)]
    require(predicted == measured and measured[-1] < total[-1], (predicted, measured, total))
    print("Infinite stationary subgroup, lift coefficients:", measured)


# C3 * C2 in reduced lists. The letters are a, a^{-1}, and b=b^{-1}.
letters = (1, -1, 2)


def bar(p):
    return tuple(2 if a == 2 else -a for a in reversed(p))


@lru_cache(None)
def mul(x, p):
    for a in p:
        if not x or (x[-1] == 2) != (a == 2):
            x += (a,)
        elif a == 2 or x[-1] == -a:
            x = x[:-1]
        else:
            x = x[:-1]+(-a,)
    return x


def trace(p, x=()):
    vertices = [x]
    for a in p:
        vertices.append(mul(vertices[-1], (a,)))
    return tuple(vertices)


def joins(m, length):
    # Step weight 1/3. Use integer weights scaled by 3^m, and for
    # matrix coefficients also by F = ||f||_2^2 before normalization.
    words = {}
    g = Counter()
    for k in range(m+1):
        for p in product(letters, repeat=k):
            v = trace(p)
            if len(set(v)) == k+1:
                words[p] = v
                g[v[-1]] += 3**(m-k)
    f = {x: 2+sum((i+1)*a for i, a in enumerate(x)) % 7 for x in g}
    F = sum(a*a for a in f.values())
    gf = Counter()
    for x, weight in g.items():
        for y, a in f.items():
            gf[mul(y, bar(x))] += weight*a
    gf2 = sum(a*a for a in gf.values())

    # Test the visit and inverse bounds even on a non-reversal-invariant subset.
    mass = {}
    left, right = Counter(), Counter()
    for p, path in words.items():
        if p[:1] == (-1,) and len(p) >= 2:
            continue
        def coefficient(word):
            return sum(a*f.get(mul(x, word), 0) for x, a in f.items())
        cp = coefficient(p)
        require(0 < cp == coefficient(bar(p)) <= F, p)
        mass[p] = 3**(m-len(p))*cp
        for x in path:
            right[x] += mass[p]
        for x in trace(bar(p)):
            left[x] += mass[p]
    for x in g:
        suffix = sum(a*gf[mul(y, x)] for y, a in f.items())
        require(max(left[x], right[x]) <= g[x]*suffix, ("visit", x))
        require(suffix**2 <= F*gf2, ("Cauchy", x))

    nu, incoming, marks = Counter(), Counter(), Counter()
    lost = survived = trimmed = repeated = 0
    cut_types = set()
    for raw in product(letters, repeat=length):
        W = trace(raw)
        last = {x: i for i, x in enumerate(W)}
        labels = [last[()]]
        while labels[-1] < length:
            labels.append(last[W[labels[-1]+1]])
        inv = bar(W[-1])
        for h, u in enumerate(labels):
            for k in range(h+1, len(labels)):
                v = labels[k]
                gamma = tuple(raw[t] for t in labels[h:k])
                require(mul(W[u], gamma) == W[v], ("retention", raw))
                nu[gamma] += g[W[u]]*g[mul(inv, W[v])]

        discarded = 0
        decoded = set()
        for p, r in product(mass, repeat=2):
            U, V = trace(bar(p)), trace(r, W[-1])
            weight = mass[p]*mass[r]
            if not set(U).isdisjoint(V):
                discarded += weight
                continue
            h = max(i for i, u in enumerate(labels) if W[u] in U)
            k = next(i for i in range(h+1, len(labels)) if W[labels[i]] in V)
            u, v = labels[h], labels[k]
            i, j = U.index(W[u]), V.index(W[v])
            offset = len(p)-i
            d, e = bar(p[offset:]), r[:j]
            gamma = tuple(raw[t] for t in labels[h:k])
            w = p[:offset]+gamma+r[j:]
            mark = (w, offset, len(gamma))
            require(len(set(trace(w))) == len(w)+1, ("invalid output", mark))
            require(mul((), d) == W[u] and mul((), e) == mul(inv, W[v]), ("deletions", mark))
            require((w[:offset]+bar(d), e+w[offset+len(gamma):]) == (p, r), ("inverse", mark))
            key = (mark, u, v, d, e)
            require(key not in decoded, ("duplicate", key))
            decoded.add(key)
            incoming[mark] += weight
            marks[mark] += 1
            survived += 1
            trimmed += i > 0 and j > 0
            cut_types.add((i > 0, j > 0))
            repeated += sum(w[t:t+len(gamma)] == gamma for t in range(len(w))) > 1

        union = sum(left[x]*right[mul(inv, x)] for x in left)
        bound = F*gf2*sum(g[x]*g[mul(inv, x)] for x in g)
        require(discarded <= union <= bound, ("discard", raw))
        lost += discarded

    require(sum(incoming.values()) + lost == 3**length*sum(mass.values())**2, "mass balance")
    # Both sides sum over raw walks instead of averaging. nu has scale 3^(2m).
    for (w, offset, size), value in incoming.items():
        gamma = w[offset:offset+size]
        require(value*3**(len(w)-size) <= F**2*nu[gamma], ("mark mass", w, offset, size))
    if m >= 3:
        require(left != right and len(cut_types) == 4 and repeated > 0 and max(marks.values()) > 1,
                "insufficient coverage")
    print(f"{m=} L={length} trials={3**length*len(mass)**2} kept={survived} "
          f"both_trimmed={trimmed} repeated_interval={repeated} "
          f"marks={len(marks)} max_preimages={max(marks.values())}")


if __name__ == "__main__":
    quotient()
    joins(0, 2)
    joins(3, 5)
    print("All lift, matrix-coefficient and marked inverse checks passed.")
