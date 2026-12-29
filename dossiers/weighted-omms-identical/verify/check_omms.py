"""Independent exact audit of the identical-valuation OMMS theorem.

Universal deductions used by the checks:

1. A uniformly chosen ell-subset of d part labels includes each label with
   the same frequency. Summing those frequencies counts ell labels per choice,
   so the common frequency is ell/d. The minimum union value is at most that
   average. At least one pair is admissible, and all its possible floor values
   for every pair are among finitely many subset values. The OMMS maximum is
   therefore attained by a subset, including for real values and entitlements.
   For one agent (1, 1) gives the whole value. For two agents, give an attaining
   subset to agent 1 and use the conservation identity checked below.

2. To construct a valuation, reserve the corner and the cells differing from
   it in exactly one coordinate. Assign independent place values above the
   baseline to all other cells. Every non-corner-coordinate slice has exactly
   one reserved cell, so its balance equation determines that cell. The total
   determines the corner. The complementary slice on every axis then balances
   by subtraction. In the formal balance equations for one free cell, a change
   of one unit subtracts one at each of its corresponding reserved cells and
   adds back their count minus one at the corner. This holds for every grid
   size. Thus the digit of a subset's deviation is exactly the local expression
   tested below, in arities two and three used by the theorem.

3. The deviation bound follows by induction on the number of digits using
   the checked affine identity, starting at zero digits with bound zero.
   A deviation divisible by the baseline is then zero. Reduction modulo the
   base forces the lowest digit to vanish. Divide by the base and repeat for
   every digit. For each pair of different axes, take the cell with just those
   two coordinates changed from the corner. The binary test rules out changes
   of the indicator from the corner on both axes. The vanishing digit equation
   for each cell now makes the indicator depend on at most one coordinate.

4. Each admissible entitlement times the slice count on its eligible axis is
   an integer. Those equal-valued slices give its proportional OMMS lower
   bound. Summing the demands forces every allocated value to equal its own
   demand, which is a multiple of the baseline. A positive-demand bundle
   therefore contains a whole slice. Dividing its demand by the slice value
   counts its slices, so its axis is eligible. Slices of different axes
   intersect at the cell with both designated coordinates and arbitrary
   remaining coordinates. This proves incompatibility for every grid size.
   If all agents have a common eligible axis, group its slices in the
   required counts, which sum to the size of that axis.

5. The optional small-instance search covers unbounded d at positive share
   levels. If a partition with e empty parts has a positive ell-floor, ell > e.
   Deleting its empty parts gives the same floor and a weakly smaller ratio
   (ell-e)/(d-e). This leaves at most as many parts as goods. Consequently each
   positive OMMS value has a least breakpoint cost in the finite enumeration.
"""

from fractions import Fraction
from functools import cache, reduce
from itertools import combinations, combinations_with_replacement, product
from math import lcm
from operator import or_


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def add_forms(*forms):
    return tuple(sum(column, Fraction(0)) for column in zip(*forms))


def scale_form(multiplier, form):
    return tuple(multiplier * coefficient for coefficient in form)


def verify_universal_reductions():
    # Coefficients in (q1*V, q2*V, T1, T2), using V = q1*V + q2*V.
    first_slack = (1, 0, -1, 0)
    second_slack = (0, 1, 0, -1)
    complement_slack = (1, 1, -1, -1)
    require(add_forms(first_slack, second_slack) == complement_slack,
            "the two proportional slacks do not give the complement slack")
    print("PASS n=1,2 by averaging and finite attainment. Complement slack coefficients (1, 1, -1, -1).")

    digit_cases = 0
    for axes in (2, 3):
        base = axes + 1
        residues = [digit for digit in range(-axes, axes + 1) if digit % base == 0]
        require(residues == [0], f"ambiguous zero digit in base {base}")
        # The coordinates are the constant coefficient and the coefficient of
        # the previous power of base in axes + base * (previous_power - 1).
        require(add_forms((axes, 0), scale_form(base, (-1, 1))) == (-1, base),
                f"deviation bound recurrence failed in base {base}")
        for arity in range(2, axes + 1):
            for corner, cell, *anchors in product((0, 1), repeat=arity + 2):
                digit = cell - sum(anchors, Fraction(0)) + (arity - 1) * corner
                reconstructed = corner + sum((anchor - corner for anchor in anchors), Fraction(0))
                require(abs(digit) <= axes, "digit exceeded its bound")
                require((digit == 0) == (cell == reconstructed),
                        "zero digit did not characterize reconstruction")
                digit_cases += 1

    pair_cases = 0
    for corner, first, second in product((0, 1), repeat=3):
        pair_value = first + second - corner
        require((pair_value not in (0, 1)) == (first != corner and second != corner),
                "binary pair restriction failed")
        pair_cases += 1
    print(f"PASS grid rigidity by modular induction in bases 3 and 4. {digit_cases} local digit cases and {pair_cases} Boolean pair cases.")


