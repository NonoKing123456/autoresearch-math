from itertools import product
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        print("FAIL", message, flush=True)
        raise SystemExit(1)


def trim(poly):
    while poly and poly[-1] == 0:
        poly.pop()
    return poly


class Field:
    def __init__(self, p, modulus):
        self.p = p
        self.n = len(modulus)-1
        self.size = p**self.n
        self.modulus = modulus
        if p == 2:
            self.h = sum(c << i for i, c in enumerate(modulus))
            self.top = 1 << self.n
        else:
            self.bits = (4*self.n*(p-1)**2 + p).bit_length()
            self.mask = (1 << self.bits)-1
            self.low_mask = (1 << (self.bits*self.n))-1
            self.h = self.pack(modulus)
            # Reciprocal of the reversed monic modulus, modulo the n-th power
            # of the indeterminate. This recovers the quotient by reversal.
            inverse = [1]
            for j in range(1,self.n):
                inverse.append(-sum(modulus[self.n-i]*inverse[j-i] for i in range(1,j+1)) % p)
            self.reciprocal = self.pack(inverse)
            self.offset = self.pack([p*(self.n*(p-1)+1)]*self.n)

    def pack(self, digits):
        result = 0
        for d in reversed(digits):
            result = (result << self.bits) | d
        return result

    def decode(self, number):
        require(0 <= number < self.size, f"encoded element in range: {number}")
        if self.p == 2:
            return number
        digits = []
        while number:
            number, digit = divmod(number,self.p)
            digits.append(digit)
        return self.pack(digits)

    def digits(self, packed, count):
        if self.p == 2:
            return [(packed >> i)&1 for i in range(count)]
        out = []
        for _ in range(count):
            out.append(packed & self.mask)
            packed >>= self.bits
        return out

    def normalize(self, packed):
        p, step, mask = self.p, self.bits, self.mask
        out, shift = 0, 0
        while packed:
            out |= ((packed & mask) % p) << shift
            packed >>= step
            shift += step
        return out

    def add(self, a, b):
        if self.p == 2:
            return a ^ b
        return self.normalize(a+b)

    def sub(self, a, b):
        if self.p == 2:
            return a ^ b
        return self.normalize((self.offset+a-b) & self.low_mask)

    def mul(self, a, b):
        if not a or not b:
            return 0
        if a == 1 or b == 1:
            return a*b
        if self.p == 2:
            if a.bit_length() < b.bit_length():
                a, b = b, a
            result = 0
            while b:
                if b & 1:
                    result ^= a
                b >>= 1
                a <<= 1
                if a & self.top:
                    a ^= self.h
            return result
        c = a*b
        hi = c >> (self.n*self.bits)
        if not hi:
            return self.normalize(c)
        reverse = self.pack(self.digits(self.normalize(hi),self.n-1)[::-1])
        quotient_reversed = reverse*self.reciprocal
        quotient = self.pack([x % self.p for x in
                              self.digits(quotient_reversed,self.n-1)[::-1]])
        return self.normalize((self.offset+(c & self.low_mask)
                               - (quotient*self.h & self.low_mask)) & self.low_mask)

    def power(self, value, exponent):
        result = 1
        while exponent:
            if exponent & 1:
                result = self.mul(result,value)
            exponent >>= 1
            if exponent:
                value = self.mul(value,value)
        return result

    def inv(self, value):
        require(value != 0, "division by zero in extension field")
        return self.power(value,self.size-2)

    def quot(self, a, b):
        return self.mul(a,self.inv(b))

    def prime_gcd_degree(self, a, b):
        p = self.p
        while b:
            inv = pow(b[-1],-1,p)
            while len(a) >= len(b):
                lead = a[-1]*inv % p
                shift = len(a)-len(b)
                for i,v in enumerate(b):
                    a[shift+i] = (a[shift+i]-lead*v) % p
                trim(a)
            a,b = b,a
        return len(a)-1

    def check_irreducible(self):
        x = self.decode(self.p)
        y = x
        for i in range(1,self.n+1):
            if self.p != 2:
                prev = self.digits(y,self.n)
            y = self.power(y,self.p)
            if self.p != 2:
                # Cross-check the packed arithmetic on the entire sequence
                # with the coefficient-wise Frobenius and long division.
                ref = [0]*(self.p*(self.n-1)+1)
                ref[::self.p] = prev
                for j in range(len(ref)-1,self.n-1,-1):
                    if ref[j]:
                        shift = j-self.n
                        lead = ref[j]
                        for k,c in enumerate(self.modulus[:-1]):
                            ref[shift+k] = (ref[shift+k]-lead*c) % self.p
                require(y == self.pack(ref[:self.n]),
                        f"packed and plain Frobenius differ at degree {self.n}, step {i}")
            if i <= self.n//2:
                g = self.prime_gcd_degree(self.modulus[:], trim(self.digits(self.sub(y,x),self.n)))
                require(g == 0,f"reducible modulus over F_{self.p}, degree {self.n}, step {i}")
        require(y == x,f"modulus fails final Frobenius over F_{self.p}, degree {self.n}")


