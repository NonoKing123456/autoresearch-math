"""Independent numerical audit. Run with Python 3, using only the standard library."""

from decimal import Decimal as D, localcontext
from math import comb


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def reference(limit):
    """Uncapped Bellman values and acceptance probabilities for both capacities."""
    one_value = two_value = D(0)
    rewards = [two_value]
    thresholds = []
    prophets = [D(0)]
    harmonic = D(0)
    for n in range(1, limit + 1):
        d = two_value - one_value
        p, q = (-one_value).exp(), (-d).exp()
        thresholds.append((one_value, p, d, q))
        one_value += p
        two_value += q
        rewards.append(two_value)
        harmonic += D(1) / n
        prophets.append(2 * harmonic - 1)
    return rewards, prophets, thresholds


def forward_law(n, thresholds):
    """Weight of each conditional selected value d + Exp(1), from state occupancies."""
    one, two = D(0), D(1)
    seen = D(0)
    selected = []
    for a, p, c, q in reversed(thresholds[:n]):
        seen += one + two
        selected.extend(((one * p, a, p), (two * q, c, q)))
        one, two = one * (1 - p) + two * q, two * (1 - q)
    check(one == two == 0, f"unfinished selections at n={n}")
    check(abs(sum(w for w, _, _ in selected) - 2) < D('1e-65'), f"count at {n}")
    return seen, selected


def online_cap(selected, t):
    z = (-t).exp()
    return sum(w * (t if t <= d else d + 1 - z / p) for w, d, p in selected)


def prophet_loss_and_slope(n, t, prophets):
    # Conditional on k exceedances, their residuals are k fresh exponentials.
    # The prophet's loss from capping is their expected top-two sum.
    z = (-t).exp()
    if z == 1:
        return prophets[n], D(min(2, n))
    loss = slope = D(0)
    for k in range(1, n + 1):
        mass = comb(n, k) * z**k * (1 - z)**(n - k)
        loss += mass * prophets[k]
        slope += mass * min(2, k)
    return loss, slope


def transformed_bellman(n):
    # Integrate max(reject, accept + g(e)) directly over each linear piece of g.
    kink = D('0.6')
    pieces = [(D(0), kink, D(1), D(0)), (kink, None, D('0.9'), D('0.06'))]

    def value(reject, accept):
        total = D(0)
        for lo, hi, slope, offset in pieces:
            cut = max(lo, (reject - accept - offset) / slope)
            if hi is not None:
                cut = min(cut, hi)
            prob = (-cut).exp()
            total += reject * ((-lo).exp() - prob)
            # Integral of (accept + offset + slope * e) times exp(-e).
            total += (accept + offset + slope * (cut + 1)) * prob
            if hi is not None:
                total -= (accept + offset + slope * (hi + 1)) * (-hi).exp()
        return total

    one = two = D(0)
    for _ in range(n):
        one, two = value(one, D(0)), value(two, one)
    return two


def audit():
    rewards, prophets, thresholds = reference(1024)
    minima = {}

    def test(name, margin, bound, location):
        check(margin > D(bound), f"{name} at {location}: {margin} <= {bound}")
        if name not in minima or margin < minima[name][0]:
            minima[name] = (margin, location)

    for n in [*range(3, 101), 256, 1024]:
        seen, selected = forward_law(n, thresholds)
        b, prophet = rewards[n], prophets[n]
        raw_sum = sum(w * (d + 1) for w, d, _ in selected)
        check(abs(raw_sum - b) < D('1e-65'), f"uncapped policy at {n}")
        if n < 5:
            loss, _ = prophet_loss_and_slope(n, D('0.6'), prophets)
            transformed_prophet = prophet - loss / 10
            v = transformed_bellman(n)
            test("counterexample", b * transformed_prophet - v * prophet,
                 '0.0005', n)
            print(f"n={n}: transformed {v / transformed_prophet:.10f}, "
                  f"exponential {b / prophet:.10f}")
            continue
        if n >= 24:
            s = (prophet - 2) / 2
            test("scalar", 2 * b - prophet * seen * (-s).exp(), '0.001', n)
            continue

        test("tail", D('0.95') * n * b - prophet * seen, '0.01', n)
        for i in range(40):
            left = D(i) / 8
            loss, slope = prophet_loss_and_slope(n, left, prophets)
            online = online_cap(selected, left + D(1) / 8)
            test("tangent", prophet * online - b * (prophet - loss + slope / 8),
                 '0.001', (n, i))

        # Probe both sides of each policy threshold, including nearly zero caps.
        delta = D('1e-20')
        caps = {d + bump for _, d, _ in selected for bump in (-delta, D(0), delta)}
        caps.update((D(5), D(40), D(100)))
        for t in sorted(caps):
            if t <= 0:
                continue
            loss, _ = prophet_loss_and_slope(n, t, prophets)
            gap = prophet * online_cap(selected, t) - b * (prophet - loss)
            check(gap > 0, f"strict cap comparison failed at n={n}, t={t}")

    for name, (margin, location) in minima.items():
        print(f"smallest tested {name} margin {margin:.10f} at {location}")


if __name__ == "__main__":
    with localcontext() as context:
        context.prec = 80
        audit()
