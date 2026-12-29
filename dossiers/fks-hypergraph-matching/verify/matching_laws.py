from fractions import Fraction as Q
from itertools import combinations


def require(condition, evidence):
    if not condition:
        print(f'FAIL {evidence}')
        raise SystemExit(1)


def discount(k):
    return Q(k, k*k-k+1)


def feasible(edges, masses):
    vertices = set().union(*edges.values())
    return min(masses.values()) >= 0 and all(
        sum((masses[e] for e in edges if v in edges[e]), Q(0)) <= 1 for v in vertices)


def matching(edges, names):
    return all(edges[e].isdisjoint(edges[f]) for e, f in combinations(names, 2))


def verify_law(edges, law, target):
    require(sum((weight for _, weight in law), Q(0)) == 1, 'normalization')
    for chosen, weight in law:
        require(weight >= 0 and matching(edges, chosen), ('invalid law atom', chosen, weight))
    for e, demand in target.items():
        actual = sum((weight for chosen, weight in law if e in chosen), Q(0))
        require(actual == demand, ('marginal mismatch', e, actual, demand))


def from_intervals(intervals, size):
    endpoints = sorted({Q(0), size}.union(*(set(pair) for pair in intervals.values())))
    require(endpoints[0] == 0 and endpoints[-1] == size, 'interval bounds')
    return [(frozenset(e for e, (lo, hi) in intervals.items() if lo <= left < hi), (right-left)/size)
            for left, right in zip(endpoints, endpoints[1:])]


def eight_edges():
    edges = {f'd{i}': frozenset(('c', i)) for i in range(1, 6)}
    edges.update(a=frozenset((1, 2, 3)), b=frozenset((4, 5, 'v')), f=frozenset(('v', 6, 7, 8)))
    clique = frozenset(('a', 'd1', 'd2', 'd3'))
    names = tuple(edges)
    all_matchings = [subset for length in range(len(names)+1)
                     for subset in combinations(names, length) if matching(edges, subset)]
    require(all(len(clique.intersection(chosen)) <= 1 for chosen in all_matchings), 'clique upper bound')

    def data(u):
        masses = {e: 1-u if e in ('a', 'b') else u for e in edges}
        y = {e: discount(len(edges[e]))*masses[e] for e in edges}
        return masses, y

    def schedule(y):
        a, d, f = y['a'], y['d1'], y['f']
        total = a+3*d
        intervals = {f'd{i}': (a+(i-1)*d, a+i*d) for i in range(1, 4)}
        intervals.update(a=(Q(0), a), b=(2*d, 2*d+a), f=(Q(0), f), d4=(Q(0), d), d5=(d, 2*d))
        return intervals, total

    # All endpoints and lengths before normalization are affine in u. Fix an
    # interval ordering for every conflict by evaluating at a positive interior u.
    reference, _ = schedule(data(Q(1, 10))[1])
    oriented_conflicts = [(e, f) if reference[e][1] <= reference[f][0] else (f, e)
                          for e, f in combinations(edges, 2) if edges[e] & edges[f]]
    cutoff = Q(12, 61)
    for u in (Q(0), Q(1, 100), cutoff, Q(1, 5)):
        masses, y = data(u)
        intervals, total = schedule(y)
        require(feasible(edges, masses), ('eight-edge loads', u))
        require(total == (3+11*u)/7 == sum((y[e] for e in clique), Q(0)), ('clique size', u))
        require(all(0 <= lo <= hi <= total and hi-lo == y[e] for e, (lo, hi) in intervals.items()),
                ('affine interval lengths', u))
        require(all(intervals[e][1] <= intervals[f][0] for e, f in oriented_conflicts), ('interval conflict', u))
        verify_law(edges, from_intervals(intervals, total), {e: value/total for e, value in y.items()})

        prescribed = [(frozenset(('a', 'b')), y['a']), (frozenset(('f',)), y['f']),
                      (frozenset(), 1-y['a']-y['f'])]
        verify_law(edges, prescribed, {e:y[e] for e in ('a', 'b', 'f')})
        spokes = [e for e in edges if e.startswith('d')]
        for chosen, _ in prescribed:
            available = [e for e in spokes if matching(edges, chosen | {e})]
            require(len(available) == (0 if 'a' in chosen else 5), ('fixed-law availability', chosen))
        free_mass = sum((weight for chosen, weight in prescribed if 'a' not in chosen), Q(0))
        difference = free_mass-sum((y[e] for e in spokes), Q(0))
        require(difference == (12-61*u)/21 and (difference >= 0) == (u <= cutoff), ('fixed-law capacity', u))
        if difference >= 0:
            allocation = {e: (i*y[e], (i+1)*y[e]) for i, e in enumerate(spokes)}
            extended = [(chosen, weight) for chosen, weight in prescribed if 'a' in chosen]
            for chosen, weight in prescribed:
                if 'a' not in chosen:
                    extended.extend((chosen | extra, weight*prob) for extra, prob in from_intervals(allocation, free_mass))
            verify_law(edges, extended, y)

    profiles = [(pairs, triples, fours) for pairs in range(1, 6) for triples in range(1, 6)
                for fours in range(1, 6) if pairs+triples+fours <= 7]
    require(all(pairs <= 4 or 3*triples <= 4 for pairs, triples, _ in profiles), 'star extension under seven edges')
    print(f'Theorem 3 matching subsets={len(all_matchings)} sharp multiplier=7/(3+11u); '
          f'fixed-law slack=(12-61u)/21 cutoff={cutoff}; seven-edge size counts={len(profiles)}')


