"""Independent finite checks for PROOF_NOTE.md. Run with Python 3, no dependencies."""
from fractions import Fraction as Q
from itertools import permutations
from math import ceil, comb, exp, factorial, log, log1p, pi, prod


def check_graph(a, b, neighbors):
    """Count permutations by location and rank of the last W vertex."""
    n = a + b
    U, W = range(a), range(a, n)
    deg = list(map(len, neighbors))
    d = min(deg)
    counts = {v: [0] * (a + 1) for v in W}
    for order in permutations(range(n)):
        rank = [0] * n
        for i, x in enumerate(order):
            rank[x] = i
        peaks = [x for x in range(n) if all(rank[x] > rank[y] for y in neighbors[x])]
        if any(x >= a for x in peaks):
            continue
        v = max(W, key=rank.__getitem__)
        counts[v][n - 1 - rank[v]] += 2 ** len(peaks)
    for u in (Q(0), Q(1, 17), Q(1, 4), Q(1, 2), Q(6, 7)):
        t = 1 - u
        # The maximum W label has rank n-j from the bottom (one-based).
        # It is <= t iff at most j of all n uniform labels are above t.
        cutoff = Q(0)
        exact = {}
        for v in W:
            exact[v] = Q(0)
            for j, count in enumerate(counts[v]):
                cutoff += Q(count, factorial(n)) * sum(
                    comb(n, i) * u**i * t**(n-i) for i in range(j+1)
                )
                # At fixed maximum, integrate the two ordered simplices.
                exact[v] += (count * u**j * t**(n-1-j)
                             / (factorial(j) * factorial(n-1-j)))
        r = t / (1 + u)
        rho = r * (d+2) / (d+1+r)
        alpha = [1 + r / (k+1) for k in deg]
        base = (1+u)**a * t**b * prod(1 - rho**deg[y]/(deg[y]+1) for y in W)
        for mask in range(1 << a):
            R = {x for x in U if mask >> x & 1}
            D = base * prod(alpha[x] for x in R)
            assert cutoff >= D, (neighbors, u, R, cutoff, D)
            for v in W:
                bound = D / t * (1 - rho**deg[v]) / prod(
                    alpha[x] for x in R.intersection(neighbors[v])
                )
                assert exact[v] >= bound, (neighbors, u, R, v, exact[v], bound)


def small_graphs():
    checked = 0
    for a in range(1, 4):
        for b in range(1, 4):
            for mask in range(1 << (a*b)):
                adj = [set() for _ in range(a+b)]
                for i in range(a*b):
                    if mask >> i & 1:
                        x, y = divmod(i, b)
                        adj[x].add(a+y)
                        adj[a+y].add(x)
                if all(adj):
                    check_graph(a, b, adj)
                    checked += 1
    print(f"Exact checks passed for {checked} ordered labelled bipartite graphs.")


def g(d, k, u):
    r = (1-u)/(1+u)
    log_rho = log1p(-2*u/(1+u+(1-u)/(d+1)))
    return log1p(r/(k+1)) + log1p(-exp(k*log_rho)/(k+1))


def degrees():
    worst = 0.0
    for d in (20, 32, 100, 500, 1000, 10000):
        K = ceil(20*d*d*log(d))
        for k in [*range(d, 4*d+1), 5*d, d*d, K, K+1, 25*d**4]:
            assert g(d, k, d**-2) >= min(d**-2, 1/k)/16
            for i in range(8, 25):
                u = i/(32*d*d)
                value = g(d, k, u)
                if k >= 4*d:
                    assert value >= 0
                else:
                    worst = max(worst, (2*u - d**-2 - value)*d**3)
    print(f"Sampled degree inequalities passed. Largest scaled shortfall {worst:.6f}.")
    assert worst < 32


def construction():
    eps = 0.25
    print("d, log of Gaussian upper bound on P, limiting value")
    for d in (100, 1000, 10000, 100000, 1000000):
        L = 4*log(d) + log(log(d)) + log(8*pi)
        ell = ceil(d*d*(L + eps))
        m = 2*d*d*ell
        upper = (log(pi*m*m/(m-1)) - 2*ell/(d+1)**2
                 + (2*ell+1)**2/(2*(m-1)))
        print(d, f"{upper:.8f}", -eps)
        if d >= 10000:
            assert upper < 0


if __name__ == "__main__":
    small_graphs()
    degrees()
    construction()
