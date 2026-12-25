"""Cross-platform local system telemetry collector.

Uses Python standard library and OS interfaces (/proc, /sys, sysctl, ctypes)
by default. Automatically uses psutil when installed for richer metrics.
"""

from __future__ import annotations

import ctypes
import datetime
import os
import platform
import re
import shutil
import socket
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

try:
    import psutil  # type: ignore
except ImportError:
    psutil = None

SENSITIVE_ENV_RE = re.compile(
    r"(KEY|TOKEN|SECRET|PASS(WORD)?|AUTH|COOKIE|CREDENTIAL|PRIVATE|CERT|API)",
    re.IGNORECASE,
)

# Internal state for delta-based CPU & Network rate calculation
_prev_cpu_sample: Optional[Tuple[int, int]] = None
_prev_net_sample: Optional[Tuple[float, Dict[str, Tuple[int, int]]]] = None


def _run_cmd(cmd: List[str], timeout: float = 1.5) -> str:
    """Safely execute a read-only system command without invoking a shell."""
    try:
        res = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
        return res.stdout.strip() if res.returncode == 0 else ""
    except (OSError, subprocess.SubprocessError):
        return ""


def _read_text(path: str) -> str:
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def human_bytes(value: Optional[float]) -> str:
    if value is None or value < 0:
        return "N/A"
    size = float(value)
    for unit in ("B", "KiB", "MiB", "GiB", "TiB", "PiB"):
        if size < 1024.0 or unit == "PiB":
            return f"{size:.1f} {unit}" if unit != "B" else f"{int(size)} B"
        size /= 1024.0
    return f"{size:.1f} PiB"


def format_uptime(seconds: Optional[float]) -> str:
    if seconds is None or seconds < 0:
        return "N/A"
    total = int(seconds)
    days, rem = divmod(total, 86400)
    hours, rem = divmod(rem, 3600)
    minutes, secs = divmod(rem, 60)
    parts: List[str] = []
    if days:
        parts.append(f"{days}d")
    if hours or days:
        parts.append(f"{hours}h")
    parts.append(f"{minutes}m")
    if not days:
        parts.append(f"{secs}s")
    return " ".join(parts)


def _get_os_info() -> Dict[str, Any]:
    system = platform.system()
    release = platform.release()
    pretty = f"{system} {release}".strip()
    distro_id = system.lower()

    if system == "Linux":
        os_release = _read_text("/etc/os-release")
        kv: Dict[str, str] = {}
        for line in os_release.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                kv[k.strip()] = v.strip().strip('"')
        pretty = kv.get("PRETTY_NAME") or kv.get("NAME") or pretty
        distro_id = kv.get("ID", "linux")
    elif system == "Darwin":
        ver = platform.mac_ver()[0]
        pretty = f"macOS {ver}".strip() if ver else "macOS"
        distro_id = "macos"
    elif system == "Windows":
        pretty = f"Windows {platform.release()} ({platform.version()})"
        distro_id = "windows"

    uptime_sec = _get_uptime_seconds()
    boot_iso: Optional[str] = None
    if uptime_sec is not None:
        boot_ts = time.time() - uptime_sec
        boot_iso = datetime.datetime.fromtimestamp(boot_ts).strftime("%Y-%m-%d %H:%M:%S")

    return {
        "system": system,
        "distro": pretty,
        "distro_id": distro_id,
        "kernel": release,
        "architecture": platform.machine() or "unknown",
        "hostname": socket.gethostname() or "localhost",
        "fqdn": socket.getfqdn() or socket.gethostname() or "localhost",
        "python_version": platform.python_version(),
        "uptime_seconds": round(uptime_sec, 1) if uptime_sec is not None else None,
        "uptime_human": format_uptime(uptime_sec),
        "boot_time": boot_iso,
        "collector": "psutil" if psutil is not None else "stdlib",
    }


def _get_uptime_seconds() -> Optional[float]:
    if psutil is not None:
        try:
            return max(0.0, time.time() - float(psutil.boot_time()))
        except Exception:
            pass
    system = platform.system()
    if system == "Linux":
        raw = _read_text("/proc/uptime").split()
        if raw:
            try:
                return float(raw[0])
            except ValueError:
                return None
    if system == "Windows":
        try:
            ms = ctypes.windll.kernel32.GetTickCount64()  # type: ignore[attr-defined]
            return float(ms) / 1000.0
        except Exception:
            return None
    if system == "Darwin":
        out = _run_cmd(["sysctl", "-n", "kern.boottime"])
        m = re.search(r"sec\s*=\s*(\d+)", out)
        if m:
            return max(0.0, time.time() - float(m.group(1)))
    return None


