"""Cooperative write isolation for the session backend.

Only a delivered, sealed attempt may be installed while ar holds reg_lock.
Never rename a worker-owned inode into runs/. This guards honest late saves,
not hostile processes with the same OS account.
"""
from __future__ import annotations

from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3
import stat
import tempfile


LOG = "RESEARCH_LOG.md"
OUTPUTS = {
    "prove": ("PROOF_NOTE.md", "prove_work", LOG),
    "speedtest": ("speedtest_work",),
    "verify": ("verify",),
    "draft": ("manuscript", "build"),
    "speed_validation": ("verify",),
}
REPORTS = {"prove": "prove_report.json", "speedtest": "speedtest_report.json",
           "verify": "verify.json", "draft": "draft_report.json"}
INPUT_DIRS = {"prove_work", "speedtest_work", "verify", "manuscript", "texmf", "paper_source"}


class Superseded(ValueError):
    """The project changed while the worker held a private snapshot."""


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True).encode())


def check_path(path):
    require(path.resolve() == path, f"linked or noncanonical path: {path}")


def snapshot(root, names, dest=None):
    """Hash and optionally clone only these subtrees. No links or special files."""
    result = {}
    check_path(root)

    def visit(name):
        src = root / name
        info = src.lstat()
        if stat.S_ISDIR(info.st_mode):
            result[name] = None
            if dest:
                (dest / name).mkdir(parents=True, exist_ok=True)
            for child in src.iterdir():
                visit(name + "/" + child.name)
        else:
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1, f"unsafe file: {src}")
            with src.open("rb") as fp:
                result[name] = hashlib.file_digest(fp, "sha256").hexdigest()
            if dest:
                (dest / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dest / name)

    for name in names:
        path = root / name
        check_path(path)
        if dest is not None:
            require(not dest.is_relative_to(path), "recursive session snapshot")
        if path.exists():
            visit(name)
    return result


def layout(role, project, engine, stage):
    require(role in OUTPUTS, "no publication rules for writable role")
    require(project not in ("", ".", "..") and Path(project).name == project, "invalid project")
    check_path(stage)
    if role == "speed_validation":
        require(stage == engine / "answer.json" and (engine / "verify").is_dir(),
                "invalid validation scratch directory")
        return Path("."), OUTPUTS[role]
    require(stage.name.startswith(".") and stage.suffix == ".json", "expected hidden JSON staging path")
    run = Path("autoresearch/runs") / project
    if stage.parent != engine / run:
        require(role == "prove" and stage.parent.parent == engine / run / "routes"
                and re.fullmatch(r"[A-Za-z0-9_-]{1,20}", stage.parent.name),
                "output outside project")
        return stage.parent.relative_to(engine), ("PROOF_NOTE.md", "work", LOG)
    return run, OUTPUTS[role]


def prepare(root, ticket, meta, project, role, stage):
    """Freeze inputs once at offer. Do not recursively clone the engine or queue."""
    engine = Path(meta["cwd"])
    target, outputs = layout(role, project, engine, stage)
    scratch = role == "speed_validation"
    project_rel = Path(".") if scratch else Path("autoresearch/runs") / project
    project_dir = engine / project_rel
    require(not root.is_relative_to(project_dir) and not project_dir.is_relative_to(root),
            "queue overlaps project")
    base = root / "inputs" / ticket
    check_path(base)
    names = {str(project_rel / x.name) for x in project_dir.iterdir()
             if not x.name.startswith(".") and (x.is_file() or x.name in INPUT_DIRS or scratch)}
    if scratch:
        require(not project_dir.is_relative_to(root.parent / "autoresearch/runs"),
                "validation requires a disposable workspace")
    if role == "draft":
        names.add(str(target / "draft_evidence.json"))
    if role != "prove":
        names.discard(str(project_rel / "paper_source"))
    if not scratch:
        names.update(["autoresearch/templates", "autoresearch/check_latex.py",
                      str(target / REPORTS[role])])
    names.update(str(target / x) for x in outputs)
    require(not any(root.is_relative_to(engine / name) for name in names), "queue overlaps inputs")
    (base / target).mkdir(parents=True)
    baseline = snapshot(engine, names, base)
    require(snapshot(base, names) == baseline, "inputs changed during offer")
    meta["work"] = dict(target=str(target), outputs=outputs, stage=str(stage),
                        names=sorted(names), baseline=fingerprint(baseline))


