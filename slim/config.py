"""AutoResearch-Slim configuration, model routing, and static journal metadata."""
from __future__ import annotations

import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = (ROOT / "data") if (ROOT / "data").is_dir() else (ROOT / "autoresearch")
RUNS_DIR = ROOT / "runs"
READY_DIR = ROOT / "ready_to_submit"
REGISTRY_PATH = ROOT / "registry.json"
BOARD_PATH = ROOT / "BOARD.md"
EVENTS_PATH = ROOT / "events.jsonl"
STOP_FLAG = ROOT / "stop.flag"
LOCK_PATH = ROOT / "engine.lock"

# Concurrency & backpressure limits (scaled to 30 for backlog clearance; strict reverse priority)
MAX_WORKERS = 30
WIP_LIMIT = 30
SCOUT_TRIGGER_WIP = 24   # Only scout when active WIP < 24 AND downstream queue is empty
MAX_SCOUT_CONCURRENT = 3
MAX_PROVE_ROUNDS = 3
MAX_AUDIT_REVISES = 3
MAX_PER_VENUE = 2        # Breadth invariant: <= 2 active projects per primary journal

# Codex CLI executable (override via SLIM_CODEX_EXE for custom CLI paths or WSL->Windows .exe)
CODEX_EXE = os.environ.get("SLIM_CODEX_EXE", "codex")
# Clean isolated CODEX_HOME (zero MCP/node_repl/cua_repl/plugins/3.8GB sqlite lock contention)
CLEAN_CODEX_HOME = ROOT / ".codex_home"

# Model routing: distinct models for dual cold audit (AUDIT_A vs AUDIT_B)
MODEL_MAIN = os.environ.get("SLIM_MODEL_MAIN", "gpt-6.3-astra")
MODEL_AUDIT_A = os.environ.get("SLIM_MODEL_AUDIT_A", "gpt-6.2-astra")
MODEL_AUDIT_B = os.environ.get("SLIM_MODEL_AUDIT_B", "gpt-6.3-astra")
MODEL_REFEREE = os.environ.get("SLIM_MODEL_REFEREE", "gpt-6.2-astra")

ROLE_CONFIG = {
    "scout":         {"model": MODEL_MAIN,    "effort": "high",   "sandbox": "read-only",          "search": True,  "timeout": 900},
    "prove":         {"model": MODEL_MAIN,    "effort": "high",   "sandbox": "danger-full-access", "search": True,  "timeout": 1500},
    "audit_a":       {"model": MODEL_AUDIT_A, "effort": "high",   "sandbox": "danger-full-access", "search": False, "timeout": 1200},
    "audit_b":       {"model": MODEL_AUDIT_B, "effort": "high",   "sandbox": "read-only",          "search": True,  "timeout": 1200},
    "calibrate":     {"model": MODEL_MAIN,    "effort": "high",   "sandbox": "read-only",          "search": True,  "timeout": 1200},
    "draft":         {"model": MODEL_MAIN,    "effort": "high",   "sandbox": "danger-full-access", "search": False, "timeout": 1500},
    "referee_draft": {"model": MODEL_REFEREE, "effort": "high",   "sandbox": "read-only",          "search": False, "timeout": 900},
}

# Field buckets for balanced scouting (<=40% combinatorics)
SCOUT_BUCKETS = [
    ("probability",   "Probability theory, stochastic processes, random graphs, percolation, Markov chains"),
    ("analysis",      "Harmonic analysis, PDE, functional analysis, spectral theory, convex/geometric analysis"),
    ("linear_algebra","Matrix analysis, spectral inequalities, linear algebra, operator theory"),
    ("optimization",  "Discrete/continuous optimization, algorithmic game theory, fair division, theoretical CS"),
    ("combinatorics", "Extremal/probabilistic combinatorics, graph theory, discrete geometry"),
    ("geometry_num",  "Metric geometry, number theory, additive combinatorics, algebraic structures"),
]

# Static publisher AI-disclosure policies (replaces blocking policy_review daemon)
PUBLISHER_AI_POLICIES = {
    "Elsevier":  "Permits AI-assisted writing/proof-checking with explicit disclosure in a dedicated 'Declaration of Generative AI' section; authors remain fully responsible for correctness.",
    "Springer":  "Permits AI tools for drafting/editing/verification if transparently disclosed in Acknowledgments or Methods; AI cannot be listed as an author.",
    "Wiley":     "Permits AI assistance with transparent disclosure of tool, scope, and human verification in Acknowledgments/Methods; AI cannot be an author.",
    "Cambridge": "Permits AI assistance with transparent disclosure of how AI was used and human verification responsibility; AI cannot be an author.",
    "SIAM":      "Permits AI tools for editing/computation/assistance with explicit disclosure; authors bear full responsibility for mathematical accuracy.",
    "AMS":       "Permits AI tools with transparent disclosure of usage and full author responsibility for proofs and citations.",
    "IMS":       "Permits AI assistance with clear disclosure in Acknowledgments; authors verify all theorems and proofs.",
    "EMS":       "Permits AI assistance with transparent disclosure; authors are solely responsible for correctness.",
    "LMS":       "Permits AI assistance with explicit disclosure; authors verify all proofs and claims.",
    "DiamondOA": "Permits AI assistance with transparent disclosure in Acknowledgments/Methods (e.g. Electronic Journal of Combinatorics, EJP, ECP, Discrete Analysis).",
    "Other":     "Include a clear, honest AI-assistance disclosure statement in Acknowledgments and verify the target journal's current author guidelines prior to manual submission.",
}

# Strict reverse-priority stage ordering (downstream ALWAYS preempts upstream)
STAGE_PRIORITY = {
    "DRAFT":     50,
    "CALIBRATE": 40,
    "AUDIT":     30,
    "PROVE":     20,
    "SCOUT":     10,
}

ACTIVE_STAGES = frozenset(STAGE_PRIORITY.keys())
TERMINAL_STAGES = frozenset({"DONE", "PARKED", "KILLED"})


def load_venue_tiers() -> list[dict]:
    path = DATA_DIR / "venue_tiers.json"
    if not path.exists():
        return []
    raw = json.loads(path.read_text(encoding="utf-8"))
    venues = raw if isinstance(raw, list) else raw.get("venues", [])
    out = []
    for v in venues:
        if not isinstance(v, dict):
            continue
        item = dict(v)
        oa = item.get("openalex") or {}
        if not item.get("publisher"):
            item["publisher"] = oa.get("publisher") or "Other"
        out.append(item)
    return out


def _norm_venue(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


def lookup_venue(name: str) -> dict | None:
    if not name:
        return None
    target = _norm_venue(name)
    venues = load_venue_tiers()
    for v in venues:
        names = [v.get("name", ""), v.get("short", ""), v.get("abbr", "")] + list(v.get("aliases", []))
        if any(n and _norm_venue(n) == target for n in names):
            return v
    for v in venues:
        names = [v.get("name", ""), v.get("short", ""), v.get("abbr", "")] + list(v.get("aliases", []))
        if any(n and (target in _norm_venue(n) or _norm_venue(n) in target) for n in names):
            return v
    return None
