"""Independent exact ARW audit. Run with python -I -S -B -O verify/audit_a_check.py.

Compute absorption by conditioning on the next effective particle-clock event.
A second experiment forces an entire first-return path and then releases the
visited sites. All laws below are calculated from the dynamics.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import permutations, product
from math import gcd, lcm, prod


def require(condition, detail):
    if not condition:
        raise ArithmeticError(detail)


def mask(state):
    return sum(1 << i for i, count in enumerate(state) if count)


def add(state, dest):
    if dest is None:
        return state
    changed = list(state)
    changed[dest] = abs(changed[dest]) + 1
    return tuple(changed)


def exact_solve(matrix, rhs):
    """Integer-preserving forward elimination, with one column per outcome."""
    n = len(matrix)
    rows = []
    for left, right in zip(matrix, rhs):
        values = left + right
        scale = lcm(*(v.denominator for v in values))
        rows.append([int(v * scale) for v in values])
    for j in range(n):
        pivot = next(i for i in range(j, n) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        for i in range(j + 1, n):
            if rows[i][j]:
                common = gcd(rows[j][j], rows[i][j])
                a, b = rows[j][j] // common, rows[i][j] // common
                tail = [a*x - b*y for x, y in zip(rows[i][j+1:], rows[j][j+1:])]
                divisor = gcd(*tail) or 1
                rows[i][j:] = [0] + [v // divisor for v in tail]
    result = [None] * n
    for i in reversed(range(n)):
        residual = rows[i][n:]
        for j in range(i + 1, n):
            if rows[i][j]:
                residual = [v - rows[i][j]*x for v, x in zip(residual, result[j])]
        result[i] = [Q(v, rows[i][i]) for v in residual]
    return result


def det(block):
    total = 0
    for perm in permutations(range(len(block))):
        swaps = sum(a > b for i, a in enumerate(perm) for b in perm[i+1:])
        total += (-1)**swaps * prod(block[i][j] for i, j in enumerate(perm))
    return total


class Experiment:
    def __init__(self, vertices, rate):
        dim = len(vertices[0])
        self.degree = 2 * dim
        self.n = len(vertices)
        self.rate = rate
        self.dests = []
        lookup = {point: i for i, point in enumerate(vertices)}
        for point in vertices:
            steps = []
            for axis, sign in product(range(dim), (-1, 1)):
                neighbor = list(point)
                neighbor[axis] += sign
                steps.append(lookup.get(tuple(neighbor)))
            self.dests.append(steps)
        self.P = [[Q(steps.count(j), self.degree) for j in range(self.n)]
                  for steps in self.dests]

    def rates(self, state, reserves):
        out = Counter()
        for i, count in enumerate(state):
            if count <= 0 or (count == 1 and i in reserves):
                continue
            if count == 1:
                out[state[:i] + (-1,) + state[i+1:]] += self.rate * self.degree
            departed = state[:i] + (count - 1,) + state[i+1:]
            for dest in self.dests[i]:
                out[add(departed, dest)] += count
        return out

    def absorb(self, roots, reserves):
        pending = list(roots)
        edges, laws = {}, {}
        layers = defaultdict(list)
        while pending:
            state = pending.pop()
            if state in edges or state in laws:
                continue
            transitions = self.rates(state, reserves)
            if transitions:
                edges[state] = transitions
                layers[sum(map(abs, state))].append(state)
                pending.extend(transitions)
            else:
                laws[state] = [int(h == mask(state)) for h in range(1 << self.n)]
        for mass in sorted(layers):
            states = layers[mass]
            idx = {s: i for i, s in enumerate(states)}
            matrix = [[0] * len(states) for s in states]
            rhs = [[0] * (1 << self.n) for s in states]
            for i, state in enumerate(states):
                matrix[i][i] = sum(edges[state].values())
                for other, weight in edges[state].items():
                    if other in idx:
                        matrix[i][idx[other]] -= weight
                    else:
                        rhs[i] = [v + weight*w for v, w in zip(rhs[i], laws[other])]
            for state, row in zip(states, exact_solve(matrix, rhs)):
                require(min(row) >= 0 and sum(row) == 1, ("absorption", state))
                laws[state] = row
        return laws

    def return_weight(self, x, active):
        # Boundary value 1 at x, discount once on departing any intermediate site.
        p = self.rate / (1 + self.rate)
        rest = sorted(active - {x})
        equations = [[int(i == j)-p*self.P[i][j] for j in rest] for i in rest]
        hits = exact_solve(equations, [[p*self.P[i][x]] for i in rest])
        return sum(self.P[x][i]*hit[0] for i, hit in zip(rest, hits))


def audit(vertices, rate, x, reserves, mixed, paths=()):
    walk = Experiment(vertices, rate)
    n = walk.n
    indices = range(n)
    bit, full = 1 << x, (1 << n) - 1
    fixed = reserves | {x}
    p = rate / (1 + rate)
    filled = (1,) * n
    inputs = {mixed, filled}
    outside = [h for h in range(full + 1) if not h & bit
               and all(h & (1 << i) for i in reserves)]

    def pattern(h):
        return tuple(0 if not h & (1 << i) else (1 if i in fixed else -1)
                     for i in indices)

    dispatch = {h: [add(pattern(h), j) for j in walk.dests[x]] for h in outside}
    frozen_roots = inputs.union(state for row in dispatch.values() for state in row)
    # Force jumps explicitly, including the departure from x and all revisits.
    replay = {}
    for path in paths:
        require(path[0] == path[-1] == x and x not in path[1:-1], ("first return", path))
        for h in outside:
            state = list(pattern(h | bit))
            for k, (src, dest) in enumerate(zip(path, path[1:])):
                require(dest in walk.dests[src], ("illegal edge", path))
                if (k and state[src] < 2) or (dest != x and not state[dest]):
                    break
                state[src] -= 1
                state[dest] = abs(state[dest]) + 1
            else:
                replay[path, h] = tuple(state)
                frozen_roots.add(tuple(state))

    frozen = walk.absorb(frozen_roots, fixed)
    thinnings = list(product(range(2), repeat=n)) if not reserves else []
    ordinary = walk.absorb(inputs.union(thinnings), reserves)
    k1, k0 = {}, {}
    for h, row in dispatch.items():
        for key in outside:
            k1[h, key] = Q(sum(frozen[s][key | bit] for s in row), walk.degree)
            k0[h, key] = Q(sum(frozen[s][key] for s in row), walk.degree)

    comparisons = 0
    for initial in inputs:
        active = {i for i in indices if initial[i] > 0}
        require(fixed <= active, ("bad initial condition", initial))
        nu = {h: frozen[initial][h | bit] for h in outside}
        law = ordinary[initial]
        r = walk.return_weight(x, active)
        b = (1-r) / rate
        for key in outside:
            alpha, beta = law[key | bit], law[key]
            require(sum(nu[h]*k1[h, key] for h in outside) >= r*nu[key], ("C", key))
            require(alpha == p*nu[key] + (1-p)*sum(law[h | bit]*k1[h,key] for h in outside),
                    ("B occupied", key))
            require(rate*beta == sum(law[h | bit]*k0[h,key] for h in outside),
                    ("B vacant", key))
            require((1+b)*alpha >= nu[key], ("D", key))
            if initial == filled:
                require((1+b)*beta <= b*nu[key] and beta <= b*alpha, ("E", key))
        for path in paths:
            middle = set(path[1:-1])
            if not middle <= active:
                continue
            extra = middle - reserves
            pinned = walk.absorb([initial], fixed | extra)[initial]
            # Conditional on the specified uniform directions, successes and
            # terminal rows come from replay, independently of the claimed identity.
            for key in outside:
                index = key | bit
                cond_pinned = 0
                cond_base = 0
                for h in outside:
                    if (path, h) in replay:
                        chance = frozen[replay[path,h]][index]
                        cond_pinned += pinned[h | bit]*chance
                        cond_base += nu[h]*chance
                require(cond_pinned == nu[key], ("pinned path identity", initial, path, key))
                require(cond_base >= p**len(extra)*nu[key], ("distinct-site bound", path, key))
                comparisons += 1

    eye = [[int(i == j) for j in indices] for i in indices]
    green = exact_solve([[eye[i][j] - walk.P[i][j] for j in indices] for i in indices], eye)
    law = ordinary[filled]
    normalizer = 0
    for h in range(full + 1):
        vacant = [i for i in indices if h & (1 << i)]
        if reserves.isdisjoint(vacant):
            normalizer += rate**(-len(vacant)) / det([[green[i][j] for j in vacant] for i in vacant])
    require(law[full]*normalizer == 1, "full atom")
    for thinned in thinnings:
        for threshold in range(1, n+1):
            masks = [h for h in range(full+1) if h.bit_count() >= threshold]
            require(sum(law[h] - ordinary[thinned][h] for h in masks) >= 0,
                    ("mass retention", thinned, threshold))
    if not reserves:
        odds = [(1-walk.return_weight(i, set(indices)))/rate for i in indices]
        for h, prob in enumerate(law):
            require(prob <= law[full]*prod(odds[i] for i in indices if not h & (1 << i)),
                    ("F", h))
        for root, tilt in product((Q(1,9), Q(3,2)), (Q(1,17), Q(1), Q(11))):
            a = rate*root**2
            bound = det([[eye[i][j] + a*green[i][j] for j in indices] for i in indices])
            bound *= prod(1 + tilt*b for b in odds) / (1+root)**(2*n)
            require(sum(prob * tilt**(n-h.bit_count()) for h,prob in enumerate(law)) <= bound,
                    ("tilted moment", root, tilt))
    print(f"d={len(vertices[0])} sites={n} lambda={rate} "
          f"reserves={len(reserves)} forced_path_coordinates={comparisons}")
    return comparisons


if __name__ == "__main__":
    elbow = [(0,0), (1,0), (1,1)]
    tripod = [(0,0,0), (1,0,0), (0,1,0), (0,0,1)]
    cases = [
        ([(0,0)], Q(101,100), 0, set(), (4,), ()),
        (elbow, Q(13,11), 0, set(), (2,1,-1), ((0,1,0), (0,1,2,1,0))),
        (elbow, Q(9,2), 1, {0,2}, (1,3,1), ((1,0,1), (1,2,1))),
        (tripod, Q(5,3), 1, {3}, (2,1,-1,1), ((1,0,3,0,1), (1,0,2,0,3,0,1))),
        ([(0,0,0), (1,0,0), (4,0,0)], Q(97), 0, set(), (2,3,-1), ((0,1,0),)),
    ]
    total = sum(audit(*case) for case in cases)
    print(f"All exact checks passed, including {total} forced-path coordinates.")
