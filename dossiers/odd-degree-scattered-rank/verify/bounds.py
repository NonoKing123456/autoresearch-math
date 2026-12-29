from fractions import Fraction as F
from math import ceil, comb, factorial, prod


def require(condition, message):
    if not condition:
        print("FAIL", message)
        raise SystemExit(1)


def total(values):
    return sum(values, F(0))


def cubic(x):
    return 1 - x + x**2 / 2 - x**3 / 6


def planes(q, n, d):
    return prod(F(q**n - q**i, q**d - q**i) for i in range(d))


def rank_two():
    for q, m, c, g, j, caps in (
        (5, 5, F(4, 3), F(4, 3), F(5, 4), (3, 22, 3, 78, 1)),
        (4, 6, F(64, 45), F(3, 2), F(4, 3), (2, 12, 2, 31, 1)),
    ):
        x = F(q)
        require(c >= 1 / ((1-1/x)*(1-x**-2)) and g >= 1 / (1-1/(x-1))
                and j >= 1 / (1-1/x), f"Gaussian constants q={q}")
        Q = x**m
        k = m + 2
        e = F(101, 100)
        require(1 + Q**-1 + Q**-2 < e, f"one-line multiplicity q={q}")
        dimension_counts = dict((d, d*(k-d)+3*2*(d-2)-2*m*(d-1))
                                for d in (3, 4, 5))
        v = j*(1+1/x)
        errors = (
            c*c/2 * (v*x**(1-m) + Q**-2),
            g*c**3*e/6 * total(x**i for i in dimension_counts.values()),
            c*c*v*e/2 * x**(1-m),
            c*c/6 * (j*j*x**(3-m) + x**4/(Q-x)),
            j*x**(1-2*m),
        )
        require(all(a <= F(b, 1000) for a, b in zip(errors, caps)), f"endpoint deductions q={q}")
        margin = cubic(c) - F(sum(caps), 1000)
        require(margin > 0, f"rank m+2 endpoint q={q}")
        print(f"rank m+2 q>={q}, m>={m}: lower bound >={margin}")
    q, m, k = 4, 5, 7
    Q = q**m
    N = planes(q, k, 2)
    disjoint = {i: q**(2*i)*planes(q, k-i, 2) for i in (2,3,4)}
    a = F((Q**3-1)*(Q-q), Q**6)
    r = {d: F((Q**2+Q+1)*(Q**d-1), Q**(3*d)) for d in (3,4,5)}
    one = total(planes(q,k,d)*prod(planes(q,d,2)-i for i in range(3))*r[d] for d in r)
    two = 3*N*(N-1-disjoint[2])*disjoint[3]*r[3]*a
    three = N*disjoint[2]*a**2*(
        (planes(q,4,1)-2*planes(q,2,1)) * q**3 * planes(q,k-4,1)/Q**2
        + F((q*q-1)*(q*q-q),Q-q))
    deductions = (N*a, N*disjoint[2]*a*a/2,
                  (N*disjoint[2]*disjoint[4]*a**3+one+two+three)/6,
                  planes(q,k,1)/Q**3)
    u, v, w, x = deductions
    require(u < F(1417,1000) and v > F(998,1000) and w < F(562,1000) and x < F(1,1000),
            "rank m+2 corner estimates")
    require(1-u+v-w-x > F(18,1000), "rank m+2 corner margin")
    print("rank m+2 q=4, m=5: lower bound >18/1000")


def weighted(q_int, m, r, h, starts, margin, sharp):
    q, t = F(q_int), 3
    mu = q**(2*t-4)/((1-q**-1)*(1-q**-2))
    roots = [1] + [x+i for x in starts for i in (0,1)] + list(range(r,r+h))
    L = len(roots)
    polynomial = [F(prod(u-x for u in roots),prod(roots)) for x in range(r+L+1)]
    grid = [polynomial]
    for _ in range(L):
        row = grid[-1]
        grid.append([b-a for a,b in zip(row,row[1:])])
    grid.append([F(0)]*(r+1))
    require(2*L <= m+t and polynomial[0] == 1 and max(polynomial[1:r]) <= 0
            and max(row[r] for row in grid) <= 0, f"truncation signs q={q}, m={m}")
    w = [row[0] for row in grid]
    d = [mu**j/factorial(j) for j in range(L+1)]
    shift = mu*(q**-t + q**(1-t) + 1 + q)*q**-m * total(abs(w[j])*d[j-1] for j in range(1,L+1))
    errors = F(0)
    for j in range(1,L+1):
        if sharp:
            correction = max(0, -min(grid[j+1][:r]))
            if j < r:
                correction += max(0, max(grid[j-a][a] for a in range(j)))
            direct = 2*q**(2*j-m-t)/(q-1)+2*q**(t-2*m)
            g = mu/q**(2*t-4)
            collision = (q**(2*j+t-1-m)/(q-1)**2 + 6*g*q**(4*j-4-2*m)
                         + g*j*(j-1)*q**(4-m))
            weight = max(w[j],0)
        else:
            correction = total(comb(r-1,i)*max(0,-w[j+1+i]) for i in range(min(r,L-j)))
            if j < r:
                correction += total(comb(r-1,i)*max(0,w[j-i]) for i in range(j+1))
            direct = 4*j*q**(2*j-m-t)+2*q**(t-2*m)
            collision = q**(2*j+t-1-m)+q**(4*j+1-2*m)+4*j*j*q**(4-m)
            weight = abs(w[j])
        errors += d[j]*(weight*direct+correction*collision)
    lower = total(a*b for a,b in zip(w,d)) - shift - q**(t-2*m) - errors
    require(lower > margin, f"weighted q={q}, m={m}, sign={lower > 0}, scaled floor={lower // margin}")
    print(f"weighted q={q}, m={m}, L={L}: lower bound >{margin}")


