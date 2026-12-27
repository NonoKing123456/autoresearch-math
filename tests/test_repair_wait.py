"""Cold review backpressure on isolated registries."""
import sys, unittest, tempfile
from unittest.mock import patch
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import autopilot as ap
ar = ap.ar

class ColdQueue(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        for obj, args in [(ap,dict(AR=root, LOG=root/'log', STATE=root/'state', HOLD=root/'hold')),
                          (ar,dict(AR=root,REG=root/'reg',HIST=root/'history',RUNS=root/'runs'))]:
            m=patch.multiple(obj, **args)
            m.start()
            self.addCleanup(m.stop)
        (root/'require_review_seats').touch()
        ar.REG.write_text('{}')
        self.block={role:root/('unavailable-'+model) for role,model in ar.review_seats.MODELS.items()}
        self.s=ap.Scheduler(SimpleNamespace(jobs=2,max_launches=None,exclude=''))
        for m in [patch.object(ar, 'suggest', lambda p: "ar.py run "+p['id']+" "+p['role']),
                  patch.object(ap, 'plan', return_value=None)]:
            m.start()
            self.addCleanup(m.stop)

    def project(self, key, role='redteam'):
        return dict(id=key,role=role,stage='GATE2_VERIFY',gates=dict(G1="PASS"))

    def tick(self, reg, holds=None):
        ar.save_reg(reg)
        return self.s.reconcile_reviews(reg,set(),holds or {})

    def test_swap_at_both_limits(self):
        self.block['redteam2'].touch()
        r=self.tick(dict(wip_limit=1,projects=[self.project("A","redteam2")]))
        self.assertEqual(ap.autoscout.need_slots(r),1)
        r['projects'][0]['review_wait'].pop('since')
        r['projects'].append(self.project("B"))
        self.block['redteam2'].unlink()
        self.block['redteam'].touch()
        for _ in range(3):
            r=self.tick(r)
            self.assertEqual([ar.waiting_review(p) for p in r['projects']], [False,True])
            self.assertEqual(ap.autoscout.need_slots(r),0)
            self.assertTrue(all(p['gates']==dict(G1='PASS') for p in r['projects']))

    def test_fifo_and_holds(self):
        self.block['redteam'].touch()
        r=dict(wip_limit=2, projects=[self.project('A'),self.project('B')])
        self.s.running['B']=object()
        self.assertEqual(self.tick(r,{'A':'hold'}),r)
        self.s.running.clear()
        with patch.object(ap,'plan',return_value=('verify',[])):
            self.assertEqual(self.tick(r),r)
        r=self.tick(r)
        r['projects'][1]['review_wait']['since']='2000-01-01'
        r['projects'].append(dict(id='C',stage='SCOUT'))
        self.block['redteam'].unlink()
        r=self.tick(r)
        self.assertEqual([ar.waiting_review(p) for p in r['projects']], [True,False,False])
        self.assertEqual(ap.autoscout.need_slots(r),0)

    def test_full_wait_limit(self):
        self.block['redteam'].touch()
        r=self.tick(dict(wip_limit=2,review_wait_limit=1,projects=[self.project('A'),self.project('B')]))
        self.assertEqual(sum(map(ar.waiting_review,r['projects'])),1)
        self.assertEqual(ap.autoscout.need_slots(r),1)

    def test_retired_first_review_preserves_order_and_capacity(self):
        projects = [self.project(key) for key in ("A","B")]
        for i, p in enumerate(projects):
            p["review_wait"] = dict(role="redteam",model="gpt-5.5",since=str(2-i))
        projects.append(dict(id="C", stage="SCOUT"))
        r=self.tick(dict(wip_limit=1,projects=projects))
        self.assertEqual(sum(map(ar.in_wip,r["projects"])), 1)
        for p in r["projects"][:2]:
            self.assertEqual(p["review_wait"]["previous_model"],"gpt-5.5")
            self.assertEqual(p["review_wait"]["model"],"gpt-6.2-astra")
        r["projects"].pop()
        self.block["redteam"].touch()
        r=self.tick(r)
        self.assertTrue(all(map(ar.waiting_review,r["projects"])))
        self.block["redteam"].unlink()
        r=self.tick(r)
        self.assertEqual(list(map(ar.waiting_review,r["projects"])), [True,False])
        self.assertEqual(r["projects"][0]["review_wait"]["since"],"2")
        self.assertEqual(ar.HIST.read_text().count("review_rerouted"),2)
        self.assertTrue(all(p["gates"]==dict(G1="PASS") for p in r["projects"]))
