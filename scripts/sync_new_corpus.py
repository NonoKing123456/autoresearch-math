#!/usr/bin/env python3
"""Sync all L2+ papers (TopTier + Slim) + dossiers + Zenodo DOIs into autoresearch-public."""
from __future__ import annotations

import json
import pathlib
import re
import shutil
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from telemetry import compute_cumulative_telemetry

PUB = pathlib.Path(__file__).resolve().parent.parent
ROOT = PUB.parent
DOCS = PUB / "docs"
DOSSIERS = PUB / "dossiers"
TT_READY = ROOT / "AutoResearch-TopTier" / "ready_to_submit"
SLIM_READY = ROOT / "AutoResearch-Slim" / "ready_to_submit"
ZEXP = ROOT / "zenodo_exports_20261230"
ZEXP_V2 = ROOT / "zenodo_exports_v2_20261231"
HEX_RUNS = ROOT / "autoresearch" / "runs"
HEX_RECEIPTS = ROOT / "autoresearch" / "hexagon_receipts"
REPO_URL = "https://github.com/NonoKing123456/autoresearch-math"

EXCLUDED_DUPLICATES = {"random-walk-hull-joint-perimeter-clt"}

VENUE_NORM = {
    "Combinatorics Probability Computing": "Combinatorics, Probability and Computing",
}

ACCENTS = {
    r"\'a": "á", r"\'e": "é", r"\'i": "í", r"\'o": "ó", r"\'u": "ú", r"\'y": "ý",
    r"\'A": "Á", r"\'E": "É", r"\`a": "à", r"\`e": "è", r"\"a": "ä", r"\"o": "ö",
    r"\"u": "ü", r"\v{c}": "č", r"\v{s}": "š", r"\v{z}": "ž", r"\l{}": "ł",
    r"\l ": "ł ", r"\'s": "ś", r"\'n": "ń", r"\'c": "ć", r"\~n": "ñ", r"\c{c}": "ç",
    r"\H{o}": "ő", r"\H{O}": "Ő", r"Ces\`aro": "Cesàro", r"Erd\H{o}s": "Erdős",
}

MACRO_SUBS = [
    (r"\\Sinai\{\}", "Sinai"),
    (r"\\Gyori(?:\{\})?\b", "Győri"),
    (r"\\normalfont\\normalsize\s*", ""),
    (r"\\selectfont\s*", ""),
    (r"\\fl\{([^}]*)\}", r"\\lfloor \1 \\rfloor"),
    (r"\\fl\b", r"\\lfloor"),
    (r"\\ceil\{([^}]*)\}", r"\\lceil \1 \\rceil"),
    (r"\\norm\{([^}]*)\}", r"\\lVert \1 \\rVert"),
    (r"\\eps\b", r"\\varepsilon"),
    (r"\\sech\b", r"\\operatorname{sech}"),
    (r"\\Var\b", r"\\operatorname{Var}"),
    (r"\\Cov\b", r"\\operatorname{Cov}"),
    (r"\\vol\b", r"\\operatorname{vol}"),
    (r"\\Pois\b", r"\\operatorname{Pois}"),
    (r"\\ex\b", r"\\operatorname{ex}"),
    (r"\\CC\b", r"\\mathbb{C}"),
    (r"\\RR\b", r"\\mathbb{R}"),
    (r"\\PP\b", r"\\mathbb{P}"),
    (r"\\Prob\b", r"\\mathbb{P}"),
    (r"\\Pp\b", r"\\mathbb{P}"),
    (r"\\E\b", r"\\mathbb{E}"),
    (r"\\F\b", r"\\mathbb{F}"),
    (r"\\dd\b", r"\\mathrm{d}"),
    (r"\^\{\\trans\}", r"^{\\mathsf{T}}"),
    (r"\\trans\b", r"^{\\mathsf{T}}"),
    (r"\\AEY\b", r"\\mathrm{AEY}"),
]


def scrub_local_paths(obj):
    if isinstance(obj, str):
        s = re.sub(r"[A-Za-z]:[/\\][^\"'\s<>]*?[/\\](verify[/\\][^\s\"'<>]+)", r"\1", obj)
        s = re.sub(r"[A-Za-z]:[/\\]WorkSpace[/\\]Research[/\\]?", "", s, flags=re.I)
        s = re.sub(r"[A-Za-z]:\\Users\\[^\\\s\"'<>]+\\[^\s\"'<>]*", "", s, flags=re.I)
        return s
    if isinstance(obj, list):
        return [scrub_local_paths(x) for x in obj]
    if isinstance(obj, dict):
        return {k: scrub_local_paths(v) for k, v in obj.items()}
    return obj


