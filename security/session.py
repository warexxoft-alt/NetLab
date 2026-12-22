"""Idle-session timeout (default 30 minutes; CPE451_IDLE_MINUTES to change, 0 to disable)."""
import os
import time

import streamlit as st

from security import audit


def timeout_minutes() -> int:
    try:
        return int(os.environ.get("CPE451_IDLE_MINUTES", "30"))
    except ValueError:
        return 30


def enforce() -> None:
    u = st.session_state.get("user")
    if not u:
        return
    now, limit = time.time(), timeout_minutes()
    last = st.session_state.get("_last_seen", now)
    if limit > 0 and now - last > limit * 60:
        audit.log("idle_logout", "", u.get("username"))
        st.session_state.clear()
        st.rerun()
        st.stop()
    st.session_state["_last_seen"] = now
