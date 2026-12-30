"""Certify (13) and the two long-product outer integrals."""
from bounds import Q,up,gminus,gplus,root,Fr
def long():
    # r, L minimal, lower and upper nt in hundredths
    cases=[]
    for r in range(2,10):
        for i in range(200,801,10):
            L=60 if r==9 else max(100,240000//(r*(i+10)) if i<800 else 0)
            W=sum(gminus(r*j,1000)-gplus(j+1+up(1000,L),1000) for j in range(10*i))//1000
            P=min(990,2*(i+10))
            if W*L<80*Q or (157*6*1000)**2*L*W**3 < (P*23**3)**2*Q**3 or (i>=400 and W<11*Q//10):
                raise ValueError("fail",r,i,L,W/Q,P/100/(W/Q)**1.5/L**.5)
            cases.append((r,i,L,W))
    print("B",min(L*W/Q for r,i,L,W in cases))
    print("phase",max(min(990,2*(i+10))/100/(W/Q)**1.5/L**.5 for r,i,L,W in cases))

if __name__=='__main__':long()
def expneg(x):
    # upper bound e^-x times 10^30, via (1+x/1024)^-1024
    p=10**30
    y=p+x*p//(1024*Q)
    for i in range(10):y=min(10**65,y*y//p)
    return up(p*p,y)

def middle(r,L,b):
    # z=theta L, 0.4 to pi, z step 1/100
    a=[]
    for i in range(b*200):
        v=max(0,gminus(r*i,200)-gplus((i+1)*L+200,200*L))
        a.append((v,up(Q*((i+1)*L+200),200*L)))
    total=0
    worst=10**20
    for j in range(40,315):
        S=0
        for v,h in a:
            y=up((h*(j+1))**2,40000*Q)
            if y>=10*Q:break
            t=max(0,Q-up(y,6)+y*y//(120*Q)-up(y**3,5040*Q*Q))
            f=j*j*v*t*t//(10000*Q**2)
            S+=f*Q//(2*Q+f)
        e=S*L//200
        worst=min(worst,e)
        assert e>2*Q
        total+=(j+1)**2*expneg(e)
    U=up(total*6*L*(root(L*Q)+1),10**36)
    assert U<40000000
    print("middle",r,L,b,worst/Q,U/Q)
if __name__=='__main__':
    for c in [(2,100,6),(2,200,4),(2,300,2),(3,100,4),(3,150,2),(5,100,2),(9,60,2)]:middle(*c)
def far(r,L,b):
    s=0
    prev=0
    for i in range(100*b,40,-1):
        # lower log(1+4u) via atanh expansion
        y=40000*(gminus(r*i,100)-gplus(i,100))//(i*i)
        z=y*Q//(2*Q+y)
        w=y if r==2 else 2*sum(z**j//(j*Q**(j-1)) for j in range(1,16,2))
        w=max(w,prev)
        u=i*Q//100
        h=up(Q,2*L)
        a=max(0,u//2-h-max(up(162*(u+h),1000),up(506*(Q-u+h),1000)))
        s+=(w-prev)*a//(2*Q)
        prev=w
    err=up(38*L**4*(root(L*Q)+1)*expneg(L*s),10**30)
    print("far",r,L,b,s/Q,err/Q)
    assert s*L>5*Q and err<10**7
if __name__=='__main__':
    for c in [(2,100,5),(2,150,2),(3,100,2),(9,60,2)]:far(*c)