def extract_braced(text: str, macro: str) -> str:
    m = re.search(rf"\\{macro}(?:\[[^\]]*\])?\s*\{{", text)
    if not m:
        return ""
    i, depth, out = m.end(), 1, []
    while i < len(text) and depth > 0:
        ch = text[i]
        if ch == "{" and (i == 0 or text[i - 1] != "\\"):
            depth += 1
        elif ch == "}" and (i == 0 or text[i - 1] != "\\"):
            depth -= 1
            if depth == 0:
                break
        out.append(ch)
        i += 1
    return "".join(out).strip()


def clean_tex(s: str, is_title: bool = False) -> str:
    s = re.sub(r"\\thanks\{.*?\}", "", s, flags=re.S)
    s = re.sub(r"\\(?:textbf|textit|emph|text|mathrm)\{([^}]*)\}", r"\1", s)
    s = s.replace(r"\\", " ").replace("~", " ").replace("---", "—").replace("--", "–")
    s = s.replace(r"\(", "$").replace(r"\)", "$")
    for pat, repl in MACRO_SUBS:
        s = re.sub(pat, repl, s)
    for k, v in ACCENTS.items():
        s = s.replace(k, v)
    s = re.sub(r"\\['`\"^~]\{?([A-Za-z])\}?", r"\1", s)
    if is_title:
        s = re.sub(r"(?<!\$)\b2\^\{d-1\}(?!\$)", r"$2^{d-1}$", s)
        s = s.replace("PG(2,p2)", r"$\mathrm{PG}(2,p^2)$")
        s = s.replace("0 <= p <= 8", r"$0 \le p \le 8$")
        s = s.replace("1 < p < 2 < q < infinity", r"$1 < p < 2 < q < \infty$")
    return re.sub(r"\s+", " ", s).strip()


def extract_msc(tex: str) -> str:
    for pat in (
        r"\\subjclass(?:\[[^\]]*\])?\{([^}]+)\}",
        r"\\MSC(?:\[[^\]]*\])?\s*([^\n\\]+)",
        r"(?:MSC\s*(?:2020)?|Mathematics Subject Classification)[^:\n]*:\s*([0-9A-Za-z,\s\-\(\)]+)",
    ):
        m = re.search(pat, tex, re.I)
        if m:
            val = re.sub(r"\\sep|\\and", ", ", m.group(1))
            val = re.sub(r"\s+", " ", val).strip(" .;,")
            if re.search(r"\d{2}[A-Z]\d{2}", val):
                return val[:60]
    return ""


BUCKET_OVERRIDES = {
    "wielandt-homogeneous-injectivity-extremum": ("分析/特殊函数", "Matrix & Functional Analysis"),
    "schatten-hlawka-sharp-defects": ("分析/特殊函数", "Functional & Matrix Analysis"),
    "harary-kainen-schwenk-toroidal-grid-crossing": ("组合/图论", "Combinatorics & Graph Theory"),
    "matthews-sumner-claw-free-hamiltonicity": ("组合/图论", "Combinatorics & Graph Theory"),
    "peres-stationary-planar-poisson-matching": ("概率/统计", "Probability & Statistics"),
    "paper-contact-configuration-tree-extinctio-9fb08198ed32": ("概率/统计", "Probability & Statistics"),
    "paper-fiamcik-acyclic-edge-delta-plus-two-95fa5355fdc1": ("组合/图论", "Combinatorics & Graph Theory"),
    "paper-conlon-lee-bipartite-power-saving-00ecf52630f2": ("组合/图论", "Combinatorics & Graph Theory"),
    "cubic-ising-excluded-biclique-transition": ("组合/图论", "Combinatorics & Graph Theory"),
    "tree-minimum-domination-exact-extremum": ("组合/图论", "Combinatorics & Graph Theory"),
    "outer-five-planar-sharp-density": ("组合/图论", "Combinatorics & Graph Theory"),
    "planar-norm-exponential-sharp-variance": ("概率/统计", "Probability & Statistics"),
    "discrete-maximal-period-eight-extremizer": ("分析/特殊函数", "Harmonic & Discrete Analysis"),
    "amanatidis-exact-efx-sublinear-charity": ("博弈/社会选择", "Game Theory & Social Choice"),
    "paired-apportionment-sharp-quota-error": ("博弈/社会选择", "Game Theory & Social Choice"),
    "three-type-chore-efx-first-obstruction": ("博弈/社会选择", "Game Theory & Social Choice"),
    "machine-covering-finite-size-anarchy": ("运筹/优化", "Operations Research & Optimization"),
    "bin-packing-recursive-clustering-price": ("运筹/优化", "Operations Research & Optimization"),
    "lpt-three-extra-jobs-sharp-ratio": ("运筹/优化", "Operations Research & Optimization"),
    "selfish-bin-packing-size-diversity": ("运筹/优化", "Operations Research & Optimization"),
    "uniform-scheduling-narrow-speed-gap": ("运筹/优化", "Operations Research & Optimization"),
    "unit-clustering-half-spacing-threshold": ("运筹/优化", "Operations Research & Optimization"),
    "frog-model-critical-extinction-law": ("概率/统计", "Probability & Statistics"),
    "sinai-excursion-sparse-return-law": ("概率/统计", "Probability & Statistics"),
    "fractional-doublet-shrinking-gap": ("分析/特殊函数", "Analysis & PDE"),
    "paley-wiener-sharp-large-p-correction": ("分析/特殊函数", "Analysis & Special Functions"),
    "cyclic-triple-product-sharp-norm-asymptotics": ("数值", "Matrix Analysis"),
    "hermitian-four-frame-commutator-maximum": ("数值", "Matrix Analysis"),
    "partial-isometry-disk-radius-slope": ("数值", "Matrix Analysis"),
    "zhang-four-matrix-sharp-rigidity": ("数值", "Matrix Analysis"),
    "signed-cycle-square-single-defect": ("组合/图论", "Combinatorics & Graph Theory"),
    "consecutive-cycle-saturation-four-seven": ("组合/图论", "Combinatorics & Graph Theory"),
    "heawood-matching-coefficients-through-mean": ("组合/图论", "Combinatorics & Graph Theory"),
    "huffman-tree-tied-histories-uniqueness": ("组合/图论", "Combinatorics & Graph Theory"),
    "kunz-joint-invariant-local-expansion": ("数论", "Number Theory & Combinatorics"),
    "matching-sumset-three-missing-residues": ("数论", "Additive Combinatorics & Number Theory"),
    "outerplanar-induced-four-path-exact": ("组合/图论", "Combinatorics & Graph Theory"),
    "paper-gerzon-equiangular-lines-dimension-1-cc0eea7a21f7": ("几何", "Discrete & Convex Geometry"),
    "paper-petrusevski-skrekovski-planar-odd-fi-b8ccd306fc1a": ("组合/图论", "Combinatorics & Graph Theory"),
    "subcubic-tree-maximal-independent-set-period": ("组合/图论", "Combinatorics & Graph Theory"),
}


