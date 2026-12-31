"""Independent finite audit of the Kunz volume note. Run with Python 3.10+."""

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import comb, fsum, gcd, isclose, log, prod, sqrt
from random import Random


def constraints(p):
    return [(i-1, j-1, (i+j) % p-1) for i in range(1, p) for j in range(i, p)
            if (i+j) % p]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def clip(rays, rows, row):
    """Clip the sum-one section, keeping its vertices as primitive integer rays."""
    values = {r: dot(r, row) for r in rays}
    positive = [r for r in rays if values[r] > 0]
    negative = [r for r in rays if values[r] < 0]
    tight = {r: {j for j, a in enumerate(rows) if dot(r, a) == 0} for r in rays}
    kept = {r for r in rays if values[r] >= 0}
    for a, b in product(positive, negative):
        face = tight[a] & tight[b]
        # An edge is precisely a common minimal face with only two vertices.
        if any(face <= tight[c] for c in rays if c != a and c != b):
            continue
        r = tuple(values[a]*y-values[b]*x for x, y in zip(a, b))
        scale = gcd(*r)
        kept.add(tuple(x//scale for x in r))
    return sorted(kept)


def det(rows):
    """Fraction-free elimination, with row pivoting."""
    mat = [list(row) for row in rows]
    prev = sign = 1
    for j in range(len(rows)-1):
        pivot = next((i for i in range(j, len(rows)) if mat[i][j]), None)
        if pivot is None:
            return 0
        if pivot != j:
            mat[j], mat[pivot] = mat[pivot], mat[j]
            sign *= -1
        for i in range(j+1, len(rows)):
            for k in range(j+1, len(rows)):
                value = mat[j][j]*mat[i][k]-mat[i][j]*mat[j][k]
                assert value % prev == 0
                mat[i][k] = value//prev
        prev = mat[j][j]
    return sign*mat[-1][-1]


def exact_volume(p, reverse):
    n = p-1
    rows = [tuple(int(i == j) for j in range(n)) for i in range(n)]
    rays = rows.copy()
    triples = constraints(p)
    for i, j, k in (reversed(triples) if reverse else triples):
        row = tuple(int(i == r)+int(j == r)-int(k == r) for r in range(n))
        rays = clip(rays, rows, row)
        rows.append(row)
    supports = [frozenset(r for r in rays if dot(r, row) == 0) for row in rows]

    def simplices(face, dim):
        if len(face) == dim+1:
            yield tuple(sorted(face))
            return
        assert len(face) > dim+1
        apex = max(face) if reverse else min(face)
        cuts = {face & s for s in supports if apex not in s}
        for facet in cuts:
            if facet and not any(facet < other for other in cuts):
                for base in simplices(facet, dim-1):
                    yield (apex, *base)

    ratios = []
    for simplex in simplices(frozenset(rays), n-1):
        numerator = abs(det(simplex))
        assert numerator > 0
        ratios.append(Fraction(numerator, prod(map(sum, simplex))))
    return rays, sum(ratios, Fraction())


def check_volumes():
    rng = Random(34019)
    for p in (3, 5, 7):
        rays, volume = exact_volume(p, False)
        assert (rays, volume) == exact_volume(p, True)
        if p in (3, 5):
            assert volume == {3: Fraction(1, 3), 5: Fraction(2, 45)}[p]
        # Evaluate the independent uniform-product model directly as a cross-check.
        pairs = constraints(p)
        trials = 200000
        hits = 0
        for _ in range(trials):
            u = [rng.random() for _ in range(p-1)]
            hits += all(u[i]*u[j] <= u[k] for i, j, k in pairs)
        v = float(volume)
        assert abs(hits-trials*v) <= 6*sqrt(trials*v*(1-v))
        print(f"p={p}: {len(rays)} rays, exact V={volume}, cube hits={hits}/{trials}")


def check_exposure(p):
    # Uniform measure on a union of boxes. Their unequal volumes must be
    # retained when conditioning on each exposed interval label.
    bounds = [(17, 18), (29, 31), (49, 52)]
    widths = [v-u for u, v in bounds]
    for i, j, k in product(range(3), repeat=3):
        if (i, j, k) == (2, 2, 0):
            assert bounds[i][0]*bounds[j][0] > 100*bounds[k][1]
        else:
            assert bounds[i][1]*bounds[j][1] <= 100*bounds[k][0]
    pairs = constraints(p)
    n = p-1
    m = n//2
    bits = [1 << (min(i, p-i)-1) for i in range(1, p)]
    words = [(w, prod(widths[c] for c in w)) for w in product(range(3), repeat=n)
             if all((w[i], w[j], w[k]) != (2, 2, 0) for i, j, k in pairs)]
    total = sum(v for _, v in words)
    ent = {}
    viol = {}
    for mask in range(1 << m):
        seen = [i for i in range(n) if mask & bits[i]]
        rest = [i for i in range(n) if not mask & bits[i]]
        triples = [(i, j, k) for i, j in product(rest, repeat=2)
                   if (k := (i+j+2) % p-1) in rest
                   and len({bits[i], bits[j], bits[k]}) == 3]
        groups = defaultdict(list)
        for word, weight in words:
            groups[tuple(word[i] for i in seen)].append((word, weight))
        hterms = {i: [] for i in rest}
        vterms = []
        for fiber in groups.values():
            mass = sum(w for _, w in fiber)
            hist = {i: [0, 0, 0] for i in rest}
            for word, weight in fiber:
                for i in rest:
                    hist[i][word[i]] += weight
            for i, counts in hist.items():
                hterms[i].append(fsum(c/total*log(mass*d/(100*c))
                                      for c, d in zip(counts, widths) if c))
            vterms.append(sum(hist[i][2]*hist[j][2]*hist[k][0] for i, j, k in triples)
                          / (mass**2*total))
        viol[mask] = fsum(vterms)
        for i in rest:
            ent[mask, i] = fsum(hterms[i])

    # Exact beta integrals of the monomials in f. The true joint entropy
    # is the log of the sum of the (unequal) disjoint box volumes.
    integral = fsum(h/(m*comb(m-1, mask.bit_count())) for (mask, _), h in ent.items())
    assert integral >= log(total)-n*log(100)-1e-10
    assert viol[0] > 0
    # Homogenize t*((4+2/t)*(-nf')-E sum v) to degree m+1 in
    # x=t,y=1-t using x+y=1. Check every coefficient, covering all t.
    coeff = [[] for _ in range(m+2)]

    def add(c, x_degree, y_degree):
        extra = m+1-x_degree-y_degree
        for j in range(extra+1):
            coeff[x_degree+j].append(c*comb(extra, j))

    for (mask, i), h in ent.items():
        a = mask.bit_count()
        for block in range(m):
            bit = 1 << block
            if bit == bits[i] or mask & bit:
                continue
            gain = h-ent[mask | bit, i]
            assert gain >= -1e-12
            add(2*gain, a, m-2-a)
            add(4*gain, a+1, m-2-a)
    for mask, v in viol.items():
        a = mask.bit_count()
        add(-v, a+1, m-a)
    margins = [fsum(row) for row in coeff]
    assert min(margins) >= -1e-10 and max(margins) > 0
    print(f"p={p}: {len(words)} unequal-volume boxes, all {len(margins)} "
          f"exposure coefficients nonnegative (min={min(margins):.8g})")


def check_lower_corners():
    # Integrate the output first. For distinct inputs the remaining integral
    # is (h*x-1/4)^2/(2*x), for x in [1/(4*h), h]. Bound only the 1/x
    # factor to obtain an exact enclosure even at extremely small delta.
    quarter = Fraction(1, 4)
    for exponent in range(4, 101):
        delta = Fraction(1, 2**exponent)
        h = 2*quarter+delta
        width = h-quarter
        xmin = quarter/h
        gap = h*h-quarter
        integral = (h-xmin)*gap**2/(6*width**3)
        lower, upper = integral/h, integral/xmin
        repeated = (delta**2/2+delta**3/3)/width**2
        assert 0 < lower <= upper < (8*delta)**3
        assert 0 < repeated < (8*delta)**2
        if exponent == 100:
            assert isclose(float(lower/delta**3), 128/3)
            assert isclose(float(upper/delta**3), 128/3)
            assert isclose(float(repeated/delta**2), 8)
    print("97 exact enclosures for distinct and repeated inputs down to delta=2^-100")


if __name__ == "__main__":
    check_lower_corners()
    check_volumes()
    for prime in (7, 11):
        check_exposure(prime)
