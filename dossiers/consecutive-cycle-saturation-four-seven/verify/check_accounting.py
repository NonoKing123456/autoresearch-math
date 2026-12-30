"""Independent finite checks for the counting cases in PROOF_NOTE.md."""
from itertools import product, combinations, combinations_with_replacement


def check_word(word):
    # i names the vertex between the previous and current letters.
    n = len(word)
    junctions = [word[i-1] + word[i] for i in range(n)]
    p_min = sum(pair.count("P") == 1 for pair in junctions)
    s = word.count("S")
    h = word.count("T")
    if word == "P"*n:
        return
    # Possible donations, at most one per S even with two adjacent Ts.
    donors = {i for i in range(n) if word[i] == "S"
              and (word[i-1] == "T" or word[(i+1) % n] == "T")}
    eligible = [i if pair == "PS" else (i-1) % n
                for i, pair in enumerate(junctions) if pair in ("PS", "SP")]
    for extra in range(junctions.count("PP")+1):
        p = p_min + extra
        if word.count("P") == 7 and extra == 0:
            continue  # actual degree-two path of length seven
        if word.count("P") == 7 and extra == 1:
            assert 6 - (s + 2*h + p) <= 2
            continue
        requests = []
        donations = len(donors)
        if p_min == 2:
            if s >= 2:
                requests = eligible
            elif s == 1 and h <= 1:
                requests = eligible[:1]
                if h == 1 and p == 2:
                    donations = 0  # six-edge path diameter argument
        assert len(requests) == len(set(requests))
        assert s + 2*h + p + len(requests) - donations >= 6, (word, extra)


def check_intersections():
    # Up to relabeling, intersecting size-two sets have a common
    # member or live on three elements. Test the extremal degree counts.
    pairs = [(i,) for i in range(5)] + list(combinations(range(5), 2))
    for p in range(1, 7):
        for family in combinations_with_replacement(pairs, p):
            if not all(set(a).intersection(b) for a, b in combinations(family, 2)):
                continue
            common = set.intersection(*map(set, family))
            assert common or len(set.union(*map(set, family))) == 3
            degrees = [sum(2 if a == (i,) else int(i in a) for a in family)
                       for i in range(5)]
            lower = 2 + sum(max(0, d-2) for d in degrees)
            assert lower >= (p if common else 2*p-4)
            assert 4*p <= 5*lower + 6
    for p, D in product(range(101), repeat=2):
        for lower in [max(2, p) + D] + ([2*p-4+D] if p >= 3 else []):
            assert 4*p + 3*D <= 5*lower + 6


if __name__ == "__main__":
    for letters in product("PST", repeat=8):
        check_word("".join(letters))
    check_intersections()
    print("All 6561 words and intersection checks passed.")
