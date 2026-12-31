"""Section 5, cases 3 and 4. Use --full for an exhaustive rerun without traces."""
import check_main as m
import subprocess
from tempfile import TemporaryDirectory

def run():
    with TemporaryDirectory() as tmp:
        R=m.joint_input(m.build(tmp,'count'))
        exe=m.build(tmp,'large')
        data=''.join(str(sum(v<<(9*j) for j,v in enumerate(reversed(m.boundaries(7)[i]))))+'\n' for i in sorted(R))
        out=subprocess.check_output([exe,'double',*m.trace('joint')],input=data,text=True)
        print(out,flush=True)
        lines=out.splitlines()
        assert [l for l in lines if len(l.split())==4]==[
            '8 119610 83638 83638','9 1718536 1496802 1496802']
        assert [(int(lines[i-1]),int(l.split()[-1])) for i,l in enumerate(lines)
                if l.startswith('live')]==[(20113,15),(1330659,34)]

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    run()
