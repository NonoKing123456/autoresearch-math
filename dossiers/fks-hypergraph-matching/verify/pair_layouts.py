from fractions import Fraction as Q
from itertools import combinations, product


def check(condition, detail):
    if not condition:
        print(f'FAILED: {detail}')
        raise SystemExit(1)


def row_checks():
    p, q = Q(2, 3), Q(3, 7)
    intercept = 1 - 2 * q + q * (1 - 2 * q) / (p - q)
    slope = q * p / (p - q)
    check((intercept, slope) == (Q(2, 5), Q(6, 5)), 'availability from stuckness')

    def demand(z):
        return p * z / (intercept + slope * z)

    check(max(m * demand(Q(1, m)) for m in range(1, 5)) == Q(20, 21), 'degree <= 4')
    check(2 * demand(Q(1, 2)) == Q(2, 3), 'cycle adjacent sum')
    # After cross-multiplication m*F(T/m)<=1 iff (p-slope/m)*T<=intercept.
    check((intercept / p, slope / p) == (Q(3, 5), Q(9, 5)), 'general degree threshold')

    b1 = 1 - q

    def R(j, c, z):
        return p * (z / (b1 + q * c) + (1 - z) / (b1 + q * (1 - z) / j))

    c = Q(3, 5)
    for j in (4, 5, 6):
        check(c >= Q(1, j) and (b1 + q / j)**2 <= b1 * (b1 + q * c),
              f'row monotonicity j={j}')
    values = (R(4, c, Q(0)), R(5, c, Q(5, 18)), R(6, c, Q(5, 18)), R(5, c, Q(1, 5)))
    check(values == (Q(56, 57), Q(14635, 14877), Q(122479, 122931), Q(173, 174))
          and max(values) < 1, 'direct attachment residual rows')
    c = Q(16, 45)
    base = b1 + q * c

    def cleared(z):
        second = b1 + q * (1 - z) / 4
        return 84 * (base * second - p * (z * second + (1 - z) * base))

    coefficients = (6, 47 * base - 38, base)
    check(c >= Q(1, 4) and base == Q(76, 105), 'refined row denominator')
    for z in (Q(0), Q(1, 2), Q(1)):
        check(cleared(z) == (coefficients[0] * z + coefficients[1]) * z + coefficients[2],
              'refined row polynomial expansion')
    disc = coefficients[1]**2 - 4 * coefficients[0] * coefficients[2]
    check(disc < 0, 'refined row polynomial strictly positive')

    # Multiply the triangle and five-cycle pair inequalities by four
    # after substituting the one-leaf upper loads.
    check((5 * 9, 5 * 9 + 4 * (5 - 14), 4 * 5, 4 * 3 + 5 * 3) == (45, 9, 20, 27),
          'triangle elimination coefficients')
    check((27 - (Q(9) + 20) / 2) / 45 == Q(5, 18)
          and (27 - Q(9, 2)) / 45 == Q(1, 2), 'triangle lower bounds')
    check(Q(5, 9) - Q(1, 5) == Q(16, 45), 'two-leaf case bound')
    check((5 * 9, 2 * 5 * 9 - 4 * 14, 4 * 3 + 2 * 5 * 3) == (45, 34, 42)
          and (42 - Q(34, 2)) / 45 == Q(5, 9)
          and (Q(1, 3) + Q(5, 9)) / 2 == Q(4, 9) > Q(16, 45), 'five-cycle pair loads')
    check(Q(16, 45) - Q(1, 9) == Q(11, 45) < Q(2, 7), 'path layout internal edge root')
    print(f'Appendix F: degree-four bound=20/21, cycle adjacent bound=2/3, refined row discriminant={disc}')


def make_graph(n, cycle, parents):
    neighbors = [set() for _ in range(n)]
    edges = [(i, (i + 1) % cycle) for i in range(cycle)]
    edges.extend(enumerate(parents, cycle))
    for x, y in edges:
        neighbors[x].add(y)
        neighbors[y].add(x)
    return neighbors, edges


