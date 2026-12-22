"""Role policy. ONLY administrators have full access; every other role gets read-only use of the teaching content."""
import streamlit as st

from toolbridge import safe as tool_safe

ADMIN_ONLY = {
    "download": "Downloads and exports outside the three open sections",
    "run_code": "Running arbitrary code on the host (it could read or copy the package)",
    "package_files": "Direct access to package files, datasets as files and configuration",
    "user_admin": "User management, role changes",
    "security_admin": "Audit log, integrity verification, security settings",
}
# Sections that are FULLY open to every signed-in user (downloads/exports, tool connectors, no browser deterrents)
OPEN_SECTIONS = {"lan_design": "LAN Design Studio (500)", "real_tools": "Lab 0 & Real Tools", "handson": "Hands-on Projects (50)"}
READ_ONLY = ["View lecture notes, problems, labs, designs and simulations", "Take self-checks and save own progress and parameter sets", "Change own password"]


def current_user() -> dict:
    return st.session_state.get("user") or {}


def is_admin() -> bool:
    """True only for an active administrator. The session user is re-read from the database on every run (auth_gate)."""
    u = current_user()
    return bool(u.get("is_admin")) and u.get("status", "active") == "active"


def set_section(key: str) -> None:
    st.session_state["_section"] = key


def section() -> str:
    return st.session_state.get("_section", "restricted")


def section_open() -> bool:
    return section() in OPEN_SECTIONS


def can(feature: str) -> bool:
    """Administrators: everything. Everyone else: downloads only inside the open sections; tool actions (capture, GNS3, Docker, launching
    Packet Tracer) only in Lab 0 and only when CPE451_TOOL_MODE=local (a shared hosted server keeps them administrator-only)."""
    if is_admin():
        return True
    if feature == "download":
        return section_open()
    if feature == "tool_actions":
        return section() == "real_tools" and tool_safe.mode() == "local"
    return feature not in ADMIN_ONLY and feature != "tool_actions"


def require_admin(feature: str = "") -> bool:
    """Page-level guard: shows a notice and returns False for non-administrators."""
    if is_admin():
        return True
    st.error("Administrators only." + (f" ({ADMIN_ONLY.get(feature, feature)})" if feature else ""))
    return False