def root_free(k, coefficients):
    f = trim(coefficients)
    require(bool(f), "zero polynomial in root test")
    if len(f) == 1:
        return True
    inverse = k.inv(f[-1])
    f = [k.mul(inverse,c) for c in f]
    groups = {}
    for i, c in enumerate(f[:-1]):
        if c:
            groups.setdefault(c,[]).append(i)
    degree = len(f)-1

    def reduce_monic(poly):
        for index in range(len(poly)-1,degree-1,-1):
            a = poly[index]
            if a:
                shift = index-degree
                for c, positions in groups.items():
                    scale = k.mul(a,c)
                    for i in positions:
                        poly[shift+i] = k.sub(poly[shift+i], scale)
        return trim(poly[:degree])

    y = reduce_monic([0,1])
    for _ in range(k.n):
        if not y:
            break
        sparse = [0]*(k.p*(len(y)-1)+1)
        for i, v in enumerate(y):
            sparse[k.p*i] = k.power(v,k.p)
        y = reduce_monic(sparse)
    y.extend([0]*max(0,2-len(y)))
    y[1] = k.sub(y[1],1)
    a, b = f, trim(y)
    while b:
        inv = k.inv(b[-1])
        while len(a) >= len(b):
            factor = k.mul(a[-1],inv)
            shift = len(a)-len(b)
            a.pop()
            for i,c in enumerate(b[:-1]):
                if c:
                    a[shift+i] = k.sub(a[shift+i],k.mul(factor,c))
            trim(a)
        a,b = b,a
    return len(a) == 1


def graph_tests(field, q, c, ratios):
    # Eliminate the x-coordinate of a proportional pair. The common
    # factor D=(X^q-X)^(q-1) equals sum X^(i(q-1)), i=1..q.
    k = field
    one_minus_c = k.sub(1,c)
    A = [0]*(q*(q-1)+1)
    A[0] = 1
    exponents = [i*(q-1) for i in range(1,q+1)]
    for i in exponents:
        A[i] = one_minus_c
    require(root_free(k,A), f"A has a root, q={q}, n={k.n}, c={c}")
    for i,r in enumerate(ratios,1):
        rq = k.power(r,q)
        require(rq != r, f"ratio in the base field, q={q}, n={k.n}")
        poly = [0]*(q*q+1)
        poly[-1] = 1
        poly[0] = k.sub(0,rq)
        negative = k.sub(0,k.mul(rq,one_minus_c))
        for shift in exponents:
            poly[shift] = k.add(poly[shift],negative)
            poly[shift+1] = k.add(poly[shift+1],one_minus_c)
        require(root_free(k,poly), f"P has a root, q={q}, n={k.n}, ratio index={i}")
    return 1+len(ratios)


