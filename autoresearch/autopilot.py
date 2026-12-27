#!/usr/bin/env python3
"""Autopilot: drive every active project through the gates without human approval steps.

User instruction (2026-11-25): run the research pipeline fully automatically and as fast as possible.
The gates themselves are unchanged — autopilot only *executes* the mechanical next step that
`ar.py suggest()` names, in parallel across projects. It never submits, emails or posts anything.

    python autoresearch/autopilot.py                 # run until nothing is runnable
    python autoresearch/autopilot.py --jobs 8 --forever
    python autoresearch/autopilot.py --exclude a,b   # leave some projects to the Director

Policies encoded here (each logged to history.jsonl via ar.py):
  * G1 proof budget exhausted -> bank an evidenced, completed lower-tier result or hold for disposition;
  * red-team REVISE_PROOF / verify FAIL            -> one repair prove round (max 2 per project), then re-check;
  * red-team KILL, repeated failures, or a step needing judgment -> put on HOLD (autopilot_hold.json) for the Director;
  * worker backend usage limit                               -> pause all launches, probe every 10 minutes, resume.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from collections import Counter, deque
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

AR = Path(__file__).resolve().parent
ROOT = AR.parent
sys.path.insert(0, str(AR))
import ar  # noqa: E402
import autoscout  # noqa: E402
import paper_flow
import l4_flow  # noqa: E402
import track_budget  # noqa: E402
import autodirector  # noqa: E402
import precedent_gate  # noqa: E402
from autopilot_process import cli_offline, unclaimed_offer, external_busy, instance_lock, linux_available_gb, start_process, stop_process  # noqa: E402

PY = sys.executable
HOLD = AR / "autopilot_hold.json"
STATE = AR / "autopilot_state.json"
LOG = AR / "autopilot.log"
EXCL_FILE = AR / "autopilot_exclude.txt"
RELOAD = AR / "autopilot_reload"  # drain active jobs, then exit for a code reload
LOCK = AR / "autopilot.lock"
PROMPTS = AR / "prompts"

REPAIR_BRIEF = PROMPTS / "autopilot_repair.md"
NET_ERRORS = ("stream disconnected", "os error 10061", "failed to connect to Responses", "error sending request",
              "Connection reset", "timed out waiting for", "503 Service Unavailable", "502 Bad Gateway")


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def say(msg: str) -> None:
    line = f"{now()}  {msg}"
    print(line, flush=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(line + "\n")


def jload(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def jsave(path: Path, data) -> None:
    out = tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False)
    tmp = Path(out.name)
    try:
        with out:
            json.dump(data, out, ensure_ascii=False, indent=2)
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def ar_cmd(*args: str) -> list[str]:
    return [PY, str(AR / "ar.py"), *args]


def unhold(pid: str) -> None:
    h = jload(HOLD, {})
    if h.pop(pid, None) is not None:
        jsave(HOLD, h)


def progress_fp(p: dict) -> str:
    """Fingerprint of a project's state: registry entry (minus timestamps), suggestion, evidence-file mtimes."""
    entry = {k: v for k, v in p.items() if not re.search(r"updated|_ts$|time|stamp", k)}
    d = ar.rundir(p["id"])
    mt = []
    if d.exists():
        for f in sorted(d.glob("*.json")) + sorted(d.glob("*.md")):
            if f.name.startswith("bench_") or "autopilot" in f.name:
                continue   # bench files are rewritten by the very loop we want to detect
            mt.append(f"{f.name}:{f.stat().st_mtime_ns}")
    import hashlib
    blob = json.dumps(entry, sort_keys=True, ensure_ascii=False) + ar.suggest(p) + "|".join(mt)
    return hashlib.sha1(blob.encode("utf-8")).hexdigest()[:16]


def hold(pid: str, why: str) -> None:
    h = jload(HOLD, {})
    if pid not in h:
        h[pid] = {"ts": now(), "why": why}
        jsave(HOLD, h)
        say(f"HOLD {pid}: {why}")


def free_commit_gb() -> float:
    """Available memory in GiB, constrained by the Linux cgroup or Windows commit."""
    if sys.platform.startswith("linux"):
        return linux_available_gb()
    if os.name != "nt":
        return float("inf")
    try:
        import ctypes

        class MS(ctypes.Structure):
            _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                        ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                        ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                        ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                        ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]
        m = MS(); m.dwLength = ctypes.sizeof(MS)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        return m.ullAvailPageFile / 2**30 + pagefile_growth_gb()
    except Exception:
        return 1e9


_PF_CACHE = [0.0, 0.0]   # [checked_at, growth_gb]


def pagefile_growth_gb() -> float:
    """Room a manually sized page file can still grow into (max size minus allocated), cached for 10 min.
    Windows grows the page file on demand, so this commit is really available (user set 32-96 GB, 2026-11-26)."""
    if time.time() - _PF_CACHE[0] < 600:
        return _PF_CACHE[1]
    g = 0.0
    try:
        ps = ("$s=Get-CimInstance Win32_PageFileSetting; $u=Get-CimInstance Win32_PageFileUsage; "
              "$m=($s|Measure-Object MaximumSize -Sum).Sum; $a=($u|Measure-Object AllocatedBaseSize -Sum).Sum; "
              "[math]::Max(0,$m-$a)")
        out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True,
                             text=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
        g = float((out.stdout or "0").strip().splitlines()[-1]) / 1024
    except Exception:
        g = 0.0
    _PF_CACHE[0], _PF_CACHE[1] = time.time(), g
    return g


MIN_FREE_GB = 16.0 if os.name == "nt" else 1.0
MAX_JOB_S = 6 * 3600          # a job alive longer than this is hung: kill its process tree, count a failure
LOOP_REPEATS = 3              # same step launched this often with an unchanged project state -> no progress
PSEUDO_HOLD_TTL_S = 2 * 3600  # holds on scout/triage pseudo-jobs expire (the next refill round retries)
MAX_DIRECTORS = 2             # concurrent automatic-Director workers


def quota_ok() -> bool:
    cmd = [PY, str(AR / "worker_runner.py"), "--project", "autopilot-probe", "--role", "custom",
           "--prompt", "Reply with the single word OK.", "--effort", "low", "--timeout", "180"]
    with tempfile.TemporaryFile() as out:
        try:
            proc = start_process(cmd, ROOT, out)
        except OSError:
            return False
        try:
            rc = proc.wait(timeout=240)
        except subprocess.TimeoutExpired:
            return False
        finally:
            stop_process(proc)
        out.seek(0)
        return rc == 0 and b"usage limit" not in out.read().lower()


