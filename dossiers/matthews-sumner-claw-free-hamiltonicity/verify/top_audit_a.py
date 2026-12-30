"""Independent checks for the shortfall classification, its lifts and examples.

The default checks use only Python 3.10 or later. Add --full to also compare
the embedded verifier with its companion source and run both C++ certificates.
"""

from collections import Counter
import argparse
from itertools import combinations, product
import os
from pathlib import Path
from random import Random
import subprocess
from tempfile import TemporaryDirectory


def require(condition, evidence):
    if not condition:
        raise AssertionError(evidence)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def index_mask(indices):
    return sum(1 << i for i in indices)


def join(parts, a, b):
    first, second = parts[a], parts[b]
    if first != second:
        for i, label in enumerate(parts):
            if label == second:
                parts[i] = first


def partitions(size):
    if size == 0:
        yield ()
        return
    for prefix in partitions(size - 1):
        for new in range(max(prefix, default=-1) + 2):
            yield (*prefix, new)


def check_square():
    # Labels denote exterior components after splitting. Each meets the rim.
    # Contraction or insertion of a rim edge joins its two labels.
    rim = [(0, 1), (1, 2), (2, 3), (3, 0)]
    totals = Counter()
    for labels in partitions(4):
        groups = [index_mask(i for i, v in enumerate(labels) if v == c)
                  for c in set(labels)]
        for odd in range(16):
            if any((group & odd).bit_count() % 2 for group in groups):
                continue
            used = (odd & 5).bit_count() % 2
            contracted = list(labels)
            join(contracted, 0, 2)
            join(contracted, 1, 3)
            if used:
                join(contracted, 0, 1)
            if len(set(contracted)) != 1:
                continue
            totals['ordinary'] += 1
            if used:
                repairs = [15 ^ (1 << k) for k in range(4)]
            elif odd == 0:
                repairs = [15]
            elif odd == 15:
                repairs = [5, 10]
            else:
                repairs = [3, 6, 12, 9]
            good = False
            for repair in repairs:
                parts, parity = list(labels), odd
                for k in bits(repair):
                    a, b = rim[k]
                    join(parts, a, b)
                    parity ^= (1 << a) | (1 << b)
                good |= not parity and len(set(parts)) == 1
            require(good, ("ordinary square", labels, odd))

    # The x pair are newly introduced isolates when x was omitted. Distinguish
    # the two y terminals even when they lie in the same exterior component.
    for y_parts in partitions(2):
        for odd_y in (False, True):
            if odd_y and y_parts[0] != y_parts[1]:
                continue  # An exterior component would have exactly one odd vertex.
            for preferred_x in (0, 2):
                labels = [2, y_parts[0], 3, y_parts[1]]
                odd = 10 if odd_y else 0
                edges = [(preferred_x, 1), (preferred_x, 3)] if odd_y else rim
                for a, b in edges:
                    join(labels, a, b)
                    odd ^= (1 << a) | (1 << b)
                kept = [v for v in range(4) if not odd_y or v != 2 - preferred_x]
                require(not odd and len({labels[v] for v in kept}) == 1,
                        ("omitted special vertex", y_parts, odd_y, preferred_x))
                totals['omitted special'] += 1
    return dict(totals)


def cycle_edges(vertices):
    return list(zip(vertices, vertices[1:] + vertices[:1]))


class Graph:
    def __init__(self, n, edges):
        self.n = n
        self.full = (1 << n) - 1
        self.edges = [tuple(sorted(e)) for e in edges]
        self.all_edges = (1 << len(edges)) - 1
        self.neighbors = [0] * n
        self.incident = [0] * n
        for k, (a, b) in enumerate(self.edges):
            require(a != b and not self.neighbors[a] & (1 << b), ("bad edge", a, b))
            self.neighbors[a] |= 1 << b
            self.neighbors[b] |= 1 << a
            self.incident[a] |= 1 << k
            self.incident[b] |= 1 << k

    def components(self, edge_mask, active):
        rows = [0] * self.n
        for k in bits(edge_mask):
            a, b = self.edges[k]
            rows[a] |= 1 << b
            rows[b] |= 1 << a
        result = []
        while active:
            frontier = active & -active
            seen = frontier
            while frontier:
                neighbors = 0
                for v in bits(frontier):
                    neighbors |= rows[v]
                frontier = neighbors & active & ~seen
                seen |= frontier
            result.append(seen)
            active ^= seen
        return result

    def even_masks(self):
        # Every even subgraph is uniquely determined by its edges outside a
        # fixed spanning tree. Solve the remaining equations from leaves to root.
        walk = [0]
        parent = {0: None}
        tree = 0
        for u in walk:
            for k in bits(self.incident[u]):
                a, b = self.edges[k]
                v = a + b - u
                if v not in parent:
                    walk.append(v)
                    parent[v] = k
                    tree |= 1 << k
        require(len(walk) == self.n, "disconnected input")
        chords = self.all_edges ^ tree
        chosen = chords
        while True:
            result = chosen
            for v in reversed(walk[1:]):
                if (result & self.incident[v]).bit_count() % 2:
                    result |= 1 << parent[v]
            require(all((result & row).bit_count() % 2 == 0 for row in self.incident),
                    ("parity", result))
            yield result
            if chosen == 0:
                break
            chosen = (chosen - 1) & chords


