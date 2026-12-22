"""Packet Tracer connector. HONEST SCOPE: Packet Tracer has no public command-line or network API for outside programs, so this
connector can locate it, tell whether it is running, and LAUNCH it (optionally opening a .pkt/.pka/.pkz file from your own sandbox).
It cannot drive the Packet Tracer GUI; use the Packet Tracer grader in Lab 0 to check files you export from it."""
import os
import platform
import shutil
import subprocess
from typing import Callable, Optional

from toolbridge import inventory, safe
from toolbridge.safe import ToolError

EXT = (".pkt", ".pka", ".pkz")


def locate(osname: Optional[str] = None, which: Callable = shutil.which) -> Optional[str]:
    return inventory.find("packettracer", osname or platform.system(), which)


def status(osname: Optional[str] = None, which: Callable = shutil.which, run: Callable = safe.run) -> dict:
    osn = osname or platform.system()
    p = locate(osn, which)
    return {"installed": bool(p), "path": p or "", "running": inventory.pt_running(osn, run) if p else None}


def launch(user: str, filename: Optional[str] = None, osname: Optional[str] = None, which: Callable = shutil.which, popen: Callable = subprocess.Popen) -> dict:
    """Start Packet Tracer on THIS machine (local mode). A file may be opened only from the user's own sandbox."""
    p = locate(osname, which)
    if not p:
        raise ToolError("Packet Tracer was not found on the machine running this app")
    args = [p]
    if filename:
        full = os.path.join(safe.sandbox(user), safe.safe_name(filename))
        if not full.lower().endswith(EXT) or not os.path.isfile(full):
            raise ToolError("choose an existing .pkt / .pka / .pkz file from your sandbox")
        args.append(full)
    kw = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if (osname or platform.system()) == "Windows":
        kw["creationflags"] = 0x00000008                                   # DETACHED_PROCESS
    else:
        kw["start_new_session"] = True
    try:
        popen(args, **kw)
    except OSError as e:
        raise ToolError(f"could not start Packet Tracer: {e.strerror or e}") from None
    return {"started": True, "args": [os.path.basename(a) for a in args]}
