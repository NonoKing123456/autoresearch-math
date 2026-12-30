"""Recreate the labeled leaves twice and check the Appendix C certificates.

Use --stdin to audit one EXPORT_LEAVES stream without running the generators.
"""
from functools import cache
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from check_note import NOTE, require, small_graph, table_rows
from obstructions import verify_representatives
from collections import Counter


HERE = Path(__file__).resolve().parent


def bits(s):
    while s:
        yield (s & -s).bit_length() - 1
        s &= s - 1


def classify(u, adj):
    n = len(adj)
    full = (1 << n) - 1
    high = full ^ u
    degree = [row.bit_count() for row in adj]
    if u & ~full or u.bit_count() < 10 or not u & 1:
        raise ValueError("invalid cubic set")
    for i, row in enumerate(adj):
        if row & ((1 << i) | ~full) or (u >> i & 1 and degree[i] != 3):
            raise ValueError("loop, invalid incidence or unsaturated cubic vertex")
        for j in bits(row):
            if not (adj[j] >> i & 1) or row & adj[j]:
                raise ValueError("asymmetry or triangle")

    # A size-three induced matching corresponds to a triangle in the
    # compatibility graph of marked edges. Test by inserting edges in order.
    edges = [(i, j) for i in bits(u) for j in bits(adj[i])
             if j > i or high >> j & 1]
    compatible = []
    for k, (i, j) in enumerate(edges):
        avoid = adj[i] | adj[j]
        prior = 0
        for l in range(k):
            v, w = edges[l]
            if not (avoid & ((1 << v) | (1 << w))):
                if prior & compatible[l]:
                    raise ValueError("three compatible marked edges")
                prior |= 1 << l
        compatible.append(prior)

    budget = u.bit_count() - 10 - sum(max(0, d - 4) for d in degree)
    if budget < 0:
        raise ValueError("negative budget")
    need = [max(0, 4 - d) if high >> i & 1 else 0 for i, d in enumerate(degree)]
    total = sum(need)

    # A flow search proposes X. Accept a rejection only after checking C1
    # directly on the proposed shore, even when the search is unsuccessful.
    def fails(x):
        return (x.bit_count() >= 2 and
                sum((adj[v] & ~x).bit_count() + need[v] for v in bits(x))
                + (budget if x & high else 0) < 4)

    def witness():
        if fails(full):
            return True
        gate, sink = n, n+1
        capacity = [{w: 1 for w in bits(N)} for N in adj] + [{sink: budget}, {}]
        for i in bits(high):
            capacity[i][sink] = need[i]
            capacity[i][gate] = 4
        # Both endpoints of an edge are sources. Try the first edge, then
        # other edges if necessary. Four augmentations per pair suffice.
        for a in range(n):
            for b in bits(adj[a] & ~((1 << (a+1))-1)):
                residual = [r.copy() for r in capacity]
                for _ in range(4):
                    parent = {a: None, b: None}
                    queue = [a, b]
                    for v in queue:
                        for w, c in residual[v].items():
                            if c and w not in parent:
                                queue.append(w)
                                parent[w] = v
                        if sink in parent:
                            break
                    if sink not in parent:
                        x = sum(1 << i for i in queue if i < n)
                        require(fails(x), ("invalid extension witness", x, adj))
                        return True
                    v = sink
                    while parent[v] is not None:
                        w = parent[v]
                        residual[w][v] -= 1
                        residual[v][w] = residual[v].get(w, 0) + 1
                        v = w
        return False

    extension = int(not witness())
    if total:
        return extension, 0, 0, 0, 0

    # Check only the shore avoiding vertex zero. Compute boundary sizes
    # incrementally by removing the lowest set bit.
    cut = [0] * (1 << (n - 1))
    for mask in range(1, len(cut) - 1):
        rest = mask & (mask - 1)
        i = (mask ^ rest).bit_length()
        cut[mask] = cut[rest] + degree[i] - 2 * (adj[i] & (rest << 1)).bit_count()
        if rest and cut[mask] < 4:
            return extension, 0, 0, 0, 0

    # For paths beginning at 0, delete the prescribed LAST vertex v.
    @cache
    def path(vertices, v):
        if v == 0:
            return vertices == 1
        rest = vertices ^ (1 << v)
        return any(path(rest, w) for w in bits(adj[v] & rest))

    def closes(vertices):
        return any(path(vertices, v) for v in bits(adj[0] & vertices))

    spanning = int(closes(full))
    omit = int(not spanning and any(closes(full ^ (1 << v)) for v in bits(u ^ 1)))
    path.cache_clear()
    return extension, 1, spanning, omit, 1 - spanning - omit


