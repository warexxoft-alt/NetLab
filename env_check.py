"""
env_check.py - Lab 0: is this machine ready for the Packet Tracer / Wireshark / GNS3 labs?

    python env_check.py            # human-readable report
    python env_check.py --json     # machine-readable

Each check returns {name, status, detail, fix}; status is 'ok', 'warn', 'missing' or 'info'.
Limits (stated, not hidden): Packet Tracer's version CANNOT be read reliably from outside the application, so it is only located and
reported as 'info'; install locations on Windows/macOS are common defaults and may differ on your machine; version thresholds come from
realtools/tools_matrix.json (checked 2026-11-13) - verify against the vendor sites.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from typing import Callable, Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
MATRIX = json.load(open(os.path.join(HERE, "realtools", "tools_matrix.json"), encoding="utf-8"))
MIN = MATRIX["minimums_used_by_env_check"]

WIN_DIRS = {"wireshark": [r"C:\Program Files\Wireshark"], "gns3": [r"C:\Program Files\GNS3"], "packettracer": [r"C:\Program Files\Cisco Packet Tracer 9.0.0\bin", r"C:\Program Files\Cisco Packet Tracer 8.2.2\bin"]}
MAC_DIRS = {"wireshark": ["/Applications/Wireshark.app/Contents/MacOS"], "gns3": ["/Applications/GNS3.app/Contents/MacOS"], "packettracer": ["/Applications/Cisco Packet Tracer 9.0.0", "/Applications/Cisco Packet Tracer 8.2.2"]}
LIN_DIRS = {"packettracer": ["/opt/pt/bin", "/opt/packettracer/bin", "/usr/local/bin"]}


def _vt(s: str) -> tuple:
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


def default_run(cmd: List[str], timeout: int = 10) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def _find(exe: str, family: str, osname: str, which: Callable = shutil.which) -> Optional[str]:
    p = which(exe)
    if p:
        return p
    dirs = {"Windows": WIN_DIRS, "Darwin": MAC_DIRS}.get(osname, LIN_DIRS).get(family, [])
    suffix = ".exe" if osname == "Windows" else ""
    for d in dirs:
        cand = os.path.join(d, exe + suffix)
        if os.path.exists(cand):
            return cand
    return None


def parse_version(text: str) -> Optional[str]:
    """Pull the first dotted version out of tool output such as 'TShark (Wireshark) 4.6.0 (v4.6.0-0-g1234)' or '2.2.59'."""
    m = re.search(r"(\d+\.\d+(?:\.\d+)+)", text) or re.search(r"(\d+\.\d+)", text)
    return m.group(1) if m else None


def _r(name, status, detail, fix=""):
    return dict(name=name, status=status, detail=detail, fix=fix)


FIX = {
    "wireshark": {"Windows": "Download the installer from wireshark.org/download.html and keep the Npcap option ticked (Wireshark 4.6 bundles Npcap 1.83; WinPcap is unsupported).",
                  "Darwin": "Download the universal .dmg from wireshark.org/download.html, install ChmodBPF when offered, then log out and in.",
                  "Linux": "sudo apt install wireshark   (answer Yes to 'non-superusers can capture'), then: sudo usermod -aG wireshark $USER and log out/in."},
    "gns3": {"Windows": "Install the GNS3 all-in-one installer from gns3.com (free account needed to download); tick Dynamips, VPCS, ubridge and Wireshark when offered.",
             "Darwin": "Install the GNS3 .dmg from gns3.com and run a GNS3 VM (VMware Fusion / VirtualBox) for Docker and QEMU nodes.",
             "Linux": "sudo add-apt-repository ppa:gns3/ppa && sudo apt update && sudo apt install gns3-server gns3-gui dynamips vpcs ubridge   (then add yourself to the ubridge, libvirt, kvm, wireshark and docker groups)."},
    "docker": {"Linux": "sudo apt install docker.io && sudo usermod -aG docker $USER   (log out/in). Needed for FRR container nodes.", "Windows": "Use the GNS3 VM (it includes Docker).", "Darwin": "Use the GNS3 VM (it includes Docker)."},
    "packettracer": {"any": "Create a free Cisco Networking Academy / SkillsForAll account, then download Packet Tracer from the NetAcad Resource Hub (current major release 9.0; 8.2.2 is still seen in CCNA material). Launch it once and log in."},
}


def check_environment(osname: Optional[str] = None, run: Callable = default_run, which: Callable = shutil.which, read=None) -> List[dict]:
    osname = osname or platform.system()
    out: List[dict] = []
    # ---- Python and platform libraries
    v = sys.version_info
    out.append(_r("Python", "ok" if v >= _vt(MIN["python"]) else "warn", f"{v.major}.{v.minor}.{v.micro}", f"Python {MIN['python']} or newer is required." if v < _vt(MIN["python"]) else ""))
    for mod in ("streamlit", "pandas"):
        try:
            __import__(mod)
            out.append(_r(f"python:{mod}", "ok", "importable"))
        except Exception:                                                   # noqa: BLE001
            out.append(_r(f"python:{mod}", "missing", "not installed", "pip install -r requirements.txt"))
    # ---- Wireshark family
    dump = _find("dumpcap", "wireshark", osname, which)
    tsh = _find("tshark", "wireshark", osname, which)
    if not (dump or tsh):
        out.append(_r("Wireshark", "missing", "dumpcap/tshark not found", FIX["wireshark"].get(osname, FIX["wireshark"]["Linux"])))
    else:
        exe = tsh or dump
        try:
            ver = parse_version(run([exe, "--version"]).stdout)
        except Exception as e:                                              # noqa: BLE001
            ver = None
            out.append(_r("Wireshark", "warn", f"found {exe} but could not run it: {e}", "reinstall or repair the installation"))
        if ver:
            st = "ok" if _vt(ver) >= _vt(MIN["wireshark"]) else "warn"
            out.append(_r("Wireshark", st, f"{ver} ({exe}); stable branch seen on 2026-11-13: 4.6.x", "" if st == "ok" else "update to the current 4.x release"))
        if dump:
            try:
                p = run([dump, "-D"])
                txt = (p.stdout + p.stderr).strip()
                n_if = len(re.findall(r"^\d+\.", txt, re.M))
                if p.returncode == 0 and n_if:
                    out.append(_r("Capture permission", "ok", f"{n_if} capture interface(s) visible to this user"))
                else:
                    out.append(_r("Capture permission", "warn", txt[:160] or "no interfaces listed",
                                  "Linux: add your user to the 'wireshark' group and log out/in; Windows: reinstall Npcap with 'Support raw 802.11'/admin-only OFF as needed; macOS: install ChmodBPF."))
            except Exception as e:                                          # noqa: BLE001
                out.append(_r("Capture permission", "warn", f"dumpcap -D failed: {e}"))
    # ---- GNS3 family
    srv = _find("gns3server", "gns3", osname, which)
    gui = _find("gns3", "gns3", osname, which)
    if not (srv or gui):
        out.append(_r("GNS3", "missing", "gns3 / gns3server not found", FIX["gns3"].get(osname, FIX["gns3"]["Linux"])))
    else:
        ver = None
        if srv:
            try:
                ver = parse_version(run([srv, "--version"]).stdout)
            except Exception:                                               # noqa: BLE001
                ver = None
        st = "ok" if ver and _vt(ver) >= _vt(MIN["gns3"]) else "warn"
        out.append(_r("GNS3", st, f"server {ver or 'version unreadable'} ({srv or gui}); lines seen on 2026-11-13: stable 2.2.x, new 3.0.x (REST API v3 needs login)",
                      "" if st == "ok" else "install GNS3 2.2.x or 3.0.x"))
    for tool, exe, args in (("Dynamips (IOS emulator)", "dynamips", ["--version"]), ("VPCS", "vpcs", ["-v"]), ("ubridge", "ubridge", ["-v"])):
        p = which(exe)
        if p:
            try:
                out.append(_r(tool, "ok", f"{parse_version(run([p] + args).stdout + run([p] + args).stderr) or 'present'} ({p})"))
            except Exception:                                               # noqa: BLE001
                out.append(_r(tool, "ok", f"present ({p})"))
        else:
            out.append(_r(tool, "warn" if exe in ("vpcs", "ubridge") else "info", "not on PATH", {"vpcs": "needed for GNS3 VPCS nodes; the GNS3 installer/PPA provides it", "ubridge": "GNS3 uses it to connect nodes and to capture; the GNS3 installer/PPA provides it", "dynamips": "optional (only for Cisco IOS images you must supply yourself)"}[exe]))
    d = which("docker")
    if d:
        try:
            p = run([d, "info", "--format", "{{.ServerVersion}}"])
            out.append(_r("Docker", "ok" if p.returncode == 0 else "warn", (p.stdout.strip() or p.stderr.strip())[:120], "" if p.returncode == 0 else "start the Docker service / add your user to the docker group"))
        except Exception as e:                                              # noqa: BLE001
            out.append(_r("Docker", "warn", f"docker found but not usable: {e}"))
    else:
        out.append(_r("Docker", "missing", "not installed (needed for the FRR container nodes in lab L44)", FIX["docker"].get(osname, FIX["docker"]["Linux"])))
    # ---- Packet Tracer (cannot read the version reliably)
    pt = _find("PacketTracer", "packettracer", osname, which) or _find("packettracer", "packettracer", osname, which)
    out.append(_r("Packet Tracer", "info", f"found at {pt}; open it and check Help > About for the version, then log in once" if pt else "not found automatically (it is not on PATH by default)", FIX["packettracer"]["any"]))
    # ---- hardware
    cpuinfo = ""
    try:
        cpuinfo = (read or (lambda p: open(p).read()))("/proc/cpuinfo")
    except Exception:                                                       # noqa: BLE001
        pass
    if cpuinfo:
        virt = bool(re.search(r"\b(vmx|svm)\b", cpuinfo))
        out.append(_r("CPU virtualization", "ok" if virt else "warn", "VT-x/AMD-V flag present" if virt else "no vmx/svm flag (disabled in BIOS/UEFI, or you are inside a VM without nested virtualization)", "enable virtualization in BIOS/UEFI" if not virt else ""))
    else:
        tv = None
        if read is None and run is default_run:                                       # real run: use the cross-platform readers
            try:
                from toolbridge import system as _tb
                tv = _tb.virtualization(osname)
            except Exception:                                                         # noqa: BLE001
                tv = None
        if tv and tv["status"] != "info":
            out.append(_r("CPU virtualization", tv["status"], tv["detail"], tv.get("fix", "")))
        else:
            out.append(_r("CPU virtualization", "info", "cannot be read on this OS from Python; check Task Manager > Performance > CPU (Windows) or System Information (macOS)"))
    try:
        mem = (read or (lambda p: open(p).read()))("/proc/meminfo")
        gb = int(re.search(r"MemTotal:\s+(\d+)", mem).group(1)) / 1024 / 1024
        out.append(_r("RAM", "ok" if gb >= MIN["ram_gb"] else "warn", f"{gb:.1f} GB (recommended >= {MIN['ram_gb']} GB for GNS3 + Docker + Packet Tracer)", "" if gb >= MIN["ram_gb"] else "close other applications or use a smaller topology"))
    except Exception:                                                       # noqa: BLE001
        tm = None
        if read is None and run is default_run:
            try:
                from toolbridge import system as _tb
                tm = _tb.ram(osname)
            except Exception:                                                         # noqa: BLE001
                tm = None
        if tm and tm.get("total_gb"):
            gb = tm["total_gb"]
            out.append(_r("RAM", "ok" if gb >= MIN["ram_gb"] else "warn", f"{gb:.1f} GB (recommended >= {MIN['ram_gb']} GB for GNS3 + Docker + Packet Tracer)", "" if gb >= MIN["ram_gb"] else "close other applications or use a smaller topology"))
        else:
            out.append(_r("RAM", "info", "cannot be read from Python on this OS"))
    free = shutil.disk_usage(os.path.expanduser("~")).free / 1e9
    out.append(_r("Free disk", "ok" if free >= MIN["free_disk_gb"] else "warn", f"{free:.0f} GB free (recommended >= {MIN['free_disk_gb']} GB)", "" if free >= MIN["free_disk_gb"] else "free space: GNS3 images and Docker layers are large"))
    return out


def summary(checks: List[dict]) -> dict:
    c = {s: sum(x["status"] == s for x in checks) for s in ("ok", "warn", "missing", "info")}
    c["ready_for_wireshark"] = any(x["name"] == "Wireshark" and x["status"] == "ok" for x in checks)
    c["ready_for_gns3"] = all(any(x["name"] == n and x["status"] == "ok" for x in checks) for n in ("GNS3", "Docker", "VPCS"))
    return c


if __name__ == "__main__":
    res = check_environment()
    if "--json" in sys.argv:
        print(json.dumps(dict(system=platform.platform(), checks=res, summary=summary(res)), indent=1))
    else:
        print(f"CPE 451 environment check - {platform.platform()}")
        for x in res:
            print(f"[{x['status'].upper():7s}] {x['name']:24s} {x['detail']}" + (f"\n          fix: {x['fix']}" if x["fix"] and x["status"] != "ok" else ""))
        print("summary:", summary(res))
