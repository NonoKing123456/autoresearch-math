"""Certify the short-product outer integral on groups of consecutive n."""
from bounds import Q,up,gminus,root,Fr

def sinlo(i,P):
    # sin(pi*i/(2P)) >= Taylor through degree 7 at 3.14*i/(2P)
    x=Fr(157*i,100*P)
    return int(Q*(x-x**3/6+x**5/120-x**7/5040)**2)

def test(m,M,grid):
    B=max(60,m//2)
    r=up(2400,M)
    P=M*grid
    # sin^2 and log bounds
    sn=[sinlo(i,P) for i in range(P+1)]
    sn+=sn[-2:0:-1]
    U=[]
    for k in range(1,m+1):
        # for B>=B0 and n<=M need scale using g(4x); combine independent lower bound at B0
        L=gminus(4*k,M)*B*B//(k*k)-up(Q,12)
        R=gminus(r*k,B)*B*B//(k*k)-up(Q,12)
        assert L>0
        U.append((k,4*max(L,R),4*L))
    E=0
    for i in range(grid,P):
        prod=prod2=Q
        rate=0
        for k,w,l in U:
            z=i*k%(2*P)
            s=min(sn[z],sn[(z+k)%(2*P)]) if z+k<2*P else 0
            v=l*s//Q
            rate+=4*v*Q//(Q+4*v)
            prod=prod*(Q+w*s//Q)//Q
            # The second product applies at lambda = 2 and beyond.
            prod2=prod2*(Q+4*v)//Q
            if min(prod,prod2)>10**49 and rate>=3*Q:break
        if rate<3*Q:return ('rate',i,rate/Q)
        E+=(i+1)**2*up(10**32,root(min(prod,prod2)))
    # V<=4n B^2/3
    return up(8*E*32*(4*M*B*B//3+1)*(root((4*M*B*B//3+1)*Q)+1),P**3*10**23)

if __name__=='__main__':
    m=21
    while m<800:
        M=m+m//10
        grid=6
        s=test(m,M,grid)
        print(m,M,grid,s,flush=True)
        assert isinstance(s,int) and s<1_000_000
        m=M+1