def audit(lines, reference):
    rows = [list(map(int, row[1:])) for row in reference[:23]]
    records = []
    case = start = 0
    totals = [0]*6
    distribution = Counter()
    tours = [list(map(int, t.split())) for t in
             re.findall(r"^Tour [12] +([0-9 ]+)$", NOTE, re.M)]
    require(len(tours) == 2, "missing tours")
    checked = []
    for line in lines:
        fields = line.split()
        if fields[0] == "J":
            u, *adj = map(int, fields[1:])
            records.append((case+1, u, tuple(adj)))
            continue
        require(len(fields) == 8 and case < 23, "bad stream")
        counts = [0]*5
        largest = 0
        for label, u, adj in records[start:]:
            largest = max(largest, len(adj))
            values = classify(u, adj)
            counts = [a + b for a, b in zip(counts, values)]
            if values[1]:
                distribution[len(adj), 4*len(adj)-sum(r.bit_count() for r in adj)] += 1
            if values[3]:
                for j, t in enumerate(tours):
                    edges = {tuple(sorted(e)) for e in zip(t, t[1:])}
                    if (t[0] == t[-1] and set(t) == set(range(len(adj))) and
                        len(edges) == len(t)-1 and all(adj[a] >> b & 1 for a,b in edges)
                        and len(t) == len(adj)+2 and t[:-1].count(6) == 2):
                        checked.append(j)
        values = [int(fields[0]), len(records)-start, *counts, largest]
        require(values == rows[case], (case+1, values, rows[case]))
        totals = [x+y for x, y in zip(totals, values[1:-1])]
        start = len(records)
        case += 1
    require(case == 23 and start == len(records), "incomplete stream")
    require(sorted(checked) == [0,1] and totals[4] == 2, "exceptional trails")
    require(distribution == {(10,10):33, (11,10):600, (12,10):2993,
                             (12,12):53, (13,10):114}, distribution)
    print("Both exceptional trails verified. Complete histories", sorted(distribution.items()))
    print("Leaves, extensions, complete, spanning, omit one, failures", *totals, flush=True)
    return records


def second_generator(work, flags, reference, records):
    exe = Path(work) / ("second.exe" if os.name == "nt" else "second")
    subprocess.run(["g++", "-std=c++17", "-O3", *flags,
                    str(HERE / "crosscheck.cpp"), "-o", str(exe)], check=True)
    params = [r[0] for r in reference[:23]]
    feed = "\n".join((str(s.count(",")+1)+" " if i < 9 else "") + s.replace(",", " ")
                     for i,s in enumerate(params)) + "\n"
    out = subprocess.check_output([str(exe)], input=feed, text=True)
    calls, other = [], []
    for line in out.splitlines():
        label, number, *masks = map(int, line.split())
        if label < 0:
            calls.append((-label, number))
        else:
            other.append((label, number, tuple(masks)))
    require(calls == [(i+1, int(r[1])) for i, r in enumerate(reference[:23])], calls)
    require(sorted(records) == sorted(other), "different labeled leaf multisets")
    print("Second generator agrees on all entry counts and labeled leaves.", flush=True)


if __name__ == "__main__":
    require(__debug__, "run without -O")
    small_graph()
    reference = table_rows()
    if sys.argv[1:] == ["--stdin"]:
        records = audit(sys.stdin, reference)
    else:
        with tempfile.TemporaryDirectory() as work:
            exe = Path(work) / ("emit.exe" if os.name == "nt" else "emit")
            flags = ["-static"] if os.name == "nt" else []
            subprocess.run(["g++", "-std=c++17", "-O3", *flags, "-DEXPORT_LEAVES",
                            str(HERE / "enumerate.cpp"), "-o", str(exe)], check=True)
            raw = subprocess.check_output([str(exe)], text=True)
            records = audit(raw.splitlines(), reference)
            second_generator(work, flags, reference, records)
    verify_representatives(records)
    print("All packing and reduction certificates verified.")
