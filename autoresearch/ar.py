#!/usr/bin/env python3
"""AutoResearch 2.0 orchestrator: one CLI that drives the 5-gate pipeline.

The registry (autoresearch/registry.json) stays the single source of truth.
This tool adds what the loose scripts lacked:
  * evidence-based gate checks (files in autoresearch/runs/<id>/, not claims),
  * a state machine that only advances when the current gate's evidence passes,
  * WIP-limit and "no premature LaTeX" enforcement,
  * role prompts assembled from the project's own artifacts,
  * worker runs that are archived, schema-validated and ingested into the registry,
  * an append-only audit trail (autoresearch/history.jsonl).

Typical loop (Director):
    python autoresearch/ar.py status            # what to do next, per project
    python autoresearch/ar.py check <id>        # evidence for the current gate
    python autoresearch/ar.py run <id> <role>   # prove|verify|redteam|calibrate|draft
    python autoresearch/ar.py advance <id>      # only succeeds when evidence passes
    python autoresearch/dashboard.py            # refresh BOARD.md / CURRENT_RESEARCH.txt
"""

from __future__ import annotations

import argparse
import contextlib
import datetime as dt
import json
import os
import re
import time
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AR = ROOT / "autoresearch"
REG = AR / "registry.json"
RUNS = AR / "runs"
HIST = AR / "history.jsonl"
SCHEMAS = AR / "schemas"
TEMPLATES = AR / "templates"
PY = sys.executable

GATES = ["G0", "G1", "G2", "G3", "G4"]
GATE_STAGE = {
    "G0": "SCOUT",
    "G1": "GATE1_MVP",
    "G2": "GATE2_VERIFY",
    "G3": "GATE3_CALIBRATE",
    "G4": "GATE4_DRAFT",
}
STAGE_GATE = {v: k for k, v in GATE_STAGE.items()}
ACTIVE = {"GATE1_MVP", "GATE2_VERIFY", "GATE3_CALIBRATE", "GATE4_DRAFT"}
PIPELINE = ["SCOUT", *sorted(ACTIVE, key=lambda s: GATES.index(STAGE_GATE[s])), "READY_FOR_AUTHOR"]
OTHER_STAGES = {
    "RESERVE", "SUBMITTED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "KILLED",
    "RETARGET_LETTER", "HOLD_FOR_ARXIV", "AWAITING_AUTHOR",
}
LEGACY_STAGES = {"SUBMITTED", "UNDER_REVIEW", "ACCEPTED", "REJECTED", "KILLED"}

ROLES = {
    # sandbox, effort, timeout(s), schema, output file, web search
    "prove": dict(sandbox="workspace-write", effort="xhigh", timeout=2400,
                  schema="prove_report.schema.json", out="prove_report.json", search=True),
    "verify": dict(sandbox="workspace-write", effort="high", timeout=2400,
                   schema="verify_report.schema.json", out="verify.json", search=False),
    "redteam": dict(sandbox="read-only", effort="high", timeout=1800,
                    schema="redteam_verdict.schema.json", out="redteam.json", search=True),
    "calibrate": dict(sandbox="read-only", effort="high", timeout=1200,
                      schema="venue_calibration.schema.json", out="calibration.json", search=False),
    "draft": dict(sandbox="workspace-write", effort="high", timeout=3600,
                  schema="draft_report.schema.json", out="draft_report.json", search=True),
    # --- high track ("冲击档") only; see RESEARCH_WORKFLOW.md "High track" ---
    "speedtest": dict(sandbox="workspace-write", effort="high", timeout=3600,
                      schema="prove_report.schema.json", out="speedtest_report.json", search=True),
    "weigh": dict(sandbox="read-only", effort="high", timeout=1500,
                  schema="weight_check.schema.json", out="weight_check.json", search=True),
    "redteam2": dict(sandbox="read-only", effort="high", timeout=2400, model="secondary-auditor",
                     schema="redteam_verdict.schema.json", out="redteam_b.json", search=True),
    "referee": dict(sandbox="read-only", effort="high", timeout=2400,
                    schema="referee_report.schema.json", out="referee_report.json", search=True),
    "referee_draft": dict(sandbox="read-only", effort="high", timeout=2400,
                          schema="referee_report.schema.json", out="referee_post_draft.json", search=True),
    # Gate-3 entry, both tracks (user 2026-11-27): original target vs final theorem + fresh literature search
    "scope": dict(sandbox="read-only", effort="high", timeout=2400,
                  schema="scope_check.schema.json", out="scope_check.json", search=True),
}
# referee_draft runs for every track since 2026-11-27 (user: post-draft referee mandatory for all Gate-4 papers)
HIGH_ONLY_ROLES = {"speedtest", "weigh", "redteam2", "referee"}
SCOPE_RULE_STAGES = {"GATE3_CALIBRATE"}  # scope check applies to projects entering Gate 3 (not retroactive)
LEVEL_ORDER = {f"L{i}": i for i in range(6)}
HIGH_DEFAULTS = {"max_rounds": 8, "stall_limit": 2}  # prove rounds cap; consecutive no-new-idea rounds


def is_high(p: dict) -> bool:
    return p.get("track") == "high"

# Self-sabotaging phrases that must never appear in Abstract / Introduction.
DEFENSIVE_PATTERNS = [
    r"not a (new |major )?methodological contribution",
    r"all (the |of the )?tools (used )?are (classical|standard)",
    r"already solves?",
    r"we (do not|don't) claim",
    r"modest (contribution|result)",
    r"this (note|paper) (merely|only) ",
    r"(elementary|routine|straightforward) (observation|exercise)",
    r"contribution subtraction",
    r"(is|are) (essentially )?(trivial|folklore)",
]
# Internal jargon / placeholders that must never reach a submission file.
LEAK_PATTERNS = [
    r"red[- ]?team", r"desk[- ]reject", r"\bGate ?[0-4]\b", r"calibration\.json",
    r"referee_report", r"referee_post_draft",
    r"model-name-leak", r"\bworker\b", r"AutoResearch",
]
PLACEHOLDER_PATTERNS = [r"\[AUTHOR TO CONFIRM[^\]]*\]", r"\bTODO\b", r"\bTBD\b", r"\bXXX\b", r"\?\?\?"]
TEMPLATE_MARKER = "<!-- AR-TEMPLATE -->"
INTERNAL_NAME_PATTERNS = [
    r"AUTHOR_REVIEW_GUIDE", r"audit", r"redteam", r"calibration", r"referee", r"review_notes",
    r"PROOF_NOTE", r"STATUS", r"DECISION", r"(^|/)qa/", r"backup", r"AI_DISCLOSURE_PROPOSAL", r"^README", r"\.log$", r"\.aux$", r"\.out$", r"\.synctex",
]
UPLOAD_EXT = {".tex", ".bib", ".bbl", ".bst", ".cls", ".sty", ".png", ".jpg", ".jpeg", ".pdf", ".eps", ".svg",
              ".py", ".json", ".tsv", ".cpp", ".txt", ".csv"}  # code/data allowed for supplement/


# --------------------------------------------------------------------------- io
def now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def stamp() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


@contextlib.contextmanager
def reg_lock(timeout: float = 60.0):
    """Cross-process lock so parallel worker runs never clobber registry.json."""
    lock = AR / ".registry.lock"
    t0 = time.monotonic()
    while True:
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            if time.monotonic() - t0 > timeout:
                if time.time() - lock.stat().st_mtime > 300:
                    lock.unlink(missing_ok=True)
                    continue
                raise TimeoutError("registry lock busy")
            time.sleep(0.2)
    try:
        yield
    finally:
        os.close(fd)
        lock.unlink(missing_ok=True)


def load_reg() -> dict:
    return json.loads(REG.read_text(encoding="utf-8"))


def save_reg(reg: dict) -> None:
    reg["updated_utc"] = now()
    shutil.copy2(REG, REG.with_suffix(".json.bak"))
    tmp = REG.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(REG)


def log(event: str, pid: str | None, **data) -> None:
    rec = {"ts": now(), "event": event, "project": pid, **data}
    with HIST.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def get(reg: dict, pid: str) -> dict:
    for p in reg["projects"]:
        if p["id"] == pid:
            return p
    sys.exit(f"Unknown project id: {pid}. Known: {', '.join(p['id'] for p in reg['projects'])}")


def rundir(pid: str) -> Path:
    return RUNS / pid


def rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def read_json(path: Path):
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8").strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        return {"_unparseable": True, "_raw_head": text[:300]}


def is_pass(value) -> bool:
    return value == "PASS"


# ---------------------------------------------------------------- project facts
def proof_doc(p: dict) -> Path | None:
    note = rundir(p["id"]) / "PROOF_NOTE.md"
    if note.exists() and TEMPLATE_MARKER not in note.read_text(encoding="utf-8"):
        return note
    src = p.get("source_path")
    if src and (ROOT / src).is_file():
        return ROOT / src
    return None


def source_dir(p: dict) -> Path | None:
    src = p.get("source_path")
    if not src:
        return None
    path = ROOT / src
    return path if path.is_dir() else (path.parent if path.exists() else None)


def current_gate(p: dict) -> str | None:
    for g in GATES:
        if not is_pass(p.get("gates", {}).get(g)):
            return g
    return None


def benches(pid: str) -> list[dict]:
    out = []
    for f in sorted(rundir(pid).glob("bench_*.json")):
        data = read_json(f) or {}
        j = data.get("journal", {}) if isinstance(data, dict) else {}
        out.append({
            "file": f, "md": f.with_suffix(".md"), "title": j.get("title", f.stem),
            "issn": j.get("issn", ""), "n": len(data.get("works", [])) if isinstance(data, dict) else 0,
        })
    return out


def manuscript_tex(p: dict) -> Path:
    if p.get("manuscript_tex"):
        return ROOT / p["manuscript_tex"]
    return rundir(p["id"]) / "manuscript" / "main.tex"


def _braced_arg(text: str, head: str) -> str | None:
    """Argument of the first `head{...}` (balanced braces), e.g. Springer sn-jnl `\\abstract{...}`."""
    i = text.find(head)
    if i < 0:
        return None
    k, depth = i + len(head), 1
    while k < len(text) and depth:
        if text[k - 1] != "\\":
            depth += {"{": 1, "}": -1}.get(text[k], 0)
        k += 1
    return text[i + len(head):k - 1]


def tex_sections(text: str) -> dict:
    abstract = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", text, re.S)
    if not abstract:
        arg = _braced_arg(text, "\\abstract{")
        if arg is not None:
            return {"abstract": arg, "introduction": (re.search(
                r"\\section\*?\{Introduction\}(.*?)(?=\\section)", text, re.S | re.I) or [None, ""])[1]}
    intro = re.search(r"\\section\*?\{Introduction\}(.*?)(?=\\section)", text, re.S | re.I)
    return {"abstract": abstract.group(1) if abstract else "", "introduction": intro.group(1) if intro else ""}


def prose_lint(text: str, front_matter_only: bool = True) -> list[str]:
    issues = []
    secs = tex_sections(text)
    front = secs["abstract"] + "\n" + secs["introduction"]
    if front_matter_only and not secs["abstract"]:
        issues.append("no \\begin{abstract} found")
    for pat in DEFENSIVE_PATTERNS:
        for m in re.finditer(pat, front, re.I):
            issues.append(f"defensive phrase in abstract/intro: '{m.group(0)}'")
    for pat in LEAK_PATTERNS + PLACEHOLDER_PATTERNS:
        for m in re.finditer(pat, text):
            issues.append(f"internal jargon/placeholder: '{m.group(0)}'")
    return issues


