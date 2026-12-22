"""CPU, CPU virtualization, RAM and free disk on Windows, macOS and Linux (fills the gap of env_check, which could not read these on
Windows/macOS). Parsers are separate pure functions so they can be tested with captured sample output."""
import ctypes
import os
import platform
import re
import shutil
import sys
from typing import Callable, Optional

from toolbridge import safe

GB = 1024 ** 3
PS = ["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command"]
PS_CPU = ("$p=Get-CimInstance Win32_Processor|Select-Object -First 1;"
          "'NAME='+$p.Name;'CORES='+$p.NumberOfCores;'LOGICAL='+$p.NumberOfLogicalProcessors;'VTFW='+$p.VirtualizationFirmwareEnabled;"
          "'SLAT='+$p.SecondLevelAddressTranslationExtensions;'HV='+(Get-CimInstance Win32_ComputerSystem).HypervisorPresent")
PS_MEM = "$o=Get-CimInstance Win32_OperatingSystem;'TOTALKB='+$o.TotalVisibleMemorySize;'FREEKB='+$o.FreePhysicalMemory"


def _osname(osname: Optional[str]) -> str:
    return osname or platform.system()


def _kv(text: str) -> dict:
    return {k.strip().upper(): v.strip() for k, _, v in (ln.partition("=") for ln in text.splitlines()) if _}


def _bool(v: Optional[str]) -> Optional[bool]:
    return {"true": True, "yes": True, "1": True, "false": False, "no": False, "0": False}.get((v or "").strip().lower())


# ------------------------------------------------------------------ pure parsers
def parse_windows_cpu(text: str) -> dict:
    d = _kv(text)
    return {"model": d.get("NAME", ""), "cores": int(d["CORES"]) if d.get("CORES", "").isdigit() else None,
            "logical": int(d["LOGICAL"]) if d.get("LOGICAL", "").isdigit() else None,
            "vt_firmware": _bool(d.get("VTFW")), "slat": _bool(d.get("SLAT")), "hypervisor": _bool(d.get("HV"))}


def parse_systeminfo(text: str) -> dict:
    m = re.search(r"Virtualization Enabled In Firmware:\s*(Yes|No)", text, re.I)
    return {"vt_firmware": (m.group(1).lower() == "yes") if m else None,
            "hypervisor": True if re.search(r"A hypervisor has been detected", text, re.I) else None}


def parse_meminfo(text: str) -> dict:
    def kb(k):
        m = re.search(rf"^{k}:\s+(\d+)", text, re.M)
        return int(m.group(1)) * 1024 if m else None
    return {"total": kb("MemTotal"), "available": kb("MemAvailable") or kb("MemFree")}


def parse_windows_mem(text: str) -> dict:
    d = _kv(text)
    t, f = d.get("TOTALKB", ""), d.get("FREEKB", "")
    return {"total": int(t) * 1024 if t.isdigit() else None, "available": int(f) * 1024 if f.isdigit() else None}


def parse_vm_stat(text: str, total_bytes: Optional[int] = None) -> Optional[int]:
    m = re.search(r"page size of (\d+) bytes", text)
    size = int(m.group(1)) if m else 4096
    pages = 0
    for key in ("Pages free", "Pages inactive", "Pages speculative"):
        mm = re.search(rf"{key}:\s+(\d+)\.", text)
        pages += int(mm.group(1)) if mm else 0
    return pages * size if pages else None


def parse_cpuinfo(text: str) -> dict:
    m = re.search(r"^model name\s*:\s*(.+)$", text, re.M)
    fl = set()
    for line in re.findall(r"^flags\s*:\s*(.+)$", text, re.M):            # union over all CPUs (a flag may appear on only some lines)
        fl |= set(line.split())
    return {"model": m.group(1).strip() if m else "", "logical": len(re.findall(r"^processor\s*:", text, re.M)) or None,
            "vt_flag": ("vmx" in fl) or ("svm" in fl), "vendor_vt": "Intel VT-x" if "vmx" in fl else ("AMD-V" if "svm" in fl else ""), "hypervisor": "hypervisor" in fl}


