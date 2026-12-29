"""Independent exact checks for the stockout-calibrated threshold theorem."""

from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from math import comb, factorial


ZERO = Fraction(0)
ONE = Fraction(1)


def require(condition, details):
    if not condition:
        print(f"FAILED {details}", flush=True)
        raise SystemExit(1)


def mean(weights, payoff):
    return sum((weight * payoff(d) for d, weight in enumerate(weights)), Fraction(0))


def utilization(k, d):
    return Fraction(min(d, k), k)


def acceptance(k, d):
    return min(ONE, Fraction(k, d + 1))


def bernoulli_mass(probabilities):
    mass = [ONE]
    for p in probabilities:
        updated = [ZERO] * (len(mass) + 1)
        for d, weight in enumerate(mass):
            updated[d] += weight * (1 - p)
            updated[d + 1] += weight * p
        mass = updated
    return mass


def binomial_mass(m, p):
    return [comb(m, d) * p**d * (1 - p)**(m - d) for d in range(m + 1)]


def tail(weights, k):
    return sum(weights[k:], Fraction(0))


def inductive_identity():
    # Both sides have degree at most two in each independent indeterminate.
    # This Cartesian grid proves polynomial equality by univariate interpolation.
    count = 0
    for j, h, p, q, w, x, y, z in product(range(-1, 2), repeat=8):
        left = (q*h*y + p*j*x)**2 - (q*(h+1)*x + p*(j-1)*w)*(q*(h-1)*z + p*(j+1)*y)
        right = ((q*y - p*x)**2
                 + q*q*(h*h-1)*(y*y-x*z)
                 + p*p*(j*j-1)*(x*x-w*y)
                 + p*q*(j-1)*(h-1)*(x*y-w*z))
        require(left == right, ("normalized Bernoulli inductive identity", j, h, p, q, w, x, y, z))
        count += 1
    print(f"Normalized Bernoulli inductive identity certified on {count} interpolation nodes.")


def equal_tail_checks():
    grid = (ZERO, Fraction(1, 4), Fraction(1, 2), Fraction(3, 4), ONE)
    feasible = 0
    boundary = 0
    strict_heterogeneous = 0
    for m in range(1, 8):
        for k in range(1, m+1):
            for p in grid[1:-1]:
                reference = binomial_mass(m, p)
                target = tail(reference, k)
                for prefix in combinations_with_replacement(grid, m-1):
                    partial = bernoulli_mass(prefix)
                    low, pivotal = tail(partial, k), partial[k-1]
                    if pivotal == 0:
                        if low != target:
                            continue
                        final = ZERO
                    else:
                        final = (target - low) / pivotal
                    if final < 0 or final > 1:
                        continue
                    case = (m, k, p, prefix, final)
                    mass = bernoulli_mass((*prefix, final))
                    require(sum(mass, Fraction(0)) == 1 and tail(mass, k) == target,
                            ("probability and equal tail", case))
                    total = ZERO
                    for d, (left, right) in enumerate(zip(mass, reference)):
                        total += left - right
                        require((total <= 0 if d < k else total >= 0),
                                ("conditional stochastic order", case, d, total))
                    actual_u = mean(mass, lambda d: utilization(k, d))
                    actual_a = mean(mass, lambda d: acceptance(k, d))
                    ref_u = mean(reference, lambda d: utilization(k, d))
                    ref_a = mean(reference, lambda d: acceptance(k, d))
                    require(actual_u >= ref_u and actual_a >= ref_a,
                            ("equal-tail payoffs", case, actual_u, actual_a, ref_u, ref_a))
                    feasible += 1
                    boundary += int(any(q in (0, 1) for q in (*prefix, final)))
                    strict_heterogeneous += int(actual_u > ref_u and actual_a > ref_a)
    print(f"Equal-tail conditional orders and both payoff inequalities passed for {feasible} rational cases "
          f"({boundary} with 0/1 trials, {strict_heterogeneous} with strict improvement in both payoffs).")


