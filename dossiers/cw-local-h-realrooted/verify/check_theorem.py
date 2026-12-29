"""Exact carrier, incidence and root checks. See VERIFICATION.md for generality."""

from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def subsets(vertices, smallest=1):
    vertices = sorted(vertices)
    for size in range(smallest, len(vertices) + 1):
        yield from map(frozenset, combinations(vertices, size))


def complex_from_facets(facets):
    return frozenset(face for facet in facets for face in subsets(facet))


VERTICES = frozenset(range(6))
OUTER_CENTER = -1
INNER_CENTER = 12


def construction(m):
    """Build each closed CW cell as a set of nonempty simplices."""
    base = VERTICES - {5}
    rim = tuple(face for face in subsets(base) if len(face) == 4)
    outer_facets = tuple(face | {apex} for face in rim for apex in (OUTER_CENTER, 5))
    outer_boundary = complex_from_facets(outer_facets)

    def support(face):
        return (face - {OUTER_CENTER}) | (base if OUTER_CENTER in face else set())

    def inner_vertex(vertex):
        return INNER_CENTER if vertex == OUTER_CENTER else vertex + 6

    def inner_face(face):
        return frozenset(map(inner_vertex, face))

    cells = {}
    carriers = {}

    def add(name, faces, carrier=VERTICES):
        require(bool(faces), f"empty closed cell {name}, m={m}")
        cells[name] = frozenset(faces)
        carriers[name] = carrier

    for face in subsets(VERTICES):
        if face != VERTICES:
            add(("outer", face), (s for s in outer_boundary if support(s) <= face), face)

    shell_facets = []
    for dim in range(5):
        prefix = frozenset(range(dim + 1))
        larger = prefix | {dim + 1}
        for sign in ("plus", "minus"):
            if sign == "plus":
                footprint = [s for s in outer_boundary if support(s) <= prefix]
            else:
                footprint = [s for s in outer_boundary if support(s) < larger and support(s) != prefix]
            add(("inner", sign, dim), (inner_face(s) for s in footprint))
            prism_facets = []
            for simplex in footprint:
                if len(simplex) != dim + 1:
                    continue
                vertices = sorted(simplex)
                for index in range(len(vertices)):
                    # Staircase triangulation of a simplex times a segment.
                    prism_facets.append(inner_face(vertices[:index + 1]) | set(vertices[index:]))
            add(("prism", sign, dim), complex_from_facets(prism_facets))
            shell_facets.extend(prism_facets)

    inner_rim = [inner_face(face) for face in rim]
    core_facets = []
    for index in range(1, m + 1):
        apex = INNER_CENTER + index
        add(("disk", index), complex_from_facets(face | {apex} for face in inner_rim))
        facets = [face | {apex - 1, apex} for face in inner_rim]
        add(("layer", index), complex_from_facets(facets))
        core_facets.extend(facets)
    facets = [face | {INNER_CENTER + m, inner_vertex(5)} for face in inner_rim]
    add(("top",), complex_from_facets(facets))
    core_facets.extend(facets)
    ambient = complex_from_facets(shell_facets + core_facets)
    return cells, carriers, ambient


def face_poset(cells):
    require(len(set(cells.values())) == len(cells), "two closed cells coincide")
    return {cell: {other for other in cells if cells[other] < closure}
            for cell, closure in cells.items()}


