"""Cold audit. Run from any directory with Python 3.10+ and assertions enabled."""

from dataclasses import dataclass
from functools import cache
from itertools import accumulate, combinations, product
from math import inf
from pathlib import Path
import re


@dataclass(frozen=True)
class State:
    shape: int
    ends: tuple
    matrices: tuple

    def matrix(self, left, right):
        return self.matrices[left * (1 + (self.ends[1] >= 3)) + right]


def flags(ends):
    return product(*(range(1 + (label >= 3)) for label in ends))


def read_certificate():
    note = Path(__file__).resolve().parents[1] / "PROOF_NOTE.md"
    lines = re.findall(r"^([123][0-4][0-4] (?:[012a-fx ]+))$", note.read_text(encoding="utf-8"), re.M)
    assert len(lines) == 33
    alphabet = dict(zip("012abcdefx", (0, 1, 2, -1, -2, -3, -4, -5, -6, inf)))
    rows = set()
    for line in lines:
        header, *words = line.split()
        shape, left, right = map(int, header)
        assert len(words) == len(list(flags((left, right))))
        assert all(len(w) == 9 for w in words)
        row = State(shape, (left, right), tuple(tuple(map(alphabet.__getitem__, w)) for w in words))
        reflected = []
        for u, v in flags((right, left)):
            m = row.matrix(v, u)
            reflected.append(tuple(m[j * 3 + i] for i, j in product(range(3), repeat=2)))
        rows.update((row, State(shape, (right, left), tuple(reflected))))
    return tuple(sorted(rows, key=lambda x: (x.shape, x.ends, x.matrices)))


@cache
def partition_cost(points):
    """Unrestricted set partitions. Try every feasible group containing the first point."""
    if not points:
        return 0
    near = tuple(x for x in points[1:] if x - points[0] <= 20)
    return 1 + min(partition_cost(tuple(x for x in points[1:] if x not in group))
                   for size in range(len(near) + 1) for group in combinations(near, size))


@cache
def exact_matrix(points):
    values = []
    for i, j in product(range(3), repeat=2):
        if (i + j > len(points) or i == 2 and points[1] - points[0] != 10
                or j == 2 and points[-1] - points[-2] != 10):
            values.append(inf)
        else:
            values.append(3 * partition_cost(points[i:len(points) - j]))
    return tuple(values)


@cache
def glue(left, right, tight, lone_left, lone_right):
    # Each entry charges 3 for a seam-crossing part, 0 for a crossing deletion.
    crossing_sizes = [(0, 0), (1, 1)]
    if tight:
        crossing_sizes += [(1, 2), (2, 1)]
    result = []
    for i, j in product(range(3), repeat=2):
        costs = [left[3*i + a] + right[3*b + j] + 3 * bool(a)
                 for a, b in crossing_sizes]
        if tight and i == 2 and lone_left:
            costs.append(left[3] + right[3 + j])
        if tight and j == 2 and lone_right:
            costs.append(left[3*i + 1] + right[1])
        result.append(min(costs))
    return tuple(result)


def check_junctions():
    checked = 0
    for n in range(2, 7):
        # 10 ticks = minimum separation, 20 = diameter. Also allow disconnected pieces.
        for gaps in product((10, 11, 19, 20, 21), repeat=n - 1):
            points = tuple(accumulate((0, *gaps)))
            for cut, gap in enumerate(gaps, 1):
                if gap > 20:
                    continue
                left, right = points[:cut], points[cut:]
                m = glue(exact_matrix(left), exact_matrix(right), gap == 10,
                         len(left) == 1, len(right) == 1)
                assert m == exact_matrix(points), (points, cut, m)
                checked += 1
    return checked


# New sites contribute no online charge in the matrix product. The witness
# checks below subtract the actual number of newly opened clusters afterwards.
SITE = exact_matrix((0,))
EMPTY = State(0, (0, 0), ())
WEAKEN = ((0,), (0, 1), (0, 1, 2), (0, 1, 3), (0, 4))


@cache
def merged_profile(left, right, lone_left, lone_right, gaps, mids):
    pieces = []
    if left:
        pieces.append((left, lone_left, False))
    if mids[0]:
        pieces.append((SITE, True, True))
    pieces.append((SITE, True, gaps[0] == 1 or mids[0]))
    if mids[1]:
        pieces.append((SITE, True, True))
    if right:
        pieces.append((right, lone_right, gaps[1] == 1 or mids[1]))
    profile, singleton, _ = pieces[0]
    for matrix, single, tight in pieces[1:]:
        profile = glue(profile, matrix, tight, singleton, single)
        singleton = False
    return profile


def dominates(values, target, opened=0):
    return all(x - 2*opened >= y for x, y in zip(values, target, strict=True))


