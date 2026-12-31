"""Cold audit on (Z * C2) x C2. All finite comparisons use integer arithmetic."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product
from math import comb
from pathlib import Path
import runpy


# A nonzero syllable is an integer power of a. A zero syllable denotes b,
# of order two. A second coordinate records the kernel of the tree action.
STEPS = (((), 1), ((1,), 1), ((-1,), 1), ((0,), 0),
         ((2, 0), 1), ((0, -2), 1))


@cache
def mul(left, right):
    word = list(left)
    for syllable in right:
        if word and (word[-1] == 0) == (syllable == 0):
            combined = word.pop() + syllable
            if combined:
                word.append(combined)
        else:
            word.append(syllable)
    return tuple(word)


def inverse(word):
    return tuple(-letter for letter in reversed(word))


def trace(indices):
    vertices = [((), 0)]
    for index in indices:
        x, bit = vertices[-1]
        step, flip = STEPS[index]
        vertices.append((mul(x, step), bit ^ flip))
    return vertices


@cache
def arc(start, relative):
    """Tree geodesic between edge midpoints through the factor cosets."""
    nodes = [('edge', start)]
    for syllable in relative:
        same_factor = start and (start[-1] == 0) == (syllable == 0)
        nodes.append(('B' if syllable == 0 else 'A',
                      start[:-1] if same_factor else start))
        start = mul(start, (syllable,))
        nodes.append(('edge', start))
    return nodes


def check_infinite_degree_padding():
    # Each incoming edge at a coset node is indexed by its unique midpoint.
    # Aligning two such midpoints determines the transporter uniquely.
    arrivals = []
    for step, _ in STEPS:
        nodes = arc((), step)
        arrivals.extend((step, nodes[i-1][1]) for i in range(1, len(nodes), 2)
                        if nodes[i][0] == 'A')

    relative_midpoints = {node[1] for step, _ in STEPS for node in arc((), step)
                          if node[0] == 'edge'}
    transporters = {mul(x, inverse(y)) for x in relative_midpoints
                    for y in relative_midpoints}
    # Each power of a and each b can be lifted one letter at a time.
    bound = 1 + max(sum(max(1, abs(s)) for s in r) for r in transporters)
    totals = Counter()
    for length in range(1, 5):
        for indices in product(range(len(STEPS)), repeat=length):
            vertices = trace(indices)
            if len(set(vertices)) != len(vertices):
                continue
            neighbors = defaultdict(set)
            origins = defaultdict(set)
            for (origin, _), index in zip(vertices, indices):
                nodes = arc(origin, STEPS[index][0])
                for x, y in zip(nodes, nodes[1:]):
                    neighbors[x].add(y)
                    neighbors[y].add(x)
                    top, midpoint = (x, y) if x[0] == 'A' else (y, x)
                    if top[0] == 'A':
                        origins[top, midpoint].add(origin)
            ends = [('edge', vertices[i][0]) for i in (0, -1)]
            if ends[0] == ends[1] or any(len(neighbors[v]) != 1 for v in ends):
                continue
            totals['bridges'] += 1
            for top, used in neighbors.items():
                if top[0] != 'A':
                    continue
                totals['infinite-degree tops'] += 1
                exits = 0
                for midpoint in used:
                    for step, before in arrivals:
                        q2 = mul(midpoint[1], inverse(before))
                        segment = arc(q2, step)
                        i = segment.index(midpoint)
                        if segment[i+1:i+2] != [top] or segment[i+2] in used:
                            continue
                        for q1 in origins[top, midpoint]:
                            relative = mul(inverse(q1), q2)
                            assert relative in transporters
                            lifted = tuple(c for s in relative for c in
                                           ((3,) if s == 0 else
                                            (1 if s > 0 else 2,) * abs(s)))
                            assert len(lifted) + 1 <= bound
                            reached = mul(q1, trace(lifted)[-1][0])
                            assert mul(reached, step) == segment[-1][1]
                            exits += 1
                            if mul(q1, mul(q2, inverse(q1))) != q2:
                                totals['order-sensitive lifts'] += 1
                assert exits, (indices, top, used)
    assert min(totals[k] for k in ('bridges', 'infinite-degree tops',
                                   'order-sensitive lifts')) > 0
    print('Infinite-degree padding:', dict(totals), 'uniform length bound', bound)


def check_retained_segments():
    # Test (5) before replacing return probabilities by powers of rho.
    # Keep both coordinates when deleting loops, including stationary projections.
    initial = ((), 0)
    g = Counter({initial: 9})
    for n in (1, 2):
        for seq in product(range(len(STEPS)), repeat=n):
            vertices = trace(seq)
            if len(set(vertices)) == len(vertices):
                g[vertices[-1]] += 2**n * 3**(2-n)  # 9 times z^n at z=2/3
    returns = []
    outside = []
    comparisons = 0
    for length in range(7):
        mass = Counter()
        endpoints = Counter()
        for seq in product(range(len(STEPS)), repeat=length):
            vertices = trace(seq)
            endpoints[vertices[-1]] += 1
            labels = []
            for i, vertex in enumerate(vertices):
                while any(vertices[j] == vertex for j in labels):
                    labels.pop()
                labels.append(i)
            for start in range(len(labels)-1):
                u = labels[start]
                for stop in range(start+1, len(labels)):
                    v = labels[stop]
                    fragment = tuple(seq[j] for j in labels[start:stop])
                    finish, bit = vertices[-1]
                    at_v, bit_v = vertices[v]
                    outside_right = (mul(inverse(finish), at_v), bit ^ bit_v)
                    mass[u, v, fragment] += g[vertices[u]] * g[outside_right]
        returns.append(endpoints[initial])
        outside.append(sum(count * g[x] for x, count in endpoints.items()))
        for (u, v, fragment), weight in mass.items():
            middle = v-u
            d = len(fragment)
            bound = (outside[u] * outside[length-v] *
                     comb(middle, d) * returns[middle-d])
            assert weight <= bound, (length, u, v, fragment, weight, bound)
            comparisons += 1
    print('Exact weighted retained-segment bounds:', comparisons)


if __name__ == '__main__':
    check_infinite_degree_padding()
    check_retained_segments()
    # Preserve the finite checks referenced by section 16 at their usual entry point.
    runpy.run_path(str(Path(__file__).with_name('audit_a_regressions.py')),
                   run_name='__main__')
