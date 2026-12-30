"""Build the EFX decision trees using only integer arithmetic. Python 3.9+."""
from functools import cache
from io import TextIOWrapper
from itertools import combinations_with_replacement, permutations, product
from math import gcd
from pathlib import Path
import gzip

OUT = Path(__file__).with_name("trees.txt.gz")
RANKS = list(permutations(range(3)))


def ordered_cones():
    for a, b, c in RANKS:
        yield (tuple(int(i == a) for i in range(3)),
               tuple(int(i != c) for i in range(3)), (1, 1, 1))


def dot(v, w):
    return v[0]*w[0] + v[1]*w[1] + v[2]*w[2]


def primitive(v):
    divisor = gcd(*v)
    return tuple(x // divisor for x in v)


def clip(poly, h):
    """Cyclic homogeneous vertices of the portion satisfying h.v <= 0."""
    out = []
    a = poly[-1]
    u = dot(a, h)
    for b in poly:
        v = dot(b, h)
        if u*v < 0:
            out.append(primitive(tuple(abs(v)*x + abs(u)*y for x, y in zip(a, b))))
        if v <= 0:
            out.append(b)
        a, u = b, v
    return tuple(out)


def partitions(total, n=4, lower=(0, 0, 1)):
    """Nonempty bundles in nondecreasing lexicographic order."""
    if n == 1:
        if total >= lower:
            yield (total,)
        return
    for v in product(*(range(x+1) for x in total)):
        if v < lower or tuple(n*x for x in v) > total:
            continue
        rest = tuple(x-y for x, y in zip(total, v))
        for tail in partitions(rest, n-1, v):
            yield (v,) + tail


def norm(h):
    return sum(map(abs, h))


def candidates(total):
    for p in partitions(total):
        rows = {}
        for x in p:
            tests = {tuple(x[k]-y[k]-(t == k) for k in range(3))
                     for t in range(3) if x[t] for y in p}
            if any(min(h) >= 0 and max(h) > 0 for h in tests):
                break
            rows[x] = {primitive(h) for h in tests if max(h) > 0}
        else:
            score = sum(norm(h) for x in p for h in rows[x])
            for alloc in sorted(set(permutations(p))):
                yield score, alloc, tuple(rows[x] for x in alloc)


def build(total, out):
    options = sorted(candidates(total), key=lambda opt: opt[0])
    full = (1 << len(options)) - 1
    bad = {}
    for k, (_, _, rows) in enumerate(options):
        for j, row in enumerate(rows):
            for h in row:
                if h not in bad:
                    bad[h] = [0]*4
                bad[h][j] |= 1 << k

    @cache
    def at(v):
        good = [full]*4
        for h, masks in bad.items():
            if dot(h, v) > 0:
                for j in range(4):
                    good[j] &= ~masks[j]
        return good

    @cache
    def uniform(poly):
        good = [full]*4
        for v in poly:
            for j in range(4):
                good[j] &= at(v)[j]
        return good

    def cover(box):
        whole = [uniform(p)[j] for j, p in enumerate(box)]
        choices = whole[0] & whole[1] & whole[2] & whole[3]
        if choices:
            k = (choices & -choices).bit_length() - 1
            allocation = options[k][1]
            out.write(" ".join(str(x) for v in allocation for x in v) + "\n")
            return 1, 0

        centers = [tuple(map(sum, zip(*p))) for p in box]
        choices = full
        for j, v in enumerate(centers):
            choices &= at(v)[j]
        if not choices:
            raise RuntimeError((total, centers))
        # Prefer uniform validity in successive factors, in agent order.
        for mask in whole:
            choices = (choices & mask) or choices
        k = (choices & -choices).bit_length() - 1
        _, h, j = min((norm(h), h, j) for j, row in enumerate(options[k][2])
                      for h in row if any(dot(h, v) > 0 for v in box[j]))
        out.write(f"{j} {h[0]} {h[1]} {h[2]}\n")
        results = [cover(box[:j] + (clip(box[j], g),) + box[j+1:])
                   for g in (h, tuple(-x for x in h))]
        return results[0][0]+results[1][0], 1+max(results[0][1], results[1][1])

    roots = list(ordered_cones())
    results = [cover(box) for box in combinations_with_replacement(roots, 4)]
    print(*total, sum(n for n, d in results), max(d for n, d in results), flush=True)
    uniform.cache_clear()
    at.cache_clear()


def main():
    # Keep the compressed file reproducible, including its timestamp.
    with gzip.GzipFile(OUT, "wb", mtime=0) as stream:
        with TextIOWrapper(stream, encoding="ascii", newline="\n") as out:
            for m in range(4, 14):
                for t in combinations_with_replacement(range(1, m), 3):
                    if sum(t) == m and t != (3, 5, 5):
                        build(t, out)


if __name__ == "__main__":
    main()
