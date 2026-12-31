"""Wave-2 Dedicated L4 Sprint Pipeline (runs alongside Wave-1 without interrupting wielandt DRAFT)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import fcntl
import json
import os
import shutil
import sys
from pathlib import Path

import sprint

SLIM_RUNS = Path(os.environ.get("AUTORESEARCH_SLIM_RUNS", str(Path(__file__).resolve().parent.parent / "runs")))

WAVE2_TARGETS = [
    {
        "id": "matthews-sumner-claw-free-hamiltonicity",
        "title": "Matthews-Sumner Conjecture on Hamiltonicity of 4-Connected Claw-Free Graphs",
        "field": "combinatorics",
        "l4_targets": ["Advances in Mathematics", "Journal of the European Mathematical Society"],
        "l3_fallback": "Journal of Combinatorial Theory, Series B",
        "goal": (
            "Establish an L4-caliber resolution (or definitive structural breakthrough) for the Matthews-Sumner "
            "conjecture on 4-connected claw-free graphs, closing the residual objections raised by cold audit B "
            "against our 88 KB proof note."
        ),
    },
    {
        "id": "peres-stationary-planar-poisson-matching",
        "title": "Stationary planar Poisson matching: Surviving displacement laws, escape under local optimality and the cost of near-full coverage",
        "field": "probability",
        "l4_targets": ["Probability Theory and Related Fields", "Annals of Probability"],
        "l3_fallback": "Annals of Applied Probability",
        "goal": (
            "Establish an L4-caliber theorem on stationary matching of planar Poisson processes (Peres problem), "
            "closing the residual objections raised by cold audit B against our 72 KB proof note."
        ),
    },
    {
        "id": "schatten-hlawka-sharp-defects",
        "title": "Sharp Schatten-Norm Hlawka Inequalities and Extremal Defect Characterization",
        "field": "analysis",
        "l4_targets": ["Geometric and Functional Analysis", "Advances in Mathematics"],
        "l3_fallback": "Journal of Functional Analysis",
        "goal": (
            "Prove an L4-caliber definitive theorem on sharp Schatten-norm Hlawka defects and extremal rigidity, "
            "closing the residual objections raised by cold audit B against our 89 KB proof note."
        ),
    },
]

# Rebind state/board/events/lock so Wave-2 runs 100% isolated from Wave-1
sprint.STATE_PATH = sprint.ROOT / "state_w2.json"
sprint.BOARD_PATH = sprint.ROOT / "BOARD_W2.md"
sprint.EVENTS_PATH = sprint.ROOT / "events_w2.jsonl"
sprint.LOCK_PATH = sprint.ROOT / "sprint_w2.lock"
sprint.STOP_FLAG = sprint.ROOT / "stop_w2.flag"
sprint.TOP_TARGETS = WAVE2_TARGETS


def seed_wave2() -> dict:
    st = sprint.load_state()
    for spec in WAVE2_TARGETS:
        pid = spec["id"]
        pdir = sprint.PROJECTS_DIR / pid
        pdir.mkdir(parents=True, exist_ok=True)
        sdir = SLIM_RUNS / pid
        if not (pdir / "MASTER_PROOF.md").is_file():
            chunks = [f"# {spec['title']}\n\n## L4 Target Goal\n{spec['goal']}\n"]
            for fn in ("G0_DIRECTOR_NOTE.md", "PROOF_NOTE.md"):
                f = sdir / fn
                if f.is_file():
                    chunks.append(f"\n\n---\n## Seed from `{fn}`\n\n" + f.read_text(encoding="utf-8", errors="replace"))
            if (sdir / "verify").is_dir():
                shutil.copytree(sdir / "verify", pdir / "verify", dirs_exist_ok=True)
            if (sdir / "precedent.json").is_file():
                shutil.copy2(sdir / "precedent.json", pdir / "precedent.json")
            (pdir / "MASTER_PROOF.md").write_text("\n".join(chunks), encoding="utf-8")
        # Pull exact cold audit B objections as Round-1 sprint directive!
        ab = {}
        if (sdir / "audit_b.json").is_file():
            try:
                ab = json.loads((sdir / "audit_b.json").read_text(encoding="utf-8", errors="replace"))
            except Exception:
                pass
        obj_txt = (
            f"Prior Audit A already PASSED. Fix these exact Audit B objections completely:\n"
            f"Concrete fix: {ab.get('concrete_fix_instruction', '')}\n"
            f"Flaws: {ab.get('fixable_flaws', [])} | Fatal: {ab.get('fatal_flaws', [])}\n"
            f"Summary: {ab.get('summary', '')}"
        )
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
                "route_a_directive": obj_txt,
                "route_b_directive": "Develop an independent orthogonal proof/repair resolving:\n" + obj_txt,
                "attack_directive": "Verify whether Audit B's objections are truly closed and hunt for any new counterexamples.",
                "active_roles": "",
                "note": "Wave-2 seeded from Slim (A=PASS, B=REVISE) -> R1 L4 Sprint",
                "updated_at": sprint.now_utc(),
            }
    sprint.save_state(st)
    sprint.render_board(st)
    return st


def main() -> int:
    st = seed_wave2()
    if len(sys.argv) > 1 and sys.argv[1] == "status":
        print(sprint.BOARD_PATH.read_text(encoding="utf-8"))
        return 0
    sprint.STOP_FLAG.unlink(missing_ok=True)
    lock_fh = sprint.LOCK_PATH.open("w")
    try:
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        print("Wave-2 TopTier already running.", file=sys.stderr)
        return 2
    sprint.log_event("toptier_w2_start", projects=list(st["projects"].keys()))
    try:
        with ThreadPoolExecutor(max_workers=len(WAVE2_TARGETS)) as pool:
            futs = [pool.submit(sprint.drive_project, pid) for pid in st["projects"]]
            for f in futs:
                f.result()
    finally:
        fcntl.flock(lock_fh.fileno(), fcntl.LOCK_UN)
        lock_fh.close()
    sprint.log_event("toptier_w2_done")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
