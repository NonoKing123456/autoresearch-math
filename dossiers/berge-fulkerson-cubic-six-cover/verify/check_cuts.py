"""Additional five-cut and distance-four checks. Run with Python 3.13 without -O."""
from tempfile import TemporaryDirectory
from itertools import product
import subprocess

from check_main import (A, B, boundaries, cases, labels, mask, pairs, path_case,
                        pent, prune, state, types, trace, projection, build)

U = (pent(A) | pent(B)) ^ (1 << types.index(()))
V = ((1 << 56) - 1) ^ U


def extended_path(exe, relation, endpoints, d, expected):
    # The helper restores a path at positions (0,1). Move the two
    # endpoints there and keep all other positions in increasing order.
    order = list(endpoints) + [i for i in range(5) if i not in endpoints]
    def pack(s):
        t = labels(s, 5)
        columns = state([t[i] for i in order])
        return sum(v << (9*j) for j, v in enumerate(reversed(columns)))
    data = ''.join(str(pack(s))+'\n' for i,s in enumerate(boundaries(5)) if relation >> i & 1)
    extra = trace("y"+str(relation.bit_count())) if d==5 else []
    output = subprocess.check_output([exe, str(d+4), *extra], input=data, text=True).splitlines()
    n, total, initial, distinct = map(int, output[0].split())
    tag, size, remaining, projected = output[-1].split()
    assert n == d+4 and total == {8:119610, 9:1718536}[n]
    assert initial == distinct and int(size) == relation.bit_count() and tag == 'single'
    assert int(output[-2]) == int(remaining)
    if len(output)>3: assert output[-2]==output[-3]
    result = initial, int(remaining), int(projected)
    print('extended path', size, endpoints, d, result, flush=True)
    assert result == expected


def common_edges():
    """Test two equal outer relations when two cut edges coincide."""
    index = {s:i for i,s in enumerate(boundaries(5))}
    choices = list(map(mask, pairs(range(6))))
    extensions = []
    for s in boundaries(6):
        t = labels(s, 6)
        completions = []
        for a,b in product(choices, repeat=2):
            x = index.get(state([a,b]+t[:3]))
            y = index.get(state([a,b]+t[3:]))
            assert (x is None) == (y is None)
            if x is not None:
                completions.append((x,y))
        extensions.append(completions)
    for X, count in [(U,154),(V,158)]:
        allowed = {i for i, pairs_xy in enumerate(extensions)
                   if all(not ((X>>x) & (X>>y) & 1) for x,y in pairs_xy)}
        kept = prune(6, allowed)
        assert len(allowed) == count and len(kept) == 34
        assert all(not extensions[i] for i in kept)
        print('common edges', X.bit_count(), count, len(kept), 0, flush=True)


def main():
    common_edges()
    for X in (U,V):
        for d in (1,2,3):
            initial = sum(not t & ~X for t in projection((0,1), d))
            assert initial == ((19,453,7046) if X==U else (14,444,6990))[d-1]
            S,k = path_case(X, (0,1), d, 0)
            assert (len(S),k) == ((0,34,3927)[d-1],0)
    with TemporaryDirectory() as tmp:
        exe = build(tmp, 'large')
        _, _, x37, x32 = cases()
        extended_path(exe, x32, (0,1), 4, (112718,100944,24))
        extended_path(exe, x32, (2,3), 4, (112548,104821,32))
        extended_path(exe, x37, (0,4), 4, (114345,98137,18))
        for X, c4, c5 in [(U,111166,1668807),(V,111035,1667836)]:
            extended_path(exe, X, (0,1), 4, (c4,93748,0))
            extended_path(exe, X, (0,1), 5, (c5,1590942,0))
    print('All additional checks passed')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    main()
