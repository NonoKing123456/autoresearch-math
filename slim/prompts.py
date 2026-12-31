"""Concise role prompts and strict JSON schemas for the 6 AutoResearch-Slim roles."""
from __future__ import annotations

import json
from typing import Any


def _obj(props: dict[str, Any]) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": props,
        "required": list(props.keys()),
        "additionalProperties": False,
    }


STR = {"type": "string"}
BOOL = {"type": "boolean"}
INT = {"type": "integer"}
STR_LIST = {"type": "array", "items": STR}

SCOUT_SCHEMA = _obj({
    "slug": STR,
    "title": STR,
    "field": STR,
    "target_level": {"type": "string", "enum": ["L2", "L3", "L4"]},
    "problem_statement": STR,
    "literature_query": STR,
    "known_prior_state": STR,
    "concrete_attack_idea": STR,
    "fallback_theorem_idea": STR,
    "is_novel": BOOL,
    "reject_reason": STR,
})

PROVE_SCHEMA = _obj({
    "status": {"type": "string", "enum": ["PROVED", "NARROWED_PROVED", "PARTIAL", "FAILED"]},
    "final_statement": STR,
    "open_gap": STR,
    "proof_summary": STR,
    "proof_note_updated": BOOL,
    "verify_scripts_written": STR_LIST,
    "next_step_if_partial": STR,
})

AUDIT_SCHEMA = _obj({
    "verdict": {"type": "string", "enum": ["PASS", "REVISE", "KILL"]},
    "summary": STR,
    "fatal_flaws": STR_LIST,
    "fixable_flaws": STR_LIST,
    "prior_work_risk": {"type": "string", "enum": ["NONE", "LOW", "MEDIUM", "HIGH", "ALREADY_PROVED"]},
    "prior_work_citations": STR_LIST,
    "concrete_fix_instruction": STR,
})

CALIBRATE_SCHEMA = _obj({
    "verdict": {"type": "string", "enum": ["PASS", "REJECT"]},
    "scope_narrowed": BOOL,
    "scope_honest": BOOL,
    "scope_diff_summary": STR,
    "primary_venue": STR,
    "primary_level": {"type": "string", "enum": ["L1", "L2", "L3", "L4"]},
    "backup_venue": STR,
    "backup_level": {"type": "string", "enum": ["L1", "L2", "L3", "L4"]},
    "benchmark_comparison": STR,
    "desk_reject_risk": {"type": "string", "enum": ["LOW", "MEDIUM", "HIGH"]},
    "non_trivial_steps": STR_LIST,
    "reject_reason": STR,
})

DRAFT_SCHEMA = _obj({
    "status": {"type": "string", "enum": ["WRITTEN", "FAILED"]},
    "paper_title": STR,
    "tex_path": STR,
    "bib_path": STR,
    "summary": STR,
})

REFEREE_SCHEMA = _obj({
    "recommendation": {"type": "string", "enum": ["ACCEPT", "MINOR_REVISION", "MAJOR_REVISION", "REJECT"]},
    "summary": STR,
    "blocking_issues": STR_LIST,
    "minor_comments": STR_LIST,
    "key_steps_to_check": STR_LIST,
})


def build_scout_prompt(bucket_name: str, bucket_desc: str, existing_slugs: list[str], saturated_venues: list[str]) -> str:
    return f"""You are a mathematical research scout proposing ONE sharp, publishable open problem.
Field bucket: {bucket_name} ({bucket_desc}).

Rules:
- Target an honest L2–L3 research problem (or an L3–L4 problem with a concrete L2–L3 standalone fallback theorem). Avoid impossible 100-year celebrity conjectures with <2% traction.
- Journals only (never conference-only topics). Avoid over-crowded venues: {saturated_venues}.
- Do NOT duplicate any of these existing slugs/topics: {existing_slugs[-80:]}.
- Use live web search to verify the problem is genuinely open and not already proved in recent literature.
- Provide a short ASCII kebab-case slug (<=48 chars), precise mathematical statement, concrete proof strategy, fallback theorem idea, and a clean 4-8 word literature_query.
- Return ONLY the JSON object matching the schema.
"""


