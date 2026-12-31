"""Exact checks for the revised proof. Python 3 standard library only."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def examples():
    note = (ROOT / "PROOF_NOTE.md").read_text(encoding="utf-8")
    section = note.split("### 9.5.", 1)[1].split("## A.", 1)[0]
    cells = [line.split("|") for line in section.splitlines() if line.startswith("| \\(")]
    signs = ["+++", "++-", "+--", "+-+", "---", "--+", "-+-", "-++"]
    assert [row[1].strip() for row in cells] == [rf"\({s}\)" for s in signs]
    for column, (x, y, z, scalar, planar) in enumerate([
        (F(4, 5), F(149, 100), F(23, 100), F(25, 301), F(22201, 133159)),
        (F(1, 2), F(71, 50), F(41, 100), F(50, 583), F(10082, 99725)),
    ], start=3):
        B = 3 + 2*z
        a = (1+x)*y
        assert x*y <= 1+z
        rows = [1/(7+2*(x+y+z)), (z/(3+x+y))**2, (y/(2+x))**2/B,
                (y*z/(2+x))**2, x*x/(5+2*y+2*z), (x*z/(2+y))**2,
                (x*y*z)**2, (x*y/(1+a))**2/(1+2*z+2/(1+a))]
        assert max(rows) == rows[0] == scalar
        assert [F(row[column].strip()) for row in cells] == rows
        assert max(rows[1:]) < (F("0.082") if column == 3 else F("0.085")) < scalar
        if x == F(4, 5):
            assert rows[-1] == F(596, 1841)**2/(1+2*(z+F(500, 1841)))
        c, M = x*y/B, x*(B-x*y)/(B+y)
        if x == F(4, 5):
            assert (c, M) == (F(298, 865), F(504, 1375))
        # Unscaled coordinates with diagonal metric (1,M).
        vertices = [(F(0), F(0)), (F(1), F(1)), (-x, F(1)), (c, -y/B)]
        def norm2(v):
            return v[0]**2+M*v[1]**2
        start = point = (F(1), 2+x)
        for i, step in enumerate((1+x, 1+y, 1+z, 0)):
            g = vertices[min(i+1, 3)]
            for v in vertices:
                assert sum(w*(p-b)*(q-b) for w, p, b, q in
                           zip((1, M), point, g, v)) <= 0
            point = tuple(p-step*b for p, b in zip(point, g))
        residual = tuple(p-b for p, b in zip(point, g))
        assert (norm2(point)-norm2(residual))/norm2(start) == planar
        assert 0 < F(3, 2)-planar < F(3, 2)-scalar
        assert (F(3, 2)-planar)**2 < 2 < (F(3, 2)-scalar)**2
        print("Scalar and planar comparisons passed", scalar, planar)


def r(data, i, j):
    _, y, t = data[i]
    g, v, b = data[j]
    return t-b-g*(y-v)


def energy(h, data, theta):
    G, _, T = data[-1]
    result = -(sum(h)+2)*sum(h)*G*G
    for i, p in enumerate(h):
        g, _, t = data[i]
        result += p*(2*(t-T)+(2-p)*g*g+theta*r(data, -1, i))
    return result


def affine_block(h, g, y_end, t_end):
    return [(g, y_end+sum(h[i:])*g, t_end+sum(h[i:])*g*g)
            for i in range(len(h)+1)]


def extend(a, b, s, left, curvature, theta):
    """Lift a strict single-step violation on either side of (10.1)."""
    C, D = 1+sum(a), 1+sum(b)
    assert s*(C+D+s) == C*D
    mu = 2*(C+s)/(D-s)
    p, = a if left else b
    child = []
    for x in (F(1), 1-p*curvature):
        g = x*curvature
        child.append((g, x-g, g*(x-g)/2))
    target = energy([p], child, 0 if left else (mu+theta)/(1+mu))
    assert target < 0
    G = child[-1][0]
    w = r(child, 1, 0)/(child[0][0]-G)
    if left:
        w = -w
        delta = w*w-(D+s)*G*w
    else:
        Z = p*child[0][0]+G
        delta = w*w-(Z+s*G)*w
    e = (1+delta)/(D+s)
    trial = []
    for block, W in [(child, w), (affine_block([p], e, 0, 0), F(1))]:
        G, Y, T = block[-1]
        if left:
            z = (W-s*G)/D
            trial.append(block+affine_block(b, z, Y-W, T-G*W))
        else:
            g = (W-p*block[0][0]-G)/s
            trial.append(affine_block(a, g, Y+W, T+G*W)+block)
    h = a+[1+s]+b
    background = affine_block(a, F(1), 0, 0)+affine_block(b, -s/D, 0, 0)
    for data in trial+[background]:
        for i, step in enumerate(h):
            g, y, _ = data[i]
            G, Y, _ = data[i+1]
            assert y+(1-step)*g == Y+G
    assert energy(h, background, theta) == 0
    assert sum(energy(h, data, theta) for data in trial) == (
        target if left else (1+mu)*target)
    weight = F(1)
    pairs = []
    for i, j in product(range(len(h)+1), repeat=2):
        t = sum(r(data, i, j) for data in trial)
        u = r(background, i, j)
        assert u >= 0
        if (i == len(a) < j) or (i == len(h) and j <= len(a)):
            assert t == u == 0
        if t < 0:
            assert u > 0
            weight = max(weight, 1-t/u)
        pairs.append((t, u))
    assert all(t+weight*u >= 0 for t, u in pairs)
    # Reinsert zero steps at every index, including the terminal index.
    for i in range(len(h)+1):
        for data in trial+[background]:
            duplicate = data[:i]+[data[i]]+data[i:]
            assert energy(h[:i]+[0]+h[i:], duplicate, theta) == energy(h, data, theta)


def lifts():
    count = 0
    for D, s in [(F(1), F(3, 4)), (F(2), F(1)), (F(3), F(2))]:
        C = s*(D+s)/(D-s)
        bad = [C-1]
        rest = [] if D == 1 else [(D-1)/3, 2*(D-1)/3]
        for left, curvature, theta in product([True, False], [F(1), F(99, 100)],
                                              [F(0), F(2, 3), F(1), F(3)]):
            a, b = (bad, rest) if left else (rest, bad)
            extend(a, b, s, left, curvature, theta)
            count += 1
    print(count, "weighted lifts passed, including repeated endpoints")


def copies():
    chunks = sorted((ROOT/"review").glob("[0-9]*.md"))
    note = (ROOT/"PROOF_NOTE.md").read_bytes()
    assert len(chunks) == 4 and b"".join(p.read_bytes() for p in chunks) == note
    assert all(len(p.read_text(encoding="utf-8")) <= 20000 for p in chunks)
    assert b"including uniqueness" in chunks[0].read_bytes()
    end = b"completes the finite-horizon theorem."
    assert end in note[:24000] and end in chunks[1].read_bytes()
    for chunk, headers in zip(chunks[1:], [(b"### 9.5.", b"## A.", b"## B."),
                                          (b"## C.", b"## D."),
                                          (b"## 10.", b"## 11.", b"## 12.")]):
        assert all(header in chunk.read_bytes() for header in headers)
    print("Review copies reproduce all", len(note), "bytes")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O")
    examples()
    lifts()
    copies()
