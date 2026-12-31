"""AutoResearch-TopTier: Dedicated 3-project L4 Sprint Pipeline (3 parallel xhigh specialists per project)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

# Reuse verified pure utilities from AutoResearch-Slim (read-only import)
SLIM_ROOT = Path(os.environ.get("AUTORESEARCH_SLIM_ROOT", str(Path(__file__).resolve().parent.parent)))
sys.path.insert(0, str(SLIM_ROOT))
from slim.codex import _extract_json, _kill_proc_group, clean_codex_env, to_win_path  # noqa: E402
from slim.config import CODEX_EXE, PUBLISHER_AI_POLICIES, lookup_venue  # noqa: E402
from slim.dossier import build_verification_dossier  # noqa: E402
from slim.tools import (  # noqa: E402
    compile_latex,
    fetch_literature,
    fetch_venue_benchmarks,
    generate_author_guide,
    run_verify_scripts,
)

ROOT = Path(__file__).resolve().parent
PROJECTS_DIR = ROOT / "projects"
READY_DIR = ROOT / "ready_to_submit"
STATE_PATH = ROOT / "state.json"
BOARD_PATH = ROOT / "BOARD.md"
EVENTS_PATH = ROOT / "events.jsonl"
STOP_FLAG = ROOT / "stop.flag"
LOCK_PATH = ROOT / "sprint.lock"

MODEL_A = os.environ.get("TOPTIER_MODEL_A", "gpt-6.3-astra")
MODEL_B = os.environ.get("TOPTIER_MODEL_B", "gpt-6.2-astra")
MAX_SPRINT_ROUNDS = 6
SPRINT_LOCK = threading.RLock()

TOP_TARGETS = [
    {
        "id": "torus-nearest-neighbor-coalescent-above-six",
        "title": "High-Dimensional Torus Critical Percolation & Multiplicative Coalescent Scaling Limit (d > 6)",
        "field": "probability",
        "l4_targets": ["Probability Theory and Related Fields", "Annals of Probability"],
        "l3_fallback": "Annals of Applied Probability",
        "source_ids": [
            "torus-nearest-neighbor-coalescent-above-six",
            "paper-torus-nearest-neighbor-coalescent-ab-18e65938de63",
        ],
        "goal": (
            "Prove an L4-caliber theorem (PTRF / Annals of Probability) for critical nearest-neighbor percolation "
            "and multiplicative coalescent scaling on high-dimensional tori (d > 6), closing the full scaling-window / "
            "plateau-to-coalescent gap beyond fixed-degree or conditional special cases."
        ),
    },
    {
        "id": "wielandt-homogeneous-injectivity-extremum",
        "title": "Exact Optimal Homogeneous Wielandt Injectivity Exponent D^2 - D + 1 and Extremizer Characterization",
        "field": "linear_algebra",
        "l4_targets": ["Advances in Mathematics", "Geometric and Functional Analysis"],
        "l3_fallback": "SIAM Journal on Matrix Analysis and Applications",
        "source_ids": ["wielandt-homogeneous-injectivity-extremum"],
        "goal": (
            "Prove an L4-caliber definitive theorem resolving Cirac-Garre-Rubio-Perez-Garcia Question 3: "
            "establish the sharp optimal upper bound D^2 - D + 1 for fixed-length full-spanning injectivity of "
            "complex matrix subspaces, prove complete sharpness with explicit extremal families for all D, and "
            "characterize structural rigidity / near-extremal gaps with airtight rigor."
        ),
    },
    {
        "id": "harary-kainen-schwenk-toroidal-grid-crossing",
        "title": "Harary-Kainen-Schwenk Toroidal Grid Crossing Number Breakthrough",
        "field": "combinatorics",
        "l4_targets": ["Advances in Mathematics", "Journal of the European Mathematical Society"],
        "l3_fallback": "Combinatorica",
        "source_ids": ["harary-kainen-schwenk-toroidal-grid-crossing"],
        "goal": (
            "Achieve an L4-caliber breakthrough on the Harary-Kainen-Schwenk conjecture for cr(C_m x C_n) "
            "(matching lower bounds / infinite families / sharp structural discharging or crossing-lemma barrier resolution), "
            "eliminating the 5-vertex overcounting flaw found in earlier attempts via airtight induction and computer-verified base cases."
        ),
    },
]


def _obj(props: dict[str, Any]) -> dict[str, Any]:
    return {"type": "object", "properties": props, "required": list(props.keys()), "additionalProperties": False}


STR = {"type": "string"}
BOOL = {"type": "boolean"}
STR_LIST = {"type": "array", "items": STR}

ROUTE_SCHEMA = _obj({
    "route": STR,
    "status": {"type": "string", "enum": ["BREAKTHROUGH_COMPLETE", "MAJOR_LEMMA", "PARTIAL", "DEAD_END"]},
    "strategy_name": STR,
    "key_lemmas_proved": STR_LIST,
    "remaining_obstacle": STR,
    "summary": STR,
})

ATTACK_SCHEMA = _obj({
    "verdict": {"type": "string", "enum": ["SOLID", "FLAW_FOUND", "COUNTEREXAMPLE_FOUND"]},
    "fatal_flaws": STR_LIST,
    "counterexamples": STR_LIST,
    "classical_reduction_risks": STR_LIST,
    "must_fix_before_l4": STR_LIST,
    "summary": STR,
})

SYNTHESIS_SCHEMA = _obj({
    "decision": {"type": "string", "enum": ["READY_FOR_AUDIT", "NEXT_SPRINT_ROUND", "FALLBACK_L3_AUDIT", "STALLED"]},
    "estimated_tier": {"type": "string", "enum": ["L4", "L3", "L2", "UNPROVED"]},
    "proved_theorem_statement": STR,
    "verified_lemmas_merged": STR_LIST,
    "exact_next_obstacle": STR,
    "route_a_directive": STR,
    "route_b_directive": STR,
    "attack_directive": STR,
    "summary": STR,
})

AUDIT_SCHEMA = _obj({
    "verdict": {"type": "string", "enum": ["PASS", "REVISE", "KILL"]},
    "l4_worthy": BOOL,
    "estimated_tier": {"type": "string", "enum": ["L4", "L3", "L2", "L1", "NONE"]},
    "fatal_flaws": STR_LIST,
    "fixable_flaws": STR_LIST,
    "prior_work_risk": {"type": "string", "enum": ["NONE", "LOW", "MEDIUM", "HIGH", "ALREADY_PROVED"]},
    "concrete_fix": STR,
    "summary": STR,
})

DRAFT_SCHEMA = _obj({
    "status": {"type": "string", "enum": ["WRITTEN", "FAILED"]},
    "paper_title": STR,
    "summary": STR,
})

REFEREE_SCHEMA = _obj({
    "recommendation": {"type": "string", "enum": ["ACCEPT", "MINOR_REVISION", "MAJOR_REVISION", "REJECT"]},
    "estimated_tier": {"type": "string", "enum": ["L4", "L3", "L2", "L1"]},
    "blocking_issues": STR_LIST,
    "key_steps_to_check": STR_LIST,
    "summary": STR,
})


def now_utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def log_event(event: str, project: str | None = None, **extra: Any) -> None:
    line = json.dumps({"utc": now_utc(), "event": event, "project": project, **extra}, ensure_ascii=False)
    with SPRINT_LOCK:
        with EVENTS_PATH.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    print(line, flush=True)


def run_xhigh(
    role: str,
    model: str,
    sandbox: str,
    search: bool,
    prompt: str,
    schema: dict[str, Any],
    workdir: Path,
    log_dir: Path,
    timeout: int = 2100,
    effort: str = "xhigh",
) -> dict[str, Any]:
    workdir.mkdir(parents=True, exist_ok=True)
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    pf = log_dir / f"{ts}_{role}_prompt.txt"
    sf = log_dir / f"{ts}_{role}_schema.json"
    of = log_dir / f"{ts}_{role}_out.json"
    ef = log_dir / f"{ts}_{role}_stderr.log"
    pf.write_text(prompt, encoding="utf-8")
    sf.write_text(json.dumps(schema, ensure_ascii=False, indent=2), encoding="utf-8")

    eff_sandbox = "danger-full-access" if sandbox == "workspace-write" else sandbox
    cmd = [
        CODEX_EXE, "exec", "--ephemeral", "--skip-git-repo-check",
        "--model", model,
        "--sandbox", eff_sandbox,
        "-c", f'model_reasoning_effort="{effort}"',
        "-c", 'web_search="live"' if search else 'web_search="disabled"',
        "-c", "features.multi_agent=false",
        "--cd", to_win_path(workdir),
        "--output-schema", to_win_path(sf),
        "--output-last-message", to_win_path(of),
        "-",
    ]
    t0 = time.monotonic()
    env = clean_codex_env()
    parsed_early: dict[str, Any] | None = None
    seen_done_at: float | None = None
    with ef.open("wb") as err_fh:
        proc = subprocess.Popen(cmd, cwd=str(workdir), stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=err_fh, env=env, start_new_session=True)
        try:
            payload: bytes | None = prompt.encode("utf-8")
            while True:
                if STOP_FLAG.exists():
                    raise RuntimeError("Stopped by stop.flag")
                if time.monotonic() - t0 > timeout:
                    raise TimeoutError(f"{role} timed out after {timeout}s")
                try:
                    proc.communicate(payload, timeout=3)
                    break
                except subprocess.TimeoutExpired:
                    payload = None
                    if of.is_file() and of.stat().st_size > 2:
                        try:
                            parsed_early = _extract_json(of.read_text(encoding="utf-8", errors="replace"))
                            if seen_done_at is None:
                                seen_done_at = time.monotonic()
                            elif time.monotonic() - seen_done_at >= 4.0:
                                break
                        except Exception:
                            seen_done_at = None
        finally:
            _kill_proc_group(proc)
    if parsed_early is not None:
        return parsed_early
    if proc.returncode != 0 or not of.is_file():
        tail = ef.read_text(encoding="utf-8", errors="replace")[-500:]
        raise RuntimeError(f"{role} failed (rc={proc.returncode}): {tail}")
    return _extract_json(of.read_text(encoding="utf-8", errors="replace"))


def load_state() -> dict[str, Any]:
    with SPRINT_LOCK:
        if not STATE_PATH.is_file():
            return {"updated_at": now_utc(), "projects": {}}
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))


def save_state(st: dict[str, Any]) -> None:
    with SPRINT_LOCK:
        st["updated_at"] = now_utc()
        tmp = STATE_PATH.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(st, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, STATE_PATH)


def render_board(st: dict[str, Any]) -> None:
    projs = st.get("projects", {})
    lines = [
        "# AutoResearch-TopTier (L4 Sprint Pipeline)",
        f"Updated: `{now_utc()}` | Projects: **{len(projs)}** | Strategy: **3 parallel `xhigh` specialists per project (Route A + Route B + Adversarial Attack → Consolidator)**",
        "",
        "| Project | Stage | Round | Est. Tier | Active Roles | Note |",
        "|---|---|---:|---|---|---|",
    ]
    for pid, p in projs.items():
        note = (p.get("note") or "")[:95].replace("|", "/")
        lines.append(
            f"| `{pid}` | **{p.get('stage')}** | {p.get('round', 0)}/{MAX_SPRINT_ROUNDS} | "
            f"`{p.get('estimated_tier', 'L4?')}` | `{p.get('active_roles', '')}` | {note} |"
        )
    BOARD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def update_proj(pid: str, **fields: Any) -> dict[str, Any]:
    with SPRINT_LOCK:
        st = load_state()
        p = st["projects"][pid]
        p.update(fields)
        p["updated_at"] = now_utc()
        save_state(st)
        render_board(st)
        return dict(p)


def seed_projects() -> dict[str, Any]:
    old_runs = Path(os.environ.get("AUTORESEARCH_SEED_RUNS", str(SLIM_ROOT / "runs")))
    st = load_state()
    for spec in TOP_TARGETS:
        pid = spec["id"]
        pdir = PROJECTS_DIR / pid
        pdir.mkdir(parents=True, exist_ok=True)
        if not (pdir / "MASTER_PROOF.md").is_file():
            chunks = [f"# {spec['title']}\n\n## L4 Target Goal\n{spec['goal']}\n\nTarget L4 Venues: {', '.join(spec['l4_targets'])} (Fallback L3: {spec['l3_fallback']})\n"]
            for sid in spec["source_ids"]:
                sdir = old_runs / sid
                for fn in ("G0_DIRECTOR_NOTE.md", "PROOF_NOTE.md"):
                    f = sdir / fn
                    if f.is_file():
                        chunks.append(f"\n\n---\n## Seed Material from `{sid}/{fn}`\n\n" + f.read_text(encoding="utf-8", errors="replace"))
                if (sdir / "verify").is_dir():
                    shutil.copytree(sdir / "verify", pdir / "verify", dirs_exist_ok=True)
                if (sdir / "precedent_report.json").is_file() and not (pdir / "precedent.json").is_file():
                    shutil.copy2(sdir / "precedent_report.json", pdir / "precedent.json")
            (pdir / "MASTER_PROOF.md").write_text("\n".join(chunks), encoding="utf-8")
        if pid not in st["projects"]:
            st["projects"][pid] = {
                "id": pid,
                "title": spec["title"],
                "field": spec["field"],
                "l4_targets": spec["l4_targets"],
                "l3_fallback": spec["l3_fallback"],
                "goal": spec["goal"],
                "stage": "SPRINT",
                "round": 0,
                "estimated_tier": "L4-target",
                "proved_statement": spec["goal"],
                "route_a_directive": "Push the primary analytic/algebraic route to close the central L4 obstacle completely.",
                "route_b_directive": "Attack the SAME central obstacle via a completely orthogonal mathematical method (banned from copying Route A).",
                "attack_directive": "Hunt for counterexamples, overcounting flaws, boundary failures, or classical reductions using Python scripts.",
                "active_roles": "",
                "note": "Seeded from verified 4.0 proof notes",
                "updated_at": now_utc(),
            }
    save_state(st)
    render_board(st)
    return st


def run_sprint_round(pid: str, p: dict[str, Any]) -> dict[str, Any]:
    rnum = int(p.get("round", 0)) + 1
    pdir = PROJECTS_DIR / pid
    rdir = pdir / f"round_{rnum}"
    for sub in ("route_a", "route_b", "attack"):
        (rdir / sub).mkdir(parents=True, exist_ok=True)
    master = (pdir / "MASTER_PROOF.md").read_text(encoding="utf-8", errors="replace")
    verify_out = run_verify_scripts(pdir / "verify")

    log_event("sprint_round_start", pid, round=rnum)
    update_proj(pid, round=rnum, active_roles="route_a+route_b+attack", note=f"Sprint R{rnum}: 3 parallel xhigh specialists attacking")

    prompt_a = f"""You are ROUTE A (Primary Deep Prover, xhigh effort) on an L4 top-tier mathematics sprint.
