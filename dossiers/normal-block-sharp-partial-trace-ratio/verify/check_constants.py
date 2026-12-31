"""Rational endpoint checks for the uniform proof in PROOF_NOTE.md, Sections 6-9."""
from fractions import Fraction as Q
from math import ceil, comb, factorial

def exp_lower(x):
    return sum(x**j/factorial(j) for j in range(25))

def exp_upper(x):
    return exp_lower(x)+x**25/factorial(25)/(1-x/26)

n = 28
a = Q('.415')
R = Q('2.03e-11')
assert (1+Q(1,n))**10*a < 1 and a**n < R
assert Q('1.41421')**2 < 2 < Q('1.41422')**2
assert 2*a**(n-1) < Q('1e-9')
assert 4*a**(n-1) < Q('.00002')**2
l, h = Q('.41'), Q('.42')
assert -4*(1-3*l*l)/(1+l*l)**3+4*Q('.206')/(1-l)**3 > 2*Q('1.208')
assert Q('1.2')*(2/(1+h*h)-Q('.04')-Q('.0004'))>Q('1.8')
assert (Q('.416')/Q('.414'))**15 < Q('1.11')
assert Q('2.001')/Q('.999')<Q('2.01')
assert 10*n**2*a**(n-2) < Q('.0001')
assert Q('.41420')-Q('.04')/n > Q('.412')
assert Q('.41424')+Q('.04')/n < Q('.416')
assert Q('.04')/Q('.412') < Q('.098')
assert 4*Q('1.208')*Q('.586')/(Q('1.206')*Q('.414')) < 6
assert (1-Q('.414'))*a**(n-1) < Q('.01')*(Q('.5')-a)**2/2
assert 1-1/Q('1.206') > Q(1,6)
assert 1/(2*Q('.412')**2) < 3 and Q('1.11')/Q('.414') < 3
assert (1-Q('.416')**2)/(1+Q('.416')**2) > Q('.70')
assert (1-Q('.412')**2)/(1+Q('.412')**2) < Q('.72')
assert Q('1.104')/Q('.412') < 3 and 2/Q('.414') < 6
assert 2*Q('.0013')/n**2 < 2*Q('.206')/Q('1.206')
assert exp_upper(Q('.098')) < Q('1.104')
assert 1/exp_upper(Q('.098')) > Q('.905')
assert Q('.52')*Q('.905') > a*Q('1.104')
assert Q('.72')+Q('.208')/Q('.70') < Q('.86')*Q('1.2')
assert Q('.3')*Q('.586')**2+Q('.05') < Q(1,6)
assert 20*R*n**2/Q('.039')**2 < Q('.00021')
assert 20/Q('.045')**2 < 10000 and 20/Q('.315')**2+6 < 210
err = []
for k in range(16):
    e = 210*R/Q('.414')**k+Q('.00021')*(Q('.46')/Q('.414'))**k
    e += 10000*R*(Q('.73')/Q('.414'))**k + 3*k*Q('.0000202') + Q('.00011')
    err.append(e)
assert Q('.0000202')**2 > 20*R
assert Q('.00011')**2 > Q('1.11')**2*480*R
assert sum(err) < Q('.025') and max(err[:5]) < Q('.003')
assert 16*(1+2*sum(err)) < 17

def factor(x):
    return (x+Q('.416'))/(1+Q('.416')*x)

def gain(x,lo,hi):
    y = Q('.412')
    assert 2*x*y/(x+y)**2 > lo
    y = Q('.416')
    assert 2*x*y/(1+x*y)**2 < hi
    return sum((lo**j-hi**j)/(2*j) *
               (Q('.999')*Q(comb(2*j,j),2**j)-Q('.003')*2**j)
               for j in range(1,6))