# ------------------------------------------------------------------ readers
def cpu(osname: Optional[str] = None, run: Callable = safe.run, read: Optional[Callable] = None) -> dict:
    osn = _osname(osname)
    info = {"model": "", "logical": os.cpu_count(), "cores": None, "arch": platform.machine(), "os": osn}
    if osn == "Windows":
        r = run(PS + [PS_CPU], timeout=15)
        if r["rc"] == 0:
            c = parse_windows_cpu(r["out"]); info.update({k: v for k, v in c.items() if v not in (None, "") and k in ("model", "cores", "logical")})
    elif osn == "Darwin":
        r = run(["sysctl", "-n", "machdep.cpu.brand_string"]); info["model"] = r["out"].strip() if r["rc"] == 0 else ""
    else:
        try:
            c = parse_cpuinfo((read or (lambda p: open(p).read()))("/proc/cpuinfo")); info["model"] = c["model"]; info["logical"] = c["logical"] or info["logical"]
        except Exception:                                                  # noqa: BLE001
            pass
    info["model"] = info["model"] or platform.processor() or "unknown"
    return info


def virtualization(osname: Optional[str] = None, run: Callable = safe.run, read: Optional[Callable] = None, exists: Callable = os.path.exists) -> dict:
    """status: ok (ready) / warn (not available or disabled) / info (cannot be determined)."""
    osn = _osname(osname)
    out = {"status": "info", "enabled": None, "hypervisor_present": None, "method": "", "detail": "could not be determined", "fix": ""}
    if osn == "Windows":
        r = run(PS + [PS_CPU], timeout=15); c = parse_windows_cpu(r["out"]) if r["rc"] == 0 else {}
        if c.get("vt_firmware") is None:
            r2 = run(["systeminfo"], timeout=40); s = parse_systeminfo(r2["out"]) if r2["rc"] == 0 else {}
            c = {**c, **{k: v for k, v in s.items() if v is not None}}; out["method"] = "systeminfo"
        else:
            out["method"] = "Win32_Processor.VirtualizationFirmwareEnabled"
        out["hypervisor_present"] = c.get("hypervisor")
        if c.get("vt_firmware") is True:
            out.update(status="ok", enabled=True, detail="virtualization is enabled in firmware" + (" (a hypervisor / Hyper-V / WSL2 is already running)" if c.get("hypervisor") else ""))
        elif c.get("vt_firmware") is False and not c.get("hypervisor"):
            out.update(status="warn", enabled=False, detail="virtualization is disabled in firmware", fix="enable Intel VT-x / AMD-V (SVM) in BIOS/UEFI")
        elif c.get("hypervisor"):
            out.update(status="ok", enabled=True, detail="a hypervisor is running (Hyper-V, WSL2 or a VM) - virtualization is available (Windows hides the firmware flag in this case)")
    elif osn == "Darwin":
        r = run(["sysctl", "-n", "kern.hv_support"]); v = r["out"].strip() if r["rc"] == 0 else ""
        out["method"] = "sysctl kern.hv_support"
        if v == "1": out.update(status="ok", enabled=True, detail="Hypervisor.framework is supported and enabled")
        elif v == "0": out.update(status="warn", enabled=False, detail="hardware virtualization is not available", fix="Apple Silicon / VM-in-VM or very old Mac: use remote GNS3/Docker hosts")
    else:
        try:
            c = parse_cpuinfo((read or (lambda p: open(p).read()))("/proc/cpuinfo")); out["method"] = "/proc/cpuinfo flags"; out["hypervisor_present"] = c["hypervisor"]
            kvm = exists("/dev/kvm")
            if c["vt_flag"]:
                out.update(status="ok", enabled=True, detail=f"{c['vendor_vt']} flag present" + ("; /dev/kvm available" if kvm else "; /dev/kvm missing (load the kvm module / add your user to the kvm group)"))
            else:
                out.update(status="warn", enabled=False, detail="no vmx/svm flag (disabled in BIOS/UEFI, or this is a VM without nested virtualization)", fix="enable virtualization in BIOS/UEFI or enable nested virtualization for this VM")
        except Exception:                                                  # noqa: BLE001
            pass
    return out


