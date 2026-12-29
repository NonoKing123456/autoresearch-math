from itertools import product


def require(condition, evidence):
    if not condition:
        print(f'FAIL {evidence}')
        raise SystemExit(1)


def graph(order, cycle, parents):
    neighbors = [set() for _ in range(order)]
    edges = [(v, (v+1) % cycle) for v in range(cycle)] + list(enumerate(parents, cycle))
    for u, v in edges:
        neighbors[u].add(v)
        neighbors[v].add(u)
    return neighbors, edges


def admissibility(neighbors, edges):
    leaves = {v for v, adjacent in enumerate(neighbors) if len(adjacent) == 1}
    leaf_parents = set().union(*(neighbors[v] for v in leaves))
    if any(len(neighbors[v]) < 3 for v in leaf_parents):
        return None
    if any(len(neighbors[u]) == len(neighbors[v]) == 2 for u, v in edges):
        return None
    if any(len(adjacent-leaves) == 1 and len(adjacent & leaves) < 3
           for v, adjacent in enumerate(neighbors) if v not in leaves):
        return None
    return leaves, leaf_parents


def check_short(order, cycle, parents, neighbors, leaves):
    high = [v for v, adjacent in enumerate(neighbors) if len(adjacent) >= 5]
    attached = [len(neighbors[v]-set(range(cycle))) for v in range(cycle)]
    require(len([number for number in attached if number > 0]) >= 2, ('attachment count', cycle, parents))
    if cycle >= 5:
        require(not high and all(v in leaves for v in range(cycle, order)), ('long cycle', cycle, parents))
        return 0
    if all(v in leaves for v in range(cycle, order)):
        for v in high:
            own = attached[v]
            other = sorted(n for i, n in enumerate(attached) if i != v)
            allowed = {3: [(0, 1), (0, 2), (0, 3), (1, 1), (1, 2)],
                       4: [(0, 1), (1, 1), (0, 2)], 5: [(0, 1)]}
            require(v < cycle and tuple(other) in allowed.get(own, []), ('direct attachments', cycle, parents, v))
    elif high:
        require(len(high) == 1, ('multiple high-degree vertices', cycle, parents))
        v = high[0]
        require(v >= cycle and len(neighbors[v] & leaves) == 4 and
                len(neighbors[v] & set(range(cycle))) == 1 and sorted(attached) == [0, 1, 1],
                ('branch attachments', cycle, parents, v))
        require(all(w in leaves for w in range(cycle, order) if v != w), ('extra internal vertex', cycle, parents))
    return len(high)


def run():
    # Every forest can be labeled by increasing distance from the cycle, so
    # choosing a lower-label parent covers all possible attached forests.
    retained = high_count = max_nonparent = 0
    for order in range(3, 11):
        for cycle in range(3, order+1, 2):
            for parents in product(*(range(v) for v in range(cycle, order))):
                neighbors, edges = graph(order, cycle, parents)
                reduced = admissibility(neighbors, edges)
                if reduced is None:
                    continue
                leaves, leaf_parents = reduced
                retained += 1
                nonparent = order-len(leaves)-len(leaf_parents)
                max_nonparent = max(max_nonparent, nonparent)
                require(nonparent <= 4, ('nonleaf outside leaf parents', cycle, parents, nonparent))
                if order <= 9:
                    high_count += check_short(order, cycle, parents, neighbors, leaves)
    require(retained == 10152 and max_nonparent <= 4 and high_count > 0,
            ('enumeration summary', retained, max_nonparent, high_count))
    print(f'F admissible presentations={retained} maximum nonleaves outside leaf parents={max_nonparent} '
          f'degree-five-or-higher cases through nine edges={high_count}')
    print('ALL CHECKS PASSED')


if __name__ == '__main__':
    run()
