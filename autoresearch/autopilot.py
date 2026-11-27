#!/usr/bin/env python3
"""Autopilot: drive every active project through the gates without human approval steps.

User instruction (2026-11-25): run the research pipeline fully automatically and as fast as possible.
The gates themselves are unchanged — autopilot only *executes* the mechanical next step that
`ar.py suggest()` names, in parallel across projects. It never submits, emails or posts anything.

    python autoresearch/autopilot.py                 # run until nothing is runnable
    python autoresearch/autopilot.py --jobs 8 --forever
    python autoresearch/autopilot.py --exclude a,b   # leave some projects to the Director

Policies encoded here (each logged to history.jsonl via ar.py):
  * high track, round cap reached without PROVED  -> bank at the weigh level (accept_level), one
    consolidation prove round scoped to the bankable theorems;
  * red-team REVISE_PROOF / verify FAIL            -> one repair prove round (max 2 per project), then re-check;
  * red-team KILL, repeated failures, or a step needing judgment -> put on HOLD (autopilot_hold.json) for the Director;
  * worker backend usage limit                               -> pause all launches, probe every 10 minutes, resume.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

AR = Path(__file__).resolve().parent
ROOT = AR.parent
sys.path.insert(0, str(AR))
import ar  # noqa: E402
import autoscout  # noqa: E402
import autodirector  # noqa: E402

PY = sys.executable
HOLD = AR / "autopilot_hold.json"
STATE = AR / "autopilot_state.json"
LOG = AR / "autopilot.log"
EXCL_FILE = AR / "autopilot_exclude.txt"
RELOAD = AR / "autopilot_reload"   # touch this file to make the running instance exit for a code reload   # re-read every loop; one project id per line
LOCK = AR / "autopilot.lock"
PROMPTS = AR / "prompts"

BANK_BRIEF = PROMPTS / "autopilot_bank.md"
REPAIR_BRIEF = PROMPTS / "autopilot_repair.md"
BANK_BRIEF_TEXT = """Bank round (autopilot). The high-track round cap is reached and the headline target is still open.
Re-scope this paper to the strongest theorems that are ALREADY proved in PROOF_NOTE.md and in RESEARCH_LOG.md
(the open headline becomes a short 'further directions' remark, never a claim). Rewrite PROOF_NOTE.md as a single,
coherent, referee-ready note: precise statements, complete proofs, exact checkers for any computation (small,
standalone, rational/integer arithmetic). Drop anything you cannot make fully rigorous. Report status PROVED iff
every retained main claim is completely proved; list retained claims in main_claims.
"""
REPAIR_BRIEF_TEXT = """Repair round (autopilot). Read redteam.json, redteam_b.json (if present) and verify.json in this
project's run directory. Address EVERY fatal/major issue and every required fix: repair the proof, or narrow the claim
honestly, or drop it. Update PROOF_NOTE.md and the checkers in prove_work/. Report PROVED only if all retained main
claims are completely proved after the repair.
If verify.json is INCONCLUSIVE, read its coverage_gaps: the independent verifier sees ONLY PROOF_NOTE.md, so every
definition, coefficient table, multiplier, case list, certificate and domain it says is missing must be written into
PROOF_NOTE.md itself (an appendix section at its end is fine; large tables may be compact), with enough detail to
re-derive each claim from scratch. A claim that cannot be made self-contained and checkable must be narrowed or dropped.
"""


def _run_nowin(*a, **kw):
    kw.setdefault("creationflags", getattr(subprocess, "CREATE_NO_WINDOW", 0))
    return subprocess.run(*a, **kw)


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
    except Exception:
        return default


def jsave(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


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
            mt.append(f"{f.name}:{int(f.stat().st_mtime)}")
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
    """Available commit (virtual) memory in GB on Windows; large value elsewhere."""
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
        out = _run_nowin(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True, timeout=60)
        g = float((out.stdout or "0").strip().splitlines()[-1]) / 1024
    except Exception:
        g = 0.0
    _PF_CACHE[0], _PF_CACHE[1] = time.time(), g
    return g


MIN_FREE_GB = 16.0
MAX_JOB_S = 6 * 3600          # a job alive longer than this is hung: kill its process tree, count a failure
LOOP_REPEATS = 3              # same step launched this often with an unchanged project state -> no progress
PSEUDO_HOLD_TTL_S = 2 * 3600  # holds on scout/triage pseudo-jobs expire (the next refill round retries)
MAX_DIRECTORS = 2             # concurrent automatic-Director workers


def quota_ok() -> bool:
    try:
        out = _run_nowin([ar.PY if hasattr(ar, "PY") else PY, str(AR / "worker_runner.py"), "--project", "autopilot-probe",
                              "--role", "custom", "--prompt", "Reply with the single word OK.",
                              "--effort", "low", "--timeout", "180"],
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=240)
        txt = (out.stdout or "") + (out.stderr or "")
        return "usage limit" not in txt.lower() and out.returncode == 0
    except Exception:
        return False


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
    words = re.sub(r"[^A-Za-z0-9 \-]", " ", p.get("title", "")).split()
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


def external_busy() -> set[str]:
    """Project ids with an ar.py process alive (e.g. children of an earlier autopilot instance)."""
    try:
        out = _run_nowin(["powershell", "-NoProfile", "-Command",
                              "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ForEach-Object CommandLine"],
                             capture_output=True, text=True, timeout=60).stdout
    except Exception:
        return set()
    busy = set()
    for line in out.splitlines():
        m = re.search(r"ar\.py\W+(?:run|advance|set|bundle|bench)\s+(\S+)", line)
        if m:
            busy.add(m.group(1).strip('"'))
        m = re.search(r"worker_runner\.py .*--project\s+(\S+)", line)
        if m:
            busy.add(m.group(1).strip('"'))
    return busy


PUBLISHER_KEYS = {  # publisher-wide AI policies (journal-specific ones such as E-JC are matched by journal name)
    "elsevier": "elsevier.com", "springer": "springernature.com", "american mathematical society": "ams.org",
    "siam": "siam.org", "taylor": "taylorandfrancis.com", "wiley": "wiley.com", "informs": "informs.org", "institute for operations research": "informs.org",
    "oxford": "academic.oup.com", "cambridge": "cambridge.org", "ieee": "ieee.org",
}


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


def narrow_brief(p: dict) -> Path | None:
    """Write runs/<id>/prompts/autopilot_narrow.md from both red-team reports, or None if a red-team found a fatal flaw."""
    d = ar.rundir(p["id"])
    fixes = []
    for f in ("redteam.json", "redteam_b.json"):
        r = ar.read_json(d / f) or {}
        v = str(r.get("verdict", "")).upper()
        if "KILL" in v or r.get("fatal_issues"):
            return None
        for x in r.get("required_fixes") or []:
            fixes.append(f"- [{f}] {x}")
    if not fixes:
        return None
    out = d / "prompts" / "autopilot_narrow.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    nl = chr(10)
    out.write_text(NARROW_HEAD + "Accept level: " + str(p.get("accept_level", "L2")) + "." + nl + nl
                   + nl.join(fixes) + nl, encoding="utf-8")
    return out


CLAIM_RE = re.compile(r"conjecture|open (problem|question)|question\s*\d|problem\s*\d|resolv|settl|refut|disprov",
                      re.I)


def needs_cold_audit(p: dict, doc: Path) -> bool:
    """Standard-track trigger: claims about a published conjecture/open problem, or an expected level of L2 or more."""
    d = ar.rundir(p["id"])
    head = doc.read_text(encoding="utf-8", errors="replace")[:2500]
    sc = ar.read_json(d / "scout_candidate.json") or {}
    text = " ".join([p.get("title_short", ""), p.get("title", ""), head, str(sc.get("source", "")),
                     str(sc.get("open_status", ""))])
    lv = [int(x) for x in re.findall(r"\bL([0-5])\b", " ".join([str(p.get("accept_level", "")),
                                                                 str(p.get("target_venue", "")),
                                                                 str(sc.get("expected_level", ""))]))]
    return bool(CLAIM_RE.search(text)) or (bool(lv) and max(lv) >= 2)


COLD_TASK = """# Cold adversarial audit (automatic, astra)

