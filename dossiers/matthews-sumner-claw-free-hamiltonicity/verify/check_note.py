"""Check the small certificates and both enumerations in MASTER_PROOF.md."""
from itertools import product
from pathlib import Path
import os
import re
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
DOCUMENT = HERE.parent / "MASTER_PROOF.md"
if not DOCUMENT.exists():  # Also accept an archived standalone extraction.
    DOCUMENT = HERE.parent / "PROOF_NOTE.md"
NOTE = DOCUMENT.read_text(encoding="utf-8")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check_text():
    sections = re.findall(r"^# Appendix ([A-Z])\.", NOTE, re.MULTILINE)
    require(sections == list("ABCDE") and NOTE.rstrip().endswith("**End of Appendix E and of the proof note.**"),
            "Missing appendix or final marker")
    for left, right in [(r"\[", r"\]"), (r"\(", r"\)")]:
        require(NOTE.count(left) == NOTE.count(right), "Unbalanced math delimiters")
    print("All five appendices and the end marker are present.")


def check_nine_cycles():
    def check(intro, edges, omitted):
        display = NOTE.split(intro, 1)[1].split(r"\[", 1)[1].split(r"\]", 1)[0]
        cycle = display.strip().removesuffix(".").split(",")
        vertices = {v for e in edges for v in e}
        require(len(vertices) == 10 and omitted in vertices, vertices)
        require(len(cycle) == 10 and cycle[0] == cycle[-1] and
                set(cycle) == vertices - {omitted}, cycle)
        for a, b in zip(cycle, cycle[1:]):
            require((a, b) in edges or (b, a) in edges, (a, b))

    edges = {("u", "v")}
    for i in range(2):
        edges.update([("u", f"a_{i}"), ("v", f"b_{i}")])
        for j in range(2):
            x = "z_{%d%d}" % (i, j)
            edges.update([(x, f"a_{i}"), (x, f"b_{j}"), (x, "z_{%d%d}" % (1-i, 1-j))])
    check("since degrees at", edges, "a_0")
    edges = set()
    for i in range(5):
        edges.update([(f"a_{i}", f"a_{(i+1)%5}"), (f"a_{i}", f"b_{i}"),
                      (f"b_{i}", f"b_{(i+2)%5}")])
    check("with indices modulo five. The cycle", edges, "a_0")
    print("Both nine-cycle witnesses are valid.")


def check_pentagons():
    """Check all boundary partitions allowed in Appendix D section 5."""
    def partitions(n):
        if not n:
            yield ()
            return
        for prefix in partitions(n-1):
            for label in range(max(prefix, default=-1)+2):
                yield prefix + (label,)

    def joined(part, odd, keep, chosen):
        if any((chosen[v-1]+chosen[v]+odd[v]) % 2 for v in range(5)):
            return False
        visited = [i for i in range(5)
                   if part.count(part[i]) > 1 or chosen[i-1] or chosen[i]]
        if len(visited) < 4 or (keep and 0 not in visited):
            return False
        reached = {part[visited[0]]}
        for _ in range(5):
            for i in range(5):
                pair = {part[i], part[(i+1) % 5]}
                if chosen[i] and pair & reached:
                    reached |= pair
        return reached == {part[i] for i in visited}

    for keep, expected in [(True, 33), (False, 31)]:
        # With keep=True vertex 0 represents h. It must remain visited.
        count = 0
        for part in partitions(5):
            for odd in product([0, 1], repeat=5):
                if any(sum(odd[i] for i in range(5) if part[i] == j) % 2 for j in set(part)):
                    continue
                if any(bool(odd[i] or (keep and i == 0)) != (part.count(part[i]) > 1)
                       for i in range(5)):
                    continue
                count += 1
                require(any(joined(part, odd, keep, t) for t in product([0, 1], repeat=5)),
                        (part, odd, keep))
        require(count == expected, (count, expected))
    print("Both pentagon lifts checked on 33 and 31 boundary states.")


