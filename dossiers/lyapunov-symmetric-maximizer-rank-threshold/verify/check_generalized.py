"""Exact generalized Lyapunov certificate using only Python integers."""
N = 6
B = ((0, 0, 0, 0, 0, 2),
     (2, 0, 0, 0,-3, 0),
     (0, 3, 0, 1, 0, 0),
     (2, 0, 0, 0, 2, 0),
     (0, 0, 0, 0, 0, 3),
     (0, 0, 0, 4, 0, 0))

def basis(sign):
    for i in range(N):
        for j in range(i + (sign == -1), N):
            x = [[0]*N for _ in range(N)]
            x[i][j], x[j][i] = 1, sign
            yield x

def apply(x):
    # A = diag(1,1,1,1,1,0).
    return [[sum((i < 5)*x[i][k]*B[j][k] + (j < 5)*B[i][k]*x[k][j]
                 for k in range(N)) for j in range(N)] for i in range(N)]

def dot(x,y):
    return sum(a*b for u,v in zip(x,y) for a,b in zip(u,v))

def gram(sign):
    b = list(basis(sign))
    t = [apply(x) for x in b]
    return [[153*dot(x,y)-4*dot(u,v) for y,v in zip(b,t)] for x,u in zip(b,t)]

def minors(m):
    # Fraction-free elimination, with no row interchanges.
    a = [row[:] for row in m]
    prev = 1
    for k in range(len(a)):
        piv = a[k][k]
        yield piv
        assert piv != 0
        for i in range(k+1,len(a)):
            for j in range(k+1,len(a)):
                a[i][j], rem = divmod(piv*a[i][j]-a[i][k]*a[k][j],prev)
                assert rem == 0
        prev = piv

if __name__ == '__main__':
    for sign in (1,-1):
        m = gram(sign)
        d = list(minors(m))
        print(sign, d)
        if sign == 1:
            assert len(d)==21 and min(d)>0
        else:
            assert len(d)==15 and d[-1]<0

# Smaller independent certificates for the blocks used in the proof.
def block_minors(sign, labels):
    a = gram(sign)
    pairs = [10*(i+1)+j+1 for i in range(N) for j in range(i+(sign==-1),N)]
    ids = [pairs.index(x) for x in labels]
    if sign == 1:
        assert all(not a[i][j] for i in ids for j in range(len(a)) if j not in ids)
    return list(minors([[a[i][j] for j in ids] for i in ids]))

if __name__ == '__main__':
    blocks = [[11,15,26,46,55], [12,14,25,36,45], [13,22,24,35,44],
              [16,56], [23,34], [33], [66]]
    assert len(set(sum(blocks,[]))) == 21
    for block in blocks:
        d=block_minors(1,block)
        assert min(d)>0
        print(block,d)
    assert block_minors(-1,blocks[1])[-1]==-3776571360
