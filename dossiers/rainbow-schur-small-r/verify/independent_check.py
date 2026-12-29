"""Check the stated finite certificate using raw restricted Schur triples."""

from fractions import Fraction
from itertools import combinations, product
from math import prod


COLORS = range(4, 8)
PATH_BOUNDS = {
    4: Fraction(171, 250),
    5: Fraction(3, 5),
    6: Fraction(11, 20),
    7: Fraction(1, 2),
}


def require(condition, message):
    if not condition:
        print(f"FAIL: {message}", flush=True)
        raise SystemExit(1)


def schur_triples(vertices):
    return [
        (x, y, x + y)
        for x, y in combinations(sorted(vertices), 2)
        if x + y in vertices
    ]


def count_colorings(vertices, r):
    """Count labelled colorings by propagation in the triple hypergraph.

    Choose an independent set in the graph of vertex pairs in triples.
    Assign the other vertices first, in decreasing graph degree. Whenever
    two assigned colors in a triple differ, the third domain is intersected
    with those two colors. The independent set can then be counted by a
    product since each triple has at most one vertex in it.
    """
    triples = schur_triples(vertices)
    active = {vertex for triple in triples for vertex in triple}
    free = len(vertices) - len(active)
    if not triples:
        return r**free

    neighbors = {vertex: set() for vertex in active}
    for triple in triples:
        for x, y in combinations(triple, 2):
            neighbors[x].add(y)
            neighbors[y].add(x)
    remaining = active.copy()
    tail = set()
    while remaining:
        vertex = min(remaining, key=lambda x: (len(neighbors[x] & remaining), x))
        tail.add(vertex)
        remaining.difference_update(neighbors[vertex] | {vertex})

    branch = sorted(active - tail, key=lambda x: (-len(neighbors[x]), x))
    order = branch + sorted(tail)
    positions = {vertex: i for i, vertex in enumerate(order)}
    updates = [[] for _ in branch]
    for triple in triples:
        first, second, last = sorted(positions[vertex] for vertex in triple)
        require(second < len(branch), f"invalid independent set for triple {triple}")
        updates[second].append((first, last))

    domains = [(1 << r) - 1] * len(active)
    assigned = [0] * len(branch)
    # Permuting labels sends any first color to color zero bijectively.
    domains[0] = 1

    def search(depth):
        if depth == len(branch):
            return prod(mask.bit_count() for mask in domains[depth:])
        possible = domains[depth]
        total = 0
        while possible:
            color = possible & -possible
            possible ^= color
            assigned[depth] = color
            changed = []
            for first, last in updates[depth]:
                earlier_color = assigned[first]
                if earlier_color == color:
                    continue
                old = domains[last]
                allowed = old & (earlier_color | color)
                if not allowed:
                    break
                if allowed != old:
                    changed.append((last, old))
                    domains[last] = allowed
            else:
                total += search(depth + 1)
            for last, old in reversed(changed):
                domains[last] = old
        return total

    return r ** (free + 1) * search(0)


def check_coloring_counter():
    """Cross-check the solver against literal maps on every subset of [7]."""
    for size in range(8):
        for subset in combinations(range(1, 8), size):
            triples = [
                (i, j, k)
                for i, j, k in combinations(range(size), 3)
                if subset[i] + subset[j] == subset[k]
            ]
            brute = sum(
                all(len({colors[i], colors[j], colors[k]}) < 3 for i, j, k in triples)
                for colors in product(range(4), repeat=size)
            )
            actual = count_colorings(set(subset), 4)
            require(actual == brute, f"subset {subset}: solver {actual}, brute force {brute}")
    print("Coloring solver agrees with literal enumeration on all 128 subsets of [7] (r=4).", flush=True)


def check_counterexample():
    full = count_colorings(set(range(1, 15)), 4)
    interval = count_colorings(set(range(6, 15)), 4)
    require((full, interval) == (104896, 102400) and full > interval,
            f"Theorem 1: g([14],4)={full}, g([6,14],4)={interval}")
    print(f"Theorem 1: g([14],4)={full} > {interval}=g([6,14],4).", flush=True)


def target(r, parity):
    if (r, parity) == (4, 1):
        return Fraction(29, 10)
    return (3 - Fraction(2, r)) ** (2 - parity)


def matching_bound(parity, excess, holes):
    """Bound the number of edges added by the two smallest vertices m,b.

    For center a, each possible lower endpoint x ranges from b+1 to n-a.
    All such x are below 2m and all x+a are above 2m since m>n/3.
    Thus each hole after b can delete at most one edge per center. With
    d=b-m-1 and L=n-2m, subtraction gives L-1-h and L-2-h-d edges
    respectively, clipped at zero. Use d<=h in the second expression.
    Alternating edge centers translate the lower endpoints by a constant
    nonzero step every two moves, so the union has no cycles.
    """
    length = 2 * (excess + holes - 1) + parity
    return max(0, length - 1 - holes) + max(0, length - 2 - 2 * holes)