def small_graph():
    vertices = set("abc012")
    possible = {a + b for a in "abc" for b in "012"} - {"c2"}
    covered = set()
    for row in NOTE.split("# Appendix A.", 1)[1].split("~~~text\n")[1].split("~~~")[0].splitlines():
        name, *edges = row.split()
        require(len(edges) == len(set(edges)) and set(edges) <= possible, row)
        reached = {"a"}
        for _ in range(5):
            for edge in edges:
                if reached.intersection(edge):
                    reached.update(edge)
        odd = {v for v in vertices if "".join(edges).count(v) % 2}
        require(reached == vertices and odd == (set() if name == "empty" else set(name)), row)
        covered.add(frozenset(odd))
    for _ in range(8):
        for perm in ("bac012", "abc102", "012abc"):
            mapping = dict(zip("abc012", perm))
            covered |= {frozenset(mapping[x] for x in s) for s in covered}
    require(len(covered) == 32, covered)
    print("All 32 even sets have connected spanning witnesses.")


def orbit(m):
    i, j, k, l = m
    return min((i,j,k,l), (j,i,l,k), (k,l,i,j), (l,k,j,i),
               (i,k,j,l), (k,i,l,j), (j,l,i,k), (l,j,k,i))


def table_rows():
    chapter = NOTE.split("# Appendix C.", 1)[1].split("# Appendix D.", 1)[0]
    rows = [line.strip("|").split("|") for line in chapter.splitlines()
            if line.startswith("| ") and line[2].isdigit()]
    return [[field.strip() for field in row] for row in rows]


def main():
    check_text()
    check_nine_cycles()
    check_pentagons()
    small_graph()
    rows = table_rows()
    require(len(rows) == 26, len(rows))
    expected = {orbit((i,j,k,l)) for i,j,k,l in product(range(3), repeat=4)
                if max(i+j,k+l,i+k,j+l) <= 2}
    seeds = [list(map(int, row[0].split(","))) for row in rows[:9]]
    program = (HERE / "enumerate.cpp").read_text(encoding="utf-8")
    seed_source = program.split("seeds={")[1].split("};")[0]
    require(seeds == [list(map(int, match.split(","))) for match in
                      re.findall(r"\{([\d,]+)\}", seed_source)], "generator seed order")
    for seed in seeds:
        require(set(seed) <= {1,2,4,8,5,9,6,10} and
                all(sum(bool(m & b) for m in seed) == 2 for b in (1,2,4,8)), seed)
    require(len(expected) == 9 and expected ==
            {orbit(tuple(row.count(m) for m in (5,9,6,10))) for row in seeds}, seeds)
    lengths = [(t,h,j) for t in range(4) for h in range(4-t)
               for j in range(1 if h else 0,h+1)]
    require(lengths == [tuple(map(int, row[0].split(","))) for row in rows[9:23]], lengths)
    print("All nine mask classes and fourteen chain cases are present.")
    with tempfile.TemporaryDirectory() as work:
        binary = Path(work) / ("enumerate.exe" if os.name == "nt" else "enumerate")
        flags = ["-static"] if os.name == "nt" else []
        subprocess.run(["g++", "-std=c++17", "-O3", *flags, str(HERE / "enumerate.cpp"),
                        "-o", str(binary)], check=True)
        raw = subprocess.check_output([str(binary)], text=True)
    counts = [list(map(int, line.split())) for line in raw.splitlines()]
    require(counts == [list(map(int, row[1:])) for row in rows[:23]], counts)
    print("Hourglass totals", [sum(col) for col in list(zip(*counts))[:-1]],
          "maximum order", max(row[-1] for row in counts))
    raw = subprocess.check_output([sys.executable, str(HERE / "check_cubic.py")], text=True)
    counts = [list(map(int, line.split())) + [0] for line in raw.splitlines()]
    require(counts == [list(map(int, row)) for row in rows[23:]], counts)
    print("All cubic rows match", counts)


if __name__ == "__main__":
    main()
