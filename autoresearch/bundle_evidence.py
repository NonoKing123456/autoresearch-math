"""Content-based evidence for post-draft review and the exact Gate 4 upload."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unicodedata
import uuid
import zipfile
import zlib

if __package__:
    from . import evidence, policy_review
else:
    import evidence, policy_review

DRAFT = "draft_report.json"
DRAFT_EVIDENCE = "draft_evidence.json"
REVIEW = "referee_post_draft.json"
REVIEW_EVIDENCE = "referee_post_draft_evidence.json"
BUNDLE_EVIDENCE = "bundle_evidence.json"


def _internal(ar, path):
    name = path.name.lower()
    return (name in {cfg["out"].lower() for cfg in ar.ROLES.values()}
            or name in {"registry.json", "scout_candidate.json", "history.jsonl", "attest_g2a.json",
                        "policy_review.json", "literature_review.json", "priority_review.json",
                        "speed_validation.json", "paper_review.json", "precedent_report.json",
                        "bundle_report.json", BUNDLE_EVIDENCE, DRAFT_EVIDENCE, REVIEW_EVIDENCE}
            or name.endswith("_receipt.json")
            or any(re.search(pat, path.as_posix(), re.I) for pat in ar.INTERNAL_NAME_PATTERNS))


def uploadable(ar, path: Path) -> bool:
    """Use the same selection for the packer and the reviewed source manifest."""
    if any(part in ("build", "build_v2", "__pycache__") or part.startswith(".")
           for part in path.parts):
        return False
    name = path.as_posix()
    if _internal(ar, path):
        return False
    suffix = path.suffix.lower()
    if path.parts[0].lower() == "supplement":
        if suffix in {".md", ".c", ".h", ".hpp", ".m", ".jl", ".r", ".ipynb", ".zip", ".npy", ".npz", ".h5", ".hdf5", ".parquet", ".mat", ".sage", ".rs"}:
            return True
    if name.lower().startswith("supplement") and suffix == ".zip":
        return True
    return suffix in ar.UPLOAD_EXT or suffix in {".def", ".clo", ".cfg", ".ltx", ".tikz", ".pgf", ".dat", ".inc"}


def _digest(stream) -> str:
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(chunk)
    return h.hexdigest()


def _sha(path: Path) -> str:
    with path.open("rb") as stream:
        return _digest(stream)


def _read(ar, path: Path) -> dict:
    data = ar.read_json(path)
    if not isinstance(data, dict) or data.get("_unparseable"):
        raise ValueError(f"missing or invalid {path.name}")
    return data


def _write(path: Path, data: dict) -> None:
    tmp = path.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def _tree(root: Path) -> dict:
    return {f.relative_to(root).as_posix(): _sha(f) for f in sorted(root.rglob("*")) if f.is_file()}


def snapshot(ar, p, *, extras=None, tex=None) -> dict:
    """Identify review inputs by bytes, independently of mtimes and build products."""
    d = ar.rundir(p["id"])
    tex = tex or ar.manuscript_tex(p)
    proof = ar.proof_doc(p)
    if not proof or not proof.is_file() or not proof.read_bytes().strip():
        raise ValueError("missing proof note")
    if not tex.is_file():
        raise ValueError("missing manuscript")
    files = {}
    for f in sorted(tex.parent.rglob("*")):
        rel = f.relative_to(tex.parent)
        if (f.is_file() and rel.parts[0].lower() == "supplement" and not uploadable(ar, rel)
                and "__pycache__" not in rel.parts and f.suffix not in {".pyc", ".aux", ".log", ".out"}):
            raise ValueError(f"supplement would be omitted: {rel}. Package explicitly or remove from supplement.")
        if f.is_file() and f != tex.with_suffix(".pdf") and uploadable(ar, rel):
            files[rel.as_posix()] = _sha(f)
    if tex.name not in files:
        raise ValueError("main TeX file excluded from upload")
    if extras is None:
        manifest = d / BUNDLE_EVIDENCE
        extras = _read(ar, manifest).get("extras") if manifest.exists() else {}
    if not isinstance(extras, dict):
        raise ValueError("invalid bundle --extra list")
    for name, source in extras.items():
        if (not isinstance(source, str) or name != Path(source).name or name in files
                or name == tex.with_suffix(".pdf").name or _internal(ar, Path(name))):
            raise ValueError(f"invalid or duplicate bundle --extra: {name}")
        files[name] = _sha(ar.ROOT / source)

    # Bundling refreshes the generated trace, leaving the author's guide text intact.
    guide = (tex.parent / "AUTHOR_REVIEW_GUIDE.md").read_text(encoding="utf-8")
    guide = re.sub(re.escape(ar.TRACE_BEGIN) + ".*?" + re.escape(ar.TRACE_END), "", guide, flags=re.S)
    guide = "\n".join(line for line in guide.splitlines() if line.strip())
    if not any(not line.lstrip().startswith("#") and re.search(r"\w", line) for line in guide.splitlines()):
        raise ValueError("AUTHOR_REVIEW_GUIDE.md needs review instructions outside the generated scope trace")
    reports = ("scope_check.json", "calibration.json", "referee_report.json", "verify.json",
               "attest_G2A.json", "redteam.json", "redteam_b.json", DRAFT, DRAFT_EVIDENCE)
    cal = _read(ar, d / "calibration.json") if (d / "calibration.json").exists() else {}
    return {
        "project_id": p["id"], "main": ar.rel(tex), "proof_sha256": _sha(proof),
        "journal": cal.get("recommended_primary_venue") or p.get("target_venue"),
        "ai_policy": p.get("ai_policy"),
        "guide_sha256": hashlib.sha256(guide.encode()).hexdigest(),
        "reports": {name: _sha(d / name) for name in reports if (d / name).is_file()},
        "verification": {f.relative_to(d).as_posix(): _sha(f)
                         for f in sorted((d / "verify").rglob("*"))
                         if f.is_file() and "__pycache__" not in f.parts and f.suffix != ".pyc"},
        "files": files, "extras": extras,
    }


def draft_allowed(ar, p) -> bool:
    return policy_review.draft_allowed(ar, p)


def _journal_matches(ar, journal, name) -> bool:
    if not isinstance(journal, str) or not journal.strip() or not name.strip():
        return False
    if ar._norm_venue(journal) == ar._norm_venue(name):
        return True
    primary = evidence._venue(ar, journal)
    return bool(primary and evidence._venue(ar, name) == primary)


def _draft_inputs(inputs):
    # Extra files are added by the packer and checked by the referee. The draft
    # covers the manuscript tree as written, including all local supplements.
    return dict(inputs, extras={},
                files={k: v for k, v in inputs["files"].items() if k not in inputs["extras"]},
                reports={k: v for k, v in inputs["reports"].items() if k != DRAFT_EVIDENCE})


def _has_disclosure(text, generated):
    """Screen for a statement of tool use. The referee still checks wording and policy fit."""
    text = unicodedata.normalize("NFKC", text)
    text = " ".join(re.sub(r"-\s*\n\s*", "", text).split())
    tool = r"\b(?:AI|LLMs?|ChatGPT|GPT|Claude|Gemini|Copilot|artificial intelligence|language models?)\b|人工智能"
    action = (r"\b(?:used|using|employed|assisted|assistance|helped|consulted|generated|edited|drafted|"
              r"prepared|revised|translated|polished|proofread)\b|使用|辅助|协助|生成|润色")
    denial = (r"\b(?:no|never|without|not used|not use|didn['’]t use|wasn['’]t used|weren['’]t used)\b"
              r"|未使用|没有使用|未采用")
    for sentence in re.split(r"[.!?。！？;；]", text):
        if generated and re.search(denial, sentence, re.I):
            continue
        if re.search(tool, sentence, re.I) and re.search(action, sentence, re.I):
            return True
    return False


def _pdf_disclosure(pdf, generated):
    if not shutil.which("pdftotext"):
        raise ValueError("pdftotext is needed to verify the required AI disclosure")
    output = subprocess.run(["pdftotext", "-enc", "UTF-8", str(pdf), "-"], capture_output=True,
                            text=True, encoding="utf-8", errors="replace")
    if output.returncode or not _has_disclosure(output.stdout, generated):
        raise ValueError("required AI disclosure not found in the rendered PDF")


def _validate_draft(ar, p, inputs, report, *, generated):
    errors = evidence.report_errors(ar, p["id"], "draft", report)
    if errors:
        raise ValueError("invalid draft_report.json: " + "; ".join(errors))
    if report["citations_unverified"]:
        raise ValueError("draft_report.json must have no unverified citations")
    if not report["ai_disclosure_location"].strip():
        raise ValueError("draft_report.json must identify the disclosure location or state why it is inapplicable")
    if not report["build_ok"] or report["overfull_count"] != 0:
        raise ValueError("draft_report.json requires a clean build")
    if not _journal_matches(ar, inputs["journal"], report["target_journal"]):
        raise ValueError("draft_report.json target differs from primary venue")
    if (not str(inputs["ai_policy"]).strip().startswith(("ALLOWS_AI_DRAFT:", "AUTHOR_MUST_WRITE:"))
            or not policy_review.current(ar, p) or not report["ai_policy_source"].strip()
            or report["ai_policy_source"] != policy_review.source(ar, p)):
        raise ValueError("draft_report.json requires the current venue AI policy URL")
    tex = ar.manuscript_tex(p)
    if policy_review.disclosure_required(ar, p):
        location = " ".join(report["ai_disclosure_location"].split())
        if (not evidence._text(location) or re.search(
                r"\b(?:not applicable|not (?:required|needed)|no disclosure|n/?a|none|unknown|tbd|todo)\b"
                r"|不适用|无需|不需要|未披露", location, re.I)):
            raise ValueError("journal requires an AI disclosure and its actual location")
        sources = [tex.parent / name for name in inputs["files"]
                   if name.lower().endswith((".tex", ".ltx", ".inc")) and name not in inputs["extras"]]
        texts = (re.sub(r"(?<!\\)%[^\n]*", "", path.read_text(encoding="utf-8", errors="replace"))
                 for path in sources)
        if not any(_has_disclosure(text, generated) for text in texts):
            raise ValueError("required AI disclosure not found in manuscript source")
    for field, expected in (("main_tex", tex), ("author_guide", tex.parent / "AUTHOR_REVIEW_GUIDE.md")):
        name = Path(report[field])
        if not any((base / name).resolve() == expected.resolve()
                   for base in (tex.parent, ar.rundir(p["id"]), ar.ROOT)):
            raise ValueError(f"draft_report.json {field} differs from current manuscript")


def _prose_versions(ar, p, inputs):
    """Ignore guide, report, filename, preamble, comment and whitespace changes."""
    tex = ar.manuscript_tex(p)
    digests = set()
    for name, digest in _draft_inputs(inputs)["files"].items():
        path = tex.parent / name
        if path.suffix.lower() not in {".tex", ".ltx", ".inc"} or Path(name).parts[0] == "supplement":
            continue
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("manuscript changed while checking authorship")
        text = re.sub(r"(?<!\\)%[^\n]*", "", raw.decode("utf-8"))
        text = text.split(r"\begin{document}", 1)[-1].split(r"\end{document}", 1)[0]
        content = re.sub(r"\s+", "", text)
        if content:
            digests.add(hashlib.sha256(content.encode()).hexdigest())
    if not digests:
        raise ValueError("missing manuscript text for authorship check")
    return sorted(digests)


def _check_authorship(ar, p, inputs):
    # Keep provenance independently of the latest signing record. Changing
    # policy, deleting the receipt or attesting a different version must not
    # let a previous machine draft be reclassified as author-written.
    versions = p.get("ai_draft_versions", {})
    run = p.get("last_runs", {}).get("draft", {}).get("run_id")
    if run and run not in versions:
        raise ValueError("missing AI draft provenance; cannot attest authorship")
    if versions:
        current = set(_prose_versions(ar, p, inputs))
        if any(set(previous) <= current for previous in versions.values()):
            raise ValueError("prior AI draft cannot be attested as author-written; rewrite the manuscript")


def record_draft(ar, p, *, author=None, run_id=None, staged=None):
    """Seal only on a completed draft run or explicit human attestation."""
    if bool(author) == bool(run_id) or (author and not author.strip()):
        raise ValueError("identify the author or draft run")
    if run_id and not draft_allowed(ar, p):
        raise ValueError("AI policy does not authorize drafting")
    d = ar.rundir(p["id"])
    inputs = snapshot(ar, p, extras={})
    if staged is not None:
        inputs["reports"][DRAFT] = _sha(staged)
    _validate_draft(ar, p, inputs, _read(ar, staged or d / DRAFT), generated=bool(run_id))
    if run_id:
        p.setdefault("ai_draft_versions", {})[run_id] = _prose_versions(ar, p, inputs)
    else:
        _check_authorship(ar, p, inputs)
    _write(d / DRAFT_EVIDENCE, {"inputs": _draft_inputs(inputs), "author": author,
                                "run_id": run_id or uuid.uuid4().hex, "ts": ar.now()})


def draft_errors(ar, p, inputs=None):
    try:
        d = ar.rundir(p["id"])
        inputs = inputs or snapshot(ar, p, extras={})
        record = _read(ar, d / DRAFT_EVIDENCE)
        _validate_draft(ar, p, inputs, _read(ar, d / DRAFT), generated=record.get("author") is None)
        if not record.get("run_id") or record.get("inputs") != _draft_inputs(inputs):
            raise ValueError("draft_report.json or its manuscript changed since signing")
        author = record.get("author")
        if author is None:
            run = p.get("last_runs", {}).get("draft", {})
            if not draft_allowed(ar, p):
                raise ValueError("AI policy requires an author-written manuscript")
            if run.get("run_id") != record["run_id"] or run.get("report_digest") != inputs["reports"].get(DRAFT):
                raise ValueError("draft_report.json differs from the recorded draft run")
        elif not isinstance(author, str) or not author.strip():
            raise ValueError("missing author attestation")
        else:
            _check_authorship(ar, p, inputs)
    except (OSError, ValueError) as exc:
        return [str(exc)]
    return []


def review_current(ar, p, inputs=None):
    d = ar.rundir(p["id"])
    try:
        record = _read(ar, d / REVIEW_EVIDENCE)
        run = p.get("last_runs", {}).get("referee_draft")
        return (isinstance(run, dict) and not run.get("failed") and evidence._text(run.get("run_id"))
                and record.get("run_id") == run["run_id"]
                and record.get("inputs") == (inputs or snapshot(ar, p))
                and record.get("report_sha256") == run.get("report_digest") == _sha(d / REVIEW))
    except (OSError, ValueError):
        return False


def validate_resolutions(ar, p, inputs, review):
    """A positive recheck must locate the response to each mandatory G3 item."""
    if (review["recommendation"] not in ("ACCEPT", "MINOR_REVISION")
            or review["major_concerns"] or review["required_changes"]):
        return  # Record adverse reports even when work remains.
    name = "referee_report.json"
    prior = {}
    if name in inputs["reports"]:
        raw = (ar.rundir(p["id"]) / name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != inputs["reports"][name]:
            raise ValueError("prior referee report changed during recheck")
        prior = json.loads(raw)
        if not isinstance(prior, dict) or evidence.report_errors(ar, p["id"], "referee", prior):
            raise ValueError("invalid prior referee report")
    expected = {f"{key}[{i}]": item for key in ("major_concerns", "required_changes")
                for i, item in enumerate(prior.get(key, []))}
    rows = review.get("resolutions", [])
    if sorted(r["item"] for r in rows) != sorted(expected):
        raise ValueError("resolutions must cover each G3 major_concerns and required_changes item exactly once")
    root = ar.manuscript_tex(p).parent
    for row in rows:
        item, filename, line = row["item"], row["file"], int(row["line"])
        if not evidence._g2_detail(row["explanation"], claim=expected[item]):
            raise ValueError(f"{item}: explain how this change resolves the concern")
        if filename == "AUTHOR_REVIEW_GUIDE.md":
            text = (root / filename).read_text(encoding="utf-8")
            # The generated scope trace repeats earlier reviews and cannot close an issue.
            text = re.sub(re.escape(ar.TRACE_BEGIN) + ".*?" + re.escape(ar.TRACE_END),
                          lambda m: "\n" * m.group().count("\n"), text, flags=re.S)
        elif filename in inputs["files"]:
            path = ar.ROOT / inputs["extras"][filename] if filename in inputs["extras"] else root / filename
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != inputs["files"][filename]:
                raise ValueError(f"{item}: referenced file changed")
            text = raw.decode("utf-8")
        else:
            raise ValueError(f"{item}: reference a reviewed file")
        lines = text.splitlines()
        quote = row["quote"].strip()
        if not 1 <= line <= len(lines) or len(quote) < 4 or not evidence._text(quote) or quote not in lines[line - 1]:
            raise ValueError(f"{item}: resolution quote does not match {filename} line {line}")


def record_review(ar, p, before: dict, *, run_id=None) -> None:
    """Bind the worker's actual report to the same inputs it started with."""
    d = ar.rundir(p["id"])
    if before != snapshot(ar, p):
        raise ValueError("inputs changed during referee_draft; re-run review")
    if errors := draft_errors(ar, p, before):
        raise ValueError(errors[0])
    if not evidence._text(run_id):
        raise ValueError("missing referee_draft run ID")
    _write(d / REVIEW_EVIDENCE, {"inputs": before, "report_sha256": _sha(d / REVIEW),
                                 "run_id": run_id})