def attempt(root, job, meta, number):
    parent = root / "attempts" / job["ticket"]
    check_path(parent)
    parent.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=f"{number}-", dir=parent))
    result = dict(attempt=number, response_file=str(folder / "response.json"))
    if work := meta.get("work"):
        dest = folder / "workspace"
        target = Path(work["target"])
        (dest / target).mkdir(parents=True)
        base = root / "inputs" / job["ticket"]
        require(fingerprint(snapshot(base, work["names"], dest)) == work["baseline"],
                "frozen inputs changed")
        names = [str(target / n) for n in work["outputs"]]
        source = Path(meta["prompt_file"]).read_bytes()
        require(digest(source) == meta["prompt_sha256"], "prompt changed")
        text = source.decode().replace(f'Workspace root: {meta["cwd"]}', f'Workspace root: {dest}')
        text += (f"\nSession write scope: run in {dest}. Write only {', '.join(names)} here. "
                 "Use workspace-relative paths in JSON. Do not edit original files.\n")
        if job["role"] == "prove":
            text += "RESEARCH_LOG.md is append-only, including for FAILED attempts.\n"
        if job["role"] in {"speedtest", "speed_validation"}:
            text += "Use only the provided local inputs. Never read paper_source or parent proofs.\n"
        else:
            text += f"Missing reference inputs may be read at {meta['cwd']} (read-only).\n"
        prompt = folder / "task.md"
        prompt.write_text(text, encoding="utf-8")
        result.update(cwd=str(dest), writable=names,
                      prompt_file=str(prompt), prompt_sha256=digest(text.encode()))
        if job["role"] not in {"speedtest", "speed_validation"}:
            result["input_root"] = meta["cwd"]
    return result


def validate_paths(data, role, target, files):
    def expected(field, name):
        path = Path(data.get(field, ""))
        allowed = [target / name, Path(name)]
        if role == "draft":
            allowed.append(Path(name).relative_to("manuscript"))
        require(path in allowed and files.get(name), f"invalid {field}")
    if role in ("prove", "speedtest") and (data.get("status") == "PROVED" or data.get("proof_note_path")):
        expected("proof_note_path", "PROOF_NOTE.md" if role == "prove" else "speedtest_work/NOTE.md")
    if role == "draft":
        expected("main_tex", "manuscript/main.tex")
        expected("author_guide", "manuscript/AUTHOR_REVIEW_GUIDE.md")


def seal(root, job, meta, data, raw):
    """Copy submitted bytes away from all claim paths before accepting a lease."""
    claim = meta["claim"]
    work = meta["work"]
    target = Path(work["target"])
    workspace = Path(claim["cwd"])
    source = workspace / target
    names = work["outputs"]
    sealed = root / "sealed" / job["ticket"]
    check_path(sealed)
    sealed.mkdir(parents=True, exist_ok=True)
    base = root / "inputs" / job["ticket"]
    inputs = set(work["names"]) - set(claim["writable"])
    require(snapshot(workspace, inputs) == snapshot(base, inputs), "read-only inputs changed")
    # Negative findings are still delivered. FAILED never replaces an earlier proof.
    failed = data.get("status") == "FAILED"
    dest = Path(tempfile.mkdtemp(dir=sealed))
    try:
        def candidate(copy_to=None):
            if not failed:
                return snapshot(source, names, copy_to)
            kept = snapshot(base / target, [n for n in names if n != LOG], copy_to)
            if LOG in names:
                kept.update(snapshot(source, [LOG], copy_to))
            return kept

        files = candidate(dest)
        require(files == snapshot(dest, names) == candidate(), "outputs changed during submit")
        require(Path(claim["response_file"]).read_bytes() == raw, "response changed during submit")
        for name in names:
            if name == LOG:
                prior = base / target / LOG
                require(name not in files or files[name], "expected a regular research log")
                if prior.exists():
                    require(name in files and (dest / LOG).read_bytes().startswith(prior.read_bytes()),
                            "research log is append-only")
            elif name == "PROOF_NOTE.md":
                require(name not in files or files[name], "expected a regular proof note")
                require(name in files or not (base / target / name).exists(), "proof note removed")
            else:
                require(files.get(name) is None, f"expected directory: {name}")
        validate_paths(data, job["role"], target, files)
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    return dict(folder=dest.name, artifacts_sha256=fingerprint(files), response_sha256=digest(raw),
                baseline_sha256=work["baseline"], ticket=job["ticket"], agent=job["agent"],
                attempt=claim["attempt"])


