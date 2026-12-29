from fractions import Fraction as Q
from functools import cache
from itertools import product
from math import comb, factorial


def require(condition, label):
    if not condition:
        print(f"FAIL {label}", flush=True)
        raise SystemExit(1)


def polynomial_equal(lhs, rhs, degrees, label):
    # A polynomial of coordinate degree d vanishing on d+1 distinct
    # points per axis is identically zero by iterating univariate uniqueness.
    for coordinates in product(*(range(degree + 1) for degree in degrees)):
        require(lhs(*coordinates) == rhs(*coordinates), f"{label} at {coordinates}")
    print(f"PASS polynomial identity {label}")


def identities():
    polynomial_equal(
        lambda h, x: (1 - h*x)*(2 + (1 - 2*h)*x) + (x - 2)*(1 + (1 - 2*h)*x),
        lambda h, x: (1 - h)*(1 - 2*h)*x*x,
        (2, 2), "R7, after common binomial factor")
    polynomial_equal(
        lambda n, p: n*(1 + (n - 2)*p) - (2 + (n - 2)*p),
        lambda n, p: (n - 2)*(1 + (n - 1)*p),
        (2, 1), "Q1, tangent at largest contact")
    polynomial_equal(
        lambda h, x: 2*x - (2 + x)*(x - x*x*Q(1, 2)),
        lambda h, x: x**3*Q(1, 2),
        (0, 3), "first-order binomial-minus-Poisson coefficient")
    polynomial_equal(
        lambda beta, rho, mu, drift: (
            drift*(1 - (2*(1 - beta) - rho))
            + 2*((2*(1 - beta) - rho)*mu - drift*beta)
            - ((2*(1 - beta) - rho)*mu - rho*mu - drift*(1 - rho))),
        lambda beta, rho, mu, drift: 2*(1 - beta)*mu,
        (1, 1, 1, 1), "R2 from the adjoint boundary values")
    polynomial_equal(
        lambda g, b, s, r, mu, drift: (
            drift*(1 - s) + 2*s*mu - 2*drift - (s - r)*mu
            + drift*(1 - r) - g*(2 - b)*(mu - drift)),
        lambda g, b, s, r, mu, drift: (s + r - g*(2 - b))*(mu - drift),
        (1, 1, 1, 1, 1, 1), "R10 cancellation before contact substitution")


def analytic_constants():
    n = 17501
    h = Q(1, n)
    e_lower = sum((Q(1, factorial(k)) for k in range(6)), Q(0))
    require(e_lower > Q(19, 7) > Q(27, 10) > Q(8, 3), "Taylor lower bounds for e")
    require(Q(19, 7)**25 > (14*n)**2, "R3 logarithm bound")
    require(Q(10*n, 9*(n - 1)) <= Q(28, 25), "R3 logarithm multiplier")
    require(14*h < Q(1, 100), "R8 logarithm remainder domain")
    require(225*h < Q(1, 5), "R8 |L| coefficient and exponential domain")
    require(Q(3, 5)*225*h < Q(1, 2), "R8 exponential remainder domain")
    require(Q(1, 3)/(1 - Q(14)*h) <= Q(1, 2), "R8 cubic log tail coefficient")
    require(Q(1, 2)/(1 - Q(14)*h) <= 1, "R8 quadratic log tail coefficient")
    require((Q(1, 2) + Q(9, 25)) <= 1, "R8 first exponential remainder coefficient")
    require(5**5 / Q(27, 10)**4 < 60, "R8 analytic envelope maximum")
    require((2*3 + 5)*60 == 660, "R8 universal error constant")
    floor = Q(837, 1000)
    require(2*(1 - floor)*(1 + Q(2, n - 2)) < Q(327, 1000), "R10 occupation")
    require(2*h*14 < Q(2, 1000), "R10 finite contact displacement")
    require(1 - Q(327, 1000) - Q(2, 1000) == Q(671, 1000), "R10 ordinary field")
    adjoint = h*(5*14**2 + 8*14)
    require(adjoint == Q(1092, n) < Q(63, 1000), "R16 adjoint error")
    require(2*(1 + h*14)*Q(63, 1000) < Q(127, 1000), "R17 propagated error")
    require(4*h*14 < Q(4, 1000), "R17 two displacement terms")
    coefficient = Q(8, 25)*Q(671, 1000) - Q(4, 1000) - Q(127, 1000)
    require(floor > Q(5, 6) and coefficient > 0, "R17 initial field lower bound")
    margin = coefficient*Q(5, 6) - 660*h
    require(margin > Q(3, 100) > Q(2, 100), "R17 decisive uniform margin")
    require(Q(21, 25) - Q(8371482, 10**7) > h/100, "R1 high-ratio case")
    print(f"PASS R3/R8/R10/R16/R17 universal rational constants, R17 margin={margin}>3/100")

    require(Q(40, 63) + Q(2, 80) < Q(2, 3) and Q(576, 1000) < Q(2, 3),
            "Appendix A sharper transfer")
    require(3*(Q(9, 10) - Q(1, 3))**2 < 1, "Appendix A AM–GM coefficient")
    require((Q(8, 3) - 1)**2 > Q(8, 3), "Appendix A geometric-series endpoint")
    require(Q(27, 10)**12 > 140000 > Q(105, 8)*(5000 - 2),
            "Q6 base case exponential bound")
    require(Q(9*(5000 - 1), 1000) > 12 and Q(9, 1000) > Q(1, 5000 - 2),
            "Q6 linear-minus-log comparison is increasing")
    require(1 + Q(9, 10) + Q(9, 10)**2 / 2 > 2,
            "Q6 envelope maximum 10 exp(-9/10) < 5")
    require(Q(10, 9) < Q(6, 5) and Q(10*5000, 9*(5000 - 2)) < Q(6, 5),
            "Q2 logarithm multipliers")
    require(Q(21, 4)*Q(100, 99)**2 < 6, "Q5 initial field")
    require(1 - Q(16, 225) > Q(837172, 10**6) + Q(1, 20), "H4 positive layer compactness")
    require(Q(8, 3)**4 > 40 and Q(8, 3)**14 > 4*130000 and Q(8, 3)**17 > 100*130000,
            "K3 explicit coefficient logarithms")
    require(2*(800 + 14) + 8*34 == 1900 and 1900 + 8*804 + 16 < 9200 - 800,
            "K3 explicit uniform coefficient floor")
    print("PASS numerical comparisons for Appendices A, H, K and Q")