def check_forest_partitions(graph):
    n = graph.n
    require(2 * n - 2 - len(graph.edges) == 4, "wrong shortfall")
    require(min(row.bit_count() for row in graph.neighbors) >= 3, "minimum degree")
    require(all((graph.neighbors[u] & graph.neighbors[v]).bit_count()
                + int(bool(graph.neighbors[u] & (1 << v))) <= 1
                for u, v in combinations(range(n), 2)), "triangle or square")
    for x in range(1, graph.full + 1):
        if x.bit_count() >= 4:
            degree_sum = sum((graph.neighbors[i] & x).bit_count() for i in bits(x))
            require(degree_sum <= 4 * x.bit_count() - 10, ("density", x))

    even = list(graph.even_masks())
    covers = []
    for selected in even:
        active = index_mask(i for i in range(n) if graph.incident[i] & selected)
        if active and len(graph.components(selected, active)) == 1:
            covers.append((selected, graph.full ^ active))
    cubic = [i for i in range(n) if graph.neighbors[i].bit_count() == 3]
    distant = {(u, v): set() for u, v in combinations(cubic, 2)
               if not graph.neighbors[u] & ((1 << v) | graph.neighbors[v])}
    counts = Counter()
    for triple in combinations(cubic, 3):
        s = index_mask(triple)
        if any(graph.neighbors[v] & s for v in triple):
            continue
        core = graph.full ^ s
        forced = 0
        for v in triple:
            forced |= graph.incident[v]
        free = graph.all_edges ^ forced
        admissible = [selected for selected, omitted in covers if not omitted & core]
        found, nonsingleton = False, False
        for extra in combinations(bits(free), n - 1 - forced.bit_count()):
            b = forced | index_mask(extra)
            if len(graph.components(b, graph.full)) != 1:
                continue
            t = graph.all_edges ^ b
            parts = graph.components(t, core)
            if len(parts) != 2:
                continue
            # The edge counts now force the connected B and both T parts to be trees.
            found = True
            if min(a.bit_count() for a in parts) == 1:
                counts['singleton partitions'] += 1
                continue
            nonsingleton = True
            counts['nonsingleton partitions'] += 1
            a, c = parts
            if sum((graph.neighbors[v] & a).bit_count() >= 2 for v in triple) >= 2:
                a, c = c, a
            intact = 0
            for v in bits(c):
                intact |= graph.incident[v] & t
            if any(e & t == t for e in admissible):
                continue
            counts['disconnected parity corrections'] += 1
            # D section 7.2 preserves every T edge on side C after repair.
            require(any(e & intact == intact for e in admissible),
                    ("no repair keeping T[C]", triple, b, t, c))
            c_plus = c | index_mask(v for v in triple
                                     if (graph.neighbors[v] & c).bit_count() >= 2)
            internal_b = 0
            for k in bits(b):
                u, v = graph.edges[k]
                if (1 << u) & c_plus and (1 << v) & c_plus:
                    internal_b |= 1 << k
            direct = False
            branching_parts = []
            for part in graph.components(internal_b, c_plus):
                ports, endpoints = 0, 0
                for k in bits(b):
                    pair = index_mask(graph.edges[k])
                    if pair & part and pair & ~c_plus:
                        ports |= 1 << k
                        endpoints |= pair & ~c_plus
                if ports.bit_count() < 2:
                    continue
                branching_parts.append((part, ports))
                if endpoints & ~a:
                    continue
                direct = True
                # The two links to this part must enter the selection together.
                require(any(e & intact == intact and (t & ~e).bit_count() == 1
                            and (ports & e).bit_count() == 2 for e in admissible),
                        ("single switch through a specified component", triple, b, t, part))
            if not direct:
                require(len(branching_parts) == 1, ("branching components", triple, b, t))
                part, allowed = branching_parts[0]
                for k, edge in enumerate(graph.edges):
                    pair = index_mask(edge)
                    if not pair & c_plus or ((1 << k) & b and not pair & ~part):
                        allowed |= 1 << k
                original = next(e for e in even if e & t == t)
                require(any(not (e ^ original) & ~allowed for e in admissible),
                        ("parity repair changed a fixed edge", triple, b, t, part))
            counts['direct switch' if direct else 'contracted component case'] += 1
        bases = [p for p in combinations(triple, 2) if p in distant]
        if found and bases:
            require(nonsingleton, ("unavoidable singleton", triple))
            for pair in bases:
                distant[pair].add(next(v for v in triple if v not in pair))
    require(distant and min(map(len, distant.values())) >= 3, ("reserve", distant))
    counts['distant bases'] = len(distant)
    counts['minimum third choices'] = min(map(len, distant.values()))
    require(counts['disconnected parity corrections'] > 0, "repair branch untested")
    return dict(counts)


