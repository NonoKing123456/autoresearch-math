"""Exact deletion, derivative, partition coupling, and displacement checks.

The second configuration is sampled independently. Its surviving cluster is
found by searching the induced complement, including when deletion cuts off
vertices outside the deleted set. All probabilities use rational arithmetic.
"""

from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations, product
from math import factorial


def cluster(neighbors, root, forbidden=0):
    seen = (1 << root) & ~forbidden
    front = seen
    while front:
        bit = front & -front
        front ^= bit
        new = neighbors[bit.bit_length() - 1] & ~(seen | forbidden)
        seen |= new
        front |= new
    return seen


def configurations(n, steps, p):
    edges = sorted({tuple(sorted((v, (v + h) % n))) for v in range(n) for h in steps})
    for mask in range(1 << len(edges)):
        neighbors = [0] * n
        for i, (v, w) in enumerate(edges):
            if mask & (1 << i):
                neighbors[v] |= 1 << w
                neighbors[w] |= 1 << v
        count = mask.bit_count()
        weight = p.numerator**count * (p.denominator - p.numerator)**(len(edges) - count)
        yield neighbors, weight


def convolve(left, right):
    n = len(left)
    return [sum(left[i] * right[(j - i) % n] for i in range(n)) for j in range(n)]


def check_variance_drift(n, steps, p, samples, roots, total, s, square):
    """Compare derivatives of the Bernoulli law with fresh exterior expectations."""
    directions = sorted({h % n for step in steps for h in (step, -step)})
    degree = len(directions)
    edges = n * degree // 2
    first = second = 0
    exterior_total = Counter()
    for neighbors, weight in samples:
        opened = sum(row.bit_count() for row in neighbors) // 2
        # Two derivatives in t = -degree * log(1-p).
        score = (opened / p - edges) / degree
        score_derivative = -opened * (1 - p) / (degree**2 * p**2)
        rooted_mass = cluster(neighbors, 0).bit_count()
        first += weight * rooted_mass * score
        second += weight * rooted_mass * (score**2 + score_derivative)
        for deleted in roots:
            for root in range(n):
                if not deleted & (1 << root):
                    exterior_total[deleted, root] += (
                        weight * cluster(neighbors, root, forbidden=deleted).bit_count()
                    )

    rate = first / (total * s**2)
    rate_derivative = second / (total * s**2) - 2 * s * rate**2
    contact_mean = variance = 0
    for deleted, weight in roots.items():
        mass = deleted.bit_count()
        weighted_exterior = sum(
            exterior_total[deleted, (u + direction) % n]
            for u in range(n) if deleted & (1 << u)
            for direction in directions
        )
        contact = Fraction(weighted_exterior, degree * total * mass) / s
        tilt = Fraction(weight * mass, total) / s
        contact_mean += tilt * contact
        variance += tilt * (contact - rate)**2
    if contact_mean != rate or variance <= 0:
        raise AssertionError(("contact mean or degenerate variance", n, p, rate, contact_mean, variance))
    deficit = 2 * s * variance - rate_derivative
    if not 0 <= deficit <= 3 * square:
        raise AssertionError(("susceptibility drift (13) and section 8", n, p, deficit, square))


def check(n, steps, p):
    samples = list(configurations(n, steps, p))
    total = sum(weight for _, weight in samples)
    roots = Counter()
    for neighbors, weight in samples:
        roots[cluster(neighbors, 0)] += weight
    tau = [Fraction(sum(w for a, w in roots.items() if a & (1 << v)), total)
           for v in range(n)]
    s = sum(tau)
    bubble = convolve(tau, tau)
    triangle = convolve(bubble, tau)
    square = sum(value**2 for value in bubble)
    check_variance_drift(n, steps, p, samples, roots, total, s, square)
    cuts = 0
    for z in range(1, n):
        deletion_loss = survivor_loss = 0
        observed_pairs = Counter()
        independent_pairs = Counter()
        for neighbors, weight in samples:
            a = cluster(neighbors, 0)
            b = cluster(neighbors, z)
            if a != b:
                # H records both rooted vertex sets, a stricter identity than for averages.
                observed_pairs[a, b] += weight * total * a.bit_count() * b.bit_count()
            for deleted, first_weight in roots.items():
                kept = cluster(neighbors, z, forbidden=deleted)
                lost = b.bit_count() - kept.bit_count()
                tilt_weight = first_weight * weight * deleted.bit_count()
                deletion_loss += tilt_weight * lost
                survivor_loss += tilt_weight * kept.bit_count() * lost
                if kept:
                    independent_pairs[deleted, kept] += tilt_weight * kept.bit_count()
                    if b & ~deleted & ~kept:
                        cuts += 1
        if observed_pairs != independent_pairs:
            raise AssertionError(("rooted deletion identity (15)", n, p, z))
        if Fraction(deletion_loss, total**2) > s**2 * triangle[z]:
            raise AssertionError(("independent pair loss (9)", n, p, z))
        if Fraction(survivor_loss, total**2) / s > s**2 * square:
            raise AssertionError(("surviving times lost (16)", n, p, z))
    if not cuts:
        raise AssertionError("no surviving cluster suffered a disconnection beyond the deletion")
    print(f"n={n} steps={steps} p={p} roots={n-1} genuine cut cases={cuts} "
          "deletion, contact mean, and two-sided variance drift OK")