for x,l,h,c in [('.42','.499','.255','.28'),('.45','.49','.27','.20')]:
    x,l,h,c = map(Q,(x,l,h,c))
    assert gain(x,l,h)>c
    assert (1+Q(1,n))**2*factor(x) < 1
    bound = Q('.522')*(factor(x)**(n-1)/exp_lower(16*c)+Q('.416')**(n-1))
    if x == Q('.42'):
        assert bound*n*n/x < Q('.0013')
    else:
        assert bound < Q('.00001')

grid = list(map(Q,['.45','.5','.6','.7','.8','.85','.9','.95','1']))
caps = list(map(Q,['.00031','.002','.011','.045','.088','.165','.30','.54']))
for l,h,cap in zip(grid,grid[1:],caps):
    b = Q('.99')*l*(l-a)**2/((1-l)*(1+l*l))
    assert Q('.53')*factor(h)**(n-1)<cap<b/(1+b)
l = Q('.42')
b = Q('.99')*l*(l-a)**2/((1-l)*(1+l*l))
assert b/(1+b) > Q('.000015')
assert Q('.522')*(1+(Q('.416')/factor(l))**(n-1)) < Q('.53')
assert Q('.52')/(1-Q('.416')**(n-1)) < Q('.522')
assert Q('.99')*Q('.039')**2/(1+Q('.99')*Q('.039')**2/n**2) > Q('.0014')
assert 2*a**(n-1)*n*n < Q('.001')*Q('.039')**2

# Section 7. A single bound on both triangles suffices, even at n=28.
assert 9000*n**2*R < Q('.001')
assert Q('2.001')-2*Q('.905')*(1-Q('20.01')*R)/(1+2*R) < Q('.193')
assert Q('2.001')/(2*(1-2*R)) < Q('1.001')
assert (1+2*R)/(1-2*R) < Q('1.001')
assert Q('.193')*Q('1.001') < Q('.194')
assert Q('1.001')**2 + 4*Q('1.001')*Q('.194') < Q('1.35')**2
assert a*Q('1.35')+Q('.194')*a/(1-a*a) < Q('.66')
assert 3*n*n*Q('.000007')+2*n*Q('.000021') < Q('.02')
assert Q('.000007')**2>Q('2.01')*R
assert Q('.000021')**2>Q('20.01')*R
assert 2*Q('.66')**2 < (Q('.96')-Q('.02'))**2
assert 1-Q('.96') == Q(1,25)

# Section 8. Trace norm and logarithmic Fourier projection.
assert Q('.193') < Q('.44')**2
assert Q('1.001')*(2+Q('.44')) < Q('2.5')
assert 4*a*a*(1+a*a)/(1-a*a)**3 < Q('1.20')**2
assert Q('1.001')*Q('1.20') < Q('1.21')
assert 5*a/(1-a)**2 < 7
assert 2/(1-Q('.416'))**2 < 6
assert 2*a*a/(1-a*a) < Q('.646')**2
assert 98*R**2/(1-a*a) < Q('.001')**2
assert 2*n*R*Q('1.001') < Q('.001') and 5*n*R < 2
assert Q(30,5*n)+3*Q('.646')/n < 2 and 2*Q('.646')/n < 2
assert 7*Q('.999')+2*Q('1.21') < 50*(Q('.999')-Q('1.21')*Q('.647'))

# Section 9. Taylor errors, mixed terms and final absorption.
assert 6*n*R < Q('.1') and 2*Q('1.104') < 3
assert (1-2*R)/(1+2*R)-Q('.86') > Q('.1')
assert Q(3*9,2) < 14
mixed = 6*5*50
assert Q(mixed**2,2) == 1125000 and mixed**2*5 == 11250000
# Use sqrt(28)<6 here. The term n^(7/2)*(.415)^n decreases by the
# ratio test at the top of the file, as do the other three terms.
loss = (1125000*n*R + 11250000*n**5*R**2
        + mixed*n**3*6*R + 14*25*n**3*R)
assert loss < Q('.1')
print("Exact cutoff estimates passed for n >= 28. Loss in Section 9 <",
      ceil(loss*10**6), "millionths.")