def _archive(path: Path, expected: dict, dest: Path | None = None) -> None:
    try:
        with zipfile.ZipFile(path) as archive:
            if sorted(archive.namelist()) != sorted(expected):
                raise ValueError("ZIP file list differs from upload/")
            for member in archive.infolist():
                with archive.open(member) as stream:
                    if _digest(stream) != expected[member.filename]:
                        raise ValueError(f"ZIP differs from upload/: {member.filename}")
                if dest is not None:
                    archive.extract(member, dest)
    except (zipfile.BadZipFile, RuntimeError, EOFError, zlib.error) as exc:
        raise ValueError(f"invalid upload.zip: {exc}") from exc


def _clean(result) -> bool:
    return (isinstance(result, dict) and result.get("ok") is True
            and result.get("overfull_count") == 0
            and not result.get("undefined_refs") and not result.get("undefined_cites")
            and not result.get("duplicate_labels"))


def bundle_extras(ar, p, tex, extras, clear=False):
    """Preserve reviewed data on an ordinary re-bundle, including automated retries."""
    paths = None
    if extras or clear:
        paths = {Path(f).name: ar.rel(Path(f).resolve()) for f in extras or []}
        if len(paths) != len(extras or []):
            raise ValueError("duplicate bundle --extra names")
    inputs = snapshot(ar, p, extras=paths, tex=tex)
    return [ar.ROOT / src for src in inputs["extras"].values()]


