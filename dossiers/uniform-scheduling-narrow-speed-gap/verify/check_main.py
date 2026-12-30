"""Exact rational checks for PROOF_NOTE.md. Python 3, standard library only."""
from fractions import Fraction as Q
from types import SimpleNamespace
from random import Random


def constants(s, branch=None):
    f = (18*s+16)/(16*s+7)
    g = (100*s+84)/(69*(s+1))
    r = (f, g)[branch] if branch is not None else max(f, g)
    A, B = 1+s-s*r, 1+s-r
    t, C = r-1, s*r-s
    c, b = A-t, C-A
    D = s-r+c
    h, a = D-b, t-D
    k, ell = b-h, h-a
    W = (ell-k)/2
    e, v, z = (2*k-A+b)/3, h/2-a, h/4-a
    assert e-c == ((16*s+7)*r-18*s-16)/3
    assert c-z-7*W/4 == (69*(s+1)*r-100*s-84)/8
    assert B-(r-A) == D and s*r-B == 1-c and C == 1-A
    return SimpleNamespace(**locals())


def table():
    if not __debug__:
        raise RuntimeError("Run verification with assertions enabled (omit -O).")
    bounds = dict(t=(363,364), A=(383,385), C=(615,617), c=(20,22),
                  b=(230,233), D=(351,354), h=(121,122), a=(Q(19,2),12),
                  k=(108,112), ell=(109,112), W=(None,1), e=(20,24), v=(48,51))
    for (a,b,c), i in zip([(15,-13,-21),(179,-151,-258),(36,-31,-51)],
                          [169340,169428,169627]):
        poly = lambda x: a*x*x+b*x+c
        assert poly(Q(i,100000)) < 0 < poly(Q(i+1,100000))
    for branch, (lo,hi) in enumerate([(169340,169429),(169428,169628)]):
        ss = [Q(lo,100000), Q(lo+hi,200000), Q(hi,100000)]
        ds = [(16*s+7,69*(s+1))[branch] for s in ss]
        params = [constants(s,branch) for s in ss]
        # After clearing denominators the identities are of degree at most
        # two, so agreement at three distinct points proves each identity.
        # On the actual speed intervals the root signs above give W > 0.
        for P,d in zip(params,ds):
            s = P.s
            assert d > 0
            assert d*P.W == (15*s*s-13*s-21, -(36*s*s-31*s-51))[branch]
            assert (P.g-P.f)*69*(s+1)*(16*s+7) == 2*(179*s*s-151*s-258)
            assert (P.g*(3*s+10)-8*s-7)*69*(s+1) == -7*(36*s*s-31*s-51)
        # The two parameter identities (1) are checked in constants().
        for name, (l,u) in bounds.items():
            vals = [1000*getattr(P,name) for P in params]
            for bound,sign in ((l,1),(u,-1)):
                if bound is None:
                    continue
                gaps = [sign*(x-bound) for x in vals]
                p,m,q = [g*d for g,d in zip(gaps,ds)]
                assert min(p,q,2*m-(p+q)/2)>0, (name,branch,gaps)
    print("Both rational interval certificates passed.")


def adversary(P):
    """Enumerate both responses at each fork. At leaves check actual loads and partition."""
    s,r,A,B,C,D,t,c,b,h,a,k,ell,W,e,v = (
        getattr(P,i) for i in "s r A B C D t c b h a k ell W e v".split())
    leaves,depth = 0,0

    def play(state, p, left, right):
        x,y,jobs = state
        assert p>0
        left((x+p,y,jobs+(p,)))
        right((x,y+p,jobs+(p,)))

    def end(state, p, q, slow_prefix):
        nonlocal leaves,depth
        x,y,jobs = state
        assert p>0 and q>=0 and x+y+p+q==s+1
        assert slow_prefix+p==1
        sums = {Q(0),x+y}
        total=Q(0)
        for j in jobs:
            total+=j
            sums.update((j,total))
        assert total==x+y
        assert slow_prefix in sums
        for slow in (0,p,q,p+q):
            assert max(x+slow,(y+p+q-slow)/s)>=r
        leaves+=1
        depth=max(depth,len(jobs)+1+int(q>0))

    def terminal_s(state):
        x,y,_=state
        # Here the job s comes first, with the smaller filler on the offline slow bin.
        assert C<=y and x+y<1
        end(state,1-x-y,s,x+y)

    def empty(state):
        x,y,_=state
        assert t<=x<=A and y<=s-r
        end(state,Q(1),s-x-y,0)

    def subset(state):
        x,y,_=state
        assert x==A and y<=D
        end(state,1-c,s-x-y+c,c)

    def one(state):
        x,y,_=state
        assert 0<=x<=h and b+x<=y<=D
        play(state,A-x,subset,terminal_s)

    def two(state):
        x,y,_=state
        assert y+a<=x<=h and 2*x<=y+A-b
        play(state,max(t-x,b+x-y),empty,one)

    def three(state):
        x,y,_=state
        assert 0<=x<=W and k+2*x<=y<=ell
        play(state,h-x,two,one)

    def four(state):
        x,y,_=state
        assert 0<=x<=W and e+2*x<=y<=v+x/2
        play(state,max(k+2*x-y,y+a-x),two,three)

    def five(state):
        x,y,_=state
        assert x==W and y==c-W
        play(state,y+a-x,two,four)

    def first_slow(state):
        x,y,_=state
        play(state,c-x-y,two,five)

    x,y,jobs = Q(0),Q(0),()
    while y<e-c:
        first_slow((W,y,jobs+(W,)))
        y+=W
        jobs+=(W,)
    play((x,y,jobs),c,two,four)
    print("s =",s," initial W jobs =",len(jobs)," leaves =",leaves," max length =",depth)


