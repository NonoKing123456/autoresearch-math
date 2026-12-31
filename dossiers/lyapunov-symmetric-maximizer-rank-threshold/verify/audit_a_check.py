"""Cold audit. Run with python -S for the exact tests, or with NumPy as well."""

import argparse
from fractions import Fraction
from itertools import permutations, product
from math import factorial, gcd, lcm, prod


def transpose(a):
    return [list(row) for row in zip(*a)]


def mm(a, b):
    cols = transpose(b)
    return [[sum(x*y for x, y in zip(row, col)) for col in cols] for row in a]


def add(a, b):
    return [[x+y for x, y in zip(r, s)] for r, s in zip(a, b)]


def scale(c, a):
    return [[c*x for x in row] for row in a]


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def identity(n):
    return [[int(i == j) for j in range(n)] for i in range(n)]


def blocks(a, b, c, d):
    return [u+v for u, v in zip(a, b)] + [u+v for u, v in zip(c, d)]


def phase_test():
    # Real block representations of multiplication by fourth roots of unity.
    one = identity(2)
    zero = scale(0, one)
    imag = [[0, -1], [1, 0]]
    phases = [one, imag, scale(-1, imag), scale(-1, one)]

    def weight(a, b, phase):
        return blocks(scale(a, one), scale(-b, transpose(phase)),
                      scale(-b, phase), scale(a, one))

    def pencil(a, b, phase):
        cross = scale(-b, add(one, phase))
        return blocks(scale(2*a, one), cross, cross, scale(2*a, phase))

    # Integer multiples of the actual H_j at rho=1. The cases include
    # a>b, a=b, a<b and an uncoupled weight. Work on the inverse side:
    # (T_j^* K_jk T_k)^(-1) = T_k^*(H_j+H_k)T_j whenever K_jk exists.
    mismatch = 0
    for a, b in [(3, 2), (3, 3), (3, 4), (3, 0)]:
        for index_j, j in enumerate(phases):
            for index_k, k in enumerate(phases):
                tj = blocks(one, zero, zero, j)
                tk = blocks(one, zero, zero, k)
                total = add(weight(a, b, j), weight(a, b, k))
                actual = mm(transpose(tk), mm(total, tj))
                reversed_phase = pencil(a, b, mm(transpose(j), k))
                stated = pencil(a, b, mm(j, transpose(k)))
                assert stated == actual
                if determinant(total) and reversed_phase != actual:
                    mismatch += 1
                if (a, b, index_j, index_k) == (3, 2, 0, 1):
                    # d=1/3, a=1/2, b=1/3 before scaling by six.
                    assert [row[2:] for row in actual[2:]] == scale(-6, imag)
                    assert [row[2:] for row in reversed_phase[2:]] == scale(6, imag)
    assert mismatch > 0
    print("The phase zeta_j * conjugate(zeta_k) agrees in all 64 products. "
          f"Reversing it fails in {mismatch} invertible blocks.")


def determinant(a):
    """Fraction-free elimination, with row swaps for zero pivots."""
    work = [row[:] for row in a]
    n = len(work)
    parity = previous = 1
    for j in range(n-1):
        lead = next((i for i in range(j, n) if work[i][j]), None)
        if lead is None:
            return 0
        if lead != j:
            work[lead], work[j] = work[j], work[lead]
            parity = -parity
        pivot = work[j][j]
        for i in range(j+1, n):
            for k in range(j+1, n):
                numerator = pivot*work[i][k] - work[i][j]*work[j][k]
                work[i][k], rem = divmod(numerator, previous)
                assert rem == 0
        previous = pivot
    return parity*work[-1][-1]


def small_det(a):
    total = 0
    for p in permutations(range(len(a))):
        inv = sum(u > v for j, u in enumerate(p) for v in p[j+1:])
        total += (-1)**inv * prod(row[i] for row, i in zip(a, p))
    return total


def restricted_form(a, b, eps, top, bottom):
    n = len(a)
    indices = [(i, j) for i in range(n) for j in range(i + (eps == -1), n)]
    units, images = [], []
    for i, j in indices:
        x = [[0]*n for _ in range(n)]
        x[i][j], x[j][i] = 1, eps
        image = add(mm(mm(a, x), transpose(b)), mm(mm(b, x), transpose(a)))
        units.append([v for row in x for v in row])
        images.append([v for row in image for v in row])
    form = [[top*dot(u, v) - bottom*dot(y, z) for v, z in zip(units, images)]
            for u, y in zip(units, images)]
    return indices, form, units, images