def record_bundle(ar, p, extras=None, tex=None) -> None:
    """Record only a clean build whose files match reviewed sources and generated output."""
    d = ar.rundir(p["id"])
    tex = tex or ar.manuscript_tex(p)
    report = _read(ar, d / "bundle_report.json")
    if report.get("lint_issues") != [] or not _clean(report.get("build")):
        raise ValueError("bundle lint or LaTeX build failed")
    paths = {Path(f).name: ar.rel(Path(f).resolve()) for f in extras or []}
    if len(paths) != len(extras or []):
        raise ValueError("duplicate bundle --extra names")
    inputs = snapshot(ar, p, extras=paths, tex=tex)
    if errors := draft_errors(ar, p, inputs):
        raise ValueError(errors[0])
    expected = dict(inputs["files"])
    _check_inputs(d / "upload" / tex.name, d / "build_upload", expected)
    if policy_review.disclosure_required(ar, p):
        _pdf_disclosure(d / "upload" / tex.with_suffix(".pdf").name, _read(ar, d / DRAFT_EVIDENCE).get("author") is None)
    for suffix in (".pdf", ".bbl"):
        artifact = d / "build_upload" / tex.with_suffix(suffix).name
        if suffix == ".pdf" or artifact.is_file():
            digest = _sha(artifact)
            if artifact.name in expected and expected[artifact.name] != digest:
                raise ValueError(f"stale source artifact {artifact.name}; remove or regenerate it")
            expected[artifact.name] = digest
    if _tree(d / "upload") != expected:
        raise ValueError("upload/ differs from manuscript, supplements or generated files")
    _archive(d / "upload.zip", expected)
    _write(d / BUNDLE_EVIDENCE, {
        "inputs": inputs, "extras": paths, "files": expected,
        "zip_sha256": _sha(d / "upload.zip"), "report_sha256": _sha(d / "bundle_report.json"),
    })