def check_coupled_generator():
    """Apply (88)'s joint clocks to every pair of partitions of four atoms."""
    weights = (1, 2, 3, 5)
    atom_pairs = list(combinations(range(len(weights)), 2))
    partitions = [()]
    for _ in weights:
        partitions = [labels + (block,) for labels in partitions
                      for block in range(max(labels, default=-1) + 2)]

    def merged(labels, i, j):
        return tuple(labels[i] if label == labels[j] else label for label in labels)

    def disagreement(left, right):
        return sum(2 * weights[i] * weights[j] for i, j in atom_pairs
                   if (left[i] == left[j]) != (right[i] == right[j]))

    def squared_norm(labels):
        return sum(w * v for i, w in enumerate(weights) for j, v in enumerate(weights)
                   if labels[i] == labels[j])

    # A true joining rate of seven per crossing edge of the cycle covers
    # zero contact, excess contact, and contact below the product rate.
    cycle = [(0, 1), (1, 2), (2, 3), (3, 0)]
    for left, right in product(partitions, repeat=2):
        error = disagreement(left, right)
        drift = forcing = 0
        for i, j in atom_pairs:
            left_after, right_after = merged(left, i, j), merged(right, i, j)
            base = weights[i] * weights[j]
            true_share = base
            if left[i] != left[j]:
                a, b = left[i], left[j]
                mass_a = sum(w for label, w in zip(left, weights) if label == a)
                mass_b = sum(w for label, w in zip(left, weights) if label == b)
                rate = 7 * sum({left[u], left[v]} == {a, b} for u, v in cycle)
                true_share = Fraction(base * rate, mass_a * mass_b)
                forcing += 2 * base * abs(rate - mass_a * mass_b)
            both = min(base, true_share)
            drift += both * (disagreement(left_after, right_after) - error)
            drift += (base - both) * (disagreement(left, right_after) - error)
            drift += (true_share - both) * (disagreement(left_after, right) - error)
        bound = 2 * (squared_norm(left) + squared_norm(right)) * error + forcing
        if drift > bound or (left == right and drift != forcing):
            raise AssertionError(("coupled generator (88)", left, right, drift, forcing, bound))
    print(f"coupled generator (88): {len(partitions)**2} ordered partition pairs OK")


def check_short_displacements(n, steps, p):
    """Audit the variance bound (111) and the fresh-exterior step after (114)."""
    sites = range(n)
    samples = list(configurations(n, steps, p))
    total = sum(weight for _, weight in samples)
    directions = sorted({h % n for step in steps for h in (step, -step)})
    partition_laws = {}

    def partition_law(deleted):
        if deleted not in partition_laws:
            law = Counter()
            for neighbors, weight in samples:
                blocks = tuple(cluster(neighbors, u, deleted) for u in sites)
                law[blocks] += weight
            partition_laws[deleted] = law
        return partition_laws[deleted]

    full = partition_law(0)
    tau = [Fraction(sum(wt for b, wt in full.items() if b[0] == b[u]), total)
           for u in sites]
    bubble = convolve(tau, tau)
    increases = decreases = zero_shared = one_shared = two_shared = 0
    for w in range(1, n):
        events = [(u, (u + e) % n, (u + z) % n, (u + z + w) % n)
                  for u in sites for e in directions for z in (-1, 0, 1)]

        def event_union(blocks, event):
            root, other, tail, head = event
            a, b = blocks[root], blocks[other]
            if a and b and a != b and blocks[tail] == a and blocks[head] == b:
                return a | b
            return 0

        def event_masses(deleted):
            return [sum(weight for blocks, weight in partition_law(deleted).items()
                        if event_union(blocks, event)) for event in events]

        # Direct variance of the raw count. Clearing S from (111) gives 2V.
        pair_count_second = direct_zero = 0
        weighted_unions = Counter()
        for blocks, weight in full.items():
            connected = sum(blocks[u] == blocks[(u + w) % n] for u in sites)
            pair_count_second += weight * connected**2
            unions = Counter(event_union(blocks, event) for event in events)
            unions.pop(0, None)
            for first, count in unions.items():
                weighted_unions[first] += weight * count
                for second, other_count in unions.items():
                    ordered = weight * count * other_count
                    if first == second:
                        two_shared += ordered
                    elif first & second:
                        one_shared += ordered
                    else:
                        direct_zero += ordered
        variance = Fraction(pair_count_second, total) - (n * tau[w])**2
        bound = 2 * n * sum(tau[x] * bubble[(x + w) % n]**2 for x in sites)
        if not 0 <= variance <= bound:
            raise AssertionError(("improved variance (111)", n, steps, p, w, variance, bound))

        # Compare ordered event pairs counted in a single configuration with
        # the independently resampled complement of the first event's blocks.
        exterior_zero = sum(mass * sum(event_masses(deleted))
                            for deleted, mass in weighted_unions.items())
        if total * direct_zero != exterior_zero:
            raise AssertionError(("zero shared clusters after (114)", n, steps, p, w))
        zero_shared += direct_zero

        # For a nonrequired deleted site the distinctness test can gain mass.
        # Record both directions of change among events whose four sites survive.
        original = event_masses(0)
        for v in sites:
            after = event_masses(1 << v)
            for idx, event in enumerate(events):
                if v not in event:
                    increases += after[idx] > original[idx]
                    decreases += after[idx] < original[idx]
    if not all((zero_shared, one_shared, two_shared)):
        raise AssertionError(("missing cluster overlap case", n, p,
                              zero_shared, one_shared, two_shared))
    print(f"n={n} steps={steps} p={p} displacements={n-1}: (111) and the "
          f"zero-shared-cluster identity OK, one-site deletion raised {increases} "
          f"and lowered {decreases} event probabilities with all endpoints retained")
    return increases, decreases