def bench_plan(p: dict) -> list[list[str]] | None:
    """Pick >=2 ladder journals for Gate-3 benchmarks from the weigh/calibration text or registry fields."""
    d = ar.rundir(p["id"])
    texts = []
    wc = ar.read_json(d / "weight_check.json") or {}
    texts.append(str(wc.get("projected_venue_as_is", "")))
    for k in ("target_venue", "primary_venue", "venue", "backup_venue"):
        if p.get(k):
            texts.append(str(p[k]))
    rows = json.loads((AR / "venue_tiers.json").read_text(encoding="utf-8"))
    found: list[dict] = []
    blob = ar._norm_venue(" ".join(texts))
    for row in sorted(rows, key=lambda r: -len(r["name"])):
        c = ar._norm_venue(row["name"])
        if c and re.search(rf"(?<![a-z]){re.escape(c)}(?![a-z])", blob) and row not in found:
            found.append(row)
            blob = blob.replace(c, " ")
    have = {str(b.get("issn", "")).strip() for b in ar.benches(p["id"]) if b["n"] >= 5}
    if len(found) < 2:
        # fallback: same-level journals of the same field as the first match
        if found:
            same = [r for r in rows if r["level"] == found[0]["level"] and r["field"] == found[0]["field"] and r not in found]
            found += same[: 2 - len(found)]
    if len(found) < 2:
        return None
    words = re.sub(r"[^A-Za-z0-9 \-]", " ", p.get("title") or p.get("title_short") or "").split()
    query = " ".join(w for w in words if len(w) > 3)[:80] or p["id"].replace("-", " ")
    cmds = []
    for r in found[:3]:
        if str(r.get("issn", "")).strip() in have:
            continue
        # unique tag: initials of the journal name + last ISSN digits (names like "Mathematics of ..." /
        # "Mathematical ..." used to collide on a 10-letter prefix and overwrite each other forever)
        initials = "".join(w[0] for w in re.findall(r"[A-Za-z]+", r["name"]) if w.lower() not in ("of", "and", "the", "on", "in", "for")).lower()
        tag = (initials[:8] + re.sub(r"[^0-9xX]", "", r["issn"])[-4:]).lower() or "j" + str(len(cmds))
        cmds.append(ar_cmd("bench", p["id"], "--tag", tag, "--issn", r["issn"], "--query", query))
    return cmds


NARROW_HEAD = """Director scope-narrowing round (autopilot, final repair round). Two repair rounds did not clear the
red-team, but neither red-team found a fatal mathematical error: the remaining issues are scope, attribution and
reproducibility. In this round, DO NOT try to extend the result or re-argue the contested scope. Instead:
(1) adopt the restricted / conditional statement the red-teams say is actually proved, in the title, abstract-level
    summary, theorem list and every summary sentence of PROOF_NOTE.md (open parts become clearly labelled remarks or
    conjectures, never claims);
(2) credit every prior result the red-teams name, and mark consequences of known theorems as corollaries;
(3) make every certificate script fail explicitly (sys.exit(1) / raise) instead of relying on `assert`, so it cannot
    pass under `python -O`, and make the verification guide name the exact commands;
(4) fix every stale reference.
The banked target is an honest paper at the project's accept level; a narrower, fully correct theorem set is the goal.
Report PROVED only if every retained main claim is completely proved. Required fixes from the two red-teams follow.
"""


def narrow_brief(p: dict, *, preview: bool = False) -> Path | None:
    """Write runs/<id>/prompts/autopilot_narrow.md from both red-team reports, or None if a red-team found a fatal flaw."""
    d = ar.rundir(p["id"])
    fixes = []
    for f in ("redteam.json", "redteam_b.json"):
        r = ar.read_json(d / f) or {}
        v = str(r.get("verdict", "")).upper()
        if ("KILL" in v or r.get("fatal_issues")
                or any(x.get("severity") == "FATAL" for x in r.get("correctness_issues", []))):
            return None
        for x in r.get("required_fixes") or []:
            fixes.append(f"- [{f}] {x}")
    if not fixes:
        return None
    out = d / "prompts" / "autopilot_narrow.md"
    if preview:
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    nl = chr(10)
    out.write_text(NARROW_HEAD + "Accept level: " + str(p.get("accept_level", "L2")) + "." + nl + nl
                   + nl.join(fixes) + nl, encoding="utf-8")
    return out


needs_cold_audit = ar.needs_cold_audit


def cold_audit_cmd(p: dict) -> list[str]:
    # Both tracks use the orchestrator's isolated review and version binding.
    return ar_cmd("run", p["id"], "redteam2")


