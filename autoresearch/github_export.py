"""Explicit local public export of a cleared G4 paper. Never stages or publishes."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.parse import quote, unquote, urlsplit

if __package__:
    from . import stress_release
else:
    import stress_release

CHECKLIST = "STRESS_TESTS.md"
SIGNOFF = "stress-review.md"


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _links(data: bytes, allowed: set[str]):
    """Check inline and reference-style Markdown destinations against exported files."""
    text = data.decode("utf-8")
    destinations = re.findall(r'\]\(\s*(<[^>]+>|[^\s)]*)', text)
    destinations += re.findall(r'^\s*\[[^\]]+\]:\s*(<[^>]+>|\S+)', text, re.M)
    destinations += re.findall(r'''(?:href|src)\s*=\s*["']([^"']+)["']''', text, re.I)
    for raw in destinations:
        url = urlsplit(raw.strip("<>"))
        if url.scheme in ("http", "https") and url.netloc:
            continue
        path = unquote(url.path)
        if not path and url.fragment and not url.netloc and not url.scheme:
            continue
        if url.scheme or url.netloc or path.removeprefix("./") not in allowed:
            raise ValueError(f"Unresolved or unsafe export link: {raw}")


def _read(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or linked file: {path}")
    return path.read_bytes()


def _collect(ar, p, reviewer):
    if ar.current_gate(p) is not None or p.get("stage") != "READY_FOR_AUTHOR":
        raise ValueError("GitHub export requires READY_FOR_AUTHOR and all gates passed")
    stale = ar.lineage.stale(ar, p)
    if stale:
        raise ValueError(f"Stale {stale} evidence. Re-run the existing gate workflow.")
    for gate in ("G2", "G4"):
        failures = [msg for ok, msg in ar.requirements(p, gate, build=False) if not ok]
        if failures:
            raise ValueError(f"{gate} evidence failed: " + "; ".join(failures))
    d = ar.rundir(p["id"])
    tex = ar.manuscript_tex(p)
    manifest_bytes = _read(d / ar.bundle_evidence.BUNDLE_EVIDENCE)
    manifest = json.loads(manifest_bytes)
    source = _read(tex)
    source_hash = _digest(source)
    red_hash = _digest(_read(d / "redteam.json"))
    inputs = manifest["inputs"]
    if inputs["files"].get(tex.name) != source_hash or inputs["reports"].get("redteam.json") != red_hash:
        raise ValueError("Source or red-team bytes differ from the reviewed bundle")
    checklist = _read(tex.parent / CHECKLIST)
    stress_release.validate_checklist(checklist, source_hash, red_hash)
    review = _read(tex.parent / SIGNOFF)
    # Bind the exact G4 upload, including PDF, included chapters, extras and supplements.
    agent = stress_release.validate_review(review, _digest(checklist), source_hash, _digest(manifest_bytes))
    auditors, authors = set(), set()
    for role, record in p.get("last_runs", {}).items():
        if role in ("verify", "redteam", "redteam2"):
            if record.get("failed") or not record.get("run_id"):
                continue
            group = auditors
        elif role == "draft" or role.split(":")[0] == "prove":
            group = authors
        else:
            continue
        group.update(record[key] for key in ("run_id", "agent") if record.get(key))
    if agent != reviewer or agent not in auditors or agent.casefold() in {x.casefold() for x in authors}:
        raise ValueError("Reviewer must match a current independent verify or red-team run ID or agent")
    pdf_name = tex.with_suffix(".pdf").name
    pdf = _read(d / "upload" / pdf_name)
    if _digest(pdf) != manifest["files"].get(pdf_name) or not pdf.startswith(b"%PDF-"):
        raise ValueError("Expected the reviewed PDF from the G4 upload")
    # Multi-file manuscripts may contain private material outside the main text.
    # Do not traverse or publish the manuscript directory, upload tree or ZIP.
    files = {pdf_name: pdf, CHECKLIST: checklist}
    if set(inputs["files"]) == {tex.name} and not stress_release.PRIVATE.search(source.decode()):
        files[tex.name] = source
    links = [f"- [Paper]({quote(pdf_name)})", f"- [Stress tests]({CHECKLIST})"]
    if tex.name in files:
        links.append(f"- [TeX source]({quote(tex.name)})")
    files["README.md"] = ("# Research paper\n\n" + "\n".join(links) + "\n").encode()
    for name in ("README.md", CHECKLIST):
        _links(files[name], set(files))
    return files


def export(ar, project: str, out: Path, reviewer: str):
    """Revalidate under the registry lock and atomically expose a new directory."""
    out = Path(out).absolute()
    with ar.reg_lock():
        p = ar.get(ar.load_reg(), project)
        if out.exists() or out.is_symlink():
            raise ValueError("Choose a new, unused export directory")
        if any(out.resolve().is_relative_to(folder.resolve())
               for folder in (ar.rundir(project), ar.manuscript_tex(p).parent)):
            raise ValueError("Keep exports outside the project run and manuscript directories")
        files = _collect(ar, p, reviewer)
        out.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=out.parent) as root:
            staged = Path(root) / "package"
            staged.mkdir()
            for name, data in files.items():
                (staged / name).write_bytes(data)
            if _collect(ar, p, reviewer) != files:
                raise ValueError("Inputs changed during export")
            if out.exists() or out.is_symlink():
                raise ValueError("Destination appeared during export")
            staged.rename(out)
    return {"project": project, "directory": str(out),
            "files": {name: _digest(data) for name, data in files.items()}}
