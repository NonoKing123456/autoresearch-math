"""Integer interval enclosures on a fixed 48-bit fractional grid."""
from fractions import Fraction
from math import isqrt

SCALE = 1 << 48


def ceil_div(numerator, denominator):
    return -((-numerator) // denominator)


class Interval:
    __slots__ = ("lo", "hi")

    def __init__(self, lo, hi):
        self.lo, self.hi = lo, hi

    @staticmethod
    def of(value):
        if isinstance(value, Interval):
            return value
        if isinstance(value, int):
            return Interval(value * SCALE, value * SCALE)
        if isinstance(value, Fraction):
            n = value.numerator * SCALE
            d = value.denominator
            return Interval(n // d, ceil_div(n, d))
        raise TypeError(value)

    def __add__(self, other):
        other = Interval.of(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        other = Interval.of(other)
        return Interval(self.lo - other.hi, self.hi - other.lo)

    def __rsub__(self, other):
        other = Interval.of(other)
        return Interval(other.lo - self.hi, other.hi - self.lo)

    def __mul__(self, other):
        if isinstance(other, int):
            a, b = self.lo * other, self.hi * other
            return Interval(min(a, b), max(a, b))
        other = Interval.of(other)
        a, b, c, d = (self.lo * other.lo, self.lo * other.hi,
                      self.hi * other.lo, self.hi * other.hi)
        return Interval(min(a, b, c, d) // SCALE, ceil_div(max(a, b, c, d), SCALE))

    __rmul__ = __mul__

    def __truediv__(self, other):
        if isinstance(other, int) and other > 0:
            return Interval(self.lo // other, ceil_div(self.hi, other))
        other = Interval.of(other)
        if other.lo <= 0:
            raise ValueError("interval division requires a positive denominator")
        a, b = self.lo * SCALE, self.hi * SCALE
        lo = a // (other.lo if a < 0 else other.hi)
        hi = ceil_div(b, other.lo if b > 0 else other.hi)
        return Interval(lo, hi)

    def __rtruediv__(self, other):
        return Interval.of(other) / self

    def square(self):
        a, b = self.lo ** 2, self.hi ** 2
        lo = 0 if self.lo <= 0 <= self.hi else min(a, b)
        return Interval(lo // SCALE, ceil_div(max(a, b), SCALE))

    def nonnegative_part(self):
        return Interval(max(0, self.lo), max(0, self.hi))

    def sqrt(self):
        if self.lo < 0:
            raise ValueError("square root requires nonnegative lower bound")
        lo, hi = isqrt(self.lo * SCALE), isqrt(self.hi * SCALE)
        return Interval(lo, hi + int(hi * hi < self.hi * SCALE))

    def __repr__(self):
        return f"[{Fraction(self.lo, SCALE)}, {Fraction(self.hi, SCALE)}]"


def bounds(lo, hi):
    return Interval(Interval.of(lo).lo, Interval.of(hi).hi)


def require(condition, message):
    if not condition:
        print(f"FAILED {message}", flush=True)
        raise SystemExit(1)


def cover(label, box, classify, weights, depth_cap=60, visit_cap=1_000_000):
    """Cover the input using closed children. The classifier may tighten a box."""
    pending = [(box, 0)]
    visits = deepest = 0
    while pending:
        box, depth = pending.pop()
        deepest = max(deepest, depth)
        visits += 1
        require(visits <= visit_cap, f"{label}: visit cap, box {box}")
        unresolved = classify(box)
        if unresolved is None:
            continue
        require(depth < depth_cap, f"{label}: unresolved at depth {depth}, box {unresolved}")
        axis = max(range(len(weights)),
                   key=lambda j: weights[j] * (unresolved[j].hi - unresolved[j].lo))
        coordinate = unresolved[axis]
        mid = (coordinate.lo + coordinate.hi) // 2
        require(coordinate.lo < mid < coordinate.hi, f"{label}: grid exhausted")
        prefix, suffix = unresolved[:axis], unresolved[axis + 1:]
        pending.append((prefix + (Interval(coordinate.lo, mid),) + suffix, depth + 1))
        pending.append((prefix + (Interval(mid, coordinate.hi),) + suffix, depth + 1))
    return visits, deepest
