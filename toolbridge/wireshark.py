"""Wireshark connector: list capture interfaces (dumpcap -D), capture a short, bounded sample into the user's sandbox, summarise a capture.
Server mode: non-administrators may capture on loopback interfaces only (a shared server must not expose other people's traffic)."""
import os
import re
import shutil
import time
from typing import Callable, Optional

from toolbridge import inventory, safe
from toolbridge.safe import ToolError

MAX_SECONDS, MAX_PACKETS = 30, 1000
FILTER_RE = re.compile(r"^[A-Za-z0-9 .:/()_\-!=<>&|]{0,100}$")           # BPF capture-filter characters; passed as ONE argument, never a shell string
IF_RE = re.compile(r"^(\d+)\.\s+(.*?)(?:\s+\((.*)\))?\s*$")


def _exe(name: str, osname: Optional[str], which: Callable = shutil.which) -> str:
    import platform
    key = "wireshark"
    for cand in (name, "dumpcap" if name == "tshark" else "tshark"):
        p = which(cand)
        if p:
            return p
    p = inventory.find(key, osname or platform.system(), which)
    if not p:
        raise ToolError("Wireshark (dumpcap/tshark) is not installed on the machine running this app")
    return p


def parse_interfaces(text: str) -> list:
    out = []
    for line in text.splitlines():
        m = IF_RE.match(line.strip())
        if m:
            name, desc = m.group(2), m.group(3) or ""
            out.append({"index": int(m.group(1)), "name": name, "description": desc, "loopback": bool(re.search(r"loopback|^lo\d*$|^lo0$|npf_loopback", f"{name} {desc}", re.I))})
    return out


def interfaces(osname: Optional[str] = None, which: Callable = shutil.which, run: Callable = safe.run) -> list:
    r = run([_exe("dumpcap", osname, which), "-D"], timeout=12)
    if r["rc"] != 0:
        raise ToolError("could not list interfaces: " + (r["err"].strip()[:200] or "no output") + " (Windows: install Npcap; Linux: grant dumpcap capture rights)")
    return parse_interfaces(r["out"])


def validate_capture(index, seconds, packets, capfilter: str = "") -> tuple:
    try:
        i, s, n = int(index), int(seconds), int(packets)
    except (TypeError, ValueError):
        raise ToolError("interface, seconds and packets must be whole numbers") from None
    if i < 1 or not 1 <= s <= MAX_SECONDS or not 1 <= n <= MAX_PACKETS:
        raise ToolError(f"limits: interface >= 1, 1-{MAX_SECONDS} seconds, 1-{MAX_PACKETS} packets")
    if not FILTER_RE.match(capfilter or ""):
        raise ToolError("capture filter contains characters that are not allowed")
    return i, s, n, (capfilter or "").strip()


def capture(index, seconds, packets, user: str, capfilter: str = "", is_admin: bool = False, osname: Optional[str] = None, which: Callable = shutil.which, run: Callable = safe.run) -> dict:
    i, s, n, flt = validate_capture(index, seconds, packets, capfilter)
    ifs = interfaces(osname, which, run)
    chosen = next((x for x in ifs if x["index"] == i), None)
    if not chosen:
        raise ToolError("no such interface")
    if safe.mode() == "server" and not is_admin and not chosen["loopback"]:
        raise ToolError("on a shared server only loopback capture is allowed for non-administrators")
    out = os.path.join(safe.sandbox(user), f"capture_{time.strftime('%Y%m%d_%H%M%S')}.pcapng")
    args = [_exe("dumpcap", osname, which), "-i", str(i), "-a", f"duration:{s}", "-c", str(n), "-w", out] + (["-f", flt] if flt else [])
    r = run(args, timeout=s + 15)
    ok = os.path.exists(out) and os.path.getsize(out) > 0
    return {"ok": ok, "path": out if ok else "", "bytes": os.path.getsize(out) if ok else 0, "rc": r["rc"], "message": (r["err"].strip() or r["out"].strip())[:400], "interface": chosen["name"]}


def summarize(path: str, user: str, limit: int = 200, osname: Optional[str] = None, which: Callable = shutil.which, run: Callable = safe.run) -> list:
    if not safe.inside(path, safe.sandbox(user)) or not os.path.isfile(path):
        raise ToolError("only captures in your own sandbox can be read")
    fields = ["frame.number", "frame.time_relative", "ip.src", "ip.dst", "_ws.col.Protocol", "frame.len", "_ws.col.Info"]
    args = [_exe("tshark", osname, which), "-r", path, "-c", str(max(1, min(int(limit), 500))), "-T", "fields", "-E", "separator=\t"]
    for f in fields:
        args += ["-e", f]
    r = run(args, timeout=30)
    if r["rc"] != 0:
        raise ToolError("tshark could not read the file: " + r["err"].strip()[:200])
    rows = []
    for line in r["out"].splitlines():
        p = (line.split("\t") + [""] * 7)[:7]
        rows.append(dict(zip(["No", "Time", "Source", "Destination", "Protocol", "Length", "Info"], p)))
    return rows