def plan(p: dict, st: dict, *, preview: bool = False) -> tuple[str, list[list[str]]] | None:
    """Return (label, [commands run sequentially]) or None if nothing mechanical to do."""
    record_hold = (lambda _pid, _reason: None) if preview else hold
    pid = p["id"]
    s = ar.suggest(p)
    d = ar.rundir(pid)
    g = ar.current_gate(p)
    rep = ar.read_json(d / "prove_report.json") or {}
    pst = st.setdefault(pid, {})

    def review_exhausted(role):
        if role not in ar.review_seats.MODELS:
            return False
        inputs = ar.lineage.inputs(ar, p, role)
        attempts = p.get("review_attempts", {}).get(role, {}).get(inputs, 0)
        if attempts < LOOP_REPEATS:
            return False
        record_hold(pid, f"{role} exhausted {attempts} reviews of unchanged inputs")
        return True

    if paper_flow.enabled() and paper_flow.stopped(pid):
        return None
    if s == f"ar.py advance {pid}  (reopen changed evidence)":
        # Stale G0 evidence takes precedence over queued continuations and cached L4 reviews.
        if not preview:
            pst.pop("resume_weigh", None)
            pst.pop("director_next", None)
        return ("reopen", [ar_cmd("advance", pid)])
    if (pst.get("resume_weigh") and g == "G1" and ar.is_high(p)
            and dict(ar.lineage.run_status(ar, p, "G1")).get("prove")):
        if not preview:
            pst.pop("resume_weigh", None)
        return ("weigh", [ar_cmd("run", pid, "weigh")])
    if (paper_flow.enabled() and g == "G1" and s.startswith(f"ar.py run {pid} weigh")
            and ar.progress_review.pending(p)):
        return ("weigh", [ar_cmd("run", pid, "weigh")])
    if (paper_flow.enabled() and g == "G1" and not p.get("paper_child")
            and (s.startswith("G1 stop:") or (ar.proof_stop(p) and l4_flow.enabled()
                                              and l4_flow.scope_state(p) == "NARROWER"))
            and (approval := paper_flow.approved(p)) and not approval.get("admission_error")):
        return None  # Preserve the approved candidate until refill has an idle slot.
    if paper_flow.enabled() and g == "G1" and paper_flow.needs(p, "partial"):
        return ("paper-review", [[PY, str(AR / "paper_flow.py"), "--project", pid]])
    if l4_flow.enabled():
        opportunity = l4_flow.plan(p, s, preview)
        if opportunity:
            return opportunity

    if s == f"literature_review.py --project {pid}":
        return ("literature-review", [[PY, str(AR / "literature_review.py"), "--project", pid]])
    if g == "G3" and s == f"policy_review.py --project {pid}":
        return ar.policy_review.plan(ar, p, preview=preview)
    if g == "G3" and s.startswith("AI policy PENDING"):
        return None  # No Director override. A fresh review can retry after the cooldown.
    for verdict in ("WAIT", "PRIOR_FOUND"):
        reason = f"literature_review={verdict}"
        if s == f"ar.py set {pid} --stage PARKED_BLOCKED --reason {reason}":
            return ("park-literature", [ar_cmd("set", pid, "--stage", "PARKED_BLOCKED",
                                              "--reason", reason)])
    if s.startswith("speed test solved"):
        if (AR / "require_priority_review").is_file():
            import review_routes
            record_hold(pid, review_routes.PROOF_PARK)
        else:
            record_hold(pid, "G0 speed test claims a full proof; human review of the track and evidence is required")
        return None
    if pst.get("director_next"):
        action = autodirector.queued_command(p, pst["director_next"])
        if not action:
            pst.pop("director_next")
            record_hold(pid, "unsafe automatic Director action requires review")
            return None
        if action[0] == "run" and ar.review_seats.unavailable(AR, action[2]):
            return None  # retain Director action until its required model is available
        if action[0] == "run" and review_exhausted(action[2]):
            if not preview:
                pst.pop("director_next")
            return None
        return ("director-next", [ar_cmd(*action)])
    if s.startswith("等作者") or s.startswith("Author 20-min") or s == "-":
        return None
    if "KILL" in s:
        record_hold(pid, "red-team KILL verdict — Director review needed")
        return None
    if s.startswith("ar.py precedent"):
        qf = d / "precedent_query.txt"
        if qf.exists() and qf.read_text(encoding="utf-8").strip():
            return ("precedent", [ar_cmd("precedent", pid, "--query", qf.read_text(encoding="utf-8").strip())])
        record_hold(pid, f"needs Director judgment: {s}")
        return None
    if s.startswith("ar.py check"):
        record_hold(pid, f"needs Director judgment: {s}")
        return None

    # Never turn an incomplete result into an accepted tier or increase its proof budget.
    if g == "G1" and s.startswith((f"ar.py run {pid} prove", "Director: bank at", "G1 stop:")):
        stop = ar.proof_stop(p)
        wc = ar.read_json(d / "weight_check.json") or {}
        bank = s.startswith("Director: bank at")
        if bank or stop:
            level = wc.get("projected_level_as_is")
            if (not ar.current_bank(p)
                    and autodirector.bank_supported(p, level, at_cap=bool(stop))):
                return ("bank", [ar_cmd("set", pid, "--accept-level", level, "--reason",
                                        f"autopilot: {stop or 'BANK_AS_LOWER'}; completed proof at {level}",
                                        "--bank-token", ar.bank_token(p, level))])
            record_hold(pid, f"{stop or 'BANK_AS_LOWER'}: no verified G1 result eligible for automatic banking")
            return None
        if ar.is_high(p) and wc.get("verdict") == "EXTEND" and not str(wc.get("next_target") or "").strip():
            return ("weigh", [ar_cmd("run", pid, "weigh")])

    # second (astra) red-team verdicts are not covered by suggest()
    rb = ar.read_json(d / "redteam_b.json") or {}
    doc = ar.proof_doc(p)
    rb_fresh = (g == "G2" and bool(rb) and dict(ar.lineage.run_status(ar, p, "G2")).get("redteam2"))
    if g == "G2" and rb_fresh and rb.get("verdict") == "KILL":
        record_hold(pid, "second red-team (astra) KILL verdict — Director review needed")
        return None
    if g == "G2" and rb_fresh and rb.get("verdict") == "REVISE_PROOF":
        s = "address red-team required_fixes"
    # a REVISE verdict older than the proof note is stale: the repair already happened, so re-check first
    # (verify if verify.json is older than the note, else a fresh red-team), instead of repairing again
    if g == "G2" and "address red-team required_fixes" in s and doc is not None and rep.get("status") == "PROVED":
        rt_m = max([(d / f).stat().st_mtime for f in ("redteam.json", "redteam_b.json") if (d / f).exists()] or [0])
        if rt_m < doc.stat().st_mtime:
            vj = d / "verify.json"
            stale_v = not vj.exists() or vj.stat().st_mtime < doc.stat().st_mtime
            s = f"ar.py run {pid} verify" if stale_v else f"ar.py run {pid} redteam"

    if s.startswith("ar.py bench"):
        cmds = bench_plan(p)
        if not cmds:
            record_hold(pid, "could not pick two ladder journals for Gate-3 benchmarks")
            return None
        return ("bench", cmds)

    if "address red-team required_fixes" in s:
        if int(p.get("g2_repairs", 0)) >= 2:
            record_hold(pid, "G2 repair budget exhausted")
            return None
        if pst.get("repairs", 0) == 2:
            brief = narrow_brief(p, preview=preview)
            if brief:   # third and last round: adopt the scope the red-teams accept instead of re-arguing it
                pst["repairs"] = 3
                return ("narrow", [ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(brief))])
        if pst.get("repairs", 0) >= 2:
            record_hold(pid, "repair rounds (incl. scope-narrowing) did not clear the red-team")
            return None
        pst["repairs"] = pst.get("repairs", 0) + 1
        return ("repair", [ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(REPAIR_BRIEF))])

    # verify FAIL also needs a repair round (suggest keeps saying 'verify')
    ver = ar.read_json(d / "verify.json") or {}
    if (g == "G2" and ver.get("verdict") in ("FAIL", "INCONCLUSIVE")
            and dict(ar.lineage.run_status(ar, p, "G2")).get("verify")):
        if max(pst.get("repairs", 0), int(p.get("g2_repairs", 0))) >= 2:
            record_hold(pid, "two repair rounds did not clear verification")
            return None
        pst["repairs"] = pst.get("repairs", 0) + 1
        return ("repair", [ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(REPAIR_BRIEF))])

    if s.startswith("Director review of post-draft referee REJECT"):
        record_hold(pid, "post-draft referee returned REJECT — Director review needed")
        return None
    if g == "G4" and "revise manuscript to resolve post-draft referee" in s:
        if pst.get("draft_revisions", 0) >= 2:
            record_hold(pid, "two draft revision rounds did not clear post-draft referee major concerns")
            return None
        pst["draft_revisions"] = pst.get("draft_revisions", 0) + 1
        return ("draft-revise", [ar_cmd("run", pid, "draft")])

    m = re.match(r"ar\.py run (\S+) (\w+)", s)
    if m:
        role = m.group(2)
        if ar.review_seats.unavailable(AR, role) or review_exhausted(role):
            return None
        cmds = [ar_cmd("run", pid, role, *(["--timeout", "7200"] if role == "prove" else []))]
        if role == "redteam2" and not ar.is_high(p):
            return ("cold-audit", [cold_audit_cmd(p)])
        if role == "prove" and ar.is_high(p) and g == "G1":
            # G1 prove on the high track is always followed by a weight check
            cmds.append(ar_cmd("run", pid, "weigh"))
        return (role, cmds)
    if s.startswith("ar.py advance"):
        return ("advance", [ar_cmd("advance", pid)])
    if s.startswith("ar.py bundle"):
        return ("bundle", [ar_cmd("bundle", pid)])
    if s.startswith("ar.py promote"):
        return None  # reserve projects are promoted by the Director
    record_hold(pid, f"unrecognised suggestion: {s}")
    return None


