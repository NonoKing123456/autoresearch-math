"""Cold audit via joint missing-sum probabilities. Standard library only.

Run with python verify/audit_a_check.py. The second moment calculation
uses the original missing events directly, without a chaos expansion.
"""

from decimal import Decimal, localcontext
from fractions import Fraction
from itertools import combinations, islice
from math import ceil, log, log1p


def path_probabilities(p):
    """P_n: a Bernoulli path on n vertices has no two adjacent 1s."""
    one = p**0
    absent, occupied_then_absent = 1 - p, p * (1 - p)
    previous, current = one, one
    while True:
        yield previous
        previous, current = current, absent * current + occupied_then_absent * previous


def joint_probability(s, t, p, path):
    # Reflections about s/2 and t/2 group [0,t] by residues modulo t-s.
    # There are j residues of length k+1 and d-j of length k. Within
    # each block, t-x reverses residue order. Two distinct partner
    # residues of length n form a path on 2n vertices: alternating
    # reflections move by d. A central unpaired residue gives a path
    # of length n with one end forced absent by a diagonal sum.
    d = t - s
    k, j = divmod(t + 1, d)

    def block(n, count):
        pairs, middle = divmod(count, 2)
        return path[2 * n]**pairs * ((1 - p) * path[n - 1])**middle

    return block(k + 1, j) * block(k, d - j)


def check_small_pairs(size, p):
    """Direct cube probabilities, including zero and all even diagonals."""
    counts = {(s, t): 0 for s, t in combinations(range(size), 2)}
    for mask in range(1 << size):
        selected = [i for i in range(size) if mask & (1 << i)]
        sums = {i + j for i in selected for j in selected}
        missing = [n for n in range(size) if n not in sums]
        weight = p.numerator**len(selected) * (p.denominator - p.numerator)**(size - len(selected))
        for pair in combinations(missing, 2):
            counts[pair] += weight
    path = list(islice(path_probabilities(p), 2 * size + 3))
    for (s, t), numerator in counts.items():
        direct = Fraction(numerator, p.denominator**size)
        assert direct == joint_probability(s, t, p, path), (p, s, t, direct)
    return len(counts)


def joint_sum(p):
    """Sum P(M_s M_t) over s<t; bound the scaled second moment tail."""
    q = 1 - p*p
    # P_n <= q^floor(n/2) by testing disjoint edges. For k>K with
    # q^K <= 1/2, each geometric denominator below is >= 1/2.
    # The kth product is then <= 16 q^floor((k-1)/2). Multiplying
    # the summed bound by 2*p^2 gives at most 64*q^floor(K/2).
    cutoff = 2 * ceil(log(1e-10 / 64) / log1p(-float(p*p)))
    assert 64 * q**(cutoff // 2) <= Decimal("1.00001e-10")
    slow = path_probabilities(p)
    even = islice(path_probabilities(p), 2, None, 2)
    path_previous, path_even = next(slow), next(even)
    total = Decimal(0)
    for k in range(1, cutoff + 1):
        path_current, path_next_even = next(slow), next(even)
        # Sum joint_probability over j>=0, b=d-j>=1 independently.
        # s=(k-1)(b+j)+j-1 excludes precisely (k=1,j=0).
        long_block = (1 + (1 - p)*path_current) / (1 - path_next_even)
        short_block = (path_even + (1 - p)*path_previous) / (1 - path_even)
        total += (long_block - int(k == 1)) * short_block
        path_previous, path_even = path_current, path_next_even
    return total


def linear_variance(p):
    # Changing X_i from 0 to 1 subtracts w_n*p/q in expectation for
    # n>=i, n!=2i, and q^i for n=2i. On i=2k+e its influence is
    # -A*q^k-B*q^(2k); sum its square over k separately for each e.
    a, q = 1 - p, 1 - p*p
    result = Decimal(0)
    for A, B in (((a + q)/(p*q), 1/(1+p)), ((1+a)/p, q/(1+p))):
        result += A*A/(1-q**2) + 2*A*B/(1-q**3) + B*B/(1-q**4)
    return p*a*result


def check_sparse_variances():
    with localcontext() as ctx:
        ctx.prec = 42
        residual_errors, total_errors = [], []
        for denominator in (20, 40, 80, 160):
            p = Decimal(1) / denominator
            mean = (2 - p - p*p) / (p*p)
            variance = mean + 2 * joint_sum(p) - mean*mean
            residual = p*p * (variance - linear_variance(p))
            correction = p*p * variance - 4/p
            residual_errors.append(abs(residual - Decimal(7)/3))
            total_errors.append(abs(correction + 3))
            print(f"p=1/{denominator}: scaled residual {residual:.8f}, "
                  f"total variance correction {correction:.8f}")
        for errors in (residual_errors, total_errors):
            assert all(y < x for x, y in zip(errors, errors[1:])), errors
            assert errors[-1] < Decimal(".05"), errors


if __name__ == "__main__":
    checked = sum(check_small_pairs(12, p) for p in
                  (Fraction(1, 101), Fraction(2, 5), Fraction(99, 100)))
    print(f"{checked} exact joint-event probabilities agree with cube enumeration.")
    check_sparse_variances()
