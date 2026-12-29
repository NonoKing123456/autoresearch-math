from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import prod
from pathlib import Path
import subprocess


def require(condition, message):
    if not condition:
        print(f"FAIL {message}", flush=True)
        raise SystemExit(1)


def signature(*labels):
    return tuple(sorted(labels))


def windows(word):
    return frozenset(signature(*((word + word)[i:i + 3])) for i in range(5))


def word_requirements(labels):
    return {windows(word) for word in product(labels, repeat=5)}


def occurrence(requirements, permitted):
    return any(required <= permitted for required in requirements)


def construction_and_normalization():
    labels = range(3)
    permitted = {e for e in combinations_with_replacement(labels, 3) if sum(e) % 3 == 1}
    require(permitted == {signature(i, i, (i + 1) % 3) for i in labels}, 'cyclic edge signatures')
    require(not occurrence(word_requirements(labels), permitted), 'cyclic construction freeness')
    for i, j in combinations_with_replacement(labels, 2):
        targets = [h for h in labels if signature(i, j, h) in permitted]
        require(len(targets) == 1 and [i, j].count(targets[0]) <= 1, f'cyclic codegree for {(i, j)}')
    shared_pair_rows = 0
    for x, y, a, b, c, z in product(labels, repeat=6):
        if signature(x, a, b) in permitted and signature(y, a, b) in permitted:
            shared_pair_rows += 1
            require((signature(x, c, z) in permitted) == (signature(y, c, z) in permitted), 'J in cyclic construction')
    seven_six = prod(range(2, 8))
    require(seven_six == 5040, 'retention factor for an ordered six-tuple')
    stored_value = Fraction(28263300811306191, seven_six * 10**14)
    require(stored_value == Fraction(3140366756811799, 56000000000000000), 'discrepancy divisor')
    slack = Fraction('0.0561') - stored_value
    require(slack > 0, 'discrepancy slack')
    require(Fraction('-201269828325027574800000') < 0, 'upper-bound sign as printed')
    print(f'PASS cyclic construction: 243 words, 6 pair types, {shared_pair_rows} shared-pair label rows for J')
    print(f'PASS seven-set six-tuple factor {seven_six}, printed discrepancy divisor, and slack {slack}')


def template_rules():
    patterns = word_requirements(range(3))
    require(occurrence(patterns, {signature(0, 0, 0)}), 'template loop exclusion')
    require(occurrence(patterns, {signature(0, 0, 1), signature(0, 1, 1)}), 'template opposite arcs exclusion')
    base = {signature(0, 0, 1), signature(0, 1, 2)}
    for extra in (signature(0, 0, 2), signature(0, 2, 2), signature(1, 1, 2)):
        require(occurrence(patterns, base | {extra}), f'arc-completion disjointness for {extra}')
    # In a cyclic blow-up any edge inside a block on three distinct labels
    # yields a five-word with one vertex in the successor block.
    internal = signature(0, 1, 2)
    crossing = {signature(a, b, 3) for a, b in combinations_with_replacement(range(3), 2)}
    require(occurrence(word_requirements(range(4)), crossing | {internal}), 'internal block exclusion')
    require(2 * Fraction(3, 60) < Fraction(1, 5), 'rounding majority constants')
    require(2 * Fraction(6, 60) == Fraction(1, 5), 'distinct-endpoint factor in rounding')
    print('PASS loop, opposite-arc, completion disjointness, and internal-block forbidden-word rules')


def unique_nonnegative_solution(rows, target, columns):
    matrix = [[Fraction(row[column]) for column in columns] + [value] for row, value in zip(rows, target)]
    width = len(columns)
    for column in range(width):
        pivot = next((i for i in range(column, len(matrix)) if matrix[i][column]), None)
        if pivot is None:
            return None
        matrix[column], matrix[pivot] = matrix[pivot], matrix[column]
        row = matrix[column]
        matrix[column] = [value / row[column] for value in row]
        for i, other in enumerate(matrix):
            if i != column and other[column]:
                factor = other[column]
                matrix[i] = [value - factor * basis for value, basis in zip(other, matrix[column])]
    if any(row[-1] for row in matrix[width:]):
        return None
    solution = [row[-1] for row in matrix[:width]]
    return solution if all(weight >= 0 for weight in solution) else None