def _tex_roots():
    """Only distribution and system configuration/cache trees, never project or user TEXINPUTS."""
    exe = Path(os.environ["TEXBIN"]) / "kpsewhich" if os.getenv("TEXBIN") else shutil.which("kpsewhich")
    if not exe:
        raise ValueError("kpsewhich required to identify TeX system inputs")
    variables = os.pathsep.join(("$TEXMFDIST", "$TEXMFMAIN", "$TEXMFSYSCONFIG", "$TEXMFSYSVAR"))
    result = subprocess.run([exe, "--expand-var=" + variables], capture_output=True, text=True,
                            env={k: v for k, v in os.environ.items() if not k.startswith("TEXMF")})
    paths = [Path(s) for s in result.stdout.strip().split(os.pathsep)]
    # Debian also ships separately packaged TeX dependencies here.
    if Path("/usr/share/texlive/texmf-dist") in paths:
        paths.append(Path("/usr/share/texmf"))
    return tuple(path.resolve() for path in paths if path.is_absolute() and path.parent != path and path.is_dir())


def _check_inputs(tex: Path, out: Path, files: dict) -> None:
    # pdflatex -recorder sees includes even when their names come from macros.
    roots = _tex_roots()
    fls = out / tex.with_suffix(".fls").name
    for line in dict.fromkeys(fls.read_text(encoding="utf-8", errors="replace").splitlines()):
        if not line.startswith("INPUT "):
            continue
        path = (tex.parent / line[6:]).resolve()
        if path.is_relative_to(out.resolve()):
            continue
        if path.is_relative_to(tex.parent.resolve()):
            name = path.relative_to(tex.parent.resolve()).as_posix()
            if name not in files or _sha(path) != files[name]:
                raise ValueError(f"unreviewed local LaTeX input: {name}")
        elif not any(path.is_relative_to(root) for root in roots):
            raise ValueError(f"LaTeX input outside the submission: {path}")


