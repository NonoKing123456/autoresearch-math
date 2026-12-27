"""Offline CLI double and a bounded run of the real portfolio scheduler."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ENTRY = Path(__file__).resolve().parents[1] / "autoresearch" / "codex_autopilot.py"

CLI = """#!/usr/bin/env python3
from pathlib import Path
import json, os, sys
args = sys.argv
def get(name):
    return args[args.index(name) + 1]
assert args[1] == "exec" and "--ephemeral" in args
assert get("--sandbox") == "read-only"
prompt = sys.stdin.read()
out = Path(get("--output-last-message"))
spec = json.loads(Path(get("--output-schema")).read_text())
model = get("--model")
with open(os.environ["CALLS"], "a") as fp:
    print(model, file=fp)
if model == "expired":
    print("401 Unauthorized", file=sys.stderr)
    out.write_text('{"sum":275}')
    sys.exit(1)
if "sum" in spec["properties"]:
    assert 'web_search="disabled"' in args
    data = {"sum": 276 if model == "wrong" else 275}
else:
    assert "High-Track Problem Scout" in prompt
    assert 'web_search="live"' in args
    data = {"domain":"fixture","searches_performed":[],"candidates":[],"rejected":[]}
out.write_text(json.dumps(data))
print("cli progress, never a verdict")
"""


@unittest.skipUnless(os.name == "posix", "uses executable fixture")
class CodexBridge(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        base = Path(tmp.name)
        self.work = base / "isolated portfolio"
        self.calls = base / "calls"
        cli = base / "codex"
        cli.write_text(CLI)
        cli.chmod(0o700)
        self.env = dict(os.environ, PATH=str(base) + os.pathsep + os.environ["PATH"],
                        CALLS=str(self.calls), PYTHONDONTWRITEBYTECODE="1")
        self.exec_cli(ENTRY, "prepare", self.work, "--jobs", "1")
        self.ar = self.work / "autoresearch"
        self.entry = self.ar / ENTRY.name

    def exec_cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, "-B", *args], env=self.env, text=True,
                           capture_output=True, timeout=30)
        self.assertEqual(p.returncode == 0, ok, p.stdout + p.stderr)
        return p

    def test_isolated_admission(self):
        reg = self.ar / "registry.json"
        self.assertEqual(json.loads(reg.read_text())["projects"], [])
        self.exec_cli(ENTRY, "prepare", self.work, ok=False)
        self.exec_cli(self.entry, "run", "--primary", "p", "--auditor", "p", ok=False)
        self.assertFalse(self.calls.exists())

    def test_fail_closed(self):
        for model in ["expired", "wrong"]:
            self.exec_cli(self.entry, "run", "--primary", "p", "--auditor", model, ok=False)
        self.assertFalse((self.ar / "runs").exists())
        self.assertFalse((self.ar / "usage_log.jsonl").exists())
        self.assertEqual(self.calls.read_text().splitlines(), ["p", "expired", "p", "wrong"])

    def test_real_scheduler_refills_one_slot(self):
        self.exec_cli(self.entry, "run", "--primary", "p", "--auditor", "b", "--max-launches", "1",
                      "--forever", "--poll", "0.1")
        self.assertEqual(self.calls.read_text().splitlines(), ["p", "b", "p"])
        record = json.loads((self.ar / "usage_log.jsonl").read_text())
        self.assertTrue(record["ok"])
        self.assertEqual(record["role"], "scout_high")
        self.assertEqual(json.loads(Path(record["out_file"]).read_text())["domain"], "fixture")

    def test_portfolio_models(self):
        self.exec_cli(self.entry, "run", "--portfolio-models", "--auditor", "p", ok=False)
        self.exec_cli(self.entry, "run", "--primary", "p", "--auditor", "gpt-6.2-astra", ok=False)
        self.assertFalse(self.calls.exists())
        self.exec_cli(self.entry, "run", "--portfolio-models", "--max-launches", "1",
                      "--forever", "--poll", "0.1")
        self.assertEqual(self.calls.read_text().splitlines(),
                         ["gpt-6.3-astra", "gpt-6.2-astra", "gpt-6.3-astra"])
