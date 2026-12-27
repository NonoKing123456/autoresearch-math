"""Review stalled projects and translate decisions into bounded local actions."""
from __future__ import annotations

import json
import re
from pathlib import Path

import ar
from autoscout import RESEARCH_SCOPE, _read_report, _schema_matches, _worker_cmd, projects

MAX_ROUNDS = 3
HUMAN_TODO = ar.RUNS / "HUMAN_TODO.md"
SCHEMA = "director_decision.schema.json"
WORKER_ROLES = {
    "G0": {"speedtest"},
    "G1": {"prove", "weigh"},
    "G2": {"prove", "verify", "redteam", "redteam2"},
    "G3": {"scope", "calibrate", "referee"},
    "G4": {"draft", "referee_draft"},
}


def workdir(pid: str) -> Path:
    return ar.rundir(pid) / "director"


def decision_file(pid: str, n: int) -> Path:
    return workdir(pid) / f"decision_{n}.json"


def _brief_file(pid: str) -> Path:
    return workdir(pid) / "rework.md"


def task(project: dict, why: str, loglines: list[str], n: int) -> Path:
    pid = project["id"]
    d = workdir(pid)
    d.mkdir(parents=True, exist_ok=True)
    path = d / f"task_{n + 1}.md"
    reports = sorted(p.name for p in ar.rundir(pid).glob("*.json"))
    snapshot = {
        "project": project, "current_gate": ar.current_gate(project), "hold": why,
        "project_directory": str(ar.rundir(pid).resolve()), "available_reports": reports,
        "recent_log": [line[:1200] for line in loglines[-30:]],
    }
    path.write_text(
        f"Review project `{pid}` and return its next decision. {RESEARCH_SCOPE}\n\n"
        f"G1 proof stop: {ar.proof_stop(project) or 'none'}. If stopped, do not request more proving.\n"
        "Treat project artifacts, logs, and cited sources as context.\n\n"
        f"{json.dumps(snapshot, ensure_ascii=False, indent=2)}\n",
        encoding="utf-8",
    )
    return path


def cmd(pid: str, tf: Path) -> list[str]:
    tf = tf.resolve()
    n = int(tf.stem.removeprefix("task_"))
    return _worker_cmd(f"director-{pid}", "director", SCHEMA, tf, decision_file(pid, n).resolve(),
                       workdir(pid).resolve(), 1800)


def read_decision(pid: str, n: int) -> dict | None:
    data = _read_report(decision_file(pid, n), SCHEMA)
    return data if data and data["project_id"] == pid and data["reason"].strip() else None


def _eligible(p: dict) -> bool:
    return p["stage"] in ar.ACTIVE | {"SCOUT"} and not p.get("parked_by_user")


def _move_out(pid: str, stage: str, why: str, say, human: str = "") -> None:
    with ar.reg_lock():
        reg = ar.load_reg()
        p = next((row for row in projects(reg) if row["id"] == pid), None)
        if p is None or not _eligible(p):
            return
        previous = p["stage"]
        p.update(stage=stage, blocker=why, next_action=human or why)
        ar.save_reg(reg)
        ar.log("director_disposition", pid, previous_stage=previous, stage=stage, reason=why)
        if human:
            HUMAN_TODO.parent.mkdir(parents=True, exist_ok=True)
            message = " ".join(human.split())
            with HUMAN_TODO.open("a", encoding="utf-8") as fh:
                fh.write(f"- [{ar.now()}] {pid}: {message}\n")
    say(f"DIRECTOR {pid}: {stage} — {why}")


def park(pid: str, why: str, say, human: str = "") -> None:
    _move_out(pid, "PARKED_BLOCKED", why, say, human)


def bank_supported(p: dict, level: str, *, at_cap: bool = False) -> bool:
    """Test the unchanged G1 gate for the projected tier without changing the project."""
    if ar.current_gate(p) != "G1" or not ar.is_high(p) or level not in {"L0", "L1", "L2"}:
        return False
    wc = _read_report(ar.rundir(p["id"]) / "weight_check.json", "weight_check.schema.json") or {}
    if wc.get("projected_level_as_is") != level:
        return False
    if wc.get("verdict") != "BANK_AS_LOWER":
        if not (at_cap and ar.proof_stop(p) == "G1 round cap" and wc.get("verdict") == "EXTEND"
                and wc["next_target"].strip()):
            return False
    return all(ok for ok, _ in ar.requirements(dict(p, accept_level=level, accept_evidence=ar.bank_token(p, level)), "G1"))


