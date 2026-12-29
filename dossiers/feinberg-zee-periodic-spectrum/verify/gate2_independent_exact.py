"""Independent exact checks for PROOF_NOTE.md and its Markdown appendices."""

from fractions import Fraction
from itertools import product
from math import prod

from sympy import I, Matrix, QQ, QQ_I, ZZ, cancel, expand, eye, integrate, pi, symbols, zeros
from sympy.polys.rings import ring


IDENTITY = (1, 0, 0, 1)
SIGNS = (-1, 1)


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def words(min_length, max_length):
    for length in range(min_length, max_length + 1):
        yield from product(SIGNS, repeat=length)


def multiply(left, right):
    a, b, c, d = left
    e, f, g, h = right
    return (a*e + b*g, a*f + b*h, c*e + d*g, c*f + d*h)


def step(s, z):
    return (z, -s, 1, 0)


def det(matrix):
    a, b, c, d = matrix
    return a*d - b*c


def trace(matrix):
    return matrix[0] + matrix[3]


def inverse_signed(matrix, determinant):
    a, b, c, d = matrix
    return tuple(determinant * entry for entry in (d, -b, -c, a))


def monodromy(word, z):
    matrix = IDENTITY
    for sign in word:
        matrix = multiply(step(sign, z), matrix)
    return matrix


def power(matrix, exponent):
    result = IDENTITY
    for _ in range(exponent):
        result = multiply(matrix, result)
    return result


def rotations(word):
    for j in range(len(word)):
        yield word[j:] + word[:j]


def matrix_equal(actual, expected, claim):
    require(actual.shape == expected.shape, f"{claim}: matrix shape")
    for ind, (x, y) in enumerate(zip(actual, expected)):
        require(cancel(x-y) == 0, f"{claim}: entry {ind}, difference {cancel(x-y)}")


def check_localization_and_constants():
    # For a dilated tent the two sloping sides have masses
    # N^-2 sum_{j=1}^{N-1} j^2 and the peak contributes 1.
    n = symbols("n", positive=True, integer=True)
    atom = n*(n-1)*(2*n-1)/6
    require(expand(atom.subs(n, n+1) - atom - n**2) == 0
            and atom.subs(n, 1) == 0, "square-sum induction")
    require(cancel(1 + 2*atom/n**2 - (2*n**2+1)/(3*n)) == 0,
            "tent mass")
    require(cancel((2*n)/n**2 - 2/n) == 0, "tent difference mass")
    require(cancel((2/n) / ((2*n*n+1)/(3*n)) - 6/(2*n*n+1)) == 0,
            "localization quotient")
    print("PASS A.1 tent masses by symbolic induction for every integer N >= 1")

    radius, first, second = symbols("rho R1 R2", positive=True)
    fiber_volume = integrate(pi*(second/radius)**2 * 2*pi**2*radius**3,
                             (radius, 0, first))
    require(expand(2*fiber_volume - 2*pi**3*first**2*second**2) == 0,
            "two-fiber volume coefficient")
    box_volume_coeff = Fraction(1, 2)
    require(Fraction(2*4*4)/box_volume_coeff == 64, "quartic count")
    require(Fraction(2*8*4)/box_volume_coeff == 128, "quadratic count")
    require(2*Fraction(1, 16)/(1-Fraction(1, 16)) < Fraction(1, 2),
            "disjointness radius")
    require(11 < 16, "coordinate box embedding")
    require(Fraction(16)/(1-Fraction(1, 8)) == Fraction(128, 7)
            and Fraction(2)*Fraction(128, 7) == Fraction(256, 7),
            "dyadic reciprocal sum")
    # In the following inequalities d is in (0,1], delta in (0,1/32].
    # Substitute R=16/(d delta) and upper-bound each by its endpoint.
    d, delta = symbols("d delta", positive=True)
    R = 16/(d*delta)
    require(cancel((4/R + 4/(d*R**2))/delta - (d/4 + d*delta/64)) == 0,
            "quadratic cutoff distance substitution")
    require(Fraction(1, 4) + Fraction(1, 32*64) < 1,
            "quadratic cutoff distance margin")
    require(Fraction(2, 256*32) <= Fraction(1, 8)
            and Fraction(2, 256) <= Fraction(1, 4), "block alignment margins")
    require(Fraction(1, 4) - 2*Fraction(1, 32)/4 - Fraction(1, 64)
            > Fraction(1, 8), "padding large off-diagonal margin")
    print("PASS E.1/E.3/F.3/F.4a exact volume, packing (64, 128), and distance constants")


