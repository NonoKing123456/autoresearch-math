import sys
import tempfile
from pathlib import Path
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "autoresearch"))
import refill_capacity
import session_board


class CapacityTest(unittest.TestCase):
    def test_complete_groups_within_spare_capacity_and_vacancies(self):
        for free in range(-1, 21):
            for vacancies in range(21):
                count = refill_capacity.groups(free, vacancies, ["prob", "linear", "comb"])
                self.assertLessEqual(count * 3, max(0, min(free, vacancies)))
                self.assertIn(count, range(4))
        self.assertEqual(refill_capacity.groups(9, 12, ["a", "b", "c"]), 3)
        self.assertEqual(refill_capacity.groups(10, 20, []), 0)

    def test_board_separates_parked_and_inflight(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"report.md"
            state=dict(engine=tmp,scheduler=True,
                       occupancy=dict(wip=1,wip_limit=20,claimed_agents=2,claimed_registry_projects=2),
                       active=[dict(stage="claimed",project="a",role="priority"),
                               dict(stage="claimed",project="b",role="prove")],
                       reviews={"a":dict(proof="SUPPORTED",priority="PENDING")})
            reg={"projects":[dict(id="a",stage="PARKED_BLOCKED"),dict(id="b",stage="GATE1_MVP")]}
            session_board.save(p,state,reg,{})
            body=p.read_text()
            for term in ("1/20","2","停放","首创性复核","G1 证明","攻坚证明"):
                self.assertIn(term,body)