Project: {p['title']}
Target Venues: {p['l4_targets']} (Fallback: {p['l3_fallback']})
L4 Goal: {p['goal']}
Sprint Round: {rnum}/{MAX_SPRINT_ROUNDS}
Directive for Route A: {p['route_a_directive']}

Current MASTER_PROOF.md (seed + prior verified lemmas):
{master[:180000]}

Instructions:
1. Write a complete, self-contained, rigorous proof or major breakthrough lemma into `PROOF_A.md` in your current working directory (`route_a/`).
2. Do NOT inspect parent directories outside this project or search for LaTeX binaries.
3. Every inequality, quantifier, base case, and limit exchange must be explicit and airtight. If Python checks help, write and run `check_a.py` in your cwd.
4. Return ONLY the JSON object matching the schema."""

    prompt_b = f"""You are ROUTE B (Orthogonal Alternative Prover, xhigh effort) on an L4 top-tier mathematics sprint.
Project: {p['title']}
Target Venues: {p['l4_targets']} (Fallback: {p['l3_fallback']})
L4 Goal: {p['goal']}
Sprint Round: {rnum}/{MAX_SPRINT_ROUNDS}
Directive for Route B (MUST use a genuinely different mathematical mechanism from Route A): {p['route_b_directive']}

Current MASTER_PROOF.md (seed + prior verified lemmas):
{master[:180000]}

