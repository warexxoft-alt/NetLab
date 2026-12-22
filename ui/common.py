"""Shared UI helpers: paths, progress store, edition / lecturer gating, cached lab runs."""
import os
import sqlite3
from datetime import datetime

import pandas as pd
import streamlit as st

import assessment as AS
import labs as L

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))          # project root
DB_PATH = os.path.join(os.environ.get("CPE451_DATA_DIR") or HERE, "progress.db")   # sealed deployments: outside the sealed content
DATA_OLD = os.path.join(HERE, "datasets")
DATA_PKG = os.path.join(HERE, "package", "datasets")
LECTURER_ROLES = ("Lecturer / Instructor",)


def current_user() -> dict:
    return st.session_state.get("user") or {}


def current_student() -> str:
    """The signed-in username is the student identity (replaces the old optional 'Student ID' box)."""
    return current_user().get("username", "")


def is_lecturer() -> bool:
    """Lecturer features need the lecturer *edition* AND an authorised account:
    an administrator, a user the administrator has given the 'Lecturer / Instructor' role,
    or (legacy) the CPE451_PASSCODE entered in the sidebar. The student edition never unlocks them."""
    if AS.edition() != "lecturer":
        return False
    u = current_user()
    if u.get("is_admin") or u.get("role") in LECTURER_ROLES:
        return True
    return AS.lecturer_unlocked(st.session_state.get("lec_pass", "")) if os.environ.get("CPE451_PASSCODE") else False


def chap_label(c) -> str:
    from chapters import CHAPTERS
    return f"{c}. {CHAPTERS[c]}"


# ------------------------------------------------------------------ progress store
def db():
    c = sqlite3.connect(DB_PATH)
    c.execute("CREATE TABLE IF NOT EXISTS attempts(student TEXT, problem_id TEXT, correct INTEGER, ts TEXT)")
    return c


def record(student, pid, ok):
    if student:
        with db() as c:
            c.execute("INSERT INTO attempts VALUES(?,?,?,?)", (student, pid, int(ok), datetime.now().isoformat(timespec="seconds")))


def load_attempts(student):
    with db() as c:
        return pd.read_sql_query("SELECT * FROM attempts WHERE student=? ORDER BY ts", c, params=(student,))


@st.cache_data(show_spinner=False)
def run_lab_cached(lab_id):
    return L.run_lab(L.get_lab(lab_id))


@st.cache_data(show_spinner=False)
def lab_manual_markdown():
    return L.manual_markdown(run_lab_cached)