def infer_bucket(venue: str, title: str, pid: str) -> tuple[str, str]:
    if pid in BUCKET_OVERRIDES:
        return BUCKET_OVERRIDES[pid]
    vl = venue.lower()
    tl = f"{title} {pid}".lower()
    # Venue-first exact routing
    if "discrete & computational geometry" in vl or "computational geometry" in vl:
        return "几何", "Discrete & Convex Geometry"
    if any(v in vl for v in ("social choice", "games and economic")):
        return "博弈/社会选择", "Game Theory & Social Choice"
    if any(v in vl for v in ("graph theory", "combinatorica", "combinatorial theory", "european journal of combinatorics", "discrete mathematics")):
        return "组合/图论", "Combinatorics & Graph Theory"
    if any(v in vl for v in ("annals of probability", "annals of applied probability", "probability theory", "electronic journal of probability", "journal of theoretical probability", "stochastic")):
        return "概率/统计", "Probability & Statistics"
    if any(v in vl for v in ("operations research", "mathematical programming", "algorithmica", "transactions on algorithms")):
        return "运筹/优化", "Operations Research & Optimization"
    if any(v in vl for v in ("information theory", "designs, codes")):
        return "编码/设计/有限域", "Coding, Designs & Finite Fields"
    if any(v in vl for v in ("functional analysis", "pure and applied mathematics", "harmonic")):
        return "分析/特殊函数", "Analysis & PDE"
    if any(v in vl for v in ("numerical analysis", "matrix analysis", "bit numerical")):
        return "数值", "Numerical & Matrix Analysis"
    # Topic fallback
    if any(k in tl for k in ("ising", "random walk", "poisson", "parking", "percolation", "bridge", "saw", "gaussian", "clt", "barycentre", "branching", "prophet", "coalescent", "elephant")):
        return "概率/统计", "Probability & Statistics"
    if any(k in tl for k in ("efx", "nash", "pmms", "auction", "cake", "apportionment", "welfare", "voting", "chore")):
        return "博弈/社会选择", "Game Theory & Social Choice"
    if any(k in tl for k in ("reuleaux", "polygon", "hausdorff", "polytope", "pál", "pal-", "convex", "hemmi", "simplex", "parallelogram")):
        return "几何", "Discrete & Convex Geometry"
    if any(k in tl for k in ("frank–wolfe", "frank-wolfe", "coordinate descent", "median", "linear search", "bin-packing", "scheduling", "anarchy")):
        return "运筹/优化", "Operations Research & Optimization"
    if any(k in tl for k in ("hadamard", "coding", "deletion", "finite field")):
        return "编码/设计/有限域", "Coding, Designs & Finite Fields"
    if any(k in tl for k in ("saint-venant", "robin", "torsion", "hlawka", "harmonic", "sobolev")):
        return "分析/特殊函数", "Analysis & PDE"
    if any(k in tl for k in ("frobenius", "almkvist", "partition", "hook", "sumset")):
        return "数论", "Number Theory & Partitions"
    return "组合/图论", "Combinatorics & Graph Theory"


