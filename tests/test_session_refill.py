import sys
from pathlib import Path
import datetime as dt
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"autoresearch"))
import session_refill as feed
import test_policy_review as fixture
import ar, autoscout, policy_review as policy
import unittest

class WaitTests(unittest.TestCase):
    setUp=fixture.PolicyReviewTests.setUp
    run_review=fixture.PolicyReviewTests.run_review
    live=fixture.PolicyReviewTests.live

    def test_wait_resumption_preserves_gate_and_limit(self):
        self.run_review(decision=policy.PENDING)
        before=self.live()
        def check(blocked=set(),active=set()):
            return feed.reconcile(ar,autoscout,blocked,active)
        with patch.object(ar,'suggest',return_value="AI policy PENDING: see receipt"):
            self.assertFalse(check({self.pid}))
            self.assertFalse(check(active={self.pid}))
            self.assertEqual(check()[0][0],"policy_wait")
            self.assertFalse(check())
        self.assertFalse(ar.in_wip(self.live()))
        self.assertFalse(policy.draft_allowed(ar,self.live()))
        with patch.object(policy,"today",return_value=policy.today()+dt.timedelta(days=1)):
            reg=ar.load_reg()
            reg["wip_limit"]=1
            reg["projects"].append(dict(id="active",stage="SCOUT"))
            ar.save_reg(reg)
            self.assertFalse(check())
            reg["projects"].pop()
            ar.save_reg(reg)
            self.assertEqual(check()[0][0],"policy_resumed")
        self.assertEqual(self.live(),before)
    def test_no_offload_without_pending(self):
        self.assertFalse(feed.reconcile(ar,autoscout,set(),set()))
        self.run_review()
        self.assertFalse(feed.reconcile(ar,autoscout,set(),set()))
    def test_bounded(self):
        self.assertEqual(feed.headroom(20,13,10,10,0),10)
        self.assertEqual(feed.headroom(20,7,5,5,7),0)
        self.assertEqual(feed.headroom(25,20,18,15,0),2)
        self.assertEqual(feed.headroom(20,13,16,20,0),0)

import test_refill as fixture_round
import autopilot
import track_budget


class RollingTests(unittest.TestCase):
    def setUp(self):
        fixture_round.RefillTests.setUp(self)
        (self.root/"session").mkdir()
        self.enterContext(patch.object(feed,"eligible",return_value=True))
        self.enterContext(patch.object(feed,"tickets",return_value=[]))
        self.enterContext(patch.object(autopilot,"external_busy",return_value=[]))
        self.enterContext(patch.object(autopilot,"free_commit_gb",return_value=10))
        self.enterContext(patch.multiple(autopilot,STATE=self.ar/"autopilot_state.json",HOLD=self.ar/"autopilot_hold.json",
                                         EXCL_FILE=self.ar/"exclusions"))
        self.launch=self.enterContext(patch.object(feed.subprocess,"Popen"))
        self.launch.return_value.poll.return_value=None
        self.tick=feed.Feed(self.root,20,ar,autoscout,autopilot,track_budget)
        fixture_round.output(autopilot.STATE,dict(_job_limit=20,_refill=dict(phase="scouting")))
        fixture_round.output(self.reg,dict(max_jobs=20,wip_limit=2,scout_buckets=["prob"],projects=[]))

    def test_fast_report_can_be_admitted_while_peer_is_busy(self):
        self.tick.tick()
        self.assertEqual(self.launch.call_count,2)
        fast,slow=list(self.tick.children)
        self.tick.children.pop(fast)
        rd=Path(self.tick.state["rounds"][fast]["dir"])
        fixture_round.output(rd/"scout_prob.json",self.scout)
        self.tick.tick()
        self.assertEqual(self.tick.state["rounds"][fast]["mode"],"triage")
        self.assertEqual(self.launch.call_count,3)
        self.tick.children.pop(fast)
        fixture_round.output(rd/"triage.json",self.triage)
        self.tick.tick()
        self.assertIn(slow,self.tick.children)
        self.assertNotIn(fast,self.tick.state["rounds"])
        self.assertEqual(ar.load_reg()["projects"][0]["stage"],"SCOUT")
        self.assertEqual(self.launch.call_count,3)

    def test_restart_skips_active_work_and_paused_refill(self):
        self.tick.tick()
        restarted=feed.Feed(self.root,20,ar,autoscout,autopilot,track_budget)
        busy=["scout-prob-"+r.lower() for r in self.tick.children]
        with patch.object(feed,"tickets",return_value=busy):
            restarted.tick()
        self.assertEqual(self.launch.call_count,2)
        self.assertEqual(restarted.state,self.tick.state)
        with patch.object(feed,"eligible",return_value=False):
            restarted.tick()
        self.assertEqual(restarted.state,self.tick.state)

    def test_not_more_than_idle(self):
        with patch.object(feed,"tickets",return_value=["other"]*19):
            self.tick.tick()
        self.assertEqual(self.launch.call_count,1)
