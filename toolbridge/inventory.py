"""Detect the ten items: Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker, Packet Tracer, CPU virtualization, RAM, free disk.
Every row: {name, kind, status ok|warn|missing|info, detail, path, version, fix}. Version commands are the tools' own
documented flags; they are best-effort - verify against the tool if a version shows as unreadable."""
import glob as _glob
import json
import os
import platform
import re
import shutil
import urllib.request
from typing import Callable, Optional

from toolbridge import safe, system

HERE = os.path.dirname(safe.ROOT) if False else safe.ROOT
try:
    MIN = json.load(open(os.path.join(safe.ROOT, "realtools", "tools_matrix.json"), encoding="utf-8"))["minimums_used_by_env_check"]
except Exception:                                                          # noqa: BLE001
    MIN = {"wireshark": "4.0", "gns3": "2.2", "ram_gb": 8, "free_disk_gb": 20}

WIN = r"C:\Program Files"
EXE = {"wireshark": ["dumpcap", "tshark"], "gns3server": ["gns3server"], "gns3gui": ["gns3"], "dynamips": ["dynamips"], "vpcs": ["vpcs"], "ubridge": ["ubridge"],
       "docker": ["docker"], "packettracer": ["PacketTracer", "PacketTracer7", "PacketTracer8", "packettracer"]}
DIRS = {
    "Windows": {"wireshark": [WIN + r"\Wireshark"], "gns3server": [WIN + r"\GNS3", WIN + r"\GNS3\gns3server"], "gns3gui": [WIN + r"\GNS3"],
                "dynamips": [WIN + r"\GNS3\dynamips", WIN + r"\GNS3"], "vpcs": [WIN + r"\GNS3\vpcs", WIN + r"\GNS3"], "ubridge": [WIN + r"\GNS3\ubridge", WIN + r"\GNS3"],
                "docker": [WIN + r"\Docker\Docker\resources\bin"], "packettracer": []},
    "Darwin": {"wireshark": ["/Applications/Wireshark.app/Contents/MacOS", "/usr/local/bin", "/opt/homebrew/bin"], "gns3server": ["/Applications/GNS3.app/Contents/MacOS", "/usr/local/bin"],
               "gns3gui": ["/Applications/GNS3.app/Contents/MacOS"], "dynamips": ["/usr/local/bin", "/opt/homebrew/bin", "/Applications/GNS3.app/Contents/Resources"],
               "vpcs": ["/usr/local/bin", "/opt/homebrew/bin", "/Applications/GNS3.app/Contents/Resources"], "ubridge": ["/usr/local/bin", "/opt/homebrew/bin"],
               "docker": ["/usr/local/bin", "/Applications/Docker.app/Contents/Resources/bin"], "packettracer": []},
    "Linux": {k: ["/usr/bin", "/usr/local/bin", "/usr/sbin", "/opt/pt/bin", "/opt/packettracer/bin"] for k in EXE},
}
PT_GLOBS = {"Windows": [r"C:\Program Files*\Cisco Packet Tracer*\bin\PacketTracer*.exe"], "Darwin": ["/Applications/Cisco Packet Tracer*/Cisco Packet Tracer*.app/Contents/MacOS/*"],
            "Linux": ["/opt/pt/bin/PacketTracer*", "/opt/packettracer/bin/PacketTracer*", "/usr/local/bin/PacketTracer*"]}
VERSION = {"wireshark": (["-v"], r"\(Wireshark\)\s+([0-9][\w.\-]*)"), "gns3server": (["--version"], r"^\s*([0-9]+\.[0-9]+[\w.\-]*)"), "dynamips": ([], r"version\s+([0-9][\w.\-/]*)"),
           "vpcs": (["-v"], r"version\s+([0-9][\w.\-]*)"), "ubridge": (["-v"], r"version\s+([0-9][\w.\-]*)"), "docker": (["--version"], r"version\s+([0-9][\w.\-]*)")}
FIX = {"wireshark": "install Wireshark (with Npcap on Windows) from wireshark.org", "gns3": "install GNS3 (it bundles Dynamips, VPCS and ubridge) from gns3.com",
       "dynamips": "install GNS3 (bundled) or the dynamips package", "vpcs": "install GNS3 (bundled) or the vpcs package", "ubridge": "install GNS3 (bundled) or the ubridge package",
       "docker": "install Docker Desktop (Windows/macOS) or docker.io (Linux), then start it", "packettracer": "install Cisco Packet Tracer from Cisco Networking Academy (netacad.com)"}


