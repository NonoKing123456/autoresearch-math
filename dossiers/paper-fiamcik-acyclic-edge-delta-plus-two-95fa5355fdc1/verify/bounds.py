"""Rational endpoint checks for the resource sums. No input files."""
from fractions import Fraction as F


def require(condition, label):
    if not condition:
        print("FAILED", label)
        raise SystemExit(1)


q = F(6, 5)
budget = F(1, 12)
# min(2048*k^2, 10^6*k)/k is nondecreasing on k >= 2.
degree_factor = min(2048 * 2, 10**6)
n0 = 2 * degree_factor
rho = F(1, degree_factor)
require(n0 == 8192 and rho == F(1, 4096), "domain")
factor = q * (1 - budget)**2
require(factor == F(121, 120) and factor > 1, "avoidance")
print("n_min =", n0, "k/n <=", rho, "avoidance factor =", factor)

# Each additional pair of cycle edges contributes a geometric factor.
# Start at length 4 with one entry index fixed, and two free colors.
b = 3 * q * F(n0, n0 - 1)
ratio = 4 * rho * b**2
first = 4 * rho * 3**3 * (q * F(n0, n0 - 1))**4
require(first == b**2 * ratio / 3, "four-cycle term")
require(b < F(361, 100) and ratio < F(13, 1000) < 1, "cycle ratio")
cycle = first / (1 - ratio)
require(cycle < F(361, 100)**2 / 3 * F(13, 987) < F(58, 1000), "cycle tail")
incoming = q**2 * 3 * rho
row_local = q**4 * 2 * (3 * rho)**2
row_remote = q**4 * 3 * 2 * 3 * rho
hole = 2 * q**2 * rho
print("I, C, D-row, D-hole upper bounds =", incoming, cycle, row_local + row_remote, hole)

# s/n = x. The binomial ratio is bounded by x/(1-x).
cut = F(1, 100)
prefactor = cut / (1 - cut)
small_base = 3**2 * q**3 * (cut + 3 * 3 * 2 * q * rho)
require(prefactor == F(1, 99) and small_base < F(1, 4), "small sets")
small_sum = prefactor * F(1, 4)**3 / (1 - F(1, 4))
print("small H base <=", small_base, "small sum <=", small_sum)

# For the large-set base, d log(base)/d log(x) = 1 - sqrt(d/x).
d = 9 * 3 * q * rho
require(0 < d < cut, "increasing large-set base")
end = F(1, 2)
exp_squared = 4 * d / end
t = F(13, 50)
require(0 < exp_squared < t**2 < 1, "exponential argument")
large_base = q**3 * end / (2 * (1 - t))
require(large_base < F(3, 5), "geometric majorant for exp")
s0 = int(n0 * cut) + 1
growth = F(5, 4)
require(s0 == 82 and 2*s0 + 1 <= growth**s0, "linear factor base")
require(1 + F(2, 2*s0 + 1) <= growth, "linear factor step")
tail_ratio = growth * F(3, 5)
require(tail_ratio == F(3, 4), "tail ratio")
large_sum = tail_ratio**s0 / (1 - tail_ratio)
h_one = small_sum + large_sum
require(h_one < F(1, 1000), "one H sum")
print("d =", d, "exponent squared <=", exp_squared, "large H base <=", large_base)
print("s_min =", s0, "tail ratio =", tail_ratio, "H per direction < 1/1000")

charges = [incoming, cycle, row_local + row_remote, hole, 3 * h_one]
caps = [F(i, 1000) for i in (2, 58, 10, 1, 3)]
for label, cost, cap in zip(("I", "C", "D-row", "D-hole", "H"), charges, caps):
    require(cost < cap, label)
total = sum(caps, F(0))
require(sum(charges, F(0)) < total == F(37, 500) < budget, "total")
print("total <", total, "<", budget, "with slack", budget - total)
print("ALL CHECKS PASSED")