def _get_cpu_model() -> str:
    system = platform.system()
    if system == "Linux":
        txt = _read_text("/proc/cpuinfo")
        for line in txt.splitlines():
            if line.lower().startswith(("model name", "hardware", "processor model")):
                parts = line.split(":", 1)
                if len(parts) == 2 and parts[1].strip() and parts[1].strip().lower() != "unknown":
                    return parts[1].strip()
    elif system == "Darwin":
        out = _run_cmd(["sysctl", "-n", "machdep.cpu.brand_string"])
        if out:
            return out
    elif system == "Windows":
        out = _run_cmd(
            ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"]
        )
        if out:
            return out.splitlines()[0].strip()
    proc = platform.processor()
    return proc.strip() if proc else f"{platform.machine() or 'Unknown'} Processor"


def _linux_cpu_percent() -> Optional[float]:
    global _prev_cpu_sample
    line = _read_text("/proc/stat").splitlines()
    if not line:
        return None
    first = line[0].split()
    if len(first) < 5 or first[0] != "cpu":
        return None
    try:
        vals = [int(x) for x in first[1:]]
    except ValueError:
        return None
    idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
    total = sum(vals)
    if _prev_cpu_sample is None:
        _prev_cpu_sample = (total, idle)
        # Take a short non-blocking fallback sample on first call
        time.sleep(0.08)
        line2 = _read_text("/proc/stat").splitlines()
        if line2:
            f2 = line2[0].split()
            if len(f2) >= 5 and f2[0] == "cpu":
                v2 = [int(x) for x in f2[1:]]
                idle2 = v2[3] + (v2[4] if len(v2) > 4 else 0)
                total2 = sum(v2)
                dt = total2 - total
                di = idle2 - idle
                _prev_cpu_sample = (total2, idle2)
                if dt > 0:
                    return round(max(0.0, min(100.0, (1.0 - di / dt) * 100.0)), 1)
        return 0.0
    pt, pi = _prev_cpu_sample
    _prev_cpu_sample = (total, idle)
    dt = total - pt
    di = idle - pi
    if dt <= 0:
        return 0.0
    return round(max(0.0, min(100.0, (1.0 - di / dt) * 100.0)), 1)


def _get_cpu_info() -> Dict[str, Any]:
    logical = os.cpu_count() or 1
    physical: Optional[int] = None
    freq_mhz: Optional[float] = None
    usage_pct: Optional[float] = None
    load_avg: List[float] = []

    if hasattr(os, "getloadavg"):
        try:
            load_avg = [round(x, 2) for x in os.getloadavg()]
        except OSError:
            load_avg = []

    if psutil is not None:
        try:
            physical = psutil.cpu_count(logical=False)
            freq = psutil.cpu_freq()
            if freq and freq.current:
                freq_mhz = round(float(freq.current), 0)
            usage_pct = round(float(psutil.cpu_percent(interval=None)), 1)
        except Exception:
            pass

    if platform.system() == "Linux":
        if usage_pct is None:
            usage_pct = _linux_cpu_percent()
        cpuinfo = _read_text("/proc/cpuinfo")
        if freq_mhz is None:
            mhz_vals = [
                float(m.group(1))
                for m in re.finditer(r"cpu MHz\s*:\s*([\d.]+)", cpuinfo)
            ]
            if mhz_vals:
                freq_mhz = round(sum(mhz_vals) / len(mhz_vals), 0)
        if physical is None:
            core_ids = set()
            phys_id = "0"
            for line in cpuinfo.splitlines():
                if line.startswith("physical id"):
                    phys_id = line.split(":", 1)[1].strip()
                elif line.startswith("core id"):
                    core_ids.add((phys_id, line.split(":", 1)[1].strip()))
            if core_ids:
                physical = len(core_ids)

    return {
        "model": _get_cpu_model(),
        "logical_cores": logical,
        "physical_cores": physical or logical,
        "freq_mhz": freq_mhz,
        "usage_percent": usage_pct,
        "load_avg": load_avg,
    }