def check_boundaries(m, cells, carriers, ambient, below):
    owners = Counter()
    for cell, closure in cells.items():
        size = max(map(len, closure))
        facets = [face for face in closure if len(face) == size]
        require(closure == complex_from_facets(facets), f"impure triangulation at {cell}, m={m}")
        ridges = Counter(ridge for facet in facets for ridge in subsets(facet, size - 1)
                         if len(ridge) == size - 1)
        require(max(ridges.values(), default=0) <= 2, f"nonmanifold ridge at {cell}, m={m}")
        boundary = complex_from_facets(ridge for ridge in ridges if ridges[ridge] == 1)
        attaching = frozenset(face for lower in below[cell] for face in cells[lower])
        require(boundary == attaching, f"incorrect attaching boundary at {cell}, m={m}")
        require(all(carriers[lower] <= carriers[cell] for lower in below[cell]),
                f"carrier order at {cell}, m={m}")
        owners.update(closure - boundary)
    require(set(owners) == ambient and set(owners.values()) == {1},
            f"open cells do not partition the triangulation, m={m}")
    for face in subsets(VERTICES, 0):
        if face != VERTICES:
            expected = {("outer", subface) for subface in subsets(face)}
            restriction = {cell for cell in cells if carriers[cell] <= face}
            require(restriction == expected, f"proper restriction {sorted(face)}, m={m}")
            require(all(below[cell] == {("outer", s) for s in subsets(cell[1]) if s != cell[1]}
                        for cell in expected), f"proper restriction incidence, m={m}")


def chain_counts(cells, below):
    """Count chains by maximum cell and number of cells in the chain."""
    ending = {}
    for cell in sorted(cells, key=lambda key: len(cells[key])):
        counts = Counter({1: 1})
        for lower in below[cell]:
            for length, count in ending[lower].items():
                counts[length + 1] += count
        ending[cell] = counts
    return ending


def accumulate_chains(ending, cells):
    counts = Counter({0: 1})
    for cell in cells:
        counts.update(ending[cell])
    return counts


def h_polynomial(rank, counts):
    coefficients = [0] * (rank + 1)
    for length, count in counts.items():
        require(length <= rank, f"chain length {length} exceeds rank {rank}")
        for power in range(rank - length + 1):
            coefficients[length + power] += count * (-1)**power * comb(rank - length, power)
    return tuple(coefficients)


def local_polynomial(ending, carriers, vertices):
    rank = len(vertices)
    coefficients = [0] * (rank + 1)
    for face in subsets(vertices, 0):
        restriction = (cell for cell in ending if carriers[cell] <= face)
        h = h_polynomial(len(face), accumulate_chains(ending, restriction))
        for power, coefficient in enumerate(h):
            coefficients[power] += (-1)**(rank - len(face)) * coefficient
    return tuple(coefficients)


def binomial_term(rank, shift):
    exponent = rank - 2 * shift
    return tuple(comb(exponent, power - shift) if shift <= power <= shift + exponent else 0
                 for power in range(rank + 1))


def claimed_polynomial(m):
    return tuple((21 + 2 * m) * a + 111 * b + 93 * c
                 for a, b, c in zip(*(binomial_term(6, shift) for shift in (1, 2, 3))))


def check_construction():
    checked_m = (0, 1, 2, 6, 7, 8)
    expected_increment = tuple(2 * coefficient for coefficient in binomial_term(6, 1))
    for m in checked_m:
        cells, carriers, ambient = construction(m)
        below = face_poset(cells)
        check_boundaries(m, cells, carriers, ambient, below)
        ending = chain_counts(cells, below)
        local = local_polynomial(ending, carriers, VERTICES)
        require(local == claimed_polynomial(m), f"carrier sum for m={m} gave {local}")
        if m == 0:
            counts = accumulate_chains(ending, cells)
            base = tuple(counts[length] for length in range(7))
            require(base == (1, 83, 846, 3156, 5408, 4344, 1328), "base chain counts")
            print(f"Base chain counts {base}")
            print(f"Base local h coefficients {local}")
            base_ending = ending
        else:
            for cell in base_ending:
                require(ending[cell] == base_ending[cell], f"surviving chain counts at {cell}, m={m}")
            for index in range(1, m + 1):
                delta = ending[("disk", index)] + ending[("layer", index)]
                require(h_polynomial(6, delta) == expected_increment,
                        f"local h increment of layer {index}, m={m}")
    print(f"CW attaching boundaries, open-cell partition and all proper carriers verified for m={checked_m}")
    print(f"Local h increment per disk and layer {expected_increment}")


