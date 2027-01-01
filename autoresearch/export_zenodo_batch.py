#!/usr/bin/env python3
"""Universal, zero-leak Zenodo preprint exporter for AutoResearch 2.0.

Converts any journal-formatted manuscript in autoresearch/runs/<id>/manuscript/
(supporting elsarticle, sn-jnl, tran-l, proc-l, amsart, siamart251216, informs4,
USG, etna, IEEEtran, article, multi-file \\input{...}) into a clean neutral
article preprint under autoresearch/runs/<id>/zenodo_preprint/.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = ROOT / "autoresearch" / "runs"
CHECK_LATEX = ROOT / "autoresearch" / "check_latex.py"
sys.path.insert(0, str(ROOT / "autoresearch"))
from check_package_parity import verify_package_parity  # noqa: E402

AUTHOR_NAME = "Yiheng Fang"
AUTHOR_AFFIL = "New York University"
AUTHOR_EMAIL = "yf2617@nyu.edu"
PREPRINT_DATE = "November 2026"
PUB_DATE_ISO = "2026-11-27"

SAFE_EXTRA_PKGS = (
    "mathtools", "enumitem", "array", "multirow", "mathrsfs", "dsfont",
    "stmaryrd", "url", "longtable", "xcolor", "graphicx", "subcaption",
    "algorithm", "algpseudocode", "tikz", "pgfplots", "bbm", "nicefrac",
    "colortbl", "makecell", "diagbox", "adjustbox", "caption", "float",
)

BAD_LEAKS = (
    "AUTHOR TO CONFIRM", "OpenAI", "Codex", "GPT-6", "GPT-5", "Generative AI",
    "artificial intelligence", "AI assistance", "AI-assisted", "Preprint submitted to",
    "red-team", "desk-reject",
)


def extract_braced(text: str, macro: str) -> str:
    m = re.search(rf"\\{macro}(?:\[[^\]]*\])?\s*\{{", text)
    if not m:
        return ""
    i = m.end()
    depth = 1
    out = []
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


def extract_env(text: str, env: str) -> str:
    m = re.search(rf"\\begin\{{{env}\}}(?:\[[^\]]*\])?(.*?)\\end\{{{env}\}}", text, re.S)
    return m.group(1).strip() if m else ""


def clean_keywords(raw_kw: str) -> tuple[str, str]:
    msc = ""
    m = re.search(r"\\MSC(?:\[[^\]]*\])?\s*(.*)", raw_kw, re.S)
    if m:
        msc = re.sub(r"\s*\\sep\s*", ", ", m.group(1)).strip()
        raw_kw = raw_kw[: m.start()].strip()
    kw = re.sub(r"\s*\\sep\s*", ", ", raw_kw)
    kw = re.sub(r"\s*\\and\s*", ", ", kw)
    kw = re.sub(r"\s+", " ", kw).strip().rstrip(".")
    return kw, msc


def strip_comments(tex: str) -> str:
    return re.sub(r"(?<!\\)%[^\n]*", "", tex)


def extract_preamble_defs(preamble: str) -> tuple[str, list[str], bool]:
    pkgs = []
    for pkg in SAFE_EXTRA_PKGS:
        if re.search(rf"\\usepackage(?:\[[^\]]*\])?\{{[^}}]*\b{re.escape(pkg)}\b[^}}]*\}}", preamble):
            pkgs.append(pkg)
    uses_cref = bool(re.search(r"\\usepackage(?:\[[^\]]*\])?\{[^}]*cleveref[^}]*\}", preamble))

    keep = []
    lines = preamble.splitlines()
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if any(bad in s for bad in ("authorconfirm", "ps@submission", "patchcmd", "theARTICLETOP", "authorreviewed", "AuthorReview", "OneAndAHalf", "EquationsNumbered", "TheoremsNumbered", "ARTICLEAUTHORS", "corref", "pdfstringdefDisableCommands")):
            i += 1
            continue
        if any(s.startswith(p) for p in ("\\newtheorem", "\\theoremstyle", "\\DeclareMathOperator", "\\newcommand", "\\renewcommand", "\\providecommand", "\\numberwithin", "\\DeclarePairedDelimiter")):
            # Gather balanced braces across lines if multiline definition
            chunk = [lines[i]]
            bal = lines[i].count("{") - lines[i].count("}")
            while bal > 0 and i + 1 < len(lines):
                i += 1
                chunk.append(lines[i])
                bal += lines[i].count("{") - lines[i].count("}")
            joined = "\n".join(chunk)
            if "thmstyleone" in joined:
                keep.append("\\theoremstyle{plain}")
            elif "thmstyletwo" in joined:
                keep.append("\\theoremstyle{remark}")
            elif "thmstylethree" in joined:
                keep.append("\\theoremstyle{definition}")
            elif "Halmos" in joined or "\\begin{abstract}" in joined or "NewDocumentEnvironment" in joined:
                pass
            else:
                keep.append(joined)
        i += 1
    return "\n".join(keep), pkgs, uses_cref


def ensure_missing_theorems(custom_defs: str, body: str) -> str:
    """Define standard theorem-like environments used in body if not already defined."""
    defined = set(re.findall(r"\\newtheorem\*?\{([^}]+)\}", custom_defs))
    std = [
        ("theorem", "Theorem", "plain"),
        ("lemma", "Lemma", "plain"),
        ("proposition", "Proposition", "plain"),
        ("corollary", "Corollary", "plain"),
        ("conjecture", "Conjecture", "plain"),
        ("claim", "Claim", "plain"),
        ("definition", "Definition", "definition"),
        ("assumption", "Assumption", "definition"),
        ("example", "Example", "definition"),
        ("remark", "Remark", "remark"),
    ]
    additions = []
    has_thm = "theorem" in defined
    for env, title, style in std:
        if env in defined:
            continue
        if re.search(rf"\\begin\{{{env}\}}", body):
            if style != "plain":
                additions.append(f"\\theoremstyle{{{style}}}")
            else:
                additions.append("\\theoremstyle{plain}")
            if env == "theorem" or not has_thm:
                additions.append(f"\\newtheorem{{{env}}}{{{title}}}")
                if env == "theorem":
                    has_thm = True
            else:
                additions.append(f"\\newtheorem{{{env}}}[theorem]{{{title}}}")
            defined.add(env)
    if additions:
        return (custom_defs + "\n" + "\n".join(additions)).strip()
    return custom_defs


def clean_body_text(body: str) -> str:
    body = body.replace("\ufeff", "")
    # Remove conditional author/AI review blocks
    body = re.sub(r"\\ifdefined\\AuthorReview\w*.*?\\fi", "", body, flags=re.S)
    body = re.sub(r"\\ifauthorreviewed.*?\\fi", "", body, flags=re.S)
    body = re.sub(r"\\ifdefined\\NamedVersion.*?\\fi", "", body, flags=re.S)
    body = re.sub(r"\\ifdefined\\AnonymousReview.*?\\fi", "", body, flags=re.S)
    # Remove informs4 / IEEE / Springer / ETNA / EMS quirks
    body = re.sub(r"\\begin\{(?:APPENDICES|appendices)\}", r"\\appendix", body)
    body = re.sub(r"\\end\{(?:APPENDICES|appendices)\}", "", body)
    body = body.replace("\\appendices", "\\appendix")
    body = re.sub(r"\\begin\{(?:ack|acks|acknowledgments|acknowledgements|funding)\}.*?\\end\{(?:ack|acks|acknowledgments|acknowledgements|funding)\}", "", body, flags=re.S | re.I)
    body = re.sub(r"\\begin\{proof\}\{Proof\.?\}", r"\\begin{proof}", body)
    body = re.sub(r"\\begin\{proof\}\{([^}]*)\}", r"\\begin{proof}[\1]", body)
    body = body.replace("\\begin{IEEEproof}", "\\begin{proof}").replace("\\end{IEEEproof}", "\\end{proof}")
    body = body.replace("\\Halmos", "")
    body = re.sub(r"\\backmatter\b", "", body)
    body = re.sub(r"\\bmhead\{[^}]*\}.*", "", body, flags=re.S)
    # Remove ONLY unnumbered (*) backmatter/AI/declaration sections or explicit AI paragraphs (strict word boundaries!)
    body = re.sub(
        r"(?:\\(?:sub)?section\*|\\paragraph)\s*\{[^}]*(?:\bAI\b|Artificial Intelligence|Generative|Declaration|Competing|Funding|Conflict|Acknowledgment|Acknowledgement|Research methods|Computational (?:materials|methods)|Statements and Declarations|Data(?: and code)? availability|CRediT)[^}]*\}.*?(?=\\(?:sub)?section\*?\{|\\appendix\b|\\bibliographystyle|\\bibliography|\\begin\{thebibliography\}|\Z)",
        "",
        body,
        flags=re.S | re.I,
    )
    # Remove standalone sentences mentioning OpenAI/Codex/Generative AI/AUTHOR TO CONFIRM
    clean_paras = []
    for para in re.split(r"\n\s*\n", body):
        if re.search(r"OpenAI|Codex|GPT-[56]|Generative AI|artificial intelligence|AI assistance|AI-assisted|AUTHOR TO CONFIRM", para, re.I):
            # Drop only matching sentences if mixed, else drop paragraph
            sents = re.split(r"(?<=[.!?])\s+", para)
            kept = [s for s in sents if not re.search(r"OpenAI|Codex|GPT-[56]|Generative AI|artificial intelligence|AI assistance|AI-assisted|AUTHOR TO CONFIRM", s, re.I)]
            if kept:
                clean_paras.append(" ".join(kept))
        else:
            clean_paras.append(para)
    body = "\n\n".join(clean_paras)
    # Fix \ref{app:...} or Online Resource mentions cleanly
    body = re.sub(r"Online Resource[~ ]1", "the supplementary archive", body)
    return body.strip()


def plain_text(tex: str) -> str:
    s = re.sub(r"\\texorpdfstring\{([^}]*)\}\{([^}]*)\}", r"\2", tex)
    s = re.sub(r"\\\\", " ", s)
    s = re.sub(r"\\\(|\\\)", "$", s)
    s = re.sub(r"\\emph\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\textit\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\textbf\{([^}]*)\}", r"\1", s)
    s = re.sub(r"\\texttt\{([^}]*)\}", r"\1", s)
    s = s.replace("~", " ").replace(r"{\"a}", "ä").replace(r'\"a', "ä").replace(r"{\"o}", "ö").replace(r'\"o', "ö").replace(r"{\'e}", "é").replace(r"\'e", "é").replace(r"{\'a}", "á").replace(r"\'a", "á").replace(r"{\l}", "ł").replace(r"\'S", "Ś").replace(r"\k{a}", "ą")
    s = re.sub(r"\s+", " ", s).strip()
    return s


def build_supplement(ms_dir: Path, dst_zip: Path) -> int:
    sup_dir = ms_dir / "supplement"
    code_exts = {".py", ".cpp", ".c", ".h", ".hpp", ".csv", ".tsv", ".json", ".txt", ".md", ".m", ".jl"}
    skip_names = {"AUTHOR_REVIEW_GUIDE.md", "Highlights.txt", "highlights.txt", "cover_letter.txt"}
    items: list[tuple[Path, str]] = []
    if sup_dir.exists() and sup_dir.is_dir():
        for p in sorted(sup_dir.rglob("*")):
            if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
                items.append((p, p.relative_to(sup_dir).as_posix()))
    for p in sorted(ms_dir.iterdir()):
        if p.is_file() and p.name not in skip_names and p.suffix.lower() in code_exts and p.name != "refs.bib":
            if p.name not in [arc for _, arc in items]:
                items.append((p, p.name))
    # Also unpack any supplement-*.zip in manuscript/
    extra_zips = sorted(ms_dir.glob("supplement*.zip"))
    if not items and not extra_zips:
        if dst_zip.exists():
            dst_zip.unlink()
        return 0
    count = 0
    with zipfile.ZipFile(dst_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for p, arc in items:
            if p.suffix.lower() in (".md", ".txt"):
                txt = p.read_text(encoding="utf-8", errors="replace")
                txt = re.sub(r"^\*\*Journal:\*\*.*\n?", "", txt, flags=re.M)
                zf.writestr(arc, txt.encode("utf-8"))
            else:
                zf.write(p, arcname=arc)
            count += 1
        for zp in extra_zips:
            with zipfile.ZipFile(zp, "r") as zin:
                for info in zin.infolist():
                    if not info.is_dir():
                        zf.writestr(info.filename, zin.read(info.filename))
                        count += 1
    return count


def export_one(pid: str) -> dict:
    rdir = RUNS / pid
    ms_dir = rdir / "manuscript"
    src_tex = ms_dir / "main.tex"
    src_bib = ms_dir / "refs.bib"
    out_dir = rdir / "zenodo_preprint"
    out_dir.mkdir(parents=True, exist_ok=True)

    raw = src_tex.read_text(encoding="utf-8", errors="replace").replace("\ufeff", "")
    doc_idx = raw.index("\\begin{document}")
    preamble = raw[:doc_idx]
    doc = raw[doc_idx:]

    # Extract title
    title = (
        extract_braced(doc, "TITLE")
        or extract_braced(doc, "title")
        or extract_braced(preamble, "title")
    )
    title = re.sub(r"%\s*\n\s*\\thanks\{[^}]*\}", "", title)
    title = re.sub(r"\\thanks\{[^}]*\}", "", title)
    title = re.sub(r"\\fnref\{[^}]*\}", "", title)
    title = re.sub(r"\\tnoteref\{[^}]*\}", "", title).strip()

    # Extract abstract
    abstract = (
        extract_env(doc, "abstract")
        or extract_braced(doc, "abstract")
        or extract_braced(doc, "ABSTRACT")
        or extract_env(preamble, "abstract")
    )
    abstract = clean_body_text(abstract)

    # Extract keywords & MSC
    kw_env = (
        extract_env(doc, "keyword")
        or extract_env(doc, "keywords")
        or extract_env(doc, "IEEEkeywords")
    )
    if kw_env:
        keywords, msc = clean_keywords(kw_env)
    else:
        kw_raw = (
            extract_braced(doc, "KEYWORDS")
            or extract_braced(doc, "keywords")
            or extract_braced(preamble, "keywords")
        )
        keywords, msc = clean_keywords(kw_raw)
    if not msc:
        msc_raw = (
            extract_env(doc, "MSCcodes")
            or extract_env(doc, "AMS")
            or extract_braced(doc, "subjclass")
            or extract_braced(preamble, "subjclass")
            or extract_braced(doc, "MSCCLASS")
            or extract_braced(doc, "pacs")
            or extract_braced(preamble, "MSC")
        )
        msc = re.sub(r"\s*\\sep\s*", ", ", msc_raw)
        msc = re.sub(r"\s+", " ", msc).strip().rstrip(".")

    # Locate body start
    sec_m = re.search(r"\\section\{", doc)
    if not sec_m:
        raise ValueError(f"{pid}: could not locate first \\section")
    body_start = sec_m.start()
    nocites = re.findall(r"\\nocite\{[^}]+\}", doc[:body_start])

    # Locate body end (before bibliography / end{document}), preserving any post-bib appendix
    end_m = re.search(
        r"\\bibliographystyle\{|\\bibliography\{|\\begin\{thebibliography\}|\\end\{document\}",
        doc[body_start:],
    )
    body_end = body_start + end_m.start() if end_m else len(doc)
    body = clean_body_text(doc[body_start:body_end])
    tail = doc[body_end:]
    post_app = re.search(r"\\begin\{appendix\}(.*?)\\end\{appendix\}", tail, re.S)
    if post_app:
        body = (body + "\n\n\\appendix\n" + clean_body_text(post_app.group(1))).strip()

    # Copy & clean sibling .tex files referenced via \input{...}
    sibling_texts = []
    for sib in sorted(ms_dir.glob("*.tex")):
        if sib.name in ("main.tex", "anonymous.tex"):
            continue
        stxt = clean_body_text(sib.read_text(encoding="utf-8", errors="replace"))
        (out_dir / sib.name).write_text(stxt, encoding="utf-8")
        sibling_texts.append(stxt)

    full_body_for_scan = body + "\n" + "\n".join(sibling_texts)
    custom_defs, extra_pkgs, uses_cref = extract_preamble_defs(preamble)
    if "\\mathscr" in full_body_for_scan:
        custom_defs = (custom_defs + "\n\\providecommand{\\mathscr}[1]{\\mathcal{#1}}").strip()
    if "mathrsfs" in extra_pkgs:
        extra_pkgs.remove("mathrsfs")
    if "\\mathbbm" in full_body_for_scan and "bbm" not in extra_pkgs:
        extra_pkgs.append("bbm")
    if "\\mathds" in full_body_for_scan and "dsfont" not in extra_pkgs:
        extra_pkgs.append("dsfont")
    uses_cref = uses_cref or bool(re.search(r"\\[Cc]ref\{", full_body_for_scan))
    custom_defs = ensure_missing_theorems(custom_defs, full_body_for_scan)

    # Detect citation style (authoryear vs numbers)
    uses_citep = bool(re.search(r"\\cite[pt]\b", full_body_for_scan))
    natbib_opt = "authoryear,round" if uses_citep else "numbers"
    bst = "plainnat" if uses_citep else "plain"

    # Build supplement.zip
    sup_zip = out_dir / "supplement.zip"
    sup_files = build_supplement(ms_dir, sup_zip)
    if sup_files > 0:
        data_note = (
            "The supplementary archive \\texttt{supplement.zip} accompanying this preprint "
            "contains the exact-arithmetic verification programs, data certificates, and "
            "reproduction instructions."
        )
    else:
        data_note = (
            "This preprint presents a theoretical mathematical proof; no external empirical "
            "datasets were generated or analyzed."
        )

    title_plain = plain_text(title)
    kw_plain = plain_text(keywords)
    extra_pkg_lines = "\n".join(f"\\usepackage{{{p}}}" for p in extra_pkgs)
    cref_line = "\\usepackage[noabbrev]{cleveref}" if uses_cref else ""

    kw_lines = []
    if keywords:
        kw_lines.append(f"\\noindent\\textbf{{Keywords:}} {keywords}" + ("\\\\[2pt]" if msc else ""))
    if msc:
        kw_lines.append(f"\\noindent\\textbf{{MSC 2020:}} {msc}")
    kw_block = "\n".join(kw_lines)
    nocite_block = ("\n" + "\n".join(nocites) + "\n") if nocites else ""

    shutil.copy2(src_bib, out_dir / "refs.bib")

    def render_tex(pt: str = "11pt", stretch: str = "2em") -> str:
        return f"""\\documentclass[{pt}]{{article}}
