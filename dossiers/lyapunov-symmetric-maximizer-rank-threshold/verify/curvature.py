"""Seek negative gap curvature at ties between two rank-two blocks."""
import argparse
from smooth import model,jet,np
from search import basis,op
def run(count):
    rng=np.random.default_rng(42)
    masks=np.arange(8)%4>=2
    mask=(masks[:,None]!=(np.arange(4)>=2)).ravel()
    b,c=model(8,4,1),model(8,4,-1)
    sub=basis(4,2,1)
    def sample():
        u=rng.normal(size=(4,2))
        u[:2]=u[:2]-np.eye(2)*np.trace(u[:2])/2
        return u/np.sqrt(op(u,sub,1)[0][-1])
    j=0
    for i in range(count):
        u=np.zeros((8,4))
        u[masks,2:]=sample()
        u[~masks,:2]=sample()
        z=u.ravel()
        f=(z@b.reshape(32,-1)).reshape(26,64)
        if np.linalg.eigvalsh(f@f.T)[-1]<1.00001:continue
        s,_,H=jet(z,b,1e-10)
        k,_,D=jet(z,c,1e-10)
        if abs(s-k)>1e-10:continue
        j+=1
        w,v=np.linalg.eigh((H-D)[mask][:,mask])
        if j<5 or j%100==0:print(i,j,w,flush=True)
        if w[0]<-1e-7:
            print('candidate',z.tolist(),w,v[:,0].tolist(),flush=True)
            return
    print(i,j)
if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='run the original 30000 trials')
    run(30000 if parser.parse_args().full else 250)
