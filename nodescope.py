#!/usr/bin/env python3
"""NodeScope — Local system information and live telemetry viewer.

Run without arguments to launch the local web dashboard on 127.0.0.1:8765,
or use --cli / --watch / --json for terminal output.
"""

from __future__ import annotations

import argparse
import sys
import webbrowser

from nodescope import __version__
from nodescope.cli import render_card, watch_loop
from nodescope.collector import collect_snapshot
from nodescope.exporter import format_export
from nodescope.server import create_server


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="nodescope",
        description="Local system information and live telemetry viewer by Trueaminm.",
    )
    parser.add_argument("--version", action="version", version=f"NodeScope {__version__}")
    parser.add_argument("--cli", action="store_true", help="Print a terminal system summary card and exit")
    parser.add_argument("--watch", action="store_true", help="Continuously refresh the terminal card")
    parser.add_argument("--interval", type=float, default=2.0, help="Refresh interval in seconds for --watch")
    parser.add_argument("--json", action="store_true", help="Output a single JSON snapshot to stdout")
    parser.add_argument("--export", choices=["json", "md", "txt"], help="Write a diagnostic report to stdout")
    parser.add_argument("--theme", choices=["matrix", "amber", "cyan", "dracula"], default="matrix", help="ANSI theme for CLI mode")
    parser.add_argument("--no-color", action="store_true", help="Disable ANSI colors in CLI output")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address for web dashboard (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Port for web dashboard (default: 8765)")
    parser.add_argument("--open", action="store_true", help="Open the dashboard URL automatically in your browser")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    if args.json:
        snap = collect_snapshot(include_processes=True)
        content, _, _ = format_export(snap, "json")
        print(content)
        return 0

    if args.export:
        snap = collect_snapshot(include_processes=True)
        content, _, _ = format_export(snap, args.export)
        print(content, end="")
        return 0

    if args.watch:
        watch_loop(interval=args.interval, theme=args.theme)
        return 0

    if args.cli:
        snap = collect_snapshot(include_processes=False)
        print(render_card(snap, theme=args.theme, use_color=not args.no_color))
        return 0

    server = create_server(host=args.host, port=args.port)
    actual_port = server.server_address[1]
    url = f"http://{args.host}:{actual_port}"
    print(f"NodeScope v{__version__} listening on {url}")
    print("Press Ctrl+C to stop.")
    if args.open:
        try:
            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nNodeScope stopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
