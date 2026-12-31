"""Finite tests in C3 * C2. All walk masses use z=1/4, scaled to integers."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import product
from math import comb

letters = (1, 2, 3)  # a, a^-1, b for a^3=b^2=1
unit = ()
D = 4


def check(ok, *info):
    if not ok:
        print("FAILED", *info)
        raise SystemExit(1)


def multiply(x, word):
    stack = list(x)
    for y in word:
        if not stack or (stack[-1] == 3) != (y == 3):
            stack.append(y)
        elif y == 3:
            stack.pop()
        else:
            c = (stack.pop() + y) % 3
            if c:
                stack.append(c)
    return tuple(stack)


def reverse(word):
    return tuple(3 if a == 3 else 3-a for a in reversed(word))


def path(word, start=unit):
    v = [start]
    for a in word:
        v.append(multiply(v[-1], (a,)))
    return tuple(v)


def walks(n):
    for k in range(n+1):
        for p in product(letters, repeat=k):
            v = path(p)
            if len(set(v)) == len(v):
                yield p, v


def erase(v):
    # Process vertices in chronological order, cutting the stack at a repeat.
    keep = []
    for i, x in enumerate(v):
        for h, old in enumerate(keep):
            if v[old] == x:
                del keep[h:]
                break
        keep.append(i)
    return keep


def vector_check():
    # Integer test of the two one-sided visit bounds. Use f before
    # normalization, so the common denominator is ||f||_2^2.
    n = 4
    family = dict(walks(n))
    f = {x: 2 + sum((j+1)*a for j, a in enumerate(x)) % 7
         for x in {v[-1] for v in family.values()}}
    norm2 = sum(t*t for t in f.values())
    weights = {p: D**(n-len(p)) for p in family}
    g = Counter()
    for p, v in family.items():
        g[v[-1]] += weights[p]

    def scalar(x):
        return sum(t*f.get(multiply(y, x), 0) for y,t in f.items())

    # G f as a sum of right translations. Its support is contained
    # in the products y x^{-1} with y in supp(f), x in supp(g).
    gf = Counter()
    for x, m in g.items():
        for y, t in f.items():
            gf[multiply(y, reverse(x))] += m*t
    gf2 = sum(t*t for t in gf.values())
    visits = [Counter(), Counter()]
    for p, vertices in family.items():
        x = vertices[-1]
        check(scalar(x) == scalar(reverse(x)) <= norm2, "reversal", p)
        mass = weights[p]*scalar(x)
        for counter, trace in zip(visits, (vertices, path(reverse(p)))):
            for y in trace:
                counter[y] += mass
    for counter in visits:
        for x, mass in counter.items():
            unrestricted = sum(t*gf[multiply(y, x)] for y,t in f.items())
            check(mass <= g[x]*unrestricted, "prefix split", x)
            check(unrestricted**2 <= norm2*gf2, "vector bound", x)
    check(visits[0] == visits[1] and gf2 > 0, "visit reversal")
    print(f"Vector-weighted visits: {len(family)} inputs, {len(g)} endpoints passed")


def experiment(n, r, weighted=False):
    L = 4*r
    family = dict(walks(n))
    weight = {w:D**(n-len(w)) for w in family}
    mass = sum(weight.values())
    g = Counter()
    for w, v in family.items():
        g[v[-1]] += weight[w]
    H = sum(x*x for x in g.values())
    radius = L if weighted else r
    scale = D**n
    left = {w:path(reverse(w)) for w in family}
    connectors = defaultdict(list)
    marks = Counter()
    available = Counter()
    refinement = Counter()
    for raw in product(letters, repeat=L):
        v = path(raw)
        iv = reverse(v[-1])
        ids = erase(v)
        simple = tuple(v[i] for i in ids)
        word = tuple(raw[i] for i in ids[:-1])
        check(path(word) == simple and len(set(simple)) == len(simple), "erasure", raw)
        for u in range(radius+1):
            for h in range(max(u+1, L-radius), L+1):
                factor = g[v[u]] * g[multiply(iv, v[h])] if weighted else 1
                available[multiply(reverse(v[u]), v[h])] += factor
        for i, u in enumerate(ids):
            if u > radius:
                break
            for j, h in enumerate(ids):
                if h >= L-radius and h > u:
                    seg = word[i:j]
                    check(seg and multiply(v[u], seg) == v[h], "mark", raw, u, h)
                    deleted = g[v[u]] * g[multiply(iv, v[h])]
                    marks[seg] += deleted if weighted else 1
                    refinement[seg] += deleted
        connectors[word].append((v, ids))
    endpoint = Counter()
    if weighted:
        returns = [sum(multiply(unit, w) == unit for w in product(letters, repeat=k))
                   for k in range(L+1)]
    for seq, count in marks.items():
        endpoint[multiply(unit, seq)] += count
        if weighted:
            d = len(seq)
            # Enumerate possible positions of surviving letters. At the
            # other positions the gaps must each multiply to the identity.
            gap_bound = 0
            for u in range(L-d+1):
                for h in range(u+d, L+1):
                    m = h-u
                    gap_bound += 3**(L-m)*comb(m, d)*returns[m-d]
            check(count <= H*gap_bound, "surviving letters", seq)
        else:
            check(refinement[seq] <= H*count, "deleted pieces", seq)
    check(endpoint <= available, "connector domination")

    @lru_cache(maxsize=None)
    def score(w):
        # Scale by 3**L and, in the weighted case, by scale**2 as well.
        return sum(D**k * marks[w[i:i+k]] for i in range(len(w))
                   for k in range(1, min(L, len(w)-i)+1))

    # Compare coefficients after marking one interval against the unrestricted
    # product of two independently truncated outer walks with a connector.
    marked, free = Counter(), Counter()
    for w, v in family.items():
        marked[v[-1]] += weight[w]*score(w)*D**n
        for x, m in endpoint.items():
            mid = multiply(v[-1], x)
            for y, k in g.items():
                free[multiply(mid, y)] += weight[w]*m*k
    check(marked <= free, "scored product")

    costs, bounds = [0]*3, [0]*3
    incoming = Counter()
    trials = survivors = double_cut = 0
    penalty = 2*L*(r+1)**2 * D**L * 3**L
    if weighted:
        penalty = 2*L*sum(D**d * max((m for seq,m in marks.items() if len(seq)==d),
                                      default=0) for d in range(1,L+1))
    # All raw walks with the same erasure have the same endpoints,
    # contact indices on the simple path, and output for each input pair.
    # One bit per raw walk keeps the time restrictions exact, even when
    # different erasures of loops put different raw labels on one vertex.
    for word, group in connectors.items():
        simple = path(word)
        iv = reverse(simple[-1])
        size = len(group)
        all_bits = (1 << size)-1
        late, early = defaultdict(int), defaultdict(int)
        bad_left, bad_right = [0]*len(simple), [0]*len(simple)
        bounds[0] += size*mass**2 * sum(k*g[multiply(iv, x)] for x,k in g.items())
        for index, (v, ids) in enumerate(group):
            bit = 1 << index
            for x in v[radius+1:]:
                late[x] |= bit
            for x in v[:L-radius]:
                early[x] |= bit
            for i, t in enumerate(ids):
                if t > radius:
                    bad_left[i] |= bit
                if t < L-radius:
                    bad_right[i] |= bit
            bounds[1] += mass**2 * sum(g[x] for x in v[r+1:])
            bounds[2] += mass**2 * sum(g[multiply(iv, x)] for x in v[:L-r])

        def excluded(vertices, masks):
            result = 0
            for x in vertices:
                result |= masks.get(x, 0)
            return result

        placed = []
        for s in family:
            V = path(s, simple[-1])
            placed.append((s, V, excluded(V, early)))
        for p, U in left.items():
            uset = set(U)
            touch = excluded(U, late)
            i = max(k for k, x in enumerate(simple) if x in uset)
            for s, V, other in placed:
                trials += size
                val = weight[p]*weight[s]
                costs[1] += touch.bit_count()*val
                costs[2] += other.bit_count()*val
                if not uset.isdisjoint(V):
                    costs[0] += size*val
                    continue
                kept = all_bits & ~(touch | other)
                if not kept:
                    continue
                multiplicity = kept.bit_count()
                survivors += multiplicity
                # Choose contacts from opposite ends of the retained list.
                j = next(k for k in range(i+1, len(simple)) if simple[k] in V)
                check(i < j and not kept & (bad_left[i] | bad_right[j]), "contact order")
                a, b = U.index(simple[i]), V.index(simple[j])
                check(reverse(p[len(p)-a:]) == reverse(p)[:a] and
                      multiply(unit, reverse(p[len(p)-a:])) == simple[i] and
                      multiply(unit, s[:b]) == multiply(iv, simple[j]), "deletions")
                double_cut += multiplicity * (a > 0 and b > 0)
                offset = len(p)-a
                w = p[:offset] + word[i:j] + s[b:]
                trace = path(w, U[-1])
                check(len(set(trace)) == len(trace) and trace[-1] == V[-1], "join", p, s, word)
                check(score(w) <= score(p)+score(s)+penalty, "score bound", w)
                incoming[w, offset, j-i] += multiplicity*val
    check(trials == len(family)**2 * 3**L and double_cut > 0, "domain", trials, double_cut)
    # Each input mass, including g, carries a scale D**n. Pair costs
    # carry two scales. The three comparison sums carry four, three,
    # and three respectively. Raw walks are summed on both sides.
    scaled = [costs[0]*scale**2, costs[1]*scale, costs[2]*scale]
    check(all(c <= b for c,b in zip(scaled,bounds)), "exclusions", scaled, bounds)
    for (w, i, d), value in incoming.items():
        check(value*D**(len(w)-d) <= refinement[w[i:i+d]], "preimages", w, i, d)
    expected = {(5,1,False): (47864,1842,42812), (3,2,False): (424542,12582,46776),
                (5,1,True): (161924,3570,49621), (3,2,True): (1668956,127468,47653)}
    if (n,r,weighted) in expected:
        check((survivors,double_cut,len(incoming)) == expected[n,r,weighted], "trial counts")
    print(f"{weighted=} n<={n} r={r} words={len(family)} connectors={3**L} trials={trials}"
          f" survivors={survivors} both_trimmed={double_cut} marked_outputs={len(incoming)}")
    print("connector, scored product, exclusions, output, score and mark mass bounds OK")


if __name__ == "__main__":
    vector_check()
    experiment(5, 1)
    experiment(3, 2)
    experiment(5, 1, weighted=True)
    experiment(3, 2, weighted=True)
    print("ALL CHECKS PASSED")
