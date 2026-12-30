"""Exhaustive labeled construction histories for small triangle-free cubic roots."""
from itertools import combinations


def verify(n):
    adj = [set() for _ in range(n)]
    counts = [0] * 4

    def closes(v, left):
        if not left:
            return 0 in adj[v]
        return any(closes(w, left - {w}) for w in adj[v] & left)

    def leaf():
        counts[0] += 1
        rest = set(range(1, n))
        if closes(0, rest):
            counts[1] += 1
        elif any(closes(0, rest - {u}) for u in rest):
            counts[2] += 1
        else:
            # Only rejected cases need a cut witness.
            for size in range(2, n // 2 + 1):
                for shore in combinations(range(n), size):
                    if sum(len(adj[v].difference(shore)) for v in shore) < 4:
                        counts[3] += 1
                        return
            raise AssertionError([sorted(a) for a in adj])

    def grow(v, m):
        while v < m and len(adj[v]) == 3:
            v += 1
        if v == m:
            if m == n:
                leaf()
            return
        need = 3 - len(adj[v])
        options = [w for w in range(v + 1, m) if len(adj[w]) < 3
                   and w not in adj[v] and adj[v].isdisjoint(adj[w])]
        for r in range(max(0, need - (n - m)), min(need, len(options)) + 1):
            for old in combinations(options, r):
                if any(b in adj[a] for a, b in combinations(old, 2)):
                    continue
                end = m + need - r
                chosen = old + tuple(range(m, end))
                for w in chosen:
                    adj[v].add(w)
                    adj[w].add(v)
                grow(v + 1, end)
                for w in chosen:
                    adj[v].remove(w)
                    adj[w].remove(v)

    grow(0, 1)
    if not counts[0] or counts[0] != sum(counts[1:]):
        raise AssertionError(counts)
    print(n, *counts, flush=True)


if __name__ == "__main__":
    for order in (10, 12, 14):
        verify(order)
