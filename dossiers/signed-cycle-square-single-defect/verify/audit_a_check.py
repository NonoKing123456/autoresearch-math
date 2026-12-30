"""Independent audit of PROOF_NOTE.md, using integer signed-permutation sums.

Run with python verify/audit_a_check.py. No third-party modules or project imports.
"""

from fractions import Fraction
from itertools import permutations, product
from math import floor, prod
from random import Random


if not __debug__:
    raise RuntimeError("Run with assertions enabled")


def graph_rows(word, twist, diagonal, scale=1):
    """Integer rows for a path (twist=0) or a closed signed square."""
    n = len(word)
    rows = [{i: value} for i, value in enumerate(diagonal)]
    for i, t in enumerate(word):
        for step, edge in ((1, 1), (2, t)):
            j = i + step
            if j >= n:
                edge *= twist
                j %= n
            if edge:
                rows[i][j] = rows[j][i] = -scale * edge
    return rows


def signed_permutation_sum(rows):
    """Leibniz formula, merging partial permutations with equal used columns."""
    n = len(rows)
    last = [-1] * n
    for i, row in enumerate(rows):
        for j, value in row.items():
            if value:
                last[j] = i
    if -1 in last:
        return 0
    due = [0] * n
    for j, i in enumerate(last):
        due[i] |= 1 << j

    partial = {0: 1}
    for i, row in enumerate(rows):
        updated = {}
        for used, weight in partial.items():
            for j, value in row.items():
                bit = 1 << j
                if used & bit or not value:
                    continue
                new = used | bit
                if due[i] & ~new:
                    continue
                # Appending j adds one inversion for each earlier column > j.
                term = value * weight
                if (used >> (j + 1)).bit_count() % 2:
                    term = -term
                updated[new] = updated.get(new, 0) + term
        partial = updated
    return partial.get((1 << n) - 1, 0)


def small_det(matrix):
    n = len(matrix)
    total = 0
    for perm in permutations(range(n)):
        inversions = sum(perm[i] > perm[j] for i in range(n) for j in range(i+1, n))
        total += (-1)**inversions * prod(matrix[i][j] for i, j in enumerate(perm))
    return total


def transferred_det(word, twist, diagonal):
    # Propagate each basis state separately to check the stated residual,
    # site order, closing condition, signed prefactor and path minor.
    rows = [[0] * 4 for _ in range(4)]
    for col in range(4):
        a, b, u, v = (int(j == col) for j in range(4))
        for t, x in zip(word, diagonal):
            a, b, u, v = b + u, t*u, v, t*(x*u - a - v)
        for j, entry in enumerate((a, b, u, v)):
            rows[j][col] = entry
    if twist:
        for i in range(4):
            rows[i][i] -= twist
    else:
        rows = [row[2:] for row in rows[2:]]
    return prod(-t for t in word) * small_det(rows)


def audit_transfer_boundaries():
    rng = Random(621894)
    checked = singular = 0
    for n in range(5, 10):
        for word in product((-1, 1), repeat=n):
            # Include zero and nonconstant diagonals, not only spectral shifts.
            diagonal = [rng.randrange(-2, 4) for _ in word]
            for twist in (0, 1, -1):
                direct = signed_permutation_sum(graph_rows(word, twist, diagonal))
                assert transferred_det(word, twist, diagonal) == direct
                singular += direct == 0
                checked += 1
    assert singular > 0
    print(f"Transfer and path boundary identities: {checked} cases, {singular} singular")


def word_for_gaps(gaps, phase=1):
    n = sum(gaps)
    equalities = set()
    i = 0
    for gap in gaps:
        equalities.add(i)
        i += gap
    word = []
    for i in range(n):
        word.append(phase)
        if i not in equalities:
            phase = -phase
    assert phase == word[0]
    assert equalities == {i for i in range(n) if word[i] == word[(i+1) % n]}
    return word


POLY = (4, -4, -63, 64, 304, -320, -436, 544, -112, -128, 16)
SCALE = 10**60
LOW = 2811648859943276596063468205494573571467449920870701067399176


def root_bracket():
    a, b = Fraction(LOW, SCALE), Fraction(LOW+1, SCALE)
    def value(x):
        return sum(c*x**i for i, c in enumerate(reversed(POLY)))
    derivative_lower = sum(i*c*(a if c > 0 else b)**(i-1)
                           for i, c in enumerate(reversed(POLY)) if i)
    assert value(a) < 0 < value(b) and derivative_lower > 13000
    return a, b


def graph_det_at(word, twist, x):
    rows = graph_rows(word, twist, [x.numerator]*len(word), x.denominator)
    # This is det(xI-A) multiplied by the positive denominator to power n.
    return signed_permutation_sum(rows)


