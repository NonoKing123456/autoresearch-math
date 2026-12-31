"""Independent finite tests for Sections 7-9, standard library only."""
from collections import Counter
from itertools import combinations, permutations, product
from random import Random


def hub_words():
    # Capital letters give nonhub types. Lowercase letters are actual hubs.
    neighbors = dict(A="xz", B="zy", C="yt", U="x", V="y", W="t", R="z", S="xt")
    for size in range(2, 5):
        for slots in combinations(range(7), size):
            if slots[0] != 0:
                continue
            for names in permutations("xzyt", size):
                hubs = dict(zip(slots, names))
                if set(names) == set("xt"):
                    continue
                if "x" in names and "t" in names:
                    if (slots[names.index("x")] - slots[names.index("t")]) % 7 not in (1, 6):
                        continue
                entries = []
                for i in range(7):
                    touching = {h for k, h in hubs.items() if (k-i) % 7 in (1, 6)}
                    entries.append([hubs[i]] if i in hubs else [
                        v for v, adj in neighbors.items() if set(adj) & set(names) == touching
                    ])
                for word in product(*entries):
                    yield "".join(word)


def constant_edges(a, b):
    # At most constantly many edges of these types in Section 7.2.
    return (a != b and "B" in (a, b) or
            a in "UVC" and b in "WRA" or b in "UVC" and a in "WRA" or
            a == "S" and b in "UW" or b == "S" and a in "UW")


def cheap(word):
    # Certify O(n(d+1)) using the edge bounds alone. Each choice below
    # covers a set of positions. Two O(d+1) choices also suffice.
    free, small, large = set(), [], []
    vertices = {i for i, c in enumerate(word) if c.isupper()}
    links = []
    for i in vertices:
        a = word[i]
        if a == "S":
            free.add(i)
        (large if a in "ABC" else small).append({i})
        j = (i+1) % 7
        if j not in vertices:
            continue
        b = word[j]
        if constant_edges(a, b):
            free.update((i, j))
        if a != b:
            small.append({i, j})
        if any(a in g and b in g for g in ("USW", "VC", "RA", "B")):
            links.append((i, j))

    def close(fixed):
        for _ in range(7):
            for i, j in links:
                if i in fixed or j in fixed:
                    fixed.update((i, j))
        return fixed

    return any(close(free | u | v) == vertices
               for u in large + small + [set()] for v in small + [set()])


def check_words():
    counts = Counter()
    for word in hub_words():
        # The three two-edge bundle gaps.
        doubled = word * 2
        gaps = sum(g in doubled or g[::-1] in doubled for g in ("xAz", "zBy", "yCt"))
        if gaps >= 2:
            counts["principal"] += 1
            continue
        if cheap(word):
            counts["error"] += 1
            continue
        # Exceptional orders with two specified edges, in either direction.
        templates = [
            ["x", "US", "VC", "W", "R", "z", "A"],
            ["t", "WS", "RA", "U", "V", "y", "C"],
            ["y", "VC", "US", "WS", "RA", "z", "B"],
        ]
        hits = [t for t in templates if any(
            all(a in b for a, b in zip(w[k:k+7], t))
            for w in (doubled, doubled[::-1]) for k in range(7))]
        assert len(hits) == 1, word
        counts["two specified edges"] += 1
    assert len(counts) == 3
    print("Hub words (including repetitions by symmetry)", dict(counts))
    for a, b, c, p, q in product(range(1, 11), repeat=5):
        score = a*b*c + a*b*p + b*c*q + max(a, b, c)*p*q
        assert 27*score <= (a+b+c+p+q)**3


def drawing(rng):
    # Construct only the subgraphs relevant to the paths in Section 8.3.
    # x,y and their spokes are implicit. Use disjoint integer labels.
    z = 0
    A, B = list(range(1, 6)), list(range(6, 11))
    X, Y, edges = [11], [100], [(11, 100)]
    for _ in range(rng.randrange(1, 32)):
        step = rng.choice((1, 2, 3))
        if step & 1:
            X.append(X[-1]+1)
        if step & 2:
            Y.append(Y[-1]+1)
        edges.append((X[-1], Y[-1]))
    G = {i: set() for i in [z]+A+B+X+Y}
    extras = []

    def edge(u, v):
        G[u].add(v)
        G[v].add(u)

    def fresh():
        u = 200 + len(extras)
        G[u] = set()
        extras.append(u)
        return u

    for a in A+B:
        edge(z, a)
    for u, v in edges:
        edge(u, v)
    for side in (X, Y, A, B):
        for u, v in zip(side, side[1:]):
            if rng.randrange(2):
                edge(u, v)
            elif rng.randrange(4) == 0:
                w = fresh()
                edge(u, w)
                edge(v, w)
    # Triangulate the pentagon left after cutting off x,y on each end.
    # Vertices of R here see neither x nor y, so classes remain exact.
    for k in (0, -1):
        cycle = [z, A[k], X[k], Y[k], B[k]]
        edge(A[k], X[k])
        edge(B[k], Y[k])
        faces = [cycle]
        for _ in range(rng.randrange(1, 28)):
            j = rng.randrange(len(faces))
            face = faces.pop(j)
            w = fresh()
            for u, v in zip(face, face[1:]+face[:1]):
                edge(w, u)
                faces.append([u, v, w])
        # Delete some edges, retaining all spokes at z into A,B and T.
        for u in cycle+extras:
            for v in list(G[u]):
                if (u in extras or v in extras) and rng.randrange(9) == 0:
                    G[u].remove(v)
                    G[v].remove(u)
    return G, z, A, B, X, Y, extras


def sharp_fan(r):
    # Each new vertex joins z to the first Y. The second Y has positive
    # excess degree, and both extreme B vertices give a further path.
    z = 0
    A, B = list(range(1, 6)), list(range(6, 11))
    X, Y = [11, 12, 13, 14], [15, 16, 17]
    R = list(range(18, 18+r))
    graph = {i: set() for i in range(18+r)}
    for path in ([15, 11, 16, 12], [13, 16, 14, 17], [6, 15, 16, 17, 10],
                 *( [z, v] for v in A+B ), *( [z, v, 15] for v in R )):
        for u, v in zip(path, path[1:]):
            graph[u].add(v)
            graph[v].add(u)
    return graph, z, A, B, X, Y, R


def check_paths():
    rng = Random(1077)
    largest = -1000
    for test in range(2050):
        graph, z, A, B, X, Y, R = drawing(rng) if test < 2000 else sharp_fan(test-2000)
        r = len(R)
        total = 0
        for side, opposite, bundle in ((X, Y, A), (Y, X, B)):
            keep = set([z]+bundle+side+R)

            def paths(i, j):
                if i in graph[j]:
                    return 0
                return sum(len(graph[u] & keep & (graph[j] - graph[i]))
                           for u in keep & (graph[i] - graph[j]))

            for i, j in combinations(range(len(side)), 2):
                count = paths(side[i], side[j])
                assert count <= r+1 and (count == 0 or j-i <= 3)
            towards = [paths(z, i) for i in side]
            assert sum(towards) <= r+2 and not any(towards[2:-2])
            if test >= 2000 and side == Y:
                assert towards == [0, r+2, 0]
            total += sum(c for i, c in zip(side, towards)
                         if len(graph[i].intersection(opposite)) > 1)
        assert total <= r+12
        largest = max(largest, total-r)
    print("2050 plane drawings checked, largest combined positive count minus r", largest)


if __name__ == "__main__":
    check_words()
    check_paths()