def build_prove_prompt(project: dict[str, Any], round_num: int, max_rounds: int, prior_proof: str, feedback: str) -> str:
    return f"""You are a rigorous mathematical researcher working in the project workspace.
Project ID: {project['id']}
Round: {round_num} of {max_rounds}

Original Problem:
{project.get('original_problem', '')}

Prior Literature Summary:
{project.get('known_prior_state', '')}

Current PROOF_NOTE.md (may be empty on Round 1):
{prior_proof[:180000]}

Specific Feedback / Audit Objections to Resolve (if any):
{feedback or 'None yet. Perform initial exploration, write small Python tests in verify/ if helpful, and build a complete rigorous proof in PROOF_NOTE.md.'}

Strict Instructions:
1. Write or update `PROOF_NOTE.md` in the current working directory with the COMPLETE, self-contained mathematical statement, definitions, lemmas, and full proof (no hand-waving, no "similarly" skipping hard cases).
2. If numerical/combinatorial/algebraic sanity checks help, write self-contained Python scripts into `verify/` (e.g. `verify/check_main.py`) and run them to verify edge cases and hunt for counterexamples.
3. Honest scope rule:
   - Return `PROVED` ONLY if the original problem is completely and rigorously proved in `PROOF_NOTE.md`.
   - If the full original conjecture remains open by Round 2–3, OR if a strong standalone theorem is completely proved inside `PROOF_NOTE.md`, you may return `NARROWED_PROVED`: state the exact proved theorem in `final_statement` and honestly record the remaining open part in `open_gap`. Never pretend a narrowed theorem solves the original conjecture.
   - Return `PARTIAL` if real progress was made and another round can close the gap.
   - Return `FAILED` if the problem is false/counterexampled or hits a dead end with no publishable theorem.
4. Return ONLY the JSON object matching the schema.
"""


def build_audit_a_prompt(project: dict[str, Any], proof_note: str, verify_results: list[dict[str, Any]]) -> str:
    return f"""You are COLD AUDITOR A (independent verification + adversarial red-team). You did NOT write this proof.
Be brutally skeptical. Your job is to break the proof or confirm every step holds.

Project ID: {project['id']}
Original Problem:
{project.get('original_problem', '')}
Claimed Final Theorem:
{project.get('final_statement') or project.get('original_problem', '')}

Host-Executed Verification Scripts in verify/:
{json.dumps(verify_results, ensure_ascii=False, indent=2)[:6000]}

Claimed Proof (`PROOF_NOTE.md`):
{proof_note[:250000]}

Instructions:
1. Write a NEW independent adversarial Python script in `verify/audit_a_check.py` (testing small cases, boundary cases, random instances, or key inequalities) if the math is computationally testable.
2. Check every quantifier, edge case, limit exchange, constant, and external citation.
3. Verdict rules:
   - `PASS`: Every step is mathematically sound, boundary cases hold, and any verification scripts agree.
   - `REVISE`: A specific, localized gap or fixable error exists; give an exact `concrete_fix_instruction`.
   - `KILL`: Fundamental counterexample, circular logic, fatal unfixable gap, or trivial/already-known result.
4. Return ONLY the JSON object matching the schema.
"""


def build_audit_b_prompt(project: dict[str, Any], proof_note: str, precedent: dict[str, Any]) -> str:
    return f"""You are COLD AUDITOR B (independent mathematical referee & novelty auditor, read-only).
You see ONLY the proof and literature search—never Auditor A's report.

Project ID: {project['id']}
Original Problem:
{project.get('original_problem', '')}
Claimed Final Theorem:
{project.get('final_statement') or project.get('original_problem', '')}

Automated Literature Search (`precedent.json`):
{json.dumps(precedent.get('results', [])[:15], ensure_ascii=False, indent=2)[:8000]}

Claimed Proof (`PROOF_NOTE.md`):
{proof_note[:250000]}

Instructions:
1. Independently audit mathematical correctness line-by-line (hidden hypotheses, division by zero, measurability/compactness, induction base cases, asymptotic uniformity).
2. Use live web search if needed to check whether the claimed `final_statement` is ALREADY PROVED or a routine corollary of classical/recent literature.
3. Verdict rules:
   - `PASS`: Rigorous proof AND genuinely non-trivial novel contribution.
   - `REVISE`: Specific fixable mathematical gap or missing citation/clarification.
   - `KILL`: Fatal mathematical error, counterexample, or already proved in the literature (`ALREADY_PROVED`).
4. Return ONLY the JSON object matching the schema.
"""


def build_calibrate_prompt(
    project: dict[str, Any],
    proof_note: str,
    fresh_lit: dict[str, Any],
    benchmarks: list[dict[str, Any]],
    venue_ladder_summary: str,
    saturated_venues: list[str],
) -> str:
    return f"""You are a brutally honest mathematical journal editor performing Scope Integrity + Venue Calibration.

Project ID: {project['id']}
Original Problem:
{project.get('original_problem', '')}
Final Proved Theorem:
{project.get('final_statement') or project.get('original_problem', '')}
Recorded Open Gap:
{project.get('open_gap', 'None')}

Fresh Prior-Work Search on Final Theorem:
{json.dumps(fresh_lit.get('results', [])[:12], ensure_ascii=False, indent=2)[:6000]}

Real Recent Papers Fetched from Candidate Journals (MUST compare against >=5 real papers):
{json.dumps(benchmarks, ensure_ascii=False, indent=2)[:9000]}

Frozen Venue Ladder (NEVER re-tier a journal; journals only, never conferences; pick primary & backup from >=2 different publishers; avoid saturated venues {saturated_venues}):
{venue_ladder_summary[:6000]}

Proof Summary / `PROOF_NOTE.md`:
{proof_note[:250000]}

Instructions:
1. Check Scope Integrity: Compare Original Problem vs Final Proved Theorem. If narrowed, verify that the paper honestly states what was proved and does not overclaim.
2. Check Novelty: Verify fresh literature does not already contain the final theorem. If already known or trivial, return `verdict = "REJECT"`.
3. Calibrate objectively against the REAL benchmark papers above: pick a realistic `primary_venue` + `primary_level` (L1–L4) and a `backup_venue` + `backup_level` from a different publisher. An honest L1 or L2 paper is a valid `PASS`!
4. List 3–5 concrete `non_trivial_steps` the human author should verify in 20 minutes.
5. Return ONLY the JSON object matching the schema.
"""