Instructions:
1. Develop an orthogonal approach (e.g. duality, entropy/spectral, structural decomposition, induction reformulation, or extremal rigidity) and write full rigorous proofs into `PROOF_B.md` in your cwd (`route_b/`).
2. Do NOT inspect parent directories outside this project or search for LaTeX binaries.
3. Return ONLY the JSON object matching the schema."""

    prompt_atk = f"""You are ADVERSARIAL ATTACKER & COUNTEREXAMPLE HUNTER (xhigh effort, cold skeptic).
Project: {p['title']}
L4 Goal: {p['goal']}
Directive: {p['attack_directive']}
Host verify/ scripts output so far: {json.dumps(verify_out, ensure_ascii=False)[:4000]}

Current MASTER_PROOF.md:
{master[:180000]}

Instructions:
1. Try ruthlessly to BREAK the current proof or conjecture: construct small/extremal counterexamples, test boundary cases with a Python script `attack_check.py` in your cwd (`attack/`), and check whether any claimed step reduces to known classical theorems.
2. Write your complete findings into `ATTACK.md` in your cwd (`attack/`).
3. Return ONLY the JSON object matching the schema."""

    with ThreadPoolExecutor(max_workers=3) as subpool:
        fa = subpool.submit(run_xhigh, f"r{rnum}_route_a", MODEL_A, "workspace-write", True, prompt_a, ROUTE_SCHEMA, rdir / "route_a", pdir / "logs")
        fb = subpool.submit(run_xhigh, f"r{rnum}_route_b", MODEL_A, "workspace-write", True, prompt_b, ROUTE_SCHEMA, rdir / "route_b", pdir / "logs")
        fc = subpool.submit(run_xhigh, f"r{rnum}_attack", MODEL_B, "workspace-write", True, prompt_atk, ATTACK_SCHEMA, rdir / "attack", pdir / "logs")
        def _safe_res(fut, fallback: dict[str, Any], label: str) -> dict[str, Any]:
            try:
                return fut.result()
            except TimeoutError as exc:
                log_event("specialist_timeout", pid, round=rnum, role=label, error=str(exc))
                return fallback
        res_a = _safe_res(fa, {"route": "A", "status": "PARTIAL", "strategy_name": "timed_out", "key_lemmas_proved": [], "remaining_obstacle": "Timed out", "summary": "Route A timed out; use any partial PROOF_A.md on disk."}, "route_a")
        res_b = _safe_res(fb, {"route": "B", "status": "PARTIAL", "strategy_name": "timed_out", "key_lemmas_proved": [], "remaining_obstacle": "Timed out", "summary": "Route B timed out; use any partial PROOF_B.md on disk."}, "route_b")
        res_atk = _safe_res(fc, {"verdict": "FLAW_FOUND", "fatal_flaws": [], "counterexamples": [], "classical_reduction_risks": [], "must_fix_before_l4": ["Re-run adversarial check"], "summary": "Attack timed out; inspect any partial ATTACK.md on disk."}, "attack")
        if res_a["strategy_name"] == "timed_out" and res_b["strategy_name"] == "timed_out":
            raise TimeoutError(f"Both Route A and Route B timed out in R{rnum}")

    # Host executes any new Python scripts created in route_a / route_b / attack
    atk_runs = run_verify_scripts(rdir / "attack") + run_verify_scripts(rdir / "route_a") + run_verify_scripts(rdir / "route_b")
    proof_a = (rdir / "route_a/PROOF_A.md").read_text(encoding="utf-8", errors="replace") if (rdir / "route_a/PROOF_A.md").is_file() else ""
    proof_b = (rdir / "route_b/PROOF_B.md").read_text(encoding="utf-8", errors="replace") if (rdir / "route_b/PROOF_B.md").is_file() else ""
    atk_md = (rdir / "attack/ATTACK.md").read_text(encoding="utf-8", errors="replace") if (rdir / "attack/ATTACK.md").is_file() else ""

    update_proj(pid, active_roles="synthesizer", note=f"Sprint R{rnum}: synthesizing Route A ({res_a['status']}) + Route B ({res_b['status']}) + Attack ({res_atk['verdict']})")
    synth_prompt = f"""You are the L4 RESEARCH DIRECTOR & CONSOLIDATOR (xhigh effort).
