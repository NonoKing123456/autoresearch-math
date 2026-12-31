"""Test the norm gradients and search rank four in a fixed right frame."""
import argparse
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.optimize import minimize
def basis(n,r,sign):
    i,j=np.triu_indices(n,int(sign<0))
    i,j=i[i<r],j[i<r]
    b=np.zeros((len(i),n,n))
    b[np.arange(len(i)),i,j]=1
    b+=sign*b.transpose(0,2,1).copy()
    return b/np.linalg.norm(b,axis=(1,2))[:,None,None]
def op(u,b,sgn):
    t=u@b[:,:u.shape[1]]
    t+=sgn*t.transpose(0,2,1).copy()
    f=t.reshape(len(b),-1)
    w,v=np.linalg.eigh(f@f.T)
    x=(v[:,-1]@b.reshape(len(b),-1)).reshape(t.shape[1:])
    y=(v[:,-1]@f).reshape(x.shape)
    return w,4*y@x[:,:].T[:,:u.shape[1]],x,y
def search(n,r,seed,count):
    rng=np.random.default_rng(seed)
    b,c=basis(n,r,1),basis(n,r,-1)
    def fun(z,debug=False):
        u=z.reshape(n,r)
        s,ds,x,y=op(u,b,1)
        k,dk,p,q=op(u,c,-1)
        gap=1-k[-1]/s[-1]
        if debug:
            print('relative gaps',gap,1-s[-2]/s[-1],1-k[-2]/k[-1],'singular values', np.linalg.svd(u/np.sqrt(s[-1]),compute_uv=False), 'skew', np.linalg.svd(p,compute_uv=False)[::2],flush=True)
        return gap,((ds*(1-gap)-dk)/s[-1]).ravel()
    for _ in range(count):
        u=rng.normal(size=(n,r))
        res=minimize(fun,u.ravel(),jac=True,method='L-BFGS-B',options=dict(ftol=1.e-16,gtol=1.e-13,maxiter=500,maxcor=30))
        fun(res.x,True)
        if res.fun<-1e-12:
            print(repr(res.x.tolist()),flush=True)
            break
def check_gradients():
    rng = np.random.default_rng(42)
    for n in (7, 8):
        u = rng.normal(size=(n, 4))
        direction = rng.normal(size=u.shape)
        a = np.pad(u, ((0, 0), (0, n-4)))
        for sign in (1, -1):
            b = basis(n, 4, sign)
            w, grad, x, y = op(u, b, sign)
            np.testing.assert_allclose(y, a @ x + x @ a.T, atol=1e-12)
            np.testing.assert_allclose(w[-1], np.sum(y*y), rtol=1e-12)
            assert w[-1] - w[-2] > 1e-5
            h = 1e-5
            plus = op(u + h*direction, b, sign)[0][-1]
            minus = op(u - h*direction, b, sign)[0][-1]
            np.testing.assert_allclose((plus-minus)/(2*h), np.sum(grad*direction),
                                       rtol=1e-7, atol=1e-7)
    print("Both squared-norm gradients checked in orders seven and eight.")

if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--full', action='store_true', help='run the original 500 starts')
    group.add_argument('--count', type=int, default=3, help='number of starts (default 3)')
    args = parser.parse_args()
    if args.count < 1:
        parser.error('--count must be positive')
    check_gradients()
    search(8, 4, 0, 500 if args.full else args.count)
