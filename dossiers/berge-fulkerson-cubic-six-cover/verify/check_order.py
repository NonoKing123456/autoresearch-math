"""Section 6, all seven neighbourhood enumerations."""
from check_main import build
from tempfile import TemporaryDirectory
import subprocess

def compiled():
    with TemporaryDirectory() as tmp:
        exe=build(tmp,'order')
        out=subprocess.check_output([exe],text=True)
        print(out,flush=True)
        assert out.splitlines()==[
                '26 1 720 1332 442 0','28 0 192 700393 170392 0',
                '28 0 240 345622 112366 0','28 1 96 489638 47790 0',
                '28 1 24 981396 119503 0','28 1 48 312196 39217 0',
                '28 1 144 31652 12541 0']

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    compiled()