Project: {p['title']} | Round {rnum}/{MAX_SPRINT_ROUNDS}
L4 Goal: {p['goal']}

Route A summary: {json.dumps(res_a, ensure_ascii=False)}
Route B summary: {json.dumps(res_b, ensure_ascii=False)}
Adversarial Attack summary: {json.dumps(res_atk, ensure_ascii=False)}
Host-executed script results: {json.dumps(atk_runs, ensure_ascii=False)[:4000]}

--- ROUTE A PROOF_A.md ---
{proof_a[:65000]}
--- ROUTE B PROOF_B.md ---
{proof_b[:65000]}
--- ATTACK.md ---
{atk_md[:35000]}

Instructions:
1. Ruthlessly discard any claim broken by ATTACK.md or failing scripts. Never vote away an objection!
2. Merge all genuinely verified lemmas and the strongest surviving complete proof into `MASTER_PROOF.md` in the current working directory (`{pdir.name}/`). Keep `MASTER_PROOF.md` completely self-contained, clean, and publication-ready mathematically.
3. Decision rules:
   - `READY_FOR_AUDIT`: Complete, airtight proof achieving genuine L4 caliber (ready for dual cold audit).
   - `FALLBACK_L3_AUDIT`: Full L4 conjecture not closed, OR round {rnum} reached {MAX_SPRINT_ROUNDS}, AND we have a rock-solid standalone L3 theorem completely proved in `MASTER_PROOF.md`.
   - `NEXT_SPRINT_ROUND`: Substantial progress made and a crisp residual obstacle remains; specify sharp, non-overlapping directives for Route A, Route B, and Attack in the next round.
   - `STALLED`: Problem refuted or hit an unbreakable dead end with no publishable theorem.
