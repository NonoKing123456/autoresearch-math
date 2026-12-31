"""Standard library checks for sharpness and the normalized inequalities."""
from itertools import product


def shares(weights):
    # K5 minus edge {0, 1}. The only disconnected nonempty subset is mask 3.
    m = c = 0
    for side in range(1, 31):
        value = sum(w for i, w in enumerate(weights) if side & (1 << i))
        score = min(value, sum(weights) - value)
        m = max(m, score)
        if side != 3 and (31 ^ side) != 3:
            c = max(c, score)
    return m, c


def check():
    assert shares((3, 3, 4, 1, 1)) == (6, 5)
    equalities = 0
    for weights in product(range(5), repeat=5):
        m, c = shares(weights)
        assert 6*c >= 5*m, weights
        equalities += (m > 0 and 6*c == 5*m)
    print("Sharp graph, positive equalities among 3125 weight vectors", equalities)
    scale = 20
    # All sorted heavy triples in steps of 1/20.
    for a, b, c in product(range(scale+1, 5*scale//2), repeat=3):
        if not (a >= b >= c and b+c <= 3*scale):
            continue
        light = 6*scale - a-b-c
        qab = 7*scale//2 - a-b
        qac = 7*scale//2 - a-c
        qbc = 7*scale//2 - b-c
        assert qbc >= scale//2
        assert qab + qac + qbc == 2*light - 3*scale//2
        assert 2*qbc + qac >= light
        if qac < 0:
            assert 2*qbc > light
    print("Normalized triple inequalities passed")


if __name__ == "__main__":
    check()
