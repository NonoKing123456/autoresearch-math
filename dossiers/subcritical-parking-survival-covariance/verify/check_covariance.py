"""Check (7) and (8) at t=1 through degree five in p, using exact fractions.

Run with python verify/check_covariance.py. A balanced gap with j cars
contributes a multiple of p^j (1-p)^(j+1), so only j <= 5 are needed.
"""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import cache
from itertools import combinations, product
from math import comb


ORDER = 5
ZERO = (0,) * (ORDER + 1)
ONE = (1,) + ZERO[1:]
V = (1, -2) + ZERO[2:]


def add(*polys):
    return tuple(map(sum, zip(ZERO, *polys)))


def mul(a, b):
    out = list(ZERO)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b[:ORDER + 1 - i]):
                if y:
                    out[i + j] += x * y
    return tuple(out)


def word(cars, spots, mass=1):
    return tuple(mass * (-1)**(k-cars) * comb(spots, k-cars) if k >= cars else 0
                 for k in range(ORDER + 1))


def first_step(cars, holes, boundary=None):
    """Enumerate jumps and all labeled tie winners, dropping exits."""
    for jumps in product((-1, 1), repeat=len(cars)):
        dest = {x: x + dx for x, dx in zip(cars, jumps)}
        if boundary and any(y in (0, boundary) for y in dest.values()):
            continue
        contests = defaultdict(list)
        for x, y in dest.items():
            if y in holes:
                contests[y].append(x)
        ties = sum(len(group) == 2 for group in contests.values())
        weight = Fraction(1, 2**(len(cars) + ties))
        for winners in product(*contests.values()):
            active = dest.keys() - set(winners)
            yield active, tuple(sorted(dest[x] for x in active)), holes.difference(contests), weight


def direct(tags):
    """At step one each tag depends only on input within distance two."""
    sites = frozenset(x + dx for x in tags for dx in range(-2, 3))
    result = ZERO
    for count in range(len(tags), ORDER + 1):
        mass = 0
        for cars in combinations(sorted(sites), count):
            if tags.issubset(cars):
                mass += sum(w for active, _, _, w in first_step(cars, sites.difference(cars))
                            if tags <= active)
        result = add(result, word(count, len(sites) - count, mass))
    return result


def gap(j):
    """Return total mass, one-tag masses by offset, pair masses by distance."""
    n = 2*j + 1
    sites = frozenset(range(1, n))

    @cache
    def candidate(cars, holes):
        # Guess a completion probability by letting the leftmost car move
        # until it hits a hole or exits. Check the guess synchronously below.
        if not cars:
            return Fraction(1)
        x = cars[0]
        left = max((y for y in holes if y < x), default=0)
        right = min((y for y in holes if y > x), default=n)
        return sum(Fraction(dist, right-left) * candidate(cars[1:], holes - {y})
                   for y, dist in ((left, right-x), (right, x-left)) if y in holes)

    todo = set()
    total = 0
    single, pair = Counter(), Counter()
    for cars in combinations(range(1, n), j):
        for active, positions, holes, weight in first_step(cars, sites.difference(cars), n):
            todo.add((positions, holes))
            mass = weight * candidate(positions, holes)
            total += mass
            for x in active:
                single[x] += mass
            for x, y in combinations(sorted(active), 2):
                pair[y-x] += mass

    # Verify the full synchronous averaging equation at every reachable
    # nonterminal state. After the mark, winners' identities are immaterial.
    # Absorption or exit occurs a.s. by finite-interval walk confinement,
    # so these equations with boundary values 1 and 0 determine the law.
    seen = set()
    while todo:
        cars, holes = todo.pop()
        if not cars:
            assert not holes
            continue
        seen.add((cars, holes))
        expected = 0
        for jumps in product((-1, 1), repeat=len(cars)):
            arrivals = [x + dx for x, dx in zip(cars, jumps)]
            if 0 in arrivals or n in arrivals:
                continue
            filled = holes.intersection(arrivals)
            for x in filled:
                arrivals.remove(x)
            state = (tuple(sorted(arrivals)), holes - filled)
            if state not in seen:
                todo.add(state)
            expected += candidate(*state)
        assert expected == 2**len(cars) * candidate(cars, holes)
    assert total == comb(2*j, j) // (j+1)
    candidate.cache_clear()
    return total, single, pair


def main():
    f, single = {}, {}
    pair = defaultdict(lambda: ZERO)
    for j in range(ORDER + 1):
        total, by_offset, by_distance = gap(j)
        n = 2*j + 1
        f[n] = word(j, j+1, total)
        for i, mass in by_offset.items():
            single[n, i] = word(j, j+1, mass)
        for d, mass in by_distance.items():
            pair[d] = add(pair[d], word(j, j+1, mass))
    mu = direct({0})
    assert mul(V, add(*single.values())) == mu
    u = {0: ONE}
    signs = set()
    for d in range(1, 11):
        u[d] = add(*(mul(f[n], u[d-n]) for n in f if n <= d))
        shared = mul(V, pair[d])
        error = ZERO
        for (n, i), first in single.items():
            for (_, j), second in single.items():
                k = d - (n-i) - j
                term = mul(mul(first, second), add(u.get(k, ZERO), mul((-1,), V)))
                if any(term):
                    signs.add((k > 0) - (k < 0))
                error = add(error, term)
        correction = mul(V, error)
        observed = add(direct({0, d}), mul((-1,), mul(mu, mu)))
        assert add(shared, correction) == observed, d
        if d >= 5:
            assert observed == ZERO
        if d == 5:
            assert any(shared) and any(correction)
    assert signs == {-1, 0, 1}
    print(f"One-step covariance matched through p^{ORDER} at d=1,...,10.")
    print("All offset signs contributed. Nonzero terms cancelled exactly at d=5.")


if __name__ == "__main__":
    main()
