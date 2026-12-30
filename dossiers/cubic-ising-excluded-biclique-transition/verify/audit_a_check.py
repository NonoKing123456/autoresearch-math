"""Independent audit. Run with python verify/audit_a_check.py (standard library).

Rows are the neighbor masks of the left vertices. All polynomials use x=t^2.
This script neither imports the project verifier nor uses its cycle-space basis.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from math import gcd


def graph_rows(neighbors):
    return tuple(sum(1 << v for v in ns) for ns in neighbors)


def columns(mask):
    return [i for i in range(mask.bit_length()) if mask & (1 << i)]


def polynomial(rows):
    """Impose right-vertex parity while choosing 0 or 2 edges per left vertex."""
    width = 2 * len(rows) + 1  # At most 4^n choices, so coefficients never carry.
    remaining = Counter(v for row in rows for v in columns(row))
    states = {0: 1}
    for row in rows:
        ns = columns(row)
        assert len(ns) == 3
        pairs = [(1 << a) | (1 << b) for a, b in combinations(ns, 2)]
        remaining.subtract(ns)
        finished = sum(1 << v for v in ns if remaining[v] == 0)
        updated = Counter()
        for mask, counts in states.items():
            if not (mask & finished):
                updated[mask] += counts
            for pair in pairs:
                target = mask ^ pair
                if not (target & finished):
                    updated[target] += counts << width
        states = updated
    assert set(states) == {0}
    packed = states[0]
    return [(packed >> (width * k)) % (1 << width) for k in range(len(rows) + 1)]


def orbit(rows):
    """All column relabelings, with row labels forgotten."""
    n = len(rows)
    entries = {row: columns(row) for row in set(rows)}
    for perm in permutations(range(n)):
        rename = {row: sum(1 << perm[v] for v in ns) for row, ns in entries.items()}
        yield tuple(sorted(rename[row] for row in rows))


def mask_value(indices):
    return sum(1 << i for i in indices)


def representatives(n):
    # Relabel an arbitrary row as 0b111. This is the smallest possible mask,
    # so we can sort all rows and keep it first without losing any graphs.
    triples = sorted((mask_value(ns), ns) for ns in combinations(range(n), 3))
    slots = [3] * n
    seen = set()

    def extend(rows, first):
        if len(rows) == n:
            if rows not in seen:
                seen.update(orbit(rows))
                yield rows
            return
        for i in range(first, len(triples)):
            mask, neighbors = triples[i]
            if not all(slots[v] for v in neighbors):
                continue
            for v in neighbors:
                slots[v] -= 1
            if max(slots) <= n - len(rows) - 1:
                yield from extend(rows + (mask,), i)
            for v in neighbors:
                slots[v] += 1

    for v in range(3):
        slots[v] -= 1
    yield from extend((7,), 0)


def multiply(p, q):
    result = [0] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            result[i+j] += a*b
    return result


def power(p, degree):
    result = [1]
    for _ in range(degree):
        result = multiply(result, p)
    return result


def difference(p, q):
    assert len(p) == len(q)
    return [a-b for a, b in zip(p, q)]


def positive_on(p, left, right):
    """Integer coefficient certificate for (left, right], also left if positive."""
    # Substitute x=(a+c*z)/(b+d*z). Clear denominators by homogeneous Horner.
    a, b = left.as_integer_ratio()
    c, d = right.as_integer_ratio()
    result = [p[-1]]
    denominator = [1]
    for coefficient in reversed(p[:-1]):
        denominator = multiply(denominator, [b, d])
        result = [u + coefficient*v for u, v in
                  zip(multiply(result, [a, c]), denominator)]
    assert all(v >= 0 for v in result) and result[-1] > 0, (p, left, right)
    if left:
        assert result[0] > 0


def compare(candidate, reference, left, right):
    # Each graph has twice as many vertices as the degree of its polynomial.
    n, m = len(candidate)-1, len(reference)-1
    divisor = gcd(n, m)
    positive_on(difference(power(reference, n//divisor), power(candidate, m//divisor)),
                left, right)


def certify_competitor(rows, cube, double):
    candidate = polynomial(rows)
    split = Fraction(517, 10000)
    compare(candidate, double, Fraction(0), split)
    compare(candidate, cube, split, Fraction(1, 9))


def expand(left_size, chains):
    """Build the original bipartite graph by inserting blocks on specified edges."""
    neighbors = [[] for _ in range(left_size)]
    for left, right, length in chains:
        for _ in range(length):
            i = len(neighbors)
            neighbors[left].append(i)
            neighbors.extend([[i+1, i+2], [i, i+1, i+2], [i, i+1, i+2]])
            left = i
        neighbors[left].append(right)
    assert all(len(set(ns)) == len(ns) == 3 for ns in neighbors)
    assert set(Counter(v for ns in neighbors for v in ns).values()) == {3}
    return graph_rows(neighbors)


def ring(k):
    rows = []
    for j in range(k):
        i = 3*j
        rows.extend([[i+1, i+2, (i+3) % (3*k)], [i, i+1, i+2], [i, i+1, i+2]])
    return graph_rows(rows)


def rooted_cycles(n, edges, start):
    """Return cycles through start in a bipartite multigraph, by edge identity."""
    adj = [[] for _ in range(2*n)]
    for e, (a, b) in enumerate(edges):
        adj[a].append((n+b, e))
        adj[n+b].append((a, e))

    def walk(v, visited, path):
        for w, e in adj[v]:
            if w == start and path and path[0] < e:
                # The smaller of the two incident edges fixes the orientation.
                yield (*path, e)
            elif w not in visited:
                yield from walk(w, visited | {w}, (*path, e))

    return list(walk(start, {start}, ()))


def check_cycle_charges():
    # On a cycle of length j with h weak edges, dividing by t^4
    # gives an upper bound x^(j/2-2+2h) * 4^h * (1+x)^h since r<1.
    # Its coefficients are nonnegative, so both endpoints certify the line.
    cube = [(a, b) for a in range(4) for b in range(4) if a != b]
    biclique = [(a, b) for a in range(3) for b in range(3)]
    tested = 0
    for n, edges, sizes in [(1, [(0, 0)]*3, [2, 3]),
                            (3, biclique, [2, 3, 9]),
                            (4, cube, [1, 2, 3, 12])]:
        cycles = [rooted_cycles(n, edges, v) for v in range(2*n)]
        for size in sizes:
            for selection in combinations(range(len(edges)), size):
                weak = set(selection)
                for through_v in cycles:
                    charges = Counter()
                    for cycle in through_v:
                        j = len(cycle)
                        h = len(weak.intersection(cycle))
                        if h:
                            incident = int(cycle[0] in weak) + int(cycle[-1] in weak)
                            charges[j, h] += Fraction(incident, 2)
                        else:
                            assert j >= 4
                            charges[j, 0] += Fraction(1, j)
                    for x, cap in [(Fraction(0), Fraction(3, 4)),
                                   (Fraction(1, 9), Fraction(14, 15))]:
                        bound = sum(weight * x**(j//2-2+2*h) * (4*(1+x))**h
                                    for (j, h), weight in charges.items())
                        assert bound <= cap, (edges, selection, charges, x)
                    tested += 1
    print(f"Direct ordinary and weak cycle charges passed at {tested} marked roots.")


def main():
    cube_rows = graph_rows([set(range(4)) - {i} for i in range(4)])
    double_rows = ring(2)
    cube, double = polynomial(cube_rows), polynomial(double_rows)
    assert cube == [1, 0, 6, 16, 9]
    assert double == [1, 0, 10, 4, 41, 52, 20]
    winners = set(orbit(cube_rows)) | set(orbit(double_rows))

    # Direct sign checks at the decimal endpoints. Certify the derivative
    # of the comparison polynomial after stripping its double root at zero.
    diff = difference(power(double, 2), power(cube, 3))
    assert diff[:2] == [0, 0]
    g = diff[2:]
    positive_on([-i*g[i] for i in range(1, len(g))], Fraction(0), Fraction(1, 9))
    for bound, sign in [(22736773172, 1), (22736773173, -1)]:
        x = Fraction(bound, 10**11)**2
        assert sign * sum(coefficient*x**i for i, coefficient in enumerate(g)) > 0

    found = Counter()
    eligible = Counter()
    for n in range(3, 8):
        for rows in representatives(n):
            if max(Counter(rows).values()) == 3:  # exactly a K3,3 component
                continue
            eligible[n] += 1
            if rows in winners:
                found[n] += 1
            else:
                certify_competitor(rows, cube, double)
    assert found == {4: 1, 6: 1}
    assert eligible == {4: 1, 5: 2, 6: 6, 7: 15}
    print("Eligible classes by bipartition size (side-preserving isomorphisms):",
          sorted(eligible.items()))

    examples = [ring(k) for k in (3, 4, 7)]
    for lengths in [(0, 1, 1), (0, 1, 4), (1, 1, 1), (1, 2, 5)]:
        examples.append(expand(1, [(0, 0, k) for k in lengths]))
    cube_edges = [(i, j) for i in range(4) for j in range(4) if i != j]
    for cuts in [{0: 1}, {0: 2, 1: 1}, {0: 1, 1: 2, 2: 3}]:
        examples.append(expand(4, [(i, j, cuts.get(e, 0))
                                   for e, (i, j) in enumerate(cube_edges)]))
    for rows in examples:
        certify_competitor(rows, cube, double)
    print(f"Full-interval strict bounds passed for {len(examples)} further block graphs.")
    check_cycle_charges()
    print("Equality candidates and the unique crossover bracket passed.")


if __name__ == "__main__":
    main()
