"""Independent exact audit, using only the Python 3.9+ standard library.

A planar point (p, q, d) denotes (p/d, q/d), d > 0. A half-plane is
a*x + b*y + c <= 0. Intersections are obtained from pairs of supporting
lines, without using cyclic vertex order or interpolating polygon edges.
"""
import gzip
from functools import lru_cache
from hashlib import sha256
from itertools import combinations, combinations_with_replacement, permutations, product
from math import gcd
from pathlib import Path


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def evaluate(row, point):
    return row[0]*point[0] + row[1]*point[1] + row[2]*point[2]


def opposite(row):
    return tuple(-entry for entry in row)


@lru_cache(maxsize=16384)
def crossing(left, right):
    a, b, c = left
    e, f, g = right
    denominator = a*f - b*e
    if denominator == 0:
        return None
    p, q = b*g - c*f, c*e - a*g
    divisor = gcd(p, q, denominator)
    if denominator < 0:
        divisor = -divisor
    return (p//divisor, q//divisor, denominator//divisor)


def triangle(rows):
    points = tuple(crossing(a, b) for a, b in combinations(rows, 2))
    require(all(v and all(evaluate(h, v) <= 0 for h in rows) for v in points), rows)
    return rows, points


@lru_cache(maxsize=8192)
def restrict(region, halfplane):
    rows, vertices = region
    signs = [evaluate(halfplane, v) for v in vertices]
    if max(signs) <= 0:
        return region
    if min(signs) > 0:
        return None
    points = {v for v, sign in zip(vertices, signs) if sign <= 0}
    # Each new vertex belongs to the new line and an old supporting line.
    # This also retains closed intersections that collapse to a segment or point.
    for h in rows:
        v = crossing(halfplane, h)
        if v and all(evaluate(k, v) <= 0 for k in rows):
            points.add(v)
    require(points, (region, halfplane))
    return rows + (halfplane,), tuple(sorted(points))


@lru_cache(maxsize=16384)
def costs(order, vertices):
    result = []
    for p, q, d in vertices:
        v = [0]*3
        v[order[0]], v[order[1]], v[order[2]] = d, p, q
        result.append(tuple(v))
    return tuple(result)


def check_all_deletions(bundles, i, v):
    own = bundles[i]
    bundle_costs = [evaluate(x, v) for x in bundles]
    for t, quantity in enumerate(own):
        if quantity:
            residual = bundle_costs[i] - v[t]
            for j, other_cost in enumerate(bundle_costs):
                if residual > other_cost:
                    raise ValueError(("EFX violation", bundles, i, j, t, v))


def check_forest():
    raw = gzip.decompress(Path(__file__).with_name("trees.txt.gz").read_bytes())
    lines = iter(raw.decode("ascii").splitlines())
    rank_orders = tuple(permutations(range(3)))
    roots = sorted({tuple(sorted(profile)) for profile in product(rank_orders, repeat=4)})
    require(len(roots) == 126, "rank profile coverage")
    # x=middle/high, y=low/high. Domain: x<=1, y<=x, y>=0.
    domain = triangle(((1, 0, -1), (-1, 1, 0), (0, -1, 0)))

    def visit(total, orders, regions, depth):
        record = tuple(map(int, next(lines).split()))
        if len(record) == 12:
            bundles = tuple(record[j:j+3] for j in (0, 3, 6, 9))
            require(min(record) >= 0 and all(any(x) for x in bundles), record)
            require(tuple(map(sum, zip(*bundles))) == total, (total, record))
            for i, region in enumerate(regions):
                for v in costs(orders[i], region[1]):
                    check_all_deletions(bundles, i, v)
            return 1, depth
        require(len(record) == 4 and 0 <= record[0] < 4, record)
        i, *h = record
        high, middle, low = orders[i]
        row = (h[middle], h[low], h[high])
        signs = [evaluate(row, v) for v in regions[i][1]]
        require(min(signs) < 0 < max(signs), ("improper cut", total, record))
        results = []
        for side in (row, opposite(row)):
            part = restrict(regions[i], side)
            require(part and len(part[1]) >= 3, (total, side, part))
            results.append(visit(total, orders, regions[:i]+(part,)+regions[i+1:], depth+1))
        return sum(n for n, _ in results), max(h for _, h in results)

    expected = [(1,126,0), (2,252,0), (3,394,2), (4,690,7), (5,1519,15),
                (7,4241,19), (8,8190,24), (10,18578,34), (12,36615,33), (13,78024,37)]
    per_triple = {}
    for m in range(4, 14):
        totals = sorted({tuple(sorted((a, b, m-a-b))) for a in range(1, m)
                         for b in range(1, m-a)} - {(3, 5, 5)})
        for total in totals:
            results = [visit(total, root, (domain,)*4, 0) for root in roots]
            per_triple[total] = sum(n for n, _ in results), max(d for _, d in results)
        measured = len(totals), sum(per_triple[t][0] for t in totals), max(per_triple[t][1] for t in totals)
        require(measured == expected[m-4], (m, measured))
    require(next(lines, None) is None, "trailing record")
    require(max(per_triple, key=lambda t: per_triple[t][0]) == (3,3,7), per_triple)
    require(per_triple[3,3,7][0] == 31707 and per_triple[3,4,6][1] == 37, per_triple)
    require(sha256(raw).hexdigest() == "84ea48fa45ed26901534247c3f6f85f07545b2637adab5024f072fb4af86bdef",
            "certificate digest mismatch")
    print("65 triples, 8190 roots, 148629 valid leaves, maximum depth 37", flush=True)


def distributions(n):
    # Three bars separate stars into four labelled bundles.
    for a, b, c in combinations(range(n+3), 3):
        yield (a, b-a-1, c-b-1, n+2-c)


def check_family():
    # Coordinates are (L/M, H/M). Include the boundary in the geometry.
    facets = ((-1, 0, 0), (5, -1, 2), (0, 1, -3))
    domain = triangle(facets)
    edge = restrict(domain, opposite(facets[0]))
    require(edge and len(edge[1]) == 2, "lost parameter edge")
    corner = restrict(edge, opposite(facets[1]))
    require(corner and corner[1] == ((0, 2, 1),), "lost parameter vertex")
    require(restrict(corner, opposite(facets[2])) is None, "disjoint parallel constraints")
    require(all(evaluate(h, (1, 20, 7)) < 0 and evaluate(h, (2, 35, 12)) < 0 for h in facets),
            "numerical examples outside open family")
    boundary_allocations = count = 0
    for A, B, C in product(distributions(3), distributions(5), distributions(5)):
        bundles = tuple(zip(A, B, C))
        region = domain
        for i, own in enumerate(bundles):
            cheap, medium = (1, 2) if i < 2 else (2, 1)
            for t, quantity in enumerate(own):
                if not quantity:
                    continue
                residual = list(own)
                residual[t] -= 1
                for other in bundles:
                    # For M=1 the residual-minus-other cost is linear in x,y.
                    row = (residual[cheap]-other[cheap], residual[0]-other[0],
                           residual[medium]-other[medium])
                    region = restrict(region, row)
                    if region is None:
                        break
                if region is None:
                    break
            if region is None:
                break
        if region is not None:
            # One point strict on each facet suffices by convex averaging.
            interior_possible = all(any(evaluate(h, v) < 0 for v in region[1]) for h in facets)
            require(not interior_possible, ("EFX inside open family", bundles, region))
            boundary_allocations += 1
        count += 1
    require(count == 62720 and boundary_allocations > 0, (count, boundary_allocations))
    print(f"{count} allocations, zero feasible anywhere in the open obstruction family")
    print(f"{boundary_allocations} allocations feasible on its boundary")


if __name__ == "__main__":
    check_forest()
    check_family()
