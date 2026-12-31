"""Check Section 5 with integer arithmetic, including open interval endpoints."""
from math import comb


def check(m, a, b):
    """For p = a/b, scale all binomial probabilities by b**m."""
    total = b**m
    mass = [comb(m, k) * a**k * (b-a)**(m-k) for k in range(m+1)]
    distance_sq = [(b*k-a*m)**2 for k in range(m+1)]
    inside = [n for n, d in zip(mass, distance_sq) if d < m*b*b]
    assert sum(mass) == total
    assert 4*sum(inside) >= 3*total
    assert len(inside)**2 <= 9*m
    # Half of the largest jump in the interval is at least 1/(8 sqrt(m)).
    assert 16*m*max(inside)**2 >= total**2
    return m*b*b in distance_sq


if __name__ == "__main__":
    sizes = [*range(1, 81), 100, 121, 256, 625]
    probabilities = [(1, 2), (1, 3), (4, 5), (1, 1000), (999, 1000)]
    boundary = [check(m, a, b) for m in sizes for a, b in probabilities]
    assert any(boundary)
    print(f"{len(boundary)} exact checks passed, including {sum(boundary)} "
          "cases with an atom on the boundary.")