def audit_screen():
    # By Sylvester, for each sign only the new complete determinant needs
    # testing once the prefix has passed. Test it by the Leibniz expansion.
    # Keep one representative under negation until checking cyclic closures.
    cut = Fraction(56233, 20000)
    representatives = {()}
    for k in range(1, 57):
        survivors = set()
        for prefix in representatives:
            for letter in ((1,) if k == 1 else (-1, 1)):
                word = prefix + (letter,)
                if all(graph_det_at(tuple(s*t for t in word) + (1, 1), 0, cut) > 0
                       for s in (1, -1)):
                    survivors.add(word)
        representatives = survivors
        if k not in (46, 54, 56):
            continue
        words = survivors | {tuple(-t for t in w) for w in survivors}
        assert len(words) == {46: 342, 54: 378, 56: 406}[k]
        n = {46: 50, 54: 58, 56: 66}[k]
        # Walk the suffix-overlap graph and require the n-th shift to
        # return exactly to the starting word, including its orientation.
        following = {w: tuple(w[1:]+(t,) for t in (-1, 1) if w[1:]+(t,) in words)
                     for w in words}
        cycles = set()
        for start in words:
            walks = [(start, start)]
            for _ in range(n-k):
                walks = [(v, body + (v[-1],)) for end, body in walks for v in following[end]]
            for end, body in walks:
                for t in start:
                    v = end[1:] + (t,)
                    if v not in following[end]:
                        break
                    end = v
                else:
                    assert end == start
                    cycles.add(body)
        model = tuple(word_for_gaps([6] + [4]*((n-6)//4)))
        orbit = {tuple(sign*t for t in model[i:]+model[:i])
                 for i in range(n) for sign in (-1, 1)}
        assert cycles == orbit
        print(f"Independent permutation screen: {len(words)} paths, {len(cycles)} cycles at n={n}")
    centers = {w[10:46] for w in words}
    assert len(centers) == 74
    for w in centers:
        indices = [i for i in range(35) if w[i] == w[i+1]]
        gaps = [b-a for a, b in zip(indices, indices[1:])]
        assert indices[0] <= 5 and indices[-1] >= 29
        assert set(gaps) <= {4, 6} and gaps.count(6) <= 1


def audit_one_gap():
    lower, upper = root_bracket()
    for m in (6, 7, 8, 15, 32, 70):
        s = m-1
        word = word_for_gaps([6] + [4]*(2*m-1))
        n = len(word)
        assert all(word[(7-i) % n] == -word[i] for i in range(n))

        # Widen the claimed convergence window outwards using beta > 2.85.
        # Round the lower test cut down to avoid a growing rational denominator.
        distance = Fraction(43, 335) / Fraction(285, 100)**s
        cut = Fraction(floor(SCALE*(lower-distance)), SCALE)
        assert graph_det_at(word, 1, cut) < 0
        assert graph_det_at(word, 1, lower) > 0
        assert graph_det_at(word, -1, upper) < 0
    print("Both twist signs and the exponential convergence window passed through n=562")


def audit_two_gaps():
    _, upper = root_bracket()
    # Read the path directly out of a cycle of five defects. The closest
    # pair crosses index zero. Check the starting offset and block phases.
    ordinary = [1, 1, -1, 1]
    long_block = ordinary + [-1, 1]
    def neg(w):
        return [-v for v in w]
    background = ordinary + neg(ordinary)
    first = long_block + neg(ordinary)
    tested = 0
    for count in (6, 7, 8, 9, 14, 15, 30, 31, 54, 55):
        counts = [count, count+1, count+2, count+1, count+2]
        if sum(counts) % 2 == 0:
            counts[-1] += 1
        gaps = [g for k in counts for g in [6] + [4]*k]
        original = word_for_gaps(gaps, phase=-1)
        n = len(original)
        assert n % 8 == 2
        rotation = 5 + 2*count
        word = original[rotation:] + original[:rotation]
        s = (count-1)//2
        padding = count//2
        start = (-rotation-8*padding) % n
        second = first if count % 2 else ordinary + neg(long_block)
        expected = background*padding + first + background*s + second + background*padding
        path = [-word[(start+i) % n] for i in range(len(expected))]
        assert len(path) <= n-2 and path == expected
        assert graph_det_at(path, 0, upper) < 0
        tested += 1
    print(f"Direct negative path determinants for {tested} separations, including 6 and 7")


if __name__ == "__main__":
    audit_screen()
    audit_transfer_boundaries()
    audit_one_gap()
    audit_two_gaps()