def graph_basis_ratios(k,q,b,F):
    require(len(F) == q and len(set(F)) == q and all(k.power(f,q) == f for f in F),"base field")
    B = [1,b,k.mul(b,b)]
    require(k.n % 2 == 1 or q == 4, "odd relative extension degree")
    require(k.power(b,q) != b, "graph parameter outside base field")
    # Enumerate kernels of normalized linear forms on F^3. For each
    # kernel recover a basis by solving its pivot coordinate.
    ratios = []
    for pivot in range(3):
        for tail in product(F,repeat=2-pivot):
            form = (0,)*pivot+(1,)+tail
            values = [k.sub(B[j],k.mul(form[j],B[pivot])) for j in range(3) if j != pivot]
            ratios.append(k.quot(values[1],values[0]))
    require(len(ratios)==q*q+q+1,"projective normal count")
    return ratios


ROOT = Path(__file__).resolve().parent.parent


def table(relative, width):
    for line in (ROOT / relative).read_text(encoding="utf8").splitlines():
        if line.startswith("|"):
            values = [value.strip() for value in line.strip("|").split("|")]
            if len(values) == width and values[0].isdigit():
                yield values


def binary_modulus(encoded):
    return [(encoded >> i) & 1 for i in range(encoded.bit_length())]


def check_graphs():
    binary = set()
    for m, h0, c in table("prove_work/BINARY_GRAPH_COVERS.md",3):
        m,h0,c = map(int,(m,h0,c))
        require(m not in binary and 0 < h0 < 1 << m and 1 < c < 1 << m,
                f"binary row values and uniqueness m={m}")
        k = Field(2,binary_modulus((1 << m)+h0))
        k.check_irreducible()
        b = 2
        b2 = k.mul(b,b)
        ratios = [b,b2,b^b2,k.quot(1^b2,b),k.quot(b2,1^b)]
        # Verify that the five advertised ratios meet every orbit of ratios
        # produced by the independently enumerated planes.
        transforms = [(a,b,c,d) for a,b,c,d in product(range(2),repeat=4) if a*d != b*c]
        covered = set()
        for x in ratios:
            for alpha,beta,gamma,delta in transforms:
                covered.add(k.quot((alpha*x)^beta,(gamma*x)^delta))
        require(set(graph_basis_ratios(k,2,2,(0,1))) <= covered, f"binary orbit coverage m={m}")
        count = graph_tests(k,2,c,ratios)
        binary.add(m)
        print(f"graph q=2 m={m}: irreducible; {count} root-free polynomials",flush=True)
    require(binary=={11,13,17,19,23,25,29,31,37,41,43,47,53,59,61},"binary table degrees")
    ternary = set()
    for m, h0, b, c in table("prove_work/TERNARY_GRAPH_TABLE.md",4):
        m,b,c = map(int,(m,b,c))
        h = [int(v) for v in h0.split(",")]+[1]
        require(len(h)==m+1, f"ternary modulus degree m={m}")
        k = Field(3,h)
        k.check_irreducible()
        count = graph_tests(k,3,k.decode(c),graph_basis_ratios(k,3,k.decode(b),(0,1,2)))
        ternary.add(m)
        print(f"graph q=3 m={m}: irreducible; {count} root-free polynomials",flush=True)
    require(len(ternary)==19,"19 ternary rows")
    quaternary = set()
    for row in table("prove_work/QUATERNARY_GRAPH_TABLE.md",5):
        m,h,b,c,omega = map(int,row)
        k = Field(2,binary_modulus(h))
        require(k.n == 2*m,f"quaternary modulus degree m={m}")
        k.check_irreducible()
        require(k.mul(omega,omega)^omega^1 == 0,f"quaternary parameter m={m}")
        count = graph_tests(k,4,c,graph_basis_ratios(k,4,b,(0,1,omega,omega^1)))
        quaternary.add(m)
        print(f"graph q=4 m={m}: irreducible; {count} root-free polynomials",flush=True)
    require(quaternary=={11,13},"quaternary table degrees")
    cubic = set()
    for q,p,h0,c,r in table("prove_work/GRAPH_SCALAR_TEST.md",5):
        q,p,c,r = map(int,(q,p,c,r))
        k = Field(p,[int(v) for v in h0.split(",")]+[1])
        require(k.size == q**9, f"cubic graph modulus degree q={q}")
        k.check_irreducible()
        r = k.decode(r)
        require(k.power(r,q**3) == r and k.power(r,q) != r,f"cubic graph parameter q={q}")
        count = graph_tests(k,q,k.decode(c),[r])
        cubic.add(q)
        print(f"cubic graph q={q} m=9: irreducible; {count} root-free polynomials",flush=True)
    require(cubic=={5,7,8,9,11,13,16,17,19},"all cubic graph rows")
    return binary,ternary


