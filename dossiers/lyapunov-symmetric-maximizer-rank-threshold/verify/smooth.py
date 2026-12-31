"""Smooth continuation of the squared norm gap with exact Hessians."""
import argparse
from search import basis, np
from scipy.optimize import minimize

def model(n,r,sign):
    b=basis(n,r,sign)
    u=np.eye(n*r).reshape(n*r,n,r)
    t=u[:,None]@b[None,:,:r]
    t=t+sign*t.transpose(0,1,3,2)
    return t.reshape(n*r,len(b),-1)
def jet(z,t,h):
    p,m,n=t.shape
    f=(z@t.reshape(p,-1)).reshape(m,n)
    w,v=np.linalg.eigh(f@f.T)
    vals=w-w[-1]
    l=np.exp(vals/h)
    value=w[-1]+h*np.log(l.sum())
    l/=l.sum()
    k=np.count_nonzero(l>1e-17)
    x=v[:,-k:]
    u=x.T@t
    g=u@f.T@v+(t@f.T@x).transpose(0,2,1)@v
    a=g[:,np.arange(k),np.arange(m-k,m)]
    grad=a@l[-k:]
    delta=w[-k:,None]-w
    coef=np.divide(l[-k:,None]-l,delta,out=np.broadcast_to(l/h,delta.shape).copy(),where=abs(delta)>1e-16)
    coef[:,:-k]*=2
    coef[np.arange(k),np.arange(m-k,m)]=0
    gg=g.reshape(p,-1)
    hess=(gg*coef.ravel())@gg.T+((a-grad[:,None])*l[-k:])@(a-grad[:,None]).T/h
    hess+=2*(u*l[None,-k:,None]).reshape(p,-1)@u.reshape(p,-1).T
    return value,grad,hess

def solve(n,r,seed,count):
    rng=np.random.default_rng(seed)
    b=model(n,r,1)
    c=model(n,r,-1)
    for it in range(count):
        z=rng.normal(size=n*r)
        z=z/np.linalg.norm(z)
        for h in [0.002,0.00005,1e-6,1e-8,1e-10]:
            def fun(z):
                s,g,H=jet(z,b,h)
                k,d,D=jet(z,c,1e-14)
                p=z@z-1
                return s-k+p*p,g-d+4*p*z,H-D+8*np.outer(z,z)+4*p*np.eye(len(z))
            from functools import lru_cache
            wrap=lru_cache(4)(lambda w: fun(np.asarray(w)))
            res=minimize(lambda z: wrap(tuple(z))[0],z,jac=lambda z:wrap(tuple(z))[1],hess=lambda z:wrap(tuple(z))[2],method='trust-exact',options={'gtol':max(1e-9,h*0.001),'maxiter':80,'initial_trust_radius':0.05})
            z=res.x
            if res.fun<-1e-12:
                print('found',it,h,res.fun,z.tolist(),flush=True)
                return
        print(it,res.fun,np.linalg.svd(z.reshape(n,r),compute_uv=False),flush=True)
if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='run the original 500 starts')
    solve(8,4,0,500 if parser.parse_args().full else 2)