def check_small_cluster_history(n, edges):
    """Test (115b) using exact probabilities of all ordered opening histories.

    The first root is 0. Check every other root, both endpoints (including
    coincidences), and every nontrivial strict size cap. The terminal graph
    alone does not determine the event on the left of (115b).
    """
    m = len(edges)
    parts = []
    for mask in range(1 << m):
        neighbors = [0] * n
        for i, (a, b) in enumerate(edges):
            if mask & (1 << i):
                neighbors[a] |= 1 << b
                neighbors[b] |= 1 << a
        parts.append([cluster(neighbors, u) for u in range(n)])

    densities = (Fraction(1, 5), Fraction(1, 2), Fraction(4, 5))
    # Conditional on the k-edge terminal set, its k! orders are equiprobable.
    # Accumulate counts by k, then weight each ordered prefix exactly once.
    history_count = 0
    for cap in range(2, n + 1):
        first_reached = [Counter() for _ in range(m + 1)]
        simultaneous = [Counter() for _ in range(m + 1)]
        intermediate_only = 0
        for k in range(m + 1):
            for order in permutations(range(m), k):
                seen = 0
                small = 0
                ever = set()
                for step in (None, *order):
                    if step is not None:
                        seen |= 1 << step
                    blocks = parts[seen]
                    at_this_time = set()
                    if blocks[0].bit_count() < cap:
                        small |= blocks[0]
                        for x, v, y in product(range(n), repeat=3):
                            if (blocks[0] & (1 << x) and blocks[0] != blocks[v]
                                    and blocks[v] & (1 << y)):
                                at_this_time.add((x, v, y))
                    ever.update(at_this_time)
                first_reached[k].update(x for x in range(n) if small & (1 << x))
                simultaneous[k].update(ever)
                intermediate_only += sum(x != 0 and y != v
                                         for x, v, y in ever - at_this_time)
                if cap == 2:
                    history_count += 1
        for p in densities:
            weights = [p**k * (1-p)**(m-k) / factorial(k) for k in range(m+1)]
            law = [p**i.bit_count() * (1-p)**(m-i.bit_count()) for i in range(1 << m)]
            tau = {(v, y): sum(w for w, b in zip(law, parts) if b[v] == b[y])
                   for v, y in product(range(n), repeat=2)}
            for x in range(n):
                f = sum(w * table[x] for w, table in zip(weights, first_reached))
                for v, y in product(range(n), repeat=2):
                    lhs = sum(w * table[x, v, y] for w, table in zip(weights, simultaneous))
                    if lhs > f * tau[v, y]:
                        raise AssertionError(("(115b)", p, cap, x, v, y, lhs, f * tau[v, y]))
        if cap >= 3 and not intermediate_only:
            raise AssertionError("no nontrivial simultaneous connection lost before the endpoint")
    print(f"(115b): {history_count} ordered histories, {n-1} size caps, "
          f"{n**3} endpoint triples, {len(densities)} exact densities OK")


if __name__ == "__main__":
    deletion_changes = []
    for (n, steps), p in product([(6, (1,)), (5, (1, 2))],
                                 [Fraction(1, 5), Fraction(1, 2), Fraction(4, 5)]):
        check(n, steps, p)
        deletion_changes.append(check_short_displacements(n, steps, p))
    if not all(any(counts) for counts in zip(*deletion_changes)):
        raise AssertionError("suite must exercise both signs of deletion")
    check_coupled_generator()
    check_small_cluster_history(5, [(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (0, 2)])