def characteristic_plus(form, weights):
    # Evaluate det(form + t*diag(weights)) at consecutive integers and
    # interpolate by exact forward differences. Division by prod(weights)
    # gives the monic polynomial for the Frobenius-orthonormal coordinates.
    n = len(form)
    values = []
    for t in range(n+1):
        shifted = [row[:] for row in form]
        for i, w in enumerate(weights):
            shifted[i][i] += t*w
        values.append(determinant(shifted))
    coeff = [Fraction(0)]*(n+1)
    falling = [1]
    for k in range(n+1):
        factor = Fraction(values[0], factorial(k)*prod(weights))
        for j, value in enumerate(falling):
            coeff[j] += factor*value
        falling = [x-k*y for x, y in zip([0]+falling, falling+[0])]
        values = [b-a for a, b in zip(values, values[1:])]
    assert coeff[-1] == 1
    return coeff


def certificates():
    ordinary = [[0]*7, [0]*7, [6,-5,-13,0,0,0,0], [-14,-18,0,0,0,0,0],
                [12,-12,11,0,0,0,0], [0,0,0,-6,0,-14,0], [0,0,0,6,-18,0,0]]
    projection = identity(6)
    projection[-1][-1] = 0
    b = [[0,0,0,0,0,2], [2,0,0,0,-3,0], [0,3,0,1,0,0], [2,0,0,0,2,0],
         [0,0,0,0,0,3], [0,0,0,4,0,0]]
    assert small_det([row[:5] for row in ordinary[2:]]) == -750600
    rows, cols = (0,1,2,3,5), (0,1,3,4,5)
    assert small_det([[b[i][j] for j in cols] for i in rows]) != 0
    assert all(row[2] == 0 for row in b)
    targets = [
        ([11,15,26,46,55], [89,12026,2287940,341661096,3981286440]),
        ([12,14,25,36,45], [138,7076,195368,10841232,183133984]),
        ([13,22,24,35,44], [242,17298,1076580,125089128,177319656]),
        ([16,56], [170,19796]), ([23,34], [162,23940]), ([33], [153]), ([66], [153])]
    for a, other, top, bottom in [(ordinary, identity(7), 1196, 1),
                                  (projection, b, 153, 4)]:
        for eps in (1, -1):
            pairs, form, units, images = restricted_form(a, other, eps, top, bottom)
            coeff = characteristic_plus(form, [dot(u, u) for u in units])
            if eps == 1:
                assert min(coeff) > 0
            else:
                assert coeff[0] < 0
            if a is ordinary:
                continue
            labels = [10*(i+1) + j+1 for i, j in pairs]
            if eps == 1:
                assert sorted(labels) == sorted(l for group, _ in targets for l in group)
                for group, minors in targets:
                    ids = [labels.index(l) for l in group]
                    assert all(form[i][j] == 0 for i in ids for j in range(len(form))
                               if j not in ids)
                    for length, expected in enumerate(minors, 1):
                        ix = ids[:length]
                        assert small_det([[form[i][j] for j in ix] for i in ix]) == expected
            else:
                weights = dict(zip([12,14,25,36,45], [2,-2,-3,-2,-4]))
                coeffs = [weights.get(l, 0) for l in labels]
                x, y = ([dot(coeffs, col) for col in zip(*vectors)] for vectors in (units, images))
                assert (dot(x, x), dot(y, y)) == (74, 2842)
                assert bottom*dot(y, y) - top*dot(x, x) == 46
    print("Both full characteristic-polynomial separators, all symmetric block minors, "
          "ranks, and the skew witness passed.")


def is_psd(form):
    a = [row[:] for row in form]
    while a:
        pivot = a[0][0]
        if pivot < 0 or (not pivot and any(a[0])):
            return False
        if pivot:
            for i in range(1, len(a)):
                for j in range(1, len(a)):
                    a[i][j] -= a[i][0]*a[0][j]/pivot
        a = [row[1:] for row in a[1:]]
    return True


