"""Cold audit. Run with Python 3, standard library only.

The finite minimax LP retains labeled rays and allows every improving move.
A separate check integrates the stopped product against a fixed geometric
search phase, including its initial atom and the full infinite tail.
The finite-adversary audit discretizes the product law and computes an
additive lower bound over all labeled search orders at positive distances.
"""

from functools import lru_cache
from itertools import product
from math import ceil, exp, expm1, floor, fsum, isclose, log
from random import Random


def parameters(m, fraction):
    def denominator(log_r):
        return fsum((1 - j * log_r) * exp(j * log_r) for j in range(m))

    lo, hi = 0.0, 3 / (m - 1)
    assert denominator(lo) > 0 > denominator(hi)
    for _ in range(64):
        mid = (lo + hi) / 2
        if denominator(mid) > 0:
            lo = mid
        else:
            hi = mid
    critical = (lo + hi) / 2
    assert abs(denominator(critical)) < 1e-13 * m
    log_r = fraction * critical
    p_sum = fsum(exp(j * log_r) for j in range(m))
    alpha = p_sum / (m * log_r)
    intercept = fsum(expm1(j * log_r) for j in range(m)) / (m * log_r)
    return log_r, p_sum, alpha, intercept, denominator(log_r)


def finite_value(levels, alpha):
    """Solve the finite game by generating search paths with a DP oracle.

    Round visits down to the last target hit and delete redundant visits.
    Each remaining move advances one labeled frontier. Every path to the
    terminal state represents an all-failure plan for the finite game.
    """
    limits = tuple(map(len, levels))
    states = list(product(*(range(n + 1) for n in limits)))
    index = {s: i for i, s in enumerate(states)}
    targets = [(k, t) for k, n in enumerate(limits) for t in range(n)]
    size = len(targets)
    penalties = [alpha * (levels[k][t] - 1) for k, t in targets]
    unseen = [[a for a, (k, t) in enumerate(targets) if s[k] <= t]
              for s in states]
    moves = [[] for _ in states]
    for i, state in enumerate(states):
        for k, n in enumerate(limits):
            for nxt in range(state[k] + 1, n + 1):
                child = state[:k] + (nxt,) + state[k + 1:]
                moves[i].append((index[child], k, levels[k][nxt - 1]))

    def dot(x, y):
        return fsum(a * b for a, b in zip(x, y))

    def best_response(prior):
        # Price every step by its radius times the mass still unseen after it.
        mass = [fsum(prior[a] for a in row) for row in unseen]
        best = [0.0] * len(states)
        choice = [None] * len(states)
        for i in reversed(range(len(states) - 1)):
            best[i], choice[i] = min((z * mass[j] + best[j], (j, k, z))
                                     for j, k, z in moves[i])
        # Independently score the chosen path by recording the elapsed
        # failed cost just before the first hit of each target.
        elapsed = 0.0
        hits = {}
        i = 0
        while choice[i] is not None:
            j, k, z = choice[i]
            for t in range(states[i][k], states[j][k]):
                hits[k, t] = elapsed
            elapsed += z
            i = j
        loss = [hits[target] - p for target, p in zip(targets, penalties)]
        lower = best[0] - dot(prior, penalties)
        assert isclose(dot(prior, loss), lower, abs_tol=1e-9)
        return lower, loss

    # Shift losses so every plan costs at least 1 on a nearest target.
    # With one shifted column per plan, maximize sum(x) subject to
    # A x <= 1, x >= 0. Normalizing x gives a mixed search with shifted
    # value 1/sum(x) at optimum. The normalized dual gives a target prior.
    shift = 1 + min(penalties)
    identity = [[float(i == j) for j in range(size)] for i in range(size)]
    inverse = identity[:]  # Inverse of the current simplex basis.
    basis = [None] * size  # None represents a slack, other entries store losses.
    for _ in range(1000):
        weights = [fsum(row) for row in inverse]
        active = [i for i in range(size) if basis[i] is not None]
        prices = [fsum(inverse[i][a] for i in active) for a in range(size)]
        if min(prices) < -1e-11:
            # A slack has positive reduced cost.
            column = identity[prices.index(min(prices))]
            entering = None
        else:
            if active:
                # Check both bounds with actual probability distributions.
                prior = [max(0.0, v) for v in prices]
                total = fsum(prior)
                prior = [v / total for v in prior]
                mix = [max(0.0, weights[i]) for i in active]
                total = fsum(mix)
                upper = max(dot(mix, [basis[i][a] for i in active]) / total
                            for a in range(size))
            else:
                prior = [1 / size] * size
                upper = float("inf")
            lower, entering = best_response(prior)
            assert lower <= upper + 1e-9, (lower, upper)
            if upper - lower <= 1e-9:
                return upper
            column = [v + shift for v in entering]

        # Minimum ratio test, then pivot the entering column to a unit vector.
        direction = [dot(row, column) for row in inverse]
        _, pivot = min((max(0.0, weights[i]) / v, i)
                       for i, v in enumerate(direction) if v > 1e-12)
        new_row = [v / direction[pivot] for v in inverse[pivot]]
        for i, row in enumerate(inverse):
            if i != pivot:
                inverse[i] = [v - direction[i] * w for v, w in zip(row, new_row)]
        inverse[pivot] = new_row
        basis[pivot] = entering
    raise AssertionError("finite game failed to converge")