def polynomial_remainder(dividend, divisor):
    remainder = dividend[:]
    while remainder and len(remainder) >= len(divisor):
        shift = len(remainder) - len(divisor)
        scale = remainder[-1] / divisor[-1]
        for index, coefficient in enumerate(divisor):
            remainder[shift + index] -= scale * coefficient
        while remainder and remainder[-1] == 0:
            remainder.pop()
    return remainder


def sturm_at_infinity(coefficients):
    polynomial = list(map(Fraction, coefficients))
    derivative = [index * polynomial[index] for index in range(1, len(polynomial))]
    sequence = [polynomial, derivative]
    while remainder := polynomial_remainder(sequence[-2], sequence[-1]):
        sequence.append([-coefficient for coefficient in remainder])
    require(len(sequence[-1]) == 1, "quartic has a repeated root")

    def variations(direction):
        signs = [(row[-1] > 0) == (direction**(len(row) - 1) > 0) for row in sequence]
        return sum(left != right for left, right in zip(signs, signs[1:]))

    return variations(-1), variations(1)


def check_roots():
    variations = []
    for m in range(7):
        quartic = claimed_polynomial(m)[1:6]
        left, right = sturm_at_infinity(quartic)
        require(left - right == 4 and quartic[0] > 0, f"root count for m={m}")
        variations.append((left, right))
    print(f"Sturm variations at minus and plus infinity for m=0 through 6 {variations}")

    # x^3 Q((x+1)^2/x), where Q(w)=A*w^2+111*w+93. Check the
    # coefficient identity separately in the constant and linear parts of m.
    reciprocal_basis = ((1, 4, 6, 4, 1), (0, 1, 2, 1, 0), (0, 0, 1, 0, 0))
    for shift, coefficients in enumerate(reciprocal_basis, start=1):
        require(binomial_term(6, shift) == (0, *coefficients, 0), "reciprocal quartic identity")
    a = (35, 2)  # A at m=7+k, in ascending powers of k.
    require(a == (21 + 2 * 7, 2), "wrong parameter shift")
    gap = (4 * 93 * a[0] - 111**2, 4 * 93 * a[1])
    require(all(coefficient > 0 for coefficient in (*a, *gap)), "square completion positivity")
    print(f"m=7+k has A={a[0]}+{a[1]}k and square completion gap={gap[0]}+{gap[1]}k")


def check_lower_ranks():
    for rank in range(1, 6):
        require(sum((-1)**(rank - len(face)) for face in subsets(range(rank), 0)) == 0,
                f"local constant term in rank {rank}")
        for shift in range(1, rank // 2 + 1):
            if shift == 1 and rank < 4:
                factors = (1,)
                exponent = rank - 2
            else:
                factors = (1, 2, 1) if shift == 1 else (0, 1)
                exponent = rank - 4
            coefficients = [0] * (rank + 1)
            for index, coefficient in enumerate(factors, start=1):
                for power in range(exponent + 1):
                    coefficients[index + power] += coefficient * comb(exponent, power)
            require(tuple(coefficients) == binomial_term(rank, shift), f"gamma factor in rank {rank}")

    # With gamma_1 > 0 the nontrivial quadratic has coefficients 1, 2+t, 1,
    # with t=gamma_2/gamma_1. Multiply out its discriminant in t.
    middle = (2, 1)
    discriminant = [0] * 3
    for i, a in enumerate(middle):
        for j, b in enumerate(middle):
            discriminant[i + j] += a * b
    discriminant[0] -= 4
    require(discriminant == [0, 4, 1], "lower-rank discriminant")
    print(f"Ranks 1 through 5 have zero constant term and the required gamma factorizations. "
          f"Normalized quadratic discriminant coefficients {discriminant}")


if __name__ == "__main__":
    check_construction()
    check_roots()
    check_lower_ranks()
    print("ALL CHECKS PASSED")
