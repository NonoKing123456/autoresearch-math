"""Numerical checks for PROOF_NOTE.md. Standard library only, no proof by sampling."""

import cmath
import itertools
import math
import random

pi = math.pi


def cross(u, v):
    return u.real * v.imag - u.imag * v.real


def csum(values):
    data = list(values)
    return complex(math.fsum(x.real for x in data), math.fsum(x.imag for x in data))


def hull(columns):
    """Monotone chain, with a representative coordinate at each vertex."""
    ordered = sorted(range(len(columns)), key=lambda j: (columns[j].real, columns[j].imag))

    def chain(indices):
        result = []
        for j in indices:
            while len(result) >= 2:
                u, v = columns[result[-2]], columns[result[-1]]
                if cross(v - u, columns[j] - v) > 0:
                    break
                result.pop()
            result.append(j)
        return result[:-1]

    ring = chain(ordered) + chain(reversed(ordered))
    return list(zip(ring, ring[1:] + ring[:1]))


def signed_sum(edges, signs):
    return csum(z * s for z, s in zip(edges, signs))


class Model:
    def __init__(self, n):
        self.n = n
        self.theta = pi / n
        self.a = 2 * math.sin(self.theta / 2)
        self.b = math.cos(self.theta / 2)
        self.roots = [cmath.rect(1, j * self.theta) for j in range(n)] + [-1]
        self.regular = [(self.roots[1] - 1) * z for z in self.roots[:-1]]
        self.derivatives = []
        for j in range(n):
            d = [0] * n
            d[j] = 1
            self.derivatives.append(self.linear_edges(d))

    def linear_edges(self, d):
        mean = math.fsum(d) / self.n
        extended = d + [d[0]]
        h = 0.0
        dz = []
        for j, (u, v) in enumerate(zip(extended, extended[1:])):
            dz.append(self.roots[j] * complex(-u, h))
            h += self.a / self.b * ((u + v) / 2 - mean)
        dz.append(-dz[0])
        return [v - u for u, v in zip(dz, dz[1:])]

    def columns(self, signs):
        return [signed_sum(row, signs) for row in self.derivatives]

    def evaluate(self, d):
        """Solve (5) by bisection and return chord length and half-boundary."""
        pairs = [((u - v) ** 2, 2 * math.sqrt((1 - u) * (1 - v)))
                 for u, v in zip(d, d[1:] + d[:1])]

        def angles(h):
            return [2 * math.asin(math.sqrt(h * h - x) / y) for x, y in pairs]

        lo, hi = self.a / 2, 1.5 * self.a
        for _ in range(60):
            mid = (lo + hi) / 2
            if mid == lo or mid == hi:
                break
            if math.fsum(angles(mid)) < pi:
                lo = mid
            else:
                hi = mid
        h = (lo + hi) / 2
        psi = 0.0
        vertices = []
        for j, angle in enumerate(angles(h)):
            vertices.append(self.roots[j] * cmath.rect(1 - d[j], psi))
            psi += angle - self.theta
        assert abs(psi) < 1e-13
        vertices.append(-vertices[0])
        edges = [v - u for u, v in zip(vertices, vertices[1:])]
        assert max(abs(abs(w) - h) for w in edges) < 2e-14
        assert all(cross(u, v) > 0 for u, v in zip(edges, edges[1:] + [-edges[0]]))
        return h, edges, vertices[:-1]


def check_disks(n):
    model = Model(n)
    count = 0
    smallest = math.inf
    # Global sign reversal reflects the hull through zero.
    for suffix in itertools.product((1, -1), repeat=n - 1):
        signs = (1,) + suffix
        f0 = signed_sum(model.regular, signs)
        if abs(f0) > 0.25:
            continue
        columns = model.columns(signs)
        assert abs(csum(columns) + f0) < 1e-12
        sides = hull(columns)
        assert len(sides) >= 3
        radius = min(cross(columns[i], columns[j]) / abs(columns[i] - columns[j])
                     for i, j in sides)
        assert n * radius >= 0.5 - 1e-11
        smallest = min(smallest, n * radius)
        count += 1
    assert count > 0
    print(f"n={n:3}  qualifying sign classes={count:5}  min n*inradius={smallest:.6g}")


