"""Terminal CLI renderer for NodeScope with ANSI color themes."""

from __future__ import annotations

import os
import sys
import time
from typing import Dict

from .collector import collect_snapshot

THEMES: Dict[str, tuple[str, str]] = {
    "matrix": ("\033[38;2;71;255;153m", "\033[38;2;77;223;250m"),
    "amber": ("\033[38;2;255;191;86m", "\033[38;2;255;140;99m"),
    "cyan": ("\033[38;2;87;231;255m", "\033[38;2;169;154;255m"),
    "dracula": ("\033[38;2;196;160;255m", "\033[38;2;255;134;197m"),
}
RESET = "\033[0m"
DIM = "\033[38;2;146;167;182m"
BOLD = "\033[1m"

BAT_ART = [
    "   /\\        /\\   ",
    "  /  \\  /\\  /  \\  ",
    " / /\\ \\/  \\/ /\\ \\ ",
    "/ /  \\      /  \\ \\",
    "\\/    \\    /    \\/",
    "       \\  /       ",
    "        \\/        ",
]


def _bar(pct: float, width: int = 18, color: str = "", dim: str = "", rst: str = "") -> str:
    pct = max(0.0, min(100.0, pct))
    filled = int(round((pct / 100.0) * width))
    return f"{color}{'█' * filled}{dim}{'░' * (width - filled)}{rst}"


def render_card(snapshot: Dict, theme: str = "matrix", use_color: bool = True) -> str:
    if not use_color or not sys.stdout.isatty():
        p = s = rst = dm = bd = ""
    else:
        p, s = THEMES.get(theme, THEMES["matrix"])
        rst, dm, bd = RESET, DIM, BOLD

    os_i = snapshot.get("os", {})
    cpu = snapshot.get("cpu", {})
    mem = snapshot.get("memory", {})
    net = snapshot.get("network", {})
    disks = snapshot.get("disks", [])
    hw = snapshot.get("hardware", {})

    root_disk = disks[0] if disks else None
    cpu_pct = float(cpu.get("usage_percent") or 0.0)
    mem_pct = float(mem.get("percent") or 0.0)

    info_lines = [
        f"{p}{bd}NodeScope{rst} {dm}· Trueaminm (github.com/Trueamin){rst}",
        f"{dm}{'─' * 46}{rst}",
        f"{s}Host{rst}      : {os_i.get('hostname', 'N/A')}  {dm}({os_i.get('collector', 'stdlib')}){rst}",
        f"{s}OS{rst}        : {os_i.get('distro', 'N/A')}",
        f"{s}Kernel{rst}    : {os_i.get('kernel', 'N/A')} [{os_i.get('architecture', 'N/A')}]",
        f"{s}Uptime{rst}    : {os_i.get('uptime_human', 'N/A')}",
        f"{s}CPU{rst}       : {str(cpu.get('model', 'N/A'))[:42]}",
        f"{s}CPU Load{rst}  : {_bar(cpu_pct, 16, p, dm, rst)} {cpu_pct:5.1f}%  {dm}({cpu.get('physical_cores')}/{cpu.get('logical_cores')} cores){rst}",
        f"{s}Memory{rst}    : {_bar(mem_pct, 16, p, dm, rst)} {mem_pct:5.1f}%  {dm}{mem.get('used_human')} / {mem.get('total_human')}{rst}",
    ]
    if root_disk:
        dpct = float(root_disk.get("percent") or 0.0)
        info_lines.append(
            f"{s}Storage{rst}   : {_bar(dpct, 16, p, dm, rst)} {dpct:5.1f}%  {dm}{root_disk.get('mount')} ({root_disk.get('used_human')}/{root_disk.get('total_human')}){rst}"
        )
    info_lines.append(f"{s}Network{rst}   : RX {net.get('total_rx_human', 'N/A')}  |  TX {net.get('total_tx_human', 'N/A')}")
    if hw.get("gpus"):
        info_lines.append(f"{s}GPU{rst}       : {hw['gpus'][0][:42]}")

    out = []
    rows = max(len(BAT_ART), len(info_lines))
    for i in range(rows):
        art = BAT_ART[i] if i < len(BAT_ART) else " " * len(BAT_ART[0])
        txt = info_lines[i] if i < len(info_lines) else ""
        out.append(f"  {p}{art}{rst}   {txt}")
    return "\n".join(out)


def watch_loop(interval: float = 2.0, theme: str = "matrix") -> None:
    interval = max(0.5, float(interval))
    try:
        while True:
            snap = collect_snapshot(include_processes=False)
            if sys.stdout.isatty():
                os.system("cls" if os.name == "nt" else "clear")
            print(render_card(snap, theme=theme))
            print(f"\n  {DIM}Updated {snap['timestamp']} · Refresh every {interval:.1f}s · Press Ctrl+C to exit{RESET}")
            time.sleep(interval)
    except KeyboardInterrupt:
        print("\nStopped.")