def build_draft_prompt(
    project: dict[str, Any],
    proof_note: str,
    calibration: dict[str, Any],
    ai_policy_note: str,
    build_feedback: str = "",
) -> str:
    return f"""You are a senior research mathematician writing a publication-ready LaTeX manuscript.

Project ID: {project['id']}
Target Primary Journal: {calibration.get('primary_venue', 'Specialist Mathematics Journal')} ({calibration.get('primary_level', 'L2')})
Final Theorem: {project.get('final_statement') or project.get('original_problem', '')}
Remaining Open Gap (mention honestly in Discussion/Open Problems if applicable): {project.get('open_gap', 'None')}

Previous LaTeX Build / Referee Feedback to Fix (if any):
{build_feedback or 'Initial draft.'}

Verified Source Proof (`PROOF_NOTE.md`):
{proof_note[:250000]}

Strict Writing & Build Requirements:
1. Write `manuscript/main.tex` and `manuscript/refs.bib` inside the current working directory. Do NOT search the machine for LaTeX binaries or try to run `pdflatex`/`bibtex` yourself — the host compiles them automatically in Linux/WSL right after you return. Do NOT inspect parent directories outside this project folder.
2. Scholarly tone: Write like a confident, rigorous mathematics paper in {calibration.get('primary_venue', 'the target journal')}. NEVER dump internal self-audit disclaimers ("this is not a methodological contribution", "audit found...", etc.) into the Abstract or Introduction. Be completely accurate and honest about hypotheses and scope.
3. Never fabricate citations, DOIs, arXiv IDs, theorems, or grant numbers. Set the author line to:
   `\\author{{Yiheng Fang\\thanks{{New York University. ORCID: 0009-0002-0607-1355.}}}}`
4. Do NOT include any AI-assistance disclosure or AI-declaration paragraph inside `main.tex` (open-source preprint mode; AI provenance is published separately on GitHub and the companion website, and journal-specific statements are added manually upon submission).
5. Standard portable LaTeX (`\\documentclass[11pt]{{article}}`, `amsmath`, `amsthm`, `amssymb`, `hyperref`, `geometry`), clean theorem/lemma/proof environments, zero undefined references, zero syntax errors, avoid wide overfull equations (use `align`, `multline`, or `split`).
6. Return ONLY the JSON object matching the schema.
"""


def build_referee_draft_prompt(project: dict[str, Any], tex_content: str, bib_content: str, build_info: dict[str, Any]) -> str:
    return f"""You are an independent journal referee reviewing a compiled LaTeX manuscript BEFORE human author sign-off.

Project ID: {project['id']}
Target Venue: {(project.get('calibration') or {}).get('primary_venue', 'TBD')} ({(project.get('calibration') or {}).get('primary_level', 'L?')})
Original Problem: {project.get('original_problem', '')}
Final Proved Theorem: {project.get('final_statement') or project.get('original_problem', '')}
Host LaTeX Build Result: build_ok={build_info.get('build_ok')}, pdf_bytes={build_info.get('pdf_bytes')}, undef_cites={build_info.get('undefined_citations')}, undef_refs={build_info.get('undefined_references')}, severe_overfull={build_info.get('overfull_severe')}

Manuscript `main.tex`:
{tex_content[:250000]}

Bibliography `refs.bib`:
{bib_content[:30000]}

Instructions:
1. Check mathematical rigor of every theorem and proof in `main.tex`, scope honesty (no overclaiming beyond what is proved), citation sanity (no fabricated citations), and scholarly tone (no internal audit jargon leaked into Abstract/Intro). Do NOT require or penalize the absence of an AI-assistance disclosure paragraph inside `main.tex` (handled externally on GitHub/website).
2. Return `ACCEPT` or `MINOR_REVISION` if the manuscript is sound and ready for human author review. Return `MAJOR_REVISION` or `REJECT` ONLY if there is a genuine mathematical error, missing proof step, fabricated citation, or broken scope claim, and list concrete `blocking_issues`.
3. Provide 3–5 specific `key_steps_to_check` (referencing exact Lemma/Theorem numbers in `main.tex`) for the human author's 20-minute review.
4. Return ONLY the JSON object matching the schema.
"""