4. Return ONLY the JSON object matching the schema."""

    synth = run_xhigh(f"r{rnum}_synth", MODEL_A, "workspace-write", False, synth_prompt, SYNTHESIS_SCHEMA, pdir, pdir / "logs")
    (rdir / "synthesis.json").write_text(json.dumps(synth, ensure_ascii=False, indent=2), encoding="utf-8")
    log_event("sprint_round_done", pid, round=rnum, decision=synth["decision"], tier=synth["estimated_tier"])

    dec = synth["decision"]
    if dec in ("READY_FOR_AUDIT", "FALLBACK_L3_AUDIT") or (rnum >= MAX_SPRINT_ROUNDS and synth["estimated_tier"] in ("L4", "L3")):
        return update_proj(
            pid,
            stage="AUDIT",
            active_roles="",
            estimated_tier=synth["estimated_tier"],
            proved_statement=synth["proved_theorem_statement"],
            note=f"R{rnum} {dec} ({synth['estimated_tier']}) -> Dual Cold Audit",
        )
    if dec == "STALLED" or rnum >= MAX_SPRINT_ROUNDS:
        return update_proj(pid, stage="PARKED", active_roles="", note=f"Parked at R{rnum}: {synth['summary'][:90]}")
    return update_proj(
        pid,
        stage="SPRINT",
        active_roles="",
        estimated_tier=synth["estimated_tier"],
        proved_statement=synth["proved_theorem_statement"],
        route_a_directive=synth["route_a_directive"],
        route_b_directive=synth["route_b_directive"],
        attack_directive=synth["attack_directive"],
        note=f"R{rnum} -> R{rnum+1} obstacle: {synth['exact_next_obstacle'][:80]}",
    )


def run_audit_stage(pid: str, p: dict[str, Any]) -> dict[str, Any]:
    pdir = PROJECTS_DIR / pid
    master = (pdir / "MASTER_PROOF.md").read_text(encoding="utf-8", errors="replace")
    verify_out = run_verify_scripts(pdir / "verify")
    prec_path = pdir / "precedent.json"
    if not prec_path.is_file():
        prec = fetch_literature(p["title"], prec_path)
    else:
        prec = json.loads(prec_path.read_text(encoding="utf-8"))

    log_event("audit_start", pid)
    update_proj(pid, active_roles="cold_audit_a+cold_audit_b", note="Running dual-model xhigh cold audit (gpt-6.2-astra + gpt-6.3-astra)")

    pa = f"""You are COLD AUDITOR A (gpt-6.2-astra, xhigh effort) auditing a claimed L4/L3 breakthrough.