def _get_memory_info() -> Dict[str, Any]:
    total = available = used = cached = swap_total = swap_used = 0
    if psutil is not None:
        try:
            vm = psutil.virtual_memory()
            sw = psutil.swap_memory()
            total = int(vm.total)
            available = int(vm.available)
            used = int(vm.total - vm.available)
            cached = int(getattr(vm, "cached", 0))
            swap_total = int(sw.total)
            swap_used = int(sw.used)
        except Exception:
            total = 0

    if total == 0 and platform.system() == "Linux":
        mem = _read_text("/proc/meminfo")
        parsed: Dict[str, int] = {}
        for line in mem.splitlines():
            m = re.match(r"^(\w+):\s+(\d+)\s*kB", line)
            if m:
                parsed[m.group(1)] = int(m.group(2)) * 1024
        total = parsed.get("MemTotal", 0)
        available = parsed.get("MemAvailable", parsed.get("MemFree", 0))
        cached = parsed.get("Cached", 0) + parsed.get("Buffers", 0)
        used = max(0, total - available)
        swap_total = parsed.get("SwapTotal", 0)
        swap_free = parsed.get("SwapFree", 0)
        swap_used = max(0, swap_total - swap_free)

    elif total == 0 and platform.system() == "Windows":
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        try:
            stat = MEMORYSTATUSEX()
            stat.dwLength = ctypes.sizeof(stat)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(stat))  # type: ignore[attr-defined]
            total = int(stat.ullTotalPhys)
            available = int(stat.ullAvailPhys)
            used = max(0, total - available)
            swap_total = max(0, int(stat.ullTotalPageFile) - total)
            swap_free = max(0, int(stat.ullAvailPageFile) - available)
            swap_used = max(0, swap_total - swap_free)
        except Exception:
            pass

    elif total == 0 and platform.system() == "Darwin":
        out_total = _run_cmd(["sysctl", "-n", "hw.memsize"])
        if out_total.isdigit():
            total = int(out_total)
        vm_out = _run_cmd(["vm_stat"])
        page_m = re.search(r"page size of (\d+) bytes", vm_out)
        page_size = int(page_m.group(1)) if page_m else 4096
        free_pages = 0
        for key in ("Pages free", "Pages speculative", "Pages inactive"):
            m = re.search(rf"{key}:\s+(\d+)", vm_out)
            if m:
                free_pages += int(m.group(1))
        available = min(total, free_pages * page_size)
        used = max(0, total - available)

    pct = round((used / total) * 100.0, 1) if total > 0 else 0.0
    swap_pct = round((swap_used / swap_total) * 100.0, 1) if swap_total > 0 else 0.0
    return {
        "total_bytes": total,
        "used_bytes": used,
        "available_bytes": available,
        "cached_bytes": cached,
        "percent": pct,
        "swap_total_bytes": swap_total,
        "swap_used_bytes": swap_used,
        "swap_percent": swap_pct,
        "total_human": human_bytes(total),
        "used_human": human_bytes(used),
        "available_human": human_bytes(available),
        "swap_total_human": human_bytes(swap_total),
        "swap_used_human": human_bytes(swap_used),
    }


