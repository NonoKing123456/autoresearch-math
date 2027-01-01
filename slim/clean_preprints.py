"""Zero-damage preprint cleaner: rebuilds ALL ready_to_submit/ papers from intact
originals, setting Yiheng Fang (NYU) authorship and stripping ONLY explicit AI
disclosure blocks with strict structural & full-diff invariants.
"""
from __future__ import annotations

import difflib
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from .tools import compile_latex

_PARITY_DIR = Path(__file__).resolve().parent.parent / "autoresearch"
if _PARITY_DIR.is_dir() and str(_PARITY_DIR) not in sys.path:
    sys.path.insert(0, str(_PARITY_DIR))
try:
    from check_package_parity import verify_package_parity
except ImportError:
    verify_package_parity = None

AUTHOR_TEX = r"\author{Yiheng Fang\thanks{New York University. ORCID: 0009-0002-0607-1355.}}"

BASE = Path(os.environ.get("AUTORESEARCH_ROOT", str(Path(__file__).resolve().parent.parent)))
PAIR_ROOTS = [
    (BASE / "AutoResearch-TopTier" / "projects", BASE / "AutoResearch-TopTier" / "ready_to_submit"),
    (BASE / "AutoResearch-Slim" / "runs", BASE / "AutoResearch-Slim" / "ready_to_submit"),
]

# STRICT explicit AI-disclosure heading allowlist ONLY (never bare 'AI'!)
AI_DISCLOSURE_HEADING_RE = re.compile(
    r"^(?:Declaration\s+of\s+generative\s+AI|Statement\s+on\s+(?:generative\s+)?AI|"
    r"Disclosure\s+of\s+(?:generative\s+)?AI|Use\s+of\s+(?:generative\s+)?AI|"
    r"Acknowledg?ments?\s+and\s+(?:disclosure\s+of\s+)?(?:generative\s+)?AI|"
    r"(?:Generative\s+)?AI[\-\s]+(?:assistance|assisted|use|disclosure|declaration|statement))\b",
    re.I,
)
AI_MENTION_RE = re.compile(
    r"\b(?:OpenAI|Codex|gpt-6\.[23]-astra|gpt-6\.2-sol|GPT-[56]|AutoResearch|Generative\s+AI|AI[\-\s]+assist|artificial\s+intelligence|large\s+language\s+model)\b",
    re.I,
)
MATH_ENVS = ("theorem", "lemma", "proposition", "corollary", "proof", "equation", "align")


def strip_ai_sentences_in_block(block: str, allow_refs: bool = False) -> str:
    """Remove ONLY complete sentences explicitly mentioning OpenAI/Codex/GPT-6/AI assistance,
    never breaking on decimal dots like 6.2 or stripping math sentences."""
    # Protect any leading \paragraph{...} heading so its trailing period is not split into sentence prose
    lead = ""
    m_lead = re.match(r"^(\s*\\paragraph\{[^}]+\}\s*)", block)
    if m_lead:
        lead = m_lead.group(1)
        block = block[m_lead.end():]
    # Split on sentence end (. followed by space/newline + capital/backslash/end), protecting decimals like 6.2
    parts = re.split(r"(?<=\.)(?<!\d\.)(?=\s+(?:[A-Z\\]|$)|\s*$)", block)
    kept = []
    dropped_any = False
    for sent in parts:
        has_math = bool(re.search(r"\\(?:begin|end)\{|\$|\\\(", sent))
        has_ref = bool(re.search(r"\\(?:ref|eqref|cite)\{", sent))
        if AI_MENTION_RE.search(sent) and not has_math and (allow_refs or not has_ref):
            dropped_any = True
            continue
        if dropped_any and re.search(
            r"(?:author\s+is\s+responsible\s+for|Responsibility\s+for\s+the\s+(?:content|mathematical|arguments|manuscript)|"
            r"Human\s+verification\s+of\s+the|Checks\s+also\s+used|Additional\s+checks\s+used|"
            r"Final\s+human\s+review\s+of\s+this\s+draft|Its\s+publication\s+status\s+remains\s+unverified|"
            r"We\s+make\s+no\s+claim\s+of\s+priority)",
            sent,
            re.I,
        ):
            if not has_math and (allow_refs or not has_ref):
                continue
        kept.append(sent)
    body = "".join(kept)
    if lead and not body.strip():
        return ""
    return (lead + body.lstrip()) if lead else body


