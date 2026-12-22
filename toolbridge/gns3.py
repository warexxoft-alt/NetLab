"""GNS3 connector built on gns3_build.Gns3Client (REST v2 / v3): version, projects, nodes, open/close, start/stop, create, and node console I/O.
Console ports are taken from the server's own node list (never from user input), so this cannot be used to probe arbitrary ports."""
import re
from typing import Optional
from urllib.parse import urlparse

from gns3_build import Gns3Client, Gns3Error
from toolbridge import consoles, safe
from toolbridge.safe import ToolError

UUID = re.compile(r"^[0-9a-fA-F\-]{8,40}$")
NAME = re.compile(r"^[A-Za-z0-9 ._\-]{1,60}$")


def connect(url: str = "http://127.0.0.1:3080", api: str = "v2", user: Optional[str] = None, password: Optional[str] = None, allow_remote: bool = False) -> Gns3Client:
    u = urlparse(url if "://" in url else "http://" + url)
    if u.scheme not in ("http", "https"):
        raise ToolError("the GNS3 URL must start with http:// or https://")
    safe.check_host(u.hostname or "", allow_remote)
    safe.check_port(u.port or 3080)
    if api not in ("v2", "v3"):
        raise ToolError("API must be v2 or v3")
    try:
        c = Gns3Client(f"{u.scheme}://{u.hostname if ':' not in (u.hostname or '') else '[' + u.hostname + ']'}:{u.port or 3080}", api=api, user=user or None, password=password or None)
    except Gns3Error as e:
        raise ToolError(str(e)) from None
    c.host = u.hostname
    return c


def _call(c, method, path, body=None):
    try:
        return c.call(method, path, body)
    except Gns3Error as e:
        raise ToolError(str(e)[:300]) from None


def version(c) -> dict:
    return _call(c, "GET", "/version")


def projects(c) -> list:
    return [{"project_id": p.get("project_id"), "name": p.get("name"), "status": p.get("status")} for p in _call(c, "GET", "/projects")]


def nodes(c, pid: str) -> list:
    if not UUID.match(pid or ""):
        raise ToolError("invalid project id")
    return [{"node_id": n.get("node_id"), "name": n.get("name"), "type": n.get("node_type"), "status": n.get("status"), "console_type": n.get("console_type"),
             "console_host": n.get("console_host"), "console": n.get("console")} for n in _call(c, "GET", f"/projects/{pid}/nodes")]


def project_action(c, pid: str, action: str) -> dict:
    if not UUID.match(pid or "") or action not in ("open", "close", "start", "stop"):
        raise ToolError("invalid project action")
    path = f"/projects/{pid}/nodes/{action}" if action in ("start", "stop") else f"/projects/{pid}/{action}"
    return _call(c, "POST", path, {})


def create_project(c, name: str) -> dict:
    if not NAME.match(name or ""):
        raise ToolError("project name: 1-60 letters, digits, space . _ -")
    return _call(c, "POST", "/projects", {"name": name})


def node_console(c, pid: str, node_id: str, command: Optional[str] = None, read_secs: float = 2.0, allow_remote: bool = False) -> str:
    """Connect to the console the SERVER reports for this node (telnet), optionally send one command, return the text."""
    node = next((n for n in nodes(c, pid) if n["node_id"] == node_id), None)
    if not node or not node.get("console"):
        raise ToolError("that node has no console (is it started?)")
    if node.get("console_type") not in (None, "telnet"):
        raise ToolError(f"console type '{node.get('console_type')}' is not supported here (telnet only)")
    host = node.get("console_host")
    if host in (None, "", "0.0.0.0", "::"):
        host = getattr(c, "host", "127.0.0.1")
    return consoles.telnet_exchange(host, node["console"], command, read_secs, allow_remote=allow_remote)