def _get_disks_info() -> List[Dict[str, Any]]:
    disks: List[Dict[str, Any]] = []
    seen_mounts = set()

    if psutil is not None:
        try:
            for part in psutil.disk_partitions(all=False):
                if part.mountpoint in seen_mounts:
                    continue
                if part.fstype in ("squashfs", "tmpfs", "devtmpfs"):
                    continue
                try:
                    usage = psutil.disk_usage(part.mountpoint)
                except OSError:
                    continue
                if usage.total <= 0:
                    continue
                seen_mounts.add(part.mountpoint)
                disks.append({
                    "device": part.device,
                    "mount": part.mountpoint,
                    "fstype": part.fstype or "unknown",
                    "total_bytes": int(usage.total),
                    "used_bytes": int(usage.used),
                    "free_bytes": int(usage.free),
                    "percent": round(float(usage.percent), 1),
                    "total_human": human_bytes(usage.total),
                    "used_human": human_bytes(usage.used),
                    "free_human": human_bytes(usage.free),
                })
        except Exception:
            pass

    if not disks and platform.system() == "Linux":
        mounts = _read_text("/proc/mounts").splitlines()
        ignore_fs = {"proc", "sysfs", "tmpfs", "devtmpfs", "devpts", "cgroup", "cgroup2",
                     "squashfs", "overlay", "pstore", "securityfs", "debugfs", "tracefs",
                     "fusectl", "configfs", "mqueue", "hugetlbfs", "autofs", "bpf", "binfmt_misc"}
        for line in mounts:
            parts = line.split()
            if len(parts) < 3:
                continue
            dev, mount, fstype = parts[0], parts[1], parts[2]
            if fstype in ignore_fs or mount in seen_mounts:
                continue
            if not dev.startswith("/dev/") and mount != "/":
                continue
            try:
                u = shutil.disk_usage(mount)
            except OSError:
                continue
            if u.total <= 0:
                continue
            seen_mounts.add(mount)
            disks.append({
                "device": dev,
                "mount": mount,
                "fstype": fstype,
                "total_bytes": int(u.total),
                "used_bytes": int(u.used),
                "free_bytes": int(u.free),
                "percent": round((u.used / u.total) * 100.0, 1),
                "total_human": human_bytes(u.total),
                "used_human": human_bytes(u.used),
                "free_human": human_bytes(u.free),
            })

    if not disks:
        targets = [os.path.abspath(os.sep)]
        if platform.system() == "Windows":
            targets = [f"{chr(c)}:" + os.sep for c in range(ord("C"), ord("Z") + 1) if os.path.exists(f"{chr(c)}:" + os.sep)]
        for t in targets:
            try:
                u = shutil.disk_usage(t)
                if u.total <= 0:
                    continue
                disks.append({
                    "device": t,
                    "mount": t,
                    "fstype": "local",
                    "total_bytes": int(u.total),
                    "used_bytes": int(u.used),
                    "free_bytes": int(u.free),
                    "percent": round((u.used / u.total) * 100.0, 1),
                    "total_human": human_bytes(u.total),
                    "used_human": human_bytes(u.used),
                    "free_human": human_bytes(u.free),
                })
            except OSError:
                continue

    return disks[:16]


def _get_network_info() -> Dict[str, Any]:
    global _prev_net_sample
    now = time.time()
    counters: Dict[str, Tuple[int, int]] = {}
    addrs_map: Dict[str, List[str]] = {}
    state_map: Dict[str, str] = {}

    if psutil is not None:
        try:
            io_map = psutil.net_io_counters(pernic=True)
            for name, st in io_map.items():
                counters[name] = (int(st.bytes_recv), int(st.bytes_sent))
            if_addrs = psutil.net_if_addrs()
            for name, lst in if_addrs.items():
                addrs_map[name] = [
                    a.address for a in lst if a.family in (socket.AF_INET, socket.AF_INET6)
                ]
            if_stats = psutil.net_if_stats()
            for name, st in if_stats.items():
                state_map[name] = "up" if st.isup else "down"
        except Exception:
            pass

    if not counters and platform.system() == "Linux":
        net_dev = _read_text("/proc/net/dev").splitlines()
        for line in net_dev[2:]:
            if ":" not in line:
                continue
            name, rest = line.split(":", 1)
            name = name.strip()
            cols = rest.split()
            if len(cols) >= 10:
                try:
                    counters[name] = (int(cols[0]), int(cols[8]))
                except ValueError:
                    pass
            oper = _read_text(f"/sys/class/net/{name}/operstate").strip()
            if oper:
                state_map[name] = oper

        ip_out = _run_cmd(["ip", "-o", "addr", "show"])
        for line in ip_out.splitlines():
            parts = line.split()
            if len(parts) >= 4 and parts[2] in ("inet", "inet6"):
                iface = parts[1]
                ip_val = parts[3].split("/")[0]
                addrs_map.setdefault(iface, []).append(ip_val)

    total_rx = sum(v[0] for k, v in counters.items() if k != "lo")
    total_tx = sum(v[1] for k, v in counters.items() if k != "lo")
    rx_rate = 0.0
    tx_rate = 0.0

    if _prev_net_sample is not None:
        prev_t, prev_c = _prev_net_sample
        dt = now - prev_t
        if dt > 0.05:
            for k, (rx, tx) in counters.items():
                if k == "lo" or k not in prev_c:
                    continue
                prx, ptx = prev_c[k]
                if rx >= prx:
                    rx_rate += (rx - prx) / dt
                if tx >= ptx:
                    tx_rate += (tx - ptx) / dt

    _prev_net_sample = (now, counters)

    interfaces: List[Dict[str, Any]] = []
    for name in sorted(set(list(counters.keys()) + list(addrs_map.keys()))):
        rx, tx = counters.get(name, (0, 0))
        interfaces.append({
            "name": name,
            "state": state_map.get(name, "unknown"),
            "addresses": addrs_map.get(name, [])[:4],
            "rx_bytes": rx,
            "tx_bytes": tx,
            "rx_human": human_bytes(rx),
            "tx_human": human_bytes(tx),
        })

    return {
        "interfaces": interfaces[:12],
        "total_rx_bytes": total_rx,
        "total_tx_bytes": total_tx,
        "total_rx_human": human_bytes(total_rx),
        "total_tx_human": human_bytes(total_tx),
        "rx_rate_bps": round(rx_rate, 1),
        "tx_rate_bps": round(tx_rate, 1),
    }