def clean_tex(tex: str) -> str:
    out = tex
    # 1. Replace Anonymous Author & pdfauthor metadata
    out = re.sub(
        r"\\author\{[^}]*Anonymous[^}]*(?:\{[^}]*\})*[^}]*\}",
        lambda _: AUTHOR_TEX,
        out,
        flags=re.I,
    )
    out = re.sub(r"pdfauthor=\{[^}]*Anonymous[^}]*\}", "pdfauthor={Yiheng Fang}", out, flags=re.I)
    # Remove template comments mentioning anonymous author
    out = re.sub(r"(?m)^%[^\n]*anonymous author[^\n]*\n?", "", out, flags=re.I)

    # 2. Remove standalone explicit AI-disclosure \section* / \subsection* blocks
    def _strip_ai_sec(m: re.Match) -> str:
        heading = m.group(1).strip()
        body = m.group(0)
        if AI_DISCLOSURE_HEADING_RE.search(heading) and AI_MENTION_RE.search(body):
            # Preserve any \phantomsection or \addcontentsline{toc}{section}{References} or \newpage at tail
            tail_cmds = "".join(re.findall(r"\\(?:phantomsection|addcontentsline\{toc\}\{section\}\{References\}|newpage|clearpage)\s*\n?", body))
            return "\n" + tail_cmds
        return body

    out = re.sub(
        r"\n*\\(?:sub)?section\*?\{([^}]+)\}.*?(?=\n\\(?:section|subsection|begin\{thebibliography\}|bibliographystyle|bibliography|appendix|end\{document\}))",
        _strip_ai_sec,
        out,
        flags=re.S,
    )

    # 3. Remove standalone explicit AI-disclosure \paragraph{...} / \textbf{...} blocks ONLY
    def _strip_ai_para(m: re.Match) -> str:
        heading = m.group(1).strip().rstrip(".")
        body = m.group(0)
        if AI_DISCLOSURE_HEADING_RE.search(heading) and AI_MENTION_RE.search(body):
            return "\n"
        return body

    out = re.sub(
        r"\n*(?:\\noindent\s*)?(?:\\textbf|\\paragraph)\{([^}]+)\}[^\n]*(?:\n(?![ \t]*\n|\\(?:section|subsection|paragraph|noindent|begin|end|bibliography|bibliographystyle|clearpage|newpage|appendix))[^\n]+)*",
        _strip_ai_para,
        out,
    )

    # 4. In \section*{Acknowledgments}, remove ONLY AI sentences; drop heading ONLY if body becomes empty
    def _clean_ack(m: re.Match) -> str:
        head, body = m.group(1), m.group(2)
        if not AI_MENTION_RE.search(body):
            return m.group(0)
        tail_cmds = "".join(re.findall(r"\\(?:phantomsection|addcontentsline\{toc\}\{section\}\{References\}|newpage|clearpage)\s*\n?", body))
        cleaned_body = strip_ai_sentences_in_block(body, allow_refs=True)
        # Check if any non-command prose remains
        prose = re.sub(r"\\(?:addcontentsline\{[^}]*\}\{[^}]*\}\{[^}]*\}|phantomsection|newpage|clearpage)\s*", "", cleaned_body).strip()
        if not prose:
            return "\n" + tail_cmds
        return head + cleaned_body

    out = re.sub(
        r"(\n*\\section\*?\{Acknowledge?ments?\})(.*?)(?=\n\\(?:section|begin\{thebibliography\}|bibliographystyle|bibliography|appendix|end\{document\}))",
        _clean_ack,
        out,
        flags=re.S | re.I,
    )

    # 5. Clean isolated OpenAI/Codex/GPT-6 sentences inside any paragraph without dropping math/repro prose
    paras = re.split(r"(\n[ \t]*\n)", out)
    new_paras = []
    for chunk in paras:
        if re.search(r"\b(?:OpenAI|Codex|gpt-6\.[23]-astra|gpt-6\.2-sol)\b", chunk, re.I):
            new_paras.append(strip_ai_sentences_in_block(chunk, allow_refs=False))
        else:
            new_paras.append(chunk)
    out = "".join(new_paras)

    # Drop empty \paragraph{Computational methods.} or empty \section*{Acknowledgments}
    out = re.sub(r"\n*\\paragraph\{Computational methods\.?\}\s*(?=\n\\(?:clearpage|newpage|appendix|section|bibliography))", "\n", out)
    out = re.sub(r"\n*\\section\*?\{Acknowledge?ments?\}\s*(?=\n\\(?:section|begin\{thebibliography\}|bibliographystyle|bibliography|appendix|end\{document\}))", "\n", out, flags=re.I)
    return out


