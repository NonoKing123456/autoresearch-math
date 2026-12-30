"""Independent continuum sine-Galerkin check for the shrinking-gap theorem.

On (0,2), the functions sin(k*x), k=j*pi/2, are orthonormal. Subtract
the two exterior tails of a whole-line sine wave to obtain its restricted
energy matrix. The integral of exp(-t*x)*sin(k*x) on the interval is
k*(1+sign*exp(-2*t))/(k*k+t*t), sign=(-1)**(j+1). This gives both
matrices without any isolated-interval eigenfunction approximation.

All integrals and matrix entries use only the standard library. SciPy, when
available, speeds up diagonalization. Refinement tests measure the changes
in the splitting and midpoint individually. These finite tests cannot
certify a uniform asymptotic estimate.
"""
from math import ceil, exp, fsum, gamma, log, pi, sin
import os

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

try:
    from scipy.linalg import eigvalsh
except ImportError:
    eigvalsh = None
    from standard_library import eigenvalues


def integral_table(alpha, frequencies, distance, step):
    # Evaluate divided differences of the Stieltjes integral after subtracting
    # its value at k=pi/2. This also makes distance=0 integrable for alpha>=1.
    left = -38 / (1 + alpha)
    right = log(frequencies[-1]) + 38 / (3 - alpha)
    panels = ceil((right - left) / step)
    step = (right - left) / panels
    samples = []
    first_square = frequencies[0] ** 2
    for j in range(panels + 1):
        u = left + j * step
        t = exp(u)
        weight = sin(pi*alpha/2) / pi * step * exp((1+alpha)*u-distance*t)
        if j in (0, panels):
            weight /= 2
        samples.append((t*t, weight, weight / (t*t + first_square)))

    primitive, diagonal = [], []
    for k in frequencies:
        square = k*k
        primitive.append((first_square - square) * fsum(
            w / (square + t2) for t2, _, w in samples))
        diagonal.append(square * fsum(
            w / (square + t2)**2 for t2, w, _ in samples))

    def entry(i, j):
        if i == j:
            return diagonal[i]
        ki, kj = frequencies[i], frequencies[j]
        return ki*kj * (primitive[i]-primitive[j]) / ((kj-ki)*(kj+ki))

    return entry


def shifts(alpha, n, gap, size, step):
    frequencies = [(i+1)*pi/2 for i in range(size)]
    signs = [(-1)**i for i in range(size)]
    whole, reflected, near, mixed, far = [
        integral_table(alpha, frequencies, d, step)
        for d in (0, 2, gap, gap+2, gap+4)]
    interval = [[0.0]*size for _ in range(size)]
    coupling = [[0.0]*size for _ in range(size)]
    for i, (ki, si) in enumerate(zip(frequencies, signs)):
        for j in range(i+1):
            sj = signs[j]
            exterior = (1+si*sj) * (whole(i,j) + si*reflected(i,j))
            interval[i][j] = interval[j][i] = (ki**alpha if i == j else 0) - exterior
            cross = near(i,j) + (si+sj)*mixed(i,j) + si*sj*far(i,j)
            coupling[i][j] = coupling[j][i] = cross

    def spectrum(tau):
        matrix = [[v + tau*w for v,w in zip(row, other)]
                  for row,other in zip(interval, coupling)]
        if eigvalsh is None:
            return eigenvalues(matrix, (n-1,n))
        return eigvalsh(matrix, subset_by_index=(n-1,n))

    even, lam, odd = map(spectrum, (-1,0,1))
    result = []
    c = gamma(1+alpha) * sin(pi*alpha/2) / pi
    for index, e, zero, o in zip((n,n+1), even, lam, odd):
        mu = index*pi/2 - (2-alpha)*pi/8
        split = alpha*c / (mu**2 * gap**(1+alpha))
        mid = alpha*c*c / (2*(1+2*alpha) * mu**(2+alpha) * gap**(1+2*alpha))
        downward, upward = zero-e, o-zero
        assert upward > downward > 0, (index, e, zero, o)
        # Compare roundoff at the energy scale with the smaller observable.
        assert upward-downward > 100 * zero * 2.22e-16
        result.append(((upward + downward)/split, (upward - downward)/(2*mid)))
    return result


def main():
    n = 48 if eigvalsh is not None else 16
    cases = [(0.3, n, log(n)/n), (1.0, n, n**-0.4), (1.8, n, n**-0.4),
             (1.8, 2*n, (2*n)**-0.4),
             (1.0, n//2, 1.0)]
    print("alpha   n      ng   split/theory  midpoint/theory  refinement")
    for alpha, index, gap in cases:
        coarse = shifts(alpha, index, gap, 4*index, 0.22)
        fine = shifts(alpha, index, gap, 8*index, 0.13)
        for j, (old, new) in enumerate(zip(coarse, fine), index):
            change = max(abs(x/y-1) for x,y in zip(old,new))
            print(f"{alpha:5.2f} {j:3} {j*gap:7.3f} {new[0]:14.6f} "
                  f"{new[1]:16.6f} {change:11.3g}")
            assert change < 0.16, (alpha, j, old, new)
            if alpha == 1.8:
                assert all(0.65 < ratio < 1.35 for ratio in new)


if __name__ == "__main__":
    main()
