"""Independent finite checks for the marked flooding theorem. Standard library only."""

from collections import Counter
from heapq import heappop, heappush
from itertools import permutations
from math import factorial, inf, prod
from random import Random


def matchings(stubs):
    """Enumerate each labeled matching once by fixing the least remaining stub."""
    if not stubs:
        yield ()
        return
    first, *rest = stubs
    for i, second in enumerate(rest):
        for suffix in matchings(rest[:i] + rest[i + 1:]):
            yield ((first, second),) + suffix


def check_injections(active, degree, unseen):
    """Count uniform residual completions directly, even when active stubs remain."""
    total = active + degree * unseen
    completions = Counter()
    for edges in matchings(range(total)):
        if any(u >= active for u, v in edges):
            continue  # The first member of each pair is always the smaller one.
        partners = {v: u for u, v in edges if v >= active}
        # By exchangeability, predetermine one winning stub per unseen vertex.
        winners = tuple(partners[s] for s in range(active, total, degree))
        completions[winners] += 1
    leftover = active - degree * unseen
    multiplicity = (
        factorial(active - unseen) // factorial(leftover) * prod(range(1, leftover, 2))
    )
    assert set(completions) == set(permutations(range(active), unseen))
    assert set(completions.values()) == {multiplicity}
    return sum(completions.values())


def shortest_paths(adjacency):
    """Dijkstra on the fixed weighted multigraph, without half-edge clocks."""
    best = [(inf, None)] * len(adjacency)
    best[0] = (0, 0)
    queue = [(0, 0, 0)]
    while queue:
        when, depth, vertex = heappop(queue)
        if best[vertex] != (when, depth):
            continue
        for neighbor, length in adjacency[vertex]:
            arrival = when + length
            if arrival < best[neighbor][0]:
                best[neighbor] = (arrival, depth + 1)
                heappush(queue, (arrival, depth + 1, neighbor))
    return best


def check_exploration(edges, degree, rng):
    n = 2 * len(edges) // degree
    partner = {}
    weights = {}
    adjacency = [[] for _ in range(n)]
    # Distinct powers of two give distinct sums for all distinct simple paths.
    # Integer arithmetic also checks arrival times for exact equality.
    powers = list(range(len(edges)))
    rng.shuffle(powers)
    for (s, r), power in zip(edges, powers):
        partner[s], partner[r] = r, s
        weights[s] = weights[r] = 1 << power
        u, v = s // degree, r // degree
        adjacency[u].append((v, weights[s]))
        adjacency[v].append((u, weights[s]))
    expected = shortest_paths(adjacency)
    found = {0: (0, 0)}
    clocks = {}
    checked_suffixes = 0

    def activate(vertex, used):
        when, _ = found[vertex]
        for s in range(vertex * degree, (vertex + 1) * degree):
            if s == used:
                continue
            if partner[s] // degree in found:
                # Dummy clocks aggressively remove internal edges.
                clocks[s] = when + rng.choice((0.125, 0.375, 0.625))
            else:
                clocks[s] = when + weights[s]

    activate(0, None)
    for step in range(len(edges)):
        unseen = set(range(n)) - found.keys()
        assert len(clocks) == degree * n - 2 * step - degree * len(unseen)
        if not clocks:
            break
        if unseen and all(neighbor not in unseen for v in unseen for neighbor, _ in adjacency[v]):
            # At every eligible stopping boundary predict the full remaining
            # marked order using only the currently scheduled crossing rings.
            predicted = []
            for v in unseen:
                incident = range(v * degree, (v + 1) * degree)
                time, parent = min((clocks[partner[s]], partner[s] // degree) for s in incident)
                predicted.append((time, found[parent][1] + 1, v))
            assert sorted(predicted) == sorted((*expected[v], v) for v in unseen)
            checked_suffixes += 1
        winner = min(clocks, key=clocks.get)
        when = clocks.pop(winner)
        other = partner[winner]
        if other in clocks:
            del clocks[other]
        else:
            vertex = other // degree
            assert vertex not in found
            found[vertex] = (when, found[winner // degree][1] + 1)
            activate(vertex, other)
    assert [found.get(v, (inf, None)) for v in range(n)] == expected
    return checked_suffixes


def main():
    rng = Random(101057)
    trials = 0
    boundaries = 0
    for n, d in ((4, 3), (3, 4)):
        for edges in matchings(range(n * d)):
            boundaries += check_exploration(edges, d, rng)
            trials += 1
    for n, d in ((8, 3), (7, 4), (10, 5), (9, 8)):
        stubs = list(range(n * d))
        for _ in range(120):
            rng.shuffle(stubs)
            edges = tuple(zip(stubs[::2], stubs[1::2]))
            boundaries += check_exploration(edges, d, rng)
            trials += 1
    assert trials == 2 * 10395 + 480 and boundaries > 0
    print(f"Direct shortest paths agree on {trials} weighted matchings and {boundaries} terminal boundaries.")
    counts = [check_injections(*case) for case in ((5, 3, 1), (6, 3, 2), (8, 3, 2), (6, 4, 1))]
    print(f"Exact counts with uniform ordered winning partners: {counts}.")


if __name__ == "__main__":
    main()
