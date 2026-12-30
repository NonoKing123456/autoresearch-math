"""Finite checks for the consolidated matching proof. These do not test probability limits."""

from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, log, sqrt
from pathlib import Path
import re


def check_text():
    path = Path(__file__).resolve().parents[1] / "MASTER_PROOF.md"
    note = path.read_text(encoding="utf-8")
    headings = re.findall(r"^## (\d+)\. ", note, re.M)
    assert headings == list("12345678")
    numbers = re.findall(r"^\*\*Theorem (\d+)", note, re.M)
    assert numbers == list("1234567")
    tags = re.findall(r"\\tag\{([^}]+)\}", note)
    assert len(set(tags)) == len(tags)
    for section, last in [(2, 5), (3, 5), (4, 8), (5, 3), (6, 9), (7, 10)]:
        assert all(f"{section}.{i}" in tags for i in range(1, last + 1))
    in_display = False
    display_count = 0
    for line in note.splitlines():
        if line == "$$":
            in_display = not in_display
            display_count += int(in_display)
        else:
            assert line.count("$") % 2 == 0, line
            if in_display:
                assert "$" not in line
    assert not in_display
    for equation in re.findall(r"\$\$(.*?)\$\$|\$([^\n$]*)\$", note, re.S):
        math = "".join(equation)
        assert math.count("{") == math.count("}"), math
    print(f"Manuscript has {len(numbers)} theorems, {len(tags)} unique tags and {display_count} displays")


def check_dual():
    sites = list(product(range(3), range(2))) + [(1, 3)]
    def metric(a, b, mode):
        x, y = [abs(u-v) for u, v in zip(a, b)]
        if mode == 0:
            return 2*x + y
        if mode == 1:
            return max(x, 2*y)
        if mode == 2:
            return min(x, 4-x) + min(y, 4-y)
        return abs(a[0]-b[0]+a[1]-b[1]) + x + y
    count = 0
    for mode in range(4):
        def distance(a, b):
            return metric(a, b, mode)
        for n in range(1, 5):
            for m in range(min(n, len(sites)-n)+1):
                for blues in combinations(sites, n):
                    for red in combinations([a for a in sites if a not in blues], m):
                        def cost(perm):
                            return sum(distance(a, b) for a, b in zip(red, perm))
                        blue = min(permutations(blues), key=cost)
                        c = [[distance(a, b) for b in blue] for a in red]
                        c += [[0]*n for _ in range(n-m)]
                        p = [0]*n
                        for _ in range(n-1):
                            p = [min(p[j]+c[i][j]-c[i][i] for j in range(n)) for i in range(n)]
                        p = [v-min(p) for v in p]
                        assert not any(p[m:])
                        assert all(p[i]-p[j] <= c[i][j]-c[i][i] for i, j in product(range(n), repeat=2))
                        f = {a: min(distance(a,b)+v for b,v in zip(blue,p)) for a in sites}
                        assert min(f.values()) >= 0
                        assert all(f[a]-f[b] <= distance(a,b) for a,b in product(sites, repeat=2))
                        assert sum(f[a] for a in red)-sum(f[b] for b in blue) == cost(blue)
                        count += 1
    print(f"Injection duality and dummy rows passed for {count} instances")


def check_moments():
    integral = lambda k: sum(F((-1)**i * comb(k, i), k+i+1) for i in range(k+1))
    variance = 2*integral(2)**2
    assert variance == F(1,450)
    assert 3*variance**2 + 2*integral(4)**2 <= 5*variance**2
    assert sqrt(variance/5) > 1/50
    assert 1/50-sqrt(2*variance)/511 > 1/60
    assert (1/60-1/6000)/513 > 1/3000000
    assert (sqrt(8)+sqrt(3/(2*log(2))))**2 < 20
    assert 1/8+2*sqrt(2)/4 < 2
    assert 3*sqrt(2)/2/3 < 1
    print("Polynomial moments, stopped gain and dyadic constants passed")


def check_cardinality():
    count = 0
    for n in range(1, 101):
        for m, k in product(range(n+1), range(n//2+1)):
            total = m+k
            r = max(1, min(sqrt(n), n/total if total else float("inf")))
            s = sqrt(n)
            while s >= 2*r:
                s /= 2
            assert r <= s < 2*r
            assert total*s <= 3*n
            if s < sqrt(n):
                assert total > 0 and total*s >= n-1e-10
                if m >= total/2:
                    assert 3*total <= 6*m
                else:
                    assert 3*total < 6*k
            count += 1
    print(f"Exact cardinality, base scales and merge regimes passed for {count} triples")


def check_clipping():
    count = 0
    for side in range(2, 10):
        grid = list(product(range(side+1), repeat=2))
        def d(a, b):
            x, y = [u-v for u,v in zip(a,b)]
            return abs(x)+abs(y)+abs(x+y)
        boundary = [a for a in grid if min(a)==0 or max(a)==side]
        depth = {a: min(d(a,b) for b in boundary) for a in grid}
        for z, theta in product(grid, [F(1,2), F(1,3), F(1,8)]):
            f = {a: F(d(a,z)-d((0,0),z)) for a in grid}
            cap = max(abs(f[a]) for a in boundary)
            scaled = {a: (1-theta)*f[a] for a in grid}
            clipped = {a: max(-depth[a], min(depth[a], scaled[a])) for a in grid}
            assert all(clipped[a]==0 for a in boundary)
            assert all(abs(scaled[a]-clipped[a]) <= cap for a in grid)
            assert all(clipped[a]==scaled[a] for a in grid if theta*depth[a] >= cap)
            assert all(clipped[a]-clipped[b]<=d(a,b) for a,b in product(grid, repeat=2))
            count += 1
    print(f"Norm-distance boundary clipping passed for {count} tests")


if __name__ == "__main__":
    check_text()
    check_dual()
    check_moments()
    check_cardinality()
    check_clipping()
