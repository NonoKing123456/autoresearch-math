"""Rigorous one-dimensional quadrature for (7) and the intermediate tails."""
from bounds import Q,up,root,Fr
from long import expneg
def center():
    m=1000
    s=0
    for i in range(2300):
        x=Fr(i+1,m)
        y=Fr(157,100)*(10*x/23)**3
        c=max(0,1-y*y/2+y**4/24-y**6/720)
        s+=int(Q*c*(1-x*x/12)**6)*(3*i*i+3*i+1)
    print("central",s*.999/(3*Q*m**3))
    assert 999*s>780*3*Q*m**3

def short_tail(H,a):
    # x from 2.3 to 25.  Integrate x^2 exactly on each cell.
    s=0
    m=1000
    for i in range(2300,25*m):
        l=max(405*Q//1000,Q-up(Q*a*a*(i+1)**2,120000*m*m))
        u=Q+l*i*i//(m*m*H)
        w=Q
        for _ in range(H):
            w=w*u//Q
        s+=(3*i*i+3*i+1)*up(Q*Q,root(w))
    # beyond 25 use pure power
    p=405*Q*25**2//(1000*H)
    w=Q
    for _ in range(H):w=w*p//Q
    tail=up(25**3*Q*Q,(H-3)*root(w))
    val=up(s,3*m**3)+tail
    print("short tail",H,a,val/Q)
    assert val<730000000

def long_tail():
    m=1000
    s=0
    for i in range(2300,12*m):
        z2=min(16*Q//100,up((i+1)**2*Q,80*m*m))
        e=i*i*(12*Q-25*z2)*Q//(12*m*m*(2*Q+z2))
        s+=(3*i*i+3*i+1)*expneg(e)
    print("long tail",s/(3*m**3*10**30))
    assert s<620000000*3*m**3*10**21

if __name__=='__main__':
    center()
    for c in [(11,17),(12,21),(15,25),(20,27),(23,28),(36,30),(40,32)]:short_tail(*c)
    long_tail()
