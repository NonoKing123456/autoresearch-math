"""Exact local bounds, and a parametric verification of the eight-edge family."""

from fractions import Fraction as F
from itertools import combinations, product


def check(condition, description):
    if not condition:
        print(description)
        raise SystemExit(1)


def h(size):
    return F(size, size * size - size + 1)


def verify():
    verify_gap_deletion()
    verify_star_leaf_limit()
    verify_seven_edge_limit()
    verify_family()


def verify_gap_deletion():
    # At a positive extreme point, incidence columns on tight rows have full
    # rank. The k-edge columns alone therefore touch at least as many tight
    # vertices as there are k-edges. Some such vertex has k-edge degree j <= k.
    # If A is the sum of the incident k-edge masses, counting at that vertex
    # first and averaging the j conflict loads gives an upper bound
    # p*A + (p/k)*(1-A) + (k-1)*p*(1-A/j), where p=h(k).
    # A load <= 1 allows deletion and reinsertion by the union bound.
    counts = 0
    for size in range(2, 6):
        p = h(size)
        for degree in range(1, size + 1):
            for mass in (F(0), F(1)):
                load = p * mass + p / size * (1 - mass)
                load += (size - 1) * p * (1 - mass / degree)
                check(load <= 1, ('gap deletion', size, degree, mass, load))
                counts += 1
    pairs = []
    for small, large in combinations(range(2, 6), 2):
        if h(large) <= h(small) / small:
            pairs.append(f'{small},{large}')
    check(pairs == ['2,4', '2,5'], ('eligible pairs', pairs))
    print(f'Gap deletion: {counts} affine endpoints, uniform sizes 2 through 5 and pairs (2,4) and (2,5)')


def verify_star_leaf_limit():
    # For a subset of q spokes of total mass s, a Hall inequality requires
    # 2*s/3 <= P(some spoke available). The center is occupied with probability
    # at most h(3)*(1-s). On the event of a free center and all q leaves
    # covered, charge each covered leaf 1/h(size of its covering edge).
    # The expected sum of charges is at most q-s by the fractional capacities.
    # At most four charged leaves on this event come from triples, giving
    # the event-wise lower bound C(q) below. Both resulting sides are affine
    # in s, so checking s=0 and s=1 suffices for every s in [0,1].
    def cost(leaves):
        triple_leaves = min(leaves, 4)
        return triple_leaves / h(3) + (leaves - triple_leaves) / h(4)

    for leaves in range(1, 6):
        for mass in (F(0), F(1)):
            bound = h(3) * (1 - mass) + (leaves - mass) / cost(leaves)
            check(bound + h(2) * mass <= 1, ('leaf bound', leaves, mass, bound))
    # For q >= 5, the s=0 check follows from C(q) >= q/h(3).
    # At s=1 the condition is C(q) >= 3*(q-1). The base q=5 was
    # checked above and the latter difference increases with q.
    check(1 / h(4) >= 1 / h(3), 'leaf bound at s=0 for q >= 5')
    check(1 / h(4) - 3 >= 0, 'leaf bound at s=1 for q >= 5')
    print('Star extension: Hall inequalities for every subset size with at most four leaves covered by triples')


def verify_seven_edge_limit():
    # In a family containing pairs, triples, and four-edges, a subset of five
    # or more spokes with a budget of seven edges can only have five spokes,
    # one triple, and one four-edge. Subsets of at most four spokes satisfy
    # the preceding Hall bound even without any restriction on the triples.
    layouts = [(spokes, triples, fours)
               for spokes, triples, fours in product(range(5, 8), range(1, 8), range(1, 8))
               if spokes + triples + fours <= 7]
    check(layouts == [(5, 1, 1)], ('seven-edge layouts', layouts))
    for triple_hits_center, four_hits_center in product((False, True), repeat=2):
        for mass in (F(0), F(1)):
            # A free center and five covered leaves require both larger edges.
            # Thus either only center blocking is possible, or only coverage
            # blocking is possible and is bounded by the four-edge marginal.
            blocked = h(3) * (1 - mass) if triple_hits_center or four_hits_center else h(4)
            check(blocked + h(2) * mass <= 1,
                  ('seven-edge Hall inequality', triple_hits_center, four_hits_center, mass))
    # Hall gives a split of each larger-edge outcome among available spokes
    # of the star. The choices in different stars can be coupled independently
    # conditional on that outcome, since their vertex sets are disjoint.
    # Singletons can then be inserted using the remaining probability at each
    # vertex and the fractional capacity bound.
    print('Seven-edge lower bound: all four center-incidence assignments satisfy Hall for the only five-spoke layout')


