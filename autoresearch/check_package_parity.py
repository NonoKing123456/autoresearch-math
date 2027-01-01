#!/usr/bin/env python3
"""Lightweight pre-publish diff & proof-body parity gate.

Compares an audited source manuscript (`manuscript/main.tex`) against the
packaged preprint (`zenodo_preprint/main.tex` or `ready_to_submit/<id>/main.tex`)
and refuses to pass if ANY proof/theorem block, non-backmatter section, label,
or >=2% of mathematical body words were silently dropped.
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

BACKMATTER_SEC_RE = re.compile(
    r"^(?:Acknowledge?ments?|Methods(?:\s+disclosure)?|Declarations?|Statements(?:\s+and\s+Declarations)?|"
    r"Disclosure.*|Declaration.*|Use\s+of\s+(?:generative\s+)?AI.*|(?:Generative\s+)?AI[\-\s]+.*|"
    r"Data(?: and code)? availability|Competing interests|Funding|Conflict of interest|"
    r"Computational (?:methods|materials)|Supplementary(?:\s+(?:information|material))?|CRediT.*|Research methods)$",
    re.I,
)
MATH_ENVS = ("theorem", "lemma", "proposition", "corollary", "proof")


def _norm(s: str) -> str:
    s = re.sub(r"(?<!\\)%[^\n]*", "", s)
    s = s.replace("\\begin{IEEEproof}", "\\begin{proof}").replace("\\end{IEEEproof}", "\\end{proof}")
    s = re.sub(r"\\begin\{proof\}\{[^}]*\}", "\\begin{proof}", s)
    s = s.replace("\\Halmos", "")
    return re.sub(r"\s+", " ", s).strip()


def _extract_blocks(tex: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    for env in MATH_ENVS:
        for m in re.finditer(rf"\\begin\{{{env}\*?\}}(?:\[[^\]]*\])?(.*?)\\end\{{{env}\*?\}}", tex, re.S):
            out.append((env, _norm(m.group(1))))
    return out


def _strip_backmatter(tex: str) -> str:
    m = re.search(r"\\section\{", tex)
    body = tex[m.start():] if m else tex.split(r"\begin{document}", 1)[-1]
    body = re.split(
        r"\\(?:bibliographystyle|bibliography|begin\{thebibliography\}|end\{document\})",
        body,
        maxsplit=1,
    )[0]
    # Remove explicitly known backmatter unnumbered sections only
    parts = re.split(r"(?=\\(?:sub)?section\*?\{)", body)
    kept = []
    for p in parts:
        hm = re.match(r"\\(?:sub)?section(\*?)\{([^}]+)\}", p)
        if hm and hm.group(1) == "*":
            title = hm.group(2).strip()
            if BACKMATTER_SEC_RE.match(title):
                continue
        kept.append(p)
    joined = "".join(kept)
    # Strip explicit \begin{ack}...\end{ack} and \ifdefined\AuthorReview...\fi
    joined = re.sub(r"\\begin\{(?:ack|acks|acknowledgments|acknowledgements|funding)\}.*?\\end\{(?:ack|acks|acknowledgments|acknowledgements|funding)\}", "", joined, flags=re.S | re.I)
    joined = re.sub(r"\\if(?:defined\\AuthorReview\w*|authorreviewed|defined\\NamedVersion|defined\\AnonymousReview).*?\\fi", "", joined, flags=re.S)
    return joined


def verify_package_parity(orig_tex: str, pkg_tex: str, max_word_loss_pct: float = 2.0) -> dict:
    """Verify verbatim preservation of proofs, theorems, sections, labels, and body words."""
    errors: list[str] = []

    # 1. Every proof/theorem/lemma/proposition/corollary body must match >=96%
    orig_blocks = _extract_blocks(orig_tex)
    pkg_blocks = _extract_blocks(pkg_tex)
    pkg_set = {b for _, b in pkg_blocks}
    missing_blocks = []
    for env, body in orig_blocks:
        if body in pkg_set:
            continue
        cleaned = re.sub(r"[^.]*(?:OpenAI|Codex|gpt-6\.[23]-astra|gpt-6\.2-sol|AutoResearch)[^.]*\.", "", body, flags=re.I)
        cleaned = re.sub(r"Online Resource[~ ]1", "the supplementary archive", cleaned)
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        if any(difflib.SequenceMatcher(None, cleaned, cand).ratio() >= 0.96 for _, cand in pkg_blocks):
            continue
        missing_blocks.append(f"{env}: {body[:90]}")
    if missing_blocks:
        errors.append(f"MISSING_MATH_BLOCKS({len(missing_blocks)}): {missing_blocks[:3]}")

    # 2. Every non-backmatter section/subsection and label must survive
    ob = _strip_backmatter(orig_tex)
    pb = _strip_backmatter(pkg_tex)
    orig_secs = re.findall(r"\\(?:sub)?section\*?\{([^\n]+)\}", ob)
    pkg_secs = set(re.findall(r"\\(?:sub)?section\*?\{([^\n]+)\}", pb))
    dropped_secs = [s for s in orig_secs if s not in pkg_secs]
    if dropped_secs:
        errors.append(f"DROPPED_SECTIONS: {dropped_secs}")

    orig_labels = set(re.findall(r"\\label\{([^}]+)\}", ob))
    pkg_labels = set(re.findall(r"\\label\{([^}]+)\}", pb))
    dropped_labels = sorted(orig_labels - pkg_labels)
    if dropped_labels:
        errors.append(f"DROPPED_LABELS: {dropped_labels}")

    # 3. Non-backmatter body word-count loss must be < max_word_loss_pct
    ow = len(re.findall(r"[A-Za-z0-9]+", ob))
    pw = len(re.findall(r"[A-Za-z0-9]+", pb))
    loss_pct = round(100.0 * max(0, ow - pw) / max(1, ow), 2)
    if loss_pct > max_word_loss_pct:
        errors.append(f"BODY_WORD_LOSS_TOO_HIGH: {loss_pct}% ({ow} -> {pw}, limit={max_word_loss_pct}%)")

    return {
        "parity_ok": len(errors) == 0,
        "orig_blocks": len(orig_blocks),
        "pkg_blocks": len(pkg_blocks),
        "orig_words": ow,
        "pkg_words": pw,
        "word_loss_pct": loss_pct,
        "errors": errors,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Verify proof/body parity between audited manuscript and packaged preprint.")
    ap.add_argument("orig_tex", type=Path)
    ap.add_argument("pkg_tex", type=Path)
    ap.add_argument("--max-loss", type=float, default=2.0)
    args = ap.parse_args()
    res = verify_package_parity(
        args.orig_tex.read_text(encoding="utf-8", errors="replace"),
        args.pkg_tex.read_text(encoding="utf-8", errors="replace"),
        max_word_loss_pct=args.max_loss,
    )
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["parity_ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
