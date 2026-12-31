"""Check both audit witnesses against the exact subdivision in check_main.py."""
from fractions import Fraction as F

from check_main import certify


def check(label, v, delta, expected_excess):
    x = y = F(255, 256)
    cycle = 4*x
    w = x*y*v
    c = 1-w
    t = (1-x*y)/c
    mass = cycle*c/w
    excess = x + c*c*(delta-x) + c*t - 2*c*w*t*t/(3*cycle) - 1
    if not (F(1, 32) < c < 1 and 0 < t < min(1, mass)
            and 0 <= delta <= x and excess == expected_excess > 0):
        raise ArithmeticError((label, "invalid witness", c, t, mass, excess))

    point = (x, y, v)
    box = [(F(0), F(1))]*3
    for depth in range(26):
        if depth == 18 and box != [(F(63, 64), F(1))]*2 + [(F(61, 64), F(31, 32))]:
            raise ArithmeticError((label, "unexpected box", box))
        tag = certify(box)
        if tag == "outside":
            raise ArithmeticError((label, "feasible point excluded", depth, box))
        if tag in ("without_j", "quadratic"):
            print(label, "excess in (7)", excess, "certified at depth", depth, tag)
            return
        i = depth % 3
        lo, hi = box[i]
        mid = (lo+hi)/2
        box[i] = (lo, mid) if point[i] <= mid else (mid, hi)
    raise ArithmeticError((label, "uncertified witness", point))


if __name__ == "__main__":
    check("A", F(123, 128), F(255, 256), F(13152370960681, 13104112992256)-1)
    check("B", F(24, 25), F(0), F(48147045873, 33414845562880))
