"""Run with python verify/check_main.py. Uses only Python's standard library."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from math import comb

# Polynomials stored in ascending powers.
def add(*polys):
    c = [0] * max(map(len, polys))
    for p in polys:
        for i, a in enumerate(p):
            c[i] += a
    return c


def mul(*polys):
    res = [1]
    for p in polys:
        c = [0] * (len(res) + len(p) - 1)
        for i, a in enumerate(res):
            for j, b in enumerate(p):
                c[i + j] += a * b
        res = c
    return res


def power(p, k):
    return mul(*([p] * k))


def value(p, z):
    out = 0
    for a in reversed(p):
        out = out*z + a
    return out


# A, B and Q are in t, not x.
A = [1, 0, 0, 0, 5, 0, 2]
B = [0, 0, 0, 0, 4, 0, 4]
Q = [1, 0, 0, 0, 6, 0, 16, 0, 9]
D = add(power(A, 2), power(B, 2))


def algebra():
    g = [2, -40, 47, -392, -432, -1224, -3326, -4856, -4026, -1808, -329]
    diff = add(power(D, 2), mul([-1], power(Q, 3)))
    assert diff[::2] == [0, 0] + g and not any(diff[1::2])
    lo, hi = [value(g, F(i, 10**11)**2) for i in (22736773172, 22736773173)]
    assert 1 < lo * 10**11 < 2 and -2 < hi * 10**10 < -1

    # Expand the quadratic logarithm bound in y.
    z = [a * F(1, 9)**i for i, a in enumerate(Q[::2])]
    z[0] -= 1
    lower = [a * F(81, 8) for a in add(z, mul([F(-1, 2)], z, z))[2:]]
    assert lower == [F(3, 4), F(2, 9), -F(1, 72), -F(4, 243),
                     -F(91, 26244), -F(2, 6561), -F(1, 104976)]
    assert sum(lower) == F(98477, 104976) > F(14, 15)

    u = F(1, 18)
    rows = [(0, 0, F(1, 12), 0, F(13, 108), F(13, 108)),
            (1, 0, F(19, 36), 0, F(247, 324), F(247, 324)),
            (2, 0, F(1, 4), F(32, 135), F(17, 36), F(383, 540)),
            (2, 1, F(1, 2), F(9, 20), F(17, 36), F(83, 90)),
            (2, 2, F(1, 2), F(169, 270), F(2, 9), F(229, 270))]
    for x, cap in [(F(0), F(3, 4)), (F(1, 9), F(14, 15))]:
        den = 1 - 4*x
        for d, s, start, ordinary, weak, total in rows:
            h = [2*u, 1+u, int(s < 2)][d]
            r = F(3-d, 4)*(h + (d+(2-d)*u)*(1+2*u)*2*x/den)
            t = F(s, 4) + (8, 6, 2)[s]*x/6 + 4*x*x/den if d == 2 else 0
            assert t+r <= cap
            if x:
                assert (t, r, t+r) == (ordinary, weak, total)
            else:
                assert t+r == start
        for s, m in enumerate((12, 12, 9)):
            assert F(s, 4) + m*x/6 + 12*x*x/den <= cap
        for k in range(3):
            f = k*(x/6+2*x*x/8)+(8-2*k)*x*x*(1+2*x)/(8*den)
            assert f == (F(11+6*k, 405) if x else 0)
            assert F(3, 4) + 3*f <= cap
        bound = F(3, 4) + x + x*x/4 + 3*(3+2*x)*2*x*x/(8*den)
        assert bound == (F(1487, 1620) if x else F(3, 4))
        assert bound <= cap
    print("Crossover polynomial, bracket, logarithm and local bounds passed.")


def even_sets(edges):
    """Enumerate all even sets by eliminating vertex parity equations over F2."""
    basis, kernel = {}, []
    for i, (a, b) in enumerate(edges):
        col, mask = (1 << a) ^ (1 << b), 1 << i
        while col:
            top = col.bit_length()
            if top not in basis:
                basis[top] = col, mask
                break
            c, m = basis[top]
            col ^= c
            mask ^= m
        if not col:
            kernel.append(mask)
    mask = 0
    yield mask
    for i in range(1, 1 << len(kernel)):
        mask ^= kernel[(i & -i).bit_length()-1]
        yield mask


def polynomial(edges):
    count = Counter(mask.bit_count() for mask in even_sets(edges))
    return [count[i] for i in range(max(count)+1)]


def graph_checks():
    block = [(i, j) for i in range(3) for j in range(3, 6) if (i, j) != (0, 3)]
    cube = [(i, j+4) for i in range(4) for j in range(4) if i != j]
    assert polynomial(cube) == Q
    assert polynomial(block) == A
    assert polynomial(block + [(0, 3)]) == add(A, B)
    for k in range(2, 5):
        cycle = []
        for i in range(k):
            cycle.extend((a+6*i, b+6*i) for a, b in block)
            cycle.append((3+6*i, 6*((i+1) % k)))
        assert polynomial(cycle) == add(power(A, k), power(B, k))

    # Each tuple is (left endpoint, right endpoint, number of inserted blocks).
    examples = [[(0, 1, k) for k in ks] for ks in [(0, 1, 1), (0, 1, 2), (1, 1, 1)]]
    examples += [[(i, j, int(i == 2)) for i in range(3) for j in range(3, 6)],
                 [(a, b, int(i == 0)) for i, (a, b) in enumerate(cube)]]
    for data in examples:
        edges = [(a, b) for a, b, k in data]
        n = max(max(e) for e in edges)+1
        expanded = []
        for a, b, k in data:
            for _ in range(k):
                expanded.extend((i+n, j+n) for i, j in block)
                expanded.append((a, n+3))
                a, n = n, n+6
            expanded.append((a, b))
        assert len(set(expanded)) == len(expanded)
        assert set(Counter(i for e in expanded for i in e).values()) == {3}
        terms = []
        for mask in even_sets(edges):
            factors = [power(B if mask >> i & 1 else A, k)
                       for i, (_, _, k) in enumerate(data)]
            terms.append([0]*mask.bit_count() + mul(*factors))
        assert polynomial(expanded) == add(*terms)
    print("Cube, block, block rings and five mixed graphs passed.")


def local_checks():
    # List layer-two vertices by their nonempty parent sets, up to permutation.
    # Layer-three vertices with just one parent never occur in a six-cycle.
    # Other layer-three parent sets form a multiset with degree restrictions.
    stats = Counter()
    maxima = Counter()
    for d in (2, 3):
        possible = [p for i in range(1, d+1) for p in combinations(range(d), i)]
        for size in range(2*d+1):
            for parents in combinations_with_replacement(possible, size):
                if any(sum(a in p for p in parents) > 2 for a in range(d)):
                    continue
                deg = sorted(map(len, parents), reverse=True)
                if deg[:2] in ([3, 2], [3, 3]):
                    continue  # root lies in a block
                s = sum(comb(r, 2) for r in deg)
                key = (d, s, 'twin' if 3 in deg else 'no triple')
                limit = ((8, 6, 2) if d == 2 else (12, 12, 9, 6))[s]
                room = [3-len(p) for p in parents]
                choices = [c for m in (2, 3) for c in combinations(range(size), m)]
                # Count the walks v-a-p-w-q-b-v with no repeated vertices.
                inside = sum(len({a, w, b}) == 3 and w in parents[q]
                             for p, q in combinations(range(size), 2)
                             for a, w, b in product(parents[p], parents[p], parents[q]))
                gains = [sum(a != b for p, q in combinations(c, 2)
                             for a, b in product(parents[p], parents[q])) for c in choices]

                def visit(start, six):
                    stats[key] += 1
                    maxima[key] = max(maxima[key], six)
                    assert six <= limit, (parents, six)
                    for i in range(start, len(choices)):
                        c = choices[i]
                        if len(c) == 3 and deg == [2, 2, 2]:
                            continue  # would close a cube
                        if all(room[j] for j in c):
                            for j in c:
                                room[j] -= 1
                            visit(i, six+gains[i])
                            for j in c:
                                room[j] += 1
                visit(0, inside)
    print("Radius-three patterns checked:", sum(stats.values()))
    for key in sorted(stats):
        print(" ", key, "patterns", stats[key], "max six-cycles", maxima[key])


if __name__ == "__main__":
    algebra()
    graph_checks()
    local_checks()
