"""Independent exact tests for the six-edge path. Run with python -S."""

from fractions import Fraction as Q
from itertools import combinations_with_replacement, groupby, product
from math import prod
from random import Random


def sign(x):
    return int(x > 0) - int(x < 0)


def real_sign(a, t, b):
    """Sign of a + t sqrt(b), including cancellation at rational squares."""
    if t == 0 or b == 0:
        return sign(a)
    if a == 0 or sign(a) == sign(t):
        return sign(t)
    return sign(a) * sign(a*a - t*t*b)


def opposite(matrix):
    return [[1-x for x in row] for row in matrix]


def red_paths(weights, matrix):
    """Ordinary monochromatic path densities through length six."""
    tail = [Q(1)] * len(weights)
    moments = [Q(1)]
    for _ in range(6):
        tail = [sum(w*x*t for w, x, t in zip(weights, row, tail))
                for row in matrix]
        moments.append(sum(w*t for w, t in zip(weights, tail)))
    return moments


def colored_path(moments, word):
    """Expand every blue factor as 1-W. Each surviving red run is independent."""
    blue = [i for i, color in enumerate(word) if color == 'B']
    result = Q(0)
    for choices in product((False, True), repeat=len(blue)):
        red = [color == 'R' for color in word]
        for i, take in zip(blue, choices):
            red[i] = take
        runs = [sum(group) for active, group in groupby(red) if active]
        result += (-1)**sum(choices) * prod(moments[k] for k in runs)
    return result


def clique_matrix(matrix):
    # All blocks have positive measure. A clique has a 0/1 diagonal that
    # determines the entire kernel, including every off-diagonal entry.
    diag = [row[i] for i, row in enumerate(matrix)]
    return all(x in (0, 1) for x in diag) and all(
        x == diag[i]*diag[j] for i, row in enumerate(matrix) for j, x in enumerate(row))


def check_clique_distance(weights, matrix, b, defect):
    """Use a degree-ordered prefix of mass sqrt(b), possibly splitting one block."""
    degrees = [sum(w*x for w, x in zip(weights, row)) for row in matrix]
    order = sorted(range(len(weights)), key=degrees.__getitem__, reverse=True)
    full = []
    mass = Q(0)
    for cut in order:
        if (mass + weights[cut])**2 >= b:
            break
        full.append(cut)
        mass += weights[cut]
    inside = sum(weights[i]*weights[j]*matrix[i][j] for i in full for j in full)
    strip = sum(weights[i]*matrix[i][cut] for i in full)
    corner = matrix[cut][cut]
    # The overlap integral is inside + 2(sqrt(b)-mass)*strip
    # + (sqrt(b)-mass)^2*corner. Both kernels have total mass b.
    a = inside - 2*mass*strip + (b+mass*mass)*corner
    t = 2*(strip-mass*corner)
    cost_bound = 8*(1/b + 1/b**2)*defect
    assert real_sign(cost_bound-2*b+2*a, 2*t, b) >= 0


def check_rational(weights, matrix):
    red = red_paths(weights, matrix)
    blue = red_paths(weights, opposite(matrix))
    path = colored_path(red, 'RRRBBB')
    assert colored_path(blue, 'RRRBBB') == path
    if red[1] > Q(1, 2):
        matrix, red, blue = opposite(matrix), blue, red
    b = red[1]
    c = 1-b
    assert blue[1] == c
    target = b*b*c

    def gap_minus(a=0, t=0):
        return real_sign(target-path-a, -target-t, b)

    exact = clique_matrix(matrix) or (b == c and clique_matrix(opposite(matrix)))
    assert gap_minus() == (0 if exact else 1)
    if b == 0:
        return
    D = colored_path(red, 'RBR')
    E = colored_path(red, 'BRB')
    H = colored_path(red, 'RBRB')
    assert min(D, E, H) >= 0 and D*E <= c*H
    if b <= Q(4, 9):
        assert gap_minus(D/162) >= 0
    if b >= Q(4, 9):
        # h = u + t sqrt(b). Keep both coefficients when checking (11).
        u, t = D+E-b-b*b, 2*b
        assert gap_minus((u*u+b*t*t)/120 + D*E/100 + Q(3, 20)*(c-b)*D,
                         u*t/60) >= 0
    if b == c:
        s = min(D, E)
        assert gap_minus((b+b*b)*s/400, -2*b*s/400) >= 0
        check_clique_distance(weights, opposite(matrix), b, E)
    check_clique_distance(weights, matrix, b, D)


