"""CLI routing and polling tests, confined to throwaway queues."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, call, patch

AR = Path(__file__).resolve().parents[1] / "autoresearch"
sys.path.insert(0, str(AR))
import ar
import autopilot
import review_relay


class ReviewRelayCLITest(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory())) / "audit7"
        self.out = self.enterContext(contextlib.redirect_stdout(io.StringIO()))
        self.err = self.enterContext(contextlib.redirect_stderr(io.StringIO()))
        for module, name in ((ar, "load_reg"), (autopilot, "instance_lock"), (autopilot, "say")):
            self.enterContext(patch.object(module, name, side_effect=AssertionError("production route")))
        self.queue = Mock()
        self.enterContext(patch.dict(sys.modules, review_queue=self.queue))

    def invoke(self, module, *flags):
        args = ["review-relay", "--root", str(self.root), *flags]
        with patch.object(sys, "argv", [module.__name__, *args]):
            return module.main()

    def test_both_routes_tick_once_without_registry(self):
        self.queue.tick.return_value = {"sample-a": {"stage": "verify"}, "sample-b": {"stage": "write"}}
        for module in (ar, autopilot):
            with self.subTest(module=module):
                self.queue.reset_mock()
                self.assertEqual(self.invoke(module), 0)
                root = self.root.resolve()
                self.assertEqual(self.queue.tick.call_args_list, [
                    call(root, {"sample-a": root.parent / "sample-a/first.tex"}, max_revisions=3),
                    call(root, {"sample-b": root.parent / "sample-b/second.tex"}, max_revisions=3),
                ])
                self.assertEqual(json.loads(self.out.getvalue().splitlines()[-1]), self.queue.tick.return_value)

    def test_status_missing_valid_and_corrupt_are_read_only(self):
        self.assertEqual(self.invoke(ar, "--status"), 0)
        self.assertFalse(self.root.exists())
        self.assertEqual(json.loads(self.out.getvalue())["sample-b"]["stage"], "UNINITIALIZED")
        path = self.root / "sample-a/status.json"
        path.parent.mkdir(parents=True)
        path.write_text('{"project":"sample-a","stage":"verify"}', encoding="utf-8")
        self.queue.inspect.return_value = {"project": "sample-a", "stage": "verify", "sha256": ""}
        self.assertEqual(self.invoke(autopilot, "--status"), 0)
        self.assertEqual(json.loads(self.out.getvalue().splitlines()[-1])["sample-a"]["stage"], "verify")
        self.assertFalse((self.root / "sample-b").exists())
        path.write_text("{", encoding="utf-8")
        self.queue.inspect.side_effect = ValueError(f"invalid status: {path}")
        self.assertEqual(self.invoke(ar, "--status"), 1)
        self.assertIn(str(path), self.err.getvalue())
        self.assertEqual(path.read_text(encoding="utf-8"), "{")
        self.queue.tick.assert_not_called()

    def test_optional_manifest_applies_to_tick_and_status(self):
        self.root.mkdir()
        config = {"alpha8": "paper.tex", "zeta8": "revised.tex"}
        (self.root / "projects.json").write_text(json.dumps(config), encoding="utf-8")
        self.assertEqual(review_relay.manuscripts(self.root), config)
        self.assertEqual(self.invoke(ar, "--status"), 0)
        self.assertEqual(set(json.loads(self.out.getvalue())), set(config))
        self.queue.tick.return_value = {key: {"stage": "write"} for key in config}
        self.assertEqual(self.invoke(autopilot), 0)
        root = self.root.resolve()
        self.assertEqual(self.queue.tick.call_args_list, [
            call(root, {key: root.parent / key / filename}, max_revisions=3) for key, filename in config.items()
        ])

    def test_malformed_or_ambiguous_manifest_never_ticks(self):
        self.root.mkdir()
        config = self.root / "projects.json"
        for data in (
            "{", "[]", "{}", '{"abc":"a.tex","abc":"another.tex"}', '{"abc":"a.tex","ABC":"b.tex"}',
            '{"../bad":"a.tex"}', '{"audit7":"a.tex"}', '{"abc":5}', '{"abc":"/tmp/a.tex"}',
            '{"abc":"../paper.tex"}', '{"abc":"subdir/a.tex"}', '{"abc":"paper.txt"}',
            json.dumps({"abc": r"..\paper.tex"}),
        ):
            with self.subTest(data=data):
                config.write_text(data, encoding="utf-8")
                self.assertEqual(self.invoke(autopilot), 1)
        self.queue.tick.assert_not_called()

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux symlink handling")
    def test_symbolic_link_in_project_paths_is_rejected(self):
        self.root.mkdir()
        for path in (self.root / "projects.json", self.root / "sample-a", self.root.parent / "sample-a",
                     self.root.parent / "sample-a/first.tex"):
            with self.subTest(path=path):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(self.root.parent / "missing-target")
                self.assertEqual(self.invoke(autopilot), 1)
                path.unlink()
        self.queue.tick.assert_not_called()

    def test_watch_waits_for_both_and_only_prints_changes(self):
        waiting = {"sample-a": {"stage": "AUTHOR_REVIEW"}, "sample-b": {"stage": "redteam"}}
        done = {**waiting, "sample-b": {"stage": "ESCALATED"}}
        self.queue.tick.side_effect = [waiting] * 4 + [done] * 2
        with patch.object(review_relay.time, "sleep") as sleep:
            self.assertEqual(self.invoke(autopilot, "--watch"), 3)
        self.assertIn("human intervention required for sample-b", self.err.getvalue())
        self.assertEqual(sleep.call_count, 2)
        self.assertEqual([json.loads(line) for line in self.out.getvalue().splitlines()], [waiting, done])

    def test_successful_watch_and_escalated_single_tick(self):
        done = {"sample-a": {"stage": "AUTHOR_REVIEW"}, "sample-b": {"stage": "AUTHOR_REVIEW"}}
        self.queue.tick.return_value = done
        self.assertEqual(self.invoke(autopilot, "--watch"), 0)
        done["sample-a"]["stage"] = "ESCALATED"
        self.assertEqual(self.invoke(ar), 3)
        self.assertIn("human intervention required for sample-a", self.err.getvalue())

    def test_watch_timeout_caps_sleep_and_stops(self):
        self.queue.tick.return_value = {"sample-a": {"stage": "write"}, "sample-b": {"stage": "write"}}
        with patch.object(review_relay.time, "monotonic", side_effect=[0, 0, 1]), \
                patch.object(review_relay.time, "sleep") as sleep:
            self.assertEqual(self.invoke(ar, "--watch", "--interval", "8", "--timeout", "1"), 124)
        sleep.assert_called_once_with(1)
        self.assertEqual(self.queue.tick.call_count, 2)
        self.assertIn("timed out", self.err.getvalue())

    def test_stay_follows_reopened_manuscript_and_exits_on_escalation(self):
        done = {name: {"stage": "AUTHOR_REVIEW"} for name in ("sample-a", "sample-b")}
        revised = {**done, "sample-a": {"stage": "write", "round": 2}}
        blocked = {**done, "sample-a": {"stage": "ESCALATED", "round": 2}}
        self.queue.tick.side_effect = [done, done, revised, revised, blocked, blocked]
        with patch.object(review_relay.time, "sleep"):
            self.assertEqual(self.invoke(ar, "--watch", "--stay"), 3)
        self.assertEqual([json.loads(line) for line in self.out.getvalue().splitlines()], [done, revised, blocked])

    def test_stay_requires_watch_and_respects_deadline_after_success(self):
        self.assertEqual(self.invoke(ar, "--stay"), 2)
        self.queue.tick.assert_not_called()
        self.queue.tick.return_value = {name: {"stage": "AUTHOR_REVIEW"} for name in ("sample-a", "sample-b")}
        with patch.object(review_relay.time, "monotonic", side_effect=[0, 1, 1]):
            self.assertEqual(self.invoke(autopilot, "--watch", "--stay", "--timeout", "1"), 124)
        self.assertEqual(self.queue.tick.call_count, 2)

    def test_watch_continues_healthy_project_after_error(self):
        self.queue.tick.side_effect = [
            ValueError("bad roles"), {"sample-b": {"stage": "verify"}},
            ValueError("bad roles"), {"sample-b": {"stage": "AUTHOR_REVIEW"}},
        ]
        with patch.object(review_relay.time, "sleep"):
            self.assertEqual(self.invoke(ar, "--watch"), 1)
        result = json.loads(self.out.getvalue().splitlines()[-1])
        self.assertEqual(result["sample-a"]["stage"], "ERROR")
        self.assertEqual(result["sample-b"]["stage"], "AUTHOR_REVIEW")
        self.assertIn("sample-a: bad roles", self.err.getvalue())

    def test_invalid_options_and_backend_errors_are_reported(self):
        for flags in (("--status", "--watch"), ("--interval", "nan"), ("--timeout", "0")):
            with self.assertRaises(SystemExit) as error:
                self.invoke(autopilot, *flags)
            self.assertEqual(error.exception.code, 2)
        self.queue.tick.assert_not_called()
        self.queue.tick.side_effect = OSError("test queue error")
        self.assertEqual(self.invoke(ar), 1)
        self.assertIn("test queue error", self.err.getvalue())


@unittest.skipUnless(sys.platform.startswith("linux"), "Linux queue lock")
class ReviewRelayIntegrationTest(unittest.TestCase):
    def test_both_entry_points_use_the_same_temporary_queue(self):
        directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        root = directory / "audit7"
        for project, filename in (("sample-a", "first.tex"), ("sample-b", "second.tex")):
            (directory / project).mkdir()
            (directory / project / filename).write_text(f"Example {project}", encoding="utf-8")

        def launch(script, *options, expected=0):
            result = subprocess.run(
                [sys.executable, str(AR / script), "review-relay", "--root", root.name, *options],
                cwd=directory, capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(result.returncode, expected, result.stderr)
            return json.loads(result.stdout)

        states = launch("ar.py")
        for role, next_stage in (("write", "verify"), ("verify", "redteam"), ("redteam", "AUTHOR_REVIEW")):
            for project, state in states.items():
                self.assertEqual(state["stage"], role)
                report = root / project / "inbox" / f"1-{role}.md"
                verdict = "READY" if role == "write" else "PASS"
                if role == "redteam" and project == "sample-b":
                    verdict = "BLOCK"
                report.write_text(
                    f"SHA256: {state['sha256']}\nAgent: tester-{role}\nVerdict: {verdict}\n\n"
                    f"This temporary {role} report exercises the local relay for {project}.",
                    encoding="utf-8",
                )
            if role == "redteam":
                states = launch("autopilot.py", "--watch", "--timeout", "2", expected=3)
            else:
                states = launch("autopilot.py")
            self.assertEqual(states["sample-a"]["stage"], next_stage)
        self.assertEqual(states["sample-b"]["stage"], "ESCALATED")
        self.assertEqual(launch("ar.py", "--status"), states)

        saved = (root / "sample-a/status.json").read_bytes()
        source = directory / "sample-a/first.tex"
        source.write_text("updated", encoding="utf-8")
        changed = launch("ar.py", "--status", expected=1)
        self.assertIn("source_changed", changed["sample-a"]["reason"])
        source.write_text("Example sample-a", encoding="utf-8")
        (root / "sample-a/evidence/1-verify.md").unlink()
        actual = launch("ar.py", "--status", expected=1)
        self.assertEqual(actual["sample-a"]["stage"], "ERROR")
        self.assertEqual(actual["sample-b"], states["sample-b"])
        self.assertEqual((root / "sample-a/status.json").read_bytes(), saved)


if __name__ == "__main__":
    unittest.main()