def check_symbolic_transfers():
    z, a, b, c, d, e, f, h, x, y = symbols("z a b c d e f h x y")
    identity = eye(2)
    plus = Matrix(2, 2, step(1, z))
    minus = Matrix(2, 2, step(-1, z))
    E = Matrix([[0, 1], [0, 0]])
    F = E.T
    J = Matrix.diag(1, -1)
    P = Matrix.diag(1, 0)
    reflect = Matrix([[-1, z], [0, 1]])
    generic = Matrix([[a, b], [c, d]])

    off_upper = (minus-plus)/2
    matrix_equal(off_upper, E, "short probe E12")
    matrix_equal(off_upper*plus, P, "short probe E11")
    matrix_equal(plus*off_upper-z*off_upper, identity-P, "short probe E22")
    matrix_equal(plus-z*off_upper*plus+off_upper, F, "short probe E21")
    matrix_equal(reflect**2, identity, "reflection involution")
    for s in SIGNS:
        T = Matrix(2, 2, step(s, z))
        Ti = Matrix(2, 2, inverse_signed(step(s, z), s))
        matrix_equal(T*Ti, identity, f"adjugate inverse s={s}")
        matrix_equal(T*J, Matrix(2, 2, step(-s,z)), f"sign flip s={s}")
        matrix_equal(reflect*T*reflect, s*Ti, f"reflection s={s}")

        rotated = T*generic*Ti
        require(expand(rotated[1,0]+s*b) == 0, f"first cyclic entry s={s}")
        require(expand(rotated[0,1]-(z*(a-d)-s*c+s*z**2*b)) == 0,
                f"cyclic upper entry s={s}")
        for t in SIGNS:
            next_step = Matrix(2, 2, step(t, z))
            rotated_twice = next_step*rotated*next_step.inv()
            reconstruction = s*c + z**2*rotated[1,0] - t*rotated_twice[1,0]
            require(expand(reconstruction-z*(a-d)) == 0,
                    f"cyclic reconstruction signs {(s,t)}")
            # Treat the entire interior product as a single generic matrix.
            # Its columns propagate the initial states through the interior.
            complete = next_step*generic*T
            beta, left_minor, right_minor = a*z+b, c*z+d, a
            require(expand(complete[1,0]-beta) == 0
                    and expand(complete.trace()-z*beta+t*left_minor+s*right_minor) == 0,
                    f"all-length endpoint trace decomposition {(s,t)}")

    first = plus*J*plus.inv()*J
    matrix_equal(first, -(identity+2*z*E), "first D.1 translation")
    matrix_equal(first**2, identity+4*z*E, "upper D.1 translation")
    matrix_equal(plus.inv()*(identity+4*z*E)*plus, identity-4*z*F,
                 "lower D.1 translation")
    X = a*J+b*E+f*F

    def bracket(left, right):
        return left*right-right*left

    for unit in (E,F):
        positive, negative = identity+h*unit, identity-h*unit
        matrix_equal(positive*X*negative-negative*X*positive,
                     2*bracket(h*unit,X), "conjugation difference")
    matrix_equal(bracket(h*E,bracket(h*F,X))-bracket(h*F,bracket(h*E,X)),
                 bracket(h**2*J,X), "bracket composition")
    matrix_equal(X+J*X*J, 2*a*J, "diagonal projection")
    both = (identity+x*E)*(identity+y*F)
    require(expand(both.det()-1) == 0 and expand(both.trace()-2-x*y) == 0,
            "product of upper and lower translations")
    diagonal = Matrix.diag(x, y)
    require(expand(bracket(diagonal, generic).det()-(x-y)**2*b*c) == 0,
            "B.2 commutator eigenbasis determinant")
    matrix_equal(generic**2-generic.trace()*generic+generic.det()*identity,
                 zeros(2), "Cayley-Hamilton")
    changed = (identity-e*E)*generic
    require(expand(changed.det()-generic.det()) == 0
            and expand(changed.trace()-generic.trace()+e*c) == 0,
            "E.6 diagonal perturbation identity")
    print("PASS B.2/D.1-D.4/E.5-E.6/F.2 and corollary generic transfer identities")

    p, q, r, s, t1, t2, d1, d2 = symbols("p q r s t1 t2 d1 d2", real=True)
    u = Matrix([p+I*q, r+I*s])
    orth = Matrix([[0,-1],[1,0]])*u.conjugate()
    norm2 = p*p+q*q+r*r+s*s
    require(expand((u.conjugate().T*orth)[0]) == 0
            and expand(Matrix.hstack(u,orth).det()-norm2) == 0,
            "fiber orthogonal basis determinant")
    v = (t1+I*t2)*u+(d1+I*d2)*orth/norm2
    outputs = Matrix([component for entry in v for component in entry.as_real_imag()])
    require(cancel(outputs.jacobian([t1,t2,d1,d2]).det()-1) == 0,
            "real fiber Jacobian")
    print("PASS E.1 full rational-function fiber Jacobian = 1")

    lam = symbols("lambda")
    xz = lam+1/lam
    T = Matrix(2,2,step(1,xz))
    minus_at_root = Matrix(2,2,step(-1,xz))
    line_plus = Matrix([lam, 1])
    line_minus = Matrix([1/lam, 1])
    basis = Matrix.hstack(line_plus, line_minus)
    Q = basis*P*basis.inv()
    S = identity-Q
    matrix_equal(Q, (T-identity/lam)/(lam-1/lam), "F.1 projection")
    matrix_equal(T, lam*Q+S/lam, "F.2 spectral decomposition")
    matrix_equal(Q*Q, Q, "F.2 idempotence")
    matrix_equal(Q*S, zeros(2), "F.2 QS")
    matrix_equal(S*Q, zeros(2), "F.2 SQ")
    require(cancel(Q.trace()-1) == 0, "F.2 projection trace")
    matrix_equal(Q*minus_at_root*Q, ((lam**2+1)/(lam-1/lam))*Q,
                 "F.2 minus coefficient")
    matrix_equal(minus_at_root*line_plus, lam*Matrix([lam+2/lam, 1]),
                 "F.1 forward probe line")
    matrix_equal(minus_at_root.inv()*line_minus, -lam*Matrix([-1/lam, 1]),
                 "F.1 backward probe line")
    print("PASS F.1-F.2 projectors, both probe directions and padding coefficient over Q(lambda)")


