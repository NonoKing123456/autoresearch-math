"""Independent finite checks for the marked-window and thinning arguments."""

from itertools import accumulate, product
from math import atan, atan2, fsum, isclose, pi, sqrt


def scale_counts(n):
    """Coefficients of the integer polynomial product_j (3 + t**j)."""
    counts = [1]
    for j in range(1, n + 1):
        updated = [3 * count for count in counts] + [0] * j
        for k, count in enumerate(counts):
            updated[k + j] += count
        counts = updated
    assert counts[0] == 3**n and sum(counts) == 4**n
    return counts


def window_mass(counts, n, x, radius):
    # X is zero with probability 3/4 and otherwise standard Cauchy.
    # Conditional on the active increments, G_n is Cauchy of scale k/n,
    # except at k=0, where it is identically zero. Include closed endpoints.
    weights = 4**n
    atom = counts[0] / weights if abs(x) <= radius else 0

    def term(k):
        scale = k / n
        angle = atan2(2 * radius * scale, scale**2 + x**2 - radius**2)
        return (counts[k] / weights) * (angle / pi)

    return atom + fsum(term(k) for k in range(1, len(counts)))


def check_atomic_domain():
    # phi(t)=3/4+exp(-|t|)/4 gives a_n=n/4. The finite distribution
    # has a genuine atom, even at arbitrarily large n.
    assert scale_counts(2) == [9, 3, 3, 1]
    for n in (1, 8, 48, 256):
        counts = scale_counts(n)
        radius = n**(-0.75)
        # Moving the center just past the window boundary loses the atom.
        eps = 1e-8 * radius
        jump = window_mass(counts, n, radius, radius)
        jump -= window_mass(counts, n, radius + eps, radius)
        # Each nonzero component has density at most n/pi.
        assert abs(jump - (3/4)**n) <= 2 * eps * n / pi + 2e-15
        errors = []
        for radius in (n**(-0.75), n**0.25):
            peak = window_mass(counts, n, 0, radius)
            for x in (0, -sqrt(2), radius, 10 * n):
                mass = window_mass(counts, n, x, radius)
                assert 0 < mass <= peak + 2e-15
                if x != 10 * n:
                    errors.append(abs((n / 4) * mass / (2 * radius) - 2 / pi))
        if n == 256:
            assert max(errors) < 0.02
        print(f"Atomic mixture, n={n}: maximum scaled local error {max(errors):.6g}")


def check_thinning_on_paths():
    # Construct prefixes with G_n=x and S_n=x +/- (n-1). The finite
    # fresh tree tests pathwise implications and the symmetric maximal
    # inequality, which hold without distributional limit assumptions.
    for n in (12, 13):
        ell = n // 3
        threshold = n / 4  # eta*a_n/2, with eta=1/2 and a_n=n
        branches = (1 - n, -3, 0, 3, n - 1)
        futures = list(product(branches, repeat=ell))
        retained = crossing = end_outside = on_threshold = 0
        for steps in futures:
            displacements = list(accumulate(steps))
            peak = max(map(abs, displacements))
            retained += peak <= threshold
            crossing += peak > threshold
            end_outside += abs(displacements[-1]) > threshold
            on_threshold += peak == threshold
        assert retained + crossing == len(futures)
        assert 0 < crossing <= 2 * end_outside
        if n == 12:
            assert on_threshold > 0

        for x, sign in product((-1, 0, 1), (-1, 1)):
            prefix = [x - sign] + [0] * (n - 2) + [sign * n]
            old_sums = list(accumulate(prefix))
            assert sum(old_sums) == n * x and n / 2 <= abs(old_sums[-1]) <= 2 * n
            rejected_returns = 0
            for steps in futures:
                displacements = list(accumulate(steps))
                safe = max(map(abs, displacements)) <= threshold
                sums = list(accumulate(prefix + list(steps)))
                totals = list(accumulate(sums))
                for k in range(1, ell + 1):
                    m = n + k
                    # Check the fresh-walk split against a full recomputation.
                    assert totals[m - 1] == totals[n - 1] + k * old_sums[-1] + sum(displacements[:k])
                    error = totals[m - 1] - m * x
                    if safe:
                        assert sign * (sums[m - 1] - x) >= n / 8
                        assert abs(error) >= k * n / 8
                        assert 64 * abs(error) > m  # outside [x-1/64,x+1/64]
                    elif error == 0:
                        rejected_returns += 1
            assert rejected_returns > 0
        print(f"Thinning, n={n}: {retained}/{len(futures)} safe continuations per prefix")


def simpson(function, lower, upper, panels):
    step = (upper - lower) / (2 * panels)
    odd = fsum(function(lower + j * step) for j in range(1, 2 * panels, 2))
    even = fsum(function(lower + j * step) for j in range(2, 2 * panels, 2))
    return step * (function(lower) + 4 * odd + 2 * even + function(upper)) / 3


def check_exact_marked_slice():
    # G_2=X_1+X_2/2, S_2=X_1+X_2 for independent standard Cauchys.
    # At G_2=0 inverse coordinates are X_1=-s, X_2=2s, Jacobian 2.
    # Integrate 2/[pi^2(1+s^2)(1+4s^2)] on both endpoint intervals.
    def primitive(s):
        return 2 * (2 * atan(2 * s) - atan(s)) / (3 * pi**2)

    assert isclose(2 * primitive(float("inf")), 1 / (1.5 * pi))
    for lo, hi in ((0, 0.125), (0.25, 2), (2, 8)):
        target = 2 * (primitive(hi) - primitive(lo))
        # Directly integrate the joint box in original increment
        # coordinates by conditioning on X_2=t. Both restrictions on
        # X_1 are then intervals; their intersection may be empty.
        for b in (0.04, 0.002):
            # By symmetry the negative endpoint interval has the same mass.
            knots = sorted({2 * (end + offset) for end in (lo, hi) for offset in (-b, b)})

            def integrand(t):
                left = max(-b - t / 2, lo - t)
                right = min(b - t / 2, hi - t)
                if left >= right:
                    return 0.0
                return atan2(right - left, 1 + left * right) / (pi**2 * (1 + t**2))

            estimates = [fsum(simpson(integrand, a, c, panels)
                              for a, c in zip(knots, knots[1:])) / b
                         for panels in (256, 512)]
            assert isclose(*estimates, rel_tol=1e-8)
            assert abs(estimates[-1] / target - 1) < 8 * b**2
    print("Cauchy endpoint bands agree with the exact two-step marked density.")


if __name__ == "__main__":
    check_atomic_domain()
    check_thinning_on_paths()
    check_exact_marked_slice()
    print("All independent checks passed.")