def _get_sensors_and_gpu() -> Dict[str, Any]:
    battery: Optional[Dict[str, Any]] = None
    temperatures: List[Dict[str, Any]] = []
    gpus: List[str] = []

    if psutil is not None:
        try:
            bat = psutil.sensors_battery()
            if bat is not None:
                battery = {
                    "percent": round(float(bat.percent), 1),
                    "plugged": bool(bat.power_plugged),
                }
        except Exception:
            pass
        try:
            if hasattr(psutil, "sensors_temperatures"):
                temps = psutil.sensors_temperatures() or {}
                for chip, entries in temps.items():
                    for ent in entries[:3]:
                        temperatures.append({
                            "label": f"{chip}:{ent.label or 'sensor'}",
                            "celsius": round(float(ent.current), 1),
                        })
        except Exception:
            pass

    if platform.system() == "Linux":
        if battery is None:
            ps_dir = "/sys/class/power_supply"
            if os.path.isdir(ps_dir):
                for entry in sorted(os.listdir(ps_dir)):
                    if entry.upper().startswith("BAT"):
                        cap = _read_text(os.path.join(ps_dir, entry, "capacity")).strip()
                        stat = _read_text(os.path.join(ps_dir, entry, "status")).strip()
                        if cap.isdigit():
                            battery = {
                                "percent": float(cap),
                                "plugged": stat.lower() in ("charging", "full", "not charging"),
                                "status": stat,
                            }
                            break
        if not temperatures:
            th_dir = "/sys/class/thermal"
            if os.path.isdir(th_dir):
                for entry in sorted(os.listdir(th_dir)):
                    if not entry.startswith("thermal_zone"):
                        continue
                    t_raw = _read_text(os.path.join(th_dir, entry, "temp")).strip()
                    t_type = _read_text(os.path.join(th_dir, entry, "type")).strip() or entry
                    if t_raw.isdigit():
                        c = int(t_raw) / 1000.0 if int(t_raw) > 200 else float(t_raw)
                        temperatures.append({"label": t_type, "celsius": round(c, 1)})
                    if len(temperatures) >= 6:
                        break
        lspci_out = _run_cmd(["lspci"])
        for line in lspci_out.splitlines():
            if re.search(r"(VGA|3D|Display)", line, re.IGNORECASE):
                parts = line.split(":", 2)
                if len(parts) == 3:
                    gpus.append(parts[2].strip())
    elif platform.system() == "Windows":
        out = _run_cmd(
            ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name"]
        )
        gpus = [x.strip() for x in out.splitlines() if x.strip()][:4]
    elif platform.system() == "Darwin":
        out = _run_cmd(["system_profiler", "SPDisplaysDataType"])
        for line in out.splitlines():
            if "Chipset Model:" in line:
                gpus.append(line.split(":", 1)[1].strip())

    return {
        "battery": battery,
        "temperatures": temperatures[:8],
        "gpus": gpus[:4],
    }


def _get_safe_env_summary() -> Dict[str, Any]:
    """Expose count & safe metadata only; never leak secret env values."""
    total = len(os.environ)
    redacted = sum(1 for k in os.environ if SENSITIVE_ENV_RE.search(k))
    safe_keys = ["SHELL", "TERM", "LANG", "LC_ALL", "USER", "USERNAME", "LOGNAME", "DESKTOP_SESSION", "XDG_SESSION_TYPE"]
    safe_vals: Dict[str, str] = {}
    for k in safe_keys:
        if k in os.environ and os.environ[k]:
            safe_vals[k] = os.environ[k][:80]
    path_val = os.environ.get("PATH", "")
    path_entries = len([p for p in path_val.split(os.pathsep) if p])
    return {
        "total_vars": total,
        "redacted_sensitive_vars": redacted,
        "path_entries": path_entries,
        "safe_vars": safe_vals,
    }