You are a hostile expert referee for a respectable journal in this field. Your working directory contains the
proof note PROOF_NOTE.md of project `{pid}` and its Markdown appendices under prove_work/ (no code, no data).
Title: {title}
Earlier reviewers passed it, possibly after a short run; assume they missed something. Read only files in this
directory plus published literature (web search allowed); do not open other project files.

1. Re-derive every non-trivial step yourself instead of accepting the note's assertions; check every quantifier,
   uniformity claim, constant and edge case, and every application of a cited theorem against its hypotheses.
2. Any computation or certificate: write your own independent code (exact integer/rational arithmetic where
   possible; compile C/C++ with `g++ -O2 -static`) and recompute the claimed values on the full stated range, or on a
   substantial independent sample plus all boundary cases if the range is too large; try to break each lemma on
   small explicit examples.
3. Novelty and scope: search the literature (through today) for a prior proof of the same statement or of a
   stronger one, and check whether the note's claims about prior work and about what follows (corollaries,
   consequences for other conjectures) are correct and correctly scoped.
Verdict PASS only if every main claim is fully proved as stated; REVISE_PROOF for fixable gaps or overclaims;
KILL for a false claim or a prior proof of the same statement. List every concrete issue with its location.
"""


def cold_audit_cmd(p: dict, doc: Path) -> list[str]:
    import shutil
    pid = p["id"]
    d = ar.rundir(pid)
    # reuse an unfinished audit folder (same cwd -> worker_runner can resume an interrupted session)
    prev = sorted((d / "cold_audit").glob("2*")) if (d / "cold_audit").exists() else []
    rb = d / "redteam_b.json"
    if prev and time.time() - prev[-1].stat().st_mtime < 48 * 3600 and (
            not rb.exists() or rb.stat().st_mtime < prev[-1].stat().st_mtime):
        w = prev[-1]
    else:
        w = d / "cold_audit" / ar.stamp()
    (w / "prove_work").mkdir(parents=True, exist_ok=True)
    shutil.copy2(doc, w / "PROOF_NOTE.md")
    for f in (d / "prove_work").glob("*.md") if (d / "prove_work").exists() else []:
        shutil.copy2(f, w / "prove_work" / f.name)
    (w / "TASK.md").write_text(COLD_TASK.format(pid=pid, title=p.get("title_short") or p.get("title", pid)),
                               encoding="utf-8")
    return [PY, str(AR / "worker_runner.py"), "--project", f"coldaudit-{pid}", "--role", "custom",
            "--model", "secondary-auditor", "--effort", "xhigh", "--search", "--timeout", "5400",
            "--schema", str(AR / "schemas" / "redteam_verdict.schema.json"),
            "--prompt-file", str(w / "TASK.md"), "--out", str(d / "redteam_b.json"), "--cwd", str(w)]


def reuse_ai_policy(p: dict) -> str | None:
    """Policy text for the primary venue, reused from another project when it covers the same journal or publisher."""
    cal = ar.read_json(ar.rundir(p["id"]) / "calibration.json") or {}
    raw = cal.get("recommended_primary_venue", "") or ""
    m = re.search(r"（([^）]+)）", raw)
    jname = (m.group(1) if m else re.split(r"[(（|/;]", raw)[0]).strip()
    if not jname:
        return None
    tiers = ar.read_json(AR / "venue_tiers.json") or []
    norm = lambda x: re.sub(r"^the\s+", "", x.strip().lower())
    row = next((r for r in tiers if norm(r["name"]) == norm(jname)), None)
    publisher = ((row or {}).get("openalex") or {}).get("publisher", "") or ""
    reg = ar.load_reg()
    projs = reg["projects"] if isinstance(reg["projects"], list) else list(reg["projects"].values())
    pols = [(q["id"], q["ai_policy"]) for q in projs if q.get("ai_policy") and q["id"] != p["id"]]
    for qid, pol in pols:                      # same journal named in an earlier record
        if jname.lower() in pol.lower():
            return f"{pol} [reused from {qid} for {jname}]"
    for key, dom in PUBLISHER_KEYS.items():   # same publisher with a publisher-wide policy
        if key in publisher.lower():
            for qid, pol in pols:
                if dom in pol and "combinatorics.org" not in pol:
                    return f"{pol} [publisher-wide policy reused from {qid} for {jname} ({publisher})]"
    return None


def plan(p: dict, st: dict) -> tuple[str, list[list[str]]] | None:
    """Return (label, [commands run sequentially]) or None if nothing mechanical to do."""
    pid = p["id"]
    s = ar.suggest(p)
    d = ar.rundir(pid)
    g = ar.current_gate(p)
    rep = ar.read_json(d / "prove_report.json") or {}
    pst = st.setdefault(pid, {})

    if pst.get("director_next"):
        return ("director-next", [ar_cmd(*pst.pop("director_next"))])
    if s.startswith("等作者") or s.startswith("Author 20-min") or s == "-":
        return None
    if "KILL" in s:
        hold(pid, "red-team KILL verdict — Director review needed")
        return None
    if s.startswith("ar.py precedent"):
        qf = d / "precedent_query.txt"
        if qf.exists() and qf.read_text(encoding="utf-8").strip():
            return ("precedent", [ar_cmd("precedent", pid, "--query", qf.read_text(encoding="utf-8").strip())])
        hold(pid, f"needs Director judgment: {s}")
        return None
    if s.startswith("speed test solved"):
        # Director policy 2026-11-25 (Rademacher precedent): a 1-hour full proof of a scouted central problem is an
        # extraordinary claim, not a sign of a small problem; keep the high track so it gets weigh + verify + two
        # red-teams + mock referee. The weight check at G1 decides the level.
        return ("g0-keep-high", [ar_cmd("set", pid, "--gate", "G0=PASS", "--stage", "GATE1_MVP", "--reason",
                                        "autopilot: speed test claims a full proof; keep high track for full scrutiny "
                                        "(Director policy 2026-11-25)")])
    if s.startswith("ar.py check"):
        if g == "G3":
            missing = [m for ok, m in ar.requirements(p, "G3") if not ok]
            if len(missing) == 1 and "AI policy" in missing[0]:
                pol = reuse_ai_policy(p)
                if pol:
                    return ("ai-policy", [ar_cmd("set", pid, "--ai-policy", pol, "--reason",
                                                 "autopilot: reuse a publisher AI policy already read by the Director")])
        hold(pid, f"needs Director judgment: {s}")
        return None

    # high track: bank when the round cap is reached (headline open, or PROVED but weigh still says EXTEND)
    if g == "G1" and ar.is_high(p):
        rounds = int(p.get("g1_rounds", 0))
        mx = int(p.get("max_rounds", ar.HIGH_DEFAULTS["max_rounds"]))
        if p.get("accept_level") and rep.get("status") != "PROVED":
            if pst.get("bank_rounds", 0) >= 2:
                hold(pid, "bank consolidation did not reach PROVED twice")
                return None
            pst["bank_rounds"] = pst.get("bank_rounds", 0) + 1
            return ("bank-prove", [ar_cmd("set", pid, "--max-rounds", str(rounds + 1), "--reason", "autopilot bank round"),
                                   ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(BANK_BRIEF)),
                                   ar_cmd("run", pid, "weigh")])
        if not p.get("accept_level") and rounds >= mx and s.startswith(f"ar.py run {pid} prove"):
            wc = ar.read_json(d / "weight_check.json") or {}
            lvl = wc.get("projected_level_as_is") or "L2"
            pst["bank_rounds"] = 1
            return ("bank", [ar_cmd("set", pid, "--accept-level", lvl, "--reason",
                                    f"autopilot: round cap {mx} reached, headline open; bank at weigh level {lvl} (user policy 2026-11-25)"),
                             ar_cmd("set", pid, "--max-rounds", str(rounds + 1), "--reason", "autopilot bank round"),
                             ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(BANK_BRIEF)),
                             ar_cmd("run", pid, "weigh")])

    # second (astra) red-team verdicts are not covered by suggest()
    rb = ar.read_json(d / "redteam_b.json") or {}
    doc = ar.proof_doc(p)
    rb_fresh = bool(rb) and doc is not None and (d / "redteam_b.json").stat().st_mtime >= doc.stat().st_mtime
    if g == "G2" and rb_fresh and rb.get("verdict") == "KILL":
        hold(pid, "second red-team (astra) KILL verdict — Director review needed")
        return None
    if g == "G2" and rb_fresh and rb.get("verdict") == "REVISE_PROOF":
        s = "address red-team required_fixes"
    # standard track: a paper that claims to settle a published conjecture/open problem, or aims at L2+, gets one
    # cold astra audit before leaving G2 (user order 2026-11-26). Its verdict is written as redteam_b.json, so the
    # existing second-red-team handling applies (KILL -> hold -> automatic Director, REVISE -> repair rounds).
    if (g == "G2" and s.startswith("ar.py advance") and p.get("track") != "high" and doc is not None
            and not rb_fresh and needs_cold_audit(p, doc)):
        return ("cold-audit", [cold_audit_cmd(p, doc)])
    # a REVISE verdict older than the proof note is stale: the repair already happened, so re-check first
    # (verify if verify.json is older than the note, else a fresh red-team), instead of repairing again
    if g == "G2" and "address red-team required_fixes" in s and doc is not None and rep.get("status") == "PROVED":
        rt_m = max([(d / f).stat().st_mtime for f in ("redteam.json", "redteam_b.json") if (d / f).exists()] or [0])
        if rt_m < doc.stat().st_mtime:
            vj = d / "verify.json"
            stale_v = not vj.exists() or vj.stat().st_mtime < doc.stat().st_mtime
            s = f"ar.py run {pid} verify" if stale_v else f"ar.py run {pid} redteam"

    if s.startswith("Director: bank at"):
        lvl = re.search(r"bank at (L\d)", s)
        lvl = lvl.group(1) if lvl else "L2"
        return ("bank", [ar_cmd("set", pid, "--accept-level", lvl, "--reason", "autopilot: weigh says BANK_AS_LOWER")])

    if s.startswith("ar.py bench"):
        cmds = bench_plan(p)
        if not cmds:
            hold(pid, "could not pick two ladder journals for Gate-3 benchmarks")
            return None
        return ("bench", cmds)

    if "address red-team required_fixes" in s:
        if pst.get("repairs", 0) == 2:
            brief = narrow_brief(p)
            if brief:   # third and last round: adopt the scope the red-teams accept instead of re-arguing it
                pst["repairs"] = 3
                return ("narrow", [ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(brief))])
        if pst.get("repairs", 0) >= 2:
            hold(pid, "repair rounds (incl. scope-narrowing) did not clear the red-team")
            return None
        pst["repairs"] = pst.get("repairs", 0) + 1
        return ("repair", [ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(REPAIR_BRIEF))])

    # verify FAIL also needs a repair round (suggest keeps saying 'verify')
    ver = ar.read_json(d / "verify.json") or {}
    if g == "G2" and ver.get("verdict") in ("FAIL", "INCONCLUSIVE") and (d / "verify.json").stat().st_mtime >= (ar.proof_doc(p).stat().st_mtime if ar.proof_doc(p) else 0):
        if pst.get("repairs", 0) >= 2:
            hold(pid, "two repair rounds did not clear verification")
            return None
        pst["repairs"] = pst.get("repairs", 0) + 1
        return ("repair", [ar_cmd("run", pid, "prove", "--timeout", "7200", "--extra", str(REPAIR_BRIEF))])

    if s.startswith("Director review of post-draft referee REJECT"):
        hold(pid, "post-draft referee returned REJECT — Director review needed")
        return None
    if g == "G4" and "revise manuscript to resolve post-draft referee" in s:
        if pst.get("draft_revisions", 0) >= 2:
            hold(pid, "two draft revision rounds did not clear post-draft referee major concerns")
            return None
        pst["draft_revisions"] = pst.get("draft_revisions", 0) + 1
        return ("draft-revise", [ar_cmd("run", pid, "draft")])

    m = re.match(r"ar\.py run (\S+) (\w+)", s)
    if m:
        role = m.group(2)
        cmds = [ar_cmd("run", pid, role, *(["--timeout", "7200"] if role == "prove" else []))]
        if "and  ar.py run" in s:
            cmds.append(ar_cmd("run", pid, "redteam2"))
        if role == "prove" and ar.is_high(p) and g == "G1":
            # G1 prove on the high track is always followed by a weight check
            cmds.append(ar_cmd("run", pid, "weigh"))
        return (role, cmds)
    if s.startswith("ar.py advance") and g == "G1" and ar.is_high(p) and not p.get("accept_level"):
        wc_path = d / "weight_check.json"
        doc = ar.proof_doc(p)
        if not wc_path.exists() or not (ar.read_json(wc_path) or {}).get("verdict") or (doc is not None and wc_path.stat().st_mtime < doc.stat().st_mtime):
            return ("weigh", [ar_cmd("run", pid, "weigh")])
        wc = ar.read_json(wc_path) or {}
        if wc.get("verdict") != "L3_READY":
            # PROVED but not L3_READY: another round toward next_target, or bank at the cap
            rounds = int(p.get("g1_rounds", 0))
            mx = int(p.get("max_rounds", ar.HIGH_DEFAULTS["max_rounds"]))
            if wc.get("verdict") == "BANK_AS_LOWER" or rounds >= mx:
                lvl = wc.get("projected_level_as_is") or "L2"
                return ("bank", [ar_cmd("set", pid, "--accept-level", lvl, "--reason",
                                        f"autopilot: PROVED, weigh {wc.get('verdict')} at round {rounds}/{mx}; bank at {lvl}")])
            return ("prove", [ar_cmd("run", pid, "prove", "--timeout", "7200"), ar_cmd("run", pid, "weigh")])
    if s.startswith("ar.py advance"):
        return ("advance", [ar_cmd("advance", pid)])
    if s.startswith("ar.py bundle"):
        return ("bundle", [ar_cmd("bundle", pid)])
    if s.startswith("ar.py promote"):
        return None  # reserve projects are promoted by the Director
    hold(pid, f"unrecognised suggestion: {s}")
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--forever", action="store_true")
    ap.add_argument("--exclude", default="")
    ap.add_argument("--poll", type=int, default=60)
    ap.add_argument("--no-refill", action="store_true", help="do not scout/open new projects when WIP slots are free")
    ap.add_argument("--ensure", action="store_true",
                    help="watchdog mode: if an instance is already running, exit quietly without touching anything")
    args = ap.parse_args()
    if sys.stderr is None or sys.stdout is None:  # started windowless (pythonw / scheduled task)
        _con = open(AR / "autopilot_console.log", "a", encoding="utf-8", buffering=1)
        sys.stdout = sys.stdout or _con
        sys.stderr = sys.stderr or _con
    excl0 = {x for x in args.exclude.split(",") if x}
    # single instance: a second invocation hands everything to the running one (clears the dynamic exclude list)
    import msvcrt
    lockf = open(LOCK, "a+")
    try:
        msvcrt.locking(lockf.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        if args.ensure:
            return 0
        EXCL_FILE.write_text("", encoding="utf-8")
        say("another autopilot instance is running: cleared autopilot_exclude.txt so it takes over all projects; exiting")
        return 0
    BANK_BRIEF.write_text(BANK_BRIEF_TEXT, encoding="utf-8")
    REPAIR_BRIEF.write_text(REPAIR_BRIEF_TEXT, encoding="utf-8")
    st = jload(STATE, {})
    running: dict[str, tuple[subprocess.Popen, Path, str]] = {}
    started: dict[str, float] = {}
    paused_until = 0.0
    fails: dict[str, int] = st.setdefault("_fails", {})
    say(f"autopilot start jobs={args.jobs} exclude={sorted(excl0)} (+ {EXCL_FILE.name})")
    while True:
        # concurrency follows registry max_jobs (user 2026-11-26: WIP 10), so no supervisor restart is needed
        try:
            args.jobs = max(args.jobs, int(ar.load_reg().get("max_jobs", args.jobs)))
        except Exception:
            pass
        # reap finished jobs
        for pid, (proc, logf, label) in list(running.items()):
            if proc.poll() is None:
                if time.time() - started.get(pid, time.time()) > MAX_JOB_S:
                    say(f"HUNG {pid}/{label}: alive > {MAX_JOB_S // 3600} h, killing its process tree")
                    _run_nowin(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
                    try:
                        proc.wait(timeout=60)
                    except Exception:
                        pass
                continue
            del running[pid]
            started.pop(pid, None)
            txt = logf.read_text(encoding="utf-8", errors="replace") if logf.exists() else ""
            if "usage limit" in txt.lower():
                paused_until = time.time() + 600
                # undo the per-project counters for a run that never happened
                for k in ("repairs", "bank_rounds"):
                    if label in ("repair", "narrow", "bank-prove", "bank") and st.get(pid, {}).get(k):
                        st[pid][k] -= 1
                say(f"QUOTA: worker backend usage limit during {pid}/{label}; pausing launches")
            elif (proc.returncode != 0 or "run failed" in txt) and any(k in txt for k in NET_ERRORS):
                # transient network trouble with the worker backend backend: retry later, do not count toward a HOLD
                for k in ("repairs", "bank_rounds"):
                    if label in ("repair", "narrow", "bank-prove", "bank") and st.get(pid, {}).get(k):
                        st[pid][k] -= 1
                paused_until = max(paused_until, time.time() + 120)
                say(f"NET: transient connection error during {pid}/{label}; will retry (not counted as a failure)")
            elif pid.startswith("_dir_"):
                tp = pid[5:]
                tst = st.setdefault(tp, {})
                n = tst.get("director_rounds", 0) + 1
                dec = ar.read_json(autodirector.decision_file(tp, n)) or {}
                if proc.returncode == 0 and dec.get("decision"):
                    fails[pid] = 0
                    tst["director_rounds"] = n
                    autodirector.apply(tp, dec, tst, say)
                    unhold(tp)
                else:
                    fails[pid] = fails.get(pid, 0) + 1
                    say(f"FAIL {pid}/director rc={proc.returncode} (#{fails[pid]}) log={ar.rel(logf)}")
                    if fails[pid] >= 3:
                        autodirector.park(tp, "automatic Director failed 3 times", say,
                                          human="director worker failed 3 times; hold was: "
                                          + str(jload(HOLD, {}).get(tp, {}).get("why", "?")))
                        unhold(tp)
                        fails[pid] = 0
            elif proc.returncode != 0 or "run failed" in txt:
                fails[pid] = fails.get(pid, 0) + 1
                say(f"FAIL {pid}/{label} rc={proc.returncode} (#{fails[pid]}) log={ar.rel(logf)}")
                if fails[pid] >= 3:
                    hold(pid, f"3 consecutive failures, last {label}")
            else:
                fails[pid] = 0
                say(f"DONE {pid}/{label}")
            jsave(STATE, st)

        if RELOAD.exists():
            # graceful hand-over to new code: exit now, leave running jobs alive (the next instance sees them via
            # external_busy and resumes from the files they write); the supervisor/watchdog restarts autopilot.
            RELOAD.unlink()
            say(f"RELOAD requested: exiting so the supervisor restarts on new code; {len(running)} job(s) left running")
            jsave(STATE, st)
            return 0
        if time.time() < paused_until:
            time.sleep(args.poll)
            continue
        if paused_until and not running:
            if not quota_ok():
                say("QUOTA: still limited; next probe in 10 min")
                paused_until = time.time() + 600
                continue
            paused_until = 0.0
            say("QUOTA: available again, resuming")

        if free_commit_gb() < MIN_FREE_GB:
            say(f"MEMORY: only {free_commit_gb():.1f} GB commit available (< {MIN_FREE_GB}); not launching new jobs")
            mem_since = st.setdefault("_mem_low_since", time.time())
            if time.time() - mem_since > 1800 and not st.get("_mem_todo"):
                with autodirector.HUMAN_TODO.open("a", encoding="utf-8") as fh:
                    fh.write(f"- [{ar.stamp()}] MEMORY: autopilot paused > 30 min, commit available "
                             f"{free_commit_gb():.1f} GB < {MIN_FREE_GB} GB; close a large program or enlarge the page file" + chr(10))
                st["_mem_todo"] = True
                jsave(STATE, st)
            time.sleep(args.poll * 5)
            continue
        if st.pop("_mem_low_since", None) is not None:
            st.pop("_mem_todo", None)
            say("MEMORY: enough commit available again, resuming launches")
        excl = excl0 | {x.strip() for x in (EXCL_FILE.read_text(encoding="utf-8").splitlines() if EXCL_FILE.exists() else []) if x.strip()}
        reg = ar.load_reg()
        holds = jload(HOLD, {})
        launched = 0
        ext = external_busy()

        def launch(jid: str, label: str, cmds: list[list[str]], logdir: Path) -> None:
            nonlocal launched
            logdir.mkdir(parents=True, exist_ok=True)
            logf = logdir / f"{ar.stamp()}_{label}.log"
            script = " && ".join(subprocess.list2cmdline(c) for c in cmds)
            proc = subprocess.Popen(script, shell=True, cwd=str(ROOT), stdout=logf.open("w", encoding="utf-8"),
                                    stderr=subprocess.STDOUT,
                                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            running[jid] = (proc, logf, label)
            started[jid] = time.time()
            launched += 1
            say(f"START {jid}/{label}: {script[:220]}")
            jsave(STATE, st)
            time.sleep(3)

        # ---- pipeline refill (user order 2026-11-25): free WIP slots -> scout -> triage -> new projects
        if not args.no_refill:
            sc = st.setdefault("_refill", {})
            scouting = [j for j in running if j.startswith("_scout_")]
            if sc.get("phase") in ("scouting", "triage") and any(
                    x.startswith(("scout-", "triage-") ) and x.endswith(Path(sc["dir"]).name.lower()) for x in ext):
                pass  # workers of this round still alive (e.g. from a previous autopilot instance)
            elif sc.get("phase") == "scouting" and not scouting:
                rd = Path(sc["dir"])
                if any(rd.glob("scout_*.json")) and "_triage" not in holds:
                    need = max(1, autoscout.need_slots(reg))
                    (rd / "triage_task.md").write_text(autoscout.triage_task(reg, rd, need), encoding="utf-8")
                    sc.update(phase="triage", need=need)
                    launch("_triage", "triage", [autoscout.triage_cmd(rd)], rd)
                elif not any(rd.glob("scout_*.json")):
                    say("REFILL: no scout report produced; retry after cooldown")
                    sc.update(phase=None, cooldown_until=time.time() + autoscout.EMPTY_ROUND_COOLDOWN_S)
            elif sc.get("phase") == "triage" and "_triage" not in running:
                rd = Path(sc["dir"])
                if (rd / "triage.json").exists() and (rd / "triage.json").stat().st_size > 0:
                    made = autoscout.create_projects(rd, autoscout.need_slots(ar.load_reg()), say)
                    say(f"REFILL: round {rd.name} done, {len(made)} new project(s): {made}")
                    sc.update(phase=None, last_round=rd.name,
                              cooldown_until=0 if made else time.time() + autoscout.EMPTY_ROUND_COOLDOWN_S)
                    reg = ar.load_reg()
                elif "_triage" not in holds:
                    sc.update(phase="scouting")   # triage failed: relaunch it next loop (3 failures -> HOLD)
                jsave(STATE, st)
            # free slot + a RESERVE project waiting -> promote it at once (scouting yields ~1 project per round)
            reserves = [q for q in (reg["projects"] if isinstance(reg["projects"], list) else reg["projects"].values())
                        if q["stage"] == "RESERVE" and not q.get("parked_by_user")]
            if reserves and autoscout.need_slots(reg) > 0:
                reserves.sort(key=lambda q: (ar.domain_bucket(q.get("domain")) == autoscout.COMB_KEY,
                                             q.get("track") != "high"))
                q = reserves[0]
                out = _run_nowin(ar_cmd("promote", q["id"]), capture_output=True, text=True, encoding="utf-8", errors="replace")
                say(f"REFILL: promoted reserve {q['id']} rc={out.returncode}")
                if out.returncode != 0:
                    _run_nowin(ar_cmd("set", q["id"], "--notes", "autopilot: promote failed; " + (out.stdout or "")[-200:]),
                               capture_output=True)
                    q["parked_by_user"] = True   # do not retry this loop
                reg = ar.load_reg()
            if (not sc.get("phase") and time.time() >= sc.get("cooldown_until", 0)
                  and autoscout.need_slots(reg) > 0 and time.time() >= paused_until):
                rd = autoscout.new_round_dir()
                buckets = autoscout.pick_buckets(reg, sc.get("recent", []))
                sc.update(phase="scouting", dir=str(rd), started=now(),
                          recent=(sc.get("recent", []) + [b[0] for b in buckets])[-8:])
                say(f"REFILL: {autoscout.need_slots(reg)} free slot(s); scouting round {rd.name} "
                    f"buckets={[b[0] for b in buckets]}")
                for b in buckets:
                    (rd / f"task_{b[0]}.md").write_text(autoscout.scout_task(reg, b), encoding="utf-8")
                    launch(f"_scout_{b[0]}", "scout", [autoscout.scout_cmd(rd, b)], rd)
        # ---- automatic Director (user order 2026-11-26): no hold waits for a human
        byid = {q["id"]: q for q in (reg["projects"] if isinstance(reg["projects"], list) else reg["projects"].values())}
        for hid, h in list(holds.items()):
            try:
                hts = datetime.strptime(h.get("ts", ""), "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()
            except ValueError:
                hts = time.time()
            if hid.startswith("_"):
                if time.time() - hts > PSEUDO_HOLD_TTL_S:
                    unhold(hid)
                    fails[hid] = 0
                    say(f"HOLD expired for pseudo-job {hid}")
                continue
            q = byid.get(hid)
            if q is None or q["stage"] not in ar.ACTIVE | {"SCOUT"}:
                unhold(hid)
                continue
            if hid in excl or hid in running or hid in ext or f"_dir_{hid}" in running or f"director-{hid}" in ext:
                continue
            hst = st.setdefault(hid, {})
            n = hst.get("director_rounds", 0)
            if n >= autodirector.MAX_ROUNDS:
                autodirector.park(hid, f"hold after {n} automatic Director rounds: {h.get('why', '')}", say,
                                  human=f"parked after {n} director rounds; last hold: {h.get('why', '')}")
                unhold(hid)
                continue
            if sum(j.startswith("_dir_") for j in running) >= MAX_DIRECTORS or len(running) >= args.jobs:
                continue
            loglines = [ln for ln in (AR / "autopilot.log").read_text(encoding="utf-8", errors="replace")
                        .splitlines()[-3000:] if hid in ln]
            tf = autodirector.task(q, h.get("why", ""), loglines, n)
            launch(f"_dir_{hid}", "director", [autodirector.cmd(hid, tf)], autodirector.workdir(hid))
        holds = jload(HOLD, {})

        for p in reg["projects"] if isinstance(reg["projects"], list) else reg["projects"].values():
            pid = p["id"]
            if pid in running or pid in excl or pid in holds or pid in ext or len(running) >= args.jobs:
                continue
            if p.get("parked_by_user"):
                continue
            pl = plan(p, st)
            if not pl:
                continue
            label, cmds = pl
            # generic no-progress detector: the same step relaunched with an unchanged project state is a loop
            pst = st.setdefault(pid, {})
            fp = progress_fp(p)
            hist = pst.setdefault("launch_hist", [])
            if sum(1 for x in hist if x == [label, fp]) >= LOOP_REPEATS:
                hold(pid, f"no progress: '{label}' launched {LOOP_REPEATS} times with an unchanged project state (tooling loop?)")
                pst["launch_hist"] = []
                continue
            hist.append([label, fp])
            pst["launch_hist"] = hist[-12:]
            launch(pid, label, cmds, ar.rundir(pid) / "autopilot")
        if not running and not launched:
            if args.forever:
                time.sleep(args.poll * 5)
                continue
            say("autopilot idle: nothing runnable (see autopilot_hold.json for items needing the Director)")
            return 0
        time.sleep(args.poll)


if __name__ == "__main__":
    sys.exit(main())