def _win_memory() -> dict:
    class MS(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong), ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong), ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong), ("sullAvailExtendedVirtual", ctypes.c_ulonglong)]
    ms = MS(); ms.dwLength = ctypes.sizeof(MS)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(ms)):          # type: ignore[attr-defined]
        raise OSError("GlobalMemoryStatusEx failed")
    return {"total": ms.ullTotalPhys, "available": ms.ullAvailPhys}


def ram(osname: Optional[str] = None, run: Callable = safe.run, read: Optional[Callable] = None) -> dict:
    osn, d, method = _osname(osname), {"total": None, "available": None}, ""
    try:
        if osn == "Windows":
            try:
                d, method = _win_memory(), "GlobalMemoryStatusEx"
            except Exception:                                              # noqa: BLE001
                r = run(PS + [PS_MEM], timeout=15); d, method = parse_windows_mem(r["out"]), "Win32_OperatingSystem"
        elif osn == "Darwin":
            t = run(["sysctl", "-n", "hw.memsize"]); d["total"] = int(t["out"].strip()) if t["rc"] == 0 and t["out"].strip().isdigit() else None
            v = run(["vm_stat"]); d["available"] = parse_vm_stat(v["out"]) if v["rc"] == 0 else None; method = "sysctl hw.memsize + vm_stat"
        else:
            d, method = parse_meminfo((read or (lambda p: open(p).read()))("/proc/meminfo")), "/proc/meminfo"
    except Exception:                                                      # noqa: BLE001
        pass
    if not d.get("total") and hasattr(os, "sysconf"):
        try:
            d["total"], method = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES"), "sysconf"
        except (ValueError, OSError):
            pass
    return {"total_gb": round(d["total"] / GB, 2) if d.get("total") else None, "available_gb": round(d["available"] / GB, 2) if d.get("available") else None, "method": method}


def disks(paths=None) -> list:
    out = []
    for p in (paths or [os.path.expanduser("~")] + ([f"{c}:\\" for c in "CDEFGH" if os.path.exists(f"{c}:\\")] if sys.platform.startswith("win") else ["/"])):
        try:
            u = shutil.disk_usage(p); out.append({"path": p, "total_gb": round(u.total / GB, 1), "free_gb": round(u.free / GB, 1), "used_pct": round(100 * u.used / u.total, 1) if u.total else None})
        except OSError:
            pass
    seen, uniq = set(), []
    for d in out:
        key = (d["total_gb"], d["free_gb"])
        if key not in seen:
            seen.add(key); uniq.append(d)
    return uniq


def readiness(c: dict, v: dict, m: dict, d: list, minimum_ram_gb: float = 8, minimum_disk_gb: float = 20) -> list:
    """Verdicts for the GNS3 + Docker + Packet Tracer labs. Thresholds follow realtools/tools_matrix.json (recommendations, not hard limits)."""
    rows = []
    free = max((x["free_gb"] for x in d), default=None)
    rows.append(("CPU", "ok" if (c.get("logical") or 0) >= 4 else "warn", f"{c.get('model')} - {c.get('logical')} logical processors" + ("" if (c.get("logical") or 0) >= 4 else " (4+ recommended)")))
    rows.append(("CPU virtualization", v["status"], v["detail"]))
    t = m.get("total_gb"); a = m.get("available_gb")
    rows.append(("RAM", "info" if t is None else ("ok" if t >= minimum_ram_gb else "warn"), "cannot be read" if t is None else f"{t} GB total" + (f", {a} GB available" if a is not None else "") + f" (recommended >= {minimum_ram_gb} GB)"))
    rows.append(("Free disk", "info" if free is None else ("ok" if free >= minimum_disk_gb else "warn"), "cannot be read" if free is None else f"{free} GB free on the best volume (recommended >= {minimum_disk_gb} GB)"))
    return rows