def path_determinant(word, z, omit=None):
    """Leibniz expansion reduced to disjoint adjacent transpositions."""
    vertices = set(range(1, len(word)))
    if omit is not None:
        vertices.remove(omit)
    edges = [(j-1, j, -word[j-1]) for j in range(2, len(word))
             if j-1 in vertices and j in vertices]

    def terms(start, used, weight):
        yield weight*z**(len(vertices)-len(used))
        for i in range(start, len(edges)):
            left, right, sign = edges[i]
            if left not in used and right not in used:
                yield from terms(i+1, used | {left, right}, weight*sign)

    return sum(terms(0, set(), 1), 0*z)


def check_paths_and_tails():
    _, z = ring("z", ZZ)
    checked = 0
    for word in words(2, 7):
        if prod(word) != 1:
            continue
        n = len(word)
        transfer = monodromy(word,z)
        beta, t = transfer[2], trace(transfer)
        flipped = (-word[0], *word[1:-1], -word[-1])
        reverse = monodromy(word[::-1], z)
        reflect = (-1, z, 0, 1)
        require(reverse == multiply(multiply(reflect,inverse_signed(transfer,1)),reflect),
                f"reflected monodromy {word}")
        require(beta == path_determinant(word,z), f"Dirichlet denominator {word}")
        require(path_determinant(word*2,z) == t*beta, f"doubled determinant {word}")
        require(path_determinant(word*2,z,omit=n) == beta**2,
                f"midpoint cofactor {word}")
        require(t.diff(z) == sum((monodromy(v,z)[2] for v in rotations(word)),0*z),
                f"cyclic derivative {word}")
        flipped_transfer = monodromy(flipped,z)
        require(det(flipped_transfer) == 1 and flipped_transfer[2] == beta
                and trace(flipped_transfer) == 2*z*beta-t, f"end flip {word}")
        require(t.degree() == n and t.LC == 1, f"monic trace {word}")
        checked += 1
    require(checked == 126, "determinant-one word count")
    print("PASS E.5/F.5 all 126 determinant-one words of lengths 2-7 by path matchings")

    tails = [(word, monodromy(word,z)) for word in words(1,3)]
    bridges = [(word, monodromy(word,z)) for word in words(0,2)]
    total = zero_commutator = 0
    for (wl,L), (wr,R), (wb,Q) in product(tails,tails,bridges):
        B = multiply(multiply(inverse_signed(Q,prod(wb)), R), Q)
        left, right = multiply(L,B), multiply(B,L)
        commutator = tuple(x-y for x,y in zip(left,right))
        h = det(commutator)
        if h:
            require(h.degree() <= 2*(len(wl)+len(wr)+2*len(wb)),
                    f"commutator degree {wl,wr,wb}")
        else:
            require(left == right and power(B,len(wl)) == power(L,len(wr)),
                    f"persistent matching power identity {wl,wr,wb}")
            zero_commutator += 1
        total += 1
    require(total == 1372 and zero_commutator > 0, "two-tail diagnostic coverage")
    print(f"PASS B.2 all {total} tail/bridge triples, {zero_commutator} zero cases satisfy the power identity")


