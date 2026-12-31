"""Cold audit of conditional counting steps in PROOF_NOTE.md (stdlib only).

Enumerations are exact except in the separately labeled Fourier test.
The tests do not use a manuscript verifier or assert asymptotic bounds at
small N.
"""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from math import ceil, comb, cos, floor, fsum, log2, pi, prod, sqrt


def dot(left, right):
    return sum(a * b for a, b in zip(left, right, strict=True))


def reflection(i, j):
    return (i, j) if i <= j else (j, i)


def rectangle_tests():
    # No union bound over output shifts: count every attainable output.
    # Condition on every realization of column 0 within the exposed block.
    cases = 0
    columns = (0, 1, 2)
    for rows in combinations(range(5), 3):
        cells = sorted({reflection(i, j) for i in rows for j in columns})
        fixed = [cell for cell in cells if 0 in cell]
        unknown = [cell for cell in cells if 0 not in cell]
        fresh_cols = [j for j in columns if j]
        order = sorted(fresh_cols, key=lambda j: j in rows)
        for alphabet in ((0, 1), (-1, 1)):
            for x in product(range(3), repeat=len(columns)):
                # The fixed column contributes a deterministic vector for
                # each realization. Its translation preserves every fiber size.
                base = Counter()
                for values in product(alphabet, repeat=len(unknown)):
                    bits = dict.fromkeys(fixed, 0)
                    bits.update(zip(unknown, values))
                    base[tuple(sum(bits[reflection(i, j)] * x[j] for j in columns)
                               % 3 for i in rows)] += 1
                numerator = denominator = 1
                for i in rows:
                    if i == 0:
                        continue
                    prefix = order[:order.index(i) + 1] if i in order else order
                    counts = Counter(sum(x[j] * bit for j, bit in zip(prefix, values))
                                     % 3 for values in product(alphabet, repeat=len(prefix)))
                    numerator *= max(counts.values())
                    denominator *= counts.total()
                assert max(base.values()) * denominator <= base.total() * numerator
                for values in product(alphabet, repeat=len(fixed)):
                    fixed_values = dict(zip(fixed, values))
                    shift = tuple(sum(fixed_values.get(reflection(i, j), 0) * x[j]
                                      for j in columns) % 3 for i in rows)
                    target = tuple(-s % 3 for s in shift)
                    assert base[target] * denominator <= base.total() * numerator
                    cases += 1
    return cases


def fourier_tests():
    cases = 0
    c = 1 / (2 * log2(pi / 2)) + 1e-6
    for p in (7, 17, 47, 101):
        f = [abs(cos(pi * a / p)) for a in range(p)]
        words = list(combinations_with_replacement((0, 1, 2, 3, p - 1), 5))
        words.extend([(), (1,) * 4000, tuple(range(1, p)), (0,) * 300])
        for word in words:
            weights = [prod(f[a * t % p] for a in word) for t in range(p)]
            total = fsum(weights)
            level = log2(total)
            k = ceil(20 * log2(max(100, len(word))))
            deficits, transitions = [], []
            for a in range(p):
                next_total = fsum(w * f[a * t % p] for t, w in enumerate(weights))
                deficits.append(1 - next_total / total)
                step = log2(next_total / total)
                transitions.append(next_total / p * 2 ** (step * (k + c * (2 * level + step))))
            if any(word):
                assert fsum(transitions) <= 1 + 1e-12
            else:
                assert transitions[0] == 1 and fsum(transitions[1:]) <= 1 + 1e-12
            # Test the discrete cardinality estimate before its O-constant.
            for u in (0.13, 0.28, 0.35):
                upper = sum(d <= u + 1e-12 for d in deficits)
                if upper == p:
                    continue
                for s in (0.003, 0.015, 0.04, 0.08):
                    count = sum(d <= s - 1e-12 for d in deficits)
                    assert 1 + floor(sqrt(u / s)) * (count - 1) <= upper
            cases += 1
    return cases


def hidden_fiber_tests():
    # All order-four matrices and all ternary relation types up to length 3.
    # For each possible revelation, test the entire conditional distribution
    # of the uncompressed pivot equation, including fibers with no hidden bit.
    n = 4
    cells = tuple(combinations_with_replacement(range(n), 2))
    cases = 0
    for h in (1, 2, 3):
        for tail in product((-1, 1), repeat=h - 1):
            relation = (1,) + tail
            basis = []
            for j in range(1, n):
                col = [int(i == j) for i in range(n)]
                if j < h:
                    col[0] = -relation[j]
                basis.append(col)
            outside = range(h, n)
            # Unequal coefficients and a zero distinguish a collapsed sum
            # from a missing choice in the hidden-bit fiber.
            coefficients = (0, -2, 3)
            x = tuple(dot(row, coefficients) for row in zip(*basis))
            samples = defaultdict(list)
            for bits in product((0, 1), repeat=len(cells)):
                matrix = dict(zip(cells, bits))
                key = list(bits)
                hidden = []
                for j in outside:
                    signs = tuple(2 * matrix[i, j] - 1 for i in range(h))
                    if all(sign == signs[0] * a for sign, a in zip(signs, relation)):
                        hidden.append(j)
                        for i in range(h):
                            key[cells.index((i, j))] = None
                square = [tuple(matrix[reflection(i, j)] for j in range(n)) for i in range(n)]
                compressed = tuple(dot(left, tuple(dot(row, right) for row in square))
                                   for left in basis for right in basis)
                samples[tuple(key)].append((tuple(hidden), compressed, dot(square[0], x)))
            for fiber in samples.values():
                hidden, compressed, _ = fiber[0]
                assert all(item[:2] == (hidden, compressed) for item in fiber)
                assert len(fiber) == 2 ** len(hidden)
                actual = Counter(item[2] for item in fiber)
                theory = Counter(dot([x[j] for j in hidden], bits)
                                 for bits in product((0, 1), repeat=len(hidden)))
                shift = min(actual) - min(theory)
                assert actual == {value + shift: count for value, count in theory.items()}
                cases += 1
    return cases