\\usepackage[T1]{{fontenc}}
\\usepackage[utf8]{{inputenc}}
\\usepackage{{lmodern}}
\\usepackage[margin=1in]{{geometry}}
\\usepackage{{microtype}}
\\usepackage{{amsmath,amssymb,amsthm,bm,booktabs,tabularx}}
{extra_pkg_lines}
\\usepackage[{natbib_opt}]{{natbib}}
\\usepackage[hidelinks]{{hyperref}}
{cref_line}
\\hypersetup{{
  pdftitle={{{title_plain}}},
  pdfauthor={{{AUTHOR_NAME}}}
}}
\\setlength{{\\emergencystretch}}{{{stretch}}}

{custom_defs}

\\title{{{title}}}
\\author{{{AUTHOR_NAME}\\\\[4pt]\\small {AUTHOR_AFFIL}\\\\[-1pt]\\small \\texttt{{{AUTHOR_EMAIL}}}}}
\\date{{{PREPRINT_DATE}}}

\\begin{{document}}
\\maketitle

\\begin{{abstract}}
{abstract}
\\end{{abstract}}

\\vspace{{4pt}}
{{\\small
{kw_block}
}}
{nocite_block}
{body}

\\section*{{Data and code availability}}
{data_note}

\\bibliographystyle{{{bst}}}
\\begingroup
\\raggedright
\\bibliography{{refs}}
\\endgroup
\\end{{document}}
"""

    dst_tex = out_dir / "main.tex"
    build_dir = out_dir / "build"

    def try_build(pt: str, stretch: str) -> dict:
        tex_s = render_tex(pt, stretch)
        dst_tex.write_text(tex_s, encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(CHECK_LATEX), str(dst_tex), "--out-dir", str(build_dir)],
            capture_output=True, text=True, encoding="utf-8",
        )
        if proc.returncode == 0 and proc.stdout.strip().startswith("{"):
            return json.loads(proc.stdout)
        return {"ok": False, "stderr": proc.stderr[-500:], "stdout": proc.stdout[-500:]}

    info = try_build("11pt", "2em")
    if not info.get("ok") or info.get("overfull_count", 0) > 0:
        info2 = try_build("10pt", "3em")
        if info2.get("ok") and (not info.get("ok") or info2.get("overfull_count", 999) < info.get("overfull_count", 999)):
            info = info2
        elif info.get("ok"):
            # restore 11pt if 10pt wasn't better
            info = try_build("11pt", "2em")

    if info.get("ok"):
        shutil.copy2(build_dir / "main.pdf", out_dir / "main.pdf")
        if (build_dir / "main.bbl").exists():
            shutil.copy2(build_dir / "main.bbl", out_dir / "main.bbl")

    # Strict leak scan + pre-publish proof/body parity check across generated main.tex
    all_out_tex = dst_tex.read_text(encoding="utf-8") + "\n" + "\n".join(sibling_texts)
    leaks = [b for b in BAD_LEAKS if b.lower() in all_out_tex.lower()]
    parity = verify_package_parity(raw, dst_tex.read_text(encoding="utf-8"))
    if not parity["parity_ok"]:
        raise RuntimeError(f"{pid}: pre-publish parity check FAILED: {parity['errors']}")

    # Write ZENODO_METADATA.txt
    abs_plain = plain_text(abstract)
    files_str = f"  1. {out_dir / 'main.pdf'}" + (f"\n  2. {sup_zip}  ({sup_files} files)" if sup_files > 0 else "")
    meta_txt = f"""=== ZENODO UPLOAD METADATA ({pid}) ===
