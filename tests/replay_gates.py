"""Offline state-transition replay. Stub worker I/O only. Does not write to the live project."""

from pathlib import Path
import sys, json, contextlib, io, os, time
from types import SimpleNamespace as NS
from unittest.mock import patch


HERE = Path(__file__).resolve().parent
repo = HERE.parent
sys.path[:0] = [str(repo / "autoresearch"), str(repo / "tests")]
from test_evidence import EvidenceTests
import ar, lineage


def run(case):
    f = EvidenceTests()
    f.setUp()
    with contextlib.ExitStack() as stack:
        stack.callback(f.doCleanups)
        d = f.d
        stack.enter_context(patch.object(ar, "REG", d / "registry.json"))
        stack.enter_context(patch.object(ar, "HIST", d / "history.jsonl"))
        p = f.p
        p.update(
            gates={g: "PENDING" for g in ar.GATES},
            stage="SCOUT",
            title_short="Integer addition",
        )
        f.write("registry.json", dict(projects=[p]))
        f.write(
            "precedent_report.json",
            dict(
                project_id="case",
                query="integer addition",
                crossref=dict(status="ok", items=[dict(title="Integer addition")]),
                open_problems_nla=dict(status="ok", hits=[]),
            ),
        )
        rt, ver = f.verification()
        data = dict(
            speedtest=dict(f.prove, status="PARTIAL", open_gaps=["base case remains"]),
            prove=f.prove,
            weigh=dict(
                project_id="case",
                projected_level_as_is="L4",
                projected_venue_as_is="Duke Mathematical Journal",
                verdict="L3_READY",
                gaps_to_L3=[],
                next_target="",
                comparable_l3_papers=["10.0000/test"],
                confidence="HIGH",
            ),
            redteam=rt,
            redteam2=dict(rt, strongest_objection="Checked domain"),
            verify=ver,
            **f.calibration(),
        )
        for role in ["prove", "redteam", "redteam2", "verify"]:
            (d / ar.ROLES[role]["out"]).unlink()
        events = []

        def cur():
            return ar.load_reg()["projects"][0]

        def obs(tag, rc=None):
            q = cur()
            events.append(
                dict(
                    action=tag,
                    rc=rc,
                    stage=q["stage"],
                    stale=lineage.stale(ar, q),
                    next=ar.suggest(q),
                )
            )

        def stub(cmd):
            role = cmd[cmd.index("--role") + 1]
            Path(cmd[cmd.index("--out") + 1]).write_text(json.dumps(data[role]))
            return 0

        stack.enter_context(patch.object(ar.subprocess, "call", stub))

        def worker(role, model=None):
            rc = ar.cmd_run(
                NS(
                    id="case",
                    role=role,
                    model=model,
                    force=False,
                    extra=None,
                    dry_run=False,
                    no_search=True,
                    timeout=None,
                    effort=None,
                )
            )
            obs(role, rc)

        def advance():
            obs("advance", ar.cmd_advance(NS(id="case", force=False, reason=None)))

        def attest(verdict):
            time.sleep(0.005)
            obs(
                "attest " + verdict,
                ar.cmd_attest(
                    NS(
                        id="case",
                        check="G2A",
                        by="tester",
                        cmd=[] if verdict == "PASS" else ["python verify/check.py"],
                        note="synthetic test",
                        result=verdict,
                    )
                ),
            )

        if case == "G0-empty":
            f.write("precedent_report.json", {})
        if case == "G0-mismatch":
            data["speedtest"]["project_id"] = "other"
        if case == "G0-solved":
            data["speedtest"] = dict(f.prove)
        worker("speedtest")
        advance()
        if case.startswith("G0-"):
            return events
        if case == "G1-gap":
            data["prove"]["open_gaps"] = ["unresolved base case"]
        if case == "G1-statement":
            data["prove"]["main_claims"] = ["n + 0 = N"]
        if case != "G1-absent":
            worker("prove")
        worker("weigh")
        advance()
        if case.startswith("G1-"):
            return events
        if case == "G2-attest-vs-fail":
            data["verify"]["verdict"] = "FAIL"
            data["verify"]["checks"][0].update(result="FAIL", exit_code=1)
        if case == "G2-gap":
            data["verify"]["coverage_gaps"] = ["unresolved main theorem"]
        if case == "G2-outside":
            data["verify"]["checks"][0]["claim"] = "1 + 0 = 1"
            data["verify"]["proof_checks"] = []
        if case == "G2-duplicate":
            data["redteam2"] = rt
        if case == "G2-exit":
            data["verify"]["checks"][0]["exit_code"] = 1
        if case == "G2-script":
            data["verify"]["checks"][0]["command"] = "python verify/other.py"
        worker("verify")
        worker("redteam")
        worker("redteam2")
        if case == "G2-attest-vs-fail":
            attest("PASS")
        elif case.startswith("G2-attest"):
            attest("FAIL")
            advance()
            if case == "G2-attest-rerun":
                time.sleep(0.005)
                worker("verify")
            else:
                attest("PASS")
        advance()
        if case.startswith("G2-"):
            return events
        for k, v in data.items():
            if k.startswith("bench_"):
                f.write(k, v)
        if case == "G3-empty":
            data["scope"]["search_queries"] = []
        if case == "G3-mismatch":
            data["calibrate"]["venue_evaluations"][0]["fit_verdict"] = "MISMATCH"
        if case == "G3-referee":
            data["referee"]["journal"] = data["calibrate"]["recommended_fallback_venue"]
        if case == "G3-latest":
            data["bench_0.json"]["works"][1]["source"] = "latest"
            f.write("bench_0.json", data["bench_0.json"])
        if case == "G3-FULL":
            data["scope"]["known_result"] = "FULL"
        if case == "G3-doi-prefix":
            data["calibrate"]["venue_evaluations"][0]["benchmark_comparison"] = (
                "I compared 10.0000/p0-00001"
            )
        if case == "G3-duplicate-doi":
            data["bench_0.json"]["works"][3]["doi"] = "https://doi.org/10.0000/P0-0"
            f.write("bench_0.json", data["bench_0.json"])
        if case == "G3-old-benchmark":
            for k in ("bench_0.json", "bench_1.json"):
                for w in data[k]["works"]:
                    w.pop("source", None)
                f.write(k, data[k])
        if case == "G3-irrelevant":
            for k in ("bench_0.json", "bench_1.json"):
                data[k]["query"] = "archaeology"
                for j, w in enumerate(data[k]["works"]):
                    w.update(title="Mesolithic archaeology " + str(j), source="query")
                f.write(k, data[k])
        if case == "G3-fallback":
            data["calibrate"]["venue_evaluations"][1]["fit_verdict"] = "MISMATCH"
        worker("scope")
        worker("calibrate")
        worker("referee")
        if case == "recheck-model":
            worker("redteam2", cur()["last_runs"]["redteam"]["model"])
            events.append(
                dict(
                    action="G2 blockers",
                    errors=[m for ok, m in ar.requirements(cur(), "G2") if not ok],
                )
            )
        advance()
        if case == "edit-proof":
            note = d / "PROOF_NOTE.md"
            original = note.stat()
            note.write_text(note.read_text() + " Revised proof.")
            os.utime(note, ns=(original.st_atime_ns, original.st_mtime_ns))
            obs("modified proof, mtime restored")
            advance()
            advance()
        if case == "edit-verify":
            scr = d / "verify/check.py"
            scr.write_text("print(3+0)")
            obs("modified check")
            advance()
            advance()
        if case == "edit-target":
            (d / "G0_DIRECTOR_NOTE.md").write_text(
                "Target changed to all positive real numbers"
            )
            obs("amended target")
            advance()
            worker("speedtest")
            advance()
            worker("prove")
            advance()
            advance()
            advance()
        if case == "edit-source":
            with patch.object(
                sys,
                "argv",
                [
                    "ar.py",
                    "set",
                    "case",
                    "--add-source",
                    "A new source covering the statement",
                ],
            ):
                rc = ar.main()
            obs("new prior source", rc)
        return events


