"""Docker connector: allow-listed, mostly read-only commands (no user-supplied arguments reach the docker CLI)."""
import json
import shutil
from typing import Callable, Optional

from toolbridge import inventory, safe
from toolbridge.safe import ToolError


def _docker(which: Callable = shutil.which) -> str:
    import platform
    p = inventory.find("docker", platform.system(), which)
    if not p:
        raise ToolError("Docker is not installed on the machine running this app")
    return p


def _json_lines(text: str) -> list:
    out = []
    for line in text.splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            pass
    return out


def info(which: Callable = shutil.which, run: Callable = safe.run) -> dict:
    r = run([_docker(which), "info", "--format", "{{json .}}"], timeout=25)
    if r["rc"] != 0:
        raise ToolError("the Docker daemon is not reachable: " + (r["err"].strip()[:200] or "not running"))
    d = json.loads(r["out"])
    return {k: d.get(k) for k in ("ServerVersion", "OperatingSystem", "NCPU", "MemTotal", "ContainersRunning", "Containers", "Images", "CgroupDriver")}


def ps(all_containers: bool = False, which: Callable = shutil.which, run: Callable = safe.run) -> list:
    args = [_docker(which), "ps", "--format", "{{json .}}"] + (["-a"] if all_containers else [])
    r = run(args, timeout=20)
    if r["rc"] != 0:
        raise ToolError("docker ps failed: " + r["err"].strip()[:200])
    return [{k: c.get(k) for k in ("ID", "Names", "Image", "Status", "Ports")} for c in _json_lines(r["out"])]


def images(which: Callable = shutil.which, run: Callable = safe.run) -> list:
    r = run([_docker(which), "images", "--format", "{{json .}}"], timeout=20)
    if r["rc"] != 0:
        raise ToolError("docker images failed: " + r["err"].strip()[:200])
    return [{k: c.get(k) for k in ("Repository", "Tag", "ID", "Size")} for c in _json_lines(r["out"])]


def hello(which: Callable = shutil.which, run: Callable = safe.run) -> dict:
    """The standard end-to-end check: runs the tiny official hello-world image (pulls it the first time, so it needs Internet once)."""
    r = run([_docker(which), "run", "--rm", "--network", "none", "hello-world"], timeout=90)
    return {"ok": r["rc"] == 0, "output": (r["out"] or r["err"]).strip()[:1500]}