def row_rank(rows, p, n):
    pivots = {}
    if p == 2:
        for row in rows:
            while row:
                bit = row.bit_length()
                if bit not in pivots:
                    pivots[bit] = row
                    break
                row ^= pivots[bit]
            if not row:
                break
    else:
        for row in rows:
            for i, a in enumerate(row):
                if not a:
                    continue
                if i not in pivots:
                    inverse = pow(a,-1,p)
                    pivots[i] = [v*inverse % p for v in row]
                    break
                basis = pivots[i]
                for j in range(i,n):
                    row[j] = (row[j]-a*basis[j]) % p
            else:
                break
    return len(pivots)


def translates(k,q,rows,cosets):
    # Binary prime-field row elimination operates on packed bit vectors.
    # For repeated translates, use exact scalar logarithms to evaluate
    # products. Generate the table independently from field operations.
    p, n = k.p,k.n
    coeffs = [k.decode(a) for a in range(k.size)]
    F = [a for a in coeffs if k.power(a,q)==a]
    require(len(F)==q,f"base field fixed-point count q={q}, n={n}")
    expected_rank = 2*len(rows)
    if p == 2:
        logarithm = [-1]*k.size
        power = []
        for g in range(2,k.size):
            value = 1
            while logarithm[value] == -1:
                logarithm[value] = len(power)
                power.append(value)
                value = k.mul(value,g)
            require(value == 1,"power table cycle does not start at one")
            if len(power)==k.size-1:
                break
            for a in power:
                logarithm[a] = -1
            power.clear()
        order = k.size-1

        def multiply(a,b):
            return power[(logarithm[a]+logarithm[b])%order] if a and b else 0

        def pack_row(row):
            x,y,z = row
            return x | (y << n) | (z << (2*n))
    else:
        multiply = k.mul

        def pack_row(row):
            return sum((k.digits(value,n) for value in row),[])

    original = [pack_row(row) for row in rows]
    remaining = set(coeffs).difference(F)
    checks = 0
    if cosets and q == 4 and p == 2:
        # Enumerate all projectivities over the base field, modulo scalar.
        transforms = []
        for matrix in product(F,repeat=4):
            if next((x for x in matrix if x),0)!=1:
                continue
            a,b,c,d = matrix
            if multiply(a,d) != multiply(b,c):
                transforms.append(matrix)
        require(len(transforms)==q**3-q,"projective linear group size")
    else:
        transforms = []
    for scalar in coeffs:
        if scalar not in remaining:
            continue
        scaled = [pack_row([multiply(x,scalar) for x in row]) for row in rows]
        base = original[:] if p == 2 else [x[:] for x in original]
        rank = row_rank(base+scaled,p,3*n)
        require(rank == expected_rank,f"scalar translate rank q={q}, n={n}, scalar={scalar}, rank={rank}")
        orbit = {scalar}
        if transforms:
            orbit = set()
            for a,b,c,d in transforms:
                u = multiply(a,scalar)^b
                v = multiply(c,scalar)^d
                require(u>0 and v>0,"projectivity preserves the outside of the base field")
                orbit.add(power[(logarithm[u]-logarithm[v])%order])
            require(len(orbit)==q**3-q,"free projective scalar orbit")
        require(orbit<=remaining,"scalar orbit partition")
        remaining.difference_update(orbit)
        checks += 1
    require(not remaining,"complete scalar coverage")
    return checks,expected_rank


def coefficient_triples(text):
    return [tuple(map(int,m)) for m in re.findall(r"\((\d+),\s*(\d+),\s*(\d+)\)",text)]


