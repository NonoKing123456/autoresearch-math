"""Independent finite analogues. No project imports, no simulation.
Sum over labelled bond configurations by open edge count. The monomials
p**k * (1-p)**(m-k) are independent, so coefficient tests cover all p.
Green test uses independently marked sites with probability 1/2.
"""
from collections import Counter
from itertools import product
from fractions import Fraction


def require_equal(observed, expected, context):
    if observed != expected:
        print("FAIL", context, observed, expected)
        raise SystemExit(1)


def run(n, steps):
    vertices = range(n)
    directions = tuple(sorted(set(a % n for b in steps for a in (b, -b))))
    bonds = [(i, j) for i in vertices for j in vertices if i < j and (j-i) % n in directions]
    m = len(bonds)
    incidences = [[(j, 1 << k) for k, edge in enumerate(bonds) if i in edge
                   for j in edge if j != i] for i in vertices]

    def reached(i, bits):
        seen = {i}
        stack = [i]
        while stack:
            for j, flag in incidences[stack.pop()]:
                if bits & flag and j not in seen:
                    seen.add(j)
                    stack.append(j)
        return frozenset(seen)

    conn, pivot, green, green_piv = Counter(), Counter(), Counter(), Counter()
    direct, median, exits = Counter(), Counter(), Counter()
    arrays, anchored = Counter(), Counter()
    for bits in range(1 << m):
        k = bits.bit_count()
        comp = [None] * n
        for i in vertices:
            if comp[i] is None:
                group = reached(i, bits)
                for v in group:
                    comp[v] = group
        A = comp[0]
        a = len(A)
        for z in A:
            conn[k, z] += 1
        direct[k] += a*a
        green[k] += (1 << n) - (1 << (n-a))
        # Split all ordered connection pairs by a newly crossed oriented edge.
        # Test each displacement separately, before normalizing by chi.
        for e in directions:
            B = comp[e]
            if B == A:
                continue
            b = len(B)
            for u, v in product(A, B):
                pivot[k, (v-u) % n] += 1
            anchored[k, e, "mixed"] += n*a*a*b*b
            for f in directions:
                anchored[k, e, f] += n*a*b*sum((((z+f) % n in B) for z in A), Fraction(0))
        counts = Counter()
        for u in vertices:
            for e in directions:
                C, D = comp[u], comp[(u+e) % n]
                if C != D:
                    counts[C, D, e] += 1
                    if C == A:
                        green_piv[k] += (1 << (n-a)) - (1 << (n-a-len(D)))
        for (C, D, e), r in counts.items():
            w = len(C)*len(D)
            arrays[k, e, "mixed"] += w*w*r
            for f in directions:
                arrays[k, e, f] += w*r*counts[C, D, f]
        # The root block is the intersection of its reachable sets under every
        # single open-edge failure. No bridge tree or triple median is computed.
        block = A
        for j in range(m):
            if bits & (1 << j):
                block = block.intersection(reached(0, bits ^ (1 << j)))
        # Count with prescribed exits still closed: multiply by the odds
        # p/(1-p) for each reopened exit, i.e. shift the coefficient index.
        def choices(anchors):
            option = Counter()
            for u in anchors:
                option[None] += 1
                for e in directions:
                    D = comp[(u+e) % n]
                    if D != A:
                        option[D] += len(D)
            return option
        first, rest = choices([0]), choices(block)
        for (i, u), (j, v), (l, w) in product(first.items(), rest.items(), rest.items()):
            selected = [d for d in (i, j, l) if d is not None]
            r = len(selected)
            if len(set(selected)) == r:
                median[k+r] += u*v*w
                exits[r] += u*v*w
    require_equal(direct, median, "three-mark expansion")
    require_equal(arrays, anchored, "ordered contact identities")
    for k in range(m+1):
        for z in vertices:
            require_equal((k+1)*conn[k+1, z]-(m-k)*conn[k, z], pivot[k, z],
                          ("pivotal", k, z))
        require_equal((k+1)*green[k+1]-(m-k)*green[k], green_piv[k], ("green", k))
    if n == 5 and not all(exits[j] > 0 for j in range(4)):
        print("FAIL missing exit count", exits)
        raise SystemExit(1)
    print(f"n={n} steps={steps} configurations={1<<m} coefficients={m+1} "
          f"exit orders={sorted(exits)} pivotal/green/triple/contacts OK")
    return 1 << m


# Standalone check of (l-3)*d/3 - (2-delta)*(l-alpha) > 7/30.
# This unused exponent margin is independent of the local mean derivative.
# d=7+x; clear by 30*d*(20*d+1)>0. Evaluate the coefficients
# of the cubic in x by finite differences with exact rational operations.
def exponent_margin(l, d):
    delta = Fraction(1, 10*d)
    alpha = d/(2+delta)
    return 30*d*(20*d+1)*(Fraction((l-3)*d, 3)-(2-delta)*(l-alpha)-Fraction(7, 30))


def certify_margin():
    for l in (1, 2, 3):
        a, b, c, d = (exponent_margin(l, n) for n in range(7, 11))
        c3 = (d-3*c+3*b-a)/6
        c2 = (c-2*b+a)/2-3*c3
        c1 = b-a-c2-c3
        coefficients = [a, c1, c2, c3]
        if min(coefficients) <= 0:
            print("FAIL margin", l, coefficients)
            raise SystemExit(1)
        print(f"Exponent margin above 7/30, l={l}, coefficients ascending: " + ",".join(map(str, coefficients)))


if __name__ == "__main__":
    total = sum((run(n, steps) for n, steps in [(6, (1,)), (5, (1, 2)), (7, (1, 2))]), Fraction(0))
    print("configurations covered:", total)
    certify_margin()
    print("ALL CHECKS PASSED")
