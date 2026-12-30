"""Independent, deterministic finite checks for the planar Poisson matching audit."""

from fractions import Fraction
from itertools import permutations, product
from random import Random


def check_transport():
    # Solve the 4-cycle Laplacian in its constant, alternating and remaining
    # eigenspaces. Compare its fractional routing budget to actual injections.
    cases = 0
    for imbalance in product(range(-3, 4), repeat=4):
        if sum(imbalance) > 0:
            continue
        mean = Fraction(sum(imbalance), 4)
        alternating = Fraction(sum((-1)**i * d for i, d in enumerate(imbalance)), 4)
        potential = [(d - mean) / 2 - (-1)**i * alternating / 4
                     for i, d in enumerate(imbalance)]
        current = [potential[i] - potential[(i + 1) % 4] for i in range(4)]
        assert all(current[i] - current[i - 1] == d - mean
                   for i, d in enumerate(imbalance))
        reds = [i for i, d in enumerate(imbalance) for _ in range(max(d, 0))]
        blues = [i for i, d in enumerate(imbalance) for _ in range(max(-d, 0))]
        best = min(sum(min(abs(i - j), 4 - abs(i - j)) for i, j in zip(reds, targets))
                   for targets in permutations(blues, len(reds)))
        assert best <= sum(map(abs, current)), imbalance
        cases += 1
    return cases


def check_square():
    # Reflect axes so the swept displacement is nonnegative. Integrate exact
    # horizontal slice widths by midpoint quadrature on each affine piece.
    cases = 0
    for vx, vy in product(range(-15, 16), repeat=2):
        dx, dy = abs(vx), abs(vy)
        if dy == 0:
            area = 5 * (5 + dx)
        else:
            breaks = sorted({0, 5, dy, 5 + dy})
            area = 0
            for low, high in zip(breaks, breaks[1:]):
                y = Fraction(low + high, 2)
                t0 = max(0, (y - 5) / dy)
                t1 = min(1, y / dy)
                assert t0 <= t1
                area += (high - low) * (5 + dx * (t1 - t0))
        assert area == 25 + 5 * (dx + dy)
        cases += 1
    return cases


def child_gradients():
    # Reference parent has legs of length four and hat height one.
    def value(x, y):
        return int((x, y) == (1, 1))

    children = []
    for x, y, orientation in product(range(5), range(5), (1, -1)):
        corners = [(x, y), (x + orientation, y), (x, y + orientation)]
        if any(min(i, j) < 0 or i + j > 4 for i, j in corners):
            continue
        apex, base_x, base_y = (value(*point) for point in corners)
        children.append((orientation * (base_x - apex),
                         orientation * (base_y - apex), orientation))
    assert len(children) == 16
    assert sum(a for a, _, _ in children) == sum(b for _, b, _ in children) == 0
    return children


def check_stopping():
    # Give every spatial child its own state. Ancestor-dependent signs are
    # deliberately correlated with the local gradient, including sign zero.
    children = child_gradients()
    cases = skipped = 0
    for seed, threshold, depth in product(range(6), (0, 1, 2), (1, 2, 3)):
        rng = Random(seed)
        cells = [(0, 0, 1)]
        for level in range(depth):
            new_cells = []
            increment_energy = old_energy = stopped = 0
            for gx, gy, frame in cells:
                magnitude_sq = gx * gx + gy * gy
                old_energy += magnitude_sq
                if magnitude_sq > threshold**2:
                    sign = 0
                    stopped += 1
                else:
                    sign = rng.choice((-1, 0, 1)) if gx <= gy else 1
                for ax, ay, orientation in children:
                    ix, iy = frame * sign * ax, frame * sign * ay
                    increment_energy += ix * ix + iy * iy
                    new_cells.append((gx + ix, gy + iy, frame * orientation))
            energy = sum(x*x + y*y for x, y, _ in new_cells)
            assert energy == 16 * old_energy + increment_energy
            assert energy <= 2 * (level + 1) * len(new_cells)
            assert stopped * threshold**2 <= 2 * level * len(cells)
            skipped += stopped
            cells = new_cells
        cases += 1
    assert skipped > 0
    return cases


def check_hierarchy():
    # A two-level quadtree with a feasible root. Compare global selection of
    # maximal marked nodes with a separate descendant-by-descendant lookup.
    cases = 0
    for mask in range(1 << 16):
        if mask.bit_count() > 8:
            continue
        leaf = [1 if mask & (1 << i) else -1 for i in range(16)]
        balances = [sum(leaf[i:i+4]) for i in range(0, 16, 4)]
        marked = {g for g in range(4) if max(leaf[4*g:4*g+4]) > 0}
        root_marked = max(balances) > 0
        if root_marked:
            selected = [(0, 16)]
        else:
            selected = [(4*g, 4) for g in marked]
            selected.extend((i, 1) for i in range(16) if i // 4 not in marked)
        cover = [None] * 16
        for start, size in selected:
            assert sum(leaf[start:start+size]) <= 0
            for i in range(start, start + size):
                assert cover[i] is None
                cover[i] = size
        for i in range(16):
            expected = 1
            if any(d > 0 for d in leaf[4*(i//4):4*(i//4)+4]):
                expected = 4
            if any(d > 0 for d in balances):
                expected = 16
            assert cover[i] == expected
        cases += 1
    return cases


def check_midpoint_crossings():
    # Horizontal witness [-h,h]. Use rational unit directions and points on
    # the rim of the closed midpoint disk, including hits at the top/bottom.
    offsets = [(1, 0), (0, 1), (Fraction(3, 5), Fraction(4, 5)), (0, 0)]
    cases = 0
    for exponent in (0, 1, 4, 12, 24):
        h = Fraction(1, 2**exponent)
        radius = h*h / 32
        for slope in (h/7, h/4, Fraction(1, 2), Fraction(1)):
            wx = (1 - slope*slope) / (1 + slope*slope)
            wy = 2*slope / (1 + slope*slope)
            assert wx*wx + wy*wy == 1 and wy >= h/4
            for (ox, oy), sx, sy, sign in product(offsets, (-1, 1), (-1, 1), (-1, 1)):
                x, y = radius*ox*sx, radius*oy*sy
                time = -y / (sign*wy)
                crossing_x = x + wx*time
                assert abs(time) <= h/8 < h - radius
                assert abs(crossing_x) <= h/8 < h
                cases += 1
    return cases


if __name__ == "__main__":
    print("Feasible integer transport instances:", check_transport())
    print("Exact swept-square areas:", check_square())
    print("Multilevel stopping and energy checks:", check_stopping())
    print("Feasible quadtree patterns:", check_hierarchy())
    print("Exact midpoint crossing checks:", check_midpoint_crossings())