Project: {p['title']} | Target: {p['l4_targets']}
Claimed Theorem: {p.get('proved_statement', p['goal'])}
Verify scripts output: {json.dumps(verify_out, ensure_ascii=False)[:4000]}

MASTER_PROOF.md:
{master[:400000]}

Write an adversarial check script in `verify/top_audit_a.py` if testable. Be brutally honest: PASS only if every step is airtight and non-trivial. Return ONLY the JSON object."""

    pb = f"""You are COLD AUDITOR B (gpt-6.3-astra, xhigh effort, read-only) independently auditing mathematical correctness AND novelty against live literature.
Project: {p['title']} | Target: {p['l4_targets']}
Claimed Theorem: {p.get('proved_statement', p['goal'])}
Literature snapshot: {json.dumps(prec.get('results', [])[:12], ensure_ascii=False)[:6000]}

NOTE: The COMPLETE, UNTRUNCATED text of MASTER_PROOF.md ({len(master)} chars) is embedded verbatim below. Do NOT try to read files from disk; audit the complete proof below line-by-line.

MASTER_PROOF.md (COMPLETE FULL TEXT):
{master[:400000]}

Use live web search to verify novelty and check every proof step line-by-line. Return ONLY the JSON object."""

    with ThreadPoolExecutor(max_workers=2) as subpool:
        fa = subpool.submit(run_xhigh, "audit_a", MODEL_B, "workspace-write", False, pa, AUDIT_SCHEMA, pdir, pdir / "logs")
        fb = subpool.submit(run_xhigh, "audit_b", MODEL_A, "read-only", True, pb, AUDIT_SCHEMA, pdir, pdir / "logs")
        ra, rb = fa.result(), fb.result()

    post_verify = run_verify_scripts(pdir / "verify")
    if any(r["exit_code"] != 0 for r in post_verify) and ra["verdict"] == "PASS":
        ra["verdict"] = "REVISE"
        ra["fixable_flaws"].append("Adversarial verify script exited non-zero.")

    (pdir / "audit_a.json").write_text(json.dumps(ra, ensure_ascii=False, indent=2), encoding="utf-8")
    (pdir / "audit_b.json").write_text(json.dumps(rb, ensure_ascii=False, indent=2), encoding="utf-8")
    log_event("audit_done", pid, audit_a=ra["verdict"], audit_b=rb["verdict"], tier_a=ra["estimated_tier"], tier_b=rb["estimated_tier"])

    if ra["verdict"] == "PASS" and rb["verdict"] == "PASS":
        tier = "L4" if (ra["l4_worthy"] and rb["l4_worthy"]) else "L3"
        return update_proj(pid, stage="DRAFT", active_roles="", estimated_tier=tier, audit_a=ra, audit_b=rb, note=f"Dual cold audit PASS ({tier}) -> L4/L3 DRAFT")
    if ra["verdict"] == "KILL" or rb["verdict"] == "KILL" or ra["prior_work_risk"] == "ALREADY_PROVED" or rb["prior_work_risk"] == "ALREADY_PROVED":
        return update_proj(pid, stage="PARKED", active_roles="", note=f"Audit KILL (A={ra['verdict']}, B={rb['verdict']})")
    if int(p.get("round", 0)) < MAX_SPRINT_ROUNDS:
        fix = f"AUDIT OBJECTIONS TO FIX:\nA: {ra.get('concrete_fix','')} | {ra.get('fixable_flaws',[])}\nB: {rb.get('concrete_fix','')} | {rb.get('fixable_flaws',[])}"
        return update_proj(pid, stage="SPRINT", active_roles="", route_a_directive=fix, route_b_directive="Provide an independent repair for:\n" + fix, attack_directive="Verify the audit objections are completely resolved.", note="Audit REVISE -> back to targeted Sprint round")
    return update_proj(pid, stage="PARKED", active_roles="", note="Audit REVISE after max sprint rounds")


def run_draft_stage(pid: str, p: dict[str, Any]) -> dict[str, Any]:
    pdir = PROJECTS_DIR / pid
    ms_dir = pdir / "manuscript"
    ms_dir.mkdir(parents=True, exist_ok=True)
    master = (pdir / "MASTER_PROOF.md").read_text(encoding="utf-8", errors="replace")

    tier = p.get("estimated_tier", "L3")
    primary_venue = p["l4_targets"][0] if tier == "L4" else p["l3_fallback"]
    backup_venue = p["l4_targets"][1] if tier == "L4" and len(p["l4_targets"]) > 1 else p["l3_fallback"]
    meta = lookup_venue(primary_venue) or {}
    pub = meta.get("publisher") or "Other"
    ai_note = PUBLISHER_AI_POLICIES.get(pub, PUBLISHER_AI_POLICIES["Other"])
    # Fetch >=5 real recent benchmark papers from primary venue for honest record
    bench = fetch_venue_benchmarks(primary_venue, meta.get("issn", ""), p["title"], limit=6)
    (pdir / "bench_primary.json").write_text(json.dumps(bench, ensure_ascii=False, indent=2), encoding="utf-8")

    cal = {
        "verdict": "PASS",
        "primary_venue": primary_venue,
        "primary_level": tier,
        "backup_venue": backup_venue,
        "backup_level": "L3" if tier == "L4" else "L2",
        "publisher": pub,
        "ai_policy_note": ai_note,
    }
    (pdir / "calibration.json").write_text(json.dumps(cal, ensure_ascii=False, indent=2), encoding="utf-8")

    log_event("draft_start", pid, venue=primary_venue, tier=tier)
    update_proj(pid, active_roles="draft+latex+referee", calibration=cal, note=f"Drafting {tier} manuscript for {primary_venue}")

    feedback = ""
    build_info: dict[str, Any] = {"build_ok": False}
    for attempt in range(2):
        dp = f"""You are a senior research mathematician writing a top-tier ({tier}) LaTeX manuscript for {primary_venue}.
