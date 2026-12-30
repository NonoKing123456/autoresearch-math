"""Cross-check the proof on drawings directly, without using the join code."""
from itertools import combinations
from pathlib import Path
from random import Random


def crosses(e, f):
    # Deleting the endpoints of e leaves two open arcs. Test membership.
    a, b = e
    x, y = f
    return (x != a and x != b and y != a and y != b
            and ((a < x < b) != (a < y < b)))


def check(n, graph, table):
    partners = {e: set() for e in graph}
    for e, f in combinations(graph, 2):
        if crosses(e, f):
            partners[e].add(f)
            partners[f].add(e)
    if any(len(partners[e]) > 5 for e in graph):
        return False

    P = {}
    complete = {}
    for a, b in combinations(range(n), 2):
        pending = [e for e in graph if crosses((a, b), e)]
        if len(pending) > 5:
            continue
        inside = {e for e in graph if a <= e[0] and e[1] <= b}
        groups = {}
        for e in pending:
            v, = [v for v in e if a < v < b]
            groups.setdefault(v, []).append(partners[e] & inside)
        key = ''.join(str(len(groups[v])) for v in sorted(groups)) or '-'
        addr = 0
        for j, v in enumerate(sorted(groups)):
            group = groups[v]
            assert all(s == group[0] for s in group)
            addr += 6 ** j * len(group[0])
        P[a, b] = table[key][addr]
        complete[a, b] = len(inside)
        count = sum(y > x + 1 for x, y in inside)
        assert 10 * count - 27 * (b - a - 1) <= P[a, b]

    for a, b in P:
        if b == a + 1:
            continue
        splits = [w for w in range(a + 1, b) if (a, w) in P and (w, b) in P]
        assert splits
        for w in splits:
            q = complete[a, b] - complete[a, w] - complete[w, b]
            assert P[a, b] >= P[a, w] + P[w, b] + 10 * q - 27
    assert 10 * len(graph) <= 37 * n - 64
    return True


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so assertions are enabled")
    lines = Path(__file__).with_name("potential.txt").read_text().splitlines()
    table = {row[0]: list(map(int, row[1:])) for row in map(str.split, lines)}
    for n in range(3, 8):
        hull = [(i, i + 1) for i in range(n - 1)] + [(0, n - 1)]
        chords = [e for e in combinations(range(n), 2) if e not in hull]
        best = valid = 0
        for mask in range(1 << len(chords)):
            graph = hull + [e for i, e in enumerate(chords) if mask >> i & 1]
            if check(n, graph, table):
                best = max(best, len(graph))
                valid += 1
        print(n, "vertices,", valid, "feasible with full hull, maximum", best)
    rng = Random(37)
    for n in (8, 10, 12, 16, 24):
        edges = list(combinations(range(n), 2))
        for _ in range(100):
            rng.shuffle(edges)
            graph = []
            deg = {}
            for e in edges:
                if rng.randrange(5) == 0:
                    continue
                hits = [f for f in graph if crosses(e, f)]
                if len(hits) <= 5 and all(deg[f] < 5 for f in hits):
                    graph.append(e)
                    deg[e] = len(hits)
                    for f in hits:
                        deg[f] += 1
            assert check(n, graph, table)
    print("500 additional drawings passed")


if __name__ == "__main__":
    main()
