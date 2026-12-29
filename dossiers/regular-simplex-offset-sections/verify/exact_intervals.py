
"""Independent outward-rounded integer intervals and closed-box coverage."""
from fractions import Fraction
from math import isqrt

S = 1 << 48


def require(condition, evidence):
    if not condition:
        print("FAILED", evidence, flush=True)
        raise SystemExit(1)


def ceil_div(a, b):
    return -((-a) // b)


class Interval:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    @classmethod
    def hull(cls, lo, hi):
        a, b = Fraction(lo) * S, Fraction(hi) * S
        return cls(a.numerator // a.denominator, ceil_div(b.numerator, b.denominator))

    @classmethod
    def point(cls, value):
        if isinstance(value, int):
            return cls(value * S, value * S)
        return cls.hull(value, value)

    def __repr__(self):
        return f"[{self.lo}/{S},{self.hi}/{S}]"

    def __add__(self, other):
        other = interval(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        other = interval(other)
        return Interval(self.lo - other.hi, self.hi - other.lo)

    def __rsub__(self, other):
        return interval(other) - self

    def __mul__(self, other):
        other = interval(other)
        a, b, c, d = self.lo, self.hi, other.lo, other.hi
        products = a*c, a*d, b*c, b*d
        return Interval(min(products) // S, ceil_div(max(products), S))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = interval(other)
        require(other.lo > 0, ("division", self, other))
        a, b = self.lo * S, self.hi * S
        upper_denom, lower_denom = other.hi, other.lo
        lo = a // (lower_denom if a < 0 else upper_denom)
        hi = ceil_div(b, lower_denom if b > 0 else upper_denom)
        return Interval(lo, hi)

    def __rtruediv__(self, other):
        return interval(other) / self

    def square(self):
        a, b = self.lo, self.hi
        lower = 0 if a <= 0 <= b else min(a*a, b*b)
        return Interval(lower // S, ceil_div(max(a*a, b*b), S))

    def positive_part(self):
        return Interval(max(0, self.lo), max(0, self.hi))

    def sqrt(self):
        require(self.lo >= 0, ("sqrt", self))
        lower = isqrt(self.lo * S)
        upper = isqrt(self.hi * S)
        return Interval(lower, upper + (upper * upper != self.hi * S))


def interval(value):
    return value if isinstance(value, Interval) else Interval.point(value)


def cover(name, bounds, closes, *, weights=None, depth_limit=60, visit_limit=1_000_000):
    root = tuple(Interval.hull(*bound) for bound in bounds)
    weights = weights or (1,) * len(root)
    stack = [(root, 0)]
    visits = deepest = 0
    while stack:
        box, depth = stack.pop()
        visits += 1
        deepest = max(deepest, depth)
        require(visits <= visit_limit, ("visit limit", name, box, depth))
        if closes(*box):
            continue
        index = max(range(len(box)), key=lambda i: weights[i] * (box[i].hi - box[i].lo))
        selected = box[index]
        middle = (selected.lo + selected.hi) // 2
        require(depth < depth_limit and selected.lo < middle < selected.hi,
                ("unresolved box", name, depth, box))
        stack.append((box[:index] + (Interval(selected.lo, middle),) + box[index+1:], depth+1))
        stack.append((box[:index] + (Interval(middle, selected.hi),) + box[index+1:], depth+1))
    return visits, deepest

