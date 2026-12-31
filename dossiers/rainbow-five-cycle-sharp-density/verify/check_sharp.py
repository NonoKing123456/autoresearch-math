"""Finite path and color checks for Sections 11-13. Python standard library.
The bounds on the optional attachments are for regression testing only.
"""
from itertools import combinations, product


def edge(u, v):
    return ''.join(sorted((u, v)))


class Graph:
    def __init__(self, base, extra=()):
        self.g = {}
        for u, v in base.split():
            self.add(u, v)
        for i, (u, v) in enumerate(extra):
            b = str(i)
            self.add(u, b)
            self.add(v, b)

    def add(self, u, v):
        self.g.setdefault(u, set()).add(v)
        self.g.setdefault(v, set()).add(u)

    def paths(self, u, v, omit='', length=4, equal=()):
        groups = {edge(*e): i for i, group in enumerate(equal)
                  for e in group.split()}
        forbidden = {edge(*e) for e in omit.split()}
        assert v not in self.g[u] or length != 4

        def step(p, colors):
            if len(p) == length+1 or p[-1] == v:
                if len(p) == length+1 and p[-1] == v:
                    yield p
                return
            for y in self.g[p[-1]]:
                e = edge(p[-1], y)
                c = groups.get(e, e)
                if y not in p and e not in forbidden and c not in colors:
                    yield from step(p+y, colors | {c})

        return set(step(u, set()))


# o is an ordinary low endpoint outside both triples. H,J are other hubs,
# with and without a direct edge to x. Neither has an edge to a triple.
base = "xa xv xw va aw xs xt xz st sz xo xH oH oJ HJ"
counts = {}


def subsets(options):
    for bits in product((False, True), repeat=len(options)):
        yield [a for a, yes in zip(options, bits) if yes]


def reversal():
    n = 0
    for extra in subsets("vt vz wt wz vw tz vo wH tJ zo".split()):
        g = Graph(base+" vb bt zc cv", extra)
        assert not g.paths("t", "c", "xs", equal=("xs vx", "tx ax"))
        assert not g.paths("x", "s", length=3)
        assert not g.paths("w", "v", "ax", length=3)
        for p in g.paths("v", "s", "va"):
            assert p[-2:] == "xs"
        n += 1
    counts['reversal'] = n


def leaf():
    n = 0
    for extra in subsets("sz so sH zJ zo zh".split()):
        for spare, other in product("owzHJ", "oztHJ"):
            if other == 't':
                continue
            g = Graph(base+" vb bt vd d"+spare+" we e"+other, extra)
            assert g.paths("w", "b", "ax tx") == {"wxstb"}
            assert not g.paths("w", "b", "vb sx", equal=("ax tx",))
            assert g.paths("t", "a", "ts") == {"tbvxa"}
            assert not g.paths("t", "d", "d"+spare, equal=("ax tx", "sx vx"))
            n += 1
        g = Graph(base+" vb bt wc ct", extra+["vo", "wo"])
        assert g.paths("w", "b", "ax tx") == {"wxstb"}
        assert g.paths("v", "c", "ax tx") == {"vxstc"}
        assert not g.paths("t", "a", "ts vb wc")
        n += 1
    counts['leaf'] = n


def center():
    n = 0
    for extra in subsets("ts zs ts to zH sJ so wo".split()):
        for spare in "otzHJw":
            g = Graph(base+" vb bs vd d"+spare, extra)
            assert g.paths("b", "z", "vb") == {"bstxz"}
            assert g.paths("b", "t", "vb") == {"bszxt"}
            assert not g.paths("s", "d", "d"+spare, equal=("sx ax", "st sz vx"))
            n += 1
        g = Graph(base+" vb bs wc cs", extra)
        assert not g.paths("w", "b", "ax sx", equal=("st sz wx",))
        n += 1
    for extra in subsets("tz tz to tH tJ zo zJ".split()):
        g = Graph(base+" vb bs", extra)
        for p in g.paths("t", "a", "ts"):
            assert p[-2:] == "xa"
            if p[2] != "z":
                assert not g.paths("z", "t", "sx", length=3)
        n += 1
    counts['center'] = n


def colors():
    # R,S,X,Z,V are the colors round the cycle at a receiving leaf.
    # Normalize R=0,Z=1,V=2 in both cases.
    R,Z,V = 0,1,2
    for S,X in product(range(5), repeat=2):
        if len({S,R,Z}) < 3 or len({V,X,Z}) < 3 or S == X:
            continue
        if len({S,X,V,R,Z}) == 5:
            continue
        if len({R,Z,V,X}) == 4:
            assert S == V
        if S != V:
            assert X == R
    # In (5) normalize the colors of the two links' edges at b and
    # the two leaf spokes to 0,...,3.
    for R,Q,V in product(range(7), repeat=3):
        if min(R,Q)<4 or V<2:
            continue
        if len({0,1,2,R,V})<5 and len({0,1,3,Q,V})<5:
            assert R == Q == V


if __name__ == "__main__":
    reversal()
    leaf()
    center()
    colors()
    print("Route families checked", counts, "and color implications passed")