def _build(ar, tex: Path, out: Path, files: dict) -> None:
    result = ar.build_tex(tex, out)
    if not _clean(result):
        raise ValueError(f"{tex.parent.name} LaTeX build failed or overfull: {str(result)[:300]}")
    _check_inputs(tex, out, files)


def _check_bundle(ar, p, inputs: dict, build: bool) -> None:
    d = ar.rundir(p["id"])
    manifest = _read(ar, d / BUNDLE_EVIDENCE)
    if manifest.get("inputs") != inputs:
        raise ValueError("review inputs changed since packaging")
    if manifest.get("report_sha256") != _sha(d / "bundle_report.json"):
        raise ValueError("bundle_report.json changed")
    files = _tree(d / "upload")
    if not files or files != manifest.get("files"):
        raise ValueError("upload/ changed")
    if any(files.get(name) != digest for name, digest in inputs["files"].items()):
        raise ValueError("upload/ does not match sources")
    if manifest.get("zip_sha256") != _sha(d / "upload.zip"):
        raise ValueError("upload.zip changed")
    if not build:
        _archive(d / "upload.zip", files)
        return
    tex = ar.manuscript_tex(p)
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        unpacked = root / "unpacked"
        _archive(d / "upload.zip", files, unpacked)
        _build(ar, tex, root / "source-build", inputs["files"])
        _build(ar, unpacked / tex.name, root / "zip-build", files)
        if policy_review.disclosure_required(ar, p):
            generated = _read(ar, d / DRAFT_EVIDENCE).get("author") is None
            for folder in (unpacked, root / "source-build", root / "zip-build"):
                _pdf_disclosure(folder / tex.with_suffix(".pdf").name, generated)
        bbl = root / "zip-build" / tex.with_suffix(".bbl").name
        if bbl.exists() and files.get(bbl.name) != _sha(bbl):
            raise ValueError("bibliography differs from the clean ZIP build")
    if inputs != snapshot(ar, p) or manifest.get("zip_sha256") != _sha(d / "upload.zip"):
        raise ValueError("inputs or ZIP changed during compilation")