def arrivals_check():
    laws = (
        ((0, Fraction(1, 2)), (1, Fraction(1, 4)), (4, Fraction(1, 4))),
        ((1, Fraction(2, 3)), (2, Fraction(1, 3))),
        ((0, ONE),),
        ((1, Fraction(1, 3)), (5, Fraction(2, 3))),
        ((0, Fraction(1, 5)), (2, Fraction(1, 5)), (5, Fraction(3, 5))),
    )
    instances = 0
    for n in range(1, len(laws)+1):
        orders = tuple(permutations(range(n)))
        for cutoff, rho in product((0, 1, 2, 5), (ZERO, Fraction(1, 3), ONE)):
            outcomes = []
            for law in laws[:n]:
                states = []
                for value, weight in law:
                    if value == cutoff:
                        if rho != 1:
                            states.append((value, False, weight * (1-rho)))
                        if rho != 0:
                            states.append((value, True, weight * rho))
                    else:
                        states.append((value, value > cutoff, weight))
                outcomes.append(states)
            probabilities = [sum((w for _, flag, w in states if flag), Fraction(0)) for states in outcomes]
            surplus = [sum((w * max(v-cutoff, 0) for v, w in law), Fraction(0)) for law in laws[:n]]
            mass = bernoulli_mass(probabilities)
            for k in range(1, n+1):
                online, offline, observed_tail = ZERO, ZERO, ZERO
                for scenario in product(*outcomes):
                    values, flags, weights = zip(*scenario)
                    weight = ONE
                    for factor in weights:
                        weight *= factor
                    sorted_values = sorted(values, reverse=True)
                    offline_value = sum(sorted_values[:k], Fraction(0))
                    require(offline_value <= k*cutoff + sum((max(v-cutoff, 0) for v in values), Fraction(0)),
                            ("pointwise offline cap", values, k, cutoff))
                    offline += weight * offline_value
                    observed_tail += weight * (flags.count(True) >= k)
                    order_total = 0
                    for order in orders:
                        selected = [values[i] for i in order if flags[i]][:k]
                        for value in selected:
                            order_total += value
                    online += weight * Fraction(order_total, len(orders))
                predicted = k*cutoff*mean(mass, lambda d: utilization(k, d))
                for i, excess in enumerate(surplus):
                    other = bernoulli_mass(probabilities[:i] + probabilities[i+1:])
                    predicted += excess * mean(other, lambda d: acceptance(k, d))
                require(online == predicted and observed_tail == tail(mass, k)
                        and offline <= k*cutoff + sum(surplus, Fraction(0)),
                        ("direct online/offline enumeration", n, cutoff, rho, k, online, predicted))
                instances += 1
    print(f"Direct valuation, tie-coin and arrival-order enumeration matched the payoff and stockout identities in {instances} cases.")


def poisson_bounds(k):
    last = 6*k + 60
    weights = [ONE]
    for j in range(1, last+2):
        weights.append(weights[-1] * Fraction(k, j))
    exponential_lower = sum(weights[:last+1], Fraction(0))
    remainder_upper = weights[-1] / (1 - Fraction(k, last+2))
    inverse_lo = ONE / (exponential_lower + remainder_upper)
    inverse_hi = ONE / exponential_lower
    small = sum(weights[:k], Fraction(0))
    s = (1 - small*inverse_hi, 1 - small*inverse_lo)
    gamma = (1 - weights[k]*inverse_hi, 1 - weights[k]*inverse_lo)
    deficit_u = sum(((1-utilization(k, j))*weights[j] for j in range(k)), Fraction(0))
    deficit_a = sum(((1-acceptance(k, j))*weights[j] for j in range(last+1)), Fraction(0))
    require(weights[k-1] == weights[k] == deficit_u, ("Poisson utilization identity", k))
    require(deficit_a <= weights[k] <= deficit_a + remainder_upper,
            ("Poisson acceptance deficit enclosure", k))
    require(ZERO < s[0] <= s[1] < ONE and ZERO < gamma[0] <= gamma[1] < ONE,
            ("Poisson constants interior", k))
    return s, gamma


def poisson_slope_coefficients(k):
    # If L(x)=k-exp(-x)B(x), then L'=exp(-x)(B-B').
    # Check B-B'=S_{k-1} and B+x*S_{k-1}=k*S_k coefficientwise.
    s = [Fraction(1, factorial(j)) for j in range(k)]
    b = [(k-j)*s[j] for j in range(k)] + [ZERO]
    for j in range(k):
        require(b[j] - (j+1)*b[j+1] == s[j], ("Poisson marginal utilization coefficient", k, j))
    shifted_s = [ZERO] + s
    for j in range(k+1):
        require(b[j] + shifted_s[j] == Fraction(k, factorial(j)), ("Poisson sharpness slope coefficient", k, j))