def residual_example():
    edges = {e: frozenset(e) for e in ('ab', 'bc', 'ca', 'ad')}
    edges.update({f'sl{i}': frozenset(('s', f'l{i}')) for i in range(1, 5)})
    edges.update(t1=frozenset(('a', 'l1', 't')), t2=frozenset(('b', 'l2', 't2')),
                 four=frozenset(('d', 'j1', 'j2', 'j3')))
    masses = {e:Q(1, 2) if e == 'four' else Q(1, 4) for e in edges}
    require(feasible(edges, masses), 'residual example loads')
    target = {e: discount(len(edges[e]))*x for e, x in masses.items()}
    large = ('t1', 't2', 'four')
    initial = [(frozenset((e,)), target[e]) for e in large]
    initial.append((frozenset(), 1-sum((weight for _, weight in initial), Q(0))))
    pairs = set(edges)-set(large)
    availability = {e: sum((weight for chosen, weight in initial if matching(edges, chosen | {e})), Q(0))
                    for e in pairs}
    require(all(prob > 0 for prob in availability.values()), 'residual availabilities')
    law = []
    for chosen, weight in initial:
        demand = {e: target[e]/availability[e] if matching(edges, chosen | {e}) else Q(0) for e in pairs}
        intervals = {}
        pos = Q(0)
        for e in ('ab', 'ca', 'bc'):
            intervals[e] = pos, pos+demand[e]
            pos += demand[e]
        a_busy = intervals['ca'][1]
        intervals['ad'] = a_busy, a_busy+demand['ad']
        pos = Q(0)
        for e in sorted(pairs.intersection(('sl1', 'sl2', 'sl3', 'sl4'))):
            intervals[e] = pos, pos+demand[e]
            pos += demand[e]
        conditional = from_intervals(intervals, Q(1))
        verify_law(edges, conditional, demand)
        law.extend((chosen | extra, weight*prob) for extra, prob in conditional)
    verify_law(edges, law, target)
    print(f'F residual example outcomes={len(initial)} expanded atoms={len(law)} exact marginals={len(target)}')


if __name__ == '__main__':
    eight_edges()
    residual_example()
    print('ALL CHECKS PASSED')