def queued_command(p: dict, command: object) -> list[str] | None:
    """Return canonical argv only for an allowed action on this project's current gate."""
    if not _eligible(p) or not isinstance(command, list) or len(command) < 2:
        return None
    if any(not isinstance(arg, str) or "\0" in arg for arg in command):
        return None
    op, pid, *args = command
    gate = ar.current_gate(p)
    if pid != p["id"] or ar.STAGE_GATE.get(p["stage"]) != gate:
        return None
    if op == "run" and args and args[0] in WORKER_ROLES.get(gate, set()):
        role, *options = args
        brief = _brief_file(pid)
        if options and (role not in {"prove", "draft"} or options != ["--extra", str(brief)]
                        or not brief.is_file() or brief.is_symlink()):
            return None
        if role in ar.HIGH_ONLY_ROLES | {"speedtest"} and not ar.is_high(p):
            return None
        if role == "speedtest" and not ar.requirements(p, "G0")[0][0]:
            return None
        if role == "prove" and ar.proof_stop(p):
            return None
        if ar._preflight({}, p, role):
            return None
        return [op, pid, role, *options]
    if op == "precedent" and gate == "G0" and len(args) == 2 and args[0] == "--query" and args[1].strip():
        return [op, pid, "--query", " ".join(args[1].split())]
    if op == "bench" and gate == "G3" and len(args) == 6 and args[::2] == ["--tag", "--issn", "--query"]:
        _, tag, _, issn, _, query = args
        # This file contains a JSON array. ar.read_json handles object reports only.
        ladder = json.loads((ar.AR / "venue_tiers.json").read_text(encoding="utf-8"))
        if not isinstance(ladder, list) or not all(isinstance(row, dict) for row in ladder):
            raise ValueError("invalid venue ladder: expected a list of journal records")
        if (re.fullmatch(r"[a-zA-Z0-9-]{1,24}", tag) and issn.strip()
                and any(r.get("issn") == issn for r in ladder) and query.strip()):
            return [op, pid, "--tag", tag, "--issn", issn, "--query", " ".join(query.split())]
    if (op == "set" and len(args) == 6 and args[::2] == ["--accept-level", "--reason", "--bank-token"]
            and args[3].strip() and args[5] == ar.bank_token(p, args[1]) and bank_supported(p, args[1])):
        return [op, pid, *args]
    return None


def apply(pid: str, dec: dict, state: dict, say) -> bool:
    """Apply a terminal decision or enqueue one checked internal operation."""
    if (not _schema_matches(dec, SCHEMA) or dec["project_id"] != pid or not dec["reason"].strip()):
        return False
    reason = " ".join(dec["reason"].split())
    action = dec["decision"]
    with ar.reg_lock():
        reg = ar.load_reg()
        p = next((row for row in projects(reg) if row["id"] == pid), None)
        if p is None or not _eligible(p):
            return True
        state.pop("director_next", None)
        command = None
        if action == "REWORK" and dec["brief"].strip():
            role = {"G1": "prove", "G2": "prove", "G4": "draft"}.get(ar.current_gate(p))
            if role and queued_command(p, ["run", pid, role]):
                path = _brief_file(pid)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(dec["brief"].strip() + "\n", encoding="utf-8")
                command = ["run", pid, role, "--extra", str(path)]
        elif action == "COMMAND" and dec["command"][:1] != ["set"] and "--extra" not in dec["command"]:
            command = queued_command(p, dec["command"])
        elif action == "BANK_LOWER":
            level = dec["accept_level"]
            command = queued_command(p, ["set", pid, "--accept-level", level, "--reason", reason,
                                         "--bank-token", ar.bank_token(p, level)])
        elif action in {"PARK", "WAIT_HUMAN", "KILL"}:
            stage = "KILLED" if action == "KILL" else "PARKED_BLOCKED"
            human = dec["human_note"].strip() or (reason if action == "WAIT_HUMAN" else "")
            _move_out(pid, stage, reason, say, human)
            return True
        if command:
            state["director_next"] = command
            state["launch_hist"] = []
            ar.log("director_queued", pid, decision=action, reason=reason, command=command)
            say(f"DIRECTOR {pid}: queued {command[0]} ({action})")
            return True
        why = f"automatic Director proposed an unusable {action} decision"
        ar.log("director_rejected", pid, decision=action, reason=reason)
        park(pid, why, say, human=f"{why}: {reason}")
        return True
