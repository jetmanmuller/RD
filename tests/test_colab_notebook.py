"""Offline tests: never run the upstream script, contact the desk, or create a key."""
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from unittest.mock import patch

NOTEBOOK = Path(__file__).resolve().parents[1] / "notebooks/rare_diseases_starter.ipynb"


class NotebookTests(unittest.TestCase):
    def setUp(self):
        self.nb = json.loads(NOTEBOOK.read_text())
        self.codes = [c["source"] for c in self.nb["cells"] if c["cell_type"] == "code"]
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        repo = Path(self.temp.name)
        self.ns = dict(Path=Path, hashlib=hashlib, json=json, os=os, re=re,
                       subprocess=subprocess, time=time, REPO=repo,
                       verify_script=lambda: None)
        helper = next(s for s in self.codes if "def held_units" in s)
        old_umask = os.umask(0o077)
        self.addCleanup(os.umask, old_umask)
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(helper, "helpers", "exec"), self.ns)
        self.ns["SCRIPT"] = repo / "tools/rare.sh"
        self.uid = "U-0123456789abcdef"
        self.lease = "private-lease-123"
        self.state = repo / ".pnp/raredx"
        self.state.mkdir()

    def add_unit(self):
        payload = json.dumps({"lease": {"id": self.lease}})
        (self.state / f"{self.uid}.json").write_text(payload)
        (self.state / ".last.json").write_text(payload)

    def test_all_cells_compile_and_have_no_saved_output(self):
        for i, cell in enumerate(self.nb["cells"]):
            if cell["cell_type"] == "code":
                compile(cell["source"], f"cell-{i}", "exec")
                self.assertIsNone(cell["execution_count"])
                self.assertEqual(cell["outputs"], [])

    def test_only_actual_unit_metadata_counts_as_held(self):
        self.add_unit()
        for suffix in ("answer", "sent"):
            (self.state / f"{self.uid}.{suffix}.json").write_text("{}")
        self.assertEqual(self.ns["current_unit"](), self.uid)
        self.assertEqual(len(self.ns["held_units"]()), 1)

    def test_no_held_unit_is_safe(self):
        self.assertEqual(self.ns["held_units"](), [])
        with self.assertRaises(RuntimeError):
            self.ns["current_unit"]()

    def test_share_output_redacts_leases_and_hex_secrets(self):
        self.add_unit()
        raw = f"LEASE {self.lease} until later\n?lease={self.lease}\n{'a' * 64}\npassage text"
        safe = self.ns["safe_output"](raw)
        self.assertNotIn(self.lease, safe)
        self.assertNotIn("a" * 64, safe)
        self.assertIn("passage text", safe)
        # Metadata has been deleted by the official script on successful submission.
        (self.state / f"{self.uid}.json").unlink()
        self.assertNotIn(self.lease, self.ns["safe_output"](raw))

    @patch("time.sleep")
    @patch("subprocess.run")
    def test_every_call_disables_linking_and_test_endpoint(self, run, sleep):
        run.return_value = subprocess.CompletedProcess([], 0, "okay", "")
        with patch.dict(os.environ, {"PNP_DESK": "http://127.0.0.1:9999"}):
            self.assertEqual(self.ns["rare"]("show", self.uid), "okay")
        kwargs = run.call_args.kwargs
        self.assertEqual(kwargs["env"]["PNP_LINK"], "off")
        self.assertEqual(kwargs["env"]["PNP_MODEL"], "unknown")
        self.assertNotIn("PNP_DESK", kwargs["env"])
        self.assertNotIn("shell", kwargs)
        sleep.assert_called_once_with(3.1)

    @patch("time.sleep")
    @patch("subprocess.run")
    def test_repository_stop_persists_and_prevents_more_calls(self, run, sleep):
        run.return_value = subprocess.CompletedProcess([], 120, "", "STOPPED")
        with contextlib.redirect_stdout(io.StringIO()):
            with self.assertRaises(RuntimeError):
                self.ns["rare"]("next")
            with self.assertRaises(RuntimeError):
                self.ns["rare"]("next")
        self.assertTrue(self.ns["session"]()["ended"])
        self.assertEqual(run.call_count, 1)

    @patch("time.sleep")
    @patch("subprocess.run")
    def test_unit_stop_does_not_end_other_units(self, run, sleep):
        run.return_value = subprocess.CompletedProcess([], 3, "", "STOP: withdrawn")
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
            self.ns["rare"]("beat", self.uid)
        self.assertFalse(self.ns["session"]()["ended"])

    def test_request_limit_blocks_sixth_request(self):
        self.ns["save_session"]({"requests": 5, "ended": False})
        request_cell = next(s for s in self.codes if 'task_output = rare("show"' in s)
        with self.assertRaisesRegex(RuntimeError, "Five-request"):
            exec(request_cell, self.ns)

    def test_held_unit_is_shown_not_re_requested(self):
        self.add_unit()
        request_cell = next(s for s in self.codes if 'task_output = rare("show"' in s)
        with patch.dict(self.ns, rare=lambda *args: str(args)), contextlib.redirect_stdout(io.StringIO()) as output:
            exec(request_cell, self.ns)
        self.assertIn("show", output.getvalue())
        self.assertEqual(self.ns["session"]()["requests"], 0)

    def request_cell(self):
        return next(s for s in self.codes if "def highest_point_offer" in s)

    def select_offer(self, rows):
        exec(self.request_cell().split("\nif held_units():")[0], self.ns)
        return self.ns["highest_point_offer"]({"gaps": rows})

    def offer(self, number=1, points=9, kind="extract", level="hard", **extra):
        return dict(id=f"U-{number:016x}", points=points, kind=kind, level=level,
                    offerable=True, **extra)

    def test_replacement_cell_matches_notebook(self):
        replacement = NOTEBOOK.parent / "request_highest_points.py"
        self.assertEqual(replacement.read_text(), self.request_cell())

    def test_highest_points_not_highest_difficulty(self):
        rows = [self.offer(1, 4, "review", "open"), self.offer(2, 9)]
        self.assertEqual(self.select_offer(rows)["points"], 9)

    def test_nonofferable_and_unsupported_listings_are_excluded(self):
        rows = [self.offer(1, 9), self.offer(2, 100, "hypothesize")]
        unavailable = self.offer(3, 90)
        unavailable["offerable"] = False
        rows.append(unavailable)
        self.assertEqual(self.select_offer(rows)["id"], rows[0]["id"])

    def test_ties_use_deterministic_unit_id(self):
        self.assertEqual(self.select_offer([self.offer(4), self.offer(2)])["id"],
                         self.offer(2)["id"])

    def test_no_valid_offers_stops_without_requesting(self):
        for rows in ([], [None, self.offer(points=True)], [self.offer(level="injected")]):
            with self.assertRaisesRegex(RuntimeError, "No valid offerable"):
                self.select_offer(rows)
        with patch.dict(self.ns, public_get=lambda url: b'{"gaps": []}'):
            with self.assertRaises(RuntimeError):
                exec(self.request_cell(), self.ns)
        self.assertEqual(self.ns["session"]()["requests"], 0)

    def test_uses_one_filtered_request_and_warns_about_lower_value(self):
        calls = []
        def fake_rare(*args):
            calls.append(args)
            payload = {"gap": {"points": 6}, "lease": {"id": self.lease}}
            (self.state / f"{self.uid}.json").write_text(json.dumps(payload))
            return "task data"
        board = json.dumps({"gaps": [self.offer()]}).encode()
        with patch.dict(self.ns, public_get=lambda url: board, rare=fake_rare):
            with contextlib.redirect_stdout(io.StringIO()) as output:
                exec(self.request_cell(), self.ns)
        self.assertEqual(calls, [("next", "--kind", "extract", "--level", "hard")])
        self.assertIn("below the board target", output.getvalue())
        self.assertNotIn(self.lease, output.getvalue())
        self.assertEqual(self.ns["session"]()["requests"], 1)

    def test_failed_lease_request_still_counts(self):
        def fail(*args):
            raise RuntimeError("network error")
        board = json.dumps({"gaps": [self.offer()]}).encode()
        with patch.dict(self.ns, public_get=lambda url: board, rare=fail):
            with contextlib.redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
                exec(self.request_cell(), self.ns)
        self.assertEqual(self.ns["session"]()["requests"], 1)

    def public_get_function(self):
        source = next(s for s in self.codes if "def public_get" in s)
        function = source[source.index("def public_get"):source.index("\njoin_text =")]
        ns = {"subprocess": subprocess}
        exec(function, ns)
        return ns["public_get"]

    @patch("subprocess.run")
    def test_public_curl_read_preserves_exact_body_and_tls(self, run):
        body = "Procedure: café\n\n".encode()
        run.return_value = subprocess.CompletedProcess([], 0, body + b"\n200", b"")
        self.assertEqual(self.public_get_function()("https://example.test"), body)
        command = run.call_args.args[0]
        self.assertEqual(command[0], "curl")
        self.assertIn("--fail", command)
        self.assertIn("--proto", command)
        self.assertNotIn("--insecure", command)
        self.assertNotIn("-k", command)
        self.assertNotIn("--retry", command)
        self.assertNotIn("--user-agent", command)
        self.assertEqual(run.call_args.kwargs["timeout"], 35)

    @patch("subprocess.run")
    def test_public_read_reports_http_status_without_body(self, run):
        run.return_value = subprocess.CompletedProcess([], 22, b"private error body\n403", b"HTTP error")
        with self.assertRaisesRegex(RuntimeError, "HTTP 403") as caught:
            self.public_get_function()("https://example.test")
        self.assertNotIn("private error body", str(caught.exception))

    @patch("subprocess.run")
    def test_public_read_reports_network_reason(self, run):
        run.return_value = subprocess.CompletedProcess([], 6, b"\n000", b"Could not resolve host")
        with self.assertRaisesRegex(RuntimeError, "curl exit 6; HTTP 000; Could not resolve host"):
            self.public_get_function()("https://example.test")

    @patch("subprocess.run")
    def test_public_read_handles_timeout(self, run):
        run.side_effect = subprocess.TimeoutExpired("curl", 35)
        with self.assertRaisesRegex(RuntimeError, "TimeoutExpired"):
            self.public_get_function()("https://example.test")

    @patch("subprocess.run")
    def test_public_read_does_not_accept_redirect_or_missing_status(self, run):
        for output in (b"\n301", b"no status"):
            run.return_value = subprocess.CompletedProcess([], 0, output, b"")
            with self.assertRaises(RuntimeError):
                self.public_get_function()("https://example.test")

    @patch("time.sleep")
    @patch("subprocess.run")
    @patch("urllib.request.urlopen")
    def test_diagnostics_stop_on_server_wait(self, open_url, run, sleep):
        open_url.side_effect = urllib.error.HTTPError(
            "https://example.test", 429, "Too many requests", {"Retry-After": "60"}, None)
        diagnostic = next(s for s in self.codes if s.startswith("# Standalone diagnostics"))
        with contextlib.redirect_stdout(io.StringIO()) as output:
            exec(diagnostic, {})
        self.assertIn("Server requested a wait", output.getvalue())
        self.assertEqual(open_url.call_count, 1)
        run.assert_not_called()

    def test_script_guard_rejects_unreviewed_changes(self):
        setup = next(s for s in self.codes if "def verify_script" in s)
        function_source = setup[setup.index("def verify_script():"):setup.index("\nverify_script()")]
        script = Path(self.temp.name) / "changed.sh"
        script.write_text("changed")
        self.ns.update(SCRIPT=script, REVIEWED_SCRIPT_SHA256="0" * 64,
                       git_capture=lambda *args, **kwargs: "public-commit")
        exec(function_source, self.ns)
        with contextlib.redirect_stdout(io.StringIO()), self.assertRaisesRegex(RuntimeError, "Script changed"):
            self.ns["verify_script"]()


if __name__ == "__main__":
    unittest.main()
