"""Independent, deterministic checks. Run with python verify/audit_a_check.py."""

import cmath
import math
import random


def centering(p):
    return math.exp(p * math.lgamma(1 + 1 / p))


def check_population():
    # At total size n the root grows at the next step with probability pk/n.
    # Given root size k at time T, its limit has Gamma(k, rate=exp(pT))
    # density. Apply Bayes to the discrete tree, independently of (4).
    errors = []
    for kappa in (64, 1024, 16384, 262144):
        p = 1 / kappa
        max_tv = 0.0
        for t in (0.25, 1, 2):
            q = math.exp(-t)
            for x in (-1.25, 0, 2):
                w = centering(p) + x
                # Weight for k includes the likelihood relative to Exp(1).
                weights = [0.0, math.exp(p * t - w * math.expm1(p * t))]
                immigration = p * w * math.exp(p * t)
                geometric = q
                alpha = 1 + 1 / math.e
                negbin = q ** alpha
                masses = []
                abs_errors = []
                for n in range(1, 360):
                    mass = geometric * math.fsum(weights)
                    masses.append(mass)
                    abs_errors.append(abs(mass - negbin))
                    # The Bayes-weight ratio at k+1 versus k is w exp(pT)/k.
                    weights.append(0.0)
                    for k in range(n + 1, 0, -1):
                        weights[k] = (weights[k] * (1 - p * k / n)
                                      + weights[k - 1] * immigration / n)
                    geometric *= 1 - q
                    negbin *= (n - 1 + alpha) * (1 - q) / n
                assert abs(math.fsum(masses) - 1) < 2e-13
                mean = math.fsum(i * prob for i, prob in enumerate(masses, 1))
                predicted = math.exp(t) + p * (w - 1) * math.expm1(t)
                assert abs(mean - predicted) < 2e-12
                # Summing the weight recurrence bounds the ratio of
                # consecutive masses by (1-q)*(1+immigration/n).
                # The negative binomial mass ratio decreases as well.
                next_n = len(masses) + 1
                pop_ratio = (1 - q) * (1 + immigration / next_n)
                nb_ratio = (1 - q) * (1 + (alpha - 1) / next_n)
                assert max(pop_ratio, nb_ratio) < 1
                tail_bound = (geometric * math.fsum(weights) / (1 - pop_ratio)
                              + negbin / (1 - nb_ratio))
                max_tv = max(max_tv, (math.fsum(abs_errors) + tail_bound) / 2)
        errors.append(max_tv)
    assert all(b < a for a, b in zip(errors, errors[1:])), errors
    assert errors[-1] < 2e-5, errors
    print("Conditional population, largest total variation bound per p:", errors)


def centered_poisson_exponent(a):
    # exp(ia)-1-ia at the very small weights used near u=0.
    cubic = (a ** 3 * (-1 / 6 + a ** 2 / 120) if abs(a) < 1e-3
             else math.sin(a) - a)
    return complex(-2 * math.sin(a / 2) ** 2, cubic)


def poisson_path_log_cf(terms, p, y, v):
    # Linear combination of path values at several reverse times, from
    # independent increments of the Poisson clock in forward time.
    terminal = centering(p) + y
    mean = math.fsum(c * (y + p * u * (1 - terminal * v)) for u, c in terms)
    log_cf = complex(0, mean)
    weighted_times = sorted((terminal * (1 / (p * u) - v), c * p * u)
                            for u, c in terms if u > 0)
    previous = 0.0
    for i, (clock, _) in enumerate(weighted_times):
        assert clock >= previous
        charge = math.fsum(weight for _, weight in weighted_times[i:])
        log_cf += (clock - previous) * centered_poisson_exponent(charge)
        previous = clock
    return log_cf


def check_shared_root():
    rng = random.Random(3503)
    # Included are a terminal tie, a cancelled root, repeated times,
    # probes near the infinite-time endpoint, and genuinely shared noise.
    probes = [[(0, 0, 1), (1, 0, -1)], [(0, 1, 1), (1, 1, -1)],
              [(0, 0.3, 0.6), (1, 2.7, 0.8)]]
    times = (0, 1e-8, 0.1, 0.8, 1.1, 4)
    for _ in range(30):
        probes.append([(rng.randrange(2), rng.choice(times), rng.uniform(-1, 1))
                       for _ in range(6)])
    root, levels = -0.5, (-0.5, 1.25)
    errors = []
    for kappa in (128, 2048, 32768, 524288):
        p = 1 / kappa
        rates = [math.exp(1 + dz * math.sqrt(p)) for dz in (-0.8, 0.7)]
        largest = 0.0
        for probe in probes:
            log_cf = poisson_path_log_cf([(u, -c) for _, u, c in probe], p, root, 1)
            for j in range(2):
                terms = [(u, c) for who, u, c in probe if who == j]
                log_cf += poisson_path_log_cf(terms, p, levels[j], rates[j])
            mean = math.fsum(c * (levels[j] - root - (1 - 1 / math.e) * u)
                             for j, u, c in probe)
            variance = math.fsum(c * d * (1 + (j == k)) * min(u, v) / math.e
                                 for j, u, c in probe for k, v, d in probe)
            target = cmath.exp(complex(-variance / 2, mean))
            largest = max(largest, abs(cmath.exp(log_cf) - target))
        errors.append(largest)
    assert all(b < a for a, b in zip(errors, errors[1:])), errors
    assert errors[-1] < 0.003, errors
    print("Two-rival joint characteristic function, largest errors:", errors)


def check_early_block():
    # Integrate the exact geometric exceedance count at q=a directly.
    # In v=exp(ps) its integral over 0<v<1/a is k*a^(-k)*Beta(k,j+1).
    # Subtracting v<1 gives the physical birth times s>=0.
    # Compare its logarithm with the fixed-U asymptotic obtained at v=e.
    errors = []
    for k in (512, 2048, 8192, 32768, 131072):
        p = 1 / k
        b = centering(p)
        largest = 0.0
        for x in (-1.25, 0, 1.5):
            w = b + x
            for window in (0.25, 1, 8, 24):
                a = p * window
                cutoff = w * (1 - 1.2 * a) / a
                j = math.floor(cutoff)
                fraction = cutoff - j
                # Divide the beta product by k!/w^k first for stability.
                log_total = -k * math.log1p(x / b) - math.fsum(
                    math.log1p(-1.2 * a + a / w * (i - fraction))
                    for i in range(1, k + 1))
                # On [0,1/2] integrate k*v^(k-1); on [1/2,1] bound
                # (1-av)^j by its value at 1/2. Both terms are positive.
                missing = 0.5 ** k + math.exp(j * math.log1p(-a / 2))
                relative = missing * math.exp(-log_total)
                assert relative < 1e-12
                log_lower = log_total + math.log1p(-relative)
                limit = -math.e * x - (math.e / 2 - 1.2) * window
                largest = max(largest, abs(log_lower - limit), abs(log_total - limit))
        errors.append(largest)
    assert all(b < a for a, b in zip(errors, errors[1:])), errors
    assert errors[-1] < 0.01, errors
    print("Early-window exact exceedance intensity, largest log errors:", errors)


if __name__ == "__main__":
    check_population()
    check_shared_root()
    check_early_block()
