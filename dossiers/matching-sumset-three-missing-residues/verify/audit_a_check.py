"""Cold audit. Run with python verify/audit_a_check.py (without -O)."""

from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
import re


def can_erase_three(n, selected):
    # Each sum already uses each row at most once. Its row mask includes
    # both ends of off-diagonal pairs, and a single bit for each diagonal.
    rows = [0] * n
    for a, b in combinations_with_replacement(selected, 2):
        rows[(a + b) % n] |= (1 << a) | (1 << b)
    for i, first in enumerate(rows):
        compatible = [mask for mask in rows[i + 1:] if not mask & first]
        if any(not (a & b) for a, b in combinations(compatible, 2)):
            return True
    return False


def exact_maximum(n):
    # No proof bound or preferred missing sums enter the search.
    for size in range(n, 0, -1):
        for selected in combinations(range(n), size):
            if can_erase_three(n, selected):
                return size
    raise AssertionError(n)


def check_faces():
    for n in range(11, 32, 2):
        # A translation of the right side adds a constant to all colors.
        for b, c in combinations(range(1, n), 2):
            sums = (0, b, c)
            corners = Counter()
            edges = Counter()
            for start in range(n):
                vertex = start
                face = []
                for step, total in enumerate(sums * 2):
                    face.append((step % 2, vertex))
                    vertex = (total - vertex) % n
                assert vertex == start and len(set(face)) == 6
                for i, center in enumerate(face):
                    prev, nxt = face[i - 1], face[(i + 1) % 6]
                    corners[center, frozenset((prev, nxt))] += 1
                    edges[frozenset((center, nxt))] += 1
            assert len(corners) == 6 * n and set(corners.values()) == {1}
            assert len(edges) == 3 * n and set(edges.values()) == {2}


def check_scores():
    g = ((1, 0, 5, 0), (1, 0, 5, 0), (1, 0, 8, 0), (1, 0, 2, 0))

    def score(label, other, outside):
        if label == 2:
            return -g[outside][other]
        if label == 3:
            return g[other][outside]
        return 0

    maxima = {}
    for labels in product(range(4), repeat=6):
        total = 0
        for i, label in enumerate(labels):
            left, right = labels[i - 1], labels[(i + 1) % 6]
            occupied_neighbors = int(left != 0) + int(right != 0)
            if label and occupied_neighbors != int(label == 2):
                break
            if label == 0:
                # Relax all dependencies between distinct vacancies.
                total += max(score(left, right, a) + score(right, left, b)
                             for a, b in ((0, 0), (1, 1), (2, 3), (3, 2)))
        else:
            r = 6 - labels.count(0)
            maxima[r] = max(total, maxima.get(r, total))
            assert total <= 108 - 32 * r, (labels, total)
    return maxima


def decode(word, n, start=0):
    selected = set()
    for i, digit in enumerate(map(int, word), start):
        if digit & 1:
            selected.add(i % n)
        if digit & 2:
            selected.add(-i % n)
    return selected


def row_counts(selected, n, indices):
    return ''.join(str(sum((s - a) % n in selected for s in (0, 1, 5)))
                   if a % n in selected else '-' for a in indices)


def check_tables():
    note = (Path(__file__).resolve().parents[1] / 'PROOF_NOTE.md').read_text('utf-8')
    tables = re.findall(r'~~~text\n(.*?)\n~~~', note, re.S)
    assert len(tables) == 3
    states = dict(re.findall(r'([UVW])=([0-3]{5})', note))
    prefixes, blocks = {}, {}

    def rows(table):
        return [line.split() for line in table.splitlines()[1:]]

    for name, word, size, initial, wx, wy, end in rows(tables[0]):
        assert word[0] in '03' and word.endswith(states[end])
        selected = decode(word, 101)
        assert len(selected) == int(size)
        assert row_counts(selected, 101, range(5)) == initial
        assert row_counts(selected, 101, range(5, len(word))) == wx
        assert row_counts(selected, 101, (-i for i in range(len(word)-5))) == wy
        assert set(initial + wx + wy) <= set('-01')
        prefixes[name] = word

    # Embed each transition well away from both ends of a larger group.
    start, n = 20, 101
    for source, name, block, weight, wx, wy, dest in rows(tables[1]):
        word = states[source] + block
        selected = decode(word, n, start)
        starts = range(start, start + len(block))
        assert row_counts(selected, n, (i + 5 for i in starts)) == wx
        assert row_counts(selected, n, (-i for i in starts)) == wy
        assert set(wx + wy) <= set('-01')
        assert len(decode(block, n, start + 5)) == int(weight)
        assert word.endswith(states.get(dest, dest))
        blocks[name] = block

    final_states = set()
    for name, expected in rows(tables[2]):
        state = states.get(name, name)
        m = n // 2
        selected = decode(state, n, m - 4)
        assert row_counts(selected, n, (-i for i in range(m-4, m+1))) == expected
        assert set(expected) <= set('-01')
        final_states.add(state)

    bases = re.findall(r'^\| (\d+) \| (.*?) \| (.*?) \| (\d+) \|$', note, re.M)
    assert len(bases) == 16
    mods = set()
    for base, prefix, tail, size in bases + [('13', 'J', 'empty', '7')]:
        base = int(base)
        name, = re.findall('[PBCJ]', prefix)
        parts = [token.replace('_', '') for token in re.findall(r'[A-Z](?:_\d+)?', tail)]
        if name != 'J':
            mods.add(base % 32)
            assert 11 <= base <= 42 or base == 45
        assert int(size) == 9 * base // 16
        for k in ((0,) if name == 'J' else (0, 1, 2, 37, 127)):
            cycle = 'DE' if name == 'P' else 'ED'
            word = prefixes[name] + ''.join(blocks[t] for t in cycle) * k
            word += ''.join(blocks[t] for t in parts)
            modulus = base + 32 * k
            assert len(word) * 2 - 1 == modulus and word[-5:] in final_states
            selected = decode(word, modulus)
            assert len(selected) == 9 * modulus // 16
            assert set(row_counts(selected, modulus, selected)) <= {'0', '1'}
    assert mods == set(range(1, 32, 2))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    check_faces()
    print('Face incidences verified for normalized triples, odd n = 11..31.')
    print('Maximal face scores by occupancy:', sorted(check_scores().items()))
    check_tables()
    print('All manuscript tables, base words, and cycle insertion checks passed.')
    maxima = {n: exact_maximum(n) for n in (11, 13, 15, 17)}
    assert all(value == 9 * n // 16 for n, value in maxima.items())
    print('Exact maxima from unordered sum representations:', maxima)