def check_cubic_edge_reserves(ports):
    """Certify B section 3 for every reserve of size at most two on this fixture."""
    petersen = cycle_edges(list(range(5))) + cycle_edges([5, 7, 9, 6, 8])
    petersen += [(i, i + 5) for i in range(5)]
    edges = petersen + [(u + 10, v + 10) for u, v in petersen]
    edges += [(u, v + 10) for u, v in zip(sorted(ports), ports)]
    graph = Graph(20, edges)
    require(2 * graph.n - 2 - len(edges) == 3, "wrong fixture shortfall")
    cubic = index_mask(v for v in range(graph.n) if graph.neighbors[v].bit_count() == 3)
    counts = Counter()
    rng = Random(1073)
    for u, v in graph.edges:
        if index_mask((u, v)) & cubic != index_mask((u, v)):
            continue
        available = list(bits(cubic & ~(graph.neighbors[u] | graph.neighbors[v])))
        witnesses = set()
        for t in available:
            core = graph.full ^ index_mask((u, v, t))
            free = list(bits(graph.all_edges & ~(graph.incident[u] | graph.incident[v]
                                                 | graph.incident[t])))
            # Shuffling only proposes witnesses. Verify both trees by edge count
            # and reachability before crediting any reserve with a successful trial.
            for _ in range(256):
                rng.shuffle(free)
                parts = list(range(graph.n))
                tree = 0
                for k in free:
                    a, b = graph.edges[k]
                    if parts[a] != parts[b]:
                        join(parts, a, b)
                        tree |= 1 << k
                other = graph.all_edges ^ tree
                if (tree.bit_count() == core.bit_count() - 1
                        and other.bit_count() == graph.n - 1
                        and graph.components(tree, core) == [core]
                        and graph.components(other, graph.full) == [graph.full]):
                    witnesses.add(t)
                    break
            if len(witnesses) >= 3:
                break
        for size in range(3):
            for reserve in combinations(available, size):
                require(witnesses.difference(reserve),
                        ("missing tree certificate", ports, u, v, reserve))
                counts[size] += 1
    require(counts[2] > 0, ("untested reserve pairs", ports))
    return dict(counts)


