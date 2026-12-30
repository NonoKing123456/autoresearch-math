"""Cold audit. Run with python verify/audit_a_check.py (standard library)."""

from collections import deque
from functools import cache
from itertools import combinations, product


ALPHABET = '0EPT'
# Each star independently represents zero or more copies of P.
PATTERNS = ('*', '0*', 'E*', '*0', '*E', '*TET*')


def bound(n):
    return n * n // 2 - 2 * n


def word_graph(word):
    """Return bit neighborhoods in the actual circular order, hub first."""
    adj = [0] * (len(word) + 2 + sum(c in 'PT' for c in word))

    def join(u, v):
        adj[u] |= 1 << v
        adj[v] |= 1 << u

    left = 1
    join(0, left)
    for c in word:
        right = left + 1 + (c in 'PT')
        join(0, right)
        if c in 'ET':
            join(left, right)
        if c in 'PT':
            join(left, left + 1)
            join(left + 1, right)
        left = right
    return adj


def path_masks(adj):
    for vertices in combinations(range(len(adj)), 4):
        mask = sum(1 << v for v in vertices)
        degrees = sorted((adj[v] & mask).bit_count() for v in vertices)
        if degrees == [1, 1, 2, 2]:
            yield mask


@cache
def measured_defect(word):
    adj = word_graph(word)
    t = sum(c in '0E' for c in word)
    return bound(len(adj)) - sum(1 for _ in path_masks(adj)) - t * t // 2 + t


def closure(states):
    result = set(states)
    for pattern, pos in states:
        if pattern[pos:pos + 1] == '*':
            result.add((pattern, pos + 1))
    return frozenset(result)


@cache
def advance(states, letter):
    after = set()
    for pattern, pos in states:
        token = pattern[pos:pos + 1]
        if token == letter:
            after.add((pattern, pos + 1))
        if token == '*' and letter == 'P':
            after.add((pattern, pos))
    return closure(after)


def check_word_language():
    # By the two/three-gap decomposition, after removing the global term
    # the increment depends only on the last two letters and the new one.
    # Measure each increment on actual graphs, without the proof's p/e/g.
    pairs = [''.join(p) for p in product(ALPHABET, repeat=2)]
    increment = {(p, c): measured_defect(p + c) - measured_defect(p)
                 for p in pairs for c in ALPHABET}
    for letters in product(ALPHABET, repeat=5):
        word = ''.join(letters)
        predicted = measured_defect(word[:2]) + sum(
            increment[word[i-2:i], word[i]] for i in range(2, len(word)))
        assert predicted == measured_defect(word), word

    # Shortest-path potentials turn every increment nonnegative. Check
    # every edge explicitly, so a negative cycle cannot pass undetected.
    floor = {p: measured_defect(p) for p in pairs}
    for _ in range(len(pairs) - 1):
        for (p, c), cost in increment.items():
            end = p[1] + c
            floor[end] = min(floor[end], floor[p] + cost)
    reduced = {(p, c): floor[p] + cost - floor[p[1] + c]
               for (p, c), cost in increment.items()}
    assert min(floor.values()) >= 0 and min(reduced.values()) >= 0

    # Track defect minus floor, capped at 2. A larger value cannot
    # participate in equality, even when t=1 makes the target defect 1.
    start = closure({(pattern, 0) for pattern in PATTERNS})
    queue = deque()
    for p in pairs:
        state = advance(advance(start, p[0]), p[1])
        queue.append((p, sum(c in '0E' for c in p),
                      min(2, measured_defect(p) - floor[p]), state))
    seen = set()
    while queue:
        node = queue.popleft()
        if node in seen:
            continue
        seen.add(node)
        p, t, excess, state = node
        for c in ALPHABET:
            end = p[1] + c
            next_t = min(3, t + (c in '0E'))
            next_excess = min(2, excess + reduced[p, c])
            next_state = advance(state, c)
            accepts = any(pos == len(pattern) for pattern, pos in next_state)
            # Every tested edge ends at a word of length at least three.
            # t*t//2-t is increasing from t=3 and strictly positive there.
            gap = next_t * next_t // 2 - next_t + floor[end] + next_excess
            assert gap >= 0 and (gap == 0) == accepts, (node, c, gap)
            queue.append((end, next_t, next_excess, next_state))
    print(f'Word recurrence and equality language agree on all {len(seen)} reachable states.')


def check_one_vertex_extensions():
    # Insert a vertex into every slot of the circular order. Enumerate
    # every subset of the vertices visible from that slot, including none.
    # The induced paths gained are exactly the ones using the new vertex.
    tested = 0
    types = [0, 0, 0]  # lost paths with hub internal, endpoint, or absent
    for word in ('PPPP', '0PPPP', 'PPPPE', 'TETPP', 'PTETP', 'ET0T', 'T0ET'):
        adj = word_graph(word)
        n = len(adj)
        edges = [(u, v) for u, v in combinations(range(n), 2) if adj[u] >> v & 1]
        for slot in range(1, n + 1):
            visible = []
            for v in range(1, n):  # leave h nonadjacent to the new vertex
                # Double coordinates put the inserted point between vertices.
                a, b = sorted((2 * slot - 1, 2 * v))
                if all(v in (u, w) or (a < 2*u < b) == (a < 2*w < b)
                       for u, w in edges):
                    visible.append(v)
            for subset in range(1 << len(visible)):
                neighbors = sum(1 << v for i, v in enumerate(visible) if subset >> i & 1)
                if (neighbors & adj[0]).bit_count() > 1:
                    continue  # would be good, leaving Q empty
                extended = [row | (((neighbors >> v) & 1) << n)
                            for v, row in enumerate(adj)] + [neighbors]
                losses = [0, 0, 0]
                for mask in path_masks(extended):
                    if mask >> n:
                        hub_degree = (extended[0] & mask).bit_count() if mask & 1 else 0
                        losses[2 - hub_degree] += 1
                assert losses[0] <= adj[0].bit_count() and losses[1] <= 12
                assert losses[2] <= 32768
                types = [a + b for a, b in zip(types, losses)]
                tested += 1
    assert all(types)
    print(f'All three deletion estimates hold for {tested} single-vertex insertions.')


def check_cutoff():
    for q in (0, 1, 2, 3, 10, 101, 10**12):
        for extra in range(10):
            n = max(200, 10**6 * q) + extra
            m = 3*n // 5  # largest allowed m maximizes the error term
            gain = bound(n) - bound(n-q) - (m*q + 12*q + 32768*q*q)
            assert 4*gain >= n*q
    print('Exact deletion arithmetic agrees at both parities of the cutoff.')


if __name__ == '__main__':
    check_word_language()
    check_one_vertex_extensions()
    check_cutoff()