def vtuple(s: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


def find(key: str, osname: str, which: Callable = shutil.which, isfile: Callable = os.path.isfile, glob: Callable = _glob.glob) -> Optional[str]:
    for name in EXE[key]:
        p = which(name)
        if p:
            return p
    for d in DIRS.get(osname, DIRS["Linux"]).get(key, []):
        for name in EXE[key]:
            for cand in (name + (".exe" if osname == "Windows" else ""), name):
                full = os.path.join(d, cand)
                if isfile(full):
                    return full
    if key == "packettracer":
        for pat in PT_GLOBS.get(osname, []):
            for p in sorted(glob(pat)):
                return p
    return None


def read_version(key: str, exe: str, run: Callable = safe.run) -> Optional[str]:
    args, rx = VERSION[key]
    r = run([exe] + args, timeout=8)
    m = re.search(rx, (r["out"] + "\n" + r["err"]), re.M | re.I)
    return m.group(1).rstrip(".,)") if m else None


def gns3_rest(url: str = "http://127.0.0.1:3080", timeout: float = 2.0) -> Optional[str]:
    """Version of a running GNS3 server (REST), or None. Loopback only."""
    for api in ("v2", "v3"):
        try:
            with urllib.request.urlopen(f"{url}/{api}/version", timeout=timeout) as r:
                return f"{json.loads(r.read().decode()).get('version', '?')} ({api})"
        except Exception:                                                  # noqa: BLE001
            continue
    return None


def row(name, kind, status, detail, path="", version="", fix=""):
    return {"name": name, "kind": kind, "status": status, "detail": detail, "path": path or "", "version": version or "", "fix": fix}


def pt_running(osname: str, run: Callable = safe.run) -> Optional[bool]:
    if osname == "Windows":
        r = run(["tasklist", "/FI", "IMAGENAME eq PacketTracer*", "/FO", "CSV", "/NH"]); return ("PacketTracer" in r["out"]) if r["rc"] == 0 else None
    r = run(["pgrep", "-fi", "packettracer"]); return (r["rc"] == 0) if not r["missing"] else None


def inventory(osname: Optional[str] = None, run: Callable = safe.run, which: Callable = shutil.which, isfile: Callable = os.path.isfile, glob: Callable = _glob.glob,
              read: Optional[Callable] = None, rest: Callable = gns3_rest, check_rest: bool = True) -> list:
    osn = osname or platform.system()
    out = []
    # Wireshark
    ws = find("wireshark", osn, which, isfile, glob)
    if not ws:
        out.append(row("Wireshark", "tool", "missing", "dumpcap/tshark not found", fix=FIX["wireshark"]))
    else:
        v = read_version("wireshark", ws, run); ok = bool(v) and vtuple(v) >= vtuple(MIN["wireshark"])
        d = run([ws, "-D"], timeout=10); n = len([l for l in d["out"].splitlines() if re.match(r"^\d+\.", l)])
        out.append(row("Wireshark", "tool", "ok" if ok and n else "warn", f"{v or 'version unreadable'}; {n} capture interface(s) visible" + ("" if n else " - capture needs Npcap/privileges"), ws, v, "" if ok and n else FIX["wireshark"]))
    # GNS3
    srv, gui = find("gns3server", osn, which, isfile, glob), find("gns3gui", osn, which, isfile, glob)
    if not (srv or gui):
        out.append(row("GNS3", "tool", "missing", "gns3 / gns3server not found", fix=FIX["gns3"]))
    else:
        v = read_version("gns3server", srv, run) if srv else None
        live = rest() if (check_rest and srv) else None
        ok = bool(v) and vtuple(v) >= vtuple(MIN["gns3"])
        out.append(row("GNS3", "tool", "ok" if ok else "warn", f"server {v or 'version unreadable'}" + (f"; REST API running: {live}" if live else "; REST API not running on 127.0.0.1:3080 (start GNS3)"), srv or gui, v, "" if ok else FIX["gns3"]))
    # Dynamips, VPCS, ubridge
    for key, label in (("dynamips", "Dynamips (IOS emulator)"), ("vpcs", "VPCS"), ("ubridge", "ubridge")):
        p = find(key, osn, which, isfile, glob)
        if not p:
            out.append(row(label, "tool", "missing", "not found (bundled with GNS3)", fix=FIX[key])); continue
        v = read_version(key, p, run)
        out.append(row(label, "tool", "ok" if v else "warn", v or "found, but its version output could not be read", p, v, "" if v else "run it once from a terminal to see its output"))
    # Docker
    dk = find("docker", osn, which, isfile, glob)
    if not dk:
        out.append(row("Docker", "tool", "missing", "not installed (needed for the FRR container nodes in lab L44)", fix=FIX["docker"]))
    else:
        v = read_version("docker", dk, run); d = run([dk, "info", "--format", "{{.ServerVersion}}"], timeout=20)
        up = d["rc"] == 0 and bool(d["out"].strip())
        out.append(row("Docker", "tool", "ok" if up else "warn", f"client {v or '?'}; " + (f"daemon {d['out'].strip()} running" if up else "daemon not running (start Docker Desktop / the docker service)"), dk, v, "" if up else FIX["docker"]))
    # Packet Tracer
    pt = find("packettracer", osn, which, isfile, glob)
    if pt:
        m = re.search(r"Packet Tracer\s*([0-9][0-9.]*)", pt, re.I); run_state = pt_running(osn, run)
        out.append(row("Packet Tracer", "tool", "info", f"found; {'running now' if run_state else 'not running' if run_state is False else 'running state unknown'}; the version cannot be read from outside the application (Help > About)", pt, m.group(1) if m else "", ""))
    else:
        out.append(row("Packet Tracer", "tool", "missing", "not found in the default locations", fix=FIX["packettracer"]))
    # resources
    c, v, m, d = system.cpu(osn, run, read), system.virtualization(osn, run, read), system.ram(osn, run, read), system.disks()
    for name, status, detail in system.readiness(c, v, m, d, MIN["ram_gb"], MIN["free_disk_gb"]):
        if name == "CPU":
            continue
        out.append(row(name, "resource", status, detail, fix=v["fix"] if name == "CPU virtualization" else ""))
    return out


def summary(rows: list) -> dict:
    by = {r["name"]: r for r in rows}
    need = ["Wireshark", "GNS3", "Dynamips (IOS emulator)", "VPCS", "ubridge", "Docker", "CPU virtualization", "RAM", "Free disk"]
    ready = all(by.get(n, {}).get("status") == "ok" for n in need)
    return {"ok": sum(r["status"] == "ok" for r in rows), "warn": sum(r["status"] == "warn" for r in rows), "missing": sum(r["status"] == "missing" for r in rows), "ready_for_gns3_labs": ready}