def check_scalar_inequalities():
    epsilon = Fraction(1, 1000)
    require(Fraction(1, 12) - 1 / Fraction(14) >= 6 * epsilon,
            "one-center matching lower bound at n=14")
    require(7 * Fraction(5, 8) ** 5 < 1, "one-center decay")
    for r, q in PATH_BOUNDS.items():
        root_bound = r * q - 1
        require(root_bound >= 0 and root_bound**2 >= r - 1, f"path norm bound for r={r}")
        require(r * q**4 < 1, f"excess tail decay for r={r}")
        require(Fraction(3 * r - 2, r**2) <= Fraction(5, 8), f"one-center factor for r={r}")
        for parity in (0, 1):
            require(target(r, parity) > r ** (1 - parity), f"minimum excess for {(r, parity)}")

    # For 2**k <= n < 2**(k+1), n/log2(n) > 2**k/(k+1).
    # The right side increases for k>=10, so the dense error factor
    # 2**(-n/(26*log2(n))) is strictly below 1/4 for every n>=1024.
    require(2**10 > 2 * 26 * 11, "dense error bound at k=10")
    require(6 + Fraction(1, 4) == target(4, 0), "even dense comparison")
    require(3 + Fraction(1, 4) < 6 - Fraction(8, 2**15), "odd proper dense comparison")
    require(3 - Fraction(4, 2**15) > target(4, 1), "odd full-interval lower bound")
    print("Rational comparisons passed for localization, dense bounds, path norms, and tail decay.", flush=True)


def surviving_cases(r, parity):
    """Scan a fixed rectangle and certify the two infinite tails."""
    q = PATH_BOUNDS[r]
    threshold = target(r, parity)
    min_excess, max_excess, max_holes = 2 - parity, 32, 64

    def bound(excess, holes):
        return r**excess * q ** matching_bound(parity, excess, holes)

    # At fixed excess the bound is nonincreasing in holes. At zero holes
    # and excess >=2 both unclipped terms are nonnegative, so every
    # increment multiplies the bound by r*q**4.
    require(bound(max_excess + 1, 0) < threshold, f"excess cutoff for {(r, parity)}")
    for excess in range(min_excess, max_excess + 1):
        require(bound(excess, max_holes + 1) < threshold,
                f"hole cutoff for {(r, parity, excess)}")
        for holes in range(max_holes + 1):
            if bound(excess, holes) >= threshold:
                yield excess, holes


def check_matching_graph(vertices, n, parity, excess, holes):
    """Test the matching bound directly on a representative integer set."""
    m, b = sorted(vertices)[:2]
    graph = {}
    edge_count = 0
    for center in (m, b):
        for lower in vertices:
            upper = lower + center
            if lower <= b or upper not in vertices:
                continue
            graph.setdefault(lower, set()).add(upper)
            graph.setdefault(upper, set()).add(lower)
            edge_count += 1
    context = f"n={n}, m={m}, b={b}, c={excess}, h={holes}"
    require(edge_count >= matching_bound(parity, excess, holes), f"matching count at {context}")
    require(all(len(adjacent) <= 2 for adjacent in graph.values()), f"matching degree at {context}")
    remaining = set(graph)
    while remaining:
        stack = [remaining.pop()]
        endpoints = 0
        while stack:
            vertex = stack.pop()
            endpoints += len(graph[vertex]) == 1
            for neighbor in graph[vertex] & remaining:
                remaining.remove(neighbor)
                stack.append(neighbor)
        require(endpoints == 2, f"matching cycle at {context}")


def representative_sets(parity, excess, holes):
    """Realize each hole pattern on actual integers with a free middle gap.

    When n=2m+L and m>L, a summand lies in [m,m+L] and a sum in
    [2m+1,2m+L]. The triples are determined by the offsets via i+j=s,
    independently of m. Choose m=L+h+1 to fit all unused holes in
    [m+L+1,2m-1]. Identify the triple vertices from the raw definition.
    """
    length = 2 * (excess + holes - 1) + parity
    m = length + holes + 1
    n = 2 * m + length
    interval = set(range(m, n + 1))
    active = {vertex for triple in schur_triples(interval) for vertex in triple}
    require(len(active) == 2 * length + 1 and m in active,
            f"unexpected triple support for {(parity, excess, holes)}")
    removable = sorted(active - {m})
    free = sorted(interval - active)
    for size in range(holes + 1):
        for removed in combinations(removable, size):
            vertices = interval - set(removed) - set(free[:holes - size])
            half = (n + 1) // 2
            require(len(vertices) == half + excess, "wrong size in representative set")
            yield n, half, vertices


def check_extremal_cases():
    expected_equalities = {(r, 0, 2, 0) for r in COLORS} | {(r, 1, 1, 0) for r in (5, 6, 7)}
    equalities = set()
    total_cases = total_patterns = 0
    for r in COLORS:
        for parity in (0, 1):
            cases = patterns = 0
            maximum = Fraction(0)
            for excess, holes in surviving_cases(r, parity):
                cases += 1
                for n, half, vertices in representative_sets(parity, excess, holes):
                    patterns += 1
                    context = (r, parity, excess, holes, sorted(vertices))
                    check_matching_graph(vertices, n, parity, excess, holes)
                    ratio = Fraction(count_colorings(vertices, r), r**half)
                    require(ratio <= target(r, parity), f"ratio {ratio} exceeds target at {context}")
                    maximum = max(maximum, ratio)
                    if ratio == target(r, parity):
                        equalities.add((r, parity, excess, holes))
            if (r, parity) == (4, 1):
                require(maximum == Fraction(83, 32), f"odd r=4 maximum is {maximum}")
            total_cases += cases
            total_patterns += patterns
            print(f"r={r}, p={parity}: {cases} cases, {patterns} placements, max ratio={maximum}.", flush=True)
    require((total_cases, total_patterns) == (38, 154),
            f"coverage was {total_cases} cases, {total_patterns} placements")
    require(equalities == expected_equalities, f"unexpected equality set {sorted(equalities)}")
    print(f"Theorem 2: certified {total_cases} surviving cases and {total_patterns} placements.")
    print(f"Equality tuples (r,p,c,h): {sorted(equalities)}.")


def main():
    check_scalar_inequalities()
    check_coloring_counter()
    check_counterexample()
    check_extremal_cases()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
