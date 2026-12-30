"""Exhaustive finite checks of the conditional sampling and cost certificates."""

from collections import Counter
from functools import cache
from itertools import combinations, product
from math import ceil, comb, factorial, isqrt, log


@cache
def exact_frobenius(m, generators):
    # A shortest representative of a reachable residue has no repeated
    # residue among its partial sums. Each generator here is at most 3m.
    limit = (m - 1) * 3 * m + m
    reachable = [True] + [False] * limit
    for a in (m,) + generators:
        for n in range(a, limit + 1):
            reachable[n] |= reachable[n - a]
    if not all(reachable[-m:]):
        return None
    return max((n for n, ok in enumerate(reachable) if not ok), default=-1)


def block_integer(m, block, residue):
    # In (j*m, (j+1)*m], zero corresponds to the RIGHT endpoint.
    return block * m + (residue or m)


@cache
def shell(costs, lower, upper):
    return tuple(
        v for v in product(*(range(upper // c + 1) for c in costs))
        if lower <= sum(k * c for k, c in zip(v, costs)) <= upper
    )


def certificate(m, blocks, residues):
    reserved = blocks.index(2) if 2 in blocks else None
    ordinary = [i for i in range(len(blocks)) if i != reserved]
    costs = tuple(blocks[i] + 1 for i in ordinary)
    generators = tuple(block_integer(m, j, z) for j, z in zip(blocks, residues))
    # Return each covered class with its cheapest actual witness in the shell.
    witnesses = {}
    for vector in shell(costs, 4, 8):
        size = sum(k * generators[i] for k, i in zip(vector, ordinary))
        z = sum(k * residues[i] for k, i in zip(vector, ordinary)) % m
        assert size % m == z and size <= 8 * m
        witnesses[z] = min(size, witnesses.get(z, size))
    started_partial = len(witnesses) < m
    budget = 8 * m
    if reserved is not None:
        a = generators[reserved]
        for z, size in tuple(witnesses.items()):
            target = (z + residues[reserved]) % m
            witnesses[target] = min(size + a, witnesses.get(target, size + a))
        budget += m * (blocks[reserved] + 1)
    for z, size in witnesses.items():
        assert size % m == z and size <= budget
    if len(witnesses) == m:
        f = exact_frobenius(m, tuple(sorted(generators)))
        assert f is not None and f <= max(witnesses.values()) - m
        return started_partial
    return False


def check_conditional_law():
    rows = iid_outcomes = legal_outcomes = completed = 0
    cross_block_repeats = infinite_gap_sets = 0
    for m in (1, 2, 4, 6, 8, 9):
        count_range = range(min(2, m) + 1)
        for first_count, second_count in product(count_range, repeat=2):
            blocks = (1,) * first_count + (2,) * second_count
            selected_sets = Counter()
            outcomes = m ** len(blocks)
            for residues in product(range(m), repeat=len(blocks)):
                first, second = residues[:first_count], residues[first_count:]
                if len(set(first)) < first_count or len(set(second)) < second_count:
                    continue
                selected_sets[tuple(sorted(first)), tuple(sorted(second))] += 1
                cross_block_repeats += bool(set(first) & set(second))
                completed += certificate(m, blocks, residues)
                infinite_gap_sets += exact_frobenius(
                    m, tuple(sorted(block_integer(m, j, z) for j, z in zip(blocks, residues)))
                ) is None

            # In actual Bernoulli sampling every subset pair of these counts
            # has equal probability. Every ordering is unique in the iid law.
            orderings = factorial(first_count) * factorial(second_count)
            for pair in product(combinations(range(m), first_count),
                                combinations(range(m), second_count)):
                assert selected_sets[pair] == orderings
            legal = selected_sets.total()
            repeat_pairs = comb(first_count, 2) + comb(second_count, 2)
            assert m * (outcomes - legal) <= outcomes * repeat_pairs
            rows += 1
            iid_outcomes += outcomes
            legal_outcomes += legal
    assert completed and cross_block_repeats and infinite_gap_sets
    print(f"{rows} count rows, {iid_outcomes} iid tuples, {legal_outcomes} legal tuples, "
          f"{completed} partial covers completed by a reserve")


def check_short_intervals():
    # A row of n independent Binomial(1,1/2) variables, each multiplied
    # by its lattice span. Include centers halfway between attainable costs.
    tested = 0
    for n in (256, 512, 1024, 2048):
        prefix = [0]
        coefficient = 1
        for k in range(n + 1):
            prefix.append(prefix[-1] + coefficient)
            coefficient = coefficient * (n - k) // (k + 1)
        for span in (1, 3, 7):
            radius = ceil(span * log(n))
            for offset in range(-isqrt(n), isqrt(n) + 1):
                twice_center = n * span + (2 * offset + 1) * span
                lower = -(-(twice_center - 2 * radius) // (2 * span))
                upper = (twice_center + 2 * radius) // (2 * span)
                mass_numerator = prefix[min(n, upper) + 1] - prefix[max(0, lower)]
                assert n * mass_numerator >= 2**n, (n, span, offset)
                tested += 1
    print(f"{tested} exact binomial short-interval probabilities at off-lattice centers")


if __name__ == "__main__":
    check_conditional_law()
    check_short_intervals()