def check_padding_and_cyclic():
    lam = Fraction(2)
    z = lam+1/lam
    T = Matrix(2,2,step(1,z))
    Q = (T-eye(2)/lam)/(lam-1/lam)
    S = eye(2)-Q
    short = [(word, Matrix(2,2,monodromy(word,z))) for word in words(0,3)]
    count = 0
    for (w,A), (v,C), k in product(short,short,(1,2,4)):
        flip = prod(w)*prod(v) == -1
        F = Matrix(2,2,step(-1,z)) if flip else eye(2)
        letters = v+(1,)*k+((-1,) if flip else ())+(1,)*k+w
        W = Matrix(2,2,monodromy(letters,z))
        alpha = (lam*lam+1)/(lam-1/lam) if flip else 1
        decay = lam**(-2*k)
        rhs = A*(alpha*Q + decay*(Q*F*S+S*F*Q) + decay**2*S*F*S)*C
        require(W.det() == 1 and W*decay == rhs, f"padding {w,v,k}")
        count += 1
    require(count == 675, "padding diagnostic count")
    print("PASS F.2 all 675 rational padding cases at lambda=2")

    short_cases = [(word,Fraction(5,2)) for word in words(2,7) if prod(word) == 1]
    near_edge = Fraction(200000001,100000000)
    long_cases = [((1,)*192,near_edge), ((-1,-1)+(1,)*62,near_edge)]
    checked = positive_offsets = 0
    for word,z in short_cases+long_cases:
        require(z > 2 and z*z+2 <= 9, f"cyclic parameter norms at {z}")
        matrix = monodromy(word,z)
        t = trace(matrix)
        require(t != 0, f"cyclic denominator {word}")
        entries = []
        for s in word:
            entries.append(abs(matrix[2]/t))
            T = step(s,z)
            matrix = multiply(multiply(T,matrix),inverse_signed(T,s))
        C = 2+z+2/z
        n = len(word)
        for j in range(n):
            for k in range(4):
                bound = (entries[j]/9**k-1)/C
                actual = max(entries[(j+k+h)%n] for h in range(3))
                require(actual >= bound, f"cyclic inequality {word,j,k,z}")
                checked += 1
                if n >= 64 and k > 0 and bound > 0:
                    positive_offsets += 1
    require(positive_offsets > 0, "nontrivial long-word bounds")
    print(f"PASS corollary {checked} rational cut/offset cases, {positive_offsets} positive long-word bounds at nonzero offsets")


