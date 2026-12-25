"""Secure localhost HTTP server exposing NodeScope telemetry API and web UI."""

from __future__ import annotations

import json
import mimetypes
import os
import urllib.parse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Optional

from . import __version__
from .collector import collect_snapshot, get_processes
from .exporter import format_export

WEB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "web"))

MIME_EXTRA = {
    ".woff2": "font/woff2",
    ".woff": "font/woff",
    ".svg": "image/svg+xml",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".html": "text/html; charset=utf-8",
}


def _safe_static_path(url_path: str) -> Optional[str]:
    clean = url_path.split("?", 1)[0].split("#", 1)[0]
    if clean in ("/", ""):
        clean = "/index.html"
    rel = os.path.normpath(urllib.parse.unquote(clean).lstrip("/\\"))
    if rel.startswith("..") or os.path.isabs(rel):
        return None
    full = os.path.abspath(os.path.join(WEB_DIR, rel))
    if not (full == WEB_DIR or full.startswith(WEB_DIR + os.sep)):
        return None
    if not os.path.isfile(full):
        return None
    return full


class NodeScopeHandler(BaseHTTPRequestHandler):
    server_version = f"NodeScope/{__version__}"

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return  # Keep terminal output quiet unless debugging

    def _send_security_headers(self) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' data:; font-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self';",
        )

    def _send_bytes(self, status: int, body: bytes, content_type: str, extra_headers: Optional[dict] = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self._send_security_headers()
        if extra_headers:
            for k, v in extra_headers.items():
                self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        qs = urllib.parse.parse_qs(parsed.query)

        if path == "/api/health":
            payload = {"status": "ok", "service": "NodeScope", "version": __version__}
            self._send_bytes(HTTPStatus.OK, json.dumps(payload).encode("utf-8"), "application/json; charset=utf-8")
            return

        if path == "/api/snapshot":
            include_procs = qs.get("procs", ["1"])[0] != "0"
            try:
                limit = int(qs.get("limit", ["25"])[0])
            except ValueError:
                limit = 25
            snap = collect_snapshot(include_processes=include_procs, process_limit=limit)
            self._send_bytes(
                HTTPStatus.OK,
                json.dumps(snap, ensure_ascii=False).encode("utf-8"),
                "application/json; charset=utf-8",
            )
            return

        if path == "/api/processes":
            sort_by = qs.get("sort", ["memory"])[0]
            try:
                limit = int(qs.get("limit", ["30"])[0])
            except ValueError:
                limit = 30
            procs = get_processes(limit=limit, sort_by=sort_by)
            self._send_bytes(
                HTTPStatus.OK,
                json.dumps({"processes": procs}, ensure_ascii=False).encode("utf-8"),
                "application/json; charset=utf-8",
            )
            return

        if path == "/api/export":
            fmt = qs.get("format", ["json"])[0]
            snap = collect_snapshot(include_processes=False)
            content, ctype, ext = format_export(snap, fmt)
            self._send_bytes(
                HTTPStatus.OK,
                content.encode("utf-8"),
                ctype,
                extra_headers={"Content-Disposition": f'attachment; filename="nodescope-report.{ext}"'},
            )
            return

        # Serve static frontend files strictly from WEB_DIR
        target = _safe_static_path(path)
        if target is None:
            self._send_bytes(
                HTTPStatus.NOT_FOUND,
                json.dumps({"error": "Not found"}).encode("utf-8"),
                "application/json; charset=utf-8",
            )
            return

        ext = os.path.splitext(target)[1].lower()
        ctype = MIME_EXTRA.get(ext) or mimetypes.guess_type(target)[0] or "application/octet-stream"
        with open(target, "rb") as fh:
            data = fh.read()
        self._send_bytes(HTTPStatus.OK, data, ctype)


def create_server(host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), NodeScopeHandler)
