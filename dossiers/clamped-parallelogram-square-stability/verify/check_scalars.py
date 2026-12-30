"""Independent rational checks on the scalar estimates. Run with Python 3."""
from fractions import Fraction as F
from math import comb


def integral_of_square(p):
    return sum(F(a*b, (i+k+1)*(j+l+1)) for (i, j), a in p.items()
               for (k, l), b in p.items())


def trial(matrix):
    # Expand [x(1-x)]^i [y(1-y)]^j directly on [0,1]^2.
    p, lap = {}, {}
    for i, row in enumerate(matrix, 2):
        for j, a in enumerate(row, 2):
            for r in range(i+1):
                for s in range(j+1):
                    key = (i+r, j+s)
                    p[key] = p.get(key, 0) + a*comb(i, r)*comb(j, s)*(-1)**(r+s)
    for (i, j), a in p.items():
        lap[i-2, j] = lap.get((i-2, j), 0) + i*(i-1)*a
        lap[i, j-2] = lap.get((i, j-2), 0) + j*(j-1)*a
    mean = sum(F(a, (i+1)*(j+1)) for (i, j), a in p.items())
    return integral_of_square(p), integral_of_square(lap), mean


def check():
    pi_low = F(314159, 100000)
    assert 16*sum(F((-1)**k, (2*k+1)*5**(2*k+1)) for k in range(4))-F(4,239) > pi_low
    assert (2*pi_low)**4 > F('1558.54') and pi_low**4 > 97
    assert 2*sum(F(1,1558*n**4-500) for n in range(1,9))+F(2,4500*8**3) < F(1,500)
    assert sum(F(n*n,1558*n**4-3700) for n in range(2,9))+F(1,1500*8) < F(1,3700-1558)
    assert trial([[630]]) == (1,1296,F('0.7'))
    mass, energy, _ = trial([[1,72,-134],[72,-594,1170],[-134,1170,-2428]])
    assert mass == F(175786943,670166897400) and energy == F(355048756,1045269225)
    assert energy < 1295*mass
    assert F(2,9700-1295) < F(1,60)**2
    assert F('.999')**2 < 1-F(1,60)**2
    assert F('.999')*F('.7')-F(1,60) > F('.68')
    assert 144*F('.68')**2 > F('66.5')
    for gap, reserve in ((9700,'.74'), (10504,'.75'), (2425,'.34')):
        assert F('.91')-F(1295,gap)-F('.03') > F(reserve)
    assert 1295*F('.045')**2 / F('.03') < 88
    assert 2*1294-590-32-88-404/F('.74') > 0
    assert 1294+590-32-88-16*81/F('.75') > 0
    assert 2*F(2,64)**2 < F('.045')**2
    assert F(1,4)**2 + F(5,8)**2 < F('.675')**2
    assert 1558*F('.325')**2*81 > 1295
    assert 1558*(F('.75')-F('2.5')/128)**2-F(1295,128**4) > 700
    for radius, ratio in (('.42',F(1,2)), ('.675',F(1,8)/F('.42'))):
        assert ratio**2*(F(895,2)+F(1295,4)/(1-F(radius))**2) < 368
    p = F('1.28')
    assert 500*(p**2+p**-2)+194 > 1295+32*(p**2-1)
    assert 468 > 500*p**-4
    assert (p**2-1)/(p**2+1) < F(1,4) and 1-p**-2 < F(5,8)**2
    print("All scalar checks passed.")


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Run without -O to enable assertions")
    check()
