"""Unit and integration tests for NodeScope."""

from __future__ import annotations

import json
import os
import threading
import unittest
import urllib.error
import urllib.request

from nodescope.cli import render_card
from nodescope.collector import collect_snapshot, format_uptime, human_bytes
from nodescope.exporter import format_export
from nodescope.server import _safe_static_path, create_server


class TestCollector(unittest.TestCase):
    def test_helpers(self):
        self.assertEqual(human_bytes(512), "512 B")
        self.assertEqual(human_bytes(1024), "1.0 KiB")
        self.assertEqual(human_bytes(1024 ** 3), "1.0 GiB")
        self.assertIn("2h", format_uptime(7265))

    def test_snapshot_schema(self):
        snap = collect_snapshot(include_processes=True, process_limit=10)
        for key in ("timestamp", "mode", "os", "cpu", "memory", "disks", "network", "hardware", "environment", "alerts", "processes"):
            self.assertIn(key, snap)
        self.assertEqual(snap["mode"], "live")
        self.assertGreaterEqual(snap["cpu"]["logical_cores"], 1)
        self.assertGreaterEqual(snap["memory"]["total_bytes"], 0)
        self.assertIsInstance(snap["disks"], list)
        self.assertIsInstance(snap["processes"], list)

    def test_env_redaction(self):
        os.environ["NODESCOPE_TEST_API_TOKEN"] = "super_secret_value_123"
        try:
            snap = collect_snapshot(include_processes=False)
            env_json = json.dumps(snap["environment"])
            self.assertNotIn("super_secret_value_123", env_json)
            self.assertGreaterEqual(snap["environment"]["redacted_sensitive_vars"], 1)
        finally:
            os.environ.pop("NODESCOPE_TEST_API_TOKEN", None)


class TestExporterAndCLI(unittest.TestCase):
    def test_export_formats(self):
        snap = collect_snapshot(include_processes=False)
        for fmt, expected_ext, marker in [
            ("json", "json", '"hostname"'),
            ("md", "md", "# NodeScope System Diagnostic Report"),
            ("txt", "txt", "NodeScope · Local System Snapshot"),
        ]:
            content, ctype, ext = format_export(snap, fmt)
            self.assertEqual(ext, expected_ext)
            self.assertIn(marker, content)
            self.assertTrue(len(ctype) > 0)

    def test_cli_card_plain(self):
        snap = collect_snapshot(include_processes=False)
        out = render_card(snap, theme="matrix", use_color=False)
        self.assertIn("NodeScope", out)
        self.assertIn("Trueaminm", out)
        self.assertIn("Memory", out)
        self.assertNotIn("\033[", out)


class TestServerAndSecurity(unittest.TestCase):
    def test_path_traversal_blocked(self):
        self.assertIsNone(_safe_static_path("/../../etc/passwd"))
        self.assertIsNone(_safe_static_path("/%2e%2e/nodescope.py"))
        self.assertIsNotNone(_safe_static_path("/"))

    def test_http_endpoints(self):
        server = create_server("127.0.0.1", 0)
        port = server.server_address[1]
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            base = f"http://127.0.0.1:{port}"
            with urllib.request.urlopen(f"{base}/api/health", timeout=3) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(resp.status, 200)
                self.assertEqual(data["service"], "NodeScope")
                self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
                self.assertEqual(resp.headers.get("X-Frame-Options"), "DENY")

            with urllib.request.urlopen(f"{base}/api/snapshot?procs=0", timeout=3) as resp:
                snap = json.loads(resp.read().decode("utf-8"))
                self.assertEqual(snap["mode"], "live")
                self.assertIn("cpu", snap)

            with urllib.request.urlopen(f"{base}/api/export?format=md", timeout=3) as resp:
                md = resp.read().decode("utf-8")
                self.assertIn("# NodeScope", md)

            with urllib.request.urlopen(f"{base}/", timeout=3) as resp:
                html = resp.read().decode("utf-8")
                self.assertIn("Node<span>Scope</span>", html)

            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(f"{base}/../nodescope.py", timeout=3)
            self.assertEqual(ctx.exception.code, 404)
        finally:
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    unittest.main()