def two_image_tests():
    # Unnormalized directions (1,...,1) and z. Normalization is a
    # congruence on the output space and does not change the PSD decision.
    alpha = range(2, 8)
    r = len(alpha)
    samples = [
        (lambda x: 1, True), (lambda x: (2*x-1)**2, True),
        (lambda x: x*(x*x+1), True), (lambda x: (x*x-1)*(x-8), True),
        (lambda x: (x*x-1)*(x+1), False), (lambda x: (2*x-1)**2+4, True),
        (lambda x: (2*x+1)**2+4, False), (lambda x: (2*x+1)*(x-8), False),
    ]
    for polynomial, expected in samples:
        z = [Fraction(polynomial(-a), prod(b-a for b in alpha if b != a)) for a in alpha]
        assert all(z) and sum(z) == 0
        gram = [[Fraction(0) for _ in range(2*r)] for _ in range(2*r)]
        for eps in (1, -1):
            for i in range(r):
                for j in range(i+(eps == -1), r):
                    image = [0]*(2*r)
                    image[i], image[r+i] = 1, eps*z[j]
                    cost = alpha[j]
                    if i != j:
                        image[j], image[r+j] = eps, z[i]
                        cost += alpha[i]
                    for l, left in enumerate(image):
                        for k, right in enumerate(image):
                            gram[l][k] += Fraction(eps*left*right, cost)
        assert is_psd(gram) == expected
    print("Eight exact two-image tests passed, including repeated, imaginary and canceled roots.")


def numerical_tests():
    import numpy as np
    rng = np.random.default_rng(90573)

    def norms(a, b):
        n = len(a)
        result = []
        for eps in (1, -1):
            cols = []
            for i, j in zip(*np.triu_indices(n, k=int(eps < 0))):
                x = np.zeros_like(a)
                x[i, j], x[j, i] = 1., float(eps)
                y = a@x@b.T + b@x@a.T
                cols.append((y / np.linalg.norm(x)).ravel())
            result.append(np.linalg.svd(cols, compute_uv=False)[0] if cols else 0.)
        return result

    def orth(n):
        return np.linalg.qr(rng.normal(size=(n, n)))[0]

    for n in (1, 4, 8, 9):
        for r in range(min(n, 4)+1):
            a = orth(n)[:, :r] @ orth(n)[:, :r].T
            for b in (rng.normal(size=(n,n)), np.zeros((n,n)), np.eye(n)):
                s, k = norms(a, b)
                assert k <= s + 5e-12
    for r in (2, 3, 4, 5):
        d = np.linspace(.2, .8, r)
        for rho, family in product((0., .4, 1.), ('rank one', 'orthogonal')):
            u = np.eye(2*r)[:, :r]
            if family == 'rank one':
                left, right = orth(r)[:, 0], orth(r)[:, 0]
                c = rho*np.outer(left, right)
                tail = np.eye(r) + (np.sqrt(1-rho*rho)-1)*np.outer(right, right)
                singular = d
            else:
                c = rho*orth(r)
                tail = np.sqrt(1-rho*rho)*np.eye(r)
                singular = np.array([.8] + [.4]*(r-1))
            v = np.vstack((c, tail))
            a = (u*singular)@v.T
            s, k = norms(a, np.eye(2*r))
            assert k <= s+5e-12
            if rho and family == 'rank one':
                assert s > k + 1e-12
    print("Direct numerical restricted norms passed at zero rank, repeated singular values, "
          "and zero, interior and unit overlaps.")


