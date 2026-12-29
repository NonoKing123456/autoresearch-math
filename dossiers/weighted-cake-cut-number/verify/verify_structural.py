from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations, product


def require(condition, message):
    if not condition:
        print("FAIL", message)
        raise SystemExit(1)


def majority_floor():
    # Clear denominators at D=c. Both sides have degree at most three
    # in each of a,t,Q. A four-point Cartesian product proves identity
    # by applying the univariate root bound successively in each variable.
    for a, t, q_loss in product((F(0), F(1), F(2), F(3)), repeat=3):
        b, c = t - a, 1 - t
        left = ((c - a + c * q_loss) * (b + c)
                + (c - b + t * c - c * q_loss) * (a + c) - (a + c) * (b + c))
        right = 1 - 2 * t + t ** 3 - (2 * t + t * t) * a + 3 * a * a + c * q_loss * (b - a)
        require(left == right, ("majority polynomial identity", a, t, q_loss))
    branches = [0, 0, 0]
    for total in range(3, 49):
        for a in range(1, total):
            for b in range(a, total):
                c = total - a - b
                if 2 * c < total:
                    break
                t = a + b
                numerator = total ** 3 - 2 * t * total ** 2 + t ** 3
                numerator -= (2 * t * total + t * t) * a
                numerator += 3 * a * a * total
                for p_mass in range(c + 1, total + 1):
                    for q_mass in range(p_mass - c):
                        a_marked = (p_mass // a) * a
                        b_marked = ((total - q_mass) // b) * b
                        left = ((total * a_marked - t * q_mass) * (b + c)
                                + (total * b_marked - t * (total - p_mass)) * (a + c))
                        right = total * (a + c) * (b + c)
                        require(left > right, ("majority floor inequality", total, a, b, p_mass, q_mass))
                        branch = 0 if numerator >= 0 else (1 if q_mass >= total - 3 * b else 2)
                        branches[branch] += 1
    require(branches == [221140, 4030, 2720], ("majority branch counts", branches))
    print(f"Majority: polynomial identity exact, strict floor inequality on {sum(branches)} fixtures, branches {branches}")


def support_cell_bounds():
    # A fair allocation hits each of the indicated numbers of support cells.
    # Replace each hit cell by its owner, and each unhit cell by any label
    # present in it. The selected interior points never add label transitions.
    fixtures = [((2, 0, 2, 1, 2), (1, 1, 3), 4),
                ((1, 2, 1, 0, 1, 2, 1), (1, 2, 2), 4),
                ((2, 0, 2, 1, 2), (1, 1, 2), 3)]
    for owners, hits, expected in fixtures:
        best = len(owners)
        for labels in product(range(3), repeat=len(owners)):
            reached = tuple(sum(owner == label == i for owner, label in zip(owners, labels))
                            for i in range(3))
            if all(have >= need for have, need in zip(reached, hits)):
                changes = sum(a != b for a, b in zip(labels, labels[1:]))
                best = min(best, changes)
        require(best == expected, ("support-cell lower bound", owners, hits, best))
        print(f"Support cells: {len(owners)} cells, required hits {hits}, minimum {best} cuts")


def positive_compositions(total, length):
    for boundaries in combinations(range(1, total), length - 1):
        points = (0, *boundaries, total)
        yield tuple(F(b - a, total) for a, b in zip(points, points[1:]))


def candidate_values(intercepts, slopes, thresholds):
    candidates = {F(0), F(1)}
    for i, j in combinations(range(len(slopes)), 2):
        if slopes[i] != slopes[j]:
            candidates.add((intercepts[j] - intercepts[i]) / (slopes[i] - slopes[j]))
    for intercept, slope in zip(intercepts, slopes):
        if slope:
            candidates.update((bound - intercept) / slope for bound in thresholds)
    for t in sorted(candidates):
        if 0 <= t <= 1:
            yield tuple(intercept + slope * t for intercept, slope in zip(intercepts, slopes))


def rank_witness(profile, alpha, rank):
    # A nonempty closed affine feasible set in a cell contains a boundary
    # where two cumulatives meet, a quota is hit, or the cell ends.
    n = len(alpha)
    thresholds = {sum(items, F(0)) for count in (rank - 1, rank)
                  for items in combinations(alpha, count)}
    for cell in range(3):
        intercepts = tuple(sum(row[:cell], F(0)) for row in profile)
        slopes = tuple(row[cell] for row in profile)
        for values in candidate_values(intercepts, slopes, thresholds):
            pivot = sorted(values, reverse=True)[rank - 1]
            above = [i for i in range(n) if values[i] > pivot]
            tied = [i for i in range(n) if values[i] == pivot]
            base = sum((alpha[i] for i in above), F(0))
            for tied_before in combinations(tied, rank - 1 - len(above)):
                lower = base + sum((alpha[i] for i in tied_before), F(0))
                if any(lower <= pivot <= lower + alpha[i] for i in tied if i not in tied_before):
                    return True
    return False


def prescribed_ranks():
    rows = [(3, 0, 0), (0, 3, 0), (0, 0, 3), (1, 1, 1), (2, 0, 1), (0, 2, 1)]
    rows = [tuple(F(x, 3) for x in row) for row in rows]
    cases = 0
    for n in (3, 4):
        for profile in combinations_with_replacement(rows, n):
            for total in range(n, n + 3):
                for alpha in positive_compositions(total, n):
                    for rank in range(2, n):
                        require(rank_witness(profile, alpha, rank),
                                ("missing prescribed rank", profile, alpha, rank))
                        cases += 1
    require(cases == 4340, ("rank cases", cases))
    rows = ((10, 20, 35, 25), (5, 10, 30, 45), (20, 10, 25, 35))
    cuts = (F(0), F(1, 8), F(1, 2), F(3, 4), F(1))
    payoffs = [F(0)] * 3
    for a, b, agent in zip(cuts, cuts[1:], (2, 0, 1, 2)):
        for cell, value in enumerate(rows[agent]):
            overlap = max(F(0), min(b, F(cell + 1, 4)) - max(a, F(cell, 4)))
            payoffs[agent] += 4 * overlap * value
    require(payoffs == [25, 30, 45], ("tie fixture", payoffs))
    print(f"Prescribed ranks: {cases} exact fixtures, tie allocation pays {[int(x) for x in payoffs]}/90")


def maximum_word(alphabet, bounds):
    pairs = list(combinations(range(alphabet), 2))
    affected = [tuple(index for index, pair in enumerate(pairs) if label in pair)
                for label in range(alphabet)]

    @lru_cache(maxsize=None)
    def suffix(last, histories):
        best = 0
        for label in range(alphabet):
            if label == last:
                continue
            updated = list(histories)
            for index in affected[label]:
                previous, runs = histories[index]
                if previous == label:
                    continue
                if runs == bounds.get(pairs[index], 2) + 1:
                    break
                updated[index] = label, runs + 1
            else:
                best = max(best, 1 + suffix(label, tuple(updated)))
        return best

    # Without a depth cap, each legal letter after the first advances the
    # projection on the previous and current labels. The pair caps bound depth.
    result = suffix(-1, ((-1, 0),) * len(pairs))
    suffix.cache_clear()
    return result


def envelope_words():
    cases = 0
    for alphabet in range(1, 6):
        for pair_count in range(alphabet // 2 + 1):
            for limits in product((3, 4, 5), repeat=pair_count):
                bounds = {(2 * i, 2 * i + 1): limit for i, limit in enumerate(limits)}
                expected = 2 * alphabet - 1 + sum(limit - 2 for limit in limits)
                actual = maximum_word(alphabet, bounds)
                require(actual == expected, ("envelope words", alphabet, limits, actual, expected))
                cases += 1
    require(cases == 35, ("envelope cases", cases))
    print(f"Envelope words: exact maximum attained in all {cases} matching cases through five labels")


def regular_word_seams():
    # The gap argument gives at most two runs per label, so length at most 6.
    # Check all named cyclic rotations and both kinds of seam.
    possibilities = set()
    for length in range(3, 7):
        for word in product(range(3), repeat=length):
            if len(set(word)) != 3 or any(x == y for x, y in zip(word, word[1:] + word[:1])):
                continue
            if any(tuple(word[i] for i in idx) in ((a, b, a, b), (b, a, b, a))
                   for a, b in combinations(range(3), 2) for idx in combinations(range(length), 4)):
                continue
            possibilities.add(length)
            for line in (word, word + word[:1]):
                for orientation in (line, line[::-1]):
                    for pivot, label in enumerate(orientation):
                        others = [x for x in orientation[:pivot] if x != label]
                        # Require two blocks in the prefix, after deleting the pivot label.
                        if sum(x != y for x, y in zip(others, others[1:])) == 1:
                            break
                    else:
                        continue
                    break
                else:
                    require(False, ("equal-share seam", line))
    require(possibilities == {3, 4}, ("equal-share cyclic lengths", possibilities))
    print("Equal-share period: only cyclic lengths 3 and 4, all rotations and both seam types checked")


if __name__ == "__main__":
    majority_floor()
    support_cell_bounds()
    prescribed_ranks()
    envelope_words()
    regular_word_seams()
    print("ALL CHECKS PASSED")