def audit_games():
    rng = Random(88017)
    cases = 0
    for m in (2, 3, 4):
        for fraction in (0.001, 0.65, 1.0):
            log_r, _, alpha, bound, _ = parameters(m, fraction)
            near = 1 + 1e-8
            singleton = finite_value([[near]] * m, alpha)
            exact = near * (m - 1) / 2 - alpha * (near - 1)
            assert isclose(singleton, exact, abs_tol=1e-8)
            # Distinct distances on each ray defeat any assumption of symmetry.
            levels = [[near, exp(log_r * rng.uniform(.25, 1.7)),
                       exp(log_r * rng.uniform(2, 7))] for _ in range(m)]
            coarse = finite_value([row[:2] for row in levels], alpha)
            fine = finite_value(levels, alpha)
            assert singleton <= coarse + 2e-7 and coarse <= fine + 2e-7
            assert fine <= bound + 2e-7, (m, fraction, fine, bound)
            cases += 3
    return cases


def rounded_integral(log_r, phase, previous_log, j):
    # Conditional on an earlier product r^v, integrate the next rounded
    # target radius r^(phase+ceil(v-log_r(u)-phase)) over r^-j <= u <= 1.
    # Split exactly at its jumps, integrating constant radius in the u variable.
    end = previous_log + j
    cuts = [previous_log]
    for n in range(floor(previous_log - phase), ceil(end - phase) + 1):
        if previous_log < n + phase < end:
            cuts.append(n + phase)
    cuts.append(end)
    terms = []
    for a, b in zip(cuts, cuts[1:]):
        rounded = phase + ceil((a + b) / 2 - phase)
        terms.append(exp(log_r * (rounded + previous_log - a))
                     * -expm1(-log_r * (b - a)))
    return fsum(terms)


def audit_stopped_products():
    checks = 0
    for m in (2, 3, 7, 19):
        for fraction in (0.001, 0.61, 0.999999):
            log_r, p_sum, _, _, denom = parameters(m, fraction)
            mean = m / denom
            weighted_index = fsum(j * exp(j * log_r) for j in range(1, m))
            for phase in (0, 1e-7, .37283, 1 - 1e-7):
                multipliers = []
                for j in range(1, m):
                    values = [rounded_integral(log_r, phase, v, j) / exp(v * log_r)
                              for v in (0, phase, 2.71, 8 + phase)]
                    assert all(isclose(v, j * expm1(log_r), rel_tol=5e-13)
                               for v in values)
                    multipliers.append(exp(j * log_r) * values[0] / p_sum)
                # Condition on stopping immediately or taking a multiplier
                # times an independent product. Sum failed radii directly
                # over the m possible positions in the cycle.
                start = exp(phase * log_r)
                hit_ceiling = (m / p_sum) * start + mean * fsum(multipliers)
                average = fsum((exp(h * log_r) * hit_ceiling - start)
                               / expm1(log_r) for h in range(m)) / m
                predicted = mean * weighted_index / m
                assert isclose(average, predicted, rel_tol=1e-10), (average, predicted)
                checks += 1
    return checks