def negative_and_zero(form):
    """Negative index and nullity by exact congruence, with singular pivots."""
    denom = lcm(*(Fraction(x).denominator for row in form for x in row))
    a = [[int(x*denom) for x in row] for row in form]
    negative = 0
    while a:
        j = next((i for i in range(len(a)) if a[i][i]), None)
        if j is None:
            pair = next(((i, k) for i in range(len(a)) for k in range(i)
                         if a[i][k]), None)
            if pair is None:
                return negative, len(a)
            # Replacing e_j by e_j+e_k gives diagonal pivot 2*a[j][k].
            j, k = pair
            a[j] = [x+y for x, y in zip(a[j], a[k])]
            for row in a:
                row[j] += row[k]
        a[0], a[j] = a[j], a[0]
        for row in a:
            row[0], row[j] = row[j], row[0]
        pivot = a[0][0]
        negative += int(pivot < 0)
        sign = 1 if pivot > 0 else -1
        trailing = [[sign*(pivot*a[i][k]-a[i][0]*a[0][k])
                     for k in range(1,len(a))] for i in range(1,len(a))]
        common = gcd(*(x for row in trailing for x in row)) or 1
        a = [[x//common for x in row] for row in trailing]
    return negative, 0


def full_norm_indices(a, eps):
    """Evaluate I-L*L on a real transpose class directly in physical space."""
    n = len(a)
    den = lcm(*(Fraction(x).denominator for row in a for x in row))
    a = [[int(x*den) for x in row] for row in a]
    images, norms = [], []
    for i in range(n):
        for j in range(i+int(eps < 0), n):
            image = [[0]*n for _ in range(n)]
            entries = [(i,j,1)] if i == j else [(i,j,1),(j,i,eps)]
            for u, v, coeff in entries:
                for k in range(n):
                    image[k][v] += coeff*a[k][u]
                    image[u][k] += coeff*a[k][v]
            images.append([x for row in image for x in row])
            norms.append(len(entries)*den**2)
    gram = [[(norms[i] if i == j else 0)-dot(y,z) for j,z in enumerate(images)]
            for i,y in enumerate(images)]
    return negative_and_zero(gram)


def exchanged_indices(d, eta, theta, lreal, limag, eps, branch):
    """Realify one exchanged form in the independent complex entries of X."""
    r = len(d)
    pairs = [(u,v) for u in range(r) for v in range(u+int(eps < 0),r)]
    size = 2*len(pairs)
    total = [[0]*size for _ in range(size)]
    for j, eig in enumerate(theta):
        for i, di in enumerate(d):
            w = (1-di**2)/(1+branch*di*eta[i]*eig)-Fraction(1,2)
            # Complex coefficients of (LX)_{ij}. Multiplying all of L by
            # a common positive constant has no effect on the inertia.
            re, im = [], []
            for u,v in pairs:
                sign = 1 if v == j else eps if u == j else 0
                k = u if v == j else v
                re.append(sign*lreal[i][k])
                im.append(sign*limag[i][k])
            for row in (re+[-x for x in im], im+re):
                active = [(k,x) for k,x in enumerate(row) if x]
                for k,x in active:
                    for m,y in active:
                        total[k][m] += w*x*y
    return negative_and_zero(total)


def full_vs_exchanged():
    # Construct physical A from rational frames. Independently construct
    # the terminal form from the prescribed eigenbasis and phases. Removal
    # of positive squares preserves both negative and null indices.
    frac = Fraction
    v = [1,2,-3,5]
    r = len(v)
    orth = [[int(i == j)-frac(2*x*y,dot(v,v)) for j,y in enumerate(v)]
            for i,x in enumerate(v)]
    zero = [[0]*r for _ in range(r)]
    mixed = [1,-1,1,-1]
    data = [
        (False, [1]*r, [0]*r, [1]*r),
        (False, [0]*r, [1]*r, mixed),
        (False, [frac(3,5)]*2+[-frac(5,13)]*2, [frac(4,5)]*2+[frac(12,13)]*2, mixed),
        (False, [1]+[frac(3,5)]*3, [0]+[frac(4,5)]*3, mixed),
        (True, [frac(3,5),-frac(3,5)]*2, [frac(4,5)]*r, mixed),
        (True, [1,-1]*2, [0]*r, mixed),
    ]
    tests = null_cases = indefinite_cases = 0
    for imaginary, theta, sine, eta in data:
        qc = [[0]*r for _ in range(r)]
        if imaginary:
            # Eigenvectors (1,+i),(1,-i) of i*[0,-h;h,0].
            for j in range(0,r,2):
                qc[j][j+1], qc[j+1][j] = -theta[j], theta[j]
            re = [[row[j-j%2] for j in range(r)] for row in orth]
            im = [[(-1)**(j%2)*row[j-j%2+1] for j in range(r)] for row in orth]
        else:
            for j in range(r):
                qc[j][j] = theta[j]
            re, im = orth, zero
        qc = mm(mm(orth,qc),transpose(orth))
        frame = [[s*x for x in row] for s,row in zip(eta,qc)]
        frame += [[s*x for x in row] for s,row in zip(sine,transpose(orth)) if s]
        assert mm(transpose(frame),frame) == identity(r)
        for d in ([frac(1,2),frac(1,2),frac(1,4),frac(1,4)],
                  [frac(k,16) for k in (3,5,7,9)],
                  [frac(k,20) for k in (11,12,13,14)]):
            a = [[di*x for x in row] for di,row in zip(d,transpose(frame))]
            a += [[0]*len(frame) for _ in range(len(frame)-r)]
            indices = []
            for eps in (1,-1):
                direct = full_norm_indices(a,eps)
                split = [exchanged_indices(d,eta,theta,re,im,eps,branch)
                         for branch in (1,-1)]
                assert tuple(map(sum,zip(*split))) == tuple(2*k for k in direct), (
                    imaginary, theta, d, eps, direct, split)
                indices.append(direct)
                tests += 1
                null_cases += int(direct[1] > 0)
                indefinite_cases += int(direct[0] > 0)
            assert indices[0][0] or indices[1][0] == 0
    assert null_cases and indefinite_cases
    print(f"{tests} exact full-space versus exchanged-form inertia checks passed, "
          f"including {null_cases} singular and {indefinite_cases} negative-index cases.")


def polarized_plane_identity():
    """Check all coefficients in (8) in order six, including the scalar shift."""
    n = 6
    def zero():
        return [[0] * n for _ in range(n)]

    # Treat t as an independent coordinate. The coefficient on t has A=0.
    # After the two plane bases are chosen only A[0,3] and A[1,2] are fixed.
    generators = []
    for i, j in product(range(n), repeat=2):
        if (i, j) not in ((0, 3), (1, 2)):
            unit = zero()
            unit[i][j] = 1
            generators.append((unit, 0))
    generators.append((zero(), 1))

    count = 0
    for x1, x2 in ((1, 0), (0, 1), (1, 1)):
        skew, symmetric = zero(), zero()
        for i, weight in ((0, x1), (2, x2)):
            skew[i][i+1], skew[i+1][i] = weight, -weight
            symmetric[i][i+1] = symmetric[i+1][i] = -weight
        assert mm(skew, transpose(skew)) == mm(symmetric, transpose(symmetric))
        outputs = []
        for a, shift in generators:
            shifted = add(a, scale(shift, identity(n)))
            images = [add(mm(shifted, y), mm(y, transpose(shifted)))
                      for y in (symmetric, skew)]
            witness = [2*x1*a[0][1], 2*x1*a[1][0], 2*x2*a[2][3], 2*x2*a[3][2]]
            outputs.append(([v for row in images[0] for v in row],
                            [v for row in images[1] for v in row], witness))
        # Equality of Gram entries proves equality for all A and t by bilinearity.
        # The three amplitude tests determine a homogeneous quadratic in x1,x2.
        for i, (s, x, w) in enumerate(outputs):
            for other_s, other_x, other_w in outputs[:i+1]:
                assert dot(s, other_s) - dot(x, other_x) == dot(w, other_w)
                count += 1
    print(f"All {count} polarized coefficient checks for the all-shift identity passed.")


def generalized_bilinear_test():
    """Verify the symmetric replacement against every matrix unit B at once."""
    from random import Random
    rng = Random(48629)
    n = 7

    def reflection(order):
        v = [rng.randrange(1, 6) for _ in range(order)]
        return [[int(i == j) - Fraction(2*x*y, dot(v, v))
                 for j, y in enumerate(v)] for i, x in enumerate(v)]

    def make_skew(r, edges):
        matrix = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i+1, n):
                if j >= r or (i, j) in edges:
                    matrix[i][j] = rng.randrange(1, 8)
                    matrix[j][i] = -matrix[i][j]
        return matrix

    def coefficients(a, x, y):
        # Coefficients of B_ij in <Y, AXB^T + BXA^T>, by expanding the two terms.
        return add(mm(transpose(y), mm(a, x)), mm(y, mm(a, transpose(x))))

    for r in range(1, 5):
        left, right = reflection(n), reflection(n)
        mixing = reflection(r)
        signs = (1, -1, -1, 1)[:r]
        uj, vj = (mm([row[:r] for row in frame], mixing) for frame in (left, right))
        a = scale(3, mm(uj, transpose(vj)))
        # Generate the pair in the coordinates furnished by the lemma. Use
        # distinct frames and hide the diagonal sign pattern by a common rotation.
        edges = [(i, j) for i in range(r) for j in range(i+1, r) if signs[i] != signs[j]]
        jmat = mm(transpose(mixing), [[sgn*t for t in row] for sgn, row in zip(signs, mixing)])
        pair = []
        for frame, thin in ((right, vj), (left, uj)):
            original = mm(frame, mm(make_skew(r, edges), transpose(frame)))
            columns = mm(original, thin)
            new_columns = mm(columns, jmat)
            # Complete directly in ambient coordinates, setting the free block to zero.
            lifted = mm(new_columns, transpose(thin))
            projection = mm(thin, transpose(thin))
            symmetric = add(add(lifted, transpose(lifted)), scale(-1, mm(projection, lifted)))
            assert symmetric == transpose(symmetric) and mm(symmetric, thin) == new_columns
            assert sum(dot(row, row) for row in symmetric) <= sum(dot(row, row) for row in original)
            pair.append((original, symmetric))
        (x, s), (y, h) = pair
        before = coefficients(a, x, y)
        assert any(any(row) for row in before)
        assert before == coefficients(a, s, h)
    print("Both bilinear objectives agree for all B in four exact dense-frame tests.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--exact-only', action='store_true')
    args = parser.parse_args()
    polarized_plane_identity()
    generalized_bilinear_test()
    full_vs_exchanged()
    certificates()
    phase_test()
    two_image_tests()
    if not args.exact_only:
        try:
            import numpy
        except ImportError:
            print("Optional NumPy checks skipped.")
        else:
            numerical_tests()
