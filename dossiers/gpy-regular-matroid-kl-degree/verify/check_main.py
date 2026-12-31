"""Independent small KL checks. Use --full for the entire C++20 certificate."""
import argparse
from collections import Counter
from math import comb
from pathlib import Path
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
# total, connected, odd tests, minimum, sum of leading coefficients
EXPECTED = [
    (1, 1, 1, 1, 1),
    (2, 1, 4, 1, 4),
    (5, 3, 56, 1, 202),
    (17, 11, 1552, 1, 54053),
    (81, 61, 69600, 1, 45338598),
    (634, 535, 6326592, 2, 168332472825),
    (9079, 8348, 8348, 2, 579981),
]


def ordinary(columns):
    """The characteristic-polynomial definition on every upper interval."""
    points = frozenset(columns)
    spans = {frozenset(): {0}}
    levels = [[frozenset()]]
    while levels[-1] != [points]:
        layer = []
        for f in levels[-1]:
            for x in points - f:
                span = spans[f] | {x ^ y for y in spans[f]}
                g = points & span
                if g not in spans:
                    spans[g] = span
                    layer.append(g)
        levels.append(layer)
    r = len(levels) - 1
    flats = [f for layer in levels for f in layer]
    rank = {f: k for k, layer in enumerate(levels) for f in layer}
    pol = {points: [1]}
    for f in reversed(flats[:-1]):
        d = r - rank[f]
        mu = {f: 1}
        rhs = [0] * (d + 1)
        for g in flats:
            if not f < g:
                continue
            terms = [(h, m) for h, m in mu.items() if h < g]
            mu[g] = -sum(m for _, m in terms)
            for h, m in terms + [(g, mu[g])]:
                for j, a in enumerate(pol[g]):
                    rhs[rank[g] - rank[h] + j] += m * a
        pol[f] = [rhs[d-j] for j in range((d+1)//2)]
        for j, a in enumerate(pol[f]):
            rhs[j] += a
            rhs[d-j] -= a
        assert not any(rhs)
    return pol[frozenset()]


def attach(b, mask):
    out = list(b)
    v = 1 << max(b).bit_length()
    for i, x in enumerate(b):
        if (mask >> i) & 1:
            out.extend((v, v ^ x))
            v *= 2
    return out


def small():
    assert ordinary([1, 2, 4, 7]) == [1, 2]
    assert ordinary([1, 2, 4, 7, 3]) == [1, 1]
    assert ordinary([1, 2, 4, 3, 5, 6, 7]) == [1, 0]
    assert ordinary([1, 2, 4, 7, 7]) == [1, 2]
    # One representative of each connected binary and ternary type to rank 3.
    for r, group in enumerate([[[1]], [[1, 2, 3]],
                               [[1, 2, 4, 7], [1, 2, 4, 7, 3],
                                [1, 2, 4, 3, 5, 6]]], 1):
        lead = []
        for b in group:
            for mask in range(1 << len(b)):
                if (r + mask.bit_count()) % 2:
                    p = ordinary(attach(b, mask))
                    assert all(c > 0 for c in p)
                    lead.append(p[-1])
        assert (len(lead), min(lead), sum(lead)) == EXPECTED[r-1][2:]
    print("Direct KL recursion passed, including 61 decorated cases.", flush=True)


def is_connected(r, columns):
    """Test every nontrivial partition of the displayed basis, up to swapping."""
    whole = (1 << r) - 1
    return all(any(x & part and x & (whole ^ part) for x in columns[r:])
               for part in range(1, whole, 2))


def certificate():
    with tempfile.TemporaryDirectory() as work:
        enum, check = [Path(work) / (name + ".exe") for name in ("enumerate", "decorate")]
        for exe in (enum, check):
            subprocess.run(["g++", "-std=c++20", "-O3",
                            HERE / (exe.stem + ".cpp"), "-o", exe], check=True)
        for r, expected in enumerate(EXPECTED, 1):
            run = subprocess.run([enum, str(r)], check=True, capture_output=True)
            data = run.stdout
            rows = [list(map(int, row.split())) for row in data.splitlines()]
            assert rows and all(row[0] == r for row in rows)
            assert all(row[1] in (0, 1) for row in rows)
            wanted = Counter()
            layers = Counter()
            for _, conn, *b in rows:
                assert b[:r] == [1 << i for i in range(r)]
                assert len(set(b)) == len(b) and all(0 < x < 1 << r for x in b)
                assert conn == is_connected(r, b)
                layers[len(b)] += 1
                if conn:
                    for k in range(len(b)+1 if r < 7 else 1):
                        if (r + k) % 2:
                            wanted[k] += comb(len(b), k)
            reported = run.stderr.decode().splitlines()
            assert reported[:-1] == [f"{r} {m} {layers[m]}"
                                      for m in range(r, max(layers)+1)]
            assert reported[-1] == f"rank {r} total {len(rows)} connected {sum(a[1] for a in rows)}"
            print("rank", r, "layer sizes starting at the basis:", *layers.values(), flush=True)
            result = subprocess.check_output([check], input=data).decode().splitlines()
            assert result[0] == f"rows {len(rows)}"
            stats = [list(map(int, row.split())) for row in result[1:]]
            assert [row[0] for row in stats] == sorted(wanted)
            assert all(0 < minimum <= total // count for _, count, minimum, total in stats)
            assert {k: c for k, c, _, _ in stats} == wanted
            print("sites, cases, minimum, sum")
            for row in stats:
                print(*row)
            got = (len(rows), sum(row[1] for row in rows), sum(wanted.values()),
                   min(row[2] for row in stats), sum(row[3] for row in stats))
            assert got == expected, (got, expected)
            if r <= 5:
                direct = [ordinary(b) for _, conn, *b in rows if conn]
                assert all(min(p) > 0 for p in direct)
                if r % 2:
                    assert sum(p[-1] for p in direct) == stats[0][-1]
            print("rank", r, got, flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with assertions enabled")
    parser = argparse.ArgumentParser()
    parser.add_argument("--full", action="store_true")
    args = parser.parse_args()
    small()
    if args.full:
        certificate()