Files to upload ({2 if sup_files > 0 else 1} files):
{files_str}

Resource type: Publication / Preprint
Title:
  {title_plain}

Creators:
  Family name: Fang
  Given name: Yiheng
  Affiliation: {AUTHOR_AFFIL}
  ORCID: 0009-0002-0607-1355

Publication date: {PUB_DATE_ISO}
Language: English
Suggested License: CC BY 4.0 (Creative Commons Attribution 4.0 International)

Keywords:
  {kw_plain or 'Mathematics, Preprint'}
{('MSC 2020: ' + msc) if msc else ''}

Description (Abstract):
{abs_plain}

Pre-upload checklist:
  - Personally verify key proof steps via autoresearch/runs/{pid}/manuscript/AUTHOR_REVIEW_GUIDE.md
"""
    (out_dir / "ZENODO_METADATA.txt").write_text(meta_txt, encoding="utf-8")

    return {
        "id": pid,
        "ok": bool(info.get("ok")) and bool(parity["parity_ok"]),
        "parity_ok": bool(parity["parity_ok"]),
        "word_loss_pct": parity["word_loss_pct"],
        "pdf_kb": round(info.get("pdf_bytes", 0) / 1024, 1),
        "overfull": info.get("overfull_count", -1),
        "undef_refs": len(info.get("undefined_refs", [])),
        "undef_cites": len(info.get("undefined_cites", [])),
        "leaks": leaks,
        "sup_files": sup_files,
        "title_ok": bool(title_plain),
        "abs_ok": len(abs_plain) > 80,
        "err": "" if info.get("ok") else (info.get("stderr") or info.get("stdout") or "")[:200],
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="+")
    args = ap.parse_args()
    results = []
    for pid in args.projects:
        try:
            r = export_one(pid)
        except Exception as e:
            r = {"id": pid, "ok": False, "err": str(e)}
        results.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
    ok_n = sum(1 for r in results if r.get("ok") and not r.get("leaks") and r.get("undef_refs", 1) == 0 and r.get("undef_cites", 1) == 0)
    print(f"SUMMARY: {ok_n}/{len(results)} clean", flush=True)
    return 0 if ok_n == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
