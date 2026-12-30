# AutoResearch — Pipeline Architecture & Evidence Contract

AutoResearch replaces ad-hoc prompting with a deterministic evidence-gated state machine (`ar.py` + `autopilot.py`, streamlined high-concurrency `AutoResearch-Slim` up to 30× parallel, and 3-specialist `Top-Tier Sprint` for L4 breakthroughs). Every project advances one gate at a time, and each gate requires verifiable on-disk artifacts before unlocking the next stage.

---

## 1. Role Separation

| Layer | Responsibility | Execution Model |
|---|---|---|
| **Director / Orchestrator (`ar.py`, `autopilot.py`)** | Owns `registry.json`, WIP limits (`wip_limit = 10`, `max_jobs = 16`), gate evidence checks, breadth caps, and final go/no-go calls | Deterministic Python state machine + append-only `history.jsonl` |
| **Primary Worker (`gpt-6.2-sol`)** | Executes isolated, budgeted, schema-validated single-role tasks (`prove`, `verify`, `redteam`, `weigh`, `calibrate`, `referee`, `draft`, `referee_draft`) | Sandboxed Codex CLI via `run_sol.py` with session resume and token logging (`usage_log.jsonl`) |
| **Escalation / Second Red-Team (`gpt-6.2-astra`)** | Independent second-opinion adversarial red-team (`redteam2`) on High Track projects and rare proving bottlenecks | Distinct model family for zero shared-bias auditing |
| **Human Author (Yiheng Fang)** | Reviews the 20-minute `AUTHOR_REVIEW_GUIDE.md`, re-runs exact verification commands, checks journal policies, and authorizes every external submission or Zenodo deposit | Explicit human-in-the-loop gate at `READY_FOR_AUTHOR` |

---

## 2. Five-Gate Evidence Contract

| Gate | Stage | Standard Track Evidence | High Track (L3+) Additions |
|---|---|---|---|
| **G0** | `SCOUT` | `precedent_report.json` (Crossref + open-problem catalog check); published provenance required; AI-mined pools excluded | `speedtest_report.json`: 1-hour quick-solve test ensures non-trivial depth; central L3+ community problem required |
| **G1** | `GATE1_MVP` | Plain-Markdown `PROOF_NOTE.md` (no LaTeX allowed); `prove_report.json` = `PROVED`; kill rule after 2 consecutive failed bridges without a new idea | Iterative `prove` + `weigh` loop (up to 8 rounds) with persistent `RESEARCH_LOG.md`, optional parallel routes (`--route A/B/C`), and `weight_check.json` = `L3_READY` (or explicit bank at lower tier) |
| **G2** | `GATE2_VERIFY` | **Track A (`verify`)**: fresh exact-rational / interval / exhaustive re-implementation forbidden to read author scripts (`verify.json` = `PASS`). **Track B (`redteam`)**: cold isolated review (`redteam.json` = `PASS`, 0 FATAL/MAJOR) | **Track B2 (`redteam2`)**: second independent cold red-team on `gpt-6.2-astra` (`redteam_b.json` = `PASS`, 0 FATAL/MAJOR), forbidden to read `redteam.json` |
| **G3** | `GATE3_CALIBRATE` | Crossref benchmarks (`venue_benchmark.py`) fetching >=5 recent 2024–2026 published papers per candidate journal across >=2 publishers; `calibration.json` anchors venue to frozen L0–L5 ladder; <=2 in-flight cap per primary journal; journal AI policy recorded | **Mock Referee (`referee`)**: full referee report for the primary L3+ journal (`referee_report.json`); `REJECT` blocks Gate 3; all `major_concerns` & `required_changes` are forwarded to Gate 4 |
| **G4** | `GATE4_DRAFT` | Target-journal LaTeX compiled locally via TinyTeX (`ok = true`, `overfull_count = 0`, 0 undefined refs/citations); prose lint clean (no internal jargon, no self-sabotaging audit disclaimers); `AUTHOR_REVIEW_GUIDE.md`; clean `upload.zip` | **Closed-Loop Post-Draft Referee (`referee_draft`)**: whenever Gate 3 had `MAJOR_REVISION` or any `major_concerns`, Gate 4 inspects finished `main.tex` + `refs.bib` and refuses to advance until `referee_post_draft.json` clears `major_concerns == 0` |

---

## 3. Why Prompt Caching Drives the Unit Economics

Every worker invocation (`run_sol.py`) runs in a structured multi-turn Codex session over a stable system prompt + project directory context. Across **1,998 logged runs**:

- **Total input tokens**: `6,272,494,854`
- **Cached input tokens**: `6,005,301,376` (**95.7% cache hit rate**)
- **Uncached input tokens**: `267,193,478` (**4.3%**)
- **Total output tokens**: `38,798,331` (of which `15,752,318` are reasoning tokens)
- **Execution reliability**: `1,984 / 1,998` (**99.3%**) with reboot-resilient session checkpointing (`codex exec resume`)

Because iterative proof refinement, independent verification, and LaTeX compilation reuse long shared prefixes across turns, effective input spend drops by **~5×–6×** relative to uncached pricing—enabling full L3 manuscripts (with dual-model red-teaming and pre/post-draft mock refereeing) to complete at a median of **135.4 worker-minutes** and **~$14.90** API-equivalent cost.

---

## 4. Breadth & Anti-Inflation Discipline

1. **Frozen Journal Ladder**: `L0–L5` tiers are frozen prior to calibration so no journal is ever re-tiered to flatter a result.
2. **Zero Conference Routing**: Journals only across all fields.
3. **Per-Journal Cap**: At most 2 in-flight manuscripts per primary journal; all 11 submitted papers went to **11 distinct journals**.
4. **Honest Separation of Internal Audit and External Writing**: Internal files (`redteam.json`, `calibration.json`, `referee_report.json`) remain ruthlessly skeptical and are strictly excluded from submission bundles and Zenodo exports.
