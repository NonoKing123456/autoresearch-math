"""Process ownership, single-instance locking, and memory checks for Autopilot."""
from __future__ import annotations

import contextlib
import os
import signal
import sqlite3
import subprocess
import sys
from pathlib import Path


@contextlib.contextmanager
def instance_lock(path: Path):
    # Keep the inode in place so each contender locks the same file.
    with path.open("a+b") as lock:
        lock.seek(0)
        if os.name == "nt":
            import msvcrt

            try:
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            except OSError:
                yield False
                return
        else:
            import errno
            import fcntl

            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError as exc:
                if exc.errno not in (errno.EACCES, errno.EAGAIN):
                    raise
                yield False
                return
        yield True


def cli_offline(root: Path) -> bool:
    """Only the managed Linux session depends on the consumer lock."""
    queue = root / "session"
    if not (queue / "cli.enabled").is_file():
        return False
    if any((queue / f).exists() for f in ("cli.blocked", "cli.pause", "paused")):
        return True
    import fcntl
    try:
        with (queue / "cli.lock").open("rb") as fd:
            fcntl.flock(fd, fcntl.LOCK_SH | fcntl.LOCK_NB)
            return True
    except BlockingIOError:
        return False
    except FileNotFoundError:
        return True


def unclaimed_offer(root: Path, dispatch_id: str, role=None):
    """Match only this scheduler launch, even for chained proof and weigh."""
    q = root / "session"
    if not dispatch_id or not (q / "cli.enabled").is_file():
        return None
    try:
        with contextlib.closing(sqlite3.connect((q / "jobs.sqlite").as_uri()+"?mode=ro", uri=True)) as db:
            row = db.execute("""SELECT j.role, j.stage,
                      EXISTS(SELECT 1 FROM assignments a WHERE a.ticket=j.ticket),
                      EXISTS(SELECT 1 FROM review_seats r WHERE r.ticket=j.ticket)
                    FROM jobs j WHERE json_extract(j.details,'$.dispatch_id')=?
                    ORDER BY j.rowid DESC LIMIT 1""", (dispatch_id,)).fetchone()
            if (row and (not role or row[0] == role) and row[1] in ("pending","expired")
                    and not row[2] and not row[3]):
                return row[0]
    except sqlite3.Error:
        pass
    return None


def start_process(cmd: list[str], cwd: Path, output) -> subprocess.Popen:
    options = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {"start_new_session": True}
    if os.environ.get("AR_SESSION_QUEUE") and isinstance(getattr(output, "name", None), str):
        options["env"] = dict(os.environ, AR_DISPATCH_ID=Path(output.name).name)
    return subprocess.Popen(cmd, cwd=cwd, stdout=output, stderr=subprocess.STDOUT, **options)


def stop_process(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        if proc.poll() is None:
            try:
                subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10,
                               creationflags=subprocess.CREATE_NO_WINDOW)
            except (OSError, subprocess.TimeoutExpired):
                pass
            if proc.poll() is None:
                proc.kill()
    else:
        # The group still exists when a worker leaves descendants after exiting.
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.wait(timeout=10)


def _workspace_project(args: list[str], cwd: Path, ar_dir: Path) -> str | None:
    for i, value in enumerate(args[1:3], start=1):
        path = Path(value)
        if path.name not in {"ar.py", "worker_runner.py"} or (cwd / path).resolve() != ar_dir / path.name:
            continue
        options = args[i + 1:]
        if path.name == "ar.py" and len(options) >= 2 and options[0] in {
            "run", "advance", "set", "bundle", "bench", "promote", "precedent", "attest", "lint", "new",
        }:
            return options[1]
        if path.name == "worker_runner.py":
            for j, option in enumerate(options):
                if option.startswith("--project="):
                    return option.partition("=")[2]
                if option == "--project" and j + 1 < len(options):
                    return options[j + 1]
    return None


def _external_projects(processes: dict[int, tuple[int, str]], own_processes: set[int]) -> list[str]:
    # ar.py and its worker_runner child occupy one job slot. Separate invocations
    # can consume multiple slots even when they work on the same project.
    busy = []
    for pid, (parent, project) in processes.items():
        if pid in own_processes or parent in own_processes:
            continue
        parent_project = processes.get(parent)
        if parent_project is None or parent_project[1] != project:
            busy.append(project)
    return busy


def external_busy(ar_dir: Path, own_processes: set[int]) -> list[str]:
    """Return one project ID per external job in this workspace."""
    processes: dict[int, tuple[int, str]] = {}
    if sys.platform.startswith("linux"):
        for entry in Path("/proc").iterdir():
            if not entry.name.isdecimal():
                continue
            try:
                raw = (entry / "cmdline").read_bytes()
                args = [os.fsdecode(arg) for arg in raw.rstrip(b"\0").split(b"\0")]
                if not any(Path(arg).name in {"ar.py", "worker_runner.py"} for arg in args[1:3]):
                    continue
                fields = (entry / "stat").read_text().rsplit(") ", 1)[1].split()
                parent, group = int(fields[1]), int(fields[2])
                if group in own_processes:
                    continue
                project = _workspace_project(args, (entry / "cwd").readlink(), ar_dir)
                if project:
                    processes[int(entry.name)] = (parent, project)
            except (IndexError, OSError, ValueError, RuntimeError):
                continue
        return _external_projects(processes, own_processes)
    if os.name == "nt":
        import ctypes
        import json

        query = ('Get-CimInstance Win32_Process -Filter "Name LIKE \'python%.exe\'" | '
                 'Select-Object ProcessId, ParentProcessId, CommandLine | ConvertTo-Json -Compress')
        try:
            result = subprocess.run(["powershell", "-NoProfile", "-Command", query], capture_output=True,
                                    text=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
            rows = json.loads(result.stdout or "[]") or []
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return []
        split = ctypes.windll.shell32.CommandLineToArgvW
        split.argtypes = [ctypes.c_wchar_p, ctypes.POINTER(ctypes.c_int)]
        split.restype = ctypes.POINTER(ctypes.c_wchar_p)
        ctypes.windll.kernel32.LocalFree.argtypes = [ctypes.c_void_p]
        for row in rows if isinstance(rows, list) else [rows]:
            if not row.get("CommandLine"):
                continue
            argc = ctypes.c_int()
            argv = split(row["CommandLine"], ctypes.byref(argc))
            if argv:
                try:
                    project = _workspace_project(argv[:argc.value], ar_dir.parent, ar_dir)
                    if project:
                        processes[row["ProcessId"]] = (row["ParentProcessId"], project)
                finally:
                    ctypes.windll.kernel32.LocalFree(argv)
        return _external_projects(processes, own_processes)
    return []


def linux_available_gb(proc: Path = Path("/proc"), cgroup: Path = Path("/sys/fs/cgroup")) -> float:
    available = float("inf")
    try:
        lines = (proc / "meminfo").read_text().splitlines()
        available = int(next(line.split()[1] for line in lines if line.startswith("MemAvailable:"))) * 1024
    except (OSError, StopIteration, ValueError):
        pass
    try:
        group = next(line[3:] for line in (proc / "self/cgroup").read_text().splitlines() if line.startswith("0::"))
    except (OSError, StopIteration):
        group = "/"
    # Every ancestor may impose a tighter limit than the current cgroup.
    directory = cgroup / group.lstrip("/")
    for folder in (directory, *directory.parents):
        try:
            maximum = int((folder / "memory.max").read_text().strip())
            current = int((folder / "memory.current").read_text().strip())
            available = min(available, max(0, maximum - current))
        except (OSError, ValueError):
            pass
        if folder == cgroup:
            break
    return available / 2**30