def projects(reg: dict):
    ps = reg["projects"]
    return ps if isinstance(ps, list) else ps.values()


def exclusions(initial: set[str]) -> set[str]:
    try:
        return initial | {x.strip() for x in EXCL_FILE.read_text(encoding="utf-8").splitlines() if x.strip()}
    except FileNotFoundError:
        return initial


@dataclass
class Job:
    proc: subprocess.Popen
    log: Path
    label: str
    remaining: deque[list[str]]
    started: float
    previous: dict


class Scheduler:
    def __init__(self, args):
        self.args = args
        self.initial_exclusions = {x.strip() for x in args.exclude.split(",") if x.strip()}
        self.state = jload(STATE, {})
        self.fails = self.state.setdefault("_fails", {})
        self.running: dict[str, Job] = {}
        self.external: Counter[str] = Counter()
        self.job_limit = args.jobs
        self.launches = 0
        self.paused_until = 0.0
        self.quota_paused = False
        self.shutdown = False
        self.draining = False

    def save(self) -> None:
        self.state["_job_limit"] = self.job_limit
        jsave(STATE, self.state)

    def capacity(self) -> bool:
        return (len(self.running) + self.external.total() < self.job_limit
                and (self.args.max_launches is None or self.launches < self.args.max_launches))

    def fail(self, jid: str, label: str, reason: str) -> None:
        attempts = self.fails[jid] = self.fails.get(jid, 0) + 1
        say(f"FAIL {jid}/{label} (#{attempts}): {reason}")
        if attempts >= 3:
            hold(jid, f"3 consecutive failures, last {label}: {reason}")

    def launch(self, jid: str, label: str, commands: list[list[str]], logdir: Path, previous=None) -> bool:
        if (ROOT / "session/paused").exists() or not self.capacity() or jid in self.running:
            return False
        try:
            logdir.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(prefix=f"{ar.stamp()}_{label}_", suffix=".log", dir=logdir,
                                             delete=False) as out:
                log = Path(out.name)
                proc = start_process(commands[0], ROOT, out)
        except OSError as exc:
            if previous is not None:
                self.state[jid] = previous
            self.fail(jid, label, str(exc))
            return False
        self.running[jid] = Job(proc, log, label, deque(commands[1:]), time.monotonic(), previous or {})
        window = getattr(self.args, "rolling_window", None)
        if window and self.launches % window == 0:
            say(f"WINDOW {self.launches // window + 1}: first launch {self.launches + 1}, no drain")
        self.launches += 1
        say(f"START {jid}/{label}")
        self.save()
        return True

    def reap(self) -> None:
        for jid, job in list(self.running.items()):
            rc = job.proc.poll()
            timed_out = rc is None and time.monotonic() - job.started > MAX_JOB_S
            if rc is None and not timed_out:
                continue
            stop_process(job.proc)
            with job.log.open("rb") as log:
                log.seek(max(0, job.log.stat().st_size - 65536))
                output = log.read().decode("utf-8", errors="replace").lower()
            failed = timed_out or rc != 0 or any(line.startswith("run failed (") for line in output.splitlines())
            if job.label == "reopen" and rc == 1 and "reopened " in output:
                failed = False  # ar.cmd_advance reports invalidation as non-advancement
            if (ROOT / "session/paused").exists():
                self.draining = True
            offline = cli_offline(ROOT)
            if not failed and job.remaining and (offline or self.draining or RELOAD.exists()):
                if job.remaining[0][-1] == "weigh":
                    self.state.setdefault(jid,{})["resume_weigh"] = True
            if not failed and job.remaining and not offline and not self.draining and not RELOAD.exists():
                try:
                    with job.log.open("ab") as log:
                        job.proc = start_process(job.remaining.popleft(), ROOT, log)
                    continue
                except OSError as exc:
                    self.fail(jid, job.label, str(exc))
                    del self.running[jid]
                    continue
            del self.running[jid]
            if failed and (unclaimed := unclaimed_offer(ROOT, job.log.name)):
                if not jid.startswith("_"):
                    if unclaimed == "weigh" and job.label == "prove":
                        # The preceding proof was delivered and must not run twice.
                        self.state.setdefault(jid, {})["resume_weigh"] = True
                    else:
                        self.state[jid] = job.previous
                say(f"DEFER {jid}/{unclaimed}: no assignment, no research attempt charged")
                self.paused_until = max(self.paused_until, time.monotonic() + 5)
                self.save()
                continue
            if (not timed_out and rc == ar.review_seats.DEFERRED
                    and job.label in ("redteam", "redteam2", "cold-audit", "director-next")):
                self.state[jid] = job.previous
                say(f"DEFER {jid}: cold seat unavailable or unclaimed, no research attempt charged")
                self.save()
                continue
            if (not timed_out and job.label in ("precedent", "bench", "director-crossref")
                    and rc in (precedent_gate.TEMPFAIL, precedent_gate.NO_MATCH)
                    and "crossref" in output):
                if rc == precedent_gate.TEMPFAIL:
                    self.state[jid] = job.previous
                    say(f"DEFER {jid}: Crossref busy or cooling down, see {job.log}")
                else:
                    self.state[jid].pop("director_next", None)
                    hold(jid, f"No usable Crossref results, review query and evidence in {job.log}")
            elif failed and ("usage limit" in output or any(err.lower() in output for err in NET_ERRORS)):
                if not jid.startswith("_"):
                    self.state[jid] = job.previous
                self.discard_refill_output(jid)
                quota = "usage limit" in output
                self.quota_paused |= quota
                self.paused_until = max(self.paused_until, time.monotonic() + (600 if quota else 120))
                say(f"{'QUOTA' if quota else 'NET'}: pausing launches after {jid}/{job.label}")
            else:
                reason = "process timed out" if timed_out else f"exit {rc}"
                try:
                    complete = self.complete(jid, job.label) if not failed else False
                except (Exception, SystemExit) as exc:
                    # A single post-processing failure must not terminate unrelated live offers.
                    complete = False
                    reason = f"{type(exc).__name__}: {exc}"
                if complete:
                    self.fails[jid] = 0
                    say(f"DONE {jid}/{job.label}")
                else:
                    self.discard_refill_output(jid)
                    self.fail(jid, job.label, f"{reason}; log={ar.rel(job.log)}")
            self.save()

    def discard_refill_output(self, jid: str) -> None:
        sc = self.state.get("_refill", {})
        if sc.get("dir") and (jid == "_triage" or jid.startswith("_scout_")):
            name = "triage.json" if jid == "_triage" else f"scout_{jid.removeprefix('_scout_')}.json"
            (Path(sc["dir"]) / name).unlink(missing_ok=True)

    def complete(self, jid: str, label: str) -> bool:
        if jid.startswith("_dir_"):
            pid = jid.removeprefix("_dir_")
            pst = self.state.setdefault(pid, {})
            rounds = pst.get("director_rounds", 0)
            decision = autodirector.read_decision(pid, rounds + 1)
            if not decision:
                return False
            if not autodirector.apply(pid, decision, pst, say):
                return False
            pst["director_rounds"] = rounds + 1
            unhold(pid)
        elif label in ("director-next", "director-crossref"):
            self.state[jid].pop("director_next", None)
        elif label == "scout":
            sc = self.state["_refill"]
            return jid.removeprefix("_scout_") in autoscout.valid_scout_reports(Path(sc["dir"]))
        elif label == "triage":
            return self.accept_triage(Path(self.state["_refill"]["dir"]))
        return True

    def refill(self, reg: dict, excl: set[str], holds: dict) -> None:
        sc = self.state.setdefault("_refill", {})
        need = autoscout.need_slots(reg)
        if need and l4_flow.enabled():
            blocked = excl | holds.keys() | self.external.keys() | self.running.keys()
            if resumed := l4_flow.resume_screening(blocked):
                say(f"Independent citation check due for {resumed}, restored previous stage")
                return
        if paper_flow.enabled() and any(p.get("paper_decisions") and not p.get("paper_child")
                                        for p in reg["projects"]):
            child = paper_flow.admit(excl | holds.keys() | self.external.keys() | self.running.keys())
            if child:
                say(f"Standalone theorem: {child} starts at SCOUT, all gates pending")
                return
        if need and l4_flow.enabled():
            blocked = excl | holds.keys() | self.external.keys() | self.running.keys()
            blocked.update(jid.removeprefix("_dir_") for jid in list(blocked) if jid.startswith("_dir_"))
            child = l4_flow.admit_extension(blocked)
            if child:
                say(f"L4: admitted {child} with all gates pending")
                return
        if sc.get("phase") in {"scouting", "triage"}:
            # Preserve completed reports while another admission occupies the
            # last slot. No retries or new triage work until a vacancy returns.
            if not need:
                return
            rd = Path(sc["dir"])
            if any(key.startswith(("scout-", "triage-")) and key.endswith(rd.name.lower()) for key in self.external):
                return
            if sc["phase"] == "triage" and "_triage" not in self.running:
                if self.accept_triage(rd):
                    return
                if "_triage" in holds:
                    self.finish_refill(rd, cooldown=True)
                    return
                sc["phase"] = "scouting"
            if sc["phase"] != "scouting":
                return
            reports = autoscout.valid_scout_reports(rd)
            pending = [b for b in sc.get("buckets", []) if b[0] not in reports and f"_scout_{b[0]}" not in holds]
            if l4_flow.enabled() and not sc.get("targets"):
                sc["targets"] = self.scout_targets(reg, pending)
            for bucket in pending:
                jid = f"_scout_{bucket[0]}"
                if self.capacity() and jid not in self.running:
                    task = autoscout.scout_task(reg, bucket)
                    if period := sc.get("source_period"):
                        task += (f"\nUse open questions first {period} for this independent search. "
                                 "Check later work up to the present without date restrictions. "
                                 "Exclude all problems already in the portfolio. Empty results are welcome.\n")
                    target = sc.get("targets", {}).get(bucket[0])
                    if target:
                        task += (f"\nGive priority to credible {target} full results. A different L3+ "
                                 "target or no candidate is preferable to inflating a level.\n")
                    (rd / f"task_{bucket[0]}.md").write_text(task, encoding="utf-8")
                    self.launch(jid, "scout", [autoscout.scout_cmd(rd, bucket)], rd)
            if pending or any(jid.startswith("_scout_") for jid in self.running):
                return
            if all(report.get("candidates") == [] for report in reports.values()) or "_triage" in holds:
                self.finish_refill(rd, cooldown=True)
                return
            if self.capacity():
                task = autoscout.triage_task(reg, rd, need)
                if l4_flow.enabled():
                    levels = self.tracks(reg)
                    counts = Counter(levels[q["id"]] for q in projects(reg) if ar.in_wip(q))
                    task += (f"\nEffective portfolio {dict(counts)}, target {track_budget.quotas(reg['wip_limit'])}. "
                             "Prefer unmet levels among equally credible choices. Never inflate tiers.\n")
                (rd / "triage_task.md").write_text(task, encoding="utf-8")
                if self.launch("_triage", "triage", [autoscout.triage_cmd(rd)], rd):
                    sc["phase"] = "triage"
            return
        if not need or not self.capacity():
            return
        reserves = [q for q in projects(reg) if q["stage"] == "RESERVE" and not q.get("parked_by_user")
                    and not {q["id"], "_dir_" + q["id"], "_review_" + q["id"], "director-" + q["id"],
                             "coldaudit-" + q["id"]}.intersection(excl | holds.keys() | self.external.keys() | self.running.keys())]
        if reserves:
            reserves.sort(key=lambda q: (not q.get("deferred_for"), ar.domain_bucket(q.get("domain")) == autoscout.COMB_KEY,
                                         q.get("track") != "high"))
            pid = reserves[0]["id"]
            self.launch(pid, "promote", [ar_cmd("promote", pid)], ar.rundir(pid) / "autopilot")
            return
        request = AR / "refill_request.json"
        if request.exists() and not sc.get("periods"):
            # Save before consuming the marker. A crash between these steps
            # must not replay the same expansion twice.
            payload = jload(request, {})
            if payload and sc.get("request_id") != payload["id"]:
                sc.update(request_id=payload["id"], periods=payload["periods"][:3])
                self.save()
            request.unlink(missing_ok=True)
        if not any(job.label == "promote" for job in self.running.values()) and (
                sc.get("periods") or time.time() >= sc.get("cooldown_until", 0)):
            rd = autoscout.new_round_dir()
            buckets = autoscout.pick_buckets(reg, sc.get("recent", []))
            if not buckets:
                self.finish_refill(rd, cooldown=True)
                return
            period = sc["periods"].pop(0) if sc.get("periods") else None
            if period:
                buckets = buckets[:need]
                (rd / "source_period.txt").write_text(period, encoding="utf-8")
            sc.update(phase="scouting", source_period=period, targets={}, dir=str(rd), buckets=buckets, started=now(),
                      recent=(sc.get("recent", []) + [b[0] for b in buckets])[-8:])
            self.save()
            self.refill(reg, excl, holds)

    def accept_triage(self, rd: Path) -> bool:
        if not autoscout.read_triage(rd):
            return False
        need = autoscout.need_slots(ar.load_reg())
        if not need:
            return True  # Delivery succeeded. Keep phase=triage for deferred admission.
        made = autoscout.create_projects(rd, need, say)
        if not made and not autoscout.need_slots(ar.load_reg()):
            return True  # Lost the last slot under the admission lock.
        say(f"REFILL: round {rd.name} finished with {len(made)} new projects")
        self.finish_refill(rd, cooldown=not made)
        return True

    def finish_refill(self, rd: Path, *, cooldown: bool) -> None:
        self.state["_refill"].update(phase=None, last_round=rd.name,
                                     cooldown_until=time.time() + autoscout.EMPTY_ROUND_COOLDOWN_S if cooldown else 0)

    def direct(self, reg: dict, excl: set[str], holds: dict) -> None:
        byid = {q["id"]: q for q in projects(reg)}
        for hid, entry in holds.items():
            if hid.startswith("_"):
                try:
                    since = datetime.strptime(entry["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
                except (KeyError, ValueError):
                    continue
                if time.time() - since > PSEUDO_HOLD_TTL_S:
                    unhold(hid)
                    self.fails[hid] = 0
                    say(f"HOLD expired for {hid}")
                continue
            q = byid.get(hid)
            if q is None or q["stage"] not in ar.ACTIVE | {"SCOUT", "RESERVE"}:
                unhold(hid)
                continue
            jid = f"_dir_{hid}"
            if (hid in excl or q.get("parked_by_user") or hid in self.running or hid in self.external
                    or jid in self.running or f"director-{hid}" in self.external or q["stage"] == "RESERVE"):
                continue
            try:
                if ar.suggest(q).startswith("speed test solved"):
                    reason = "G0 speed test claims a proof. Independently check novelty, depth and track before resuming."
                    if (AR / "require_priority_review").is_file():
                        import review_routes
                        autodirector.park(hid, review_routes.PROOF_PARK, say)
                    else:
                        autodirector.park(hid, reason, say, human=reason)
                    unhold(hid)
                    continue
                rounds = self.state.setdefault(hid, {}).get("director_rounds", 0)
                if rounds >= autodirector.MAX_ROUNDS or self.fails.get(jid, 0) >= 3:
                    reason = f"automatic Director exhausted its attempts; last hold: {entry.get('why', '')}"
                    autodirector.park(hid, reason, say, human=reason)
                    unhold(hid)
                    continue
                if not self.capacity() or sum(j.startswith("_dir_") for j in self.running) >= MAX_DIRECTORS:
                    continue
                with LOG.open(encoding="utf-8", errors="replace") as logf:
                    loglines = [line for line in deque(logf, maxlen=3000) if hid in line]
                tf = autodirector.task(q, entry.get("why", ""), loglines, rounds)
                autodirector.decision_file(hid, rounds + 1).unlink(missing_ok=True)
                self.launch(jid, "director", [autodirector.cmd(hid, tf)], autodirector.workdir(hid))
            except (OSError, ValueError, RuntimeError, SystemExit) as exc:
                self.fail(jid, "director", str(exc))

    def schedule_reviews(self, reg: dict, excl: set[str], holds: dict) -> None:
        # Same capacity and process accounting as other jobs. Parked proofs
        # consume reviewer slots, never a new research slot or a gate pass.
        if not (AR / "require_priority_review").is_file():
            return
        import review_routes
        for p in sorted(projects(reg), key=paper_flow.rank):
            if not self.capacity():
                return
            pid = p["id"]
            jid = "_review_" + pid
            if (p.get("stage") != "PARKED_BLOCKED" or p.get("parked_by_user")
                    or any(k in group for k in (pid, jid, "_dir_" + pid)
                           for group in (excl, holds, self.running, self.external))):
                continue
            try:
                module = review_routes.route(p, ar.HIST)
                if module:
                    self.launch(jid, module, [[PY, str(AR / (module + ".py")), "--project", pid]],
                                ar.rundir(pid) / "autopilot")
            except (OSError, ValueError, RuntimeError, KeyError, TypeError) as exc:
                self.fail(jid, "review", str(exc))

    def tracks(self, reg):
        tracks = {}
        for p in projects(reg):
            if p["stage"] in ar.PIPELINE and not ar.waiting_review(p):
                try:
                    tracks[p["id"]] = l4_flow.track(p)
                    if (tracks[p["id"]] != "L5" and p["id"] not in self.running and p["stage"] in {"GATE1_MVP","GATE2_VERIFY"}
                            and l4_flow.allowed(p,"upgrade") and not l4_flow.cached(p,"upgrade")
                            and not l4_flow.disputed(p)):
                        tracks[p["id"]] = "L4"
                except (KeyError, TypeError, OSError, ValueError):
                    tracks[p["id"]] = "L3"  # plan checks the receipt before any work
        return tracks

    def scout_targets(self, reg, buckets):
        tracks = self.tracks(reg)
        counts = Counter(tracks[p["id"]] for p in projects(reg) if ar.in_wip(p))
        targets = {}
        for key, _ in buckets:
            target = track_budget.choose(max(reg["wip_limit"], counts.total() + 1), counts,
                                         ("L3", "L4", "L5"))
            counts[target] += 1
            targets[key] = target
        return targets

    def occupied(self, tracks):
        targets = self.state.get("_refill", {}).get("targets", {})
        def level(jid):
            if jid.startswith("_scout_"):
                return targets.get(jid[7:], "support")
            if jid in self.running and self.running[jid].label == "l4-upgrade":
                return "L4"
            return tracks.get(jid.removeprefix("_dir_"), "support")
        return Counter(level(k) for k in [*self.running, *self.external.elements()])

    def ordered(self, reg, excl, holds):
        if not l4_flow.enabled():
            yield from projects(reg)
            return
        tracks = self.tracks(reg)
        queues = {}
        for p in projects(reg):
            pid = p["id"]
            if pid in tracks and pid not in self.running and pid not in excl and pid not in holds:
                queues.setdefault(tracks[pid], []).append(p)
        # The least recently served project wins within its lane. Recalculate after
        # every attempt because a cooldown, lock or hold may have consumed no slot.
        for items in queues.values():
            items.sort(key=lambda p: (paper_flow.rank(p), self.state.get(p["id"], {}).get("served", 0)), reverse=True)
        while self.capacity() and queues:
            occupied = self.occupied(tracks)
            available = self.job_limit - occupied.pop("support", 0)
            if available < 3:
                # Zero integer quotas must still receive time in small pools.
                served = self.state.setdefault("_lane_launches", {})
                # Bound the compensation after long runs of borrowed capacity.
                if sum(served.values()) >= 20:
                    served.clear()
                lane = min(queues, key=lambda x: served.get(x, 0) / track_budget.quotas(20)[x])
            else:
                lane = track_budget.choose(available, occupied, queues)
            chosen = queues[lane].pop()
            yield chosen
            if available < 3 and chosen["id"] in self.running:
                served[lane] = served.get(lane,0)+1
            if not queues[lane]:
                del queues[lane]
        used = self.occupied(tracks)
        self.state["_tracks"] = dict(targets=track_budget.quotas(self.job_limit),
                                     effective=track_budget.quotas(max(0,self.job_limit-used["support"])),
                                     occupied=dict(used), projects=tracks, ts=now())

    def reconcile_reviews(self, reg, excl, holds):
        """Move only model-blocked G2 tasks off WIP. Never skip a stage.

        Re-enter in FIFO order before refill. A changed proof takes the ordinary
        reopening path once a slot is available. No live offer may be displaced.
        """
        if not ar.review_seats.enabled(AR):
            return reg
        busy = set(self.running) | set(self.external) | set(excl) | set(holds)
        def movable(p):
            pid = p["id"]
            return (p["stage"] == "GATE2_VERIFY" and not p.get("parked_by_user")
                    and not busy.intersection({pid, "_dir_"+pid, "_review_"+pid,
                                               "director-"+pid, "coldaudit-"+pid}))
        def model_block(p):
            # plan() can legitimately prefer verification/repair or an outstanding
            # scope check over the review suggested by ar.py.
            suggestion = ar.suggest(p)
            for role in ar.review_seats.MODELS:
                if (suggestion.split()[:4] == ["ar.py", "run", p["id"], role]
                        and ar.review_seats.unavailable(AR, role)
                        and plan(p, copy.deepcopy(self.state), preview=True) is None):
                    return role
            return None
        if not any(movable(p) for p in projects(reg)):
            return reg
        candidates = {}
        for p in projects(reg):
            if not movable(p):
                continue
            wait = ar.review_seats.model_policy.wait_route(p)
            if wait and wait != p["review_wait"]:
                # Only an idle wait is movable. Existing ticket bindings never change.
                candidates[p["id"]] = (p, None)
                continue
            if wait and ar.review_seats.unavailable(AR, wait["role"]):
                continue
            try:
                role = model_block(p)
                if role or ar.waiting_review(p):
                    candidates[p["id"]] = (p, role)
            except (OSError, ValueError, KeyError, TypeError):
                continue  # normal scheduling handles malformed inputs
        if not candidates:
            return reg
        changes = []
        with ar.reg_lock():
            fresh = ar.load_reg()
            waiting = sum(ar.waiting_review(p) for p in projects(fresh))
            bound = int(fresh.get("review_wait_limit", fresh["wip_limit"]))
            queue, blocked = [], []
            for p in projects(fresh):
                if p["id"] not in candidates:
                    continue
                old, role = candidates[p["id"]]
                if p != old or not movable(p):
                    continue
                if ar.waiting_review(p):
                    route = ar.review_seats.model_policy.wait_route(p)
                    if route != p["review_wait"]:
                        p["review_wait"] = route
                        changes.append(("review_rerouted", p["id"], route))
                    if not role and not ar.review_seats.unavailable(AR, route["role"]):
                        queue.append(p)
                elif role and ar.review_seats.unavailable(AR, role):
                    blocked.append((p, role))
            # Swap in one registry write, even when both limits are saturated.
            queue.sort(key=lambda p: str(p["review_wait"].get("since") or ""))
            spare = max(0, bound - waiting)
            room = int(fresh["wip_limit"]) - sum(ar.in_wip(p) for p in projects(fresh))
            swaps = max(0, len(queue) + min(room, 0) - max(0, waiting - bound))
            for p, role in blocked[:spare + swaps]:
                p["review_wait"] = dict(role=role, model=ar.review_seats.MODELS[role], since=ar.now())
                changes.append(("review_wait", p["id"], p["review_wait"]))
            for p in queue[:autoscout.need_slots(fresh)]:
                changes.append(("review_resumed", p["id"], p.pop("review_wait")))
            if changes:
                ar.save_reg(fresh)
                for event, pid, meta in changes:
                    ar.log(event, pid, **meta)
                    say(f"{event} {pid} {meta['model']}")
            return fresh

    def schedule_projects(self, reg: dict, excl: set[str], holds: dict) -> None:
        for p in self.ordered(reg, excl, holds):
            if ar.waiting_review(p):
                continue
            if not self.capacity():
                break
            pid = p["id"]
            if (pid in self.running or pid in excl or pid in holds or pid in self.external
                    or f"coldaudit-{pid}" in self.external or f"director-{pid}" in self.external or p.get("parked_by_user")):
                continue
            previous = copy.deepcopy(self.state.get(pid, {}))
            try:
                planned = plan(p, self.state)
                if not planned:
                    continue
                label, commands = planned
                if commands and len(commands[0]) >= 3 and commands[0][2] in {"precedent", "bench"}:
                    if precedent_gate.cooling_down() or any(
                            j.label in {"precedent", "bench", "director-crossref"} for j in self.running.values()):
                        self.state[pid] = previous
                        continue
                    if label == "director-next":
                        label = "director-crossref"
                pst = self.state[pid]
                fp = progress_fp(p)
                hist = pst.setdefault("launch_hist", [])
                if hist.count([label, fp]) >= LOOP_REPEATS:
                    hold(pid, f"no progress after {LOOP_REPEATS} attempts at {label}")
                    pst["launch_hist"] = []
                    continue
                pst["launch_hist"] = (hist + [[label, fp]])[-12:]
                if self.launch(pid, label, commands, ar.rundir(pid) / "autopilot", previous):
                    pst["served"] = time.time()
            except (OSError, ValueError, RuntimeError, SystemExit, KeyError, TypeError) as exc:
                self.state[pid] = previous
                self.fail(pid, "plan", str(exc))

    def run(self) -> int:
        say(f"autopilot start jobs={self.args.jobs} exclude={sorted(self.initial_exclusions)}")
        draining = False
        while not self.shutdown:
            if (ROOT / "session/paused").exists():
                self.shutdown = True
                break
            self.reap()
            if RELOAD.exists():
                RELOAD.unlink(missing_ok=True)
                draining = self.draining = True
                say(f"RELOAD requested: draining {len(self.running)} jobs")
            if draining or (self.args.max_launches is not None and self.launches >= self.args.max_launches):
                if not self.running:
                    if "_tracks" in self.state:
                        self.state["_tracks"].update(occupied={}, ts=now())
                        self.save()
                    return 0
            elif time.monotonic() >= self.paused_until and not cli_offline(ROOT):
                available = free_commit_gb()
                if available < self.args.min_free_gb:
                    say(f"MEMORY: {available:.1f} GiB available; launch threshold is {self.args.min_free_gb:.1f} GiB")
                    if not self.running and not self.args.forever:
                        return 0
                else:
                    own = {job.proc.pid for job in self.running.values()}
                    self.external = Counter(external_busy(AR, own))
                    reg = ar.load_reg()
                    try:
                        self.job_limit = min(self.args.jobs, max(0, int(reg.get("max_jobs", self.args.jobs))))
                    except (OverflowError, TypeError, ValueError):
                        self.job_limit = self.args.jobs
                    if self.quota_paused and not self.running and self.capacity():
                        self.quota_paused = not quota_ok()
                        self.paused_until = time.monotonic() + 600 if self.quota_paused else 0
                        say("QUOTA: still limited" if self.quota_paused else "QUOTA: resuming launches")
                    if not self.quota_paused:
                        excl = exclusions(self.initial_exclusions)
                        holds = jload(HOLD, {})
                        reg = self.reconcile_reviews(reg, excl, holds)
                        if not self.args.no_refill and "_refill" not in holds and self.capacity():
                            try:
                                self.refill(reg, excl, holds)
                                self.fails["_refill"] = 0
                                reg = ar.load_reg()
                            except (OSError, ValueError, RuntimeError, SystemExit, KeyError, TypeError) as exc:
                                self.fail("_refill", "refill", str(exc))
                        self.direct(reg, excl, holds)
                        before = jload(HOLD, {})
                        fresh = ar.load_reg()
                        self.schedule_reviews(fresh, excl, before)
                        self.schedule_projects(fresh, excl, before)
                        self.save()
                        if not self.running and not self.external and not self.args.forever:
                            # A new hold needs a Director pass. Parking can free a refill slot.
                            if jload(HOLD, {}).keys() - before.keys():
                                continue
                            if not self.args.no_refill and autoscout.need_slots(ar.load_reg()) > autoscout.need_slots(reg):
                                continue
                            say("autopilot idle: no jobs launched in this pass")
                            return 0
            wake_at = time.monotonic() + self.args.poll
            while not self.shutdown and time.monotonic() < wake_at:
                time.sleep(min(0.25, max(0, wake_at - time.monotonic())))
        return 0


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["review-relay"]:
        if __package__:
            from . import review_relay
        else:
            import review_relay
        return review_relay.main(argv[1:])
    ap = argparse.ArgumentParser(epilog="For the isolated review queue use: autopilot.py review-relay --help")
    ap.add_argument("--jobs", type=int, default=8, help="maximum concurrent jobs including refill and Director")
    ap.add_argument("--forever", action="store_true")
    ap.add_argument("--rolling-window", type=int, help="log windows without draining active jobs")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--poll", type=float, default=60)
    ap.add_argument("--min-free-gb", type=float, default=MIN_FREE_GB, help="minimum available memory in GiB")
    ap.add_argument("--no-refill", action="store_true", help="do not scout or open projects")
    ap.add_argument("--ensure", action="store_true", help="exit quietly if another instance is running")
    ap.add_argument("--dry-run", action="store_true", help="show existing projects' next actions without writes or workers")
    ap.add_argument("--max-launches", type=int, help="drain and stop after launching this many jobs")
    args = ap.parse_args(argv)
    if args.jobs < 1 or not 0 < args.poll < float("inf") or not 0 <= args.min_free_gb < float("inf"):
        ap.error("--jobs and --poll must be positive, and --min-free-gb must be nonnegative")
    if args.rolling_window is not None and (args.rolling_window < 1 or args.max_launches is not None):
        ap.error("--rolling-window must be positive and cannot be combined with --max-launches")
    if args.max_launches is not None and args.max_launches < 1:
        ap.error("--max-launches must be positive")
    if args.dry_run:
        state = jload(STATE, {})
        skip = exclusions({x.strip() for x in args.exclude.split(",") if x.strip()}) | jload(HOLD, {}).keys()
        for p in projects(ar.load_reg()):
            if p["id"] not in skip and not p.get("parked_by_user"):
                action = plan(p, state, preview=True)
                print(f"{p['id']}: {action[0] if action else ar.suggest(p)}")
        return 0
    with instance_lock(LOCK) as acquired:
        if not acquired:
            if not args.ensure:
                print("another autopilot instance is running", file=sys.stderr)
            return 0
        if sys.stderr is None or sys.stdout is None:
            console = (AR / "autopilot_console.log").open("a", encoding="utf-8", buffering=1)
            sys.stdout = sys.stdout or console
            sys.stderr = sys.stderr or console
        scheduler = Scheduler(args)

        def shutdown(_signum, _frame):
            scheduler.shutdown = True

        old_sigterm = signal.signal(signal.SIGTERM, shutdown)
        old_sigint = signal.signal(signal.SIGINT, shutdown)
        try:
            return scheduler.run()
        finally:
            signal.signal(signal.SIGTERM, old_sigterm)
            signal.signal(signal.SIGINT, old_sigint)
            for job in scheduler.running.values():
                stop_process(job.proc)


if __name__ == "__main__":
    sys.exit(main())
