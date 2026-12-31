"""Finite checks for the exterior update and the higher likelihood moments."""
from fractions import Fraction
from itertools import product


def neighbors(v):
    for i in range(3):
        for step in (-1, 1):
            w = list(v)
            w[i] += step
            yield tuple(w)


# A hollow box with two openings. All sites outside it are vacant.
# Its 12 inner sites and both openings can be vacant or occupied.
box = set(product(range(5), range(4), range(4)))
inner = set(product(range(1, 4), range(1, 3), range(1, 3)))
gates = {(0, 1, 1), (4, 2, 2)}
variable = sorted(inner | gates)
shell = box - inner
adj = {v: set(neighbors(v)) & box for v in box}


def outside(vacant):
    reached = vacant & shell
    todo = list(reached)
    while todo:
        for w in adj[todo.pop()] & vacant - reached:
            reached.add(w)
            todo.append(w)
    return reached


def visible(occupied, exterior):
    # Shell sites also see the permanently vacant outside of the box.
    return {v for v in occupied if v in shell or adj[v] & exterior}


def check_updates():
    hidden = recorded = cuts = 0
    for mask in range(1 << len(variable)):
        vacant = {v for j, v in enumerate(variable) if mask & (1 << j)}
        occupied = box - vacant
        exterior = outside(vacant)
        old = visible(occupied, exterior)
        for x in vacant:
            if not adj[x] & occupied:
                continue
            actual = outside(vacant - {x})
            actual_border = visible(occupied | {x}, actual)
            if x in exterior:
                recorded += 1
                cuts += len(actual) < len(exterior) - 1
                predicted = outside(exterior - {x})
                predicted_border = visible(old | {x}, predicted)
            else:
                hidden += 1
                predicted, predicted_border = exterior, old
            if actual != predicted or actual_border != predicted_border:
                raise AssertionError((mask, x))
    if min(recorded, hidden, cuts) <= 0:
        raise AssertionError("Missing a transition type")
    print(f"Recorded jumps {recorded}, hidden jumps {hidden}, cuts {cuts}")


def check_moments():
    count = 0
    for q, m, g in product(range(2, 81), (1, Fraction(5, 2), 16), (1, 24, 200)):
        length = 128 * q * m * g**2
        delta = Fraction(32 * g, length)
        power = (1 + delta)**q
        excess = power - 1 - q * delta
        if not (power < 2 and 0 <= excess <= (q * delta)**2
                and 2 * m * length * excess <= 16 * q):
            raise AssertionError((q, m, g))
        count += 1
    print(f"Rational likelihood bounds checked {count}")


if __name__ == "__main__":
    check_updates()
    check_moments()