def check_generators():
    inputs = [
       (2,5,2,[1,0,1,0,0,1]),(3,5,3,[1,2,0,0,0,1]),
       (4,5,2,binary_modulus((1<<10)+9)),
       (2,7,2,binary_modulus((1<<7)+3)),(3,7,3,[2,0,1,0,0,0,0,1]),
    ]
    document = (ROOT/"prove_work/SMALL_GENERATOR_WITNESSES.md").read_text(encoding="utf8")
    for q,m,p,h in inputs:
        prefix = rf"| \(({q},{m})\) |"
        candidates = [line for line in document.splitlines() if line.startswith(prefix)]
        row = next(line for line in candidates if coefficient_triples(line))
        triples = coefficient_triples(row)
        k = Field(p,h)
        k.check_irreducible()
        rows = [tuple(k.decode(v) for v in triple) for triple in triples]
        if q == 4:
            omega = next(z for z in range(2,k.size) if k.power(z,4)==z)
            rows.extend(tuple(k.mul(x,omega) for x in row) for row in rows[:])
        count, rank = translates(k,q,rows,False)
        require(count == q**m-q and rank == 2*(m+2+(m==7))*(2 if q==4 else 1),"witness dimensions")
        print(f"generators q={q} m={m}: {count} scalars, minimum rank {rank}",flush=True)
    k = Field(2,binary_modulus((1<<14)+(1<<5)+(1<<3)+3))
    k.check_irreducible()
    rows = [tuple(map(int,row)) for row in table("prove_work/QUATERNARY_DEGREE_SEVEN.md",3)]
    omega = next(z for z in range(2,k.size) if k.power(z,4)==z)
    rows.extend(tuple(k.mul(x,omega) for x in row) for row in rows[:])
    count, rank = translates(k,4,rows,False)
    require((count,rank)==(16380,40),"quaternary degree-seven witness size")
    print(f"generators q=4 m=7: {count} scalars, minimum rank {rank}",flush=True)

    split = {(2,9):[1,0,0,0,1,0,0,0,0,1], (2,15):binary_modulus((1<<15)+3),
             (3,9):[2,0,0,0,1,0,0,0,0,1], (4,9):binary_modulus((1<<18)+(1<<7)+1)}
    seen = set()
    for q,m,_,omega,triples in table("prove_work/SPLIT_SMALL_FIELDS.md",5):
        q,m,omega = map(int,(q,m,omega))
        p = 3 if q==3 else 2
        e = 2 if q==4 else 1
        k = Field(p,split[q,m])
        k.check_irreducible()
        omega = k.decode(omega)
        require(k.power(omega,q**3)==omega and k.power(omega,q)!=omega
                and (e==1 or k.power(omega,8)!=omega),f"split subfield degree q={q} m={m}")
        rows = []
        for triple in coefficient_triples(triples):
            c = [k.decode(x) for x in triple]
            for i in range(3*e):
                a = k.power(omega,i)
                rows.append(tuple(k.power(k.mul(x,a),q**j) for j,x in enumerate(c)))
        count, rank = translates(k,q,rows,True)
        require(rank == 2*e*(m+3) and count == (k.size-q)//(q**3-q if q==4 else 1),
                "split witness size")
        seen.add((q,m))
        print(f"split q={q} m={m}: {count} translate representatives, minimum rank {rank}",flush=True)
    require(seen==set(split),"all split witness rows")


def check_cover(binary,ternary):
    binary_seeds = binary|{7,9,15}
    ternary_seeds = ternary|{7,9}
    binary_gaps = [m for m in range(7,63,2) if not (m>=21 and m%3==0)
                   and not any(m%d==0 for d in binary_seeds)]
    ternary_gaps = [m for m in range(7,83,2) if not (m>=15 and m%3==0)
                    and not any(m%d==0 for d in ternary_seeds)]
    require(not binary_gaps and not ternary_gaps,f"degree gaps binary={binary_gaps}, ternary={ternary_gaps}")
    print("lift coverage: all 28 odd binary degrees from 7 through 61 and all 38 odd ternary degrees from 7 through 81")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["generators"]:
        check_generators()
    elif sys.argv[1:] == ["graphs"]:
        check_cover(*check_graphs())
    else:
        require(False, "use generators or graphs")
