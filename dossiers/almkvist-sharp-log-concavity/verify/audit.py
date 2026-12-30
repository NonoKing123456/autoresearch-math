"""Audit the shared g table independently, and check the loop count in Section 1."""
from math import factorial
from bounds import Q, g

def table():
    # Bound S=2(cosh(s)-1)/s^2 using a single exact denominator and
    # Horner evaluation. Here s=i/1000 and the final degree is 160.
    common = factorial(162) * 10**480
    coefficients = [2 * (common // (factorial(2*k+2)*10**(6*k))) for k in range(81)]
    for i in range(40001):
        numerator = 0
        for c in reversed(coefficients):
            numerator = numerator*i*i+c
        # After degree 160 each new term is below 1/16 of its predecessor.
        upper = numerator + coefficients[-1]*i**160
        lower_g = g(i)
        assert lower_g*numerator <= Q*(numerator-common)
        assert Q*(upper-common) <= (lower_g+2)*upper
    print("All 40,001 values of g enclosed")

def count():
    checks = 0
    for r in range(2,3901):
        end = 3600 if r<=8 else (1400 if r<=1200 else 100)
        cutoff = 16500 if r<=8 else 5940
        for n in range(21,end+1):
            half = (r-1)*sum_to(n)//2
            checks += (half if n*r < 2400 else min(half,cutoff))-57
    assert checks == 11767053970
    print("Verified the number of individual checks", checks)

def sum_to(n):
    return n*(n+1)//2

if __name__ == "__main__":
    table()
    count()
