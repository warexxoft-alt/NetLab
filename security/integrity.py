"""Package integrity manifest: SHA-256 of every code/data file. Mode (CPE451_INTEGRITY): off | warn (default; administrators see
a banner) | enforce (non-administrators are blocked until the package is restored). Rebuild after legitimate edits:
python tools/seal_package.py manifest"""
import hashlib
import json
import os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {"__pycache__", ".git", ".venv", "venv", ".pytest_cache"}
EXCLUDE_FILES = {"MANIFEST.json"}
EXCLUDE_EXT = (".pyc", ".db", ".db-journal", ".sealed", ".zip")


def mode() -> str:
    m = os.environ.get("CPE451_INTEGRITY", "warn").lower()
    return m if m in ("off", "warn", "enforce") else "warn"


def _files(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in EXCLUDE_DIRS)
        for f in sorted(files):
            if f in EXCLUDE_FILES or f.endswith(EXCLUDE_EXT):
                continue
            yield os.path.join(d, f)


def build(root=ROOT) -> dict:
    out = {}
    for p in _files(root):
        with open(p, "rb") as fh:
            out[os.path.relpath(p, root).replace(os.sep, "/")] = hashlib.sha256(fh.read()).hexdigest()
    return out


def write(root=ROOT) -> int:
    files = build(root)
    with open(os.path.join(root, "MANIFEST.json"), "w", encoding="utf-8") as fh:
        json.dump({"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "files": files}, fh, indent=1, sort_keys=True)
    return len(files)


def verify(root=ROOT) -> dict:
    path = os.path.join(root, "MANIFEST.json")
    if not os.path.exists(path):
        return {"ok": None, "modified": [], "missing": [], "added": [], "checked": 0, "note": "no MANIFEST.json"}
    expected = json.load(open(path, encoding="utf-8"))["files"]
    actual = build(root)
    modified = sorted(k for k in expected if k in actual and actual[k] != expected[k])
    missing = sorted(k for k in expected if k not in actual)
    added = sorted(k for k in actual if k not in expected)
    return {"ok": not (modified or missing or added), "modified": modified, "missing": missing, "added": added, "checked": len(expected), "note": ""}
