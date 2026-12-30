"""Exact linear arithmetic for audit_a_check, using only the standard library.

A formula maps a desired truth value to a disjunction of systems of rows.
Each row represents a linear form >= 0 (last flag 0) or > 0 (flag 1).
Fourier-Motzkin elimination decides each system over the reals.
"""
from fractions import Fraction
from itertools import product
from math import gcd, lcm


NAMES = "u nn n p x y s r fast_cap".split()


class Form:
    def __init__(self, coefficients):
        self.v = tuple(coefficients)

    def __add__(self, other):
        return Form(a+b for a,b in zip(self.v, RealVal(other).v))

    __radd__ = __add__

    def __mul__(self, scale):
        scale = Fraction(scale)
        return Form(a*scale for a in self.v)

    __rmul__ = __mul__

    def __truediv__(self, scale):
        return self * (Fraction(1)/scale)

    def __sub__(self, other):
        return self + RealVal(other)*(-1)

    def __rsub__(self, other):
        return RealVal(other) - self

    def comparison(self, strict):
        d = lcm(*(a.denominator for a in self.v))
        row = tuple(int(a*d) for a in self.v)
        opposite = tuple(-a for a in row)
        return lambda truth: [((row+(strict,)) if truth else (opposite+(not strict,)),)]

    def __ge__(self, other): return (self-other).comparison(False)
    def __gt__(self, other): return (self-other).comparison(True)
    def __le__(self, other): return (other-self).comparison(False)
    def __lt__(self, other): return (other-self).comparison(True)
    def __eq__(self, other): return And(self >= other, self <= other)


def RealVal(value):
    if isinstance(value, Form):
        return value
    return Form([0]*len(NAMES) + [Fraction(value)])


def Reals(names):
    for name in names.split():
        v = [0]*(len(NAMES)+1)
        v[NAMES.index(name)] = 1
        yield Form(v)


def cases(formula, truth):
    if isinstance(formula, bool):
        return [()] if truth == formula else []
    return formula(truth)


def And(*args):
    def expand(truth):
        if truth:
            return [sum(choice, ()) for choice in product(*(cases(q, True) for q in args))]
        return [rows for q in args for rows in cases(q, False)]
    return expand


def Not(q): return lambda truth: cases(q, not truth)
def Or(*args): return Not(And(*(Not(q) for q in args)))
def Implies(p, q): return Or(Not(p), q)


def If(test, yes, no):
    return lambda truth: [a+b for flag, branch in ((True, yes), (False, no))
                          for a in cases(test, flag) for b in cases(branch, truth)]


def feasible(rows):
    # Eliminate state variables before the three parameters. An equality
    # supplies both a lower and an upper bound, so substitution suffices.
    rows = set(rows)
    for i in range(len(NAMES)):
        pos = [r for r in rows if r[i] > 0]
        neg = [r for r in rows if r[i] < 0]
        rest = {r for r in rows if not r[i]}
        for r in pos:
            opposite = tuple(-a for a in r[:-1]) + (False,)
            if not r[-1] and opposite in rows:
                pairs = [(r, b) for b in neg] + [(a, opposite) for a in pos]
                break
        else:
            pairs = product(pos, neg)
        # All lower bounds must be compatible with all upper bounds.
        for a,b in pairs:
            v = tuple(a[i]*y-b[i]*x for x,y in zip(a[:-1], b[:-1]))
            strict = a[-1] or b[-1]
            if not any(v[:-1]):
                if v[-1] < 0 or (v[-1] == 0 and strict):
                    return False
                continue
            d = gcd(*v)
            rest.add(tuple(x//d for x in v) + (strict,))
        rows = rest
    return all(r[-2] > 0 or (not r[-1] and r[-2] == 0) for r in rows)


def satisfiable(formula):
    return any(feasible(rows) for rows in cases(formula, True))


if __name__ == "__main__":
    x,y = Reals("x y")
    for condition, expected in [
        (And(x >= 0, x < 0), False), (And(x >= 0, x <= 0), True),
        (And(2*x == y, y == 1, x > RealVal("0.5")), False),
        (And(2*x == y, y == 1, x >= RealVal("0.5")), True),
        (Not(If(x > 0, x >= 0, x <= 0)), False),
        (Not(Implies(x >= 0, x > 0)), True),
    ]:
        if satisfiable(condition) != expected:
            raise AssertionError("linear arithmetic self-test failed")
    print("Linear arithmetic self-tests passed.")