def inverse_bracket(increasing, target, steps=32):
    lo, hi = ZERO, ONE
    require(increasing(lo) <= target[0] <= target[1] <= increasing(hi), ("initial root bracket", target))
    for _ in range(steps):
        midpoint = (lo+hi)/2
        value = increasing(midpoint)
        if value < target[0]:
            lo = midpoint
        elif value > target[1]:
            hi = midpoint
        elif value == target[0] == target[1]:
            return midpoint, midpoint
        else:
            break
    require(increasing(lo) <= target[0] and increasing(hi) >= target[1], ("final root bracket", target))
    return lo, hi


def poisson_comparisons():
    strict_count = 0
    equality_count = 0
    for k in range(1, 13):
        poisson_slope_coefficients(k)
        s, gamma = poisson_bounds(k)
        if k == 1:
            require(s == gamma, "k=1 exact Poisson expression")
        for n in range(k, 13):
            p_lo, _ = inverse_bracket(lambda p: tail(binomial_mass(n, p), k), s)
            u_lo = mean(binomial_mass(n, p_lo), lambda d: utilization(k, d))
            if n == k:
                q_lo = ONE
            else:
                _, p_hi = inverse_bracket(lambda p: tail(binomial_mass(n-1, p), k), s)
                q_lo = mean(binomial_mass(n-1, p_hi), lambda d: acceptance(k, d))
            if k >= 2:
                require(min(u_lo, q_lo) > gamma[1], ("strict finite-n Poisson improvement", n, k))
                strict_count += 1
            else:
                require(q_lo > gamma[1], ("k=1 acceptance coefficient", n))
                equality_count += 1
    print("Poisson shift bounds and static-threshold sharpness slope coefficients passed for k=1 through 12.")
    print(f"Poisson intervals certified both strict finite-n coefficient comparisons in {strict_count} pairs "
          f"and the k=1 minimum in {equality_count} pairs (n <= 12).")


def sharpness_witnesses():
    cases = 0
    for n in range(2, 9):
        m = n-1
        for k in range(1, n):
            for s in (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)):
                p_lo, p_hi = inverse_bracket(lambda p: tail(binomial_mass(m, p), k), (s, s))
                target_lo = mean(binomial_mass(m, p_hi), lambda d: acceptance(k, d))
                target_hi = mean(binomial_mass(m, p_lo), lambda d: acceptance(k, d))
                for epsilon in (Fraction(1, 64), Fraction(1, 1024)):
                    def mixed_tail(p):
                        mass = binomial_mass(m, p)
                        return tail(mass, k) + epsilon*mass[k-1]

                    rho_lo, rho_hi = inverse_bracket(mixed_tail, (s, s))
                    require(rho_lo <= p_hi, ("spike calibration monotonicity", n, k, s, epsilon))
                    low_mass, high_mass = binomial_mass(m, rho_lo), binomial_mass(m, rho_hi)
                    high_value = epsilon**-2
                    offline = (1-epsilon)*k + epsilon*(high_value+k-1)
                    prize = epsilon*(high_value-1)

                    def capped_payoff(mass):
                        return mean(mass, lambda d: (1-epsilon)*min(d, k) + epsilon*min(d+1, k))

                    a_lo = mean(high_mass, lambda d: acceptance(k, d))
                    a_hi = mean(low_mass, lambda d: acceptance(k, d))
                    ratio_lo = (capped_payoff(low_mass) + prize*a_lo) / offline
                    ratio_hi = (capped_payoff(high_mass) + prize*a_hi) / offline
                    rho_error = max(abs(rho_lo-p_hi), abs(rho_hi-p_lo))
                    bound = k*epsilon + m*rho_error + (target_hi-target_lo)
                    require(max(ratio_hi-target_lo, target_hi-ratio_lo) <= bound,
                            ("rare-spike approach to sharp coefficient", n, k, s, epsilon))
                    cases += 1
    print(f"Rare-spike calibration and payoff convergence bounds passed for {cases} exact interval cases.")


if __name__ == "__main__":
    inductive_identity()
    equal_tail_checks()
    arrivals_check()
    poisson_comparisons()
    sharpness_witnesses()
    print("ALL CHECKS PASSED")