EXPECTED = {
    "G0-empty": "SCOUT",
    "G0-mismatch": "SCOUT",
    "G0-solved": "SCOUT",
    "G1-gap": "GATE1_MVP",
    "G1-statement": "GATE1_MVP",
    "G1-absent": "GATE1_MVP",
    "G2-attest-vs-fail": "GATE2_VERIFY",
    "G2-gap": "GATE2_VERIFY",
    "G2-outside": "GATE2_VERIFY",
    "G2-duplicate": "GATE2_VERIFY",
    "G3-empty": "GATE3_CALIBRATE",
    "G3-mismatch": "GATE3_CALIBRATE",
    "G3-referee": "GATE3_CALIBRATE",
    "G3-latest": "GATE3_CALIBRATE",
    "ok": "GATE4_DRAFT",
    "G2-exit": "GATE2_VERIFY",
    "G2-script": "GATE2_VERIFY",
    "G2-attest": "GATE2_VERIFY",
    "G2-attest-rerun": "GATE3_CALIBRATE",
    "G3-FULL": "GATE3_CALIBRATE",
    "G3-duplicate-doi": "GATE3_CALIBRATE",
    "G3-doi-prefix": "GATE3_CALIBRATE",
    "G3-fallback": "GATE3_CALIBRATE",
    "G3-irrelevant": "GATE3_CALIBRATE",
    "G3-old-benchmark": "GATE3_CALIBRATE",
    "edit-proof": "GATE1_MVP",
    "edit-verify": "GATE2_VERIFY",
    "edit-target": "GATE1_MVP",
    "edit-source": "SCOUT",
    "recheck-model": "GATE2_VERIFY",
}

if __name__ == "__main__":
    for name, stage in EXPECTED.items():
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            events = run(name)
        if events[-1]["stage"] != stage:
            raise AssertionError(
                f"{name}: expected {stage}, got {events[-1]}\n{out.getvalue()}"
            )
        print(name, stage)
