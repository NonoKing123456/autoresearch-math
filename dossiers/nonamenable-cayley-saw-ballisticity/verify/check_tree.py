"""Exhaustive short bridge checks on F(a,b) x C2 and rational example checks."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import cache
from itertools import product, combinations


def check(condition, *details):
    if not condition:
        raise AssertionError(details)


def examples():
    for p, ratio in zip((5, 6, 7), (F(12, 11), F(68, 65), F(44, 43))):
        w = [(F(1, 2)**j + F(1, 2)**(p-j))/(1+F(1, 2)**p) for j in range(p+1)]
        check(w[0] == w[p] == 1 and 2*w[1] == ratio)
        check(all(w[j-1]+w[j+1] == F(5, 2)*w[j] for j in range(1, p)))
    check(F(5, 2)+2*F(12, 11) == F(103, 22) < F(24, 5))
    check(4*sum(F(5, 24)**i for i in range(1, 5)) == F(87145, 82944) > 1)
    term = total = F(1)
    for j in range(1, 256):
        term *= F(256-j, 256)
        total += term
    check(total < 16+F(256, 17) < 32)
    for r in (2, 3):
        degree = 257+2*r
        check((2*r+2)*total < 256 and 257*(degree-1) > 256*degree)
    for n in range(2, 14):
        for size in (1, 2):
            for cuts in combinations(range(1, n), size):
                walk = [(0, 0)]
                height = 0
                for i in range(1, n+1):
                    walk.append((i, height))
                    if i in cuts:
                        height = (height-1) % 5
                        walk.append((i, height))
                walk += [(i, (height+1) % 5) for i in range(n, -1, -1)]
                check(len(set(walk)) < len(walk))
    print("Schur bounds, run and clique sums, spectral inequalities and collisions passed")


@cache
def mul(x, y):
    for c in y:
        x = x[:-1] if x and x[-1] == c.swapcase() else x+c
    return x


letters = (("a", 0), ("A", 0), ("ab", 0), ("BA", 0),
           ("b", 1), ("B", 1), ("", 1))


def trace(word):
    x, j = "", 0
    vertices = [(x, j)]
    for i in word:
        y, bit = letters[i]
        x, j = mul(x, y), j ^ bit
        vertices.append((x, j))
    return vertices


# The subdivided tree has nodes (kind, reduced word). A midpoint is
# labelled by the positive edge from its starting word in direction a or b.
root = ("m", "")


@cache
def neighbors(node):
    kind, x = node
    if kind == "v":
        return (("m", x), ("m", mul(x, "A")), ("n", x), ("n", mul(x, "B")))
    return (("v", x), ("v", mul(x, "a" if kind == "m" else "b")))


@cache
def route(x):
    """Geodesic from root to the midpoint of the a-edge at x."""
    if not x:
        return (root,)
    base = "a" if x[0] == "a" else ""
    end = x[:-1] if x[-1] == "A" else x
    path = [root, ("v", base)]
    for c in end[len(base):]:
        y = base+c
        path.extend((("m" if c.lower() == "a" else "n",
                      base if c.islower() else y), ("v", y)))
        base = y
    path.append(("m", x))
    check(all(q in neighbors(p) for p, q in zip(path, path[1:])))
    check(len(path) == len(set(path)), "route", x)
    return tuple(path)


@cache
def deviations(x):
    path = route(x)
    return tuple(i for i in range(1, len(path))
                 if path[i] != min(y for y in neighbors(path[i-1])
                                   if i == 1 or y != path[i-2]))


def direction(x):
    return 1 if x.startswith("a") else -1


def bridges():
    groups = defaultdict(list)
    for n in range(1, 5):
        for word in product(range(len(letters)), repeat=n):
            points = trace(word)
            end = points[-1][0]
            if not end or len(set(points)) != n+1:
                continue
            start_dirs = {direction(x) for x, _ in points if x}
            rel = [mul(end[::-1].swapcase(), x) for x, _ in points]
            end_dirs = {direction(x) for x in rel if x}
            if len(start_dirs) == len(end_dirs) == 1:
                key = (start_dirs.pop(), end_dirs.pop(), len(deviations(end)))
                groups[key].append((word, end))
    return groups


def check_pairs():
    groups = bridges()
    pairs = count = max_multiplicity = 0
    for (first, last, k), blocks in groups.items():
        count += len(blocks)
        seen = Counter()
        # Leave the first bridge opposite its terminal inward side.
        # In reverse, leave the connector opposite the next initial inward side.
        left, right = int(last == 1), int(first == -1)
        for p, x in blocks:
            depth = len(route(x))-1
            for middle in (4, 5):
                conn = (left, left, middle, right, right)
                h = trace(conn)[-1][0]
                y = mul(x, h)
                check(len(route(y))-1 == depth+len(route(h))-1)
                if len(deviations(y)) > k and deviations(y)[k] <= depth+6:
                    break
            else:
                raise AssertionError(("no connector", p, k))
            for suffix, z in blocks:
                pairs += 1
                output = p+conn+suffix
                seen[output] += 1
                points = trace(output)
                check(len(set(points)) == len(points), "collision", output)
                end = points[-1][0]
                target = route(end)
                check(len(target) == len(route(y))+len(route(z))-1, "displacement")
                check(depth < deviations(end)[k] <= depth+6, "guess")
                beyond = target[:depth+2]
                index = next(i for i, (w, _) in enumerate(points)
                             if route(w)[:depth+2] == beyond)
                check(index == len(p)+1, "decoding", output)
        max_multiplicity = max(max_multiplicity, max(seen.values()))
    check(count == 1700 and pairs == 207332 and max_multiplicity <= 12)
    print(f"{count} bridges, {pairs} ordered joins, maximum multiplicity {max_multiplicity}")


if __name__ == "__main__":
    examples()
    check_pairs()