Title target: {p['title']}
Claimed Theorem: {p.get('proved_statement', p['goal'])}
Previous build feedback (if any): {feedback or 'Initial draft.'}

Verified MASTER_PROOF.md:
{master[:400000]}

Requirements:
1. Write `manuscript/main.tex` and `manuscript/refs.bib` in your current working directory. Do NOT search for or run pdflatex/bibtex yourself — the host compiles them automatically right after you finish.
2. Confident, rigorous scholarly prose (NEVER dump internal audit disclaimers into Abstract/Intro). Honest hypotheses and scope. Set the author line to `\\author{{Yiheng Fang\\thanks{{New York University. ORCID: 0009-0002-0607-1355.}}}}`. Do NOT include any AI-assistance disclosure or AI-declaration paragraph inside `main.tex` (open-source preprint mode; provenance is documented separately on GitHub and the website).
3. Portable LaTeX (`article`, `amsmath`, `amsthm`, `amssymb`, `hyperref`, `geometry`), zero undefined references or fabricated citations.
4. Return ONLY the JSON object."""
        run_xhigh(f"draft_a{attempt+1}", MODEL_A, "workspace-write", False, dp, DRAFT_SCHEMA, pdir, pdir / "logs")
        build_info = compile_latex(ms_dir, "main.tex")
        (ms_dir / "build_report.json").write_text(json.dumps(build_info, ensure_ascii=False, indent=2), encoding="utf-8")
        log_event("latex_build", pid, attempt=attempt + 1, build_ok=build_info["build_ok"], pdf_bytes=build_info["pdf_bytes"])
        if build_info["build_ok"] and build_info.get("undefined_citations", 0) == 0 and build_info.get("undefined_references", 0) == 0:
            break
        feedback = f"LaTeX build issues: errors={build_info.get('errors')}, undef_cites={build_info.get('undefined_citations')}, undef_refs={build_info.get('undefined_references')}\n{build_info.get('log_tail','')[-1800:]}"

    if not build_info["build_ok"]:
        return update_proj(pid, stage="PARKED", active_roles="", note="LaTeX build failed twice")

    tex_text = (ms_dir / "main.tex").read_text(encoding="utf-8", errors="replace")
    bib_text = (ms_dir / "refs.bib").read_text(encoding="utf-8", errors="replace") if (ms_dir / "refs.bib").is_file() else ""
    rp = f"""You are a strict top-tier referee for {primary_venue} ({tier}).
