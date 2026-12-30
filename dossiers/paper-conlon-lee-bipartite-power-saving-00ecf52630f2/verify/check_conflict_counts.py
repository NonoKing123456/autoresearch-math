"""Independent exact finite diagnostics for the disjoint-conflict counts.

Domain: two classes of four vertices, two coordinates per group, two
indices per hyperedge, and local conflict bound one. These diagnostics
are samples of the unrestricted theorem. They exhaust the reduced finite
domains below. All arithmetic is integer arithmetic.

A fixed edge p can conflict only with a matching of edges when the local
bound is one. After incident conflicts have been removed, this matching
avoids both endpoints of p. Relabel p as (0,0). Extend the matching on
the remaining three vertices per class to a permutation. Extra pairs from
the extension can only increase the counted bad lists. Candidate pairs
must still be actual edges of the graph.

For two fixed distinct witnesses in one star assignment, conflicts between
edges at the two witnesses similarly give a partial bijection between base
vertices. It extends to a permutation on all four vertices. Fixed points
are discarded because the corresponding two edges would be incident.
"""

from itertools import permutations, product


N = 4
VERTICES = tuple(range(N))
GROUPS = tuple(product(VERTICES, repeat=2))
FULL = (1 << N) - 1


def fail(label, **details):
    print('FAIL', label, details)
    raise SystemExit(1)


def check_between_hyperedges():
    # The rows are base neighbourhoods as four-bit witness masks.
    # Every labelled graph having p=(0,0) appears exactly once.
    # In a conflict completion, hit[x] is the one possible witness bit
    # for a conflicting edge having base x. Base zero has no such edge.
    completions = tuple(
        (0,) + tuple(1 << y for y in perm)
        for perm in permutations(VERTICES[1:])
    )
    graph_count = 0
    case_count = 0
    tight_exposed = 0
    tight_free = 0
    for graph in range(1, 1 << (N * N), 2):
        rows = tuple((graph >> (N * x)) & FULL for x in VERTICES)
        columns = tuple(
            tuple(x for x in VERTICES if rows[x] & (1 << y))
            for y in VERTICES
        )
        delta = max(
            max(bin(row).count('1') for row in rows),
            max(len(col) for col in columns),
        )
        if not (rows[0] & 1 and 1 <= delta <= N):
            fail('graph encoding', graph=graph, delta=delta)
        graph_count += 1
        free_groups = tuple((x, rows[x] & rows[z]) for x, z in GROUPS)
        bound = delta * N
        for a in VERTICES:
            # For an exposed group (a,b), dropping adjacency to b only
            # increases the candidate set. This relaxation is attained by
            # b=a. For a free target position interchange the two free
            # coordinates if necessary. For an exposed target position
            # interchange the two exposed coordinates if necessary.
            fixed = rows[a]
            for hit in completions:
                bad_exposed = 0
                bad_free = 0
                for x, free in free_groups:
                    common = fixed & free
                    # Count a group once whenever any suitable witness is
                    # available. No assumption about witness ordering or
                    # success on the rest of the hypergraph is required.
                    if common & hit[a]:
                        bad_exposed += 1
                    if common & hit[x]:
                        bad_free += 1
                if bad_exposed > bound or bad_free > bound:
                    fail('between hyperedges', graph=graph, rows=rows,
                         exposed=a, completion=hit, delta=delta,
                         exposed_count=bad_exposed, free_count=bad_free,
                         bound=bound)
                if bad_exposed == bound:
                    tight_exposed += 1
                if bad_free == bound:
                    tight_free += 1
                case_count += 1
    expected_graphs = 1 << (N * N - 1)
    expected_cases = expected_graphs * N * 6
    if graph_count != expected_graphs or case_count != expected_cases:
        fail('between-domain coverage', graphs=graph_count,
             cases=case_count, expected_graphs=expected_graphs,
             expected_cases=expected_cases)
    if tight_exposed == 0:
        fail('missing exposed equality example')
    print('BETWEEN graphs', graph_count, 'reduced_cases', case_count,
          'exposed_equalities', tight_exposed, 'free_equalities', tight_free)


def check_within_hyperedge():
    # D is the common neighbourhood of two distinct fixed witnesses.
    # There is no further graph information in the relaxed upper count.
    # The ordered conflicting positions can be placed first and second
    # because all four entries range over D without group restrictions.
    all_perms = tuple(permutations(VERTICES))
    case_count = 0
    tight_nonempty = 0
    for mask in range(1 << N):
        domain = tuple(x for x in VERTICES if mask & (1 << x))
        bound = len(domain) ** 3
        for perm in all_perms:
            count = 0
            for coordinates in product(domain, repeat=4):
                x, z = coordinates[0], coordinates[1]
                if x != z and perm[x] == z:
                    count += 1
            if count > bound:
                fail('within hyperedge', domain=domain, permutation=perm,
                     count=count, bound=bound)
            if domain and count == bound:
                tight_nonempty += 1
            case_count += 1
    if case_count != (1 << N) * 24:
        fail('within-domain coverage', cases=case_count)
    if tight_nonempty == 0:
        fail('missing nonempty equality example')
    print('WITHIN subsets', 1 << N, 'reduced_cases', case_count,
          'nonempty_equalities', tight_nonempty)


def main():
    check_between_hyperedges()
    check_within_hyperedge()
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
