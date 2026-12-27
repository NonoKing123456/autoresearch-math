#!/usr/bin/env python3
"""Deterministic LaTeX builder using verified local TinyTeX pdflatex.

Compiles a .tex file in a clean build directory (3 passes + bibtex if needed)
and reports warnings, undefined references, and overfull boxes as JSON.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_TEXBIN = Path(os.environ["TEXBIN"]) if os.environ.get("TEXBIN") else None
PDFLATEX = (_TEXBIN / "pdflatex") if _TEXBIN else Path(shutil.which("pdflatex") or "pdflatex")
BIBTEX = (_TEXBIN / "bibtex") if _TEXBIN else Path(shutil.which("bibtex") or "bibtex")


def main() -> int:
    ap = argparse.ArgumentParser(description="Compile LaTeX cleanly with local TinyTeX.")
    ap.add_argument("tex_file", help="Path to main .tex file")
    ap.add_argument("--out-dir", help="Build directory (default: <tex_dir>/build_v2)")
    args = ap.parse_args()

    if not (PDFLATEX.exists() or shutil.which(str(PDFLATEX))):
        raise FileNotFoundError("pdflatex not found on PATH (install TeX Live / TinyTeX or set TEXBIN)")

    tex_path = Path(args.tex_file).resolve()
    out_dir = Path(args.out_dir).resolve() if args.out_dir else tex_path.parent / "build_v2"
    out_dir.mkdir(parents=True, exist_ok=True)
    for suffix in (".aux", ".bbl", ".blg", ".fls", ".log", ".out", ".pag", ".pdf", ".toc"):
        (out_dir / (tex_path.stem + suffix)).unlink(missing_ok=True)

    cmd = [
        str(PDFLATEX),
        "-no-shell-escape",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-recorder",
        f"-output-directory={out_dir}",
        tex_path.name,
    ]
    env = dict(os.environ)
    # Both the manuscript and its upload copy can use a sibling TeX tree.
    texmf = tex_path.parent.parent / "texmf"
    if texmf.is_dir():
        # Kpathsea expands TEXMFAUXTREES as a comma-terminated list in TEXMF.
        aux_trees = env.get("TEXMFAUXTREES", "").rstrip(",")
        env["TEXMFAUXTREES"] = f"{{{texmf.as_posix()}}}," + (f"{aux_trees}," if aux_trees else "")
    sep = os.pathsep
    for var in ("BIBINPUTS", "BSTINPUTS", "TEXINPUTS"):
        env[var] = str(tex_path.parent) + sep + env.get(var, "")
    log_text = ""
    fls = out_dir / (tex_path.stem + ".fls")
    recorded = {}
    for i in range(3):
        proc = subprocess.run(cmd, cwd=str(tex_path.parent), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if proc.returncode != 0:
            print(json.dumps({"ok": False, "pass": i + 1, "returncode": proc.returncode, "tail": proc.stdout[-1500:]}, indent=2))
            return proc.returncode
        # The recorder truncates its log every pass. Keep first-pass-only inputs too.
        recorded.update(dict.fromkeys(fls.read_text(encoding="utf-8", errors="replace").splitlines()))
        if i == 0:
            aux = out_dir / (tex_path.stem + ".aux")
            aux_text = aux.read_text(encoding="utf-8", errors="replace") if aux.is_file() else ""
            names = [name.strip() for row in re.findall(r"\\bibdata\{([^}]+)\}", aux_text)
                     for name in row.split(",")]
            databases = [tex_path.parent / (n if n.endswith(".bib") else n + ".bib") for n in names]
            # A hand-supplied .bbl may intentionally have no .bib sources.
            if databases and (any(f.is_file() for f in databases) or not tex_path.with_suffix(".bbl").is_file()):
                if not all(f.is_file() and f.resolve().is_relative_to(tex_path.parent) for f in databases):
                    print(json.dumps({"ok": False, "step": "bibtex", "error": "missing or external bibliography"}))
                    return 1
                for name in re.findall(r"\\bibstyle\{([^}]+)\}", aux_text):
                    style = tex_path.parent / (name + ".bst")
                    if not style.resolve().is_relative_to(tex_path.parent):
                        print(json.dumps({"ok": False, "step": "bibtex", "error": "external bibliography style"}))
                        return 1
                if not (BIBTEX.exists() or shutil.which(str(BIBTEX))):
                    print(json.dumps({"ok": False, "step": "bibtex", "error": "bibtex is required"}))
                    return 1
                bib = subprocess.run([str(BIBTEX), aux.name], cwd=str(out_dir), env=env,
                                     capture_output=True, text=True, encoding="utf-8", errors="replace")
                if bib.returncode != 0:
                    print(json.dumps({"ok": False, "step": "bibtex", "returncode": bib.returncode,
                                      "tail": (bib.stdout + bib.stderr)[-1500:]}, indent=2))
                    return bib.returncode

    fls.write_text("\n".join(recorded) + "\n", encoding="utf-8")
    log_file = out_dir / (tex_path.stem + ".log")
    if log_file.exists():
        log_text = log_file.read_text(encoding="utf-8", errors="replace")

    overfull = re.findall(r"Overfull \\[hv]box.*", log_text)
    undef_ref = re.findall(r"(?:LaTeX|Package \S+) Warning: .*undefined reference[^\n]*"
                           r"|(?:LaTeX|Package \S+) Warning: Reference [^\n]*undefined[^\n]*", log_text)
    undef_cite = re.findall(r"(?:LaTeX|Package \S+) Warning: .*undefined citation[^\n]*"
                            r"|(?:LaTeX|Package \S+) Warning: Citation [^\n]*undefined[^\n]*", log_text)
    pdf_path = out_dir / (tex_path.stem + ".pdf")

    duplicate = re.findall(r"(?:LaTeX|Package \S+) Warning: .*multiply[- ]defined[^\n]*", log_text, re.I)
    ok = pdf_path.exists() and not undef_ref and not undef_cite and not duplicate
    print(
        json.dumps(
            {
                "ok": ok,
                "pdf": str(pdf_path),
                "pdf_bytes": pdf_path.stat().st_size if pdf_path.exists() else 0,
                "overfull_count": len(overfull),
                "overfull_sample": overfull[:5],
                "undefined_refs": undef_ref[:10],
                "undefined_cites": undef_cite[:10],
                "duplicate_labels": duplicate[:10],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