def simulate(P, jobs, running_sum=False):
    """Run the invariant strategy on a finite input with a known feasible partition."""
    s,r,A,B,C,D,t,c,b,h,a,k,ell,W,e,v = (
        getattr(P,i) for i in "s r A B C D t c b h a k ell W e v".split())
    x=y=Q(0)
    subs={Q(0)}
    remaining=c
    mode="active"
    for p in jobs:
        n=remaining if running_sum else c-max(subs)
        subs |= {u+p for u in subs if u+p<c}
        if p<c:
            remaining=max(Q(0),remaining-p)
        assert remaining<=c-max(subs)
        nn=remaining if running_sum else c-max(subs)
        X,Y=x+p,y+p
        assert nn+p>=n
        if mode=="slow":
            x=X
        elif mode=="fast":
            y=Y
        elif mode=="large":
            assert X<=r
            if Y>s*r:
                x=X
                mode="fast"
            else:
                y=Y
                if y>=B:
                    mode="slow"
        elif A<=X<=r:
            x=X
            mode="fast"
        elif X>r:
            assert Y<=s*r
            y=Y
            mode="slow" if y>=B else "large"
        elif y>=D:
            x=X
        elif x>t or x>=h or y+n>=D:
            if Y<=C:
                y=Y
            else:
                assert x<=t and y+n>=D and p>=c
                x=X
        else:
            core = x>=W and x<=y+a+n and y<=b+x
            advanced = 2*x>=y+A-b
            high = x<W and y+n>=ell and y<=b+x
            mid = x<W and y+n>=v+x/2 and y<=k+2*x
            low = x<W and y<=e+2*x and (y==0 or y>=c+W-a)
            assert core or advanced or high or mid or low, (P,x,y,n)
            if X>t:
                y=Y
            elif X>=h or advanced:
                x=X
            elif core or high:
                if Y<=b+x:
                    y=Y
                else:
                    x=X
            elif mid:
                if X<W:
                    if Y<=k+2*x:
                        y=Y
                    else:
                        x=X
                elif X<=y+a+nn:
                    x=X
                else:
                    y=Y
            else:
                if X<W or X<=y+a+nn or 2*X>=y+A-b:
                    x=X
                else:
                    y=Y
        assert x<=r and y<=s*r
        if mode=="active":
            assert x<A and y<=C
            if x>t:
                assert all(not (r+y-s<u<x-t) for u in subs)


def random_inputs():
    rng=Random(708)
    for i in range(1200):
        P=constants(Q(rng.randrange(169341,169628),100000))
        jobs=[]
        for cap in (1,P.s):
            points=[0]+sorted(rng.randrange(1,10000) for _ in range(rng.randrange(1,10)))+[10000]
            jobs.extend(cap*Q(y-x,10000) for x,y in zip(points,points[1:]) if x<y)
        rng.shuffle(jobs)
        for running_sum in (False,True):
            simulate(P,jobs,running_sum)
            simulate(P,sorted(jobs),running_sum)
    print("Both strategies passed on 2400 feasible inputs each.")


if __name__=="__main__":
    table()
    for speed in [169341,169428,169429,169450,169500,169550,169600,169625]:
        adversary(constants(Q(speed,100000)))
    random_inputs()