def verify_family():
    edges = {
        **{f'd{i}': {'c', i} for i in range(1, 6)},
        'a': {1, 2, 3}, 'b': {4, 5, 'v'}, 'f': {'v', 6, 7, 8},
    }
    spokes = {f'd{i}' for i in range(1, 6)}
    a_spokes = {'d1', 'd2', 'd3'}
    b_spokes = spokes - a_spokes
    cliques = (spokes, a_spokes | {'a'}, b_spokes | {'b'}, {'b', 'f'})
    intersections = {frozenset((left, right)) for left, right in combinations(edges, 2)
                     if edges[left] & edges[right]}
    represented = {frozenset(pair) for clique in cliques for pair in combinations(clique, 2)}
    check(intersections == represented, ('intersection graph', intersections, represented))
    vertices = set().union(*edges.values())

    def masses(u):
        return {name: 1 - u if name in {'a', 'b'} else u for name in edges}

    def targets(u):
        return {name: mass * h(len(edges[name])) for name, mass in masses(u).items()}

    # Necessity of the four clique inequalities follows from disjointness.
    # They are sufficient: choose the spoke (or no spoke) first, then insert
    # a and b on eligible outcomes independently given the spoke choice, then
    # insert f conditional on b being absent. The intersection graph check
    # establishes that these steps respect every matching constraint.
    for u in (F(0), F(1, 5)):
        x = masses(u)
        y = targets(u)
        for vertex in vertices:
            load = sum((x[name] for name, edge in edges.items() if vertex in edge), F(0))
            check(0 <= load <= 1, ('fractional capacity', u, vertex, load))
        critical = (3 + 11 * u) / 7
        check(critical > 0, ('ratio denominator', u, critical))
        for clique in cliques:
            clique_mass = sum((y[name] for name in clique), F(0))
            check(clique_mass <= critical, ('clique inequality', u, clique, clique_mass))
        check(sum((y[name] for name in a_spokes | {'a'}), F(0)) == critical,
              ('ratio upper bound', u, critical))
        check(y['a'] + y['f'] <= 1 and y['a'] == y['b'], ('specified law', u, y))
    print('Eight-edge optimum: rho = 7/(3+11*u) throughout 0 < u <= 1/5 by the four clique bounds')

    fixed_outcomes = ({'a', 'b'}, {'f'}, set())
    for outcome, expected in zip(fixed_outcomes, (set(), spokes, spokes)):
        available = {name for name in spokes if all(not edges[name] & edges[e] for e in outcome)}
        check(available == expected, ('fixed-law spoke availability', outcome, available))

    def surplus(u):
        y = targets(u)
        return 1 - y['a'] - sum((y[name] for name in spokes), F(0))

    intercept = surplus(F(0))
    slope = surplus(F(1)) - intercept
    check(slope < 0, ('surplus slope', slope))
    cutoff = -intercept / slope
    check(cutoff == F(12, 61) and 0 < cutoff < F(1, 5), ('extension cutoff', cutoff))
    u = F(1, 5)
    y = targets(u)
    available = 1 - y['a']
    demand = sum((y[name] for name in spokes), F(0))
    ratio = 7 / (3 + 11 * u)
    check((available, demand, ratio) == (F(23, 35), F(2, 3), F(35, 26)),
          ('endpoint example', available, demand, ratio))
    check(available < demand, ('eight-edge obstruction', available, demand))
    print(f'Fixed-law cutoff: u <= {cutoff}. At 1/5 availability = {available}, demand = {demand}, rho = {ratio}')