def requirements(ar, p, build=False) -> list[tuple[bool, str]]:
    """Recheck recorded evidence, optionally compiling the source and unpacked ZIP."""
    pid = p["id"]
    tex = ar.manuscript_tex(p)
    d = ar.rundir(pid)
    guide = tex.parent / "AUTHOR_REVIEW_GUIDE.md"
    req = [(tex.is_file(), f"manuscript exists ({ar.rel(tex)})")]
    try:
        trace = guide.read_text(encoding="utf-8") if guide.is_file() else ""
        req.append((trace.count(ar.TRACE_BEGIN) == trace.count(ar.TRACE_END) == 1
                    and ar.scope_trace(p).strip() in trace,
                    "AUTHOR_REVIEW_GUIDE.md contains the current scope trace (ar.py bundle)"))
        inputs = snapshot(ar, p)
        errors = draft_errors(ar, p, inputs)
        req.append((not errors, errors[0] if errors else "draft_report.json covers the current manuscript"))
        issues = []
        for name in inputs["files"]:
            if name.lower().endswith(".tex"):
                src = ar.ROOT / inputs["extras"][name] if name in inputs["extras"] else tex.parent / name
                issues.extend(f"{name}: {issue}" for issue in ar.prose_lint(
                    src.read_text(encoding="utf-8", errors="replace"), front_matter_only=name == tex.name))
        req.append((not issues, "prose/placeholder lint clean" + (f": {issues[:4]}" if issues else "")))
    except (OSError, ValueError) as exc:
        return req + [(False, f"missing or invalid Gate 4 inputs: {exc}")]

    try:
        review_digest = _sha(d / REVIEW)
        review = _read(ar, d / REVIEW)
        if not review_current(ar, p, inputs):
            raise ValueError("reviewed files or report changed")
        errors = evidence.report_errors(ar, pid, "referee_draft", review)
        if errors:
            raise ValueError("invalid referee report: " + "; ".join(errors))
        details = [review[k] for k in ("summary", "novelty_assessment", "significance_assessment")]
        if not all(evidence._g2_detail(text) for text in details) or len(set(map(evidence._compact, details))) != 3:
            raise ValueError("post-draft referee must explain the summary, novelty and significance separately")
        if not _journal_matches(ar, inputs["journal"], review["journal"]):
            raise ValueError("journal differs from the primary venue")
        if review["recommendation"] not in ("ACCEPT", "MINOR_REVISION") or review["major_concerns"] or review["required_changes"]:
            raise ValueError("post-draft referee has unresolved major concerns, required changes or rejected the manuscript")
        validate_resolutions(ar, p, inputs, review)
        req.append((True, "post-draft referee cleared the current proof and submission"))
    except (OSError, ValueError) as exc:
        req.append((False, f"{exc} (ar.py run {pid} referee_draft)"))

    try:
        build = build and all(ok for ok, _ in req)
        _check_bundle(ar, p, inputs, build)
        req.append((True, "bundle matches the submission" + (" and unpacked ZIP compiles cleanly" if build else "")))
        if build and (review_digest != _sha(d / REVIEW) or not review_current(ar, p, inputs)):
            req.append((False, f"review changed during compilation (ar.py run {pid} referee_draft)"))
    except (OSError, ValueError) as exc:
        req.append((False, f"{exc} (ar.py bundle {pid})"))
    return req