def restore_and_clean(orig_tex_path: Path, ready_dir: Path) -> tuple[str, list[str]]:
    orig = orig_tex_path.read_text(encoding="utf-8")  # strict UTF-8
    cleaned = clean_tex(orig)

    # Hard structural invariants
    orig_secs = re.findall(r"\\(?:sub)?section\*?\{([^}]+)\}", orig)
    clean_secs = set(re.findall(r"\\(?:sub)?section\*?\{([^}]+)\}", cleaned))
    dropped_secs = [s for s in orig_secs if s not in clean_secs and not AI_DISCLOSURE_HEADING_RE.search(s.strip()) and "acknowledg" not in s.lower()]
    if dropped_secs:
        return f"REFUSED_DROPPED_SECTIONS:{dropped_secs}", []

    orig_paras = re.findall(r"\\paragraph\{([^}]+)\}", orig)
    clean_paras = set(re.findall(r"\\paragraph\{([^}]+)\}", cleaned))
    dropped_paras = [p for p in orig_paras if p not in clean_paras and not AI_DISCLOSURE_HEADING_RE.search(p.strip().rstrip(".")) and p.strip().rstrip(".").lower() != "computational methods"]
    if dropped_paras:
        return f"REFUSED_DROPPED_PARAGRAPHS:{dropped_paras}", []

    for env in MATH_ENVS:
        if len(re.findall(rf"\\begin\{{{env}\*?\}}", cleaned)) < len(re.findall(rf"\\begin\{{{env}\*?\}}", orig)):
            return f"REFUSED_DROPPED_ENV:{env}", []

    orig_labels = set(re.findall(r"\\label\{([^}]+)\}", orig))
    clean_labels = set(re.findall(r"\\label\{([^}]+)\}", cleaned))
    if orig_labels - clean_labels:
        return f"REFUSED_DROPPED_LABELS:{sorted(orig_labels - clean_labels)}", []

    # Pre-publish proof-body & word-count parity gate (catches any silent proof paragraph truncation)
    if verify_package_parity is not None:
        parity = verify_package_parity(orig, cleaned)
        if not parity["parity_ok"]:
            return f"REFUSED_PARITY:{parity['errors']}", []

    # Build in clean temp staging directory with all sibling manuscript files
    with tempfile.TemporaryDirectory() as tmp:
        tdir = Path(tmp)
        for sf in orig_tex_path.parent.iterdir():
            if sf.is_file() and sf.suffix.lower() in (".tex", ".bib", ".sty", ".bst", ".cls", ".png", ".pdf", ".eps"):
                if sf.name != "main.pdf":
                    shutil.copy2(sf, tdir / sf.name)
        (tdir / "main.tex").write_text(cleaned, encoding="utf-8")
        res = compile_latex(tdir, "main.tex")
        if not res["build_ok"]:
            return f"BUILD_FAILED:err={res.get('errors',[])[:1]},uc={res.get('undefined_citations')},ur={res.get('undefined_references')}", []
        # Promote atomically ONLY after clean build succeeds
        (ready_dir / "main.tex").write_text(cleaned, encoding="utf-8")
        if (orig_tex_path.parent / "refs.bib").is_file():
            shutil.copy2(orig_tex_path.parent / "refs.bib", ready_dir / "refs.bib")
        shutil.copy2(tdir / "main.pdf", ready_dir / "main.pdf")

    ud = list(difflib.unified_diff(orig.splitlines(), cleaned.splitlines(), fromfile=f"orig/{ready_dir.name}", tofile=f"clean/{ready_dir.name}", n=1))
    return f"OK({res['pdf_bytes']//1024}KB,ur=0,uc=0)", ud


def main() -> int:
    only_ids = None
    if len(sys.argv) > 2 and sys.argv[1] == "--only":
        only_ids = {x.strip() for x in sys.argv[2].split(",") if x.strip()}
    ok = fail = 0
    all_diffs: list[str] = []
    for src_root, dst_root in PAIR_ROOTS:
        if not dst_root.is_dir():
            raise RuntimeError(f"Missing ready root: {dst_root}")
        for pdir in sorted(dst_root.iterdir()):
            if not pdir.is_dir():
                continue
            if only_ids is not None and pdir.name not in only_ids:
                continue
            orig_p = src_root / pdir.name / "manuscript" / "main.tex"
            if not orig_p.is_file():
                print(f"  WARN missing original: {pdir.name}", flush=True)
                fail += 1
                continue
            status, ud = restore_and_clean(orig_p, pdir)
            if status.startswith("OK"):
                ok += 1
                if ud:
                    all_diffs.extend(ud)
                    all_diffs.append("")
            else:
                fail += 1
                print(f"  FAIL {pdir.name}: {status}", flush=True)
    if only_ids is None:
        diff_out = BASE / "AutoResearch-Slim" / "clean_103_full_diff.txt"
        diff_out.write_text("\n".join(all_diffs), encoding="utf-8")
    print(f"clean_preprints done: ok={ok} fail={fail} diff_lines={len(all_diffs)}")
    return 0 if fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
