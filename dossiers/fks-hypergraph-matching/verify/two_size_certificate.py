from fractions import Fraction as Q
from itertools import combinations


def check(condition, detail):
    if not condition:
        print(f'FAILED: {detail}')
        raise SystemExit(1)


def h(k):
    return Q(k, k * k - k + 1)


def partitions(total, slots, smallest=1):
    if total == 0:
        yield ()
    elif slots:
        for part in range(smallest, total + 1):
            for tail in partitions(total - part, slots - 1, part):
                yield (part,) + tail


def envelope_root(length, premium, lines):
    # The capacity bound for a large edge uses the lower envelope of
    # affine bounds at each vertex. The total bound crosses z once.
    cuts = {Q(0), Q(1)}
    for bounds in lines:
        for (a, s), (b, t) in combinations(bounds, 2):
            if s != t:
                cross = (b - a) / (s - t)
                if 0 < cross < 1:
                    cuts.add(cross)

    offset = Q(1, length)

    def residual(z):
        return offset + premium * sum(
            (min(a + slope * z for a, slope in bounds) for bounds in lines), Q(0)) - z

    last, last_value = Q(0), residual(Q(0))
    check(last_value > 0, 'envelope does not start positive')
    for point in sorted(cuts - {Q(0)}):
        value = residual(point)
        if value <= 0:
            return last + last_value * (point - last) / (last_value - value)
        last, last_value = point, value
    check(False, 'envelope does not cross by unit mass')


def verify_pair(k, length, lam, expected_count, expected_positive, expected_checks):
    p, q = h(k), h(length)
    t = (p - q) / ((k - 1) * p)
    premium = (p - q) / ((length - 1) * q)
    check(0 < t < Q(1, k) and t <= Q(1, k - 1) and premium > 0, 'transfer signs')

    def constant(j):
        return j * (Q(1, k) - t) / (1 - j * t)

    def local_bounds(j):
        bounds = [(Q(j, k), -j * t), (Q(1), Q(-1))]
        if j * t < 1:
            bounds.append((constant(j), Q(0)))
        return bounds

    count, bounded, positive = 0, {}, []
    limit = length // (k * t)
    for total in range(1, limit + 1):
        for parts in partitions(total, length):
            count += 1
            coefficient = length + lam * len(parts) - (1 + lam) * k * t * total
            if coefficient <= 0:
                continue
            upper = envelope_root(length, premium, [local_bounds(j) for j in parts])
            bound = coefficient * upper - 1
            bounded[parts] = (coefficient, upper, bound)
            if bound > 0:
                check(all(j * t < 1 for j in parts), f'missing K_j in {parts}')
                positive.append(parts)

    check(count == expected_count and set(positive) == set(expected_positive),
          f'({k},{length}) count={count}, positive={positive}')
    eligible = {j for pattern in positive for j in pattern}
    tests, worst = 0, Q(0)
    for j in sorted(eligible):
        records = []
        for pattern in positive:
            if j not in pattern:
                continue
            coefficient, upper, bound = bounded[pattern]
            a = Q(1, length) + premium * sum((constant(i) for i in pattern), Q(0))
            records.append((1 / coefficient, upper, bound, a))
        load_min = max(Q(0), min(constant(j) + (lower - a) / premium for lower, _, _, a in records))
        mass_min = min(record[0] for record in records)
        mass_max = max(record[1] for record in records)
        excess_max = max(record[2] for record in records)
        slack_max = (length - 1) * max(a - lower for lower, _, _, a in records)

        for d in range(1, (1 - load_min) // mass_min + 1):
            tests += 1
            check(length * d * excess_max < 1, f'({k},{length}), j={j}, d={d}: transfer cutoff')
            lower_masses, upper_masses = [], []
            for pattern, (coefficient, upper, bound) in bounded.items():
                if j not in pattern:
                    continue
                charge = sum(i in eligible for i in pattern) * d * excess_max
                if bound > -charge:
                    lower_masses.append((1 - charge) / coefficient)
                    upper_masses.append(upper)
            row = constant(j) + slack_max + d * mass_max
            if lower_masses:
                row += ((1 - load_min - d * mass_min) // min(lower_masses)) * max(upper_masses)
            check(row < 1, f'({k},{length}), j={j}, d={d}: C3={row}')
            worst = max(worst, row)

    check(tests == expected_checks, f'({k},{length}): C3 count={tests}')
    print(f'Appendix C ({k},{length}): patterns={count}, positive={positive}, C3 tests={tests}, max C3={worst}')


def main():
    check(h(2) / 2 >= max(h(4), h(5)), 'size gap for {1,2,4,5} and pairs (2,4), (2,5)')
    for size in range(2, 6):
        check(h(size) * (size - 1 + Q(1, size)) == 1, f'single-size coefficient at {size}')
    verify_pair(2, 3, Q(0), 10, (), 0)
    verify_pair(3, 4, Q(0), 70, ((2,),), 1)
    verify_pair(3, 5, Q(1, 8), 41, ((2,),), 2)
    verify_pair(4, 5, Q(0), 508, ((1,), (1, 1), (2,), (3,)), 6)
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    main()