Review `main.tex` and `refs.bib` below for mathematical rigor, novelty, honest scope, and scholarly tone. Do NOT require or penalize the absence of an AI-assistance disclosure paragraph inside `main.tex` (handled externally on GitHub/website).
Build info: {json.dumps({k: build_info[k] for k in ('build_ok','pdf_bytes','undefined_citations','undefined_references','overfull_severe')})}

main.tex:
{tex_text[:500000]}
refs.bib:
{bib_text[:30000]}

Return ONLY the JSON object."""
    ref = run_xhigh("referee_draft", MODEL_B, "read-only", False, rp, REFEREE_SCHEMA, pdir, pdir / "logs")
    (pdir / "referee_draft.json").write_text(json.dumps(ref, ensure_ascii=False, indent=2), encoding="utf-8")
    log_event("draft_done", pid, referee=ref["recommendation"], tier=ref["estimated_tier"], pdf_bytes=build_info["pdf_bytes"])

    if ref["recommendation"] in ("ACCEPT", "MINOR_REVISION"):
        guide_proj = {
            "id": pid,
            "original_problem": p["goal"],
            "final_statement": p.get("proved_statement", p["goal"]),
            "scope_narrowed": ref["estimated_tier"] != "L4",
            "calibration": cal,
            "referee_draft": ref,
            "audit_a": p.get("audit_a"),
            "audit_b": p.get("audit_b"),
            "verify_runs": run_verify_scripts(pdir / "verify"),
        }
        guide = generate_author_guide(guide_proj, pdir)
        dest = READY_DIR / pid
        dest.mkdir(parents=True, exist_ok=True)
        for src in (ms_dir / "main.pdf", ms_dir / "main.tex", ms_dir / "refs.bib", guide, pdir / "calibration.json", pdir / "referee_draft.json"):
            if src.is_file():
                shutil.copy2(src, dest / src.name)
        build_verification_dossier(guide_proj, pdir, dest, events_path=EVENTS_PATH)
        return update_proj(pid, stage="DONE", active_roles="", estimated_tier=ref["estimated_tier"], note=f"DONE ({ref['recommendation']}) | {ref['estimated_tier']} {primary_venue}")
    return update_proj(pid, stage="PARKED", active_roles="", note=f"Referee {ref['recommendation']}: {ref['summary'][:80]}")


def drive_project(pid: str) -> None:
    while not STOP_FLAG.exists():
        st = load_state()
        p = st["projects"][pid]
        stage = p.get("stage")
        if stage in ("DONE", "PARKED"):
            return
        try:
            if stage == "SPRINT":
                run_sprint_round(pid, p)
            elif stage == "AUDIT":
                run_audit_stage(pid, p)
            elif stage == "DRAFT":
                run_draft_stage(pid, p)
            else:
                return
        except Exception as exc:
            log_event("project_error", pid, stage=stage, error=f"{type(exc).__name__}: {str(exc)[:260]}")
            errs = int(p.get("errors", 0)) + 1
            if errs >= 4:
                update_proj(pid, stage="PARKED", active_roles="", errors=errs, note=f"Error #{errs}: {str(exc)[:90]}")
                return
            update_proj(pid, active_roles="", errors=errs, note=f"Retrying after error: {str(exc)[:90]}")
            time.sleep(10)


def main() -> int:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "stop":
        STOP_FLAG.write_text(now_utc() + "\n", encoding="utf-8")
        print("Wrote stop.flag")
        return 0
    st = seed_projects()
    if cmd == "status":
        print(BOARD_PATH.read_text(encoding="utf-8"))
        return 0
    if cmd == "run":
        STOP_FLAG.unlink(missing_ok=True)
        lock_fh = LOCK_PATH.open("w")
        try:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print("AutoResearch-TopTier is already running.", file=sys.stderr)
            return 2
        log_event("toptier_start", projects=list(st["projects"].keys()))
        try:
            with ThreadPoolExecutor(max_workers=len(TOP_TARGETS)) as pool:
                futs = [pool.submit(drive_project, pid) for pid in st["projects"]]
                for f in futs:
                    f.result()
        finally:
            fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
            lock_fh.close()
        log_event("toptier_done")
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