def graph_checks():
    presentations = 0
    high_cases = set()
    ten_layouts = set()
    for n in range(3, 11):
        for cycle in range(3, n + 1, 2):
            for parents in product(*(range(i) for i in range(cycle, n))):
                neighbors, edges = make_graph(n, cycle, parents)
                degree = list(map(len, neighbors))
                if any((degree[x] == 1 and degree[y] < 3) or (degree[y] == 1 and degree[x] < 3)
                       or degree[x] == degree[y] == 2 for x, y in edges):
                    continue
                leaves = [sum(degree[w] == 1 for w in row) for row in neighbors]
                if any(d > 1 and d - leaf == 1 and leaf < 3 for d, leaf in zip(degree, leaves)):
                    continue
                presentations += 1
                if n <= 9:
                    attachments = [i for i in range(cycle) if degree[i] > 2]
                    direct = all(d == 1 for d in degree[cycle:])
                    for v, d in enumerate(degree):
                        if d <= 4:
                            continue
                        check(cycle == 3 and len(attachments) >= 2, f'unhandled cycle at {n, cycle, parents}')
                        if direct:
                            check(v < cycle and 5 <= d <= 7, f'direct shape {n, cycle, parents}')
                            other = sorted(leaves[w] for w in range(cycle) if w != v)
                            if d == 5:
                                check(sum(other) >= 1, f'degree-five attachment {n, cycle, parents}')
                            else:
                                check(other in [[0, 1], [1, 1], [0, 2]] and
                                      (other == [0, 1] or d == 6), f'high attachment {n, cycle, parents}')
                            high_cases.add((d, tuple(other)))
                        else:
                            check(d == 5 and v >= cycle and leaves[v] == 4
                                  and sorted(leaves[:cycle]) == [0, 0, 1] and n - cycle == 6,
                                  f'off-cycle attachment {n, cycle, parents}')
                            high_cases.add(('off-cycle',))
                elif sorted(degree) == [1, 1, 1, 1, 1, 2, 2, 3, 3, 5]:
                    v = degree.index(5)
                    if cycle == 5:
                        check(all(d == 1 for d in degree[5:]) and v < 5 and leaves[v] == 3,
                              f'ten-pair pentagon {parents}')
                        ten_layouts.add('pentagon')
                    else:
                        internal = [w for w in neighbors[v] if degree[w] > 1]
                        check(cycle == 3 and v >= 3 and leaves[v] == 4
                              and len(internal) == 1 and degree[internal[0]] == 2 and internal[0] >= 3
                              and any(w < 3 for w in neighbors[internal[0]] - {v}),
                              f'ten-pair triangle {parents}')
                        ten_layouts.add('triangle with pendant path')
    check(presentations == 10152 and ten_layouts == {'pentagon', 'triangle with pendant path'},
          f'presentations={presentations}, layouts={ten_layouts}')
    print(f'Appendix F: ordered presentations={presentations}; high-degree cases={len(high_cases)}; ten-pair layouts={sorted(ten_layouts)}')


def residual_example():
    edges = tuple(map(frozenset, (
        ('a', 'b'), ('b', 'c'), ('c', 'a'), ('a', 'd'),
        ('s', 'l1'), ('s', 'l2'), ('s', 'l3'), ('s', 'l4'),
        ('a', 'l1', 't'), ('b', 'l2', 't2'), ('d', 'j1', 'j2', 'j3'))))
    mass = (Q(1, 4),) * 10 + (Q(1, 2),)
    target = [Q(len(edge), len(edge)**2 - len(edge) + 1) * x for edge, x in zip(edges, mass)]
    check(all(sum((mass[i] for i, edge in enumerate(edges) if v in edge), Q(0)) <= 1
              for v in set().union(*edges)), 'residual example feasibility')
    start = {frozenset({i}): target[i] for i in range(8, 11)}
    start[frozenset()] = 1 - sum(start.values(), Q(0))
    availability = [sum((p for outcome, p in start.items() if all(not edges[i] & edges[j] for j in outcome)), Q(0))
                    for i in range(8)]
    check(min(availability) > 0, 'example has positive spoke and triangle availability')

    law = {}
    for base, probability in start.items():
        conditional = {base: Q(1)}
        # First choose at most one triangle edge, then the attached edge,
        # then at most one spoke, each time using its free probability.
        for group in ((0, 1, 2), (3,), (4, 5, 6, 7)):
            wanted = {}
            for i in group:
                if any(edges[i] & edges[j] for j in base):
                    continue
                free = sum((p for outcome, p in conditional.items()
                            if all(not edges[i] & edges[j] for j in outcome)), Q(0))
                check(free > 0, f'example active edge unavailable: {i}')
                wanted[i] = target[i] / availability[i] / free
            split = {}
            for outcome, weight in conditional.items():
                choices = {i: p for i, p in wanted.items() if all(not edges[i] & edges[j] for j in outcome)}
                used = sum(choices.values(), Q(0))
                check(used <= 1, f'example residual choices exceed capacity for {outcome}')
                split[outcome] = weight * (1 - used)
                for i, p in choices.items():
                    split[outcome | {i}] = weight * p
            conditional = {outcome: weight for outcome, weight in split.items() if weight}
        for outcome, weight in conditional.items():
            law[outcome] = law.get(outcome, Q(0)) + probability * weight

    check(sum(law.values(), Q(0)) == 1 and all(weight > 0 for weight in law.values()), 'example law total mass')
    check(all(not edges[i] & edges[j] for outcome in law for i, j in combinations(outcome, 2)),
          'example law always samples a matching')
    actual = [sum((weight for outcome, weight in law.items() if i in outcome), Q(0)) for i in range(len(edges))]
    check(actual == target, 'example law marginal mismatch')
    print(f'Appendix F residual example: {len(law)} matching outcomes, all {len(edges)} marginals exact')


if __name__ == '__main__':
    row_checks()
    graph_checks()
    residual_example()
    print('ALL CHECKS PASSED')