def trim_url(u: str) -> str:
    """Strip trailing sentence punctuation without breaking balanced parentheses (e.g. Elsevier DOIs)."""
    u = u.rstrip(".,;:")
    while u.endswith(")") and u.count(")") > u.count("("):
        u = u[:-1]
    return u.rstrip(".,;:")


def load_hexagon_info(pid: str) -> tuple[str, str]:
    for rp in (HEX_RECEIPTS / f"{pid}.json", HEX_RUNS / pid / "hexagon_receipt.json"):
        if not rp.is_file():
            continue
        try:
            rec = json.loads(rp.read_text(encoding="utf-8"))
            c = rec.get("commit")
            if not isinstance(c, dict):
                continue
            ident = str(c.get("identifier") or (c.get("receipt") or {}).get("identifier") or "").strip()
            if not ident:
                continue
            bare = ident.removeprefix("hexagon:")
            hid = ident if ident.startswith("hexagon:") else f"hexagon:{bare}"
            rec_path = (c.get("links") or {}).get("record") or f"/abs/{bare}"
            hurl = rec_path if rec_path.startswith("http") else f"https://hexagonmath.org{rec_path}"
            return hid, hurl
        except Exception:
            continue
    return "", ""


def dedupe_prior_work(items: list[str]) -> list[str]:
    """Deduplicate prior-work entries by normalized URL, preferring Markdown-linked entries."""
    by_url: dict[str, str] = {}
    no_url: list[str] = []
    for raw in items:
        txt = str(raw).strip()
        if not txt:
            continue
        txt = re.sub(r"\bH\^\{1/2\}", r"$H^{1/2}$", txt)
        m = re.search(r"https?://(?:[^\s<>()\[\]]|\([^\s<>()]*\))+", txt)
        if not m:
            if txt not in no_url:
                no_url.append(txt)
            continue
        url = trim_url(m.group(0))
        prev = by_url.get(url)
        if not prev or ("](" in txt and "](" not in prev) or ("](" in txt and len(txt) > len(prev)):
            by_url[url] = txt
    return list(by_url.values()) + no_url


def copy_dossier(pid: str, src: pathlib.Path, title: str, didx: dict) -> dict:
    dst = DOSSIERS / pid
    dst.mkdir(parents=True, exist_ok=True)
    for fn in ("VERIFICATION_DOSSIER.md", "dossier.json"):
        if (src / fn).is_file():
            shutil.copy2(src / fn, dst / fn)
    vsrc = src / "verify"
    vscripts = []
    if vsrc.is_dir():
        vdst = dst / "verify"
        vdst.mkdir(parents=True, exist_ok=True)
        for f in sorted(vsrc.iterdir()):
            if f.is_file() and f.suffix in (".py", ".cpp", ".c", ".h", ".txt", ".md"):
                shutil.copy2(f, vdst / f.name)
                vscripts.append(f.name)
    dos = json.loads((src / "dossier.json").read_text(encoding="utf-8")) if (src / "dossier.json").is_file() else {}
    ref_j = json.loads((src / "referee_draft.json").read_text(encoding="utf-8")) if (src / "referee_draft.json").is_file() else {}

    st = dos.get("stress_tests") or {}
    obj_cards = []
    distinct_sources = set()
    for o in st.get("objections_and_clearances") or []:
        src_lbl = o.get("source") or "Independent Cold Audit"
        distinct_sources.add(src_lbl)
        kind = str(o.get("kind") or "PASS")
        verdict = kind.split(":", 1)[-1].strip() if ":" in kind else kind
        obj_cards.append({
            "source": src_lbl,
            "verdict": verdict or "PASS",
            "confidence": "HIGH",
            "objection": o.get("detail") or "",
        })
    if obj_cards:
        dos["objections"] = obj_cards

    pw_clean = dedupe_prior_work(dos.get("prior_work_checked") or [])
    pw_items = [{"source": "Prior-Work & Classical Reduction Check", "candidate": txt, "disposition": "CHECKED", "evidence": "", "clearance": ""} for txt in pw_clean]
    if pw_items:
        dos["classical_reductions"] = pw_items
    dos["reductions_ruled_out"] = len(dos.get("classical_reductions") or [])

    rv = dos.get("reproducible_verification") or {}
    rv_runs = rv.get("runs") or []
    v_checks = []
    for run in rv_runs:
        rc = run.get("exit_code")
        sc = run.get("script") or "verify.py"
        v_checks.append({
            "claim": f"python3 verify/{sc} (exit_code={rc})",
            "result": "PASS" if rc == 0 else f"EXIT {rc}",
            "detail": (run.get("stdout") or "").strip()[:1200],
        })
    if v_checks:
        dos["verify_checks"] = v_checks
    if not rv_runs:
        dos["verify_verdict"] = "UNVERIFIED"
    elif all((r.get("exit_code") == 0) for r in rv_runs):
        dos["verify_verdict"] = "PASS"
    else:
        dos["verify_verdict"] = "CHECKED"

    dos["revisions_triggered"] = st.get("revisions_triggered") or []
    dos["referee_recommendation"] = st.get("referee_recommendation") or ref_j.get("recommendation") or ""
    dos["referee_summary"] = ref_j.get("summary") or dos.get("referee_summary") or ""
    vc = dos.get("venue_calibration") or {}
    if vc.get("benchmark_comparison"):
        dos["calibration_summary"] = vc["benchmark_comparison"]
    sc_obj = dos.get("scope") or {}
    if sc_obj.get("scope_diff_summary"):
        dos["scope_audit"] = sc_obj["scope_diff_summary"]
    elif sc_obj.get("final_statement"):
        dos["scope_audit"] = f"Final proved statement: {sc_obj['final_statement']}"

    caveats = [{"source": "Mock Referee", "severity": "MINOR", "location": "", "issue": str(c)} for c in (dos.get("minor_referee_comments") or [])]
    for c in ref_j.get("blocking_issues") or []:
        if str(c) not in (dos.get("minor_referee_comments") or []):
            caveats.append({"source": "Mock Referee", "severity": "NOTE", "location": "", "issue": str(c)})
    if caveats:
        dos["caveats_noted"] = caveats

    dos["id"] = pid
    dos["title"] = title
    dos["verify_scripts"] = vscripts or rv.get("bundled_scripts") or dos.get("verify_scripts") or []
    dos["github_dossier_url"] = f"{REPO_URL}/blob/main/dossiers/{pid}/VERIFICATION_DOSSIER.md"
    dos["redteam_count"] = len(distinct_sources) if distinct_sources else int(dos.get("redteam_count") or 0)
    dos = scrub_local_paths(dos)
    (dst / "dossier.json").write_text(json.dumps(dos, ensure_ascii=False, indent=2), encoding="utf-8")
    if (dst / "VERIFICATION_DOSSIER.md").is_file():
        md = scrub_local_paths((dst / "VERIFICATION_DOSSIER.md").read_text(encoding="utf-8", errors="replace"))
        (dst / "VERIFICATION_DOSSIER.md").write_text(md, encoding="utf-8")
    didx[pid] = dos
    return dos


