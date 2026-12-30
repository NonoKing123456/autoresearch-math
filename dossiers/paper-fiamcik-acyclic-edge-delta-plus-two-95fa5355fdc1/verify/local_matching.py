"""Small local test. Use one forbidden color as the whole incoming palette."""
from itertools import permutations, combinations
from collections import Counter

n = 7
identity = tuple(range(n))
active = identity[1:]  # hole at 0
maps = list(permutations(identity))


def inverse(p):
    back = [None] * n
    for i, y in enumerate(p):
        back[y] = i
    return tuple(back)


inverses = {p: inverse(p) for p in maps}


def representatives(f):
    # Simultaneously rename rows and colors to keep map one the identity.
    group = [g for g in maps if g[0] == 0 and g[f] == f]
    seen = set()
    for p in maps:
        if p in seen:
            continue
        orbit = {tuple(g[p[i]] for i in inverses[g]) for g in group}
        if p not in orbit or not seen.isdisjoint(orbit):
            print("FAILED orbit partition", p)
            raise SystemExit(1)
        seen.update(orbit)
        yield p, len(orbit)
    if len(seen) != len(maps):
        print("FAILED orbit coverage", f)
        raise SystemExit(1)


def match_exists(table, f):
    # States are sets of colors used so far, encoded by bit masks.
    states = {1 << f}
    for i in active:
        choices = {1 << p[i] for p in table}
        states = {used | bit for used in states for bit in choices if not used & bit}
        if not states:
            return False
    return (1 << n) - 1 in states


def obstruction(inputs, table, exception):
    # n=7 allows only s=3. Check all permitted S. A union of at most
    # two unmarked targets extends to a T of size two in either direction.
    for subset in combinations(inputs, 3):
        targets = set()
        for i in subset:
            images = [p[i] for p in table]
            if images.count(exception) > 1:
                break
            targets.update(y for y in images if y != exception)
        else:
            if len(targets) <= 2:
                return True
    return False


for f in (0, 1):
    colors = tuple(y for y in identity if y != f)
    totals = Counter()
    reps = 0
    for second, multiplicity in representatives(f):
        reps += 1
        for third in maps:
            table = (identity, second, third)
            # D: two holes hitting the same color or two forbidden hits
            # in one active row. A repeated hit at the hole already fails D.
            if len({p[0] for p in table}) < 3 or len({inverses[p][f] for p in table}) < 3:
                totals["D"] += multiplicity
                continue
            if match_exists(table, f):
                totals["matching"] += multiplicity
                continue
            fw = obstruction(active, table, f)
            rv = obstruction(colors, tuple(inverses[p] for p in table), 0)
            if not (fw or rv):
                print("FAILED unmatched without H", f, table)
                raise SystemExit(1)
            totals["both" if fw and rv else "forward" if fw else "reverse"] += multiplicity
    if totals.total() != len(maps)**2:
        print("FAILED counts", totals)
        raise SystemExit(1)
    print("forbidden =", f, "second-map orbits =", reps, "pairs =", totals.total(),
          "D =", totals["D"], "matched after D exclusion =", totals["matching"],
          "H forward only / reverse only / both =", totals["forward"], totals["reverse"], totals["both"])
print("ALL CHECKS PASSED")
