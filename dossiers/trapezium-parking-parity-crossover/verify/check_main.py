"""Independent checks for PROOF_NOTE.md. Only the Python standard library is needed."""
from math import exp, log, isclose
from random import Random

DELTA = 0.25
GAMMA = 0.57721566490153286


def distance(i, j, c):
    return 1.0 if i == j else c


def choices(x, i, j, c):
    result = []
    for k in (-1, 1):
        a, z = distance(i, k, c), x - distance(j, k, c)
        if z > a:
            result.append((k, a, z))
    return result


def check_small_gaps(b):
    c = (1 + b) / 2
    for u in (1e-6, 0.001, 0.05, 0.24999):
        for i in (-1, 1):
            intervals = choices(1 + c + u, i, -i, c)
            assert len(intervals) == 2
            for k, a, z in intervals:
                assert isclose(z - a, u, abs_tol=1e-14)
                for f in (0.03, 0.31, 0.93):
                    v = u * f
                    if abs(v - b) < 1e-13:
                        continue
                    assert not choices(c + u - v, i, -i, c)
                    same = choices(1 + v, k, k, c)
                    if v < b:
                        assert not same
                    else:
                        ((sign, lo, hi),) = same
                        assert sign == -k
                        assert isclose(hi - lo, v - b, abs_tol=1e-14)
                        assert not choices(hi, k, -k, c)


def sample(length, b, rng):
    # Split the full tree without stopping. Mark the same child of each
    # critical gap so that its actual contribution can be counted at jamming.
    c = (1 + b) / 2
    todo = [(length, 1, 1, False)]
    n = defects = marked = 0
    weight = square = 0.0
    while todo:
        x, i, j, flag = todo.pop()
        intervals = choices(x, i, j, c)
        if not intervals:
            if i == j:
                assert x <= 1 + b + 1e-12
                defects += 1
                marked += flag
            continue
        r = rng.random() * sum(z - a for _, a, z in intervals)
        for k, a, z in intervals:
            if r < z - a:
                break
            r -= z - a
        y = a + r
        n += 1
        u = x - (1 + c)
        target = i != j and 0 < u < DELTA
        if target:
            p = min(1.0, b / u)
            weight += p
            square += p * p
        todo.extend([(y, i, k, target and i == k),
                     (x - y, k, j, target and k == j)])
    assert (n + defects) % 2 == 1
    assert 0 <= marked <= defects
    return n, defects, marked, weight, square


def integrate_flux(b):
    # Integrate F and F' in log time, using F ~ 2t^2 at the left endpoint.
    c = (1 + b) / 2
    step = 0.0005
    log_f = log(2) - 40
    flux = 0.0
    for r in range(50000):
        t = exp(-20 + (r + 0.5) * step)
        inc = step * (exp(-2 * t) + exp(-2 * c * t))
        flux += exp(log_f + inc / 2) * inc
        log_f += inc
    prediction = exp(-2 * GAMMA) / (2 * c)
    assert abs(flux - prediction) < 1e-7
    assert abs(exp(log_f) - prediction) < 1e-7


def main():
    rng = Random(271828)
    length, repeats = 400, 800
    for b in (0.0, 0.0001, 0.001, 0.01, 0.05):
        check_small_gaps(b)
        integrate_flux(b)
        rows = [sample(length, b, rng) for _ in range(repeats)]
        n, d, marked, w, v = map(sum, zip(*rows))
        if b == 0:
            assert d == w == 0
        # Diagnostic only. Finite-b ratios need not equal their limit.
        ratio = w / (length * repeats * b * log(1 / b)) if b else 0
        print(f"b={b:g} mean N={n/repeats:.3f} D={d/repeats:.4f} "
              f"marked={marked/repeats:.4f} W={w/repeats:.4f} "
              f"sum p^2={v/repeats:.4f} normalized W={ratio:.4f}")
    print("Geometry, parity and flux checks passed.")


if __name__ == "__main__":
    main()
