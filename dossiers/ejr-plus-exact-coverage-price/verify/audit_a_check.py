"""Cold audit. Coalition enumeration, all tied completions, and deletion witnesses.

Run with plain Python 3.10+ from the project root. All comparisons use integers.
"""

from functools import cached_property, lru_cache
from itertools import combinations


def seat_sets(candidates, size):
    for seats in combinations(range(candidates), size):
        yield sum(1 << c for c in seats)


class Profile:
    def __init__(self, ballots, weights, candidates, k):
        self.ballots = tuple(ballots)
        self.weights = tuple(weights)
        self.k = k
        self.n = sum(weights)
        self.candidates = candidates
        self.bits = tuple(1 << c for c in range(candidates))
        assert self.n > 0 and min(weights) > 0 and len(ballots) == len(weights)
        # Keep caches local to each election.
        self.state = lru_cache(None)(self._state)
        self.violations = lru_cache(None)(self._violations)

    def _state(self, seats):
        reps = tuple((seats & ballot).bit_count() for ballot in self.ballots)
        coverage = sum(w for w, r in zip(self.weights, reps) if r > 0)
        return reps, coverage

    def _violations(self, seats):
        reps, _ = self.state(seats)
        witnesses = []
        for candidate in self.bits:
            if seats & candidate:
                continue
            by_rep = [0] * (self.k + 1)
            for ballot, w, r in zip(self.ballots, self.weights, reps):
                if ballot & candidate:
                    by_rep[r] += w
            eligible = 0
            for level in range(1, self.k + 1):
                eligible += by_rep[level - 1]
                if eligible * self.k >= self.n * level:
                    witnesses.append((level, candidate))
        return tuple(witnesses)

    @cached_property
    def coalitions(self):
        # A violating group can include all copies of every type it contains.
        # Its largest cohesive level is the strongest ordinary EJR requirement.
        demands = []
        for size in range(1, len(self.weights) + 1):
            for group in combinations(range(len(self.weights)), size):
                shared = (1 << self.candidates) - 1
                mass = 0
                for i in group:
                    shared &= self.ballots[i]
                    mass += self.weights[i]
                level = min(shared.bit_count(), mass * self.k // self.n)
                if level:
                    demands.append((level, group))
        return demands

    def optima(self, check_partial=False):
        rows = []
        for seats in seat_sets(self.candidates, self.k):
            reps, coverage = self.state(seats)
            ejr = all(any(reps[i] >= h for i in group) for h, group in self.coalitions)
            plus = not self.violations(seats)
            assert not plus or ejr
            rows.append((seats, coverage, ejr, plus))
        optimum = max(c for _, c, _, _ in rows)
        ordinary = max(c for _, c, ejr, _ in rows if ejr)
        strong = max(c for _, c, _, plus in rows if plus)
        scale = self.k * (self.k - 1)
        loss = (self.k - 1) ** 2 // 4
        assert strong * scale >= optimum * (scale - loss), (self.ballots, self.weights, self.k)
        if check_partial:
            self.check_completions(rows, optimum)
        return optimum, ordinary, strong

    def check_completions(self, rows, optimum):
        for size in range(self.k + 1):
            for prefix in seat_sets(self.candidates, size):
                _, covered = self.state(prefix)
                completions = [row for row in rows if row[0] & prefix == prefix]
                best = max(c for _, c, _, _ in completions)
                assert self.k * (optimum - best) <= size * (optimum - covered)
                if covered * self.k < size * self.n:
                    continue
                if any(h > 1 for h, _ in self.violations(prefix)):
                    continue
                assert all(plus for _, c, _, plus in completions if c == best)

    def greedy_moves(self, seats):
        options = self.violations(seats)
        highest = max((h for h, _ in options), default=0)
        return tuple((h, c) for h, c in options if h == highest and h > 1)

    def check_paths(self, seats=0, history=()):
        """Try every greedy tie-break. Replay each same-level suffix deletion."""
        for level, candidate in self.greedy_moves(seats):
            assert seats.bit_count() < self.k
            after = seats | candidate
            steps = history + ((level, candidate),)
            reps, reached = self.state(after)
            residual = reached * self.k - len(steps) * self.n
            reserve = sum(w * max(0, level - r) for w, r in zip(self.weights, reps) if r)
            assert level * residual >= self.k * reserve
            for index in reversed(range(len(steps))):
                if steps[index][0] != level:
                    break
                replay = 0
                for move in steps[:index] + steps[index + 1:]:
                    assert move in self.greedy_moves(replay)
                    replay |= move[1]
            self.check_paths(after, steps)


def small_profiles():
    count = 0
    for ballots in combinations(range(16), 4):
        for weights in [(1, 1, 1, 1), (2, 5, 1, 4), (7, 1, 2, 3)]:
            for k in (2, 3, 4):
                profile = Profile(ballots, weights, 4, k)
                profile.optima(check_partial=True)
                profile.check_paths()
                count += 1
    return count


def sharp_and_nearby():
    count = 0
    for k in range(2, 11):
        t = (k + 1) // 2
        ballots = [(1 << t) - 1] + [1 << j for j in range(t, t + k - 1)]
        weights = [t * (k - 1)] + [k - t] * (k - 1)
        # Move one voter across the binding quota in either direction.
        for change in (-1, 0, 1):
            adjusted = weights.copy()
            adjusted[0] += change
            adjusted[1] -= change
            pairs = [(a, w) for a, w in zip(ballots, adjusted) if w]
            election = Profile(*zip(*pairs), t + k - 1, k)
            optimum, ejr, plus = election.optima()
            assert optimum == sum(weights)
            if change == 0:
                assert ejr == plus == optimum - (k - 1) ** 2 // 4
            count += 1
    return count


def penultimate_deletions():
    # k=8 and one quota=200. Three initial candidates share a core,
    # have different private electorates, and tie at level three.
    # Only some of each private electorate approve the last candidate.
    unit, k, count = 200, 8, 0
    for x in range(88, 100):
        for missed in (1, 2, 3):
            ballots = [7]
            weights = [3 * unit - x]
            for i, miss in enumerate((0, missed, 1)):
                ballots.append((1 << i) | 8)
                weights.append(x - miss)
                if miss:
                    ballots.append(1 << i)
                    weights.append(miss)
            d = 2 * unit - 3 * x + missed + 1
            ballots.extend((8, 0))
            weights.extend((d, 1))  # Positive unavoidable coverage shortfall.
            outside = k * unit - sum(weights)
            for j in range(5):
                ballots.append(1 << (4 + j))
                weights.append(outside // 5 + int(j < outside % 5))
            election = Profile(ballots, weights, 9, k)
            _, covered_x = election.state(7)
            _, covered_g = election.state(15)
            e, delta = covered_g - 4 * unit, 4 * unit - covered_x
            H = k * unit - max(election.state(s)[1] for s in seat_sets(9, k))
            assert H == 1 and delta > 0
            if 7 * e + 4 * H >= 4 * unit:
                continue  # Section 5 assumes e < p(1-H) in normalized units.
            assert election.greedy_moves(7) == ((2, 8),)
            assert not election.greedy_moves(15)
            for deleted in (1, 2, 4):
                v = 7 ^ deleted
                pset = v | 8
                assert election.greedy_moves(v) == ((3, deleted),)
                v_reps, v_coverage = election.state(v)
                p_reps, p_coverage = election.state(pset)
                assert p_coverage >= 4 * unit
                assert election.violations(pset).count((3, deleted)) == 1
                assert all(h != 2 for h, _ in election.violations(pset))
                u = covered_x - v_coverage
                a = sum(w for w, rv, rp in zip(weights, v_reps, p_reps) if rv and rp == 2)
                b = sum(w for w, rv, rp in zip(weights, v_reps, p_reps) if rv and rp < 2)
                assert 7 * a + 11 * (b + u) + 4 * H < 33 * unit
                count += 1
    assert count > 0
    return count


if __name__ == "__main__":
    print("Profiles and sizes checked with all tied completions and greedy paths:", small_profiles())
    print("Sharp profiles and one-voter quota perturbations:", sharp_and_nearby())
    print("Penultimate deletions satisfying the strict budget premise:", penultimate_deletions())
