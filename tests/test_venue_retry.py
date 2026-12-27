import sys
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

import requests
from autoresearch import precedent_gate as gate, venue_benchmark as venue


class VenueRetry(unittest.TestCase):
    def test_cooldown_preserves_evidence(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "bench.md"
            out.write_text("original")
            response = requests.Response()
            response.status_code = 429
            response.headers["Retry-After"] = "1250"
            with patch.object(gate, "SERVICE_DIR", Path(d)), patch.object(
                    sys, "argv", ["bench", "--issn", "0006-3835", "--out", str(out)]), patch.object(
                    venue, "fetch_journal_meta", return_value={}) as meta, patch.object(
                    venue, "fetch_benchmark_works", side_effect=requests.HTTPError(response=response)):
                now = gate.time.time()
                self.assertEqual(venue.main(), gate.TEMPFAIL)
                self.assertGreaterEqual(gate._backoff()["retry_at"], now + 1250)
                self.assertEqual(venue.main(), gate.TEMPFAIL)
                self.assertEqual(meta.call_count, 1)
                self.assertEqual(gate._backoff()["attempts"], 1)
                self.assertEqual(out.read_text(), "original")
                self.assertFalse(out.with_suffix(".json").exists())

    def test_permanent_error_not_deferred(self):
        with tempfile.TemporaryDirectory() as d:
            response = requests.Response()
            response.status_code = 404
            with patch.object(gate, "SERVICE_DIR", Path(d)), patch.object(
                    sys, "argv", ["bench", "--issn", "none"]), patch.object(
                    venue, "fetch_journal_meta", side_effect=requests.HTTPError(response=response)):
                with self.assertRaises(requests.HTTPError):
                    venue.main()
                self.assertFalse(gate.cooling_down())