def check_expansions():
    rng = random.Random(391)
    worst_length = worst_edges = 0.0
    for n in (8, 16, 32, 64, 128, 256):
        model = Model(n)
        for trial in range(36):
            d = [0.0] * n
            for j in rng.sample(range(n), (1, 2, n)[trial % 3]):
                d[j] = rng.uniform(-1, 1)
            s = (0.03 if trial % 2 else 0.1) / n**2
            scale = s / math.fsum(map(abs, d))
            d = [v * scale for v in d]
            h, edges, _ = model.evaluate(d)
            length_error = abs(n * (model.a - h) - model.a * math.fsum(d))
            variation = math.fsum(abs(w - w0 - dw) for w, w0, dw in
                                  zip(edges, model.regular, model.linear_edges(d)))
            worst_length = max(worst_length, length_error / (n * s**2))
            worst_edges = max(worst_edges, variation / (n * s**2))
    print(f"max errors divided by n*s^2  perimeter={worst_length:.6g}  edges={worst_edges:.6g}")
    assert max(worst_length, worst_edges) < 10


def sparse_coordinates(x, columns, sides):
    # Coordinates on the cone over one side of K, as in Lemma 4.
    for i, j in sides:
        u, v = columns[i], columns[j]
        det = cross(u, v)
        assert det > 0
        a, b = cross(x, v) / det, cross(u, x) / det
        if min(a, b) >= -1e-18:
            d = [0.0] * len(columns)
            d[i], d[j] = max(0.0, a), max(0.0, b)
            assert abs(d[i] * u + d[j] * v - x) < 1e-15
            return d
    raise AssertionError("uncovered direction")


def check_repair(n):
    model = Model(n)
    signs = [(-1) ** j.bit_count() for j in range(n)]
    columns = model.columns(signs)
    sides = hull(columns)
    f0 = signed_sum(model.regular, signs)
    product = math.prod(1 - model.roots[1 << r] for r in range(n.bit_length() - 1))
    assert abs(f0 - (model.roots[1] - 1) * product) < 1e-13
    x = -f0
    # Iteration is only an experiment. The proof uses a fixed point theorem.
    for _ in range(30):
        d = sparse_coordinates(x, columns, sides)
        h, edges, vertices = model.evaluate(d)
        residual = signed_sum(edges, signs)
        if abs(residual) < 5e-14:
            break
        x -= residual
    assert abs(residual) < 5e-14
    assert sum(v > 0 for v in d) <= 2
    ordered = sorted((s * w for s, w in zip(signs, edges)), key=cmath.phase)
    polygon = list(itertools.accumulate(ordered, initial=0j))[:-1]
    distances = [abs(u - v) for u, v in itertools.combinations(polygon, 2)]
    diameters = sum(abs(r - 1) < 1e-11 for r in distances)
    assert abs(max(distances) - 1) < 1e-11 and diameters >= n - 2
    # Independently compare support functions of P-P and the constructed Q.
    for j in range(2 * n):
        direction = cmath.rect(1, (j + 0.23) * model.theta)
        proj = [(z * direction.conjugate()).real for z in polygon]
        support = max(abs((z * direction.conjugate()).real) for z in vertices)
        assert abs(max(proj) - min(proj) - support) < 1e-11
    print(f"n={n:3}  closure={abs(residual):.3g}  unit pairs={diameters:3}  "
          f"deficit={n * (model.a - h):.5g}")


if __name__ == "__main__":
    for size in (8, 10, 12, 14, 16):
        check_disks(size)
    check_expansions()
    for size in (32, 64, 128, 256):
        check_repair(size)
