from fractions import Fraction as Q


def require(condition, evidence):
    if not condition:
        print(f"FAIL {evidence}", flush=True)
        raise SystemExit(1)


def total(values):
    return sum(values, Q(0))


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return total(x * y for x, y in zip(a, b))


def affine_gradient(triangle, values):
    e, f = (sub(p, triangle[0]) for p in triangle[1:])
    u, v = (a - values[0] for a in values[1:])
    det = cross(e, f)
    return ((u * f[1] - v * e[1]) / det, (e[0] * v - f[0] * u) / det)


def area(triangle):
    return abs(cross(sub(triangle[1], triangle[0]), sub(triangle[2], triangle[0]))) / 2


def determinant(matrix):
    if not matrix:
        return Q(1)
    return total((-1)**j * x * determinant([row[:j] + row[j+1:] for row in matrix[1:]])
                 for j, x in enumerate(matrix[0]))