def log_bounds(x):
    y = x
    scaling = 0
    while y < 1:
        y *= 2
        scaling -= 1
    while y > 2:
        y /= 2
        scaling += 1

    def series(u):
        v = (u-1)/(u+1)
        lower = total(2*v**(2*i+1)/(2*i+1) for i in range(25))
        return lower, lower+2*v**51/(51*(1-v*v))

    low, high = series(y)
    two_low, two_high = series(F(2))
    bounds = sorted((scaling*two_low, scaling*two_high))
    return low+bounds[0], high+bounds[1]


def times_log(interval):
    low, high = interval
    require(low*high > 0, "log interval avoids zero")
    a, b = sorted((abs(low),abs(high)))
    log_low, log_high = log_bounds(a)[0], log_bounds(b)[1]
    values = [x*y for x in interval for y in (log_low,log_high)]
    return min(values), max(values)


def root_blocks():
    a, r, v = F(27,20),F(37,20),F(17,5)
    def critical(z):
        return z*z-(a+v+1)*z+a*v+r
    for low, high, start, end in ((1523,1524,a,r),(4226,4227,v,F(10))):
        z0,z1 = F(low,1000),F(high,1000)
        require(start < z0 < z1 < end and critical(z0)*critical(z1) < 0, "critical point isolation")
        bound = z1
        for sign, left, right in (
            (-1,z0-a,z1-a),(-1,a,a),(1,v-z1,v-z0),(-1,r-z1,r-z0),(-1,v,v),(1,r,r),
        ):
            l,u = times_log((left,right))
            bound += u if sign > 0 else -l
        require(bound < F(-1,100), "root-block exponent fails")
        print(f"root-block maximum on [{start}, {end}] < -1/100, critical point in [{z0}, {z1}]")
    require(F(1,10)*F(5,4)*F(5,3) < F(1,2), "root-block tail")


def uniform():
    e_high = total(F(1,factorial(i)) for i in range(6)) + F(1,720)/(1-F(1,7))
    require(F(5,2) < total(F(1,factorial(i)) for i in range(4)) < e_high < F(87,32) < F(11,4),
            "exponential bounds")
    require(F(11,4)**2 < 8 and F(11,16)**4 < F(1,4), "binary Taylor constants")
    require(F(3,4)**2+F(3,8)**2 < 1 and 16*2-4 <= 2**5 and 4*7**2 <= 2**10,
            "binary uniform endpoints")
    require(87**23*5**18 < 18**18*32**23, "uniform Taylor remainder")
    q = F(3)
    require(F(16,5)*(2*q**-4/(q-1)+q**-1/(q-1)**2+12*q**-8) < F(1,3),
            "uniform geometric sum")
    require(q**-4+3*q**-26 < F(1,20) and q**-5+3*q**-34 < F(1,20)
            and F(2,5)+F(1,3)+F(1,20) < 1, "uniform error budgets")
    print("uniform thresholds: binary 14B and q>=3 ceiling-bound constants verified")


def split_and_cover():
    q = F(4)
    r = q**3
    Q = r**3
    C = (1+r**-1+r**-2+r**-3)*(1+r**-1+r**-2)**3
    require(F(5,59)<F(17,200) and F(64,59)**3 < F(4,3), "degree-nine mean")
    require(r**4 / ((r*r+1)*(r*r+r+1))*(1-3*(r+1)/Q)>F(97,100), "degree-nine second moment")
    require(C<F(11,10) and C*(1+q**-2+q**-4)**3<F(4,3), "degree-nine support count")
    require(F(11,10)*((1+q**-1+q**-2)**3/q**3+(1+q**-1+q**-2)/q)<F(1,2),
            "degree-nine proportional determinant constant")
    s = F(97,100)
    require(F(4,3)+35/Q+9/q**3+F(16,3)+F(1,2)<8 and s*s/(8+2*s)>F(9,100)
            and 8/r**2+4/Q<F(1,500), "degree-nine positive probability")
    q = F(2)
    require(all(x<F(1,24) for x in (9/(6*q**6),
            (50*q**6+15+9*q**-6)/(6*q**15),(4+2*q**3)/q**12)), "split error budget")
    require(cubic(F(32,21))>F(1,24)>F(3,2**9) and F(243,208)<F(6,5)
            and cubic(F(6,5))>F(1,9), "split positivity")
    require(29*2*24**5+3<2**29 and 3*2*24**5<2**29, "binary specialization budget")
    print("degree nine, split auxiliary fields and binary specialization: numerical margins verified")


if __name__ == "__main__":
    rank_two()
    weighted(2,63,18,14,[3,6,7,11],F(1,2000000),True)
    weighted(3,83,18,26,[3,5,8,12],F(2,10**8),False)
    weighted(4,123,33,32,[3,5,8,11,14,18,31,31,31,31,31],F(1,10**11),False)
    weighted(4,111,37,30,[3,5,8,11,14,16,19,22,26],F(1,10**12),True)
    weighted(5,161,46,48,[3,6,6,10,12,16,17,20,24,27,31,35],F(1,10**16),True)
    root_blocks()
    uniform()
    split_and_cover()
