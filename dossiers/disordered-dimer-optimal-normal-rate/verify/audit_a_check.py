"""Cold audit. Run with python verify/audit_a_check.py (standard library only)."""

from fractions import Fraction as Q
from functools import cache
from heapq import heappop, heappush
from itertools import combinations, product
from math import prod


def four_vertex_graphs():
    """Direct Gibbs sums for all absent/low/unit/high edge assignments on K4."""
    edges = list(combinations(range(4), 2))
    masks = []
    for mask in range(1 << len(edges)):
        vertices = [v for i, edge in enumerate(edges) if mask >> i & 1 for v in edge]
        if len(set(vertices)) == len(vertices):
            masks.append(mask)
    conflicts = [sum(1 << j for j, other in enumerate(edges) if set(edge) & set(other))
                 for edge in edges]
    count = conditional_checks = negative = 0
    for a in product((0, Q(1, 23), 1, 43), repeat=len(edges)):
        active = sum(1 << i for i, value in enumerate(a) if value)
        if not active:
            continue
        count += 1
        weights = {s: prod(a[i] for i in range(len(edges)) if s >> i & 1)
                   for s in masks if not s & ~active}
        z = Q(sum(weights.values()))
        mean = sum(s.bit_count() * w for s, w in weights.items()) / z
        thermal = sum((s.bit_count() - mean)**2 * w for s, w in weights.items()) / z
        response_sum = 0
        for i, value in enumerate(a):
            if not value:
                continue
            present = sum(w for s, w in weights.items() if s >> i & 1) / z
            cov = sum(w * (s.bit_count() - mean) for s, w in weights.items()
                      if s >> i & 1) / z
            response = cov / (present * (1 - present))
            assert abs(response) <= 1
            negative += response < 0
            response_sum += cov
        assert thermal == response_sum

        for matching in weights:
            if not matching:
                continue
            # Compute E[Var(size | outside)] directly from the conditional second moments.
            groups = {}
            for s, w in weights.items():
                moments = groups.setdefault(s & ~matching, [0, 0, 0])
                for power in range(3):
                    moments[power] += w * s.bit_count()**power
            within = sum(t - Q(b*b, c) for c, b, t in groups.values()) / z
            predicted = uncovered = 0
            for i, value in enumerate(a):
                if matching >> i & 1:
                    factor = Q(value, (1 + value)**2)
                    predicted += factor * sum(w for s, w in weights.items()
                                              if not (s & ~matching & conflicts[i])) / z
                    uncovered += factor * sum(w for s, w in weights.items()
                                              if not (s & conflicts[i])) / z
            assert 0 < uncovered <= predicted == within <= thermal
            conditional_checks += 1
    assert negative > 0
    return count, conditional_checks, negative


def path_checks():
    """Verify (8) exactly and (7)'s per-edge propagation using independent Gibbs sums."""
    from math import exp, log

    n = 15
    edges = [(i, i + 1) for i in range(n - 1)] + [(1, 4), (7, 10)]
    neighbors = [[] for _ in range(n)]
    for j, (u, v) in enumerate(edges):
        neighbors[u].append((v, j))
        neighbors[v].append((u, j))
    # K=1, D=3, k=4.  The sharp child log bound is log(4) * 27/64.
    # These parameters exercise the deterministic local estimates alone.
    eps = log(4) * 27/64
    eta = 0.125
    lam = (1 + eta) * exp(2 * eps)
    nontrivial = boundary = far = 0
    for heavy in [(), (5,), (1, 9), (3, 14)]:
        original = tuple(Q(10**12) if j in heavy else Q(1, 1 + j % 3)
                         for j in range(len(edges)))
        good = [all(original[j] <= 1 for _, j in row) for row in neighbors]

        def oracle(activities):
            # Enumerate matchings by excluding or including each edge in sequence.
            @cache
            def moments(allowed, j):
                if j == len(edges):
                    return 1, 0
                u, v = edges[j]
                z, t = moments(allowed, j + 1)
                endpoints = (1 << u) | (1 << v)
                if allowed & endpoints == endpoints:
                    zz, tt = moments(allowed ^ endpoints, j + 1)
                    z += activities[j] * zz
                    t += activities[j] * (tt + zz)
                return z, t

            @cache
            def message(allowed, v):
                z, t = moments(allowed, 0)
                zz, tt = moments(allowed ^ (1 << v), 0)
                return Q(zz, z), Q(t, z) - Q(tt, zz)
            return message

        original_message = oracle(original)
        # Nonnegative shortest-path costs count good internal vertices only.
        costs = []
        for root in range(n):
            dist = [n + 1] * n
            dist[root] = 0
            queue = [(0, root)]
            while queue:
                g, v = heappop(queue)
                if dist[v] != g:
                    continue
                new = g + int(v != root and good[v])
                for u, _ in neighbors[v]:
                    if new < dist[u]:
                        dist[u] = new
                        heappush(queue, (new, u))
            costs.append([min(dist[u], dist[v]) for u, v in edges])

        full = (1 << n) - 1
        for j in range(len(edges)):
            for replacement in [Q(10**30), Q(1, 10**30)]:
                changed = oracle(original[:j] + (replacement,) + original[j+1:])
                for allowed in [full, full ^ (1 << 8)]:
                    for root in range(n):
                        if not (allowed >> root & 1) or costs[root][j] < 4:
                            continue
                        def change(mask, v):
                            x, d = original_message(mask, v)
                            xx, dd = changed(mask, v)
                            ratio = max(xx/x, x/xx)
                            return ratio, min(1.0, log(ratio)) + eta * float(abs(d-dd))

                        x, _ = original_message(allowed, root)
                        subtree = allowed ^ (1 << root)
                        transmitted = 0.0
                        for u, e in neighbors[root]:
                            if subtree >> u & 1:
                                ratio, loss = change(subtree, u)
                                assert ratio**64 <= 4**27
                                far += 1
                                nontrivial += ratio > 1
                                boundary += ratio > 1 and costs[root][j] == 4
                                xu, _ = original_message(subtree, u)
                                transmitted += float(x * original[e] * xu) * loss
                        _, observed = change(allowed, root)
                        assert observed <= lam * transmitted + 2e-14
    assert boundary > 0 and nontrivial > boundary
    return far, nontrivial, boundary


if __name__ == "__main__":
    graphs, conditionings, negative = four_vertex_graphs()
    print(f"{graphs} edge assignments, {conditionings} matching conditionings, "
          f"{negative} negative responses (exact).")
    far, nontrivial, boundary = path_checks()
    print(f"{far} exact child ratio checks, {nontrivial} changed, "
          f"{boundary} changed at exactly k good internal vertices. Local propagation passed.")
