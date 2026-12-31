"""Exact finite checks for the cut-count and shared-cell arguments. No dependencies."""
from fractions import Fraction as F
from itertools import product, permutations
from math import isqrt


def balanced(n, k):
    d, a = divmod(n-1, k)
    return (k + F(n-k, n)) / (F(n-k, n) + F(k-a, d+1) + F(a, d+2))


def partitions(total, least=1):
    if not total:
        yield ()
    for first in range(least, total+1):
        for rest in partitions(total-first, first):
            yield (first,)+rest


def check_counts():
    for n in range(2, 26):
        best = max(balanced(n,k) for k in range(1,n))
        for ds in partitions(n-1):
            # For given d, max(y-Rx) occurs at x=1/n or x=1/(d+1).
            baseline = (1-best)/n
            score = baseline*(n-len(ds)) + sum(
                max((1+d-best)/n, 1-best/(d+1)) for d in ds)
            assert score <= 0, (n,ds,score)
    print("All cut partitions for n=2..25 passed.")


def check_pairs():
    # Four consecutive large intervals with 3 shared cells.
    # Record the two endpoint masses of each shared cell and the preceding
    # interior mass, all in quarter units of the respective maxima.
    cases = 0
    local = set()
    for a,b,c in product(range(5), repeat=3):
        gain = a+b+c-8
        if gain > 0:
            assert b > 0 and a+c > 4
        local.add((gain, a+b-4, 4-c))
    for triple in product(local, repeat=3):
        excess = sum(e-d for _,e,d in triple)
        assert sum(max(g,0) for g,_,_ in triple) >= excess
        cases += 1
    print("Checked", cases, "shared-cell combinations.")


def check_matching():
    # Exhaust every bipartite graph with n=4 cells and 1..3 backgrounds.
    n = 4
    for b in range(1, n):
        m = n-b
        slots = list(permutations(range(n), b))
        removals = [d for d in range(1 << n) if d.bit_count() == m]
        for rows in product(range(1 << n), repeat=b):
            robust = True
            for subset in range(1, 1 << b):
                neighbors = 0
                for i in range(b):
                    if subset >> i & 1:
                        neighbors |= rows[i]
                if neighbors.bit_count() < subset.bit_count()+m:
                    robust = False
                    break
            matched = all(any(all((rows[i] & ~d) >> j & 1
                                  for i,j in enumerate(assignment))
                              for assignment in slots) for d in removals)
            assert matched == robust
    print("Robust matching equivalence passed on all 4-cell graphs.")


def check_restricted_deletions():
    # Four agents. Each specialist chooses a neighbor, repetitions allowed.
    # Compare every deletion against the rank criterion in (1b).
    cases = improvements = 0
    for b in range(1, 4):
        m = 4-b
        slots = list(permutations(range(4), b))
        sets = [s for s in range(1, 1 << b)]
        graphs = []
        for rows in product(range(16), repeat=b):
            neighbors = []
            for s in sets:
                mask = 0
                for i, row in enumerate(rows):
                    if s >> i & 1:
                        mask |= row
                neighbors.append((mask, mask.bit_count()-s.bit_count()))
            ok = set()
            for assignment in slots:
                if all(rows[i] >> j & 1 for i, j in enumerate(assignment)):
                    free = 15 - sum(1 << j for j in assignment)
                    ok.update(d for d in range(16) if d & free == d)
            graphs.append((neighbors, ok))
        for strong in product(range(1, 16), repeat=m):
            choices = [[1 << j for j in range(4) if row >> j & 1] for row in strong]
            deleted = {0}
            for choices_i in choices:
                deleted = {d | cell for d in deleted for cell in choices_i}
            ranks = []
            for mask in range(16):
                reachable = {0}
                for choices_i in choices:
                    reachable |= {d | cell for d in reachable for cell in choices_i
                                  if cell & mask and not d & cell}
                ranks.append(max(d.bit_count() for d in reachable))
            for neighbors, ok in graphs:
                test = all(slack >= ranks[mask] for mask, slack in neighbors)
                assert test == (deleted <= ok)
                improvements += int(test and any(slack < m for _, slack in neighbors))
                cases += 1
    assert improvements > 0
    print(f"Checked (1b) on {cases} graphs, including {improvements} failing (1a) but passing (1b).")


def check_estimates():
    for r in range(3, 32):
        n = r*r
        R = F(r,2)+F(4,5)
        for t in range(int(R)+1, n+1):
            y = F(t+n,2*n)
            x = y/t
            assert y-R*x == (1-2*R/r+R*t/n-R*(t-r)**2/(n*t)
                              -(1-y)*(1-R/t))
        k = isqrt(n)
        b = n-k
        for a in (F(1,10), F(2,3), F(999,1000)):
            s = 1-a/n
            assert k-(k-s)*(b-a)/(n-a)+a/n == k*k/(n-a)+F(b,n)
    print("Cut identity and proportional lower-bound algebra passed.")


def check_asymptotics():
    for n in (100, 999, 1000, 1001, 10000, 99999, 1000000, 1000123, 10**8):
        r = isqrt(n)
        ef, j = max((balanced(n,k), k) for k in range(1, min(n,5*r+6)))
        assert ef*ef*4 >= n
        assert (n-1)//j >= 5
        k = r + int(4*n > (2*r+1)**2)
        b = n-k
        # The crossing background piece can save one private mass.
        suffix = 1-F(1,n)
        length = (F(b,n)-F(1,n))/suffix
        upper = k - (k-suffix)*length + F(1,n)
        lower = (k+F(b,n))/upper
        assert lower <= ef
        print(f"n={n:9} k_EF={j:6} EF offset {float(ef)-n**0.5/2:.7f}"
              f" PROP lower offset {float(lower)-n**0.5/2:.7f}")


if __name__ == "__main__":
    check_counts()
    check_pairs()
    check_matching()
    check_restricted_deletions()
    check_estimates()
    check_asymptotics()
