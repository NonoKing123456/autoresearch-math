"""Check local path lists, constructions and discharging in PROOF_NOTE.md."""
from itertools import product
from check_main import make_graph, paths


def graph(edges):
    g = {}
    for u, v in edges:
        g.setdefault(u, set()).add(v)
        g.setdefault(v, set()).add(u)
    return g


def routes(g, u, v, omit):
    forbidden = frozenset(omit)
    return {''.join(p) for p in paths(g, u, v, 4)
            if all(frozenset(e) != forbidden for e in zip(p, p[1:]))}


def check_single():
    # Allow all ways to join the leaves w,t,z with the remaining
    # incidence counts at most two per leaf. Extra ends may be external.
    for links in ([], ['wt'], ['wz'], ['wt','wz'], ['wz','wz'], ['tz']):
        edges = 'va aw ts sz vx ax wx tx sx zx vb bt'.split()
        for i, (u, v) in enumerate(links):
            edges.extend([u+str(i), str(i)+v])
        g = graph(edges)
        assert routes(g,'v','s','va') == {'vbtxs'}
        assert routes(g,'w','b','bt') == {'waxvb','wxavb'}
        assert routes(g,'w','b','ax') == {'wxstb'}
        # Avoid the center color, which also occurs on tx.
        assert routes(g,'v','s','ax') & routes(g,'v','s','tx') == {'vawxs'}
        if not any('t' in link for link in links):
            assert routes(g,'v','t','ax') & routes(g,'v','t','tx') == {'vxzst'}
        if 'wt' in links:
            assert routes(g,'v','0','ax') == {'vxst0'}
        if not any('z' in link for link in links):
            g['z'].add('c')
            g['c'] = {'z','u'}
            g['u'] = {'c','x'}
            g['x'].add('u')
            assert routes(g,'z','a','sx') & routes(g,'z','a','ux') == {'zstxa'}


def check_four():
    # Two four-vertex trees using the same ordered pair of hubs.
    # Include additional common neighbors of x,z, a possible shared
    # ordinary vertex, and one or two incidences per occupied leaf.
    base = 'va ad dw vz ax dx wx VA AD DW Vz Ax Dx Wx xz'.split()
    for extra in ('wb bW', 'wb bt tx WB BT Tx',
                  'wb bt tx wc cu ux WB BT Tx WC CU Ux'):
        g = graph(base + extra.split() + 'xp zp xq zq pq'.split())
        for u,v,omit,expected in [
                ('w','a','ax',{'wxzva'}), ('v','x','vz',{'vadwx'}),
                ('v','w','vz',{'vaxdw','vadxw'}),
                ('a','D','ad',{'avzxD'}), ('A','d','AD',{'AVzxd'})]:
            assert routes(g,u,v,omit) == expected
        ab = routes(g,'a','b','ax')
        assert ab and all(p.startswith('adx') for p in ab)
        g['v'].remove('z')
        g['z'].remove('v')
        g['x'].add('v')
        g['v'].add('x')
        assert not routes(g,'v','d','va')


def check_accounts():
    for k,l in product(range(101), repeat=2):
        amount = 56*k + 28*l - 100
        if k+l >= 10:
            assert amount >= 45*k + 10
        if k >= 2:
            pay = 6 if (k,l) == (2,0) else (32 if 24*k+28*l >= 100 else 20)
            assert amount >= pay*k
            if pay < 32:
                assert k+l <= 4
    # High-degree case, including the worst permitted ratio n/|H|.
    assert 4*(500-9) >= 5*(100+64)
    for r in range(1,101):
        assert 5*(12*r-56+(45 if r < 5 else 0)) >= 4*r
    assert 20**4+21 < 200000
    # Possible states at each vertex after reductions by one source.
    # Record incidence count, retained payment, and transfer kind.
    states = []
    for k in range(1,16):
        states.append((k,6*k,'none'))
        states.append((k,6*k-2,'T'))
        if k >= 2:
            states.append((k,6*k-8,'D'))
    for left, right in product(states,repeat=2):
        leaf_pair = 'D' in (left[2],right[2])
        if not leaf_pair and left[0]+right[0] >= 4:
            assert left[1]+right[1] >= 20
        for k,amount,kind in states:
            if k < 2 or (k == 2 and kind == 'D'):
                continue
            if leaf_pair and kind != 'none':
                continue
            # A single incidence reduced to four, in the presence of
            # a center reduction, forces an internal edge at the other leaf.
            if kind != 'none' and (1,4,'T') in (left,right):
                if max(left[1],right[1]) < 6:
                    continue
            assert left[1]+right[1]+amount >= 20
    # Every weak order-four case has just one occupied vertex or none.
    for a,b in product(states,repeat=2):
        assert a[1]+b[1] >= 8
    for k,amount,kind in states:
        if amount < 8:
            assert k == 1 or (k == 2 and kind == 'D')


def check_table():
    g = make_graph('ring')
    rows = []
    for i in [0,1,3]:
        row = []
        for d in range(2,11):
            sets = [{frozenset(e) for e in zip(p,p[1:])}
                    for p in paths(g, i+1, (i+d)%12+1, 4)]
            assert sets and not set.intersection(*sets)
            row.append(len(sets))
        rows.append(row)
    assert rows == [[2,4,6,4,5,4,6,4,3], [4,4,5,4,6,4,5,4,4],
                    [4,4,5,4,6,4,5,4,4]]


if __name__ == '__main__':
    for test in (check_single, check_four, check_accounts, check_table):
        test()
        print(test.__name__, 'passed')