def check_fragment_projections():
    """Compare F1 with every cover of K4 after doubling and replacing the ends of 01."""
    exterior = [(0, 1), (0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]
    local = cycle_edges([1, 2, 7, 9, 4, 3, 8, 6]) + [(2, 3), (6, 9)]
    local_ids = {v: i for i, v in enumerate([1, 2, 3, 4, 6, 7, 8, 9])}
    inside = [(8 * f + local_ids[a], 8 * f + local_ids[b])
              for f in (0, 1) for a, b in local]
    port_mask = index_mask(8 * f + local_ids[v] for f in (0, 1) for v in (1, 4, 7, 8))
    totals = Counter()
    # Three unordered divisions of four labeled incidences into two sides.
    # The first incidence is on side zero. Test the divisions independently.
    for partners in product((1, 2, 3), repeat=2):
        attachments = {}
        side = {}
        for f, partner in enumerate(partners):
            incident = [k for k, edge in enumerate(exterior) if f in edge]
            first = (incident[0], incident[partner])
            ordered = first + tuple(k for k in incident if k not in first)
            for k, port in zip(ordered, (1, 4, 7, 8)):
                attachments[f, k] = 8 * f + local_ids[port]
                side[f, k] = int(k not in first)
        lifted = [tuple(attachments[v, k] if v < 2 else v + 14 for v in edge)
                  for k, edge in enumerate(exterior)]
        graph = Graph(18, lifted + inside)
        observed, with_ports = {}, {}
        for selection in graph.even_masks():
            active = index_mask(v for v, inc in enumerate(graph.incident) if inc & selection)
            missing = graph.full ^ active
            if not active or any(graph.neighbors[v] & missing for v in bits(missing)):
                continue
            if graph.components(selection, active) != [active]:
                continue
            mask = selection & ((1 << len(exterior)) - 1)
            count = missing.bit_count()
            observed[mask] = min(count, observed.get(mask, count))
            if not missing & port_mask:
                with_ports[mask] = min(count, with_ports.get(mask, count))

        expected = {}
        for mask in range(1 << len(exterior)):
            selected = list(bits(mask))
            degree = [sum(v in exterior[k] for k in selected) for v in range(4)]
            omitted = {v for v in range(4) if not degree[v]}
            if any(d % 2 for d in degree) or omitted - {2, 3} or omitted == {2, 3}:
                continue
            parts = list(range(4))
            for k in selected:
                join(parts, *exterior[k])
            if len({parts[v] for v in range(4) if degree[v]}) != 1:
                continue
            split_parts = list(range(6))
            active_parts = set()
            h = 0
            for f in (0, 1):
                if degree[f] == 2:
                    h += len({side[f, k] for k in selected if f in exterior[k]}) == 2
            for k in selected:
                ends = [4 + v if v < 2 and degree[v] == 4 and side[v, k] else v
                        for v in exterior[k]]
                active_parts.update(ends)
                join(split_parts, *ends)
            c = len({split_parts[v] for v in active_parts})
            expected[mask] = len(omitted) + h + c - 1
            totals['projected covers'] += 1
            totals['with split components'] += c > 1
            totals['with two-port crossing'] += h > 0
            totals['with exterior omission'] += bool(omitted)
        require(observed == expected, ("F1 unrestricted", partners, observed, expected))
        require(with_ports == expected, ("F1 ports prescribed", partners, with_ports, expected))
    require(all(totals.values()), ("unexercised F1 case", totals))
    return dict(totals)


def check_hourglass():
    left, right = tuple(range(6)), (0, 6, 7, 8, 9, 10)
    edges = list(combinations(left, 2)) + list(combinations(right, 2))
    edges += [(1, 6), (2, 7), (3, 8)]
    graph = Graph(11, edges)
    mixed = []
    for triangle in combinations(range(11), 3):
        mask = index_mask(triangle)
        if all((graph.neighbors[v] & mask).bit_count() == 2 for v in triangle):
            if not (set(triangle) <= set(left) or set(triangle) <= set(right)):
                mixed.append(triangle)
    centers = Counter()
    for support in combinations(range(11), 5):
        mask = index_mask(support)
        degrees = {v: (graph.neighbors[v] & mask).bit_count() for v in support}
        if sorted(degrees.values()) == [2, 2, 2, 2, 4]:
            centers[next(v for v in support if degrees[v] == 4)] += 1
    require(mixed == [(0, 1, 6), (0, 2, 7), (0, 3, 8)], mixed)
    require(set(centers) == {0}, centers)
    return {"mixed triangles": mixed, "hourglasses by center": dict(centers)}


def spanning_parities(graph):
    """Count connected spanning selections by odd set, including the empty target."""
    counts = Counter()
    parent = list(range(graph.n))

    def root(vertex):
        while parent[vertex] != vertex:
            vertex = parent[vertex]
        return vertex

    def visit(k, parts, odd):
        remaining = len(graph.edges) - k
        if remaining < parts - 1:
            return
        if remaining == 0:
            counts[odd] += 1  # The bound above implies connectivity.
            return
        visit(k + 1, parts, odd)
        a, b = graph.edges[k]
        x, y = root(a), root(b)
        parent[x] = y
        visit(k + 1, parts - int(x != y), odd ^ (1 << a) ^ (1 << b))
        parent[x] = x

    visit(0, graph.n, 0)
    return counts


def check_local_spanning_rows():
    # Each input is an actual B,T partition. Odd sets are tested on the
    # uncompressed graph without a switch bound or a direction convention.
    # In the last row the forest path between positions 2 and 3 goes off T.
    cases = [
        ("P343", [0, 0, 1, 1, 2, 2], list(range(6)), [(0, 1), (1, 2)], [], [], 5),
        ("P353", [0, 0, 1, 1, 1, 2, 2], list(range(7)), [(0, 1), (1, 2)], [], [], 5),
        ("P344", [0, 0, 1, 1, 2, 2, 2], list(range(7)), [(0, 1), (1, 2)], [], [], 1),
        ("E coincident", [0, 0, 1, 1, 2, 2, 2], [0, 1, 2, 3, 3, 4, 5], [(0, 1)], [], [], 7),
        ("E distinct", [0, 0, 1, 1, 2, 2, 2], list(range(7)), [(0, 1)], [(3, 4)], [], 7),
        ("I coincident", [0, 0, 0, 1, 1, 1], [0, 1, 2, 2, 3, 4], [], [], [2, 5, 6], 0),
        ("I off-core", [0, 0, 0, 1, 1, 1], list(range(6)), [], [], [2, 3, 6], 0),
    ]
    tested = {}
    for name, centers, positions, inside, forest, odd_neighbors, even in cases:
        core = 1 + max(positions + odd_neighbors)
        tree = [(p, core + c) for p, c in zip(positions, centers)]
        tree.extend((core + a, core + b) for a, b in inside)
        tree.extend(forest)
        tree.extend((p, core + 2) for p in odd_neighbors)
        order = list(range(0, core, 2)) + list(range(1, core, 2))
        graph = Graph(core + 3, tree + list(zip(order, order[1:])))
        require(len(tree) == graph.n - 1 and
                graph.components((1 << len(tree)) - 1, graph.full) == [graph.full],
                ("complementary tree", name))
        attained = spanning_parities(graph)
        required = {o for o in range(graph.full + 1) if o.bit_count() % 2 == 0
                    and not ((o >> core) & even) and (not odd_neighbors or o >> core)}
        require(required <= attained.keys(), (name, sorted(required - attained.keys())))
        tested[name] = len(required)
    return tested


def check_petersen_lifts():
    edges = cycle_edges(list(range(5))) + cycle_edges([5, 7, 9, 6, 8])
    graph = Graph(10, edges + [(i, i + 5) for i in range(5)])
    attained = spanning_parities(graph)
    nonempty_targets = {o for o in range(1, 1 << 10) if o.bit_count() % 2 == 0}
    require(attained.keys() == nonempty_targets, "Petersen spanning parity spectrum")

    # No exterior path means the empty spanning target fails. Test every
    # possible pair of distinct attachments joined by just one exterior path.
    # Additional exterior connections only coarsen this partition.
    omissions, two_factors = set(), []
    for selected in graph.even_masks():
        used = index_mask(v for v, inc in enumerate(graph.incident) if inc & selected)
        components = graph.components(selected, used)
        if len(components) == 1 and used.bit_count() == 9:
            omissions.add(graph.full ^ used)
        if used == graph.full:
            require(sorted(c.bit_count() for c in components) == [5, 5],
                    ("spanning even components", components))
            two_factors.append(components[0])
    require(omissions == {1 << i for i in range(10)}, "nine-cycle lifts")
    require(len(two_factors) == 6, ("two-factors", two_factors))
    for a, b in combinations(range(10), 2):
        require(any(bool(side & (1 << a)) != bool(side & (1 << b))
                    for side in two_factors), ("exterior path", a, b))
    return {"nonempty spanning targets": len(attained), "possible single omissions": len(omissions),
            "two-factors": len(two_factors), "exterior endpoint pairs": 45}


def check_shortfall_three_bases():
    # The 13-vertex graph in P.6.4 has a cubic vertex in J. For each trial
    # enumerate actual tree pairs without the rank bounds or the reserve proof.
    edges = [(0, 1), (0, 2), (0, 3), (0, 4), (1, 5), (1, 6), (2, 7), (2, 8),
             (3, 9), (3, 10), (4, 11), (4, 12), (5, 7), (5, 11), (6, 9),
             (6, 12), (7, 12), (8, 10), (8, 11), (9, 11), (10, 12)]
    graph = Graph(13, edges)
    cubic = [u for u in range(graph.n) if graph.neighbors[u].bit_count() == 3]
    adjacent, distant = {}, {}
    for u, v in combinations(cubic, 2):
        if graph.neighbors[u] & (1 << v):
            adjacent[u, v] = set()
        elif not graph.neighbors[u] & graph.neighbors[v]:
            distant[u, v] = set()

    for triple in combinations(cubic, 3):
        s = index_mask(triple)
        if sum((graph.neighbors[u] & s).bit_count() for u in triple) > 2:
            continue
        free = [k for k, (a, b) in enumerate(edges) if not index_mask((a, b)) & s]
        for choice in combinations(free, graph.n - 4):
            t = index_mask(choice)
            core = graph.full ^ s
            if graph.components(t, core) != [core]:
                continue
            if graph.components(graph.all_edges ^ t, graph.full) != [graph.full]:
                continue
            for u, v in combinations(triple, 2):
                w = next(w for w in triple if w not in (u, v))
                if graph.neighbors[w] & index_mask((u, v)):
                    continue
                if (u, v) in adjacent:
                    adjacent[u, v].add(w)
                elif (u, v) in distant:
                    distant[u, v].add(w)
            break
    require(adjacent and all(len(ts) >= 3 for ts in adjacent.values()), adjacent)
    require(distant and all(distant.values()), distant)
    no_partner = set(cubic).difference(v for pair in distant for v in pair)
    require(no_partner == {4}, ("P.3 exceptional base", no_partner))
    attained = spanning_parities(graph)
    require(len(attained) == 1 << (graph.n - 1) and attained[0] == 27,
            ("P.1 raw spanning target count", len(attained), attained[0]))
    return {"cubic edges": len(adjacent), "distant pairs": len(distant),
            "cubics without distant partner": sorted(no_partner), "spanning targets": len(attained)}


def check_published_certificate():
    directory = Path(__file__).resolve().parent
    paper = (directory.parent / "MASTER_PROOF.md").read_text(encoding="utf-8-sig")
    listing = paper.split("### P.6.5. Complete verifier", 1)[1].split("~~~cpp\n", 1)[1]
    source = (directory / "verify_parity.cpp").read_text(encoding="utf-8-sig")
    require(listing.split("\n~~~", 1)[0].strip() == source.strip(), "embedded source mismatch")
    expected = {"P343": (105, 29, 3045), "P353": (945, 57, 53865),
                "P344": (945, 84, 79380), "E": (945, 17, 16065), "I": (105, 7, 735)}
    for name, marker in [("verify_parity", "All states certified."),
                         ("parity_independent", "Independent check passed.")]:
        with TemporaryDirectory() as work:
            exe = Path(work) / ("check.exe" if os.name == "nt" else "check")
            options = ["-std=c++17", "-O3", "-Wall", "-Wextra", "-D_GLIBCXX_ASSERTIONS", "-ftrapv"]
            if os.name == "nt":
                options.append("-static")
            subprocess.run(["g++", *options, str(directory / (name + ".cpp")), "-o", str(exe)], check=True)
            lines = subprocess.check_output([str(exe)], text=True).splitlines()
        require(lines and lines[-1] == marker, (name, lines[-1:]))
        rows = [line.split() for line in lines if line.split() and line.split()[0] in expected]
        require(len(rows) == len(expected), (name, rows))
        require({r[0]: tuple(map(int, r[1:4])) for r in rows} == expected, (name, rows))
        print(name, sum(row[2] for row in expected.values()), "cases reproduced", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also compile and run the two C++ certificates")
    args = parser.parse_args()
    print("P section 2, raw spanning parity tests", check_local_spanning_rows(), flush=True)
    print("P sections 3-5, all bases on the 13-vertex input", check_shortfall_three_bases(), flush=True)
    print("P section 5 and T sections 3-4, Petersen lifts", check_petersen_lifts(), flush=True)
    print("F1, nine port divisions on doubled-edge K4", check_fragment_projections(), flush=True)
    for ports in [(0, 2, 4, 1, 3), (3, 5, 4, 6, 7)]:
        print("B section 3, all cubic-edge reserves", ports,
              check_cubic_edge_reserves(ports), flush=True)
    print("Square boundary states", check_square(), flush=True)
    rims = [(0, 1, 2, 3, 4), (0, 5, 6, 7, 8), (9, 10, 11, 12, 13)]
    edges = [e for rim in rims for e in cycle_edges(rim)]
    edges += [(1, 9), (4, 10), (5, 11), (8, 12), (2, 7), (3, 13), (6, 13)]
    print("D section 9.2 tested under the density theorem",
          check_forest_partitions(Graph(14, edges)), flush=True)
    print("Introduction section 3", check_hourglass())
    if args.full:
        check_published_certificate()