def checked_copy(root, job, meta, stage, dest):
    work, receipt = meta["work"], meta["receipt"]
    require(receipt["ticket"] == job["ticket"] and receipt["agent"] == job["agent"]
            and receipt["attempt"] == meta["claim"]["attempt"]
            and receipt["response_sha256"] == digest(job["response"])
            and work["stage"] == str(stage), "wrong session receipt")
    engine = Path(meta["cwd"])
    target, names = layout(job["role"], job["project"], engine, stage)
    require(str(target) == work["target"] and list(names) == work["outputs"], "wrong session scope")
    src = root / "sealed" / job["ticket"] / receipt["folder"]
    files = snapshot(src, names, dest)
    require(fingerprint(files) == receipt["artifacts_sha256"] and files == snapshot(dest, names),
            "sealed session artifacts changed")
    require(work["baseline"] == receipt["baseline_sha256"], "wrong session baseline")
    if fingerprint(snapshot(engine, work["names"])) != work["baseline"]:
        raise Superseded("session baseline changed")
    return names


def validation_scripts(root, job, meta, stage):
    """speed_validation consumes only its disposable scratch directory."""
    with tempfile.TemporaryDirectory(dir=stage.parent) as folder:
        dest = Path(folder)
        checked_copy(root, job, meta, stage, dest)
        (dest / "verify").replace(stage.parent / "verify")


class Publication:
    """Install within ar.reg_lock, rolling back ordinary failures before commit."""

    def __init__(self, staged, out, role, project, route=None):
        self.staged, self.out = staged, out
        self.role, self.project, self.route = role, project, route
        self.receipt = None
        self.temp = None
        self.undo = []
        self.committed = False

    def __enter__(self):
        return self

    def apply(self, data):
        if self.role not in REPORTS or not os.environ.get("AR_SESSION_QUEUE"):
            return
        root = Path(os.environ["AR_SESSION_QUEUE"]).resolve()
        try:
            with closing(sqlite3.connect((root / "jobs.sqlite").as_uri() + "?mode=ro", uri=True)) as db:
                db.row_factory = sqlite3.Row
                job = db.execute("""SELECT jobs.* FROM jobs JOIN deliveries USING(ticket)
                                  WHERE deliveries.output=? AND stage='delivered'""",
                                 (str(self.staged),)).fetchone()
        except sqlite3.Error as exc:
            raise ValueError("session delivery unavailable") from exc
        require(job and job["role"] == self.role and job["project"] == self.project,
                "missing or mismatched session delivery")
        meta = json.loads(job["details"])
        require(self.staged.read_bytes() == job["response"] and data == json.loads(job["response"]),
                "staged response changed")
        run = Path(meta["cwd"]) / "autoresearch/runs" / self.project
        folder = run / "routes" / self.route if self.route else run
        require(self.out == folder / REPORTS[self.role] and self.staged.parent == folder,
                "session project or route mismatch")
        self.temp = Path(tempfile.mkdtemp(prefix=".publish-", dir=folder))
        new = self.temp / "new"
        names = checked_copy(root, job, meta, self.staged, new)
        self.receipt = meta["receipt"]
        # A failed search is useful evidence. Keep any existing proof intact.
        if data.get("status") == "FAILED":
            names = [name for name in names if name == LOG]
        reports = [self.out]
        if self.role == "draft":
            reports.append(folder / "draft_evidence.json")
        for report in reports:
            if report.exists():
                shutil.copy2(report, self.temp / report.name)
            self.undo.append(report)
        for name in names:
            path = folder / name
            if path.exists():
                path.replace(self.temp / name)
            self.undo.append(path)
            if (new / name).exists():
                (new / name).replace(path)

    def commit(self):
        self.committed = True

    def __exit__(self, *_):
        if not self.committed:
            for path in reversed(self.undo):
                if path.is_dir():
                    shutil.rmtree(path)
                else:
                    path.unlink(missing_ok=True)
                backup = self.temp / path.name
                if backup.exists():
                    backup.replace(path)
        if self.temp:
            shutil.rmtree(self.temp, ignore_errors=True)