def enumerate_bellman():
    checked = 0
    marks = (0, 1, 3, 7)
    for weights in ((1, 1, 1, 1), (4, 2, 1, 1), (27, 0, 0, 1), (0, 1, 3, 2)):
        probabilities = [Q(w, sum(weights)) for w in weights]

        @cache
        def tree(horizon, slots):
            if horizon == 0 or slots == 0:
                return Q(0)
            reject = tree(horizon - 1, slots)
            accept = tree(horizon - 1, slots - 1)
            return sum((p * max(mark + accept, reject) for mark, p in
                        zip(marks, probabilities, strict=True)), Q(0))

        def field(z, offers, values=marks):
            return offers * sum((p*max(0, value-z)
                                for p, value in zip(probabilities, values, strict=True)), Q(0))

        for n in range(2, 7):
            cap = tree(n - 1, 1)
            drift = field(cap, n)
            capped = tuple(min(mark, cap) for mark in marks)
            v1 = v2 = Q(0)
            for step in range(n):
                v1, v2 = (v1 + (drift + field(v1, n, capped))/n,
                          v2 + (drift + field(v2 - v1, n, capped))/n)
                require((v1, v2) == (tree(step + 1, 1), tree(step + 1, 2)),
                        f"H1 cap disagrees with the decision tree at n={n}, step={step+1}")
            for p in probabilities:
                capped_count = sum((min(r, 2)*comb(n, r)*p**r*(1-p)**(n-r)
                                    for r in range(n+1)), Q(0))
                require(capped_count == 2 - (1-p)**(n-1)*(2 + (n-2)*p),
                        f"binomial capped count at n={n}, p={p}")
            checked += 1
    print(f"PASS cap reduction against exact decision trees and capped-count sums ({checked} cases)")


def enumerate_clipping():
    checked = 0
    n = 4
    for x0 in (Q(1), Q(2), Q(3)):
        for first_two in product((Q(0), x0/2, x0), repeat=3):
            a, b, c = first_two
            original = ((Q(0), a), (b, c), (x0/2, Q(n)), (Q(n), Q(n)))
            clipped = ((Q(0), a), (b, c), (x0/2, x0), (x0, x0))
            partition = sorted({Q(0), x0/2, x0, Q(n)})
            pieces = [(hi, (hi - lo)/n) for lo, hi in zip(partition, partition[1:])]

            @cache
            def count(schedule, layer, i=0, slots=2):
                if i == n or slots == 0:
                    return Q(0)
                total = Q(0)
                for right, weight in pieces:
                    accepts = int(right <= schedule[i][slots - 1])
                    total += weight * (accepts * (right <= layer)
                                       + count(schedule, layer, i + 1, slots - accepts))
                return total

            for layer in (x0/2, x0):
                require(count(original, layer) == count(clipped, layer),
                        f"R5 coverage preservation x0={x0}, schedule={first_two}, layer={layer}")
                checked += 1
            require(count(clipped, x0) == count(clipped, n), "R5 saturation after clipping")
    print(f"PASS forced-state clipping against exact quantile-tree counts ({checked} configurations)")


def main():
    identities()
    analytic_constants()
    enumerate_bellman()
    enumerate_clipping()


if __name__ == "__main__":
    main()

