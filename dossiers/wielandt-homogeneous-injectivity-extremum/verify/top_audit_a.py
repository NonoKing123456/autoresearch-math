"""Exact cold audit, runnable with python -S verify/top_audit_a.py (stdlib only).

Matrices are flattened in row-major order. Full layers are computed from the
letters. The universal-third-letter check uses determinants of linear pencils,
with degree-bounded interpolation over Q, so its conclusions hold over C.
"""

from fractions import Fraction
from itertools import combinations, product
from math import gcd, lcm


def check(condition, *message):
    if not condition:
        raise AssertionError(message)


def unit(n, i, j):
    return tuple(int(k == n*i + j) for k in range(n*n))


def eye(n):
    return tuple(int(i == j) for i in range(n) for j in range(n))


def add(a, b, scale=1):
    return tuple(x + scale*y for x, y in zip(a, b))


def transpose(a, n):
    return tuple(a[n*j+i] for i in range(n) for j in range(n))


def mul(a, b, n):
    cols = transpose(b, n)
    return tuple(sum(x*y for x, y in zip(a[i:i+n], cols[j:j+n]))
                 for i in range(0, n*n, n) for j in range(0, n*n, n))


def primitive(v):
    divisor = gcd(*v)
    return tuple(x//divisor for x in v) if divisor > 1 else v


def echelon(rows):
    pivots, indices = {}, []
    for index, v in enumerate(rows):
        for j in range(len(v)):
            a = v[j]
            if not a:
                continue
            if j not in pivots:
                pivots[j] = primitive(v)
                indices.append(index)
                break
            u = pivots[j]
            v = primitive(tuple(u[j]*x - a*y for x, y in zip(v, u)))
    return pivots, indices


def span(rows):
    rows = list(rows)
    return [rows[i] for i in echelon(rows)[1]]


def kernel(rows, width):
    pivots, _ = echelon(rows)
    result = []
    for free in range(width):
        if free in pivots:
            continue
        x = [Fraction(int(i == free)) for i in range(width)]
        for j, u in sorted(pivots.items(), reverse=True):
            x[j] = -sum((u[t]*x[t] for t in range(j+1, width)), Fraction(0))/u[j]
        scale = lcm(*(v.denominator for v in x))
        result.append(tuple(int(v*scale) for v in x))
    return result


def determinant(rows):
    a = [list(row) for row in rows]
    prev = sign = 1
    for j in range(len(a)-1):
        pivot = next((i for i in range(j, len(a)) if a[i][j]), None)
        if pivot is None:
            return 0
        if pivot != j:
            a[j], a[pivot] = a[pivot], a[j]
            sign = -sign
        for i in range(j+1, len(a)):
            for h in range(j+1, len(a)):
                a[i][h] = (a[j][j]*a[i][h] - a[i][j]*a[j][h])//prev
        prev = a[j][j]
    return sign*a[-1][-1]


def layers(n, letters, last):
    result = [[eye(n)]]
    for _ in range(last):
        result.append(span(mul(w, a, n) for w in result[-1] for a in letters))
        if len(result[-1]) == n*n:
            break
    return result


def pencil(n, kind):
    a = tuple(int(i == j+1) for i in range(n) for j in range(n))
    t = unit(n, 0, n-1)
    if kind == 'I':
        t = add(t, unit(n, 0, n-2))
    else:
        a = tuple(-1 if i % n == n-1 else x for i, x in enumerate(a))
    return [a, t]


def check_hyperplane(layer, n):
    y, = kernel(layer, n*n)
    check(len(span([y[i:i+n] for i in range(0, n*n, n)])) == 1, 'annihilator', n)
    return y


def check_profiles(n, kind):
    letters = pencil(n, kind)
    p = n-1
    N = n*p
    base = layers(n, letters, N+1)
    dims = list(map(len, base))
    check(len(base) == N+2 and dims[-2:] == [n*n-1, n*n], 'endpoint', n, kind, dims)
    check_hyperplane(base[-2], n)
    if n >= 3:
        gaps = {a*p+b*n for a in range(N//p+1) for b in range(N//n+1)}
        for k in range(1, N+1):
            if kind == 'I':
                expected = int(k < n) + sum(k-1-i-j in gaps
                                            for i, j in product(range(n), repeat=2))
            else:
                expected = 1 + sum(min(n+1, k-a*n) for a in range((k-1)//n+1))
            check(dims[k] == expected, 'profile', n, kind, k, dims[k], expected)
        extended = layers(n, letters + [unit(n, 1, 0)], N)
        check(list(map(len, extended[1:])) == dims[2:], 'profile shift', n, kind)
        check_hyperplane(extended[-2], n)
    return base


def check_all_third_letters(n, kind, base):
    # If (P+<X>)^k is proper, a nonzero functional in (P^k)^perp
    # annihilates every a X b with len(a)+len(b)=k-1.
    k = n*(n-1)-1
    p = base[1]
    units = [unit(n, i, j) for i, j in product(range(n), repeat=2)]
    independent = echelon(p + units)[1]
    coordinates = [q-2 for q in independent[2:]]
    width = len(coordinates)
    y0, y1 = [transpose(y, n) for y in kernel(base[k], n*n)]

    def constraints(y):
        rows = []
        for j in range(k):
            for a in base[j]:
                ya = mul(y, a, n)
                for b in base[k-1-j]:
                    coeffs = transpose(mul(b, ya, n), n)
                    rows.append(tuple(coeffs[i] for i in coordinates))
        return rows

    d0, d1 = constraints(y0), constraints(y1)
    chosen = echelon(add(a, b, 2) for a, b in zip(d0, d1))[1]
    check(len(chosen) == width, 'generic extension rank', n, kind)

    def minor(t):
        return determinant([add(d0[i], d1[i], t) for i in chosen])

    # Agreement at width+1 points is an identity for this polynomial.
    value, value_at_two = minor(1), minor(2)
    exponents = [e for e in range(width+1) if value and value_at_two == value*2**e]
    check(len(exponents) == 1, 'cannot certify a monomial minor', n, kind)
    exponent = exponents[0]
    check(all(minor(t) == value*t**exponent for t in range(width+1)),
          'extension minor is not the expected monomial', n, kind)
    check(exponent > 0, 'missing finite exceptional point', n, kind)
    survivors = []
    for d in (d0, d1):  # z=0 and the omitted projective point at infinity
        v, = kernel(d, width)
        x = [0]*(n*n)
        for i, coeff in zip(coordinates, v):
            x[i] = coeff
        extended = p + [tuple(x)]
        profile = layers(n, extended, k+1)
        check(len(profile) == k+2 and len(profile[k+1]) == n*n, 'extension index', n, kind)
        check_hyperplane(profile[k], n)
        survivors.append(extended)

    a, t = p
    near = unit(n, 1, 0)
    if kind == 'I':
        c = add(a, t)
        far = add(unit(n, n-1, n-3), unit(n, n-1, n-2))
    else:
        c = a
        far = tuple(int(j == n-1)-int(j == n-2) for i, j in product(range(n), repeat=2))
    check(mul(c, far, n) == mul(t, c, n), 'inverse conjugate', n, kind)
    check(len(span([t, near, far, a])) == 4, 'coincident extensions', n, kind)
    matches = [[len(span(ext + [target])) == 3 for target in (near, far)] for ext in survivors]
    check(sorted(matches) == [[False, True], [True, False]], 'extension incidence', n, kind)
    print(f'n={n} type {kind}: minor = {value}*z^{exponent}; exactly two strict index-{k+1} extensions')


def check_examples():
    # Theorem 2's two three-dimensional orbits require n >= 3. In size
    # two, distinct t > 1 below give distinct eigenvalue ratios (up to
    # inversion) on the annihilator line. Every such space fills at two.
    for t in (2, 3, 4):
        diag = (-t, 0, 0, 1)
        small = layers(2, [unit(2, 0, 1), unit(2, 1, 0), diag], 2)
        check(list(map(len, small)) == [1, 3, 4], 'size-two hyperplane', t)
        check(len(span(kernel(small[1], 4) + [(1, 0, 0, t)])) == 1,
              'size-two annihilator', t)

    n = 3
    a = add(unit(n, 0, 2), unit(n, 1, 0))
    b = add(add(unit(n, 0, 1), unit(n, 0, 2)), unit(n, 2, 1))
    v = layers(n, [a, b], 6)
    check(all(w[8] == 0 for w in v[4]) and all(w[8] == w[2] for w in v[5]),
          'rank-two example obstruction')
    check(all(add(m[6:9], m[0:3], -1) == (0, 0, -1) for m in (a, b)), 'obstruction row')
    words = 'AABAAB AABABA ABAABA ABABAA ABABAB BAABAA BAABAB BABABA BBABAA'
    rows = []
    for word in words.split():
        w = eye(n)
        for ch in word:
            w = mul(w, {'A': a, 'B': b}[ch], n)
        rows.append(w)
    check(determinant(rows) == -1, 'nine-word determinant')

    n = 6
    j, t = pencil(n, 'I')
    q = add(mul(t, j, n), mul(j, t, n), -1)
    # (I+sT)J(I-sT)=J+sQ for all s, and the point at infinity is nilpotent.
    check(not any(mul(t, t, n)) and not any(mul(mul(t, j, n), t, n))
          and not any(mul(q, q, n)), 'nilpotent-pencil identities')
    base = layers(n, [j, q], 22)
    dims = list(map(len, base))
    check(dims[10:13] == [18, 18, 20] and dims.index(36) == 22, 'nilpotent plateau', dims)
    expected = ('010001 011001 011101 111111 221112 232111 223211 322321 '
                '432232 443223 344322 434432 543443 554344 555434 555543 '
                '655554 665555 666555 666655 666665 666666').split()
    for k, row_counts in enumerate(expected, 1):
        pivots, _ = echelon(tuple(reversed(w)) for w in base[k])
        counts = [sum((35-j)//6 == i for j in pivots) for i in range(6)]
        check(counts == list(map(int, row_counts)), 'plateau pivot counts', k, counts)


def check_yu(n):
    a = add(add(unit(n, 1, 0), unit(n, 0, n-1)), unit(n, 1, n-1))
    for j in range(2, n-1):
        a = add(a, unit(n, j+1, j))
    b = unit(n, 2, 1)
    columns = [tuple(int(i == 2) for i in range(n))]
    for _ in range(n-1):
        columns.append(tuple(sum(x*y for x, y in zip(a[i:i+n], columns[-1]))
                             for i in range(0, n*n, n)))
    g = tuple(x for row in zip(*columns) for x in row)
    normal_a, normal_b = pencil(n, 'I')
    check(determinant(columns) and mul(a, g, n) == mul(g, normal_a, n)
          and mul(b, g, n) == mul(g, normal_b, n), 'Yu conjugacy', n)


def check_partial_maps():
    # A repeated set of exact-length products certifies that a deficient
    # orbit never fills, with no cutoff taken from the theorem.
    maps = list(product(range(-1, 3), repeat=3))
    number = {a: i for i, a in enumerate(maps)}
    entries = [tuple(int(a[j] == i) for i, j in product(range(3), repeat=2)) for a in maps]
    table = [[number[tuple(-1 if j < 0 else a[j] for j in b)] for b in maps] for a in maps]
    ranks = {}
    for size, predicted in ((2, 7), (3, 6)):
        counts = {}
        tested = 0
        for letters in combinations(range(len(maps)), size):
            if len(span(entries[s] for s in letters)) != size:
                continue
            tested += 1
            layer = frozenset(letters)
            visited = set()
            k = 1
            while layer not in visited:
                if len(layer) >= 9:
                    if layer not in ranks:
                        ranks[layer] = len(span(entries[w] for w in layer))
                    if ranks[layer] == 9:
                        counts[k] = counts.get(k, 0)+1
                        break
                visited.add(layer)
                layer = frozenset(table[s][w] for s in letters for w in layer)
                k += 1
        check(max(counts) == predicted, 'partial-map exponent', size, counts)
        print(f'n=3, {tested} independent unordered sets of {size} partial maps: {sorted(counts.items())}')


def main():
    for n in range(2, 7):
        for kind in ('I', 'II'):
            base = check_profiles(n, kind)
            if n >= 3:
                check_all_third_letters(n, kind, base)
        if n >= 3:
            check_yu(n)
            a, t = pencil(n, 'I')
            extra = unit(n, 0, n-1) if n == 3 else unit(n, 2, 1)
            N = n*(n-1)
            four = layers(n, [a, t, unit(n, 1, 0), extra], N-1)
            check(len(four) == N and len(four[1]) == 4 and len(four[-1]) == n*n,
                  'four-dimensional witness', n)
    check_examples()
    check_partial_maps()
    print('ALL CHECKS PASSED (standard library, exact arithmetic)')


if __name__ == '__main__':
    main()
