"""Section 4, every row of Table 3. Section 5, cases 1 and 2."""
import check_main as m
from tempfile import TemporaryDirectory


def run():
    x,y,z,w=m.cases()
    for u,e,d,h,expected in [
        (x,(0,2),1,2,(30,0,0)),
        (x,(0,2),2,1,(558,157,22)),
        (x,(0,1),2,2,(554,216,37)),
        (z,(0,4),3,0,(7565,4335,18)),
        (z,(2,3),3,0,(7579,5934,31)),
        (w,(0,1),3,0,(7273,4591,24)),
        (w,(2,3),3,0,(7335,5588,15))]:
        S,k=m.path_case(u,e,d,h)
        assert (sum(not t&~u for t in m.projection(e,d)),len(S),k)==expected
        if d==2 and e==(0,1):
            for i in S:
                a,b,c,g,j,f=m.labels(m.boundaries(6)[i],6)
                assert a&b or g&j or (63^a^b)&c or (63^g^j)&f
    with TemporaryDirectory() as tmp:
        exe=m.build(tmp,'count')
        m.count_seven(exe,1,[(x,(0,2),(7605,6203,28))])
        m.R=m.count_seven(exe,2,[
            (w,(1,2),(7325,5919,29)),(y,(0,1),(7632,4594,27)),
            (y,(0,4),(7638,6132,37)),(y,(2,3),(7638,5919,29)),
            (x,(0,1),(7654,6141,40))])[-1]
    m.idx7={s:i for i,s in enumerate(m.boundaries(7))}
    m.double_small()


if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    run()