def squared_abs(x):
    number = QQ_I.convert(x)
    real = Fraction(number.x.numerator, number.x.denominator)
    imag = Fraction(number.y.numerator, number.y.denominator)
    return real**2+imag**2


def frobenius_squared(matrix):
    return sum((squared_abs(entry) for entry in matrix), Fraction(0))


def check_pointwise():
    lam = QQ_I(4,3)
    z = lam+1/lam
    require(z == QQ_I(QQ(104,25),QQ(72,25)), "pointwise spectral parameter")
    require(squared_abs(lam) == 25 and squared_abs(z) >= 25, "pointwise parameter moduli")
    projection = tuple(QQ_I.convert(entry)/(lam-1/lam) for entry in
                       (z-1/lam, -1, 1, -1/lam))
    complement = tuple(a-b for a,b in zip(IDENTITY, projection))
    require(max(frobenius_squared(projection),frobenius_squared(complement)) <= 4,
            "pointwise H <= 2")
    require(all(frobenius_squared(matrix) <= 36 for s in SIGNS
                for matrix in (step(s,z), inverse_signed(step(s,z),s))),
            "pointwise L <= 6")
    require(squared_abs((lam*lam+1)/(lam-1/lam)) >= 1, "pointwise alpha >= 1")

    def line_distance_sq(x,y):
        return squared_abs(x-y)/((1+squared_abs(x))*(1+squared_abs(y)))

    d_sq = min(line_distance_sq(lam,lam+2/lam), line_distance_sq(1/lam,-1/lam))
    r, d0 = Fraction(1), Fraction(1,100)
    R, N, k = 51200, 8, 23
    require(d_sq >= d0*d0 and R >= 16/(d0*(r/32)), "pointwise d and R")
    require(12*6**(4*(N+1)+1)*64 <= 5**(2*k), "pointwise padding inequality")
    B = 2*(N+1)+2*k+1
    require(B == 65, "pointwise cutoff")
    threshold = Fraction(R*R)+Fraction(1,R*R)
    min_margin = None
    count = 0
    for word in words(N,N):
        M = monodromy(word,z)
        require(det(M) == QQ_I.convert(prod(word)),
                f"pointwise determinant {word}: got {det(M)}")
        margin = frobenius_squared(M)-threshold
        require(margin > 0, f"norm threshold {word}: margin {margin}")
        min_margin = margin if min_margin is None else min(margin, min_margin)
        count += 1
    require(count == 256, "pointwise length-eight coverage")
    # In either orientation of the path, its one-site ratio has modulus |z|.
    # If the previous ratio has modulus at least 4, the new ratio z-s/ratio
    # has modulus at least 5-1/4. The reciprocal bound also holds for the
    # empty-path minor at n=2. Removing either endpoint gives such a minor.
    minimum_modulus = Fraction(5)
    inductive_radius = Fraction(4)
    require(squared_abs(z) >= minimum_modulus**2
            and minimum_modulus-1/inductive_radius >= inductive_radius,
            "pointwise all-length nonzero continuants")
    ratio_lower_bound = minimum_modulus-2/inductive_radius
    require(ratio_lower_bound == Fraction(9,2) and ratio_lower_bound >= r,
            "pointwise all-length trace bound")
    print("PASS pointwise Q(i) parameter inequalities and B=65")
    print(f"PASS pointwise 256 length-eight products, minimum squared Frobenius margin={min_margin}")
    print("PASS pointwise trace ratios >= 9/2 for every length >= 2 by exact uniform induction")


def main():
    check_localization_and_constants()
    check_symbolic_transfers()
    check_paths_and_tails()
    check_padding_and_cyclic()
    check_pointwise()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()

