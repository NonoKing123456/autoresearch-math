"""Check Appendix C using exact clipping of ordered convex boundary points."""

from fractions import Fraction as F
from itertools import product


def check(condition, detail):
    if not condition:
        print(f"FAIL {detail}")
        raise SystemExit(1)


def clip(polygon, slack):
    """Keep the closed region where slack >= 0, including low-dimensional cases."""
    if not polygon:
        return []
    result = []
    for start, end in zip(polygon[-1:] + polygon[:-1], polygon):
        initial, final = slack(start), slack(end)
        if initial * final < 0:
            weight = initial / (initial - final)
            result.append(tuple(u + weight * (v - u) for u, v in zip(start, end)))
        if final >= 0:
            result.append(end)
    return list(dict.fromkeys(result))


def make_strip(a, b, bottom_x, top_x, top_y, bottom_p, top_q):
    points = [(bottom_x, F(0)), (top_x, F(0)), (top_x, top_y), (bottom_x, top_y)]
    for form, low, high in (
        (lambda x, y: a * x + y, bottom_p, bottom_p + 1),
        (lambda x, y: x + b * y, F(0), top_q),
    ):
        points = clip(points, lambda point: form(*point) - low)
        points = clip(points, lambda point: high - form(*point))
    return points


def cover_check(polygon, a, b, shifts, label):
    # Explore the complement recursively. At each node clip against the
    # closed exterior of the next chosen facet. A strict witness exists
    # exactly when the mean of the resulting vertices is strict on every
    # selected facet, since each vertex already satisfies all weak bounds.
    copies = [
        (
            lambda z, u=u: u - z[0],
            lambda z, v=v: v - z[1],
            lambda z, u=u, v=v: a * (z[0] - u) + z[1] - v - 1,
            lambda z, u=u, v=v: z[0] - u + b * (z[1] - v) - 1,
        )
        for u, v in shifts
    ]
    for facets in product(*copies):
        outside = polygon
        for facet in facets:
            outside = clip(outside, facet)
        if outside:
            center = tuple(sum(values, F(0)) / len(outside) for values in zip(*outside))
            check(not all(facet(center) > 0 for facet in facets),
                  f"{label} uncovered point {center} for shifts {shifts}")


def third_term_cuts(a, b, B, Y):
    s = a * b
    choices = (F(0), (B + b * Y - 1) / 2, b * (a * B + Y - 1) / (1 + s))
    k = max(choices)
    return k, choices.index(k)


def strong_asymmetry(a, b, B, U, Y, m, mu):
    if m + 1 - Y >= a * B:
        r = max(F(0), (a * U + mu - 1) / (2 * a))
        h = max(F(0), mu - a * r)
        return ("vertical", r > 0, h > 0), ((-B, m - a * r), (r, F(0)), (r, h))
    k, _ = third_term_cuts(a, b, B, Y)
    ell = k / b
    H = max(ell, mu + a * k)
    shifts = (-k, U + b * H - 1, U + (H - 1) / a)
    R = max(shifts)
    return ("cut", shifts.index(R)), ((-B, ell if R == -k else m - a * R),
                                      (R, F(0)), (-k, H))


def asymmetric_sum(a, b, B, Y, m, mu, J):
    d, eps = 1 - Y, 1 - J
    t = min((1 - a) / (1 - a * b), (1 - B) / b + m)
    D = max(F(0), B - (m + d) / a, B + b * Y - 1 - b * m)
    if D <= b * t + eps and mu + a * D <= t:
        return ("overlap", D > b * t), ((F(0), F(0)), (-D, t), (-B, m))
    k, k_index = third_term_cuts(a, b, B, Y)
    heights = (F(0), (k - eps) / b, mu + a * k)
    H = max(heights)
    return ("cut", heights.index(H), k_index, k > eps), ((-B, k / b), (-k, F(0)), (-k, H))


# Each tuple records the printed Appendix C input and the expected active branches.
ROWS = [
    ("B.3", "93 9 3 82 83 1 86", ("vertical", False, True)),
    ("B.3", "95 10 6 62 90 49 91", ("vertical", True, True)),
    ("B.3", "92 13 0 63 80 0 96", ("vertical", False, False)),
    ("B.3", "88 23 17 62 100 4 93", ("cut", 0)),
    ("B.3", "99 20 20 80 100 19 100", ("cut", 2)),
    ("B.5", "49 72 33 62 99 5 84", ("overlap", False)),
    ("B.5", "2 99 59 65 95 0 75", ("overlap", True)),
    ("B.5", "52 81 72 45 92 7 91", ("cut", 1, 1, True)),
    ("B.5", "41 83 77 54 97 5 72", ("cut", 2, 1, True)),
    ("B.5", "52 68 64 36 100 1 100", ("cut", 1, 2, True)),
    ("B.5", "57 73 7081/100 5319/100 100 3 76", ("cut", 2, 1, False)),
    ("B.5", "17 93 91047/1250 82703/1250 89 0 72", ("cut", 0, 1, False)),
    ("B.5", "58 73 630209/10000 489791/10000 97 2 91", ("cut", 2, 2, True)),
    ("B.5", "10 90 70 50 100 0 80", ("cut", 1, 1, True)),
]


def main():
    for index, (section, row, expected) in enumerate(ROWS, start=1):
        label = f"{section} row {index}"
        a, b, B0, U0, Y0, m0, J0 = (F(token) / 100 for token in row.split())
        poly = make_strip(a, b, -B0, U0, Y0, m0, J0)
        check(poly, f"{label} empty strip")
        xs, ys = zip(*poly)
        ps = [a * x + y for x, y in poly]
        qs = [x + b * y for x, y in poly]
        B, U, Y, m, J = -min(xs), max(xs), max(ys), min(ps), max(qs)
        check(0 < a < 1 and 0 < b < 1 and min(ys) == min(qs) == 0
              and max(ps) - m <= 1 and Y <= 1 and J <= 1, f"{label} common hypotheses")
        if section == "B.3":
            check(a * (2 - b) > F(3, 2) and U + B + Y <= 2, f"{label} B.3 hypotheses")
            branch, shifts = strong_asymmetry(a, b, B, U, Y, m, min(m, a + (1 - a*b)*Y - 1))
        else:
            check(b * (2 - a) > 1 and a * b < F(1, 2)
                  and U + B + Y + J <= 3, f"{label} B.5 hypotheses")
            branch, shifts = asymmetric_sum(a, b, B, Y, m, min(m, a*J + (1 - a*b)*Y - 1), J)
        check(branch == expected, f"{label} branch {branch}, expected {expected}")
        cover_check(poly, a, b, shifts, label)
        print(f"{label}: branch {branch}, full strip covered")
    print(f"{len(ROWS)} strips and {len(ROWS) * 64} facet choices checked")
