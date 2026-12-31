"""Exact audits of SAW joins, quotient runs, susceptibility, and tree cuts."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def check_regular_tree():
    # Five involutions with no other relations. Each SAW follows a geodesic.
    # C_n is the sphere kernel. Its norm is the radial polynomial evaluated
    # at adjacency spectral edge 4 (the positive edge spherical function).
    rho = Fraction(4, 5)
    critical = Fraction(1, 4)

    def sphere(n):
        return 5*4**(n-1) if n else 1

    def norm(n):
        return Fraction(2**n * (3*n+5), 4) if n else 1

    require(norm(1)*critical == 1 and norm(2)*critical**2 < 1, "strict K boundary")
    require((1+critical**2)/(1-4*critical**2) == Fraction(17, 12), "critical bubble")
    cases = 0
    for z in (Fraction(1, 10), Fraction(249, 1000), critical, Fraction(2, 5), Fraction(9, 10)):
        for m in (0, 1, 3, 10, None):
            if m is None and z >= critical:
                continue
            for length in (1, 2, 9, 20):
                if m is None:
                    mass = outer = (1+z)/(1-4*z)
                    bubble = (1+z*z)/(1-4*z*z)
                    operator = (1-z*z)/(1-2*z)**2
                else:
                    mass = sum(sphere(j)*z**j for j in range(m+1))
                    outer = sum(sphere(j)*z**j for j in range(2*m+length+1))
                    bubble = sum(sphere(j)*z**(2*j) for j in range(m+1))
                    operator = sum(norm(j)*z**j for j in range(m+1))
                pairs = length*(length+1)//2
                discard = mass**2 * bubble * rho**length
                marked = 4*operator*pairs*bubble*rho**length
                inserted = 2*length*pairs*bubble*(rho+1/(5*z))**length
                require(operator**2/4 <= discard+outer*(marked+inserted), ("join", z, m, length))
                norm_discard = operator**2 * bubble * rho**length
                require(operator**2/4 <= norm_discard+outer*(marked+inserted),
                        ("operator-norm join", z, m, length))
                cases += 1
    print(f"Regular tree: {cases} exact join inequalities; first strict witness k=2, B(1)=17/12")


def move(word, letters):
    stack = list(word)
    for letter in letters:
        if stack and stack[-1] == -letter:
            stack.pop()
        else:
            stack.append(letter)
    return tuple(stack)


# F(a,b) x C2. A nontrivial lift of b and two longer generators give
# repeated projections, nontrivial relations, and jumps across tree vertices.
MOVES = [((), 1)]
for letters, bit in [((1,), 0), ((2,), 1), ((1, 2), 0), ((-1, 2, 1), 0)]:
    MOVES.extend([(letters, bit), (tuple(-x for x in reversed(letters)), bit)])


def step(v, generator):
    word, bit = generator
    return move(v[0], word), v[1] ^ bit


IDENTITY = ((), 0)


def saws(cutoff):
    def visit(path, seen):
        yield path
        if len(path) <= cutoff:
            for generator in MOVES:
                w = step(path[-1], generator)
                if w not in seen:
                    yield from visit(path + (w,), seen | {w})

    return visit((IDENTITY,), {IDENTITY})


def check_susceptibility(cutoff):
    # Compute full power-series coefficients up to the cutoff. This avoids
    # comparing products of truncated series at degrees corrupted by truncation.
    endpoints = [Counter() for _ in range(cutoff + 1)]
    for path in saws(cutoff):
        endpoints[len(path) - 1][path[-1]] += 1
    counts = [sum(row.values()) for row in endpoints]
    bubble = []
    gaps = []
    for n in range(cutoff + 1):
        bubble.append(sum(count * endpoints[n-i][x]
                          for i in range(n + 1) for x, count in endpoints[i].items()))
        left = sum(counts[i] * counts[n-i] for i in range(n + 1))
        right = sum(bubble[n-i] * (i+1) * counts[i] for i in range(n + 1))
        require(left <= right, ("susceptibility", n, left, right))
        gaps.append(right-left)
    require(gaps[0] == 0 and max(gaps) > 0, "missing boundary or strict case")
    print(f"Susceptibility coefficients through degree {cutoff}: {sum(counts)} walks; gaps {gaps}")


@lru_cache(maxsize=None)
def projection(word):
    # Orbit of the midpoint of [1,a] in the subdivided free Cayley tree.
    # An address appends the letter on reaching an edge midpoint, then 0
    # on reaching its far vertex. Rooting at the free identity gives prefix paths.
    other = move(word, (1,))
    far = max((word, other), key=len)
    return tuple(token for letter in far for token in (letter, 0))[:-1]


def segment(x, y):
    i = 0
    while i < min(len(x), len(y)) and x[i] == y[i]:
        i += 1
    return [x[:j] for j in range(len(x), i, -1)] + [y[:j] for j in range(i, len(y)+1)]


def dist(x, y):
    return len(segment(x, y))-1


def hull(path):
    images = [projection(x[0]) for x in path]
    nodes = {images[0]}
    for x, y in zip(images, images[1:]):
        nodes.update(segment(x, y))
    degree = Counter()
    for x in nodes:
        if x and x[:-1] in nodes:
            degree[x] += 1
            degree[x[:-1]] += 1
    leaves = {x for x in nodes if degree[x] <= 1}
    require(leaves <= set(images), "unvisited hull leaf")
    return images, nodes, leaves


def diameter(leaves):
    return max(dist(x, y) for x, y in product(leaves, repeat=2))


def bridge(path):
    im, _, leaves = hull(path)
    return im[0] != im[-1] and im[0] in leaves and im[-1] in leaves


L = max(dist(projection(()), projection(word)) for word, _ in MOVES)


def check_leaf_cut(path, stats):
    iterations = 0
    original_length = len(path)-1
    while True:
        im, _, leaves = hull(path)
        require(im[0] in leaves, "suffix did not start at a leaf")
        d = diameter(leaves)
        if not d:
            stats["positive_length_zero_diameter"] += int(len(path) > 1)
            break
        j = max(i for i, x in enumerate(im) if x in leaves)
        if im[j] == im[0]:
            i = next(i for i, x in enumerate(im) if x != im[0] and x in leaves)
            require(bridge(path[:i+1]) and bridge(path[i:j+1]), "two-bridge cut")
            stats["two_bridge_cuts"] += 1
        else:
            require(bridge(path[:j+1]), "one-bridge cut")
        require(L*j >= d and diameter(hull(path[j:])[2]) < d, "diameter recurrence")
        path = path[j:]
        iterations += 1
    require(iterations*(iterations+1) <= 2*L*original_length, "iteration bound")


def check_tree_cuts():
    stats = Counter()
    for path in saws(4):
        images, _, leaves = hull(path)
        # Try every admissible cut, including shared terminal fibers.
        for i, v in enumerate(images):
            if v in leaves:
                check_leaf_cut(path[:i+1][::-1], stats)
                check_leaf_cut(path[i:], stats)
                stats["general_cuts"] += 1
    require(min(stats[k] for k in ("two_bridge_cuts", "positive_length_zero_diameter")) > 0,
            "degenerate cases not exercised")
    print("Tree cuts:", dict(stats))


def check_padded_bridges():
    # Two long a-arms and a detour up the b-arm and back on the other sheet.
    # Orient the tree first along b, then along a at the tip of the detour.
    # The nearest hull vertex is the top toward each specified distant point.
    tested = Counter()
    for height in range(2, 8):
        path = [((-1,)*25, 0)]
        excursion = [((1,), 0)]*25 + [((2,), 1)]*height + [((), 1)]
        excursion += [((-2,), 1)]*height + [((1,), 0)]*25
        for gen in excursion:
            path.append(step(path[-1], gen))
        require(len(set(path)) == len(path) and bridge(path), "invalid detour")
        images, nodes, leaves = hull(path)
        for ray_tail in ((2,)*8, (1,)*8):
            target = projection((2,)*height + ray_tail)
            top = min(nodes, key=lambda x: dist(x, target))
            require(all(top in segment(v, target) for v in nodes), "wrong top")
            tested["unvisited_top" if top not in images else "third_leaf_top"] += 1
            if top in images:
                require(top in leaves and top not in (images[0], images[-1]), "not third leaf")
            require(min(dist(x, top) for x in (images[0], images[-1])) > 2*L, "short arm")
            # Independently search all one-step paddings entering a missing direction.
            found = False
            for i, v in enumerate(path):
                if dist(images[i], top) > L:
                    continue
                for gen in MOVES:
                    w = step(v, gen)
                    new_leaf = projection(w[0])
                    arm = segment(top, new_leaf)
                    if len(arm) < 2 or arm[1] in nodes or w in path:
                        continue
                    halves = [(w,) + tuple(path[:i+1][::-1]), (w,) + tuple(path[i:])]
                    require(all(bridge(half) for half in halves), "invalid padded half")
                    for endpoint in (images[0], images[-1]):
                        require(min(dist(new_leaf, x) for x in segment(endpoint, target)) <= 2*L,
                                "ray cutoff")
                    require(2*max(dist(new_leaf, x) for x in (images[0], images[-1]))
                            >= dist(images[0], images[-1]), "distance cutoff")
                    reconstructed = halves[0][1:][::-1] + halves[1][2:]
                    require(reconstructed == tuple(path), "padded decoding")
                    found = True
                    tested["paddings"] += 1
            require(found, "no padding")
    print("Padded bridges:", dict(tested))


def tree_product(x, y):
    """Multiply in the free product of five involutions, times C3."""
    letters, residue = x
    for letter in y[0]:
        if letters and letters[-1] == letter:
            letters = letters[:-1]
        else:
            letters = letters + (letter,)
    return letters, (residue + y[1]) % 3


def tree_inverse(x):
    return x[0][::-1], (-x[1]) % 3


def product_paths(generators, cutoff):
    def extend(path):
        yield path
        if len(path) <= cutoff:
            for generator in generators:
                nxt = tree_product(path[-1], generator)
                if nxt not in path:
                    yield from extend(path + (nxt,))
    return extend((((), 0),))


def check_quotient_runs():
    # Distinct quotient letters have one, two or three lifts. The choices
    # of residues are closed under inversion, including for the double lift.
    residues = ((0,), (1, 2), (0, 1, 2), (0,), (0,))
    moving = [((a,), r) for a, fiber in enumerate(residues) for r in fiber]
    generators = [((), 1), ((), 2)] + moving
    cutoff = 5
    measured = [0] * (cutoff + 1)
    all_walks = [0] * (cutoff + 1)
    for path in product_paths(generators, cutoff):
        projected = [path[0][0]]
        for word, _ in path[1:]:
            if projected[-1] != word:
                projected.append(word)
        n = len(path) - 1
        all_walks[n] += 1
        measured[n] += len(set(projected)) == len(projected)

    # Compute [z^n] F_Y(z) F_{H,w}(z F_Y(z)) independently.
    predicted = [0] * (cutoff + 1)
    last_letter_counts = {}
    stationary_runs = [1, 2, 2]  # exact SAW counts of C3
    for k in range(cutoff + 1):
        projected_count = sum(last_letter_counts.values()) if k else 1
        for j in range(cutoff - k + 1):
            if j < len(stationary_runs):
                predicted[j + k] += projected_count * stationary_runs[j]
        last_letter_counts = {
            a: (projected_count - last_letter_counts.get(a, 0)) * len(fiber)
            for a, fiber in enumerate(residues)
        }
        following = [0] * (len(stationary_runs) + 2)
        for j, count in enumerate(stationary_runs):
            for extra, ways in enumerate((1, 2, 2)):
                following[j + extra] += count * ways
        stationary_runs = following
    require(measured == predicted, ("weighted projected runs", measured, predicted))
    require(measured[-1] < all_walks[-1], "projected collision not exercised")
    print("Quotient lower series through degree 5:", predicted)


def check_vector_discard():
    # T_5 x C3, with separate generators. A has upper spectral edge 4+2=6.
    # At z=1/3 and m=2, 9G = 2I + 3A + A^2, so 9M = 56, strictly below
    # the row sum 9 chi = 72. All comparisons below use integers.
    generators = [((a,), 0) for a in range(5)] + [((), 1), ((), 2)]
    paths = list(product_paths(generators, 2))
    g, visits, vector_paths = Counter(), Counter(), []
    f = {(word, r): 2 + i + 3*r for i, word in enumerate([()] + [(a,) for a in range(5)])
         for r in range(3)}
    norm_f_squared = sum(value**2 for value in f.values())
    for path in paths:
        endpoint = path[-1]
        coefficient = sum(v*f.get(tree_product(x, endpoint), 0) for x, v in f.items())
        weight = 3**(3-len(path))
        g[endpoint] += weight
        vector_paths.append((path, coefficient * weight))
        for x in path:
            visits[x] += coefficient * weight
    require(sum(g.values()) == 72, "row mass scale")
    for x, value in visits.items():
        require(value * 9 <= 56 * norm_f_squared * g[x], ("vector visit", x))

    # Input triangles and noncommuting letters allow several intersection
    # witnesses for one raw endpoint. Count the union for each input pair.
    discard, union_bound = Counter(), Counter()
    for left, left_mass in vector_paths:
        # Reverse and translate the first SAW so that its old terminal is 1.
        backward = [tree_product(tree_inverse(left[-1]), x) for x in reversed(left)]
        for right, right_mass in vector_paths:
            offsets = [tree_product(x, tree_inverse(y)) for x in backward for y in right]
            weight = left_mass * right_mass
            for x in set(offsets):
                discard[len(x[0]), x[1]] += weight
            for x in offsets:
                union_bound[len(x[0]), x[1]] += weight
    require(sum(discard.values()) < sum(union_bound.values()), "missing repeated intersection")
    bubble_scaled = sum(v*v for v in g.values())  # 9^2 H
    lengths = (0, 1, 2, 5, 12, 70, 120)
    # Counts per individual vertex at tree distance d and cyclic residue r.
    counts = Counter({(0, 0): 1})
    for length in range(max(lengths) + 1):
        if length in lengths:
            actual = sum(v*counts[x] for x, v in discard.items())
            bound = sum(v*counts[x] for x, v in union_bound.items())
            # M^2 H rho^L, cleared of (7^L)(9^4)(||f||^4).
            require(0 < actual <= bound and bound * 9**2 <=
                    56**2 * bubble_scaled * 6**length * norm_f_squared**2,
                    ("norm-weighted discard", length))
        if length == max(lengths):
            break
        following = Counter()
        for d in range(length + 2):
            for r in range(3):
                horizontal = (counts[d-1, r] + 4*counts[d+1, r]) if d else 5*counts[1, r]
                following[d, r] = horizontal + counts[d, (r-1) % 3] + counts[d, (r+1) % 3]
        counts = following
    require(4*bubble_scaled * 6**120 < 9**2 * 7**120, "discard bound should be nonvacuous")
    print(f"Operator-norm discard: {len(paths)**2} ordered pairs at lengths {lengths}, M=56/9")


if __name__ == "__main__":
    check_quotient_runs()
    check_vector_discard()
    check_regular_tree()
    check_susceptibility(6)
    check_tree_cuts()
    check_padded_bridges()