def get_processes(limit: int = 25, sort_by: str = "memory") -> List[Dict[str, Any]]:
    """Collect active local processes safely across OS platforms."""
    limit = max(5, min(100, int(limit)))
    procs: List[Dict[str, Any]] = []

    if psutil is not None:
        try:
            for p in psutil.process_iter(["pid", "name", "username", "status", "cpu_percent", "memory_percent"]):
                info = p.info
                procs.append({
                    "pid": int(info.get("pid") or 0),
                    "name": str(info.get("name") or "unknown")[:48],
                    "user": str(info.get("username") or "-")[:24],
                    "status": str(info.get("status") or "-")[:16],
                    "cpu_percent": round(float(info.get("cpu_percent") or 0.0), 1),
                    "memory_percent": round(float(info.get("memory_percent") or 0.0), 1),
                })
        except Exception:
            procs = []

    if not procs and platform.system() in ("Linux", "Darwin"):
        out = _run_cmd(["ps", "-eo", "pid,user,pcpu,pmem,stat,comm"])
        lines = out.splitlines()
        for line in lines[1:]:
            parts = line.split(None, 5)
            if len(parts) < 6:
                continue
            try:
                procs.append({
                    "pid": int(parts[0]),
                    "user": parts[1][:24],
                    "cpu_percent": round(float(parts[2]), 1),
                    "memory_percent": round(float(parts[3]), 1),
                    "status": parts[4][:16],
                    "name": parts[5][:48],
                })
            except ValueError:
                continue

    if not procs and platform.system() == "Windows":
        out = _run_cmd(["tasklist", "/FO", "CSV", "/NH"])
        for line in out.splitlines()[:limit]:
            cols = [c.strip().strip('"') for c in line.split('","')]
            if len(cols) >= 5 and cols[1].isdigit():
                procs.append({
                    "pid": int(cols[1]),
                    "name": cols[0][:48],
                    "user": "-",
                    "status": cols[2][:16],
                    "cpu_percent": 0.0,
                    "memory_percent": 0.0,
                })

    key = "cpu_percent" if sort_by == "cpu" else ("pid" if sort_by == "pid" else "memory_percent")
    procs.sort(key=lambda item: item.get(key, 0), reverse=(key != "pid"))
    return procs[:limit]


def build_alerts(cpu: Dict[str, Any], mem: Dict[str, Any], disks: List[Dict[str, Any]]) -> List[Dict[str, str]]:
    alerts: List[Dict[str, str]] = []
    cpu_pct = cpu.get("usage_percent") or 0.0
    if cpu_pct >= 85:
        alerts.append({"level": "crit", "code": "cpu_high", "detail": f"CPU {cpu_pct:.1f}%"})
    elif cpu_pct >= 65:
        alerts.append({"level": "warn", "code": "cpu_warm", "detail": f"CPU {cpu_pct:.1f}%"})
    if mem.get("percent", 0) >= 85:
        alerts.append({"level": "crit", "code": "mem_high", "detail": f"RAM {mem['percent']:.1f}%"})
    elif mem.get("percent", 0) >= 70:
        alerts.append({"level": "warn", "code": "mem_warm", "detail": f"RAM {mem['percent']:.1f}%"})
    for d in disks:
        if d.get("percent", 0) >= 90:
            alerts.append({"level": "crit", "code": "disk_high", "detail": f"{d['mount']} {d['percent']:.1f}%"})
        elif d.get("percent", 0) >= 80:
            alerts.append({"level": "warn", "code": "disk_warm", "detail": f"{d['mount']} {d['percent']:.1f}%"})
    return alerts


def collect_snapshot(include_processes: bool = True, process_limit: int = 25) -> Dict[str, Any]:
    """Return a complete, JSON-serializable local system telemetry snapshot."""
    os_info = _get_os_info()
    cpu_info = _get_cpu_info()
    mem_info = _get_memory_info()
    disks_info = _get_disks_info()
    net_info = _get_network_info()
    hw_info = _get_sensors_and_gpu()
    env_info = _get_safe_env_summary()
    alerts = build_alerts(cpu_info, mem_info, disks_info)

    snap: Dict[str, Any] = {
        "timestamp": datetime.datetime.now().isoformat(timespec="seconds"),
        "mode": "live",
        "os": os_info,
        "cpu": cpu_info,
        "memory": mem_info,
        "disks": disks_info,
        "network": net_info,
        "hardware": hw_info,
        "environment": env_info,
        "alerts": alerts,
    }
    if include_processes:
        snap["processes"] = get_processes(limit=process_limit)
    return snap
