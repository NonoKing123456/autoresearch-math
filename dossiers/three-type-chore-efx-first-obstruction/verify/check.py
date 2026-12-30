"""Independent integer checker for trees.txt.gz. Requires Python 3.9+ only."""
import gzip
from functools import cache
from itertools import combinations, combinations_with_replacement, permutations
from pathlib import Path


def require(condition):
    if not condition:
        raise ValueError("invalid certificate")


def neg(h):
    return tuple(-x for x in h)


def dot(v, w):
    return sum(a*b for a, b in zip(v, w))


def rank(a, b, c):
    # All rows represent h.v <= 0. Enforce v[a] >= v[b] >= v[c] >= 0.
    axes = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
    u, v, w = axes[a], axes[b], axes[c]
    return (tuple(y-x for x, y in zip(u, v)),
            tuple(z-y for y, z in zip(v, w)), neg(w))


@cache
def rays(rows):
    points = set()
    for (a, b, c), (d, e, f) in combinations(rows, 2):
        r = (b*f-c*e, c*d-a*f, a*e-b*d)
        if r == (0, 0, 0):
            continue
        if min(r) < 0:
            r = neg(r)
        if min(r) >= 0 and all(dot(h, r) <= 0 for h in rows):
            points.add(r)
    require(len(points) >= 3)
    return points


def tree(source, total, box):
    row = tuple(map(int, next(source).split()))
    if len(row) == 4:
        i, *normal = row
        require(0 <= i < 4)
        h = tuple(normal)
        signs = [dot(h, v) for v in rays(box[i])]
        require(min(signs) < 0 < max(signs))
        children = []
        for g in (h, neg(h)):
            sub = box[:i] + (box[i] + (g,),) + box[i+1:]
            children.append(tree(source, total, sub))
        (l, d), (r, e) = children
        return l+r, 1+max(d, e)

    require(len(row) == 12 and min(row) >= 0)
    bundles = [row[k:k+3] for k in range(0, 12, 3)]
    require(tuple(map(sum, zip(*bundles))) == total)
    for i, x in enumerate(bundles):
        require(sum(x) > 0)
        for v in rays(box[i]):
            cheapest = min(v[t] for t in range(3) if x[t])
            require(dot(x, v)-cheapest <= min(dot(y, v) for y in bundles))
    return 1, 0


def main():
    ranks = [rank(*p) for p in permutations((0, 1, 2))]
    roots = list(combinations_with_replacement(ranks, 4))
    require(len(roots) == 126)
    print("a b c leaves depth")
    count = leaves = depth = 0
    with gzip.open(Path(__file__).with_name("trees.txt.gz"), "rt", encoding="ascii") as source:
        for m in range(4, 14):
            for a in range(1, m):
                for b in range(a, m):
                    c = m-a-b
                    total = (a, b, c)
                    if c < b or total == (3, 5, 5):
                        continue
                    results = [tree(source, total, root) for root in roots]
                    n = sum(l for l, d in results)
                    h = max(d for l, d in results)
                    print(*total, n, h, flush=True)
                    count += 1
                    leaves += n
                    depth = max(depth, h)
                    rays.cache_clear()
        require(source.read() == "")
    print("PASS", count, "triples,", leaves, "leaves, max depth", depth)


if __name__ == "__main__":
    main()