def resampling_tests():
    # Equation (9): for every invertible order-three minor, pin border
    # coordinate 0, resample coordinate 1, and test fresh coordinate 2.
    cases = 0
    for a, b, c, d, e, f in product((0, 1), repeat=6):
        adj = ((d*f-e*e, c*e-b*f, b*e-c*d),
               (c*e-b*f, a*f-c*c, b*c-a*e),
               (b*e-c*d, b*c-a*e, a*d-b*b))
        det = dot((a, b, c), adj[0])
        if not det:
            continue
        for fixed, corner in product((0, 1), repeat=2):
            hits = double_hits = 0
            for fresh in (0, 1):
                successes = []
                for old in (0, 1):
                    z = (fixed, old, fresh)
                    adj_z = tuple(dot(row, z) for row in adj)
                    successes.append(dot(z, adj_z) == corner * det and all(adj_z))
                hits += sum(successes)
                for old, new in product((0, 1), repeat=2):
                    if not (successes[old] and successes[new]):
                        continue
                    double_hits += 1
                    delta = new - old
                    w = tuple(row[1] * delta for row in adj)
                    assert 2 * fresh * w[2] == -(2 * fixed * w[0] + (2 * old + delta) * w[1])
            # Four original border draws and eight coupled pairs per fiber.
            assert 2 * double_hits >= hits ** 2
            cases += 1
    # This minor admits two distinct full-endpoint borders with the same
    # corner and a nonzero coefficient in the fresh-coordinate test.
    minor = ((0, 0, 0, 1, 1), (0, 0, 1, 0, 1), (0, 1, 0, 0, 1),
             (1, 0, 0, 0, 1), (1, 1, 1, 1, 0))
    substantive = 0
    for pinned, corner in product((0, 1), repeat=2):
        hits = double_hits = 0
        for fresh in product((0, 1), repeat=2):
            successes = []
            for draw in product((0, 1), repeat=2):
                z = draw + fresh + (pinned,)
                t = sum(z[:4]) - pinned
                v = tuple(4 * b - t for b in reversed(z[:4])) + (t,)
                assert tuple(dot(row, v) for row in minor) == tuple(4 * b for b in z)
                if all(v) and dot(z, v) == 4 * corner:
                    successes.append((z, v))
            hits += len(successes)
            for (z, v), (new, y) in product(successes, repeat=2):
                double_hits += 1
                w = tuple(s - r for s, r in zip(y, v))
                difference = tuple(s - r for s, r in zip(new, z))
                assert 2 * dot(fresh, w[2:4]) == -(
                    2 * dot(z[:2], w[:2]) + 2 * pinned * w[4] + dot(difference, w))
                substantive += any(w[2:4])
        assert 4 * double_hits >= hits ** 2
        cases += 1
    assert substantive > 0
    return cases


def row_compatibility_tests():
    # Twice each actual difference, so fractional entries are tested exactly.
    words = list(product((-2, 0, 2), repeat=3)) + [(1, 0, -2), (0, 3, 0)]
    bits = tuple(product((0, 1), repeat=3))
    cases = 0
    for pair in combinations(words, 2):
        bad = both = allowed = 0
        for b in bits:
            shifts = {0, *(dot(w, b) for w in pair)}
            choices = sum(all(2 * z + shift in (0, 2) for shift in shifts) for z in (0, 1))
            both += shifts == {0}
            bad += choices == 0
            allowed += choices
        assert allowed == len(bits) + both - bad
        difference = tuple(a-b for a, b in zip(*pair))
        root = (all(a in (-2, 0, 2) for a in difference)
                and difference.count(2) <= 1 and difference.count(-2) <= 1)
        if not root:
            assert bad >= 2 ** difference.count(0)
        cases += 1
    # Enumerate maximal-clique candidates for the appended directed roots.
    edges = [(i, j) for i in range(5) for j in range(5) if i != j]
    for triple in combinations(edges, 3):
        if all(a == c or b == d for (a, b), (c, d) in combinations(triple, 2)):
            assert len({a for a, _ in triple}) == 1 or len({b for _, b in triple}) == 1
            cases += 1
    return cases


if __name__ == "__main__":
    print("Conditional rectangular cases:", rectangle_tests())
    print("Numerical Fourier histories:", fourier_tests())
    print("Exact compression and pivot-equation fibers:", hidden_fiber_tests())
    print("Endpoint resampling fibers:", resampling_tests())
    print("Competitor row and root cases:", row_compatibility_tests())
    assert 4 * comb(10, 5) < 2 ** 10