def build_grid(shape):
    cells = tuple(product(*(range(1, dimension + 1) for dimension in shape)))
    corner = shape
    free = [cell for cell in cells
            if sum((x != y for x, y in zip(cell, corner)), Fraction(0)) >= 2]
    base = len(shape) + 1
    baseline = base ** len(free)
    values = {cell: Fraction(baseline + base ** index) for index, cell in enumerate(free)}
    slices = [[tuple(cell for cell in cells if cell[axis] == coordinate)
               for coordinate in range(1, dimension + 1)]
              for axis, dimension in enumerate(shape)]

    for axis, dimension in enumerate(shape):
        target = len(cells) // dimension * baseline
        for coordinate, slice_cells in enumerate(slices[axis][:-1], start=1):
            reserved = corner[:axis] + (coordinate,) + corner[axis + 1:]
            assigned = [cell for cell in slice_cells if cell != reserved]
            require(reserved not in values and all(cell in values for cell in assigned),
                    f"slice balance is not determined for {shape}, {axis}, {coordinate}")
            values[reserved] = target - sum((values[cell] for cell in assigned), Fraction(0))

    total = len(cells) * baseline
    values[corner] = total - sum(values.values(), Fraction(0))
    require(set(values) == set(cells), f"valuation on {shape} is incomplete")
    require(all(value > 0 and value.denominator == 1 for value in values.values()),
            f"valuation on {shape} is not in positive integers")
    require(sum(values.values(), Fraction(0)) == total, f"wrong total on {shape}")
    for axis, dimension in enumerate(shape):
        target = len(cells) // dimension * baseline
        for slice_cells in slices[axis]:
            require(sum((values[cell] for cell in slice_cells), Fraction(0)) == target,
                    f"wrong slice total on {shape}, axis {axis}")
    integer_values = {cell: value.numerator for cell, value in values.items()}
    return cells, slices, integer_values, baseline, total