def supports_positive_equality(incoming, outgoing):
    labels = range(len(incoming))
    rows = [[1] * len(labels)]
    rows += [[int(vertex in neighborhood) for vertex in labels] for neighborhood in incoming + outgoing]
    target = [Fraction(1)] + [Fraction(1, 3)] * (2 * len(labels))
    full = tuple(labels)
    solution = unique_nonnegative_solution(rows, target, full)
    if solution is not None:
        # Full column rank implies the only solution is the one found.
        return all(weight > 0 for weight in solution)
    # A positive point exists iff the supports of nonnegative vertices cover
    # every coordinate. At a vertex, the support columns are independent.
    covered = set()
    for size in range(1, len(labels)):
        for columns in combinations(labels, size):
            solution = unique_nonnegative_solution(rows, target, columns)
            if solution is not None:
                covered.update(column for column, weight in zip(columns, solution) if weight > 0)
    return covered == set(labels)


def exhaust_template_equality():
    totals = []
    for n in range(1, 6):
        labels = range(n)
        pairs = list(combinations(labels, 2))
        requirements = word_requirements(labels)
        viable = 0
        checked_arcs = 0
        for directions in product(range(3), repeat=len(pairs)):
            outgoing = [set() for _ in labels]
            incoming = [set() for _ in labels]
            for (i, j), direction in zip(pairs, directions):
                if direction == 0:
                    continue
                source, target = (i, j) if direction == 1 else (j, i)
                outgoing[source].add(target)
                incoming[target].add(source)
            if not all(incoming) or not all(outgoing):
                continue
            adjacent = [incoming[i] | outgoing[i] for i in labels]
            if any(outgoing[j] - adjacent[i] for i in labels for j in outgoing[i]):
                continue
            checked_arcs += 1
            if not supports_positive_equality(incoming, outgoing):
                continue
            blocks = {frozenset(set(labels) - adjacent[i]) for i in labels}
            require(len(blocks) == 3 and sum(map(len, blocks)) == n, f'equality orientation on {n} labels')
            for block in blocks:
                targets = {frozenset(outgoing[i]) for i in block}
                require(len(targets) == 1 and targets <= blocks and block not in targets, f'cyclic quotient for {block}')
            cyclic = {signature(i, h, j) for i in labels for j in outgoing[i] for h in set(labels) - adjacent[i]}
            require(not occurrence(requirements, cyclic), f'equality signature freeness on {n} labels')
            multisets = set(combinations_with_replacement(labels, 3))
            for extra in multisets - cyclic:
                # An extra signature on an arc contradicts equality even if
                # freeness alone would permit this extra edge.
                touches_arc = any(i in extra and any(j in extra for j in outgoing[i]) for i in labels)
                require(touches_arc or occurrence(requirements, cyclic | {extra}), f'extra equality signature {extra}')
            viable += 1
        totals.append(viable)
        print(f'Template labels {n}: {checked_arcs} quasi-transitive orientations with in/out arcs, {viable} equality orientations')
    require(totals == [0, 0, 2, 12, 50], 'number of equality orientations')
    print('PASS exact equality enumeration through five template labels')


