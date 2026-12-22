"""
NetLab - Practical Networking Labs + 500 LAN / Client-Server Design Projects
Run:  pip install -r requirements.txt
      streamlit run netlab_app.py
Users database: netlab_users.db is created in this folder (override with env var NETLAB_DB).
Default administrator on first run: see netlab/auth.py (DEFAULT_ADMIN_USER / DEFAULT_ADMIN_PW) - changed at first login.
"""
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

import io, json, math, random, socket, threading, zipfile, ipaddress
import os, re, time, hmac, hashlib, secrets, sqlite3, datetime
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from PIL import Image
from matplotlib.patches import FancyBboxPatch, Rectangle, Ellipse, Circle, Polygon, Arc
from matplotlib.offsetbox import OffsetImage, AnnotationBbox

st.set_page_config(page_title="NetLab", page_icon="🌐", layout="wide")   # must be the first Streamlit call

from netlab.auth import auth_gate, change_password_form, init_db, page_admin   # noqa: E402
from netlab.pages import PAGES                                                  # noqa: E402



from netlab.auth import (
    auth_gate,
    change_password_form,
    init_db,
    page_admin
)

from netlab.auth import (
    auth_gate,
    change_password_form,
    init_db,
    page_admin
)

def main():
    init_db()
    user = auth_gate()
    pages = dict(PAGES)
    if user["is_admin"]:
        pages["Admin: user accounts"] = page_admin
    st.sidebar.title("NetLab")
    st.sidebar.markdown(f"👤 **{user['full_name']}**  \n{user['role']}" + ("  ·  admin" if user["is_admin"] else ""))
    if st.sidebar.button("Log out"):
        st.session_state.clear(); st.rerun()
    with st.sidebar.expander("Change password"):
        change_password_form(user)
    st.sidebar.divider()
    pages[st.sidebar.radio("Section", list(pages))]()


main()
