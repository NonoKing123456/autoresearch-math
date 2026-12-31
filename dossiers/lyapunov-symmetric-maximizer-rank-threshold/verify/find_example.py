"""Search for small integer examples with a fixed rank-five projection."""
import argparse
from search import basis,np,minimize
def seed(n):
    t=0.01
    w=np.array([1,0,0,0,-1])
    v=np.array([1,0,0,0,1-t])/np.sqrt(1-t)
    u=np.array([0,0,0,np.sqrt(1-t),0])
    H=np.diag([3-2*t,1,1+3*t,1,2])
    if n==6:
        H-=np.outer(w,w)
    T=np.linalg.inv(np.linalg.cholesky(2*H)).T
    C=np.zeros((5,5))
    C[1,0]=C[3,0]=C[3,4]=1
    C[2,1]=1+2*t
    C[2,3]=t
    return np.block([[T.T@C@T,T.T@np.stack([v,w][:n-5]).T],[np.stack([u,w][:n-5])@T,np.zeros((n-5,n-5))]])
def run(n,tries):
    rng=np.random.default_rng(42)
    a=np.diag([1]*5+[0]*(n-5))
    b,c=basis(n,5,1),basis(n,5,-1)
    def val(B,b,sgn):
        f=B@b@a
        f=(f+sgn*f.transpose(0,2,1)).reshape(len(b),-1)
        w,v=np.linalg.eigh(f@f.T)
        x=(v[:,-1]@b.reshape(len(b),-1)).reshape(n,n)
        y=(v[:,-1]@f).reshape(n,n)
        return w[-1],4*y@a@x.T
    z=seed(n)
    mask=np.abs(z)>1e-10
    def fun(p):
        B=np.zeros((n,n))
        B[mask]=p
        s,ds=val(B,b,1)
        k,dk=val(B,c,-1)
        return 1-k/s, ((k/s*ds-dk)/s)[mask]
    print(n,fun(z[mask])[0],flush=True)
    best=0
    for it in range(tries):
        if it==5:mask[:]=True
        p=z[mask]+rng.normal(size=mask.sum())*(0 if it==0 else .03)
        res=minimize(fun,p,method='BFGS',jac=True,options={'gtol':1e-11,'maxiter':600})
        if res.fun<best-1.e-10:
            best=res.fun
            print('best',it,best,flush=True)
            z[mask]=res.x
            z/=np.max(np.abs(z))
            for scale in np.arange(1,501,.1):
                y=np.rint(z*scale).astype(int)
                s,ds=val(y,b,1)
                k,dk=val(y,c,-1)
                if k>s+1e-8:
                    print(scale,s,k,y,flush=True)
                    break
if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='run the original 4 and 80 trials')
    full = parser.parse_args().full
    run(7,4 if full else 1)
    run(6,80 if full else 2)