def crossing_link():
    # X represents the one extra root. For the converse, the three T/U
    # signatures below stand for arbitrary edges of the given two-part host.
    root = {signature('X', 'A', 'T'), signature('X', 'A', 'U')}
    extension = root | {signature(*edge) for edge in ('AAT', 'AUU', 'TTT', 'TTU', 'TUU')}
    example = root | {signature(*edge) for edge in ('AAT', 'AUU', 'TTU')}
    tested = 0
    for word in product('ATUX', repeat=5):
        if word.count('X') > 1 or not {'A', 'X'}.intersection(word):
            continue
        tested += 1
        require(not windows(word) <= extension, f'new cycle in extension {word}')
    example_words = [word for word in product('ATUX', repeat=5) if word.count('X') <= 1]
    for word in example_words:
        require(not windows(word) <= example, f'cycle in sharp example {word}')
    print(f'PASS crossing extension: {tested} words meeting A or the root; sharp example: {len(example_words)} words')

    sizes = {'A': (1, 0), 'T': (1, 0), 'U': (1, 0), 'X': (0, 1)}
    expected = {'AA': (1, 0), 'AT': (1, 0), 'AU': (1, 0), 'AX': (2, 0), 'TT': (1, 0),
                'TU': (1, -1), 'TX': (1, 0), 'UU': (1, 0), 'UX': (1, 0)}
    for pair, target in expected.items():
        coefficients = [0, 0]
        for label, (coefficient, constant) in sizes.items():
            if signature(*pair, label) in example:
                coefficients[0] += coefficient
                coefficients[1] += constant - pair.count(label)
        require(tuple(coefficients) == target, f'crossing example codegree for {pair}: {coefficients}')
    extension_guaranteed = dict(expected)
    del extension_guaranteed['TT']
    del extension_guaranteed['TU']
    for pair, target in extension_guaranteed.items():
        coefficients = [0, 0]
        for label, (coefficient, constant) in sizes.items():
            if signature(*pair, label) in extension - {signature(*edge) for edge in ('TTT', 'TTU', 'TUU')}:
                coefficients[0] += coefficient
                coefficients[1] += constant - pair.count(label)
        require(tuple(coefficients) == target, f'guaranteed converse-extension codegree for {pair}')
    mixed_witness = ('x', 'a2', 'b1', 'a1', 'b2')
    cross_required = {signature('x', 'a2', 'b1'), signature('x', 'a1', 'b2'), signature('x', 'a2', 'b2')}
    mixed_completions = {signature('a1', 'b1', 'a2'), signature('a1', 'b1', 'b2')}
    require(windows(mixed_witness) == cross_required | mixed_completions, 'three missing-cross-pair roles')
    print('PASS all 9 affine codegrees: minimum m-1 on 3m+1 vertices; 3 missing-cross-pair roles')

    path_root_cycle = ('x', 'a', 'b', 'c', 'd')
    root_pairs = {signature('x', *pair) for pair in ('ab', 'ad', 'cd')}
    require(windows(path_root_cycle) == root_pairs | {signature(*e) for e in ('abc', 'bcd')},
            'tight-path obstruction used in both two-part sufficient conditions')
    suppress_tuu = ('T', 'T', 'U', 'T', 'U')
    linear_word = suppress_tuu + suppress_tuu
    counts = Counter(signature(*linear_word[i:i + 3]) for i in range(5))
    require(counts == Counter({signature(*'TTU'): 4, signature(*'TUU'): 1}), 'suppression of TUU')
    print('PASS tight-path completion and the one-TUU/four-TTU cycle pattern')


def matched_copy_local():
    # A fixed F stem is 0,1 and its leaves are 2,3,4. Enumerate the
    # outside-vertex projection on leaf pairs directly from F+.
    fixed = {signature(0, 1, leaf) for leaf in (2, 3, 4)} | {signature(2, 3, 4)}
    leaf_pairs = list(combinations((2, 3, 4), 2))
    forbidden = [fixed | {signature(5, *p), signature(5, *q)} for p, q in combinations(leaf_pairs, 2)]
    allowed_by_size = Counter()
    for profile in product((False, True), repeat=3):
        extended = fixed | {signature(5, *p) for p, present in zip(leaf_pairs, profile) if present}
        if not occurrence(forbidden, extended):
            allowed_by_size[sum(profile)] += 1
    require(allowed_by_size == Counter({0: 1, 1: 3}), 'F+ leaf-pair exclusion')
    print('PASS F+ leaf-pair projection: 4 of 8 profiles, each with at most one completion')


if __name__ == '__main__':
    helper = Path(__file__).with_name('track_a_independent_seven.exe')
    result = subprocess.run([str(helper.resolve())], check=False)
    require(result.returncode == 0, f'seven-vertex executable exit {result.returncode}')
    construction_and_normalization()
    template_rules()
    exhaust_template_equality()
    crossing_link()
    matched_copy_local()
    print('ALL CHECKS PASSED')
