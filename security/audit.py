"""Tamper-evident audit log: every row stores sha256(previous_hash | time | user | action | detail). Editing, deleting or
re-ordering any row breaks the chain from that row onwards and verify() reports the first bad id.
Never pass secrets (passwords, tokens) as detail."""
import hashlib
import sqlite3
from datetime import datetime, timezone

import streamlit as st

GENESIS = "0" * 64


def _conn():
    from netlab import auth
    c = sqlite3.connect(auth.DB_PATH, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, username TEXT, action TEXT, detail TEXT, prev TEXT, hash TEXT)")
    return c


def _h(prev, ts, user, action, detail):
    return hashlib.sha256(f"{prev}|{ts}|{user}|{action}|{detail}".encode("utf-8")).hexdigest()


def log(action: str, detail: str = "", username: str = None) -> None:
    """Append one event. Never raises (auditing must not break the app)."""
    try:
        user = username if username is not None else (st.session_state.get("user") or {}).get("username", "-")
        detail = str(detail).replace("\n", " ")[:200]
        c = _conn()
        try:
            c.execute("BEGIN IMMEDIATE")                       # serialise writers so the chain cannot fork
            last = c.execute("SELECT hash FROM audit ORDER BY id DESC LIMIT 1").fetchone()
            prev = last["hash"] if last else GENESIS
            ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
            c.execute("INSERT INTO audit(ts,username,action,detail,prev,hash) VALUES (?,?,?,?,?,?)", (ts, user, action, detail, prev, _h(prev, ts, user, action, detail)))
            c.commit()
        finally:
            c.close()
    except Exception:
        pass


def verify():
    """Returns (ok, rows_checked, first_bad_id_or_None)."""
    c = _conn()
    try:
        prev, n = GENESIS, 0
        for r in c.execute("SELECT * FROM audit ORDER BY id"):
            n += 1
            if r["prev"] != prev or r["hash"] != _h(prev, r["ts"], r["username"], r["action"], r["detail"]):
                return False, n, r["id"]
            prev = r["hash"]
        return True, n, None
    finally:
        c.close()


def recent(limit: int = 300):
    c = _conn()
    try:
        return [dict(r) for r in c.execute("SELECT id, ts, username, action, detail FROM audit ORDER BY id DESC LIMIT ?", (limit,))]
    finally:
        c.close()
