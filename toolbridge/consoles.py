"""Talk to things: telnet consoles (GNS3 nodes: VPCS, IOS), the Dynamips / ubridge hypervisor protocol, and a VPCS stdin session.
Only loopback (or administrator-allow-listed) hosts; only commands that pass the allow-lists below."""
import re
import socket
import subprocess
import tempfile
import time
from typing import List, Optional

from toolbridge import safe
from toolbridge.safe import ToolError

IAC, DONT, DO, WONT, WILL, SB, SE = 255, 254, 253, 252, 251, 250, 240
CMD_RE = re.compile(r"^[ -~]{1,120}$")                                    # printable ASCII only, no control characters
HYP_ALLOWED = re.compile(r"^hypervisor (version|module_list|cpuinfo|uuid)$")
VPCS_VERBS = {"ip", "show", "ping", "trace", "arp", "dhcp", "clear", "set", "sleep", "echo", "version", "help", "rlogin", "save"}


def check_command(cmd: str) -> str:
    c = (cmd or "").strip()
    if not CMD_RE.match(c):
        raise ToolError("command must be 1-120 printable ASCII characters")
    return c


def telnet_clean(raw: bytes, sock=None) -> str:
    """Strip telnet negotiation (answering every option with WONT/DONT) and return text."""
    out, i = bytearray(), 0
    while i < len(raw):
        b = raw[i]
        if b == IAC and i + 1 < len(raw):
            c = raw[i + 1]
            if c in (DO, DONT, WILL, WONT) and i + 2 < len(raw):
                if sock is not None:
                    try:
                        sock.sendall(bytes([IAC, WONT if c == DO else DONT, raw[i + 2]]))
                    except OSError:
                        pass
                i += 3; continue
            if c == SB:
                j = raw.find(bytes([IAC, SE]), i + 2); i = (j + 2) if j >= 0 else len(raw); continue
            if c == IAC:
                out.append(IAC); i += 2; continue
            i += 2; continue
        out.append(b); i += 1
    return out.decode("utf-8", "replace").replace("\r\n", "\n").replace("\r", "\n")


def telnet_exchange(host: str, port: int, send: Optional[str] = None, read_secs: float = 2.0, max_bytes: int = 20_000, allow_remote: bool = False) -> str:
    host, port = safe.check_host(host, allow_remote), safe.check_port(port)
    if send is not None:
        send = check_command(send)
    try:
        s = socket.create_connection((host.strip("[]"), port), timeout=3)
    except OSError as e:
        raise ToolError(f"cannot connect to {host}:{port}: {e.strerror or e}") from None
    s.settimeout(0.4)
    buf = b""

    def pump(secs):
        nonlocal buf
        end = time.time() + secs
        while time.time() < end and len(buf) < max_bytes:
            try:
                chunk = s.recv(4096)
            except socket.timeout:
                continue
            except OSError:
                break
            if not chunk:
                break
            buf += chunk
            telnet_clean(chunk, s)                                        # answer negotiation as it arrives
    try:
        pump(min(read_secs, 1.0))
        if send is not None:
            s.sendall(send.encode("ascii") + b"\r\n"); pump(read_secs)
    finally:
        s.close()
    return telnet_clean(buf)[:max_bytes]


def hypervisor_exchange(host: str, port: int, command: str = "hypervisor version", allow_remote: bool = False, timeout: float = 4.0) -> List[str]:
    """Dynamips / ubridge hypervisor protocol: send one line, read until a line starting '100-' (success); '2xx-' is an error."""
    host, port = safe.check_host(host, allow_remote), safe.check_port(port)
    if not HYP_ALLOWED.match(command or ""):
        raise ToolError("only these hypervisor commands are allowed: version, module_list, cpuinfo, uuid")
    try:
        s = socket.create_connection((host.strip("[]"), port), timeout=3)
    except OSError as e:
        raise ToolError(f"cannot connect to {host}:{port}: {e.strerror or e}") from None
    s.settimeout(0.5)
    data, end = "", time.time() + timeout
    try:
        s.sendall(command.encode("ascii") + b"\n")
        while time.time() < end:
            try:
                chunk = s.recv(4096)
            except socket.timeout:
                continue
            if not chunk:
                break
            data += chunk.decode("utf-8", "replace")
            lines = [l for l in data.replace("\r", "").split("\n") if l]
            if data.endswith("\n") and lines and re.match(r"^(100|2\d\d)-", lines[-1]):
                break
    finally:
        s.close()
    lines = [l for l in data.replace("\r", "").split("\n") if l]
    if lines and re.match(r"^2\d\d-", lines[-1]):
        raise ToolError("hypervisor error: " + lines[-1])
    return [re.sub(r"^100-", "", l) for l in lines if l not in ("100-OK",)]


def _free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def hypervisor_selftest(exe: str, command: str = "hypervisor version", wait: float = 5.0) -> dict:
    """Start the tool's own hypervisor on a free loopback port, talk to it, stop it. Proves the executable really runs and answers."""
    port = _free_port()
    p = subprocess.Popen([exe, "-H", f"127.0.0.1:{port}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    try:
        end, last = time.time() + wait, None
        while time.time() < end:
            if p.poll() is not None:
                return {"ok": False, "detail": f"the process exited immediately (code {p.returncode}) - missing privileges, libraries or wrong build"}
            try:
                reply = hypervisor_exchange("127.0.0.1", port, command)
                return {"ok": True, "detail": " | ".join(reply) or "(no text)", "port": port}
            except ToolError as e:
                last = str(e); time.sleep(0.3)
        return {"ok": False, "detail": last or "no answer"}
    finally:
        p.terminate()
        try:
            p.wait(timeout=3)
        except subprocess.TimeoutExpired:
            p.kill()


def check_vpcs_commands(text: str) -> List[str]:
    cmds = [c.strip() for c in (text or "").splitlines() if c.strip()]
    if not cmds or len(cmds) > 20:
        raise ToolError("enter 1-20 VPCS commands")
    for c in cmds:
        check_command(c)
        if re.search(r"[;&|`$<>\\]", c):
            raise ToolError("VPCS commands may not contain shell characters ; & | ` $ < > \\")
        if c.split()[0].lower() not in VPCS_VERBS:
            raise ToolError(f"VPCS command '{c.split()[0]}' is not allowed here (allowed: {', '.join(sorted(VPCS_VERBS))})")
        if c.split()[0].lower() in ("save", "rlogin"):
            raise ToolError("save / rlogin are not allowed in the shared sandbox")
    return cmds


def vpcs_session(exe: str, commands_text: str, timeout: float = 8) -> dict:
    """Pipe a short command list into a private VPCS process (no real network: VPCS is a simulator). Output is capped."""
    cmds = check_vpcs_commands(commands_text)
    with tempfile.TemporaryDirectory() as tmp:
        r = safe.run([exe, "-i", "1"], timeout=timeout, stdin="\n".join(cmds) + "\nquit\n", cwd=tmp)
    return {"ok": r["rc"] in (0, None) or bool(r["out"]), "output": (r["out"] or r["err"]).strip()[:6000], "timed_out": r["timed_out"]}
