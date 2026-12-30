"""Exact checks for PROOF_NOTE.md. Run with python verify/check_main.py."""
from itertools import product

G = ((1, 0, 5, 0), (1, 0, 5, 0), (1, 0, 8, 0), (1, 0, 2, 0))
SWAP = (0, 1, 3, 2)


def check_faces():
    # At a vacancy, extra[i] describes the third neighbor in the other
    # face on edge (i,i+1). On (i-1,i) its two possible mate edges swap.
    # At an occupied vertex the extra bit indicates an external mate.
    maxima = {}
    count = 0
    for a in product(range(2), repeat=6):
        deg = [a[i-1] + a[(i+1) % 6] for i in range(6)]
        if any(a[i] and deg[i] > 1 for i in range(6)):
            continue
        options = [range(4) if not a[i] else range(2-deg[i]) for i in range(6)]
        for extra in product(*options):
            labels = [0 if not a[i] else 1 + deg[i] + 2*extra[i] for i in range(6)]
            score = 0
            for i in range(6):
                if a[i]:
                    continue
                for d in (-1, 1):
                    j = (i+d) % 6
                    inside = labels[(i-d) % 6]
                    outside = extra[i] if d == 1 else SWAP[extra[i]]
                    if labels[j] == 3:
                        score += G[inside][outside]
                    if labels[j] == 2:
                        score -= G[outside][inside]
            r = sum(a)
            assert score <= 108-32*r, (a, extra, score)
            maxima[r] = max(score, maxima.get(r, -100))
            count += 1
    print(count, "decorated faces, maxima by occupancy", sorted(maxima.items()))


def bits(w):
    return [int(a) & 1 for a in w], [int(a) >> 1 for a in w]


def weight(w):
    x, y = bits(w)
    return sum(x) + sum(y)


def tests(bits_to_test, counts):
    result = ''.join(str(c) if bit else '-' for bit, c in zip(bits_to_test, counts))
    assert set(result) <= set('-01'), result
    return result


def initial(w):
    x, y = bits(w)
    assert x[0] == y[0]
    return tests(x[:5], [y[i]+(y[i-1] if i else x[1])+x[5-i] for i in range(5)])


def interior(w):
    x, y = bits(w)
    return (tests(x[5:], [y[i]+y[i-1]+y[i-5] for i in range(5, len(w))]),
            tests(y[:-5], [x[i]+x[i+1]+x[i+5] for i in range(len(w)-5)]))


def final(w):
    x, y = bits(w[-5:])
    x += y[::-1]
    return tests(y, [x[i]+x[i+1]+x[i+5] for i in range(5)])


P, B, C, J = '301132', '322132', '01322132', '3212222'
D, E, T, Q = '11322132', '20301132', '2212222', '1111211132'
U, V, W = '01132', '22132', '12222'
L = {i: '2'*i+'0' for i in range(2, 6)}
H = {i: '2'*i+'0111132' for i in range(3, 6)}
BASE = {11: (P, ''), 15: (B, '02'), 17: (B, L[2]), 19: (B, L[3]),
        21: (B, L[4]), 23: (B, L[5]), 25: (B, T), 27: (B, E),
        29: (C, T), 31: (B, H[3]), 33: (B, H[4]), 35: (B, H[5]),
        37: (C, H[4]), 39: (C, H[5]), 41: (P, D+T), 45: (B, T+Q)}


def check_blocks():
    for w in (P, B, C, J):
        print(w, weight(w)-(int(w[0]) & 1), initial(w), *interior(w), w[-5:])
    for s, blocks in [(U, [D]), (V, [E, '02', *L.values(), T, *H.values()]), (W, [Q])]:
        for block in blocks:
            print(s, block, weight(block), *interior(s+block), (s+block)[-5:])
    assert (U+D).endswith(V) and (V+E).endswith(U) and (V+T).endswith(W)
    assert len(D+E) == 16 and weight(D+E) == 18
    assert {n % 32 for n in BASE} == set(range(1, 32, 2))
    for n, (prefix, tail) in BASE.items():
        w = prefix+tail
        assert 2*len(w)-1 == n and weight(w)-(int(w[0]) & 1) == 9*n//16
        assert prefix.endswith(U if prefix == P else V)
        initial(w)
        interior(w)
        final(w)
    for s in sorted({(p+t)[-5:] for p, t in BASE.values()} | {J[-5:]}):
        print(s, final(s))


def construct(n):
    if n == 13:
        return J
    b = next(b for b in BASE if (n-b) % 32 == 0)
    k = (n-b)//32
    assert k >= 0
    prefix, tail = BASE[b]
    return prefix + (D+E if prefix == P else E+D)*k + tail


def check_direct(n):
    x, y = bits(construct(n))
    assert len(x)*2-1 == n and x[0] == y[0]
    selected = {i for i, a in enumerate(x) if a} | {-i % n for i, a in enumerate(y) if a}
    assert len(selected) == 9*n//16, n
    for a in selected:
        assert sum((s-a) % n in selected for s in (0, 1, 5)) <= 1, (n, a)


if __name__ == '__main__':
    check_faces()
    check_blocks()
    for modulus in range(11, 2002, 2):
        check_direct(modulus)
    print("All checks passed, including every odd modulus from 11 through 2001.")
