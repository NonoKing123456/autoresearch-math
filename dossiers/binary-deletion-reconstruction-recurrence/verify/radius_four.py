"""Rebuild the saturated-state loss certificate from its mathematical rules."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import comb


def require(condition, message):
    if not condition:
        print(message)
        raise SystemExit(1)


COLUMNS = tuple(product("01", repeat=2))
LIMIT = 106
START = ((3, 3, 1),)
EXPECTED = (256, 384, 512, 640, 792, 1000, 1360, 1904, 2340, 2548, 2604, 2624)


@cache
def outputs(word, retained):
    return {"".join(word[i] for i in positions)
            for positions in combinations(range(len(word)), retained)}


def head_matches(x, y, a, b, letters):
    """Consume the first copy of each chosen bit in each available suffix."""
    for bit in letters:
        i = x.find(bit, 0, a + 1)
        j = y.find(bit, 0, b + 1)
        if i >= 0 and j >= 0:
            yield a - i, b - j


def saturation_step(x, y, a, b, terminal):
    """Return the exact charge and child budgets, or reject."""
    if a == 0 or b == 0:
        shorter = x if a == 0 else y
        child = next(head_matches(x, y, a, b, shorter[0]), None)
        if child is None:
            return None
        if terminal:
            return 0, ()
        return int(shorter[0] == shorter[1]), (child,)

    if terminal:
        if a == b == 1 and len(set(x)) == len(set(y)) == 2:
            return 1, ()
        return None

    capacity = comb(a + b, a)
    if x[0] != y[0]:
        targets = tuple(head_matches(x, y, a, b, "01"))
        if set(targets) != {(a - 1, b), (a, b - 1)}:
            return None
        return capacity, targets

    # An output beginning with the opposite bit skips the common head.
    # In the children its possible first-bit class is determined by the
    # saturation split, using the next pair of heads.
    opposite = "1" if x[0] == "0" else "0"
    next_x, next_y = x[1], y[1]
    if next_x == next_y:
        opposite_count = capacity if next_x == opposite else 0
    elif next_x == opposite:
        opposite_count = comb(a + b - 1, a)
    else:
        opposite_count = comb(a + b - 1, b)
    return capacity - opposite_count, ((a, b),)


def step_loss(x, y, p, multiplicities, terminal):
    charges = 0
    children = Counter()
    for a, b, multiplicity in multiplicities:
        step = saturation_step(x[p - a:], y[p - b:], a, b, terminal)
        if step is None:
            return None
        charge, targets = step
        require(charge >= 0, f"Negative loss charge: {x}, {y}, {p}, {a}, {b}")
        charges += multiplicity * charge
        for target in targets:
            children[target] += multiplicity
    return charges, tuple(sorted((a, b, k) for (a, b), k in children.items()))


def advance_existence(x, y, p, budgets, full):
    children = set()
    for a, b in budgets:
        suffix_x, suffix_y = x[p - a:], y[p - b:]
        letters = "01" if full or suffix_x[0] != suffix_y[0] else suffix_x[0]
        children.update(head_matches(suffix_x, suffix_y, a, b, letters))
    if full:
        # At the same output position, an earlier pair of suffix starts
        # contains every continuation of a later pair of suffix starts.
        return frozenset((a, b) for a, b in children
                         if not any(c >= a and d >= b and (c, d) != (a, b)
                                    for c, d in children))
    return frozenset(children)


def layer_check(full):
    # The newest input is kept as lookahead for the next layer. The cut is
    # always the penultimate index after an append, and the last at terminal.
    layer = {}
    for prefix in product(COLUMNS, repeat=4):
        x, y = ("".join(bits) for bits in zip(*prefix))
        budgets = advance_existence(x, y, 2, {(2, 2)}, full)
        layer[x, y, START, budgets] = 0
    sizes = [len(layer)]
    terminal_counts = []
    for length in range(4, 17):
        if length >= 13:
            passing = []
            for (x, y, vector, budgets), cost in layer.items():
                if advance_existence(x, y, 3, budgets, full):
                    continue
                step = step_loss(x, y, 3, vector, True)
                if step is not None:
                    passing.append(cost + step[0])
            require(all(cost >= LIMIT for cost in passing),
                    f"Length {length}: terminal loss below {LIMIT}: {min(passing, default=None)}")
            terminal_counts.append((length, len(passing), min(passing, default=None)))
        if length == 16:
            break
        successor = {}
        for (x, y, vector, budgets), cost in layer.items():
            for bit_x, bit_y in COLUMNS:
                extended_x, extended_y = x + bit_x, y + bit_y
                step = step_loss(extended_x, extended_y, 3, vector, False)
                if step is None or cost + step[0] >= LIMIT:
                    continue
                new_budgets = advance_existence(extended_x, extended_y, 3, budgets, full)
                key = extended_x[1:], extended_y[1:], step[1], new_budgets
                successor[key] = min(successor.get(key, LIMIT), cost + step[0])
        if length == 15:
            require(successor == layer, f"Fixed point failed, full alphabet mode={full}")
        layer = successor
        sizes.append(len(layer))

    if not full:
        require(tuple(sizes[:-1]) == EXPECTED, f"Published layer sizes disagree: {sizes}")
    mode = "appendix head rule" if not full else "all first bits with suffix dominance"
    print(f"{mode}: layer sizes m=4..16 {sizes}; exact m=15/16 key-cost equality")
    print(f"{mode}: terminals (length, count, minimum loss) {terminal_counts}")


def check_local_saturation():
    checked = 0
    for r, a, b in product(range(1, 5), range(4), range(4)):
        words_x = map("".join, product("01", repeat=r + a))
        words_y = tuple(map("".join, product("01", repeat=r + b)))
        capacity = comb(a + b, a)
        for x in words_x:
            for y in words_y:
                if len(outputs(x, r) & outputs(y, r)) != capacity:
                    continue
                if outputs(x, r + 1) & outputs(y, r + 1):
                    continue

                charge_and_children = saturation_step(x, y, a, b, r == 1)
                require(charge_and_children is not None, f"Saturated state rejected: {r,a,b,x,y}")
                charge, children = charge_and_children
                rebuilt_loss = charge
                for c, d in children:
                    child_x = x[1 + a - c:]
                    child_y = y[1 + b - d:]
                    child_capacity = comb(c + d, c)
                    require(len(outputs(child_x, r - 1) & outputs(child_y, r - 1)) == child_capacity
                            and not (outputs(child_x, r) & outputs(child_y, r)),
                            f"Invalid saturated child: {r,a,b,x,y,c,d}")
                    rebuilt_loss += ((r - 1) * child_capacity
                                     - len(outputs(child_x, r - 2) & outputs(child_y, r - 2)))
                expected_loss = r * capacity - len(outputs(x, r - 1) & outputs(y, r - 1))
                require(rebuilt_loss == expected_loss,
                        f"Loss mismatch: {r,a,b,x,y}: {rebuilt_loss} != {expected_loss}")
                checked += 1
    print(f"Direct subset intersections verify loss rules on {checked} saturated suffix pairs "
          "for r=1..4 and a,b=0..3")


def check_witness():
    x, y = "0110011001010", "1010101010101"
    first, last = len(x), 35
    witness_at_first = witness_at_last = None
    for n in range(first, last + 1):
        actual = tuple(len(outputs(x, n - s) & outputs(y, n - s)) for s in range(5))
        require(actual == (0, 0, 0, 20, 20 * n - 166), f"Witness failed at {n}: {actual}")
        if n == first:
            witness_at_first = actual
        if n == last:
            witness_at_last = actual
            final_mark = max(i for i in range(1, n) if x[i] == x[i - 1] or y[i] == y[i - 1])
            require(final_mark == 8 and n - final_mark == 2 * (2 * 4 + 3) + 4 + 1,
                    f"Unexpected final alternating interval: {final_mark}, {n}")
        outputs.cache_clear()
        x += "0" if x[-1] == "1" else "1"
        y += "0" if y[-1] == "1" else "1"
    require(19 * (179 - 3) + comb(8, 4) == 20 * 179 - 166 and 20 > 19,
            "Unsaturated-case cutoff failed")
    print(f"Direct lower witnesses n=13..35: endpoints {witness_at_first}, {witness_at_last}; "
          "35 has the final long interval 9..35")
    print("Unsaturated upper bound 19n+13 meets 20n-166 at n=179 and has smaller slope")


def main():
    check_local_saturation()
    outputs.cache_clear()
    layer_check(full=False)
    layer_check(full=True)
    check_witness()
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
