"""Export local system telemetry snapshots to JSON, Markdown, or plain text."""

from __future__ import annotations

import json
from typing import Any, Dict


def to_json(snapshot: Dict[str, Any]) -> str:
    return json.dumps(snapshot, indent=2, ensure_ascii=False)


def to_markdown(snapshot: Dict[str, Any]) -> str:
    os_i = snapshot.get("os", {})
    cpu = snapshot.get("cpu", {})
    mem = snapshot.get("memory", {})
    net = snapshot.get("network", {})
    disks = snapshot.get("disks", [])
    hw = snapshot.get("hardware", {})
    lines = [
        "# NodeScope System Diagnostic Report",
        "",
        f"- **Generated:** `{snapshot.get('timestamp', 'N/A')}`",
        f"- **Host:** `{os_i.get('hostname', 'N/A')}`",
        f"- **OS:** {os_i.get('distro', 'N/A')} (`{os_i.get('architecture', 'N/A')}`)",
        f"- **Kernel:** `{os_i.get('kernel', 'N/A')}`",
        f"- **Uptime:** `{os_i.get('uptime_human', 'N/A')}`",
        f"- **Python:** `{os_i.get('python_version', 'N/A')}` · Collector: `{os_i.get('collector', 'stdlib')}`",
        "",
        "## CPU & Memory",
        "",
        "| Metric | Value |",
        "| :--- | :--- |",
        f"| CPU Model | {cpu.get('model', 'N/A')} |",
        f"| Cores / Threads | {cpu.get('physical_cores', 'N/A')} / {cpu.get('logical_cores', 'N/A')} |",
        f"| CPU Usage | {cpu.get('usage_percent', 'N/A')}% |",
        f"| Load Average | {', '.join(str(x) for x in cpu.get('load_avg', [])) or 'N/A'} |",
        f"| RAM Usage | {mem.get('used_human', 'N/A')} / {mem.get('total_human', 'N/A')} ({mem.get('percent', 0)}%) |",
        f"| Swap Usage | {mem.get('swap_used_human', 'N/A')} / {mem.get('swap_total_human', 'N/A')} ({mem.get('swap_percent', 0)}%) |",
        "",
        "## Storage Partitions",
        "",
        "| Mount | Filesystem | Used | Total | Free | Usage |",
        "| :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for d in disks:
        lines.append(
            f"| `{d.get('mount')}` | `{d.get('fstype')}` | {d.get('used_human')} | {d.get('total_human')} | {d.get('free_human')} | {d.get('percent')}% |"
        )
    lines.extend([
        "",
        "## Network Totals",
        "",
        f"- **RX Total:** `{net.get('total_rx_human', 'N/A')}`",
        f"- **TX Total:** `{net.get('total_tx_human', 'N/A')}`",
        "",
        "## Hardware Notes",
        "",
    ])
    gpus = hw.get("gpus") or []
    lines.append(f"- **GPU:** {', '.join(gpus) if gpus else 'Not reported'}")
    bat = hw.get("battery")
    if bat:
        state = "Plugged in" if bat.get("plugged") else "On battery"
        lines.append(f"- **Battery:** {bat.get('percent')}% ({state})")
    else:
        lines.append("- **Battery:** Not present or unavailable")
    lines.append("")
    lines.append("_Report generated locally by NodeScope (Trueaminm)._")
    return "\n".join(lines) + "\n"


def to_text(snapshot: Dict[str, Any]) -> str:
    os_i = snapshot.get("os", {})
    cpu = snapshot.get("cpu", {})
    mem = snapshot.get("memory", {})
    net = snapshot.get("network", {})
    disks = snapshot.get("disks", [])
    rows = [
        "========================================",
        "  NodeScope · Local System Snapshot",
        "  Trueaminm  (https://github.com/Trueamin)",
        "========================================",
        f"Timestamp : {snapshot.get('timestamp', 'N/A')}",
        f"Host      : {os_i.get('hostname', 'N/A')}",
        f"OS        : {os_i.get('distro', 'N/A')}",
        f"Kernel    : {os_i.get('kernel', 'N/A')} ({os_i.get('architecture', 'N/A')})",
        f"Uptime    : {os_i.get('uptime_human', 'N/A')}",
        f"Collector : {os_i.get('collector', 'stdlib')} (Python {os_i.get('python_version', 'N/A')})",
        "----------------------------------------",
        f"CPU       : {cpu.get('model', 'N/A')}",
        f"Cores     : {cpu.get('physical_cores', 'N/A')} physical / {cpu.get('logical_cores', 'N/A')} logical",
        f"CPU Load  : {cpu.get('usage_percent', 'N/A')}%  load={cpu.get('load_avg', [])}",
        f"Memory    : {mem.get('used_human', 'N/A')} / {mem.get('total_human', 'N/A')} ({mem.get('percent', 0)}%)",
        f"Swap      : {mem.get('swap_used_human', 'N/A')} / {mem.get('swap_total_human', 'N/A')} ({mem.get('swap_percent', 0)}%)",
        f"Network   : RX {net.get('total_rx_human', 'N/A')} | TX {net.get('total_tx_human', 'N/A')}",
        "----------------------------------------",
        "Storage:",
    ]
    for d in disks:
        rows.append(f"  {d.get('mount'):<14} {d.get('used_human'):>9} / {d.get('total_human'):<9} ({d.get('percent')}%) [{d.get('fstype')}]")
    rows.append("========================================")
    return "\n".join(rows) + "\n"


def format_export(snapshot: Dict[str, Any], fmt: str) -> tuple[str, str, str]:
    f = (fmt or "json").lower()
    if f == "md" or f == "markdown":
        return to_markdown(snapshot), "text/markdown; charset=utf-8", "md"
    if f == "txt" or f == "text":
        return to_text(snapshot), "text/plain; charset=utf-8", "txt"
    return to_json(snapshot), "application/json; charset=utf-8", "json"
