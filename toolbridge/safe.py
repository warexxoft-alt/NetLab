"""Safety helpers shared by every connector: command runner, host/port/file validation, per-user sandbox, tool mode."""
import ipaddress
import os
import re
import subprocess
from typing import List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_OUT = 40_000


class ToolError(RuntimeError):
    """A refused or failed tool action (the message is safe to show to the user)."""


def mode() -> str:
    return "server" if os.environ.get("CPE451_TOOL_MODE", "local").lower() == "server" else "local"


def run(args: List[str], timeout: float = 8, stdin: Optional[str] = None, cwd: Optional[str] = None, max_out: int = MAX_OUT) -> dict:
    """Run one fixed command (list of arguments, never a shell string). Never raises."""
    res = {"rc": None, "out": "", "err": "", "timed_out": False, "missing": False, "cmd": args[0] if args else ""}
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout, input=stdin, cwd=cwd, shell=False, errors="replace")
        res.update(rc=p.returncode, out=(p.stdout or "")[:max_out], err=(p.stderr or "")[:max_out])
    except subprocess.TimeoutExpired as e:
        res.update(timed_out=True, out=(e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""))[:max_out],
                   err=(e.stderr.decode(errors="replace") if isinstance(e.stderr, bytes) else (e.stderr or ""))[:max_out])
    except FileNotFoundError:
        res.update(missing=True, err="executable not found")
    except (PermissionError, OSError) as e:
        res.update(err=f"cannot start: {e.__class__.__name__}: {e}")
    return res


# ------------------------------------------------------------------ validation
def allowed_hosts() -> set:
    return {h.strip().lower() for h in os.environ.get("CPE451_TOOL_HOSTS", "").split(",") if h.strip()}


def check_host(host: str, allow_remote: bool = False) -> str:
    """Loopback only, unless the administrator listed the host in CPE451_TOOL_HOSTS (prevents using the app to reach other machines)."""
    h = (host or "").strip().lower()
    if not h or len(h) > 253 or not re.fullmatch(r"[a-z0-9.\-:\[\]]+", h):
        raise ToolError("invalid host name")
    if h in ("localhost", "127.0.0.1", "::1", "[::1]"):
        return h
    try:
        if ipaddress.ip_address(h.strip("[]")).is_loopback:
            return h
    except ValueError:
        pass
    if allow_remote or h in allowed_hosts():
        return h
    raise ToolError(f"host '{host}' is not allowed: only the local machine is permitted (administrator: set CPE451_TOOL_HOSTS to allow others)")


def check_port(port) -> int:
    try:
        p = int(port)
    except (TypeError, ValueError):
        raise ToolError("invalid port") from None
    if not 1 <= p <= 65535:
        raise ToolError("port out of range")
    return p


def safe_name(name: str, default: str = "file") -> str:
    n = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(name or ""))[:80].strip("._")
    return n or default


def sandbox(user: str) -> str:
    """Per-user working folder for captures and project files (0700). Tool actions can only create or read files here."""
    base = os.environ.get("CPE451_TOOL_DIR") or os.path.join(os.environ.get("CPE451_DATA_DIR") or ROOT, "toolwork")
    d = os.path.join(base, safe_name(user, "user"))
    os.makedirs(d, exist_ok=True)
    try:
        os.chmod(d, 0o700)
    except OSError:
        pass
    return d


def inside(path: str, folder: str) -> bool:
    p, f = os.path.realpath(path), os.path.realpath(folder)
    return p == f or p.startswith(f + os.sep)
