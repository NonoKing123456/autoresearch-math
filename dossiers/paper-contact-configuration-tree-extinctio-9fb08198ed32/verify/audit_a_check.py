"""Independent finite checks for the stopped tree trial and contact process."""

from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import prod


def check_stopped_trial():
    # M=2. Conditional on the root degree d, the first useful root arrow
    # competes with the first recovery at total rate 1+rate*d.
    cases = 0
    for law in ({2: Q(1)}, {0: Q(2, 3), 5: Q(1, 3)}, {1: Q(3, 4), 9: Q(1, 4)}):
        mean = sum(d * prob for d, prob in law.items())
        for rate, extra, x in product((0, 1, 3), (1, 2), (Q(1, 4), Q(3, 4), Q(15, 16))):
            # x=exp(-s). Integral rates make all probabilities rational.
            alpha = 1 - x**extra
            expected_seeds = expected_visits = Q(0)
            for d, prob in law.items():
                total_rate = 1 + rate * d
                first_arrow = Q(rate * d, total_rate)
                # Recovery first and U>=s means no event until s and
                # then a recovery. With an arrow first, one child is visited.
                late_recovery_first = x**total_rate / total_rate
                eligible_on_failure = d * late_recovery_first
                eligible_on_success = (d - 1) * (x - late_recovery_first)
                eligible_at_child = first_arrow * mean * x
                expected_seeds += prob * alpha * (
                    eligible_on_failure + eligible_on_success + eligible_at_child
                )
                expected_visits += prob * (1 + first_arrow)
            lower = alpha * ((mean * x - 1) * expected_visits + 1)
            assert lower <= expected_seeds <= mean * expected_visits
            cases += 1
    return cases


def generator(n, edges, rate):
    """Off-diagonal transition rates indexed by the infection bit mask."""
    rows = []
    for infected in range(1 << n):
        row = Counter()
        for v in range(n):
            bit = 1 << v
            if infected & bit:
                row[infected ^ bit] += 1
        if rate:
            for v, w in edges:
                left, right = 1 << v, 1 << w
                if bool(infected & left) != bool(infected & right):
                    row[infected | left | right] += rate
        rows.append(row)
    return rows


def solve(matrix):
    """Exact elimination on an augmented matrix with unique solution."""
    n = len(matrix)
    for col in range(n):
        pivot = next(i for i in range(col, n) if matrix[i][col])
        matrix[col], matrix[pivot] = matrix[pivot], matrix[col]
        scale = matrix[col][col]
        matrix[col] = [v / scale for v in matrix[col]]
        for i in range(n):
            scale = matrix[i][col]
            if i != col and scale:
                matrix[i] = [v - scale * p for v, p in zip(matrix[i], matrix[col])]
    return [row[-1] for row in matrix]


def hit_probabilities(rows, target):
    # Dirichlet boundary values: zero at extinction, one on masks
    # containing the target. Solve the harmonic equations for all others.
    flag = 1 << target
    transient = [i for i in range(1, len(rows)) if not i & flag]
    index = {mask: i for i, mask in enumerate(transient)}
    matrix = []
    for mask in transient:
        row = [Q(0)] * (1 + len(transient))
        row[index[mask]] = Q(sum(rows[mask].values()))
        for after, rate in rows[mask].items():
            if after & flag:
                row[-1] += rate
            elif after:
                row[index[after]] -= rate
        matrix.append(row)
    fixed = {i: Q(bool(i & flag)) for i in range(len(rows))}
    fixed.update(zip(transient, solve(matrix)))
    assert all(0 <= p <= 1 for p in fixed.values())
    return fixed


def check_process():
    # The last graph has an isolated vertex, a loop and parallel edges.
    graphs = [
        (1, [(0, 0)]),
        (3, [(0, 1), (0, 2)]),
        (5, [(0, 1), (0, 2), (1, 3), (1, 4)]),
        (5, [(0, 1), (1, 2), (2, 3), (3, 4)]),
        (5, [(0, 1), (0, 1), (1, 1), (1, 2), (2, 3), (3, 0)]),
    ]
    restarts = dual_pairs = asymmetric = branch_masks = 0
    for n, edges in graphs:
        for rate in (Q(0), Q(1, 5), Q(5, 2)):
            rows = generator(n, edges, rate)
            hit = [hit_probabilities(rows, v) for v in range(n)]
            for a, b, c in product(range(n), repeat=3):
                assert hit[c][1 << a] >= hit[b][1 << a] * hit[c][1 << b]
                restarts += 1
            for a, b in edges:
                asymmetric += int(hit[a][1 << b] != hit[b][1 << a])
                assert hit[b][1 << a] >= rate / (1 + rate)
            # Q*D = D*Q^T for the intersection duality matrix D.
            # Exponentiation then gives duality for every continuous time.
            for a, b in product(range(len(rows)), repeat=2):
                base = bool(a & b)
                left = sum(v * (bool(s & b) - base) for s, v in rows[a].items())
                right = sum(v * (bool(a & s) - base) for s, v in rows[b].items())
                assert left == right
                dual_pairs += 1
            if n == 5 and (1, 4) in edges:
                # Delete a whole competing branch at the target. All masks
                # inside the retained branch must give the same first-hit law.
                trimmed = [(a, b) for a, b in edges if (a, b) != (0, 2)]
                restricted = hit_probabilities(generator(n, trimmed, rate), 0)
                for mask in range(1 << n):
                    if not mask & (1 << 2):
                        assert restricted[mask] == hit[0][mask]
                        branch_masks += 1
    assert asymmetric and branch_masks
    return restarts, dual_pairs, asymmetric, branch_masks


def check_parity():
    cases = 0
    laws = ({0: Q(3, 5), 4: Q(2, 5)}, {1: Q(1, 4), 3: Q(3, 4)},
            {0: Q(1, 10), 1: Q(3, 5), 5: Q(3, 10)})
    for law, n in product(laws, range(1, 8)):
        parity_mean = sum((-1)**d * prob for d, prob in law.items())
        even_mass = sum(
            prod(law[d] for d in sample)
            for sample in product(law, repeat=n) if sum(sample) % 2 == 0
        )
        assert even_mass == (1 + parity_mean**n) / 2
        if parity_mean == -1:
            assert bool(even_mass) == (n % 2 == 0)
        cases += 1
    return cases


if __name__ == "__main__":
    print("Stopped-trial inequalities:", check_stopped_trial())
    restarts, dual_pairs, asymmetric, branch_masks = check_process()
    print("Restart inequalities:", restarts)
    print("Generator duality identities:", dual_pairs)
    print("Asymmetric edge hitting probabilities:", asymmetric)
    print("First-hit branch restrictions:", branch_masks)
    print("Parity normalizations:", check_parity())