def verify_witness(shape, weights, expected_axes, conflict):
    cells, slices, values, baseline, total = build_grid(shape)
    require(all(weight > 0 for weight in weights) and sum(weights, Fraction(0)) == 1,
            f"invalid entitlements on {shape}")
    index = {cell: offset for offset, cell in enumerate(cells)}
    slice_masks = [[reduce(or_, (1 << index[cell] for cell in group), 0) for group in axis]
                   for axis in slices]
    demands = []
    allowed_axes = []
    candidates = []
    for weight in weights:
        demand = weight * total
        require(demand.denominator == 1 and demand.numerator % baseline == 0,
                f"demand is not a multiple of the baseline on {shape}")
        demands.append(demand.numerator)
        axes = tuple(axis for axis, size in enumerate(shape)
                     if (weight * size).denominator == 1)
        require(bool(axes), f"no OMMS slice witness for entitlement {weight} on {shape}")
        allowed_axes.append(tuple(axis + 1 for axis in axes))
        bundles = set()
        for axis in axes:
            count = (weight * shape[axis]).numerator
            require(0 < count < shape[axis] and count * (total // shape[axis]) == demand,
                    f"incorrect exact demand for {weight} on {shape}")
            bundles.update(reduce(or_, group, 0) for group in combinations(slice_masks[axis], count))
        candidates.append(bundles)

    require(tuple(allowed_axes) == expected_axes, f"unexpected eligible axes on {shape}")
    first, second = (candidates[agent] for agent in conflict)
    disjoint = sum((not (left & right) for left in first for right in second), Fraction(0))
    require(disjoint == 0, f"found a disjoint conflicting pair on {shape}")
    print(f"PASS {len(cells)} goods. Positive integers, {sum(shape, Fraction(0))} balanced slices, "
          f"eligible axes {allowed_axes}, candidate counts {[len(items) for items in candidates]}, "
          f"and {disjoint} disjoint pairs out of {len(first) * len(second)}.", flush=True)
    return [values[cell] for cell in cells], demands, candidates


def verify_all_subsets(values, demands, candidates):
    targets = {demand: set() for demand in demands}
    size = 1 << len(values)
    mask = 0
    value = 0
    lookup = targets.get
    # Successive Gray masks toggle the least significant set bit of the index.
    for index in range(1, size):
        changed = index & -index
        good_value = values[changed.bit_length() - 1]
        mask ^= changed
        value += good_value if mask & changed else -good_value
        matches = lookup(value)
        if matches is not None:
            matches.add(mask)
    require(all(targets[demand] == expected for demand, expected in zip(demands, candidates)),
            "exhaustive 24-good subset matches differ from slice candidates")
    multiplicities = [len(targets[demand]) for demand in demands]
    require(multiplicities == [4, 4, 6, 15], "wrong multiplicities for the four exact demands")
    print(f"PASS all {size} subsets on 24 goods. Exact demand multiplicities "
          f"in agent order {multiplicities}.", flush=True)


def verify_unbounded_family():
    # Take t = n-3 >= 0, d3 = 15(2t+1). Give t of the last t+1 agents
    # numerator 1 and give the remaining agent numerator 11(2t+1)-t.
    # Every form is (constant, coefficient of t), with exact coefficients.
    dimension = (15, 30)
    last_numerator = (11, 21)
    ones_total = (0, 1)
    require(min(dimension) > 0 and min(last_numerator) > 0,
            "family has a nonpositive dimension or entitlement numerator")
    first = Fraction(1, 6)
    second = Fraction(1, 10)
    require(first + second + Fraction(11, 15) == 1, "family entitlements do not sum to one")
    require(add_forms(last_numerator, ones_total) == scale_form(Fraction(11, 15), dimension),
            "wrong total numerator for the agents on axis three")

    for weight, own_size, other_size, quotient in ((first, 6, 10, (2, 5)),
                                                   (second, 10, 6, (1, 3))):
        require(weight * own_size == 1 and (weight * other_size).denominator > 1,
                f"family fails to separate the first two axes for {weight}")
        require(scale_form(weight, dimension) == add_forms(quotient, (Fraction(1, 2), 0)),
                f"family can have an integral third-axis entitlement for {weight}")
    print("PASS every n=t+3 with integer t>=0. d3=30t+15, last numerator=21t+11, "
          "and third-axis products 5t+5/2 and 3t+3/2 force the first two agents onto different axes.")


def partition_masks(goods):
    if goods == 0:
        yield ()
        return
    bit = 1 << (goods - 1)
    for partition in partition_masks(goods - 1):
        yield partition + (bit,)
        for block, mask in enumerate(partition):
            yield partition[:block] + (mask | bit,) + partition[block + 1:]


def subset_values(values):
    totals = [0] * (1 << len(values))
    for mask in range(1, len(totals)):
        bit = mask & -mask
        totals[mask] = totals[mask ^ bit] + values[bit.bit_length() - 1]
    return totals


def positive_breakpoints(partitions, totals, denominator):
    best = [0] * (denominator + 1)
    for partition in partitions:
        prefix = 0
        step = denominator // len(partition)
        for count, value in enumerate(sorted(totals[mask] for mask in partition), start=1):
            prefix += value
            cost = count * step
            if prefix > best[cost]:
                best[cost] = prefix
    frontier = []
    demand = 0
    for cost, value in enumerate(best):
        if value > demand:
            demand = value
            frontier.append((cost, demand))
    return frontier


def feasible_profiles(frontier, budget, upper=None):
    if upper is None:
        upper = len(frontier)
    for index in range(upper):
        cost, demand = frontier[index]
        if cost > budget:
            break
        yield (demand,)
        for tail in feasible_profiles(frontier, budget - cost, index + 1):
            yield (demand,) + tail


def verify_small_search():
    profiles = 0
    multisets = 0

    @cache
    def minimum_total(demands):
        return sum(demands, Fraction(0))

    for goods in range(1, 9):
        partitions = tuple(partition_masks(goods))
        denominator = lcm(*range(1, goods + 1))
        for values in combinations_with_replacement(range(1, 6), goods):
            multisets += 1
            totals = subset_values(values)

            @cache
            def pack(remaining, demands):
                if totals[remaining] < minimum_total(demands) or remaining.bit_count() < len(demands):
                    return False
                if len(demands) == 1:
                    return True
                head, tail = demands[0], demands[1:]
                bundle = remaining
                while bundle:
                    if totals[bundle] >= head and pack(remaining ^ bundle, tail):
                        return True
                    bundle = (bundle - 1) & remaining
                return False

            frontier = positive_breakpoints(partitions, totals, denominator)
            for demands in feasible_profiles(frontier, denominator):
                require(pack(len(totals) - 1, demands),
                        f"unpackable small-search profile {demands} for goods {values}")
                profiles += 1
            pack.cache_clear()
    print(f"PASS small-instance search. {multisets} multisets, {profiles} positive demand profiles, zero unpackable.", flush=True)


def main():
    verify_universal_reductions()
    verify_unbounded_family()
    verify_witness((6, 10, 15), (Fraction(1, 6), Fraction(1, 10), Fraction(11, 15)),
                   ((1,), (2,), (3,)), (0, 1))
    witness = verify_witness((4, 6), (Fraction(1, 4), Fraction(1, 4), Fraction(1, 6), Fraction(1, 3)),
                             ((1,), (1,), (2,), (2,)), (0, 2))
    verify_all_subsets(*witness)
    verify_small_search()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
