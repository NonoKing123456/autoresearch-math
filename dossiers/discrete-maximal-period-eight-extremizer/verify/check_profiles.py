"""Exact independent checks of the periodic part of PROOF_NOTE.md.

Run with python verify/check_profiles.py. No third-party dependencies.
"""
from fractions import Fraction as Q
from itertools import product


W = (1, 1, 1, 0, 0, 1, 0, 0)
WC = tuple(1 - x for x in W)


def rotations(w):
    return {w[j:] + w[:j] for j in range(len(w))}


def alt(w):
    return sum(w[::2]) - sum(w[1::2])


def least_period(w):
    return next(i for i in range(1, len(w) + 1) if w == w[i:] + w[:i])


def maximal(w, radius):
    p = len(w)
    return tuple(
        max(Q(sum(w[j % p] for j in range(i - a, i + b + 1)), a + b + 1)
            for a in range(radius + 1) for b in range(radius + 1))
        for i in range(p)
    )


def energies(w, orders):
    for _ in range(orders):
        w = tuple(b - a for a, b in zip(w, w[1:] + w[:1]))
        yield sum(x * x for x in w)


def check_counts():
    """Verify every maximum count in the proof, including lengths 9 to 15."""
    for w, rows, longer in (
        (W, {(3, 7): "01233444", (4, 6): "01123444"}, "5677788"),
        (WC, {(0, 2): "01223444", (1,): "00122344", (5,): "01234444"},
         "5667888"),
    ):
        for sites, short in rows.items():
            for i in sites:
                for length, expected in enumerate(short + longer, 1):
                    count = max(sum(w[(i - a + j) % 8] for j in range(length))
                                for a in range(length))
                    assert count == int(expected), (w, i, length, count)


def leading_mass(w):
    """Unnormalized Fourier mass at the top pair for an 8-word.

    Compute a + b*sqrt(2) as (a,b) using the cosine autocorrelation.
    """
    a = b = 0
    for i, x in enumerate(w):
        for j, y in enumerate(w):
            d = (i - j) % 8
            a += x * y * (2, 0, 0, 0, -2, 0, 0, 0)[d]
            b += x * y * (0, -1, 0, 1, 0, 1, 0, -1)[d]
    return a, b


def main():
    check_counts()
    orders = 64
    mw = maximal(W, 7)
    mc = maximal(WC, 7)
    assert mw == (1, 1, 1, Q(3, 4), Q(2, 3), 1, Q(2, 3), Q(3, 4))
    assert mc == (Q(2, 3), Q(8, 13), Q(2, 3), 1, 1, Q(4, 5), 1, 1)
    assert leading_mass(W) == leading_mass(WC) == (4, 0)
    assert alt(mw) ** 2 / 4 == Q(1, 144)
    benchmarks = list(zip(energies(mw, orders), energies(W, orders)))
    exceptions = rotations(W) | rotations(WC)
    failures = {}
    words = endpoints = 0
    for p in (6, 8):
        for w in product((0, 1), repeat=p):
            if alt(w):
                continue
            words += 1
            q = least_period(w)
            assert q in (1, 3, 4, 6, 8)
            reflected = any(all(w[i] == w[(s-i) % p] for i in range(p))
                            for s in range(1, p, 2))
            assert reflected == (w not in exceptions)
            mw0 = maximal(w, p - 1)
            assert mw0 == maximal(w, 2 * p)
            den = list(energies(w, orders))
            for level in sorted(set(mw0) | {0, 1}):
                endpoints += 1
                v = tuple(max(x, level) for x in mw0)
                if reflected:
                    assert alt(v) == 0
                elif w in rotations(W) and v == mw0:
                    assert abs(alt(v)) == Q(1, 6)
                else:
                    assert abs(alt(v)) <= Q(2, 15)
                for k, (num, d, (bn, bd)) in enumerate(
                        zip(energies(v, orders), den, benchmarks), 1):
                    if num * bd > bn * d:
                        failures.setdefault(k, (w, level))
    print(f"Checked {words} balanced words and {endpoints} clipping endpoints.")
    print(f"Orders through {orders} with any strict violation:", sorted(failures))
    print("All profile, symmetry, and leading coefficient assertions passed.")
    assert orders not in failures


if __name__ == "__main__":
    main()
