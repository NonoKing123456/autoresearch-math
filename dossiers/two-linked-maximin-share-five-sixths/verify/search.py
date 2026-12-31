"""Random search for violations of Theorem 2's sufficient condition."""
from collections import Counter
from random import Random

from test_paths import check


def regular_graph(rng, n, degree):
    """Pair remaining stubs, rejecting invalid partners and restarting if stuck.

    The sampler is for stress testing. It need not be uniform.
    """
    assert 0 < degree < n and n * degree % 2 == 0
    while True:
        stubs = list(range(n)) * degree
        g = [0] * n
        while stubs:
            i = stubs.pop()
            for _ in range(10):
                k = rng.randrange(len(stubs))
                j = stubs[k]
                if i != j and not g[i] & (1 << j):
                    stubs[k] = stubs[-1]
                    stubs.pop()
                    g[i] |= 1 << j
                    g[j] |= 1 << i
                    break
            else:
                break
        else:
            assert all(row.bit_count() == degree for row in g)
            return g


def search(trials=30000):
    rng = Random(3)
    counts = Counter()
    for _ in range(trials):
        n = rng.choice([8, 9, 10])
        degree = rng.choice([3, 4]) if n % 2 == 0 else 4
        g = regular_graph(rng, n, degree)
        if rng.random() < 0.5:
            for _ in range(5):
                i, j = rng.sample(range(n), 2)
                g[i] |= 1 << j
                g[j] |= 1 << i
        if check(g):
            counts[n] += 1
    print("2-linked samples passing by order (duplicates possible)", dict(sorted(counts.items())))


if __name__ == "__main__":
    search()