def external_witness(components, gaps, candidates):
    left, right = components
    inner = (left.ends[1], right.ends[0])
    outer = (left.ends[0], right.ends[1])
    capacities = (0, 1, 2, 2, 1)
    # Bits 0,1 are new gaps. Bits 2,3 are former inner pending reservations.
    available = sum((1 << s) for s in range(2) if gaps[s] == 2)
    available += sum((4 << s) for s in range(2) if inner[s] >= 3)
    subsets = [x for x in range(16) if x & available == x]
    for attach in (0, 1, 2):
        room = [capacities[t] for t in inner] + [2]
        if attach < 2:
            if not room[attach] or room[attach] == 1 and gaps[attach] != 1:
                continue
            room[2] = int(room[attach] == 2 and gaps[attach] == 1)
            room[attach] = 0
        destinations = []
        for s in range(2):
            if gaps[s] != 2 or attach == s:
                destinations.append((None,))
            else:
                destinations.append(tuple(c for c in (s, 2) if room[c]) or (None,))
        for dest in product(*destinations):
            lists = [0, 0, 0]
            paid = 0
            for s in range(2):
                if inner[s] >= 3:
                    lists[2 if attach == s else s] |= 4 << s
                if gaps[s] == 2 and attach != s:
                    if dest[s] is None:
                        paid |= 1 << s
                    else:
                        lists[dest[s]] |= 1 << s
            assert all(bits.bit_count() <= 2 for bits in lists)
            labels, required = list(outer), [0, 0]
            for s, component in enumerate(components):
                if component.shape == 3:
                    continue
                slot = 2 if not component.shape or component.shape == 1 and attach == s else s
                labels[s] = room[slot]
                if room[slot] and lists[slot]:
                    assert lists[slot].bit_count() == 1
                    labels[s] = {1: 4, 2: 3}[room[slot]]
                    required[s] = lists[slot]
            shape = 3
            if gaps == (0, 0):
                shape = 1
            elif attach < 2 and components[attach].shape == 1 and gaps[attach] == 1 and gaps[1-attach] == 0:
                shape = 2
            possible = list(candidates(shape, tuple(labels)))
            # Eliminate a proposed target on its first violating completion.
            # One target must survive ALL masks and ALL its applicable flags.
            for mask in subsets:
                new_count = (attach == 2) + (mask & paid).bit_count()
                for bits, capacity in zip(lists, room):
                    new_count += max(0, (bits & mask).bit_count() - capacity)
                mids = (bool(mask & 1), bool(mask & 2))
                for u, v in flags(labels):
                    if (u and required[0] & mask != required[0]
                            or v and required[1] & mask != required[1]):
                        continue
                    lm = left.matrix(u if left.shape == 3 else 0, bool(mask & 4)) if left.shape else ()
                    rm = right.matrix(bool(mask & 8), v if right.shape == 3 else 0) if right.shape else ()
                    m = merged_profile(lm, rm, left.shape == 1, right.shape == 1, gaps, mids)
                    possible = [t for t in possible if (u and t.ends[0] < 3 or v and t.ends[1] < 3
                                or dominates(m, t.matrix(u, v), new_count))]
                if not possible:
                    break
            if possible:
                return True
    return False


def check_closure():
    rows = read_certificate()
    assert len(rows) == 55
    assert State(1, (2, 2), (tuple(x - 2 for x in SITE),)) in rows

    @cache
    def candidates(shape, ends):
        return tuple(t for t in rows if t.shape == shape and
                     all(b in WEAKEN[a] for a, b in zip(ends, t.ends)))

    fills = 0
    for row in rows:
        assert row.matrix(0, 0)[0] >= 0
        for s, label in enumerate(row.ends):
            if label < 3:
                continue
            ends = list(row.ends)
            ends[s] = int(label == 3)
            assert any(all(dominates(row.matrix(1 if s == 0 else u, 1 if s == 1 else v),
                                     t.matrix(u, v)) for u, v in flags(t.ends))
                       for t in candidates(row.shape, tuple(ends))), (row, s)
            fills += 1
    sides = [(EMPTY, 0), *product(rows, (1, 2))]
    insertions = 0
    for (a, g), (b, h) in product(sides, repeat=2):
        if g == h == 1:
            continue
        assert external_witness((a, b), (g, h), candidates), (a, b, g, h)
        insertions += 1
    assert (fills, insertions) == (46, 9296)
    return len(rows), fills, insertions


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    j = check_junctions()
    states, fills, insertions = check_closure()
    print(f"{j} exact nine-entry junction comparisons, {states} states, "
          f"{fills} pending fills and {insertions} external inputs passed.")
