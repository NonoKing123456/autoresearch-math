"""Integer certificate for the two five-type matrices in PROOF_NOTE.md.

Run with ordinary Python 3 (no dependencies). All checks raise on failure.
Pass --note to check the printed inputs and counts against the calculation.
"""
import argparse
from collections import defaultdict
from math import comb
from pathlib import Path
import re

G1 = ("11101", "11110", "11001", "01001", "10110")
G2 = ("11101", "11111", "11110", "01101", "11010")
TREES = (
    (
        "01210331.2311..12110113.14311251...2311..",
        "0131.1211..",
        "121124110113.12511441...0113.1241..23112412.1411..1411.2411..",
        "12113411.2411..24123411..2311.3411..",
        "01160411...",
        "0411.3411..",
        "2411.3411..",
    ),
    (
        "02210112.12311431...122101130211.2411..1431.2411..2311.01110213..1411..",
        "02210331..12110213..02130113..2431..",
        "0231..",
        "1221011302110411....2311.01110411...",
        "23113411..34120111..2411..",
        "12111412.2411..14110213..0213..",
        "14123411..34111311...",
    ),
)
I = range(5)
# Degree never exceeds 20, so base-32 exponent addition never carries.
X = [1 << (5*i) for i in I]


def add_product(out, left, right, factor):
    for k, v in left.items():
        a = v * factor
        for l, w in right.items():
            out[k+l] += a*w


def divide(polynomial, n):
    result = {}
    for k, v in polynomial.items():
        if v:
            if v % n:
                raise ArithmeticError("inexact division")
            result[k] = v // n
    return result


def gap_polynomial(G):
    # Closed walks for traces of powers of G diag(w).
    t = [{0: 5}] + [defaultdict(int) for _ in range(20)]
    for start in I:
        paths = [{} for _ in I]
        paths[start][0] = 1
        for m in range(1, 21):
            nxt = [defaultdict(int) for _ in I]
            for i in I:
                for j in I:
                    if G[i][j] == "1":
                        for k, v in paths[i].items():
                            nxt[j][k+X[j]] += v
            paths = nxt
            for k, v in paths[start].items():
                t[m][k] += v
    p = [None]
    e = [{0: 1}]
    total = {i: 1 for i in X}
    h = e[0]
    for m in range(1, 11):
        u = defaultdict(int)
        for a in range(2*m+1):
            add_product(u, t[a], t[2*m-a], (-1)**a * comb(2*m, a))
        p.append(divide(u, 2))
        u = defaultdict(int)
        for a in range(1, m+1):
            add_product(u, p[a], e[m-a], (-1)**(a-1))
        e.append(divide(u, m))
        tmp = defaultdict(int)
        add_product(tmp, h, total, 4)
        h = defaultdict(int)
        add_product(h, tmp, total, 1)
        for k, v in e[m].items():
            h[k] += (-3)**m * v
    return divide(h, 1)


def change(H, V, i, j, a, b):
    # Replace column j by a times column i plus b times column j.
    U = V.copy()
    U[j] = tuple(a*x + b*y for x, y in zip(V[i], V[j]))
    A = defaultdict(int)
    delta = X[j] - X[i]
    for k, v in H.items():
        m = (k >> (5*i)) & 31
        n = (k >> (5*j)) & 31
        u = v*b**n
        for l in range(m+1):
            A[k+l*delta] += u*comb(m, l)*a**l
    return divide(A, 1), U


def branches(H, V, i, j, a, b):
    yield change(H, V, i, j, a, b)
    yield change(H, V, j, i, b, a)


def primary(G, H, V):
    for i in I:
        for j in I:
            if (G[i][i] == "1" and G[j][j] == "0" and G[i][j] == "1"
                    and sum(V[i]) == sum(V[j]) == 1):
                for B, U in branches(H, V, i, j, 2, 1):
                    yield from primary(G, B, U)
                return
    yield H, V


def check_leaf(G, H, V):
    seen = set()
    for k, v in H.items():
        if v <= 0:
            raise ArithmeticError(("negative coefficient", k, v, V))
        support = sum(1 << i for i in I if (k >> (5*i)) & 31)
        seen.add(support)
    zeros = 0
    for mask in range(1, 32):
        if any(s & mask == s for s in seen):
            continue
        zeros += 1
        S = [i for i in I if mask >> i & 1]
        R = [j for j in I if any(V[i][j] for i in S)]
        for j in R:
            for k in R:
                if G[j][k] != max(G[j][j], G[k][k]):
                    raise ArithmeticError(("non-split zero face", mask, V))
        for i in S:
            if sum(V[i]) != 3*sum(V[i][j] for j in R if G[j][j] == "0"):
                raise ArithmeticError(("wrong masses", mask, V))
    return 1, len(H), zeros


def read_tree(G, H, V, it):
    digit = next(it)
    if digit == ".":
        return check_leaf(G, H, V)
    i, j, a, b = map(int, (digit, next(it), next(it), next(it)))
    if i == j or min(a, b) <= 0:
        raise ValueError("invalid branch")
    data = [read_tree(G, B, U, it) for B, U in branches(H, V, i, j, a, b)]
    return tuple(x+y for x, y in zip(*data))


def check_note(results):
    note = (Path(__file__).resolve().parents[1] / "PROOF_NOTE.md").read_text(
        encoding="utf-8")
    for i, graph in enumerate((G1, G2), 1):
        body = note.split("G_" + str(i) + r"=\begin{pmatrix}", 1)[1]
        rows = body.split(r"\end{pmatrix}", 1)[0].split(r"\\")
        if tuple(row.strip().replace("&", "") for row in rows) != graph:
            raise ValueError(f"G_{i} in the note differs from the verified matrix")
    appendix = note.split("## Appendix.", 1)[1]
    blocks = re.findall(r"~~~\n([0-9.\n]+)\n~~~", appendix)
    if tuple(tuple(block.splitlines()) for block in blocks) != TREES:
        raise ValueError("the note and verifier have different subdivision trees")
    rows = [line for line in appendix.splitlines() if re.match(r"\| (?:\d+|Total) \|", line)]
    if len(rows) != len(results[0]):
        raise ValueError("incomplete certificate table")
    for i, row in enumerate(rows):
        counts = re.findall(r"\((\d+), (\d+), (\d+)\)", row)
        if [tuple(map(int, c)) for c in counts] != [data[i] for data in results]:
            raise ValueError(f"mismatched certificate counts on row {i+1}")
    print("Both matrices, all trees and all counts match PROOF_NOTE.md.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--note", action="store_true")
    args = parser.parse_args()
    eye = [tuple(int(i == j) for j in I) for i in I]
    results = []
    for number, (G, trees) in enumerate(zip((G1, G2), TREES), 1):
        H = gap_polynomial(G)
        data = []
        for n, (B, V) in enumerate(primary(G, H, eye)):
            it = iter(trees[n])
            result = read_tree(G, B, V, it)
            if next(it, None) is not None:
                raise ValueError("extra tree data")
            data.append(result)
            print(number, n+1, result, flush=True)
        if len(data) != len(trees):
            raise ValueError("wrong number of trees")
        totals = tuple(map(sum, zip(*data)))
        print("Totals", totals, flush=True)
        results.append(data + [totals])
    if args.note:
        check_note(results)


if __name__ == "__main__":
    main()