def build_tex(tex: Path, out_dir: Path) -> dict:
    proc = subprocess.run(
        [PY, str(AR / "check_latex.py"), str(tex), "--out-dir", str(out_dir)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": (proc.stdout + proc.stderr)[-800:]}


# ------------------------------------------------------------------ gate checks
def requirements(p: dict, gate: str, build: bool = False) -> list[tuple[bool, str]]:
    """Return (ok, message) pairs: the evidence a gate needs before it can PASS."""
    pid = p["id"]
    d = rundir(pid)
    req: list[tuple[bool, str]] = []
    if gate == "G0":
        pr = read_json(d / "precedent_report.json")
        req.append((pr is not None, "precedent_report.json exists (ar.py precedent)"))
        if pr:
            req.append((pr.get("crossref", {}).get("status") == "ok", "Crossref search succeeded"))
            req.append((pr.get("open_problems_nla", {}).get("status") in ("ok", "unavailable"),
                        "OpenProblemsInNLA catalog checked"))
        if is_high(p):
            st = read_json(d / "speedtest_report.json")
            req.append((bool(st) and st.get("status") != "PROVED",
                        "high track: 1-hour speed test did NOT fully solve it (ar.py run <id> speedtest); "
                        f"got {st.get('status') if st else 'none'} — if PROVED, move to the standard track"))
    elif gate == "G1":
        doc = proof_doc(p)
        req.append((doc is not None, "proof note exists (runs/<id>/PROOF_NOTE.md or source_path)"))
        rep = read_json(d / "prove_report.json")
        if rep and not rep.get("_unparseable"):
            req.append((rep.get("status") == "PROVED", f"latest prove run status PROVED (got {rep.get('status')})"))
        if is_high(p):
            rounds, stall = int(p.get("g1_rounds", 0)), int(p.get("g1_stall", 0))
            mx = int(p.get("max_rounds", HIGH_DEFAULTS["max_rounds"]))
            req.append((rounds <= mx, f"high track: prove rounds {rounds} <= cap {mx}"))
            req.append((stall < HIGH_DEFAULTS["stall_limit"],
                        f"high track: consecutive rounds without a new idea {stall} < {HIGH_DEFAULTS['stall_limit']} — else PARKED_BLOCKED"))
            wc = read_json(d / "weight_check.json")
            fresh = bool(wc) and doc is not None and (d / "weight_check.json").stat().st_mtime >= doc.stat().st_mtime
            ok_w = fresh and (wc.get("verdict") == "L3_READY" or bool(p.get("accept_level")))
            req.append((ok_w, "high track: weight_check.json newer than the proof note with verdict L3_READY "
                        f"(got {wc.get('verdict') if wc else 'none'}{', stale' if wc and not fresh else ''}); "
                        "or Director accepts a lower level: ar.py set <id> --accept-level L2 --reason ..."))
        else:
            fails = int(p.get("g1_failures", 0))
            req.append((fails < 2, f"kill rule: core bridge failures < 2 (now {fails}) — else PARKED_BLOCKED"))
    elif gate == "G2":
        doc = proof_doc(p)
        doc_mtime = doc.stat().st_mtime if doc else 0
        ver = read_json(d / "verify.json")
        att = read_json(d / "attest_G2A.json")
        track_a = (ver and ver.get("verdict") == "PASS") or (att and att.get("result") == "PASS")
        req.append((bool(track_a), "Track A independent verification PASS (verify.json or attest_G2A.json)"))
        if ver and ver.get("verdict") == "PASS" and (d / "verify.json").stat().st_mtime < doc_mtime:
            req.append((False, "verify.json is older than the proof note — re-run verify"))
        rt = read_json(d / "redteam.json")
        req.append((bool(rt) and rt.get("verdict") == "PASS", f"Track B cold red-team PASS (got {rt.get('verdict') if rt else 'none'})"))
        if rt and not rt.get("_unparseable"):
            bad = [i for i in rt.get("correctness_issues", []) if i.get("severity") in ("FATAL", "MAJOR")]
            req.append((not bad, f"no FATAL/MAJOR red-team issues open ({len(bad)} found)"))
            if (d / "redteam.json").stat().st_mtime < doc_mtime:
                req.append((False, "redteam.json is older than the proof note — re-run redteam"))
        if is_high(p):
            rb = read_json(d / "redteam_b.json")
            ok_b = bool(rb) and rb.get("verdict") == "PASS" and not [
                i for i in rb.get("correctness_issues", []) if i.get("severity") in ("FATAL", "MAJOR")]
            req.append((ok_b, f"high track: second independent red-team (redteam2, other model) PASS with no "
                        f"FATAL/MAJOR (got {rb.get('verdict') if rb else 'none'})"))
            if rb and (d / "redteam_b.json").stat().st_mtime < doc_mtime:
                req.append((False, "redteam_b.json is older than the proof note — re-run redteam2"))
    elif gate == "G3":
        if p["stage"] in SCOPE_RULE_STAGES:
            sc_p = d / "scope_check.json"
            sc = read_json(sc_p)
            doc = proof_doc(p)
            sc_fresh = bool(sc) and not sc.get("_unparseable") and (doc is None or sc_p.stat().st_mtime >= doc.stat().st_mtime)
            req.append((sc_fresh and sc.get("verdict") in ("PASS", "DOWNGRADE"),
                        "scope check on the FINAL theorem (original target vs final result + fresh literature search) "
                        f"is newer than the proof note and not KILL (got {sc.get('verdict') if sc else 'none'}"
                        f"{', stale' if sc and not sc_fresh else ''}; ar.py run {pid} scope)"))
            cal_p = d / "calibration.json"
            if sc_fresh and cal_p.exists():
                req.append((cal_p.stat().st_mtime >= sc_p.stat().st_mtime,
                            "calibration.json is newer than scope_check.json (calibrate after the scope check)"))
                calj = read_json(cal_p) or {}
                lv = venue_level(calj.get("recommended_primary_venue"))
                cap = sc.get("projected_level")
                if lv in LEVEL_ORDER and cap in LEVEL_ORDER:
                    req.append((LEVEL_ORDER[lv] <= LEVEL_ORDER[cap],
                                f"calibrated primary level {lv} does not exceed the scope-check level {cap}"))
        bs = benches(pid)
        full = [b for b in bs if b["n"] >= 5]
        req.append((len(full) >= 2, f">=2 candidate journals with >=5 benchmark papers ({len(full)} of {len(bs)})"))
        cal = read_json(d / "calibration.json")
        req.append((bool(cal) and not cal.get("_unparseable"), "calibration.json exists (ar.py run <id> calibrate)"))
        if cal and not cal.get("_unparseable"):
            rt_path = d / "redteam.json"
            if rt_path.exists() and (d / "calibration.json").stat().st_mtime < rt_path.stat().st_mtime:
                req.append((False, "calibration.json is older than redteam.json — re-run calibrate with the red-team findings"))
            req.append((cal.get("overall_publishability") != "NOT_PUBLISHABLE_AS_IS",
                        f"publishability = {cal.get('overall_publishability')}"))
            prim = (cal.get("recommended_primary_venue") or "").lower()
            evals = cal.get("venue_evaluations", [])
            match = [e for e in evals if e["journal_name"].lower() in prim or prim in e["journal_name"].lower()]
            risk = match[0]["desk_reject_risk"] if match else "?"
            req.append((risk in ("LOW", "MEDIUM"), f"primary venue desk-reject risk LOW/MEDIUM (got {risk})"))
            req.append((bool(p.get("ai_policy")), "primary venue AI policy read & recorded (ar.py set <id> --ai-policy "
                        "\"ALLOWS_AI_DRAFT|AUTHOR_MUST_WRITE: <url> <summary>\")"))
            bench_issns = {b["issn"].replace("-", "") for b in full}
            unanchored = [e["journal_name"] for e in evals
                          if e.get("issn", "").replace("-", "") not in bench_issns]
            req.append((not unanchored, "every evaluated journal anchored to a >=5-paper benchmark"
                        + (f" (missing: {', '.join(unanchored)})" if unanchored else "")))
        if p["stage"] == "GATE3_CALIBRATE":  # breadth rules (2026-11-25); not applied retroactively
            pubs = set()
            for b in full:
                pubs.add(publisher_group(((read_json(b["file"]) or {}).get("journal") or {}).get("publisher")))
            req.append((len(pubs) >= 2, f"benchmarked candidate journals span >=2 publishers (got {sorted(pubs)})"))
            if cal and not cal.get("_unparseable"):
                prim_row = venue_row(cal.get("recommended_primary_venue"))
                others = venue_load(load_reg(), exclude=pid).get(prim_row["name"], []) if prim_row else []
                req.append((len(others) < VENUE_CAP,
                            f"primary venue holds < {VENUE_CAP} other in-flight results"
                            + (f" ({prim_row['name']}: {', '.join(others)})" if others else "")))
        if is_high(p):
            rr = read_json(d / "referee_report.json")
            req.append((bool(rr) and rr.get("recommendation") in ("ACCEPT", "MINOR_REVISION", "MAJOR_REVISION"),
                        f"high track: mock referee report for the primary venue is not REJECT "
                        f"(got {rr.get('recommendation') if rr else 'none'}; ar.py run <id> referee)"))
            if rr and cal and (d / "referee_report.json").stat().st_mtime < (d / "calibration.json").stat().st_mtime:
                req.append((False, "referee_report.json is older than calibration.json — re-run referee"))
    elif gate == "G4":
        tex = manuscript_tex(p)
        req.append((tex.exists(), f"manuscript exists ({rel(tex)})"))
        guide = tex.parent / "AUTHOR_REVIEW_GUIDE.md"
        req.append((guide.exists(), "AUTHOR_REVIEW_GUIDE.md next to manuscript"))
        if guide.exists():
            req.append((TRACE_BEGIN in guide.read_text(encoding="utf-8", errors="replace"),
                        "author guide starts with the scope trace (original target -> rejections -> final result; ar.py bundle/trace)"))
        if tex.exists():
            issues = prose_lint(tex.read_text(encoding="utf-8", errors="replace"))
            req.append((not issues, "prose/placeholder lint clean" + (f": {issues[:4]}" if issues else "")))
        if _needs_post_draft_referee(p):
            rpd_p = d / "referee_post_draft.json"
            rpd = read_json(rpd_p)
            rpd_fresh = bool(rpd) and tex.exists() and rpd_p.stat().st_mtime >= tex.stat().st_mtime
            maj_n = len(rpd.get("major_concerns") or []) if rpd else -1
            rpd_ok = (rpd_fresh
                      and rpd.get("recommendation") in ("ACCEPT", "MINOR_REVISION")
                      and maj_n == 0)
            req.append((rpd_ok,
                        f"post-draft referee on manuscript cleared all major concerns "
                        f"(got {rpd.get('recommendation') if rpd else 'none'}, major={maj_n if rpd else '?'}, "
                        f"fresh={rpd_fresh}; ar.py run {pid} referee_draft)"))
        up = d / "upload"
        up_files = [f for f in up.rglob("*") if f.is_file()] if up.exists() else []
        up_fresh = bool(up_files) and (not tex.exists() or max(f.stat().st_mtime for f in up_files) >= tex.stat().st_mtime)
        req.append((up_fresh, "clean upload bundle built and up to date with manuscript (ar.py bundle)"))
        if build and tex.exists():
            res = build_tex(tex, d / "build")
            req.append((bool(res.get("ok")) and res.get("overfull_count", 1) == 0,
                        f"LaTeX build clean (ok={res.get('ok')}, overfull={res.get('overfull_count')})"))
    return req


def _needs_post_draft_referee(p: dict) -> bool:
    """Every Gate-4 paper (both tracks) must pass a post-draft referee check on the actual LaTeX manuscript
    (user 2026-11-27; earlier only high-track papers with Gate-3 major concerns)."""
    return True


TRACE_BEGIN = "<!-- SCOPE-TRACE -->"
TRACE_END = "<!-- /SCOPE-TRACE -->"


def scope_trace(p: dict) -> str:
    """Plain-Chinese block for the top of the author guide: original target -> rejections -> final result."""
    pid = p["id"]
    d = rundir(pid)
    sc = read_json(d / "scope_check.json") or {}
    cand = read_json(d / "scout_candidate.json") or {}
    rt_bad = {"redteam": 0, "redteam2": 0}
    ver_fail = prove_runs = 0
    if HIST.exists():
        for line in HIST.read_text(encoding="utf-8").splitlines():
            try:
                e = json.loads(line)
            except Exception:
                continue
            if e.get("project") != pid or e.get("event") != "run":
                continue
            v = (e.get("summary") or {}).get("verdict")
            if e.get("role") in rt_bad and v in ("REVISE_PROOF", "KILL"):
                rt_bad[e["role"]] += 1
            elif e.get("role") == "verify" and v in ("FAIL", "INCONCLUSIVE"):
                ver_fail += 1
            elif e.get("role") == "prove":
                prove_runs += 1
    repairs = narrows = 0
    con = AR / "autopilot_console.log"
    if con.exists():
        t = con.read_text(encoding="utf-8", errors="replace")
        repairs = len(re.findall(rf"START {re.escape(pid)}/repair:", t))
        narrows = len(re.findall(rf"START {re.escape(pid)}/narrow:", t))
    cal = read_json(d / "calibration.json") or {}
    L = [TRACE_BEGIN, "## 0. 先读这里：立项目标 → 中途被打回 → 最终结果（自动生成）", ""]
    if sc:
        L += [x.strip() for x in (sc.get("trace_summary_zh") or "").splitlines() if x.strip()]
        L += ["", f"- 范围是否实质缩小：{'是' if sc.get('scope_changed') else '否'}；终稿查重：known_result = "
              f"{sc.get('known_result')}；查重结论 {sc.get('verdict')}，分量上限 {sc.get('projected_level')}"]
        for c in (sc.get("scope_changes") or [])[:6]:
            L.append(f"  - [{c.get('severity')}] {c.get('kind')}: {c.get('description')}")
        for c in (sc.get("closest_prior") or [])[:3]:
            L.append(f"  - 最接近的已有工作：{c.get('citation')} {c.get('link')} — 区别：{c.get('difference')}")
    else:
        L += [f"- 立项题目：{p.get('title_short')}",
              "- 未做终稿范围/查重核对（本规则 2026-11-27 启用前已过 Gate 3）：请自己对照立项题目和最终定理。"]
    if cand:
        L.append(f"- 选题时预测：完全解决原题概率 {cand.get('p_full_solution')}，达到退路(L2)概率 {cand.get('p_reach_floor')}")
    L.append(f"- 返工记录：证明运行 {prove_runs} 次；红队打回 {rt_bad['redteam']} 次、第二红队打回 {rt_bad['redteam2']} 次；"
             f"独立验证未过 {ver_fail} 次；自动修补 {repairs} 轮、缩小范围 {narrows} 轮")
    if cal:
        prim = cal.get("recommended_primary_venue")
        L.append(f"- 最终定级：主投 {prim}（{venue_level(prim)}）")
    L += [TRACE_END, ""]
    return "\n".join(L)


def ensure_guide_trace(p: dict) -> Path | None:
    """Insert or refresh the scope trace right after the guide's title line. Returns the guide path if written."""
    tex = manuscript_tex(p)
    guide = tex.parent / "AUTHOR_REVIEW_GUIDE.md"
    if not guide.exists():
        return None
    text = guide.read_text(encoding="utf-8", errors="replace")
    block = scope_trace(p)
    if TRACE_BEGIN in text and TRACE_END in text:
        a = text.index(TRACE_BEGIN)
        b = text.index(TRACE_END) + len(TRACE_END)
        text = text[:a] + block.rstrip("\n") + text[b:]
    else:
        lines = text.splitlines(keepends=True)
        k = 1 if lines and lines[0].startswith("#") else 0
        while k < len(lines) and lines[k].strip() and not lines[k].startswith("#"):
            k += 1   # keep the subtitle line(s) under the title
        text = "".join(lines[:k]) + "\n" + block + "\n" + "".join(lines[k:])
    guide.write_text(text, encoding="utf-8")
    return guide


def cmd_trace(args) -> int:
    reg = load_reg()
    ids = [q["id"] for q in reg["projects"] if q["stage"] in ("READY_FOR_AUTHOR", "AWAITING_AUTHOR", "SUBMITTED",
                                                              "GATE4_DRAFT")] if args.id == "all" else [args.id]
    n = 0
    for pid in ids:
        g = ensure_guide_trace(get(reg, pid))
        if g:
            n += 1
            print(f"trace written: {rel(g)}")
    log("trace", None if args.id == "all" else args.id, guides=n)
    return 0


def _norm_venue(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower().replace("&", "and").replace(",", " ")).strip()


def venue_row(venue: str | None) -> dict | None:
    """Ladder row (venue_tiers.json) whose name occurs in `venue` as whole words; longest match wins."""
    if not venue or venue.strip().upper().startswith("TBD"):
        return None
    tiers = AR / "venue_tiers.json"
    if not tiers.exists():
        return None
    v = _norm_venue(venue)
    best = None
    for row in json.loads(tiers.read_text(encoding="utf-8")):
        for cand in (row["name"], row.get("openalex", {}).get("openalex_name") or ""):
            c = _norm_venue(cand)
            if c and re.search(rf"(?<![a-z]){re.escape(c)}(?![a-z])", v) and (best is None or len(c) > best[0]):
                best = (len(c), row)
    return best[1] if best else None


def venue_level(venue: str | None) -> str:
    """Level (L0–L5) of a venue name per the frozen ladder in venue_tiers.json; '?' if unknown/TBD."""
    if not venue or venue.strip().upper().startswith("TBD"):
        return "?"
    row = venue_row(venue)
    return row["level"] if row else "L0?"


# ---- Breadth rules (2026-11-25, user decision)
VENUE_CAP = 2  # max in-flight results per journal
INFLIGHT_STAGES = ACTIVE | {"READY_FOR_AUTHOR", "AWAITING_AUTHOR", "RETARGET_LETTER", "HOLD_FOR_ARXIV",
                            "SUBMITTED", "UNDER_REVIEW"}


def publisher_group(name: str | None) -> str:
    """Collapse imprints so Springer/Birkhäuser etc. count as one publisher."""
    n = (name or "").lower()
    for key, grp in (("springer", "Springer Nature"), ("birkh", "Springer Nature"), ("elsevier", "Elsevier"),
                     ("academic press", "Elsevier"), ("north-holland", "Elsevier"), ("wiley", "Wiley"),
                     ("taylor", "Taylor & Francis"), ("informa", "Taylor & Francis"), ("industrial and applied", "SIAM"),
                     ("american mathematical society", "AMS"), ("cambridge", "Cambridge UP"), ("oxford", "Oxford UP")):
        if key in n:
            return grp
    return (name or "?").strip() or "?"


def primary_venue(p: dict) -> str | None:
    """Canonical ladder name of a project's primary target venue (text before the first ' / ')."""
    v = (p.get("target_venue") or "").split(" / ")[0]
    row = venue_row(v)
    return row["name"] if row else None


def venue_load(reg: dict, exclude: str | None = None) -> dict[str, list[str]]:
    """Journal -> ids of in-flight projects whose primary target is that journal."""
    load: dict[str, list[str]] = {}
    for q in reg["projects"]:
        if q["id"] == exclude or q["stage"] not in INFLIGHT_STAGES:
            continue
        j = primary_venue(q)
        if j:
            load.setdefault(j, []).append(q["id"])
    return load


DOMAIN_BUCKETS = [  # (bucket, keywords matched against the registry `domain` field)
    ("组合/图论", ("combinator", "graph", "words", "discrete geometry", "discrete math")),
    ("概率/统计", ("probab", "statist", "stochastic")),
    ("运筹/优化", ("optimi", "operations research", "scheduling", "queue", "online")),
    ("博弈/社会选择", ("game", "social choice", "fair", "mechanism", "econom")),
    ("算法/复杂度", ("algorithm", "complexity", "computer science")),
    ("数论", ("number",)),
    ("分析/特殊函数", ("analysis", "special function", "orthogonal", "approximation")),
    ("矩阵/线代", ("matrix", "linear algebra", "spectral")),
    ("数值", ("numerical",)),
    ("编码/设计/有限域", ("coding", "code", "design", "finite field")),
    ("几何", ("geometry",)),
    ("数学音乐", ("music",)),
]


def domain_bucket(domain: str | None) -> str:
    d = (domain or "").lower()
    for bucket, keys in DOMAIN_BUCKETS:
        if any(k in d for k in keys):
            return bucket
    return "其他"


def suggest(p: dict) -> str:
    pid, stage = p["id"], p["stage"]
    if stage == "READY_FOR_AUTHOR":
        return f"Author 20-min review of {rel(manuscript_tex(p).parent / 'AUTHOR_REVIEW_GUIDE.md')}; submission needs explicit user OK"
    if stage == "RESERVE":
        return f"ar.py promote {pid}  (when a WIP slot is free)"
    if stage not in PIPELINE:
        return "-"
    g = current_gate(p)
    if g is None:
        return f"ar.py advance {pid}"
    d = rundir(pid)
    if g == "G0":
        if not (d / "precedent_report.json").exists():
            return f'ar.py precedent {pid} --query "<keywords>"'
        if is_high(p) and not (d / "speedtest_report.json").exists():
            return f"ar.py run {pid} speedtest  (1-hour quick-solve test; PROVED => standard track)"
        if is_high(p) and (read_json(d / "speedtest_report.json") or {}).get("status") == "PROVED":
            return f"speed test solved it → ar.py set {pid} --track standard --reason 'quick-solvable'"
        return f"ar.py advance {pid}"
    if g == "G1":
        if proof_doc(p) is None:
            return f"ar.py run {pid} prove" + ("  (or parallel: --route A/B/C, then a synthesis prove)" if is_high(p) else "")
        if is_high(p):
            rep = read_json(d / "prove_report.json") or {}
            wc = read_json(d / "weight_check.json")
            doc = proof_doc(p)
            if rep.get("status") != "PROVED":
                return f"ar.py run {pid} prove  (next round; see RESEARCH_LOG.md)"
            if not wc or (d / "weight_check.json").stat().st_mtime < doc.stat().st_mtime:
                return f"ar.py run {pid} weigh"
            if wc.get("verdict") == "EXTEND" and not p.get("accept_level"):
                return f"ar.py run {pid} prove  (target from weight_check.next_target)"
            if wc.get("verdict") == "BANK_AS_LOWER" and not p.get("accept_level"):
                return f"Director: bank at {wc.get('projected_level_as_is')} → ar.py set {pid} --accept-level {wc.get('projected_level_as_is')} --reason ..."
        return f"ar.py advance {pid}"
    if g == "G2":
        rt = read_json(d / "redteam.json")
        if rt and rt.get("verdict") == "KILL":
            return f"Director review of KILL verdict, then: ar.py set {pid} --stage KILLED"
        if rt and rt.get("verdict") == "REVISE_PROOF":
            return f"ar.py run {pid} prove  (address red-team required_fixes), then re-run redteam"
        reqs = requirements(p, "G2")
        if not reqs[0][0]:
            return f"ar.py run {pid} verify  (or ar.py attest {pid} G2A ...)"
        failed = [m for ok, m in reqs if not ok]
        if any("verify.json is older" in m for m in failed):
            return f"ar.py run {pid} verify  (proof note changed since the last verification)"
        if failed:
            if is_high(p) and all("redteam2" in m or "redteam_b" in m for m in failed):
                return f"ar.py run {pid} redteam2"
            return f"ar.py run {pid} redteam" + (f"  and  ar.py run {pid} redteam2" if is_high(p) else "")
        return f"ar.py advance {pid}"
    if g == "G3":
        if stage in SCOPE_RULE_STAGES:
            sc_p = d / "scope_check.json"
            sc = read_json(sc_p)
            doc = proof_doc(p)
            if not sc or sc.get("_unparseable") or (doc is not None and sc_p.stat().st_mtime < doc.stat().st_mtime):
                return f"ar.py run {pid} scope  (original target vs final theorem + fresh literature search)"
            if sc.get("verdict") == "KILL":
                return f"Director review of scope-check KILL verdict ({rel(sc_p)}: known_result={sc.get('known_result')})"
            cal_p = d / "calibration.json"
            if cal_p.exists() and cal_p.stat().st_mtime < sc_p.stat().st_mtime:
                return f"ar.py run {pid} calibrate  (re-calibrate with the scope check)"
        if len([b for b in benches(pid) if b["n"] >= 5]) < 2:
            return f'ar.py bench {pid} --tag <short> --issn <ISSN> --query "<keywords>"'
        if not (d / "calibration.json").exists():
            return f"ar.py run {pid} calibrate"
        if is_high(p) and not (d / "referee_report.json").exists():
            return f"ar.py run {pid} referee  (mock referee for the primary venue)"
        if (is_high(p) and (d / "calibration.json").exists()
                and (d / "referee_report.json").stat().st_mtime < (d / "calibration.json").stat().st_mtime):
            return f"ar.py run {pid} referee  (re-run: calibration changed since the last mock referee)"
        return f"ar.py advance {pid}" if all(ok for ok, _ in requirements(p, "G3")) else f"ar.py check {pid}  (fix calibration blockers)"
    if g == "G4":
        tex = manuscript_tex(p)
        if not tex.exists():
            return f"ar.py run {pid} draft"
        if _needs_post_draft_referee(p):
            rpd_p = d / "referee_post_draft.json"
            rpd = read_json(rpd_p)
            if not rpd or rpd_p.stat().st_mtime < tex.stat().st_mtime:
                return f"ar.py run {pid} referee_draft  (verify Gate-3 major concerns were resolved in manuscript)"
            if rpd.get("recommendation") == "REJECT":
                return f"Director review of post-draft referee REJECT verdict ({rel(rpd_p)})"
            if rpd.get("recommendation") == "MAJOR_REVISION" or rpd.get("major_concerns"):
                return f"ar.py run {pid} draft  (revise manuscript to resolve post-draft referee major concerns)"
        up = d / "upload"
        up_files = [f for f in up.rglob("*") if f.is_file()] if up.exists() else []
        guide = tex.parent / "AUTHOR_REVIEW_GUIDE.md"
        if guide.exists() and TRACE_BEGIN not in guide.read_text(encoding="utf-8", errors="replace"):
            return f"ar.py bundle {pid}"
        if not up_files or max(f.stat().st_mtime for f in up_files) < tex.stat().st_mtime:
            return f"ar.py bundle {pid}"
        failed = [m for ok, m in requirements(p, "G4") if not ok]
        if failed and any("AUTHOR TO" in m for m in failed):
            return "等作者：填写 [AUTHOR TO CONFIRM] 项并完成 20 分钟审阅，然后 ar.py bundle + advance"
        return f"ar.py advance {pid}" if not failed else f"ar.py check {pid}"
    return "-"


def lint(reg: dict) -> list[dict]:
    out = []

    def w(level, pid, msg):
        out.append({"level": level, "project": pid, "msg": msg})

    active = [p for p in reg["projects"] if p["stage"] in ACTIVE]
    if len(active) > int(reg.get("wip_limit", 3)):
        w("ERROR", None, f"WIP limit exceeded: {len(active)} > {reg.get('wip_limit', 3)}")
    ids = [p["id"] for p in reg["projects"]]
    for dup in {i for i in ids if ids.count(i) > 1}:
        w("ERROR", dup, "duplicate project id")
    for p in reg["projects"]:
        pid, stage, gates = p["id"], p["stage"], p.get("gates", {})
        if stage not in PIPELINE and stage not in OTHER_STAGES and not stage.startswith("PARKED"):
            w("ERROR", pid, f"unknown stage {stage}")
        if p.get("source_path") and not p["source_path"].startswith("doi:") and not (ROOT / p["source_path"]).exists():
            w("WARN", pid, f"source_path missing: {p['source_path']}")
        if stage in LEGACY_STAGES or stage.startswith("PARKED"):
            continue
        if stage in ACTIVE or stage == "READY_FOR_AUTHOR":
            need = GATES[: GATES.index(STAGE_GATE[stage])] if stage in ACTIVE else GATES
            behind = [g for g in need if not is_pass(gates.get(g))]
            if behind:
                w("WARN", pid, f"stage {stage} is ahead of evidence: {', '.join(f'{g}={gates.get(g)}' for g in behind)}")
            for g in need:
                if is_pass(gates.get(g)) and g in ("G2", "G3"):
                    failed = [m for ok, m in requirements(p, g) if not ok]
                    if failed:
                        w("WARN", pid, f"{g}=PASS but evidence check fails: {failed[0]}")
        if not (is_pass(gates.get("G2")) and is_pass(gates.get("G3"))):
            texs = [t for t in rundir(pid).rglob("*.tex")] if rundir(pid).exists() else []
            if texs:
                w("ERROR", pid, f"premature LaTeX before G2+G3 PASS: {rel(texs[0])}")
        venue = (p.get("target_venue") or "").strip()
        if venue and not venue.upper().startswith("TBD") and not (rundir(pid) / "calibration.json").exists():
            w("WARN", pid, "target_venue set without calibration.json (invariant 4: benchmark-anchored venues only)")
    for journal, ids in sorted(venue_load(reg).items()):
        if len(ids) > VENUE_CAP:
            w("WARN", None, f"venue concentration: {journal} is the primary target of {len(ids)} in-flight results "
                            f"(cap {VENUE_CAP}): {', '.join(ids)} — retarget extras at an equal-level journal")
    for blk in reg.get("infra_blockers", []):
        if blk.get("status") not in ("CLOSED", "RESOLVED"):
            w("INFO", None, f"blocker open: {blk['name']} ({blk['status']})")
    return out


# --------------------------------------------------------------------- prompts
def _list_code(dirpath: Path | None) -> str:
    if not dirpath or not dirpath.exists():
        return "(none)"
    files = sorted(f for f in dirpath.iterdir() if f.suffix in (".py", ".json", ".sage", ".g", ".m", ".jl", ".md", ".cpp", ".c", ".h", ".hpp", ".rs"))
    return "\n".join(f"- {rel(f)}" for f in files[:40]) or "(none)"


def _high_prove_context(p: dict, d: Path, route: str | None) -> str:
    """Extra inputs for high-track proving: persistent research log, parallel routes, merged projects, weight target."""
    lines = ["", "## High-track context (long multi-round project aiming at L3+)"]
    log_path = d / "RESEARCH_LOG.md"
    lines.append(f"- Research log (READ FIRST, then APPEND a dated entry: routes tried, why each failed, lemmas obtained, "
                 f"next ideas): `{rel(log_path)}`{'' if log_path.exists() else ' (create it)'}")
    routes = sorted((d / "routes").glob("*/PROOF_NOTE.md")) if (d / "routes").exists() else []
    if routes and not route:
        lines.append("- Parallel route notes to SYNTHESISE into the main note (reuse what works, record what failed):")
        lines += [f"  - `{rel(r)}`" for r in routes]
    for mid in p.get("merged_from", []):
        mdoc = rundir(mid) / "PROOF_NOTE.md"
        lines.append(f"- Merged project `{mid}`: `{rel(mdoc)}` (its verified results may be combined into one paper)")
    wc = read_json(d / "weight_check.json")
    if wc and wc.get("verdict") == "EXTEND":
        lines.append(f"- Weight-check target for this round (the extension that would lift the result to L3): "
                     f"{wc.get('next_target')}")
        lines.append(f"- Weight-check gaps: {json.dumps(wc.get('gaps_to_L3', []), ensure_ascii=False)}")
    lines.append("- Do not stop at the first clean partial result: bank it in the note, then keep pushing toward the full "
                 "target. Report PROVED only when the stated main theorem has a complete proof.")
    return "\n".join(lines)


def build_task(p: dict, role: str, route: str | None = None) -> str:
    pid = p["id"]
    d = rundir(pid)
    doc = proof_doc(p)
    doc_s = rel(doc) if doc else "(no proof note yet)"
    head = [
        f"Project id: `{pid}`",
        f"Title: {p['title_short']}",
        f"Domain: {p.get('domain', '?')}",
        f"Workspace root: {ROOT.as_posix()}",
        f"Project run directory (your outputs go here): {rel(d)}/",
        "",
    ]
    pr = d / "precedent_report.md"
    rt = read_json(d / "redteam.json")
    fixes = ""
    if rt and rt.get("verdict") in ("REVISE_PROOF", "KILL"):
        fixes = "\n".join(f"- {x}" for x in rt.get("required_fixes", [])) or "- (see redteam.json)"

    if role == "prove":
        body = f"""## Inputs
- Current result / proof material: `{doc_s}` (sibling files in `{rel(source_dir(p)) if source_dir(p) else '-'}` may be read).
- Precedent report: `{rel(pr) if pr.exists() else '(not yet run)'}`
- Proof-note template: `autoresearch/templates/PROOF_NOTE.md`
{('- Red-team required fixes to address:' + chr(10) + fixes) if fixes else ''}

## Task
Write (or repair) `{rel(d)}/PROOF_NOTE.md` following the template: exact definitions, theorem statement(s) with every
hypothesis, a complete proof, and an explicit dependency list (each external lemma with precise citation: author, title,
venue/arXiv id, theorem number). 1–3 pages of Markdown with LaTeX math. NO journal template, NO .tex files.
Remove the `{TEMPLATE_MARKER}` line from the note once it is real content.
Supporting computations go in `{rel(d)}/prove_work/`. Do not modify anything outside `{rel(d)}/`.
If the core bridge does not close, say so honestly: status FAILED or PARTIAL, and state whether a genuinely new idea was tried."""
        if route:
            rd = d / "routes" / route
            inputs, _, task = body.partition("## Task")
            task = task.replace(f"`{rel(d)}/PROOF_NOTE.md`", f"`{rel(rd)}/PROOF_NOTE.md`").replace(
                f"`{rel(d)}/prove_work/`", f"`{rel(rd)}/work/`")
            body = inputs + "## Task" + task
            body += (f"\n\nYou are working on ROUTE `{route}` only (other routes run in parallel; do not touch "
                     f"`{rel(d)}/PROOF_NOTE.md`). Follow the route described in the director instructions.")
        if is_high(p):
            body += _high_prove_context(p, d, route)
    elif role == "speedtest":
        body = f"""## Inputs
- Problem and source: `{rel(d / 'G0_DIRECTOR_NOTE.md')}`, `{rel(d / 'scout_candidate.json')}`; read the source paper itself.

## Task (high-track quick-solve test, strict 1-hour budget)
Try to SOLVE the problem completely, fast, with standard tools. Put work in `{rel(d)}/speedtest_work/` and a short note in
`{rel(d)}/speedtest_work/NOTE.md`. Report status PROVED only if you have a complete proof of the full stated problem;
otherwise PARTIAL or FAILED with the obstacles you hit. A PROVED outcome means the problem is too light for the high track."""
    elif role == "weigh":
        bl = "\n".join(f"- {b['title']} (ISSN {b['issn']}): `{rel(b['md'])}`" for b in benches(pid))
        body = f"""## Inputs
- Current proved result: `{doc_s}`
- Research log: `{rel(d / 'RESEARCH_LOG.md')}`
- Source problem and scouting note: `{rel(d / 'G0_DIRECTOR_NOTE.md')}`
{('- Benchmark papers already fetched:' + chr(10) + bl) if bl else ''}

## Task
Judge the weight of the result per your role rules. `project_id` must be `{pid}`."""
    elif role == "referee":
        cal = read_json(d / "calibration.json") or {}
        body = f"""## Inputs
- Result: `{doc_s}`; verification and red-team outputs in `{rel(d)}/` (verify.json, redteam.json, redteam_b.json)
- Scope check (what the project set out to prove vs what is proved; closest prior work): `{rel(d / 'scope_check.json')}`
  Judge significance of the FINAL theorem: say so if the added hypotheses bypass the hard part of the original problem.
- Target journal: **{cal.get('recommended_primary_venue', p.get('target_venue', '?'))}**

## Task
Write a full referee report for that journal per your role rules. `project_id` must be `{pid}`."""
    elif role == "referee_draft":
        cal = read_json(d / "calibration.json") or {}
        tex = manuscript_tex(p)
        rr = read_json(d / "referee_report.json") or {}
        bib = tex.parent / "refs.bib"
        guide = tex.parent / "AUTHOR_REVIEW_GUIDE.md"
        body = f"""## Inputs
- Finished LaTeX manuscript to referee: `{rel(tex)}`{f', bibliography `{rel(bib)}`' if bib.exists() else ''}{f', author guide `{rel(guide)}`' if guide.exists() else ''}
{(f"""- Prior Gate-3 mock referee report (written on `PROOF_NOTE.md` before drafting): `{rel(d / 'referee_report.json')}`
  - Prior recommendation: `{rr.get('recommendation', '?')}`
  - Prior major concerns to verify fixed: {json.dumps(rr.get('major_concerns', []), ensure_ascii=False)}
  - Prior required changes to verify fixed: {json.dumps(rr.get('required_changes', []), ensure_ascii=False)}""") if rr else "- No Gate-3 mock referee report exists for this project: referee the manuscript from scratch for the target journal."}
- Verified result the manuscript must match exactly: `{doc_s}`. Check that every theorem in the manuscript has exactly the
  hypotheses and conclusions proved there: no silently dropped hypothesis, no generalised statement, no changed notation
  that alters meaning.
- Verification and red-team files for reference in `{rel(d)}/` (verify.json, redteam.json, redteam_b.json)
- Target journal: **{cal.get('recommended_primary_venue', p.get('target_venue', '?'))}**

## Task (Gate 4 post-draft referee re-check)
Read the ACTUAL LaTeX manuscript `{rel(tex)}` (and `{rel(bib)}` / `{rel(guide)}` if present), NOT just `PROOF_NOTE.md`.
If a prior report is listed, check point-by-point whether EVERY prior `major_concern` and `required_change` has been genuinely resolved in the
manuscript text, title/scope, proof organization, literature attribution, bibliography, and reproducibility guide.
Also check for any newly introduced mathematical, citation, or framing issues in the LaTeX draft.
Return `ACCEPT` or `MINOR_REVISION` with `major_concerns: []` ONLY if every acceptance-blocking concern is genuinely
resolved in the finished manuscript; otherwise keep `MAJOR_REVISION` (or `REJECT`) and list the exact remaining
defects in `major_concerns` and `required_changes`. `project_id` must be `{pid}`."""
    elif role == "scope":
        cand = d / "scout_candidate.json"
        g0n = d / "G0_DIRECTOR_NOTE.md"
        body = f"""## Inputs
- ORIGINAL target: registry title "{p['title_short']}"{f'; scouted candidate `{rel(cand)}` (problem_statement, source, slide_floor)' if cand.exists() else ''}{f'; Gate-0 note `{rel(g0n)}`' if g0n.exists() else ''}
- Gate-0 precedent search (covered the ORIGINAL target only): `{rel(pr) if pr.exists() else '(none)'}`
- FINAL result: `{doc_s}`
- Research log (rounds, repairs, scope-narrowing): `{rel(d / 'RESEARCH_LOG.md')}`
- Closest sources known so far: {', '.join(p.get('closest_sources', [])) or '(none recorded)'}

Do NOT read calibration.json, referee reports, STATUS/DECISION files or registry.json.

## Task
Compare the original target with the final theorem and redo the literature search for the FINAL theorem, per your role
rules. `project_id` must be `{pid}`."""
    elif role == "verify":
        body = f"""## Inputs (read ONLY these)
- Theorem statements and definitions: `{doc_s}`. Read the statements/definitions; you may skim the proof only to learn
  what the claimed certificates are supposed to establish.
- Mathematical appendices that the proof note references by name (Markdown prose files, e.g. `prove_work/PROOF_DETAILS.md`)
  count as part of the proof text: you may read their definitions, formulas, case lists and coefficient tables.
- FORBIDDEN: opening, importing or copying any code, script, executable or machine-readable certificate/data file from
  `{rel(source_dir(p)) if source_dir(p) else '-'}` or `{rel(d)}/prove_work/` (anything that is not referenced Markdown prose).

## Task (Gate 2 Track A — independent code / formal verification)
Re-derive checks from the raw definitions in a fresh implementation under `{rel(d)}/verify/`:
exact rational / interval arithmetic or exhaustive small-n enumeration; an independent formulation where possible.
Run every script yourself and record the exact command, exit code and the decisive output lines.
Coding rules: never rely on `assert` (use explicit `if ...: raise SystemExit(1)`); seed exact sums with `Fraction(0)`;
no floating point in any inequality that is claimed exact; print a single final `ALL CHECKS PASSED` only after all checks.
verdict = PASS only if every claim you could check passed and the checked range genuinely covers what the theorem relies on;
FAIL if any check fails; INCONCLUSIVE if you could not check the decisive claims."""
    elif role in ("redteam", "redteam2"):
        body = ("" if role == "redteam" else
                "You are the SECOND, fully independent red-team (different model). Do NOT read redteam.json.\n\n") + f"""## Inputs (you are given ONLY these)
- Exact theorem + proof note: `{doc_s}`
- Precedent search output: `{rel(pr) if pr.exists() else '(none — search the literature yourself)'}`
- Closest source papers: {', '.join(p.get('closest_sources', [])) or 'identify them from the proof note and by web search'}
- Certificate / verification code you may inspect and run (read-only):
{_list_code(source_dir(p))}
{_list_code(d / 'prove_work') if (d / 'prove_work').exists() else ''}
{_list_code(d / 'verify') if (d / 'verify').exists() else ''}

Do NOT read internal status/decision/review files (STATUS*, DECISION*, REVIEW*, calibration.json, BOARD.md, registry.json):
they contain optimistic framing. Ignore any sentence in the proof note claiming it was already checked,
audited or verified; check everything yourself. Use web search to look for prior coverage of the exact main theorem (2015–2026).

## Task
Try to kill this result per your role rules. `project_id` must be `{pid}`."""
    elif role == "calibrate":
        bl = "\n".join(f"- {b['title']} (ISSN {b['issn']}): `{rel(b['md'])}` — {b['n']} papers" for b in benches(pid))
        saturated = ", ".join(j for j, ids in sorted(venue_load(load_reg(), exclude=pid).items())
                              if len(ids) >= VENUE_CAP) or "(none)"
        body = f"""## Inputs
- Result being screened: `{doc_s}`
- Cold red-team verdict (flaws, classical reductions, scope limits): `{rel(d / 'redteam.json')}`
- Scope check (original target vs final theorem, fresh prior-work search, level cap): `{rel(d / 'scope_check.json') if (d / 'scope_check.json').exists() else '(none)'}`.
  Judge the FINAL theorem, not the original ambition, and never pick a primary venue above its `projected_level`.
- Real recent benchmark papers per candidate journal (fetched from Crossref):
{bl or '(none fetched yet)'}

## Task
Act as the desk-screen editor for EACH journal listed above (one `venue_evaluations` entry per journal, using exactly that
journal's name and ISSN). Compare against the actual benchmark papers by title/DOI, not against generic aims & scope.
Pick one primary venue with LOW or manageable MEDIUM risk and one fallback. If it is a short note, say so and route it
to a letters/short-note venue. Journals only: never recommend a conference.
Breadth rule: do NOT pick as primary a journal that already holds {VENUE_CAP} of our in-flight results: {saturated}.
The frozen ladder `autoresearch/VENUE_TIERS.md` lists equal-level alternatives by field; prefer them.
`project_id` must be `{pid}`."""
    elif role == "draft":
        cal = read_json(d / "calibration.json") or {}
        rtb_p = d / "redteam_b.json"
        rr_p = d / "referee_report.json"
        rr = read_json(rr_p) if rr_p.exists() else None
        rpd_p = d / "referee_post_draft.json"
        rpd = read_json(rpd_p) if rpd_p.exists() else None
        extra_inputs = []
        if rtb_p.exists():
            extra_inputs.append(f"- Second red-team audit (internal only — use to keep scope/claims accurate, never quote it): `{rel(rtb_p)}`")
        if rr:
            extra_inputs.append(
                f"- Mock referee report (internal only — resolve EVERY concern and required change in the manuscript, never quote it): `{rel(rr_p)}`\n"
                f"  - Recommendation: `{rr.get('recommendation', '?')}`\n"
                f"  - Major concerns to resolve: {json.dumps(rr.get('major_concerns', []), ensure_ascii=False)}\n"
                f"  - Minor concerns to resolve: {json.dumps(rr.get('minor_concerns', []), ensure_ascii=False)}\n"
                f"  - Required changes (MANDATORY to implement in `main.tex`, `refs.bib`, and `AUTHOR_REVIEW_GUIDE.md`): "
                f"{json.dumps(rr.get('required_changes', []), ensure_ascii=False)}"
            )
        if rpd:
            extra_inputs.append(
                f"- Post-draft referee re-check (REVISION PASS — revise the existing `{rel(d)}/manuscript/main.tex`, `refs.bib`, and `AUTHOR_REVIEW_GUIDE.md` in place until EVERY item below is completely resolved): `{rel(rpd_p)}`\n"
                f"  - Recommendation: `{rpd.get('recommendation', '?')}`\n"
                f"  - Remaining major concerns: {json.dumps(rpd.get('major_concerns', []), ensure_ascii=False)}\n"
                f"  - Remaining minor concerns: {json.dumps(rpd.get('minor_concerns', []), ensure_ascii=False)}\n"
                f"  - Remaining required changes (MANDATORY): {json.dumps(rpd.get('required_changes', []), ensure_ascii=False)}"
            )
        extra_block = ("\n" + "\n".join(extra_inputs)) if extra_inputs else ""
        rev_step = (
            "\n7. If `referee_report.json` or `referee_post_draft.json` is listed above, implement EVERY `major_concern` and "
            "`required_change` directly in the manuscript (title/scope, pulling decisive proofs out of appendices into the main text, "
            "coverage tables, full literature comparisons with verified DOIs/arXiv IDs in `refs.bib`, and reproducibility commands in "
            "`AUTHOR_REVIEW_GUIDE.md`) before finishing."
            if (rr or rpd) else ""
        )
        body = f"""## Inputs
- Verified result: `{doc_s}`
- Red-team audit (internal only — use it to make the paper accurate, never quote it): `{rel(d / 'redteam.json')}`{extra_block}
- Venue calibration: `{rel(d / 'calibration.json')}` → primary venue: **{cal.get('recommended_primary_venue', '?')}**
  Fix these desk-reject triggers in the prose: {json.dumps(cal.get('desk_reject_triggers_to_fix', []), ensure_ascii=False)}
- Author guide template: `autoresearch/templates/AUTHOR_REVIEW_GUIDE.md`

## Task (Gate 4)
1. Look up the primary journal's current author instructions and AI-use policy (web search) and follow them exactly.
2. Write `{rel(d)}/manuscript/main.tex` (+ `refs.bib`) in that journal's expected class/format. Every bibliography entry
   must be a real work you have verified (DOI or arXiv id). Never invent citations.
3. Use the exact fixed author metadata from your role prompt (never leave `[AUTHOR TO CONFIRM: ...]` placeholders).
4. Compile with `python autoresearch/check_latex.py {rel(d)}/manuscript/main.tex --out-dir {rel(d)}/build` and fix until
   ok=true with 0 overfull boxes and no undefined references/citations.
5. Write `{rel(d)}/manuscript/AUTHOR_REVIEW_GUIDE.md` from the template (3–5 hardest steps with exact locations,
   runnable verification commands, author-only checklist). This file is NOT part of the upload.
6. No internal jargon anywhere in the .tex (red-team, referee_report, gates, desk-reject, model names).{rev_step}"""
    else:
        raise ValueError(role)
    tail = "\n\nReturn ONLY the final JSON object required by the output schema as your last message."
    return "\n".join(head) + body + tail


# -------------------------------------------------------------------- commands
def cmd_status(args) -> int:
    reg = load_reg()
    rows = [p for p in reg["projects"] if args.all or p["stage"] in ACTIVE | {"SCOUT", "READY_FOR_AUTHOR", "AWAITING_AUTHOR", "RESERVE"}]
    if args.id:
        rows = [get(reg, args.id)]
    active = sum(p["stage"] in ACTIVE for p in reg["projects"])
    print(f"WIP {active}/{reg.get('wip_limit', 3)}  |  registry updated {reg.get('updated_utc')}")
    order = {s: i for i, s in enumerate(PIPELINE[::-1])}
    for p in sorted(rows, key=lambda x: order.get(x["stage"], 99)):
        gates = " ".join(f"{g}:{p.get('gates', {}).get(g) or '-'}" for g in GATES)
        tag = ""
        if is_high(p):
            tag = f"  [冲击档 rounds {p.get('g1_rounds', 0)}/{p.get('max_rounds', HIGH_DEFAULTS['max_rounds'])}" \
                  + (f", accept {p['accept_level']}" if p.get("accept_level") else "") + "]"
        print(f"\n[{p['stage']}] {p['id']}  ({gates}){tag}")
        print(f"  {p['title_short']}")
        venue = p.get("target_venue") or ""
        if venue and not venue.upper().startswith("TBD"):
            parts = [x.strip() for x in venue.split("/")]
            lv = " / 备选 ".join(f"{venue_level(x)}（{x.split('(')[0].strip()}）" for x in parts[:2])
            print(f"  预计等级: {lv}")
        if p.get("blocker"):
            print(f"  blocker: {p['blocker']}")
        print(f"  next  : {suggest(p)}")
    issues = [i for i in lint(reg) if i["level"] != "INFO"]
    if issues:
        print(f"\nLint: {len(issues)} issue(s) — run `ar.py lint` for details.")
    return 0


def cmd_check(args) -> int:
    reg = load_reg()
    p = get(reg, args.id)
    gate = args.gate or current_gate(p)
    if gate is None:
        print(f"{p['id']}: all gates PASS (stage {p['stage']}).")
        return 0
    reqs = requirements(p, gate, build=args.build)
    print(f"{p['id']} — {gate} ({GATE_STAGE[gate]}) evidence:")
    for ok, msg in reqs:
        print(f"  [{'x' if ok else ' '}] {msg}")
    print(f"next: {suggest(p)}")
    return 0 if all(ok for ok, _ in reqs) else 1


def _wip_ok(reg: dict, entering: str, p: dict) -> bool:
    if entering not in ACTIVE or p["stage"] in ACTIVE:
        return True
    return sum(x["stage"] in ACTIVE for x in reg["projects"]) < int(reg.get("wip_limit", 3))


def cmd_advance(args) -> int:
    reg = load_reg()
    p = get(reg, args.id)
    if p["stage"] not in PIPELINE:
        sys.exit(f"{p['id']} is in {p['stage']}; use `ar.py promote` (RESERVE) or `ar.py set --stage`.")
    gate = current_gate(p)
    if gate is None:
        p["stage"] = "READY_FOR_AUTHOR"
        save_reg(reg)
        log("advance", p["id"], to="READY_FOR_AUTHOR")
        print(f"{p['id']} → READY_FOR_AUTHOR")
        return 0
    if STAGE_GATE.get(p["stage"]) != gate:
        target = GATE_STAGE[gate]
        if not _wip_ok(reg, target, p):
            print(f"WIP limit reached ({reg.get('wip_limit', 3)}); cannot re-align into {target}.")
            return 1
        print(f"note: stage {p['stage']} but first non-PASS gate is {gate}; re-aligning stage to {target}.")
        log("realign", p["id"], frm=p["stage"], to=target)
        p["stage"] = target
        save_reg(reg)
    reqs = requirements(p, gate, build=(gate == "G4"))
    failed = [m for ok, m in reqs if not ok]
    if failed and not args.force:
        print(f"Cannot pass {gate} for {p['id']}:")
        for m in failed:
            print(f"  - {m}")
        return 1
    if failed and not args.reason:
        sys.exit("--force requires --reason")
    nxt_gate = GATES[GATES.index(gate) + 1] if gate != "G4" else None
    nxt_stage = GATE_STAGE[nxt_gate] if nxt_gate else "READY_FOR_AUTHOR"
    if not _wip_ok(reg, nxt_stage, p):
        print(f"WIP limit reached ({reg.get('wip_limit', 3)}). Finish or park an active project first.")
        return 1
    p.setdefault("gates", {})[gate] = "PASS"
    p["stage"] = nxt_stage
    p["next_action"] = suggest(p)
    save_reg(reg)
    log("advance", p["id"], gate=gate, to=nxt_stage, forced=bool(failed), reason=args.reason, unmet=failed)
    print(f"{p['id']}: {gate}=PASS → {nxt_stage}{'  (FORCED: ' + args.reason + ')' if failed else ''}")
    print(f"next: {p['next_action']}")
    return 0


def cmd_promote(args) -> int:
    reg = load_reg()
    p = get(reg, args.id)
    if p["stage"] not in ("RESERVE", "RETARGET_LETTER", "HOLD_FOR_ARXIV") and not p["stage"].startswith("PARKED"):
        sys.exit(f"{p['id']} is {p['stage']}, not a reserve/parked project.")
    gate = current_gate(p)
    target = GATE_STAGE[gate] if gate else "READY_FOR_AUTHOR"
    if not _wip_ok(reg, target, p):
        print(f"WIP limit reached ({reg.get('wip_limit', 3)}); cannot promote into {target}.")
        return 1
    old = p["stage"]
    p["stage"] = target
    p["next_action"] = suggest(p)
    save_reg(reg)
    log("promote", p["id"], frm=old, to=target)
    print(f"{p['id']}: {old} → {target}\nnext: {p['next_action']}")
    return 0


def cmd_set(args) -> int:
    reg = load_reg()
    p = get(reg, args.id)
    changes = {}
    if args.track is not None and args.track not in ("standard", "high"):
        sys.exit("--track must be standard or high")
    if args.accept_level is not None and args.accept_level not in ("", "L0", "L1", "L2", "L3", "L4", "L5"):
        sys.exit("--accept-level must be L0..L5 (or '' to clear)")
    if (args.accept_level or args.track) and not args.reason:
        sys.exit("--track / --accept-level need --reason (logged)")
    if (getattr(args, "title", None) is not None or getattr(args, "title_short", None) is not None) and not args.reason:
        sys.exit("--title needs --reason (logged)")
    for field in ("stage", "next_action", "target_venue", "blocker", "notes", "external_outcome", "manuscript_tex",
                  "source_path", "ai_policy", "track", "accept_level", "max_rounds", "title", "title_short"):
        val = getattr(args, field)
        if field == "max_rounds" and val is not None:
            val = int(val)
        if val is not None:
            changes[field] = {"old": p.get(field), "new": val}
            if val == "":
                p.pop(field, None)
            else:
                p[field] = val
    for kv in args.gate or []:
        g, _, v = kv.partition("=")
        if g not in GATES or not v:
            sys.exit(f"bad --gate {kv}; use e.g. G2=REVISE")
        if v == "PASS" and not args.reason:
            sys.exit("Setting a gate to PASS by hand needs --reason (prefer `ar.py advance`).")
        changes[g] = {"old": p.get("gates", {}).get(g), "new": v}
        p.setdefault("gates", {})[g] = v
    if args.add_source:
        p.setdefault("closest_sources", []).append(args.add_source)
        changes["closest_sources"] = {"added": args.add_source}
    if not changes:
        sys.exit("nothing to set")
    if p["stage"] in ACTIVE and sum(x["stage"] in ACTIVE for x in reg["projects"]) > int(reg.get("wip_limit", 3)):
        sys.exit("refusing: this would exceed the WIP limit")
    save_reg(reg)
    log("set", p["id"], changes=changes, reason=args.reason)
    print(json.dumps(changes, ensure_ascii=False, indent=2))
    return 0


def cmd_new(args) -> int:
    reg = load_reg()
    if any(p["id"] == args.id for p in reg["projects"]):
        sys.exit(f"{args.id} already exists")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", args.id):
        sys.exit("id must be kebab-case [a-z0-9-]")
    p = {
        "id": args.id, "title_short": args.title, "domain": args.domain,
        "stage": "SCOUT", "target_venue": "TBD", "source_path": args.source or "",
        "gates": {g: "PENDING" for g in GATES}, "next_action": "", "notes": args.notes or "",
        "created_utc": now(),
    }
    if not p["source_path"]:
        p.pop("source_path")
    if args.track == "high":
        p["track"] = "high"
    if args.merge_from:
        mids = [m.strip() for m in args.merge_from.split(",") if m.strip()]
        known = {x["id"] for x in reg["projects"]}
        missing = [m for m in mids if m not in known]
        if missing:
            sys.exit(f"--merge-from: unknown project(s) {missing}")
        p["merged_from"] = mids
    reg["projects"].append(p)
    p["next_action"] = suggest(p)
    rundir(args.id).mkdir(parents=True, exist_ok=True)
    save_reg(reg)
    log("new", args.id, title=args.title)
    print(f"created {args.id} in SCOUT; run dir {rel(rundir(args.id))}\nnext: {p['next_action']}")
    return 0


def cmd_precedent(args) -> int:
    get(load_reg(), args.id)
    cmd = [PY, str(AR / "precedent_gate.py"), "--project", args.id, "--query", args.query,
           "--rows", str(args.rows), "--out-dir", str(rundir(args.id))]
    rc = subprocess.call(cmd)
    log("precedent", args.id, query=args.query, rc=rc)
    return rc


def cmd_bench(args) -> int:
    get(load_reg(), args.id)
    out = rundir(args.id) / f"bench_{args.tag}.md"
    cmd = [PY, str(AR / "venue_benchmark.py"), "--issn", args.issn, "--query", args.query,
           "--since", str(args.since), "--rows", str(args.rows), "--out", str(out)]
    rc = subprocess.call(cmd)
    n = len((read_json(out.with_suffix(".json")) or {}).get("works", []))
    if rc == 0 and n < 5:
        print(f"WARNING: only {n} papers fetched; Gate 3 needs >=5 per journal (widen --since/--rows or drop --query).")
    log("bench", args.id, issn=args.issn, tag=args.tag, fetched=n, rc=rc)
    return rc


def cmd_prompt(args) -> int:
    p = get(load_reg(), args.id)
    text = build_task(p, args.role)
    path = rundir(args.id) / "prompts" / f"{args.role}_{stamp()}.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    print(text if args.show else rel(path))
    return 0


def _preflight(reg: dict, p: dict, role: str) -> list[str]:
    errs = []
    g = p.get("gates", {})
    if role in ("verify", "redteam", "calibrate", "draft") and proof_doc(p) is None:
        errs.append("no proof note / source to work from")
    if role in ("prove", "verify", "redteam", "calibrate", "draft", "weigh", "redteam2", "referee", "referee_draft") and p["stage"] not in ACTIVE:
        errs.append(f"project is {p['stage']}, not an active WIP stage (promote/advance first)")
    if role in HIGH_ONLY_ROLES and not is_high(p):
        errs.append(f"role {role} belongs to the high track (ar.py set {p['id']} --track high)")
    if role in ("redteam2",) and proof_doc(p) is None:
        errs.append("no proof note to red-team")
    if role == "referee" and not (rundir(p["id"]) / "calibration.json").exists():
        errs.append("referee needs calibration.json (target journal) first")
    if role == "referee_draft":
        if not manuscript_tex(p).exists():
            errs.append(f"referee_draft needs finished manuscript first ({rel(manuscript_tex(p))})")
        if is_high(p) and not (rundir(p["id"]) / "referee_report.json").exists():
            errs.append("referee_draft needs Gate-3 referee_report.json first")
    if role == "scope":
        if proof_doc(p) is None:
            errs.append("no proof note to scope-check")
        if p["stage"] not in ACTIVE:
            errs.append(f"project is {p['stage']}, not an active WIP stage (promote/advance first)")
    if role == "calibrate":
        if not is_pass(g.get("G2")):
            errs.append("Gate 2 must PASS before calibration")
        if len([b for b in benches(p["id"]) if b["n"] >= 5]) < 2:
            errs.append("need >=2 journals with >=5 benchmark papers (ar.py bench)")
    if role == "draft" and not (is_pass(g.get("G2")) and is_pass(g.get("G3"))):
        errs.append("invariant 3: no LaTeX before Gate 2 AND Gate 3 PASS")
    return errs


def ingest(reg: dict, p: dict, role: str, data: dict, out: Path, route: str | None = None) -> None:
    rec = {"ts": now(), "out": rel(out)}
    if role == "prove" and route:
        rec["status"] = data.get("status")
        rec["route"] = route
        p.setdefault("last_runs", {})[f"prove:{route}"] = rec
        p["next_action"] = suggest(p)
        return
    if role == "prove":
        rec["status"] = data.get("status")
        if is_high(p):
            p["g1_rounds"] = int(p.get("g1_rounds", 0)) + 1
            new_idea = bool(data.get("genuinely_new_idea"))
            p["g1_stall"] = 0 if (new_idea or data.get("status") == "PROVED") else int(p.get("g1_stall", 0)) + 1
            mx = int(p.get("max_rounds", HIGH_DEFAULTS["max_rounds"]))
            if p["g1_stall"] >= HIGH_DEFAULTS["stall_limit"] or p["g1_rounds"] >= mx:
                print(f"HIGH-TRACK STOP RULE: rounds {p['g1_rounds']}/{mx}, stall {p['g1_stall']} → bank the best partial "
                      f"result (ar.py set {p['id']} --accept-level L2 --reason ...) or park it")
        elif data.get("status") in ("FAILED", "PARTIAL") and not data.get("genuinely_new_idea"):
            p["g1_failures"] = int(p.get("g1_failures", 0)) + 1
            if p["g1_failures"] >= 2:
                print("KILL RULE: core bridge failed twice without a new idea → consider "
                      f"`ar.py set {p['id']} --stage PARKED_BLOCKED --reason ...`")
    elif role == "speedtest":
        rec["status"] = data.get("status")
        if data.get("status") == "PROVED":
            print("SPEED TEST SOLVED IT: too light for the high track → ar.py set "
                  f"{p['id']} --track standard --reason 'quick-solvable'")
    elif role == "weigh":
        rec["verdict"] = data.get("verdict")
        rec["level_as_is"] = data.get("projected_level_as_is")
        rec["next_target"] = data.get("next_target")
    elif role == "redteam2":
        rec["verdict"] = data.get("verdict")
        rec["confidence"] = data.get("confidence")
        if data.get("verdict") in ("REVISE_PROOF", "KILL"):
            p.setdefault("gates", {})["G2"] = data["verdict"]
    elif role in ("referee", "referee_draft"):
        rec["recommendation"] = data.get("recommendation")
        rec["journal"] = data.get("journal")
        rec["major_concerns"] = len(data.get("major_concerns") or [])
    elif role == "verify":
        rec["verdict"] = data.get("verdict")
    elif role == "scope":
        rec["verdict"] = data.get("verdict")
        rec["scope_changed"] = data.get("scope_changed")
        rec["known_result"] = data.get("known_result")
        rec["projected_level"] = data.get("projected_level")
    elif role == "redteam":
        rec["verdict"] = data.get("verdict")
        rec["confidence"] = data.get("confidence")
        if data.get("verdict") in ("REVISE_PROOF", "KILL"):
            p.setdefault("gates", {})["G2"] = data["verdict"]
    elif role == "calibrate":
        rec["primary"] = data.get("recommended_primary_venue")
        rec["publishability"] = data.get("overall_publishability")
        rec["level"] = venue_level(data.get("recommended_primary_venue"))
        rec["fallback_level"] = venue_level(data.get("recommended_fallback_venue"))
        p["venue_suggestion"] = f"{data.get('recommended_primary_venue')} / fallback {data.get('recommended_fallback_venue')}"
    elif role == "draft":
        rec["main_tex"] = data.get("main_tex")
    p.setdefault("last_runs", {})[role] = rec
    p["next_action"] = suggest(p)


def validate(data: dict, schema_path: Path) -> list[str]:
    try:
        import jsonschema
    except ImportError:
        return []
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return [e.message for e in jsonschema.Draft7Validator(schema).iter_errors(data)][:5]


def cmd_run(args) -> int:
    reg = load_reg()
    p = get(reg, args.id)
    role = args.role
    cfg = dict(ROLES[role])
    errs = _preflight(reg, p, role)
    if errs and not args.force:
        print("Preflight failed:\n  - " + "\n  - ".join(errs))
        return 1
    route = getattr(args, "route", None)
    if route and role != "prove":
        sys.exit("--route is only for the prove role")
    if route and not re.fullmatch(r"[A-Za-z0-9_-]{1,20}", route):
        sys.exit("route name must be [A-Za-z0-9_-]{1,20}")
    d = rundir(args.id)
    d.mkdir(parents=True, exist_ok=True)
    prompt_path = d / "prompts" / f"{role}{'_' + route if route else ''}_{stamp()}.md"
    prompt_path.parent.mkdir(parents=True, exist_ok=True)
    task = build_task(p, role, route)
    if args.extra:
        task += "\n\n## Additional director instructions\n" + Path(args.extra).read_text(encoding="utf-8")
    prompt_path.write_text(task, encoding="utf-8")

    out = (d / "routes" / route / cfg["out"]) if route else (d / cfg["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    archived = None
    if out.exists():
        archived = d / "history" / f"{out.stem}_{stamp()}{out.suffix}"
        archived.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out, archived)
        out.unlink()

    cmd = [PY, str(AR / "worker_runner.py"), "--project", args.id, "--role", role,
           "--prompt-file", str(prompt_path), "--effort", args.effort or cfg["effort"],
           "--sandbox", cfg["sandbox"], "--schema", str(SCHEMAS / cfg["schema"]),
           "--out", str(out), "--timeout", str(args.timeout or cfg["timeout"])]
    model = args.model or cfg.get("model")
    if model:
        cmd += ["--model", model]
    if cfg["search"] and not args.no_search:
        cmd.append("--search")
    if args.dry_run:
        print(" ".join(f'"{c}"' if " " in c else c for c in cmd))
        if archived:
            shutil.copy2(archived, out)
        return 0
    print(f"running {role} for {args.id} (timeout {args.timeout or cfg['timeout']}s) ...", flush=True)
    rc = subprocess.call(cmd)
    data = read_json(out)
    if rc != 0 or not data or data.get("_unparseable"):
        if archived and (not out.exists() or out.stat().st_size == 0 or not data or data.get("_unparseable")):
            # restore the previous output when the failed run left nothing usable (e.g. empty file on usage-limit errors)
            shutil.copy2(archived, out)
        log("run_failed", args.id, role=role, rc=rc, prompt=rel(prompt_path))
        print(f"run failed (rc={rc}); previous output restored if any.")
        return rc or 1
    problems = validate(data, SCHEMAS / cfg["schema"])
    if problems:
        print("WARNING: output does not match schema:", problems)
    with reg_lock():
        reg = load_reg()
        p = get(reg, args.id)
        ingest(reg, p, role, data, out, route)
        save_reg(reg)
    key = f"prove:{route}" if route else role
    log("run", args.id, role=role, route=route, model=model, out=rel(out), prompt=rel(prompt_path),
        summary=p["last_runs"][key])
    print(json.dumps(p["last_runs"][key], ensure_ascii=False))
    print(f"next: {p['next_action']}")
    return 0


def cmd_attest(args) -> int:
    """Director records a manually performed check (e.g. Track A re-run by hand)."""
    reg = load_reg()
    p = get(reg, args.id)
    path = rundir(args.id) / f"attest_{args.check}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    rec = {"project_id": args.id, "check": args.check, "result": args.result, "by": args.by,
           "ts": now(), "commands": args.cmd or [], "note": args.note}
    path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    log("attest", p["id"], **{k: v for k, v in rec.items() if k != "project_id"})
    print(f"wrote {rel(path)}")
    return 0


def cmd_lint(args) -> int:
    issues = lint(load_reg())
    for i in issues:
        print(f"{i['level']:5} {i['project'] or '-':32} {i['msg']}")
    if not issues:
        print("lint clean")
    return 1 if any(i["level"] == "ERROR" for i in issues) else 0


def breadth_report(reg: dict) -> list[str]:
    """Markdown lines: field buckets and journal load of non-legacy projects (breadth rules, 2026-11-25)."""
    live = [q for q in reg["projects"] if q["stage"] in INFLIGHT_STAGES | {"RESERVE", "SCOUT"}
            or q["stage"].startswith("PARKED")]
    buckets: dict[str, int] = {}
    for q in live:
        b = domain_bucket(q.get("domain"))
        buckets[b] = buckets.get(b, 0) + 1
    n = len(live) or 1
    out = ["| 方向 | 项目数 | 占比 |", "|---|---:|---:|"]
    out += [f"| {b} | {c} | {100 * c // n}% |" for b, c in sorted(buckets.items(), key=lambda x: -x[1])]
    load = venue_load(reg)
    out += ["", f"| 主投期刊（在途） | 篇数 | 状态 |", "|---|---:|---|"]
    for j, ids in sorted(load.items(), key=lambda x: -len(x[1])):
        flag = "超限，需改投" if len(ids) > VENUE_CAP else ("已满" if len(ids) == VENUE_CAP else "")
        out.append(f"| {j} | {len(ids)} | {flag} |")
    sat = [j for j, ids in load.items() if len(ids) >= VENUE_CAP]
    out += ["", "已满/超限（侦察和校准时避开）：" + ("、".join(sorted(sat)) or "无")]
    return out


def cmd_breadth(args) -> int:
    print("\n".join(breadth_report(load_reg())))
    return 0


def cmd_bundle(args) -> int:
    reg = load_reg()
    p = get(reg, args.id)
    g = p.get("gates", {})
    if not (is_pass(g.get("G2")) and is_pass(g.get("G3"))) and not args.force:
        sys.exit("invariant 3: bundle only after G2 and G3 PASS")
    tex = Path(args.tex).resolve() if args.tex else manuscript_tex(p)
    if not tex.exists():
        sys.exit(f"manuscript not found: {tex}")
    ensure_guide_trace(p)   # the guide is never uploaded; refresh its scope trace first
    src = tex.parent
    up = rundir(args.id) / "upload"
    if up.exists():
        shutil.rmtree(up)
    up.mkdir(parents=True)
    copied, skipped = [], []
    for f in sorted(src.rglob("*")):
        if not f.is_file() or "build" in f.relative_to(src).parts:
            continue
        name = f.relative_to(src).as_posix()
        supp_readme = name.lower().startswith("supplement/") and f.name.lower() == "readme.md"
        if not supp_readme and (f.suffix.lower() not in UPLOAD_EXT
                                or any(re.search(pt, name, re.I) for pt in INTERNAL_NAME_PATTERNS)):
            skipped.append(name)
            continue
        dst = up / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
        copied.append(name)
    for extra in args.extra or []:
        shutil.copy2(extra, up / Path(extra).name)
        copied.append(Path(extra).name)
    issues = []
    for t in up.rglob("*.tex"):
        issues += [f"{t.name}: {m}" for m in prose_lint(t.read_text(encoding="utf-8", errors="replace"),
                                                         front_matter_only=(t.name == tex.name))]
    build_dir = rundir(args.id) / "build_upload"
    res = build_tex(up / tex.name, build_dir)
    if res.get("ok"):
        for suffix in (".pdf", ".bbl"):
            artifact = build_dir / (tex.stem + suffix)
            if artifact.is_file():
                shutil.copy2(artifact, up / artifact.name)
                if artifact.name not in copied:
                    copied.append(artifact.name)
    zpath = rundir(args.id) / "upload.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
        for f in up.rglob("*"):
            if f.is_file():
                z.write(f, f.relative_to(up).as_posix())
    report = {"upload_dir": rel(up), "zip": rel(zpath), "copied": copied, "excluded": skipped,
              "lint_issues": issues, "build": res}
    (rundir(args.id) / "bundle_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    log("bundle", args.id, files=len(copied), lint_issues=len(issues), build_ok=res.get("ok"))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not issues and res.get("ok") else 1


def cmd_log(args) -> int:
    if not HIST.exists():
        print("(no history yet)")
        return 0
    lines = HIST.read_text(encoding="utf-8").splitlines()
    recs = [json.loads(x) for x in lines if x.strip()]
    if args.id:
        recs = [r for r in recs if r.get("project") == args.id]
    for r in recs[-args.n:]:
        extra = {k: v for k, v in r.items() if k not in ("ts", "event", "project")}
        print(f"{r['ts']}  {r['event']:10} {r.get('project') or '-':30} {json.dumps(extra, ensure_ascii=False)[:160]}")
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("status", help="portfolio overview with suggested next command")
    s.add_argument("id", nargs="?")
    s.add_argument("--all", action="store_true", help="include legacy/parked projects")
    s.set_defaults(fn=cmd_status)

    s = sub.add_parser("check", help="show evidence for the current (or given) gate")
    s.add_argument("id")
    s.add_argument("--gate", choices=GATES)
    s.add_argument("--build", action="store_true", help="also compile LaTeX for G4")
    s.set_defaults(fn=cmd_check)

    s = sub.add_parser("advance", help="pass the current gate if its evidence is complete")
    s.add_argument("id")
    s.add_argument("--force", action="store_true")
    s.add_argument("--reason")
    s.set_defaults(fn=cmd_advance)

    s = sub.add_parser("promote", help="move a RESERVE/PARKED project into the pipeline (WIP-checked)")
    s.add_argument("id")
    s.set_defaults(fn=cmd_promote)

    s = sub.add_parser("set", help="edit registry fields (logged)")
    s.add_argument("id")
    for f in ("stage", "next_action", "target_venue", "blocker", "notes", "external_outcome", "manuscript_tex", "source_path", "ai_policy",
              "track", "accept_level", "max_rounds", "title", "title_short"):
        s.add_argument("--" + f.replace("_", "-"), dest=f)
    s.add_argument("--gate", action="append", help="e.g. --gate G2=REVISE (PASS requires --reason)")
    s.add_argument("--add-source", help="append a closest-source citation/URL for red-team")
    s.add_argument("--reason")
    s.set_defaults(fn=cmd_set)

    s = sub.add_parser("new", help="register a new SCOUT project")
    s.add_argument("id")
    s.add_argument("--title", required=True)
    s.add_argument("--domain", required=True)
    s.add_argument("--source")
    s.add_argument("--notes")
    s.add_argument("--track", choices=["standard", "high"], default="standard",
                   help="high = 冲击档: speed test, weight check, 2 red-teams, mock referee, multi-round proving")
    s.add_argument("--merge-from", help="comma-separated project ids whose results this paper combines")
    s.set_defaults(fn=cmd_new)

    s = sub.add_parser("precedent", help="Gate 0 precedent/collision search")
    s.add_argument("id")
    s.add_argument("--query", required=True)
    s.add_argument("--rows", type=int, default=10)
    s.set_defaults(fn=cmd_precedent)

    s = sub.add_parser("bench", help="Gate 3 benchmark papers for one journal")
    s.add_argument("id")
    s.add_argument("--tag", required=True, help="short journal tag, e.g. dm, ejc")
    s.add_argument("--issn", required=True)
    s.add_argument("--query", default="")
    s.add_argument("--since", type=int, default=2024)
    s.add_argument("--rows", type=int, default=8)
    s.set_defaults(fn=cmd_bench)

    s = sub.add_parser("prompt", help="assemble a role prompt without running it")
    s.add_argument("id")
    s.add_argument("role", choices=list(ROLES))
    s.add_argument("--show", action="store_true")
    s.set_defaults(fn=cmd_prompt)

    s = sub.add_parser("run", help="run a worker role and ingest its verdict")
    s.add_argument("id")
    s.add_argument("role", choices=list(ROLES))
    s.add_argument("--effort", choices=["low", "medium", "high", "xhigh"])
    s.add_argument("--timeout", type=int)
    s.add_argument("--model", help="override (e.g. secondary-auditor, needs justification)")
    s.add_argument("--extra", help="file with extra director instructions appended to the task")
    s.add_argument("--route", help="prove only: parallel route name (writes runs/<id>/routes/<route>/)")
    s.add_argument("--no-search", action="store_true")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--force", action="store_true", help="skip preflight (logged)")
    s.set_defaults(fn=cmd_run)

    s = sub.add_parser("attest", help="record a check the Director performed by hand")
    s.add_argument("id")
    s.add_argument("check", help="e.g. G2A")
    s.add_argument("--result", required=True, choices=["PASS", "FAIL"])
    s.add_argument("--by", default="Director")
    s.add_argument("--cmd", action="append", help="exact command run (repeatable)")
    s.add_argument("--note", required=True)
    s.set_defaults(fn=cmd_attest)

    s = sub.add_parser("lint", help="check hard invariants across the registry")
    s.set_defaults(fn=cmd_lint)

    s = sub.add_parser("breadth", help="field-bucket mix and per-journal load (breadth rules)")
    s.set_defaults(fn=cmd_breadth)

    s = sub.add_parser("bundle", help="Gate 4 clean upload bundle + build + prose lint")
    s.add_argument("id")
    s.add_argument("--tex")
    s.add_argument("--extra", action="append")
    s.add_argument("--force", action="store_true")
    s.set_defaults(fn=cmd_bundle)

    s = sub.add_parser("trace", help="write/refresh the scope trace at the top of AUTHOR_REVIEW_GUIDE.md (id or 'all')")
    s.add_argument("id")
    s.set_defaults(fn=cmd_trace)

    s = sub.add_parser("log", help="show the audit trail")
    s.add_argument("id", nargs="?")
    s.add_argument("-n", type=int, default=30)
    s.set_defaults(fn=cmd_log)

    args = ap.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