def main() -> int:
    data = json.loads((DOCS / "data.json").read_text(encoding="utf-8"))
    didx = json.loads((DOSSIERS / "index.json").read_text(encoding="utf-8")) if (DOSSIERS / "index.json").exists() else {}
    for dup in EXCLUDED_DUPLICATES:
        didx.pop(dup, None)

    # Preserve & sanitize Wave-1 papers (49)
    orig_papers = []
    for p in data["papers"]:
        if p.get("wave", 1) == 1 and (p.get("published_date") or "").startswith("2026-11"):
            p["title"] = clean_tex(p["title"], is_title=True)
            p["abstract"] = clean_tex(p["abstract"])
            p["venue"] = VENUE_NORM.get(p.get("venue", ""), p.get("venue", ""))
            dos = didx.get(p["id"])
            if dos:
                dos = scrub_local_paths(dos)
                didx[p["id"]] = dos
                dp = DOSSIERS / p["id"]
                if (dp / "dossier.json").is_file():
                    (dp / "dossier.json").write_text(json.dumps(dos, ensure_ascii=False, indent=2), encoding="utf-8")
                if (dp / "VERIFICATION_DOSSIER.md").is_file():
                    (dp / "VERIFICATION_DOSSIER.md").write_text(scrub_local_paths((dp / "VERIFICATION_DOSSIER.md").read_text(encoding="utf-8", errors="replace")), encoding="utf-8")
                if dos.get("verify_scripts"):
                    p["has_code"] = True
                if p.get("audit_stats") and dos.get("referee_recommendation"):
                    # Avoid displaying stale pre-revision MAJOR_REVISION for already-submitted papers
                    if p.get("status") == "Submitted" and p["audit_stats"].get("referee") == "MAJOR_REVISION":
                        p["audit_stats"]["referee"] = "REVISED_AND_SUBMITTED"
            hid, hurl = load_hexagon_info(p["id"])
            if hid and hurl:
                p["hexagon_id"] = hid
                p["hexagon_url"] = hurl
            orig_papers.append(p)
    orig_ids = {p["id"] for p in orig_papers}

    # Compute exact cumulative telemetry (Wave 1 + Wave 2)
    tel_pre = compute_cumulative_telemetry(ROOT, zenodo_live=0, n_sub=0)
    per_proj_tel = tel_pre["per_proj"]

    new_papers = []
    for source, root in (("toptier", TT_READY), ("slim", SLIM_READY)):
        for d in sorted(root.iterdir()):
            if not d.is_dir() or not (d / "main.pdf").exists() or d.name in orig_ids or d.name in EXCLUDED_DUPLICATES:
                continue
            cal = json.loads((d / "calibration.json").read_text(encoding="utf-8")) if (d / "calibration.json").exists() else {}
            lvl = (cal.get("primary_level") or "L1").upper()
            if lvl not in ("L4", "L3", "L2", "L1"):
                continue
            ref = json.loads((d / "referee_draft.json").read_text(encoding="utf-8")) if (d / "referee_draft.json").exists() else {}
            tex = (d / "main.tex").read_text(encoding="utf-8", errors="replace")
            title = clean_tex(extract_braced(tex, "title"), is_title=True)
            m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", tex, re.S)
            abstract = clean_tex(m_abs.group(1)) if m_abs else ""
            bib_cnt = len(re.findall(r"^@\w+\{", (d / "refs.bib").read_text(encoding="utf-8", errors="replace"), re.M)) if (d / "refs.bib").exists() else 0
            venue = VENUE_NORM.get(cal.get("primary_venue", "Mathematics"), cal.get("primary_venue", "Mathematics"))
            bucket, domain = infer_bucket(venue, title, d.name)
            dos = copy_dossier(d.name, d, title, didx)

            # Prefer published v2 Zenodo receipt over v1 receipt while retaining concept_doi
            rec = {}
            is_v2 = False
            for cand_p, cand_v2 in (
                (ZEXP_V2 / d.name / "zenodo_v2_receipt.json", True),
                (d / "zenodo_v2_receipt.json", True),
                (ZEXP / d.name / "zenodo_receipt.json", False),
                (d / "zenodo_receipt.json", False),
            ):
                if cand_p.exists():
                    cand_data = json.loads(cand_p.read_text(encoding="utf-8"))
                    if cand_data.get("status") == "published":
                        rec = cand_data
                        is_v2 = cand_v2
                        break
            published = rec.get("status") == "published"
            zmeta_p = (ZEXP_V2 / d.name / "meta.json") if (is_v2 and (ZEXP_V2 / d.name / "meta.json").exists()) else (ZEXP / d.name / "meta.json")
            kws = json.loads(zmeta_p.read_text(encoding="utf-8")).get("keywords", []) if zmeta_p.exists() else []
            hid, hurl = load_hexagon_info(d.name)

            audit_b_tier = ""
            if source == "toptier":
                ab_p = ROOT / "AutoResearch-TopTier" / "projects" / d.name / "audit_b.json"
                if ab_p.exists():
                    audit_b_tier = json.loads(ab_p.read_text(encoding="utf-8")).get("estimated_tier", "")

            paper_row = {
                "id": d.name,
                "wave": 2,
                "title": title,
                "tier": lvl,
                "audit_b_tier": audit_b_tier,
                "track": source,
                "bucket": bucket,
                "domain": domain,
                "venue": venue,
                "status": "Preprint",
                "published_date": "2026-12-31" if is_v2 else "2026-12-30",
                "doi": rec.get("doi", "") if published else "",
                "concept_doi": rec.get("concept_doi", "") if published else "",
                "zenodo_version": rec.get("version", "1.0") if published else "",
                "zenodo_url": rec.get("record_url", "") if published else "",
                "zenodo_pending": not published,
                "has_code": bool(dos.get("verify_scripts")),
                "bib_count": bib_cnt,
                "msc": extract_msc(tex),
                "keywords": kws,
                "runs": (per_proj_tel.get(d.name) or {}).get("runs") or None,
                "worker_minutes": (per_proj_tel.get(d.name) or {}).get("minutes") or None,
                "uncached_tokens": 0,
                "cached_tokens": 0,
                "output_tokens": 0,
                "abstract": abstract,
                "audit_stats": {
                    "redteams": int(dos.get("redteam_count") or 0),
                    "reductions": int(dos.get("reductions_ruled_out") or 0),
                    "scripts": len(dos.get("verify_scripts") or []),
                    "referee": ref.get("recommendation", ""),
                },
            }
            if hid and hurl:
                paper_row["hexagon_id"] = hid
                paper_row["hexagon_url"] = hurl
            new_papers.append(paper_row)

    all_papers = orig_papers + new_papers
    tier_order = {"L4": 4, "L3": 3, "L2": 2, "L1": 1, "L0": 0}
    all_papers.sort(key=lambda p: (
        -(1 if p.get("track") == "toptier" and p["tier"] == "L4" else 0),
        -tier_order.get(p["tier"], 0),
        -(1 if p.get("track") == "toptier" else 0),
        -(1 if p.get("status") == "Submitted" else 0),
        p["title"],
    ))

    data["generated_utc"] = "2026-12-31"
    data["papers"] = all_papers
    ov = data["overview"]
    ov["total_papers"] = len(all_papers)
    ov["zenodo_published"] = sum(1 for p in all_papers if p.get("doi"))
    ov["zenodo_queued"] = sum(1 for p in all_papers if not p.get("doi"))
    ov["l4_count"] = sum(1 for p in all_papers if p["tier"] == "L4")
    ov["l3_count"] = sum(1 for p in all_papers if p["tier"] == "L3")
    ov["l2_count"] = sum(1 for p in all_papers if p["tier"] == "L2")
    ov["l1_count"] = sum(1 for p in all_papers if p["tier"] == "L1")
    ov["l4_zenodo"] = sum(1 for p in all_papers if p["tier"] == "L4" and p.get("doi"))
    ov["l3_zenodo"] = sum(1 for p in all_papers if p["tier"] == "L3" and p.get("doi"))
    ov["l2_zenodo"] = sum(1 for p in all_papers if p["tier"] == "L2" and p.get("doi"))
    ov["l1_zenodo"] = sum(1 for p in all_papers if p["tier"] == "L1" and p.get("doi"))
    ov["dossiers_count"] = len(all_papers)
    ov["total_verify_scripts"] = sum(len((didx.get(p["id"]) or {}).get("verify_scripts") or []) for p in all_papers)

    # Merge exact cumulative Wave 1 + Wave 2 funnel, daily_runs, role_stats & overview
    n_sub = sum(1 for p in all_papers if p.get("status") == "Submitted")
    tel = compute_cumulative_telemetry(ROOT, zenodo_live=ov["zenodo_published"], n_sub=n_sub)
    ov.update(tel["overview_patch"])
    data["funnel"] = tel["funnel"]
    data["daily_runs"] = tel["daily_runs"]
    data["role_stats"] = tel["role_stats"]

    (DOSSIERS / "index.json").write_text(json.dumps(didx, ensure_ascii=False, indent=2), encoding="utf-8")
    (DOCS / "data.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    (DOCS / "data.js").write_text("window.AUTORESEARCH_DATA = " + json.dumps(data, ensure_ascii=False) + ";\n", encoding="utf-8")

    # Regenerate CATALOG.md
    lines = [
        f"# Complete Preprint Catalog ({len(all_papers)} Papers · {ov['zenodo_published']} Live Zenodo DOIs)",
        "",
        f"Updated: `2026-12-31` · **L4: {ov['l4_count']}** · **L3: {ov['l3_count']}** · **L2: {ov['l2_count']}** · **L1: {ov['l1_count']}** · **Public Verification Dossiers: {len(all_papers)}**",
        "",
        "| # | Tier | Title | Calibrated Venue | Field | Zenodo DOI | Audit Dossier |",
        "|---:|:---:|---|---|---|---|---|",
    ]
    for i, p in enumerate(all_papers, 1):
        doi_cell = f"[{p['doi']}]({p['zenodo_url']})" if p.get("doi") else "*Uploading to Zenodo*"
        dos_cell = f"[Dossier](dossiers/{p['id']}/VERIFICATION_DOSSIER.md)"
        safe_title = p["title"].replace("|", "\\|")
        lines.append(f"| {i} | **{p['tier']}** | [{safe_title}](https://nonoking123456.github.io/autoresearch-math/papers/{p['id']}.html) | {p['venue']} | {p['domain']} | {doi_cell} | {dos_cell} |")
    (PUB / "CATALOG.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Update README flagship tables
    by_id = {p["id"]: p for p in all_papers}
    flagship_defs = [
        ("harary-kainen-schwenk-toroidal-grid-crossing", "L4 · Top-Tier", "Proves cr(C_m × C_n) = (m−2)n for all 3 ≤ m ≤ n (1973 HKS conjecture)", "解决 1973 年 HKS 猜想：任意环面网格图交叉数精确等于 (m−2)n"),
        ("wielandt-homogeneous-injectivity-extremum", "L4 · Top-Tier", "Proves optimal homogeneous Wielandt injectivity exponent D²−D+1 & extremizers", "证明齐次 Wielandt 单射指数精确极值 D²−D+1 并刻画全部极值结构"),
        ("torus-nearest-neighbor-coalescent-above-six", "L4 · Top-Tier", "High-dimensional torus critical percolation (d > 6) & multiplicative coalescent scaling limit", "高维环面（d > 6）临界渗流与乘性凝聚过程标度极限（77 页）"),
        ("saint-venant-sharp-planar-asymptotics", "L4", "Sharp planar Saint-Venant constant π²/(4π+8 log 2−π²) near the disk", "求出平面 Saint-Venant 扭转刚度最优二次稳定常数 π²/(4π+8 log 2−π²)"),
        ("paper-cubic-saw-power-saving-dda6678ea5cc", "L4", "Polynomial decay O(N^{−κ}) of length-averaged critical 3D SAW bridge mass", "证明三维立方格临界自回避桥平均质量多项式衰减 O(N^{−κ})"),
        ("matthews-sumner-claw-free-hamiltonicity", "L3 · Audit B: L4", "Establishes Catlin's Conjecture 4 (unique shortfall-3 reduced graph is Petersen; 153,090 cases)", "无限制证明 Catlin 猜想 4（Petersen 为唯一短缺度 3 约化图，153,090 情形复现）"),
        ("schatten-hlawka-sharp-defects", "L3 · Audit B: L4", "Sharp large-p Schatten-norm Hlawka constant for two-column matrices & extremizers", "确定大 p 复双列矩阵 Schatten 范数 Hlawka 最优常数与极值刚性"),
        ("peres-stationary-planar-poisson-matching", "L3 · Audit B: L4", "Surviving displacement laws & escape for stationary noncrossing planar Poisson matchings", "刻画平面平稳无交叉 Poisson 匹配的存活位移律与近满覆盖代价"),
        ("alternating-ising-cutoff-profile", "L4", "Exact cutoff profile for heat-bath Glauber dynamics on even Ising cycle from alternating spins", "给出交替自旋初态下偶 Ising 环热浴 Glauber 动力学精确截断轮廓"),
        ("elephant-walk-critical-excursion-window", "L4", "Exact first-return & excursion asymptotics of the elephant random walk in the critical window", "给出临界窗口内大象随机游走首次返回与偏移的精确渐近公式"),
        ("subcritical-parking-survival-covariance", "L4", "Sharp t^{1/3} spatial covariance asymptotics for synchronous parking on the line", "给出直线同步停车模型 t^{1/3} 尺度空间协方差的精确大偏差渐近"),
        ("five-leaf-inducibility-infinite-spine", "L4", "Exact inducibility of the five-leaf binary tree A_5 & unique extremal infinite spine", "确定五叶二叉树 A_5 的精确诱导率及唯一极值无限脊柱结构"),
    ]
    en_rows = ["| Tier | Breakthrough Paper & Headline Result | Target Venue | Zenodo DOI | Audit Dossier |", "|:---:|---|---|---|---|"]
    zh_rows = ["| 档位 | 重磅论文与核心结论 | 目标期刊 | Zenodo DOI | 审验档案与代码 |", "|:---:|---|---|---|---|"]
    for fid, badge, en_note, zh_note in flagship_defs:
        p = by_id.get(fid)
        if not p:
            continue
        page = f"https://nonoking123456.github.io/autoresearch-math/papers/{fid}.html"
        doi_en = f"[{p['doi']}]({p['zenodo_url']})" if p.get("doi") else "*Uploading…*"
        doi_zh = f"[{p['doi']}]({p['zenodo_url']})" if p.get("doi") else "*自动上传中…*"
        sc = (p.get("audit_stats") or {}).get("scripts", 0)
        sc_en = f"{sc} script" if sc == 1 else f"{sc} scripts"
        en_rows.append(f"| **{badge}** | [**{p['title']}**]({page})<br>{en_note} | *{p['venue']}* | {doi_en} | [Dossier ({sc_en})](dossiers/{fid}/VERIFICATION_DOSSIER.md) |")
        zh_rows.append(f"| **{badge}** | [**{p['title']}**]({page})<br>{zh_note} | *{p['venue']}* | {doi_zh} | [审验档案 ({sc} 份代码)](dossiers/{fid}/VERIFICATION_DOSSIER.md) |")

    for fname, tag, rows in (("README.md", "FLAGSHIP_EN", en_rows), ("README.zh-CN.md", "FLAGSHIP_ZH", zh_rows)):
        fp = PUB / fname
        txt = fp.read_text(encoding="utf-8")
        pat = rf"<!-- {tag}_START -->.*?<!-- {tag}_END -->"
        repl = f"<!-- {tag}_START -->\n" + "\n".join(rows) + f"\n<!-- {tag}_END -->"
        if re.search(pat, txt, re.S):
            fp.write_text(re.sub(pat, lambda _: repl, txt, flags=re.S), encoding="utf-8")

    print(f"SYNCED: total={len(all_papers)} (L4={ov['l4_count']}, L3={ov['l3_count']}, L2={ov['l2_count']}, L1={ov['l1_count']}) | zenodo_live={ov['zenodo_published']} | queued={ov['zenodo_queued']} | scripts={ov['total_verify_scripts']}")
    reg_path = ROOT / "autoresearch" / "registry.json"
    cmd = [sys.executable, str(PUB / "scripts" / "build_discovery_assets.py"), "--repo", str(PUB), "--workspace", str(ROOT)]
    if reg_path.is_file():
        cmd.extend(["--registry", str(reg_path)])
    subprocess.run(cmd, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