def audit_discrete_adversary(m, r, subdivisions, cap, first_offset):
    """Compute a lower bound using strictly positive physical distances.

    Round each multiplier's log_r down to a multiple of 1/subdivisions.
    Cap the sum of those integer increments at cap. This gives a finite
    target law whose optimal search cost can be calculated independently
    of the survival equation, the exchange lemma and the potential.
    """
    log_r = log(r)
    step = log_r / subdivisions
    powers = [r**j for j in range(m)]
    p_sum = fsum(powers)
    stop = m / p_sum
    jumps = [0.0] * ((m - 1) * subdivisions)
    for j in range(1, m):
        for i in range(j * subdivisions):
            # Integrate the uniform u density in each logarithmic cell.
            jumps[i] += powers[j] / p_sum * exp(-i * step) * -expm1(-step)
    assert isclose(stop + fsum(jumps), 1.0, abs_tol=2e-15)

    # Condition on the first nonzero increment or the stop. Any overflow
    # is collected at the cap, where the accumulated log can never fall.
    masses = [stop / (1 - jumps[0])]
    for i in range(1, cap):
        incoming = fsum(jumps[k] * masses[i - k]
                        for k in range(1, min(i + 1, len(jumps))))
        masses.append(incoming / (1 - jumps[0]))
    masses.append(1 - fsum(masses))
    assert min(masses) > 0
    levels = [1 + first_offset] + [exp(i * step) for i in range(1, cap + 1)]
    assert 1 < levels[0] < levels[1]
    tails = [fsum(masses[i:]) for i in range(len(masses) + 1)]

    # Each coordinate counts thresholds covered on that labeled ray.
    # For a finite target set, rounding a move down to its largest new
    # hit and deleting a move without a new hit can only reduce cost.
    # Therefore these transitions include an unrestricted best response.
    @lru_cache(maxsize=None)
    def best(state):
        if min(state) == len(levels):
            return 0.0
        value = float("inf")
        for ray, old in enumerate(state):
            others = fsum(tails[count] for k, count in enumerate(state) if k != ray)
            for new in range(old + 1, len(levels) + 1):
                child = state[:ray] + (new,) + state[ray + 1:]
                value = min(value, levels[new - 1] * (others + tails[new])
                            + best(child))
        return value

    bayes = best((0,) * m) / m
    best.cache_clear()
    alpha = p_sum / (m * log_r)
    intercept = fsum(expm1(j * log_r) for j in range(m)) / (m * log_r)
    target_penalty = alpha * fsum((y - 1) * mass for y, mass in zip(levels, masses))
    lower = bayes - target_penalty
    assert lower <= intercept + 2e-10, (m, r, lower, intercept)
    return intercept - lower


def audit_lower_bounds():
    # Include the atom close to the origin and use absolute gaps so an
    # incorrect additive term cannot hide behind a large cost scale.
    for m, r, parts, cap, offset, tolerance in (
        (2, 1.5, 16, 96, 1e-10, .01),
        (2, 2.0, 12, 72, 1e-9, .04),
        (3, 1.3, 5, 19, 1e-8, .05),
        (4, 1.15, 3, 8, 1e-8, .08),
    ):
        gap = audit_discrete_adversary(m, r, parts, cap, offset)
        assert gap < tolerance, (m, r, gap, tolerance)
        print(f"Finite-adversary lower bound: m={m}, r={r:g}, additive gap={gap:.8f}")


if __name__ == "__main__":
    print(f"{audit_games()} labeled finite games passed (including the critical slope).")
    print(f"{audit_stopped_products()} fixed-phase Bayes equalities passed.")
    audit_lower_bounds()