def weighted_cases():
    # Exhaust a ternary three-block kernel. Its unequal masses expose
    # misplaced integration weights even when the kernel is symmetric.
    weights = [Q(1, 8), Q(1, 4), Q(5, 8)]
    pairs = list(combinations_with_replacement(range(3), 2))
    for values in product((0, Q(1, 3), 1), repeat=6):
        matrix = [[0]*3 for _ in weights]
        for (i, j), x in zip(pairs, values):
            matrix[i][j] = matrix[j][i] = x
        yield weights, matrix

    tiny = Q(1, 10**15)
    for cut in (Q(0), Q(1, 3), Q(4, 9), Q(1, 2), Q(1)):
        for b in (cut-tiny, cut, cut+tiny):
            if 0 <= b <= 1:
                tilt = min(b, 1-b)
                yield [Q(1, 2)]*2, [[b+tilt, b], [b, b-tilt]]

    # Opposite sides of 1/sqrt(2), very small cliques, and tiny holes.
    for p in (tiny, Q(2, 3), Q(70, 99), Q(169, 239), 1-tiny):
        for noise in (0, tiny, Q(3, 11)):
            b = p*p
            low = noise*b
            matrix = [[1-noise+low, low], [low, low]]
            yield [p, 1-p], matrix
            yield [p, 1-p], opposite(matrix)

    rng = Random(934781)
    for _ in range(160):
        n = rng.randrange(3, 8)
        sizes = [rng.randrange(1, 50) for _ in range(n)]
        weights = [Q(s, sum(sizes)) for s in sizes]
        matrix = [[0]*n for _ in sizes]
        for i, j in combinations_with_replacement(range(n), 2):
            matrix[i][j] = matrix[j][i] = Q(rng.randrange(24), 23)
        yield weights, matrix


def two_block_sum(b, matrix, word):
    """Direct sum over every block assignment, for masses p=sqrt(b) and 1-p."""
    size = len(word)+1
    # entry k stores (a,t) for the mass a+t*p of one assignment with k
    # first-block vertices. Multiplying by p sends (a,t) to (b*t,a).
    masses = []
    for k in range(size+1):
        a, t = Q(1), Q(0)
        for _ in range(k):
            a, t = b*t, a
        for _ in range(size-k):
            a, t = a-b*t, t-a
        masses.append((a, t))
    a_sum = t_sum = Q(0)
    for labels in product(range(2), repeat=size):
        weight = Q(1)
        for i, j, color in zip(labels, labels[1:], word):
            x = matrix[i][j]
            weight *= x if color == 'R' else 1-x
        a, t = masses[labels.count(0)]
        a_sum += a*weight
        t_sum += t*weight
    return a_sum, t_sum


def planted_cases():
    tiny = Q(1, 10**15)
    for cut in (Q(1, 3), Q(4, 9), Q(1, 2)):
        for b in (cut-tiny, cut, cut+tiny):
            if b > Q(1, 2):
                continue
            for noise in (0, tiny, Q(1, 13), 1):
                low = noise*b
                matrix = [[1-noise+low, low], [low, low]]
                target = b*b*(1-b)
                path = two_block_sum(b, matrix, 'RRRBBB')
                for kernel in (matrix, opposite(matrix)):
                    a, t = two_block_sum(b, kernel, 'R')
                    density = b if kernel == matrix else 1-b
                    assert real_sign(a-density, t, b) == 0
                    a, t = two_block_sum(b, kernel, 'RRRBBB')
                    assert real_sign(a-path[0], t-path[1], b) == 0
                    assert real_sign(target-a, -target-t, b) == int(noise != 0)
                    yield 1


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O so assertions are active.')
    count = 0
    for weights, matrix in weighted_cases():
        try:
            check_rational(weights, matrix)
        except AssertionError as error:
            raise AssertionError((weights, matrix)) from error
        count += 1
    print(f'Passed {count} rational block cases and {sum(planted_cases())} '
          'fixed-density clique and perturbation cases in both colors.')
