# app.py
# Run with:  streamlit run "Network Lab Simulator – 50 Hands-on Projects.py"
#
# Required packages:
#   pip install streamlit pyvis networkx pandas numpy ipaddress fpdf2 pywhatkit

import streamlit as st
import networkx as nx
import pandas as pd
import numpy as np
import ipaddress
import binascii
import tempfile
import os
import json
import sqlite3
import hashlib
import secrets
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from email.mime.text import MIMEText
from datetime import datetime
from dataclasses import dataclass

from pyvis.network import Network
import streamlit.components.v1 as components
from fpdf import FPDF
import pywhatkit

# ------------------------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------------------------
st.set_page_config(
    page_title="Network Lab Simulator – 50 Hands-on Projects",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------------------
# CONSTANTS
# ------------------------------------------------------------------------------
try:
    DB_PATH = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "network_lab_users.db"
    )
except NameError:
    DB_PATH = os.path.join(os.getcwd(), "network_lab_users.db")

TOPOLOGY_OPTIONS = [
    "Star (Switch-Centric)", "Tree (Hierarchical)",
    "Mesh (Partial)", "Bus (Legacy)",
]
PROTOCOL_OPTIONS = ["TCP", "UDP"]
ERROR_METHOD_OPTIONS = ["CRC-32", "Internet Checksum", "Parity Bit", "Hamming(7,4)"]
SECURITY_OPTIONS = [
    "Firewall", "VLAN Segmentation", "ACL", "IDS/IPS", "VPN", "Port Security",
]

DEFAULT_LAB_CONFIG = {
    "num_clients": 12, "num_switches": 3, "num_routers": 2,
    "num_servers": 2, "num_printers": 1,
    "topology_type": TOPOLOGY_OPTIONS[0],
    "base_network": "192.168.10.0/24",
    "primary_protocol": "TCP",
    "error_method": "CRC-32",
    "security_measures": ["Firewall", "VLAN Segmentation"],
}

# ------------------------------------------------------------------------------
# DATACLASSES
# ------------------------------------------------------------------------------
@dataclass
class Node:
    id: str
    label: str
    type: str = "device"
    status: str = "ok"


@dataclass
class Link:
    source: str
    target: str


# ------------------------------------------------------------------------------
# DATABASE
# ------------------------------------------------------------------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id        TEXT PRIMARY KEY,
            full_name      TEXT NOT NULL,
            email          TEXT NOT NULL,
            password_hash  TEXT NOT NULL,
            salt           TEXT NOT NULL,
            registered_at  TEXT NOT NULL
        )
        """
    )
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS lab_configs (
            config_id    INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id      TEXT NOT NULL,
            config_name  TEXT NOT NULL,
            config_json  TEXT NOT NULL,
            created_at   TEXT NOT NULL,
            UNIQUE(user_id, config_name)
        )
        """
    )
    conn.commit()
    conn.close()


def hash_password(password: str, salt: str = None):
    if salt is None:
        salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000
    )
    return digest.hex(), salt


def register_user(user_id, full_name, email, password):
    user_id = user_id.strip()
    if not user_id:
        return False, "User ID cannot be empty."
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,))
        if c.fetchone():
            return False, (
                f"User ID '{user_id}' is already registered. "
                f"Please choose a different ID."
            )
        pwd_hash, salt = hash_password(password)
        c.execute(
            "INSERT INTO users "
            "(user_id, full_name, email, password_hash, salt, registered_at) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, full_name, email, pwd_hash, salt,
             datetime.now().isoformat()),
        )
        conn.commit()
        return True, f"Welcome, {full_name}! Registration successful."
    except sqlite3.IntegrityError:
        return False, (
            f"User ID '{user_id}' is already registered. "
            f"Please choose a different ID."
        )
    except Exception as e:
        return False, f"Registration failed: {e}"
    finally:
        conn.close()


def verify_login(user_id, password):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "SELECT password_hash, salt, full_name FROM users WHERE user_id = ?",
        (user_id.strip(),),
    )
    row = c.fetchone()
    conn.close()
    if not row:
        return False, "User ID not found. Please register first."
    stored_hash, salt, name = row
    computed_hash, _ = hash_password(password, salt)
    if computed_hash == stored_hash:
        return True, (name or user_id.strip())
    return False, "Incorrect password."


def lookup_full_name(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("SELECT full_name FROM users WHERE user_id = ?", (user_id,))
        row = c.fetchone()
        conn.close()
        return row[0] if row else None
    except Exception:
        return None


def save_lab_config(user_id, config_name, config_dict):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    try:
        c.execute(
            "INSERT OR REPLACE INTO lab_configs "
            "(user_id, config_name, config_json, created_at) VALUES (?, ?, ?, ?)",
            (user_id, config_name, json.dumps(config_dict),
             datetime.now().isoformat()),
        )
        conn.commit()
        return True, f"Config '{config_name}' saved."
    except Exception as e:
        return False, f"Save failed: {e}"
    finally:
        conn.close()


def list_user_configs(user_id):
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute(
            "SELECT config_name, config_json, created_at "
            "FROM lab_configs WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,),
        )
        rows = c.fetchall()
        conn.close()
    except Exception:
        return []
    out = []
    for name, cfg_json, created_at in rows:
        try:
            cfg = json.loads(cfg_json)
        except Exception:
            cfg = {}
        out.append({"name": name, "config": cfg, "created_at": created_at})
    return out


def delete_lab_config(user_id, config_name):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute(
        "DELETE FROM lab_configs WHERE user_id = ? AND config_name = ?",
        (user_id, config_name),
    )
    conn.commit()
    conn.close()


init_db()

# ------------------------------------------------------------------------------
# SESSION DEFAULTS / PENDING CONFIG / CLEANUP / GUARD
# ------------------------------------------------------------------------------
def init_session_defaults():
    for k, v in DEFAULT_LAB_CONFIG.items():
        if k not in st.session_state:
            st.session_state[k] = v


def apply_pending_config():
    cfg = st.session_state.get("pending_config")
    if not cfg:
        return
    for k in ["num_clients", "num_switches", "num_routers",
              "num_servers", "num_printers"]:
        if k in cfg:
            try:
                st.session_state[k] = int(cfg[k])
            except Exception:
                pass
    if cfg.get("topology_type") in TOPOLOGY_OPTIONS:
        st.session_state.topology_type = cfg["topology_type"]
    if cfg.get("primary_protocol") in PROTOCOL_OPTIONS:
        st.session_state.primary_protocol = cfg["primary_protocol"]
    if cfg.get("error_method") in ERROR_METHOD_OPTIONS:
        st.session_state.error_method = cfg["error_method"]
    if "base_network" in cfg:
        st.session_state.base_network = str(cfg["base_network"])
    if "security_measures" in cfg:
        st.session_state.security_measures = [
            s for s in cfg["security_measures"] if s in SECURITY_OPTIONS
        ]
    st.session_state.pending_config = None


def clamp_and_validate():
    st.session_state.num_clients  = max(1, min(100, int(st.session_state.num_clients)))
    st.session_state.num_switches = max(0, min(20,  int(st.session_state.num_switches)))
    st.session_state.num_routers  = max(0, min(10,  int(st.session_state.num_routers)))
    st.session_state.num_servers  = max(0, min(10,  int(st.session_state.num_servers)))
    st.session_state.num_printers = max(0, min(10,  int(st.session_state.num_printers)))
    if st.session_state.topology_type not in TOPOLOGY_OPTIONS:
        st.session_state.topology_type = TOPOLOGY_OPTIONS[0]
    if st.session_state.primary_protocol not in PROTOCOL_OPTIONS:
        st.session_state.primary_protocol = PROTOCOL_OPTIONS[0]
    if st.session_state.error_method not in ERROR_METHOD_OPTIONS:
        st.session_state.error_method = ERROR_METHOD_OPTIONS[0]
    st.session_state.security_measures = [
        s for s in st.session_state.security_measures if s in SECURITY_OPTIONS
    ]


def cleanup_session():
    """Wipe every auth / lab / widget key so a fresh session starts cleanly."""
    for k in list(st.session_state.keys()):
        try:
            del st.session_state[k]
        except Exception:
            pass


def get_uid():
    """
    Return the current user_id — or halt the script if the user is not logged in.
    Guarantees subsequent code NEVER runs with a missing user_id.
    """
    uid = st.session_state.get("user_id")
    if not uid:
        st.session_state.clear()
        st.rerun()
        st.stop()   # belt-and-braces: only reached if st.rerun() does not halt
    return uid


def require_auth_or_render():
    """
    Render the auth page if user_id + full_name are missing.
    Halt execution after rendering so the main app never runs unauthenticated.
    """
    if ("user_id" not in st.session_state) or ("full_name" not in st.session_state):
        render_auth_page()
        st.stop()


init_session_defaults()
apply_pending_config()
clamp_and_validate()

# ------------------------------------------------------------------------------
# SESSION RECOVERY (user_id present but full_name missing)
# ------------------------------------------------------------------------------
if "user_id" in st.session_state and "full_name" not in st.session_state:
    recovered = lookup_full_name(st.session_state.user_id)
    if recovered:
        st.session_state.full_name = recovered
    else:
        st.session_state.pop("user_id", None)
        st.session_state.pop("pending_config", None)

# ------------------------------------------------------------------------------
# AUTH PAGE
# ------------------------------------------------------------------------------
def render_auth_page():
    st.title("🔐 Network Lab Simulator — Sign In")
    st.caption(
        "Register once with a unique User ID. "
        "After signing in you can build, save, and regenerate configured labs."
    )

    tab_login, tab_reg = st.tabs(["🔑 Login", "🆕 Register"])

    # ---------- LOGIN ----------
    with tab_login:
        login_ok = False
        with st.form("login_form"):
            uid = st.text_input("User ID", key="login_uid")
            pwd = st.text_input("Password", type="password", key="login_pwd")
            submitted = st.form_submit_button("Login")
            if submitted:
                if not uid or not pwd:
                    st.error("Please enter both User ID and Password.")
                else:
                    ok, msg = verify_login(uid, pwd)
                    if ok:
                        st.session_state.user_id = uid.strip()
                        st.session_state.full_name = msg
                        try:
                            configs = list_user_configs(uid.strip())
                            if configs:
                                st.session_state.pending_config = configs[0]["config"]
                        except Exception:
                            pass
                        login_ok = True
                        st.success(f"Logged in as {msg}.")
                    else:
                        st.error(msg)
        if login_ok:
            st.rerun()

    # ---------- REGISTER ----------
    with tab_reg:
        register_ok = False
        with st.form("register_form"):
            st.markdown("**Choose a unique User ID** — each ID can only be used once.")
            uid = st.text_input("User ID (unique)", key="reg_uid")
            name = st.text_input("Full Name", key="reg_name")
            email = st.text_input("Email", key="reg_email")
            pwd = st.text_input("Password (min 6 chars)", type="password", key="reg_pwd")
            pwd2 = st.text_input("Confirm Password", type="password", key="reg_pwd2")
            submitted = st.form_submit_button("Register")
            if submitted:
                if not uid or not name or not email or not pwd:
                    st.error("All fields are required.")
                elif pwd != pwd2:
                    st.error("Passwords do not match.")
                elif len(pwd) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    ok, msg = register_user(uid, name, email, pwd)
                    if ok:
                        try:
                            save_lab_config(uid.strip(), "Initial Config",
                                            DEFAULT_LAB_CONFIG)
                        except Exception:
                            pass
                        st.session_state.user_id = uid.strip()
                        st.session_state.full_name = name
                        st.session_state.pending_config = dict(DEFAULT_LAB_CONFIG)
                        register_ok = True
                        st.success(msg)
                    else:
                        st.error(msg)
        if register_ok:
            st.rerun()


# ------------------------------------------------------------------------------
# AUTH GATE — halt here if unauthenticated
# ------------------------------------------------------------------------------
if ("user_id" not in st.session_state) or ("full_name" not in st.session_state):
    render_auth_page()
    st.stop()

# ------------------------------------------------------------------------------
# MAIN APP
# ------------------------------------------------------------------------------
st.title("🌐 Network Lab Simulator – 50 Hands-on Projects")
st.caption(
    f"Signed in as **{st.session_state.get('full_name', 'user')}** "
    f"(`{st.session_state.get('user_id', '—')}`) · "
    "Design LANs & client-server networks, save configured labs, run 50 hands-on labs."
)

# ------------------------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------------------------
with st.sidebar:
    current_user_id = get_uid()              # halts if not logged in

    st.markdown(
        f"👤 **{st.session_state.get('full_name', 'user')}**  \n"
        f"🆔 `{current_user_id}`"
    )
    if st.button("🚪 Logout", use_container_width=True):
        cleanup_session()
        st.session_state.clear()
        st.rerun()
        st.stop()                             # never reached if st.rerun halts

    st.markdown("---")
    st.header("🔧 Network Design Parameters")

    num_clients  = st.number_input("Client Nodes", min_value=1,  max_value=100, key="num_clients")
    num_switches = st.number_input("Switches",     min_value=0,  max_value=20,  key="num_switches")
    num_routers  = st.number_input("Routers",      min_value=0,  max_value=10,  key="num_routers")
    num_servers  = st.number_input("Servers",      min_value=0,  max_value=10,  key="num_servers")
    num_printers = st.number_input("Printers",     min_value=0,  max_value=10,  key="num_printers")

    topology_type = st.selectbox("LAN Topology", TOPOLOGY_OPTIONS, key="topology_type")
    base_network = st.text_input("Base IP / CIDR", key="base_network")
    primary_protocol = st.selectbox(
        "Primary Transport Protocol", PROTOCOL_OPTIONS, key="primary_protocol"
    )
    error_method = st.selectbox(
        "Default Error-Detection Method", ERROR_METHOD_OPTIONS, key="error_method"
    )
    security_measures = st.multiselect(
        "Security Measures to Include", SECURITY_OPTIONS, key="security_measures"
    )

    st.markdown("---")
    st.header("💾 Lab Configurations")

    current_config = {
        "num_clients": int(num_clients), "num_switches": int(num_switches),
        "num_routers": int(num_routers), "num_servers": int(num_servers),
        "num_printers": int(num_printers),
        "topology_type": topology_type,
        "base_network": base_network,
        "primary_protocol": primary_protocol,
        "error_method": error_method,
        "security_measures": list(security_measures),
    }

    with st.expander("💾 Save current settings as…", expanded=False):
        cfg_name = st.text_input("Config name", key="new_config_name")
        if st.button("Save Config", use_container_width=True):
            if not cfg_name.strip():
                st.error("Please enter a config name.")
            else:
                ok, msg = save_lab_config(current_user_id, cfg_name.strip(),
                                          current_config)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    user_configs = list_user_configs(current_user_id)
    if user_configs:
        config_names = [c["name"] for c in user_configs]
        selected_cfg = st.selectbox(
            "Load / delete config", config_names, key="selected_config_name"
        )
        col1, col2 = st.columns(2)
        if col1.button("📂 Load", use_container_width=True):
            match = next((c for c in user_configs if c["name"] == selected_cfg), None)
            if match:
                st.session_state.pending_config = match["config"]
                st.success(f"Loaded '{selected_cfg}'.")
                st.rerun()
        if col2.button("🗑️ Delete", use_container_width=True):
            delete_lab_config(current_user_id, selected_cfg)
            st.success(f"Deleted '{selected_cfg}'.")
            st.rerun()
    else:
        st.info("No saved configs yet. Use *Save current settings as…*")

    st.markdown("---")
    st.info("All simulations run locally. Adjust parameters above — the whole "
            "app updates live, and saving a config preserves your design.")

# ------------------------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------------------------
@st.cache_data
def build_topology(n_clients, n_switches, n_routers, n_servers, n_printers, topo):
    G = nx.Graph()
    nodes, links = [], []
    counter = {"n": 0}

    def add_node(label, ntype):
        nid = f"N{counter['n']}"
        counter["n"] += 1
        nodes.append(Node(id=nid, label=label, type=ntype, status="ok"))
        G.add_node(nid, label=label, ntype=ntype)
        return nid

    client_ids  = [add_node(f"PC-{i+1}", "client") for i in range(n_clients)]
    switch_ids  = [add_node(f"SW-{i+1}", "switch") for i in range(n_switches)]
    router_ids  = [add_node(f"R-{i+1}", "router") for i in range(n_routers)]
    server_ids  = [add_node(f"SRV-{i+1}", "server") for i in range(n_servers)]
    printer_ids = [add_node(f"PRN-{i+1}", "printer") for i in range(n_printers)]

    if topo.startswith("Star") or topo.startswith("Tree"):
        if switch_ids:
            for i, cid in enumerate(client_ids):
                sid = switch_ids[i % len(switch_ids)]
                links.append(Link(source=cid, target=sid))
                G.add_edge(cid, sid)
            for i, sid in enumerate(switch_ids):
                if router_ids:
                    rid = router_ids[i % len(router_ids)]
                    links.append(Link(source=sid, target=rid))
                    G.add_edge(sid, rid)
            for sid in server_ids + printer_ids:
                target = (switch_ids[0] if switch_ids
                          else (router_ids[0] if router_ids else None))
                if target:
                    links.append(Link(source=sid, target=target))
                    G.add_edge(sid, target)
        else:
            for cid in client_ids + server_ids + printer_ids:
                if router_ids:
                    rid = router_ids[0]
                    links.append(Link(source=cid, target=rid))
                    G.add_edge(cid, rid)
    elif topo.startswith("Mesh"):
        all_ids = client_ids + switch_ids + router_ids + server_ids + printer_ids
        for i in range(len(all_ids)):
            for j in range(i + 1, min(i + 3, len(all_ids))):
                links.append(Link(source=all_ids[i], target=all_ids[j]))
                G.add_edge(all_ids[i], all_ids[j])
    elif topo.startswith("Bus"):
        all_ids = client_ids + switch_ids + router_ids + server_ids + printer_ids
        for i in range(len(all_ids) - 1):
            links.append(Link(source=all_ids[i], target=all_ids[i + 1]))
            G.add_edge(all_ids[i], all_ids[i + 1])
    return nodes, links, G


def allocate_ips(base_cidr, n_hosts):
    try:
        net = ipaddress.ip_network(base_cidr, strict=False)
    except ValueError:
        return ["invalid CIDR"] * n_hosts, "invalid"
    hosts = list(net.hosts())
    if n_hosts > len(hosts):
        return [str(net.network_address)] * n_hosts, str(net)
    return [str(h) for h in hosts[:n_hosts]], str(net)


def parity_bit(data, parity="even"):
    ones = data.count("1")
    bit = ("0" if ones % 2 == 0 else "1") if parity == "even" else ("1" if ones % 2 == 0 else "0")
    return bit, data + bit


def internet_checksum(data):
    if len(data) % 2:
        data += b"\x00"
    s = 0
    for i in range(0, len(data), 2):
        word = (data[i] << 8) + data[i + 1]
        s += word
        s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF


def crc32_bytes(data):
    return binascii.crc32(data) & 0xFFFFFFFF


def hamming_7_4(data_bits):
    d = [int(b) for b in data_bits]
    p1 = d[0] ^ d[1] ^ d[3]
    p2 = d[0] ^ d[2] ^ d[3]
    p4 = d[1] ^ d[2] ^ d[3]
    return f"{p1}{p2}{d[0]}{p4}{d[1]}{d[2]}{d[3]}"


def simulate_stop_and_wait(frames, loss_prob=0.1):
    log = []
    for i, f in enumerate(frames):
        log.append(f"Sender -> {f}")
        if np.random.rand() < loss_prob:
            log.append(f"[X] {f} lost - timeout, retransmit")
            log.append(f"Sender -> {f} (retry)")
        log.append(f"Receiver <- ACK {i}")
    return log


def simulate_sliding_window(frames, window=3, loss_prob=0.1):
    log, base = [], 0
    while base < len(frames):
        for i in range(base, min(base + window, len(frames))):
            log.append(f"Sender -> {frames[i]}")
        acked = base
        for i in range(base, min(base + window, len(frames))):
            if np.random.rand() > loss_prob:
                log.append(f"Receiver <- ACK {i}")
                acked = i + 1
            else:
                log.append(f"[X] {frames[i]} lost")
                break
        if acked == base:
            acked = base + 1
        base = acked
    return log


def render_topology(nodes, links, height=520):
    if not nodes:
        st.warning("No devices to display. Increase device counts in the sidebar.")
        return
    net = Network(height=f"{height}px", width="100%", bgcolor="#ffffff",
                  font_color="#000000", directed=False)
    net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=150)
    color_map = {"client": "#4A90D9", "switch": "#50C878", "router": "#F5A623",
                 "server": "#9B59B6", "printer": "#E74C3C"}
    shape_map = {"client": "dot", "switch": "square", "router": "diamond",
                 "server": "triangle", "printer": "star"}
    for n in nodes:
        net.add_node(n.id, label=n.label, title=f"{n.type.upper()}: {n.label}",
                     color=color_map.get(n.type, "#888888"),
                     shape=shape_map.get(n.type, "dot"),
                     size=20 if n.type in ("router", "switch") else 15)
    for l in links:
        net.add_edge(l.source, l.target)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".html",
                                         mode="w", encoding="utf-8") as f:
            tmp_path = f.name
        net.save_graph(tmp_path)
        with open(tmp_path, "r", encoding="utf-8") as f:
            html = f.read()
        components.html(html, height=height + 30, scrolling=True)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass


def generate_pdf_report(doc_text: str) -> bytes:
    pdf = FPDF()
    pdf.set_margins(left=15, top=15, right=15)
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    usable_width = pdf.w - pdf.l_margin - pdf.r_margin

    def _render(text, size=11, style="", family="Helvetica", line_h=6):
        if text is None:
            text = ""
        text = str(text).encode("latin-1", errors="replace").decode("latin-1")
        pdf.set_font(family, style, size)
        char_w = pdf.get_string_width("W") or 2.0
        max_chars = max(int(usable_width / char_w) - 2, 8)
        if len(text) > max_chars:
            wrapped = []
            for word in text.split(" "):
                while len(word) > max_chars:
                    wrapped.append(word[:max_chars])
                    word = word[max_chars:]
                wrapped.append(word)
            text = " ".join(wrapped)
        pdf.set_x(pdf.l_margin)
        if text.strip():
            pdf.multi_cell(usable_width, line_h, text,
                           new_x="LMARGIN", new_y="NEXT")
        else:
            pdf.ln(line_h / 2)

    for raw_line in doc_text.split("\n"):
        line = raw_line.rstrip()
        if line.startswith("# "):
            _render(line[2:].strip(), size=16, style="B", line_h=10); pdf.ln(2)
        elif line.startswith("## "):
            _render(line[3:].strip(), size=13, style="B", line_h=8); pdf.ln(1)
        elif line.startswith("### "):
            _render(line[4:].strip(), size=12, style="B", line_h=7); pdf.ln(1)
        elif line.startswith("|"):
            _render(line, size=8, family="Courier", line_h=5)
        elif line.strip() == "---":
            pdf.ln(3)
        else:
            _render(line, size=11, line_h=6)

    out = pdf.output()
    return (bytes(out) if isinstance(out, (bytes, bytearray))
            else out.encode("latin-1", errors="replace"))


def send_email_with_pdf(smtp_server, smtp_port, sender_email, sender_password,
                        recipient_email, subject, body, pdf_bytes, pdf_filename):
    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = recipient_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))
    part = MIMEApplication(pdf_bytes, _subtype="pdf")
    part.add_header("Content-Disposition", f"attachment; filename={pdf_filename}")
    msg.attach(part)
    with smtplib.SMTP(smtp_server, smtp_port) as server:
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)


def send_whatsapp_message(phone_number, message):
    pywhatkit.sendwhatmsg_instantly(
        phone_no=phone_number, message=message, wait_time=15, tab_close=True
    )


# ------------------------------------------------------------------------------
# LAB CATEGORIES
# ------------------------------------------------------------------------------
LAB_CATEGORIES = {
    "1. Data Transmission": [
        "1.1 Stop-and-Wait ARQ simulation",
        "1.2 Sliding Window - Go-Back-N",
        "1.3 Sliding Window - Selective Repeat",
        "1.4 TCP vs UDP throughput comparison",
        "1.5 Packet fragmentation & reassembly",
        "1.6 Jitter & delay in real-time traffic",
        "1.7 Bandwidth throttling effects",
        "1.8 Packet loss & retransmission",
        "1.9 Flow-control window sizing",
        "1.10 Congestion control - slow start",
    ],
    "2. Protocol Configuration": [
        "2.1 DHCP server - IP lease process",
        "2.2 DNS resolution simulation",
        "2.3 Static routing between routers",
        "2.4 OSPF routing configuration",
        "2.5 RIP routing configuration",
        "2.6 VLAN configuration on switches",
        "2.7 Inter-VLAN routing (Router-on-a-Stick)",
        "2.8 NAT / PAT configuration",
        "2.9 HTTP / HTTPS server setup",
        "2.10 FTP server & client simulation",
    ],
    "3. Error Detection": [
        "3.1 Parity bit - even & odd",
        "3.2 Internet checksum (RFC 1071)",
        "3.3 CRC-32 calculation & verification",
        "3.4 Hamming(7,4) single-bit correction",
        "3.5 Single-bit error detection with parity",
        "3.6 Burst-error detection with CRC",
        "3.7 Compare parity vs checksum vs CRC",
        "3.8 Error injection & detection pipeline",
        "3.9 UDP checksum calculation",
        "3.10 Ethernet frame CRC verification",
    ],
    "4. Network Setup": [
        "4.1 Design a star-topology LAN",
        "4.2 Design a client-server network",
        "4.3 VLSM subnetting exercise",
        "4.4 IP address allocation plan",
        "4.5 Wireless LAN design",
        "4.6 Multi-floor office network",
        "4.7 Campus core-distribution-access design",
        "4.8 Interconnect two LANs with routers",
        "4.9 DMZ with firewall design",
        "4.10 Redundant network with STP",
    ],
    "5. Security & Documentation": [
        "5.1 LAN security policy generation",
        "5.2 Router ACL configuration",
        "5.3 Firewall ruleset design",
        "5.4 VLAN segmentation for security",
        "5.5 Site-to-site VPN design",
        "5.6 Protocol & IP-schema documentation",
        "5.7 Security-zone network diagram",
        "5.8 Risk assessment for network design",
        "5.9 Incident-response plan",
        "5.10 Compliance report (PCI-DSS / HIPAA)",
    ],
}

selected_category = st.sidebar.selectbox(
    "📚 Lab Category", list(LAB_CATEGORIES.keys())
)
selected_project = st.sidebar.selectbox(
    "🔬 Project", LAB_CATEGORIES[selected_category]
)

# ------------------------------------------------------------------------------
# TABS
# ------------------------------------------------------------------------------
tab_topology, tab_lab, tab_docs, tab_myconfigs = st.tabs([
    "🗺️ Topology & Parameters", "🧪 Lab Simulation",
    "📄 Documentation", "⚙️ My Configured Labs",
])

# ==============================================================================
# TAB 1 – TOPOLOGY
# ==============================================================================
with tab_topology:
    st.subheader("Network Topology Preview")
    nodes, links, G = build_topology(
        num_clients, num_switches, num_routers, num_servers, num_printers,
        topology_type,
    )
    render_topology(nodes, links, height=520)

    st.markdown("### Device Inventory")
    inv = pd.DataFrame(
        [
            ("Clients", num_clients, "End-user workstations"),
            ("Switches", num_switches, "Layer-2 access / distribution"),
            ("Routers", num_routers, "Layer-3 inter-LAN routing"),
            ("Servers", num_servers, "Application / file / DHCP / DNS"),
            ("Printers", num_printers, "Network-attached peripherals"),
        ],
        columns=["Device Type", "Count", "Role"],
    )
    st.dataframe(inv, use_container_width=True, hide_index=True)

    st.markdown("### IP Addressing Plan")
    total_hosts = (num_clients + num_servers + num_printers +
                   num_routers + num_switches)
    ips, net_str = allocate_ips(base_network, total_hosts + 10)
    ip_rows, idx = [], 0
    for label, count in [
        ("Router", num_routers), ("Switch (mgmt)", num_switches),
        ("Server", num_servers), ("Printer", num_printers),
        ("Client", num_clients),
    ]:
        for j in range(count):
            ip_rows.append({
                "Device": f"{label}-{j+1}",
                "IP Address": ips[idx],
                "Subnet": net_str,
            })
            idx += 1
    if ip_rows:
        st.dataframe(pd.DataFrame(ip_rows), use_container_width=True, hide_index=True)
    else:
        st.info("No devices configured yet.")

# ==============================================================================
# TAB 2 – LAB SIMULATION
# ==============================================================================
with tab_lab:
    st.subheader(f"🧪 {selected_project}")

    if selected_category.startswith("1"):
        frames = [f"Frame-{i+1}" for i in range(5)]
        if "1.1" in selected_project:
            st.code("\n".join(simulate_stop_and_wait(frames)), language="text")
            st.info("Stop-and-Wait: one frame at a time, ACK required before next frame.")
        elif "1.2" in selected_project:
            st.code("\n".join(simulate_sliding_window(frames, window=3)), language="text")
            st.info("Go-Back-N: sender retransmits all un-ACKed frames from the lost one.")
        elif "1.3" in selected_project:
            st.code("\n".join(simulate_sliding_window(frames, window=4, loss_prob=0.2)),
                    language="text")
            st.info("Selective Repeat: only the lost frame is retransmitted.")
        elif "1.4" in selected_project:
            c1, c2 = st.columns(2)
            c1.metric("TCP goodput (Mbps)", "85.0")
            c2.metric("UDP goodput (Mbps)", "95.0")
            st.caption("TCP adds overhead for reliability; UDP is lighter but loss-tolerant.")
        else:
            st.info("This lab demonstrates the selected transmission concept. "
                    "Adjust parameters in the sidebar to see changes.")
    elif selected_category.startswith("2"):
        if "2.1" in selected_project:
            st.markdown("#### DHCP DORA Process")
            st.code("Client -> DHCP DISCOVER (broadcast)\n"
                    "Server -> DHCP OFFER   (unicast)\n"
                    "Client -> DHCP REQUEST (broadcast)\n"
                    "Server -> DHCP ACK     (unicast)", language="text")
            st.success("Client receives IP, mask, gateway, DNS from the DHCP server.")
        elif "2.2" in selected_project:
            st.markdown("#### DNS Resolution")
            st.code("Client -> DNS Server: query www.lab.local\n"
                    "DNS Server -> Client: A record 192.168.10.50\n"
                    "Client -> 192.168.10.50 (HTTP GET /)", language="text")
            st.success("DNS maps human-readable names to IP addresses.")
        elif "2.6" in selected_project:
            st.markdown("#### VLAN Assignment")
            st.dataframe(pd.DataFrame({
                "VLAN ID": [10, 20, 30],
                "Name": ["Staff", "Students", "Servers"],
                "Ports": ["SW1 Fa0/1-10", "SW1 Fa0/11-20", "SW2 Fa0/1-5"],
            }), use_container_width=True, hide_index=True)
            st.success("VLANs segment broadcast domains and improve security.")
        else:
            st.info("Protocol configuration lab - details appear here.")
    elif selected_category.startswith("3"):
        sample_data, sample_bits = "Hello Lab", "1011"
        if "3.1" in selected_project:
            p_even, enc_even = parity_bit(sample_bits, "even")
            p_odd, enc_odd = parity_bit(sample_bits, "odd")
            st.write(f"Data bits: `{sample_bits}`")
            st.write(f"Even parity -> bit `{p_even}`, encoded: `{enc_even}`")
            st.write(f"Odd  parity -> bit `{p_odd}`, encoded: `{enc_odd}`")
            st.info("Parity detects single-bit errors but cannot correct them.")
        elif "3.2" in selected_project:
            chk = internet_checksum(sample_data.encode())
            st.write(f"Data: `{sample_data}`")
            st.write(f"Internet checksum (hex): `{chk:04X}`")
            st.info("Receiver recomputes the checksum; mismatch -> error detected.")
        elif "3.3" in selected_project:
            data = sample_data.encode()
            crc = crc32_bytes(data)
            corrupted = bytearray(data); corrupted[0] ^= 0x01
            st.write(f"CRC-32 (hex): `{crc:08X}`")
            st.write(f"CRC-32 after 1-bit flip: `{crc32_bytes(bytes(corrupted)):08X}`")
            st.success("CRC detects the error because the checksum changed.")
        elif "3.4" in selected_project:
            st.write(f"Data: `{sample_bits}` -> Hamming(7,4): `{hamming_7_4(sample_bits)}`")
            st.info("Hamming(7,4) can correct a single-bit error.")
        else:
            st.info("Error-detection lab - calculations and comparisons appear here.")
    elif selected_category.startswith("4"):
        if "4.3" in selected_project:
            st.markdown("#### VLSM Example")
            st.table(pd.DataFrame([
                ("Engineering", 50, "/26"),
                ("Sales", 25, "/27"),
                ("Support", 10, "/28"),
                ("WAN link", 2, "/30"),
            ], columns=["Department", "Hosts Needed", "Prefix"]))
            st.success("VLSM allocates address space efficiently.")
        elif "4.1" in selected_project:
            st.markdown("#### Star Topology Design")
            st.write(f"Your design has **{num_clients} clients**, "
                     f"**{num_switches} switches**, **{num_routers} routers**, "
                     f"**{num_servers} servers** and **{num_printers} printers** "
                     f"in a **{topology_type}** topology.")
            st.success("Star topology centralises traffic on switches.")
        else:
            st.info("Network-setup lab - design guidance appears here.")
    elif selected_category.startswith("5"):
        if "5.1" in selected_project:
            st.markdown(
                f"**LAN Security Policy (Generated {datetime.now():%Y-%m-%d})**\n\n"
                "- All client devices must authenticate via 802.1X.\n"
                "- VLAN segmentation: Staff, Students, Servers, Management.\n"
                "- Firewall rules: deny inbound by default.\n"
                "- Regular firmware updates on switches and routers.\n"
                "- Logging and monitoring with IDS/IPS.\n"
                f"- Selected measures: "
                f"{', '.join(security_measures) if security_measures else 'none'}."
            )
        elif "5.2" in selected_project:
            st.dataframe(pd.DataFrame([
                ("10", "permit", "tcp", "any", "192.168.10.10", "eq 80"),
                ("20", "permit", "tcp", "any", "192.168.10.10", "eq 443"),
                ("30", "deny",   "ip",  "any", "any",           ""),
            ], columns=["Seq", "Action", "Protocol", "Source", "Destination", "Port"]),
            use_container_width=True, hide_index=True)
            st.info("ACLs filter traffic based on source, destination, protocol and port.")
        else:
            st.info("Security & documentation lab - generated content appears here.")

# ==============================================================================
# TAB 3 – DOCUMENTATION (PDF / Email / WhatsApp)
# ==============================================================================
with tab_docs:
    doc_uid = get_uid()                      # halt if session expired mid-run
    st.subheader("📄 Generated Network Documentation")

    if st.button("🔄 Generate Full Documentation Package"):
        doc_md = f"""
# Network Design & Lab Documentation
**Generated:** {datetime.now():%Y-%m-%d %H:%M:%S}
**User:** {st.session_state.get('full_name','user')} (`{doc_uid}`)

## 1. Design Summary
| Parameter | Value |
|-----------|-------|
| Topology | {topology_type} |
| Clients | {num_clients} |
| Switches | {num_switches} |
| Routers | {num_routers} |
| Servers | {num_servers} |
| Printers | {num_printers} |
| Base network | {base_network} |
| Transport protocol | {primary_protocol} |
| Error detection | {error_method} |
| Security measures | {', '.join(security_measures) if security_measures else 'None'} |

## 2. Protocol Configuration
- **DHCP:** Server pool {base_network} - leases IP addresses to clients.
- **DNS:** Resolves internal names.
- **Routing:** Static or OSPF between routers.
- **VLANs:** Segmentation for staff, students, servers, management.

## 3. Error Detection
- Default method: **{error_method}**.
- All data frames are checked before acceptance.

## 4. Security Measures
{chr(10).join(f'- {m}' for m in security_measures) if security_measures else '- None selected'}

## 5. Lab Manual - 50 Projects
"""
        for cat, projects in LAB_CATEGORIES.items():
            doc_md += f"\n### {cat}\n"
            for p in projects:
                doc_md += f"- {p}\n"

        doc_md += "\n## 6. IP Addressing Plan\n"
        for row in ip_rows[:15]:
            doc_md += f"- {row['Device']}: {row['IP Address']}\n"
        if len(ip_rows) > 15:
            doc_md += f"... (total {len(ip_rows)} devices)\n"

        st.markdown(doc_md)

        try:
            pdf_bytes = generate_pdf_report(doc_md)
            pdf_filename = f"network_report_{datetime.now():%Y%m%d_%H%M}.pdf"
            st.download_button(
                label="⬇️ Download PDF Report",
                data=pdf_bytes,
                file_name=pdf_filename,
                mime="application/pdf",
            )
        except Exception as e:
            st.error(f"PDF generation failed: {e}")
            pdf_bytes = None
            pdf_filename = "network_report.pdf"

        with st.expander("📧 Send PDF by Email"):
            if pdf_bytes is None:
                st.warning("PDF has not been generated successfully – email disabled.")
            else:
                with st.form("email_form"):
                    smtp_server = st.text_input("SMTP server", "smtp.gmail.com")
                    smtp_port = st.number_input("SMTP port", 1, 65535, 587)
                    sender_email = st.text_input("Sender email")
                    sender_password = st.text_input("Sender password / app password",
                                                    type="password")
                    recipient_email = st.text_input("Recipient email")
                    subject = st.text_input("Subject", "Network Lab Report")
                    body = st.text_area("Email body",
                                        "Please find the attached network lab report.")
                    submitted = st.form_submit_button("Send Email")
                    if submitted:
                        try:
                            send_email_with_pdf(smtp_server, int(smtp_port),
                                                sender_email, sender_password,
                                                recipient_email, subject, body,
                                                pdf_bytes, pdf_filename)
                            st.success("Email sent successfully!")
                        except Exception as e:
                            st.error(f"Email failed: {e}")

        with st.expander("💬 Send via WhatsApp"):
            st.warning("pywhatkit will open WhatsApp Web. "
                       "Press **Enter** in the browser to send.")
            with st.form("whatsapp_form"):
                phone_number = st.text_input("Phone number (with country code)")
                wa_message = st.text_area("Message",
                                          "Here is the network lab report.")
                wa_submit = st.form_submit_button("Send WhatsApp")
                if wa_submit:
                    try:
                        send_whatsapp_message(phone_number, wa_message)
                        st.success("WhatsApp Web opened. Press Enter to send.")
                    except Exception as e:
                        st.error(f"WhatsApp failed: {e}")

# ==============================================================================
# TAB 4 – MY CONFIGURED LABS
# ==============================================================================
with tab_myconfigs:
    current_uid = get_uid()                  # halt if session expired mid-run
    st.subheader("⚙️ My Configured Labs")
    st.caption(f"Saved configs for `{current_uid}`")

    my_configs = list_user_configs(current_uid)

    if not my_configs:
        st.info("You have no saved configs yet. "
                "Use **Save current settings as…** in the sidebar.")
    else:
        for cfg in my_configs:
            c = cfg["config"]
            with st.container(border=True):
                col_a, col_b = st.columns([3, 2])
                with col_a:
                    st.markdown(
                        f"**{cfg['name']}**  \n"
                        f"`saved {cfg['created_at'][:19]}`"
                    )
                    st.write(
                        f"Clients: **{c.get('num_clients','?')}** · "
                        f"Switches: **{c.get('num_switches','?')}** · "
                        f"Routers: **{c.get('num_routers','?')}** · "
                        f"Servers: **{c.get('num_servers','?')}** · "
                        f"Printers: **{c.get('num_printers','?')}**"
                    )
                    st.write(
                        f"Topology: **{c.get('topology_type','?')}** · "
                        f"IP: **{c.get('base_network','?')}** · "
                        f"Protocol: **{c.get('primary_protocol','?')}** · "
                        f"Error: **{c.get('error_method','?')}**"
                    )
                    secs = c.get("security_measures") or []
                    st.write("Security: " + (", ".join(secs) if secs else "_none_"))
                with col_b:
                    cc1, cc2 = st.columns(2)
                    if cc1.button("🔁 Generate Lab",
                                  key=f"gen_{cfg['name']}",
                                  use_container_width=True):
                        st.session_state.pending_config = cfg["config"]
                        st.success(f"Lab generated from '{cfg['name']}'. "
                                   f"See the Topology tab.")
                        st.rerun()
                    if cc2.button("🗑️ Delete",
                                  key=f"del_{cfg['name']}",
                                  use_container_width=True):
                        delete_lab_config(current_uid, cfg["name"])
                        st.success(f"Deleted '{cfg['name']}'.")
                        st.rerun()

        st.markdown("---")
        st.markdown("### Quick snapshot")
        st.dataframe(
            pd.DataFrame([
                {
                    "Name": c["name"],
                    "Saved": c["created_at"][:19],
                    "Clients": c["config"].get("num_clients"),
                    "Switches": c["config"].get("num_switches"),
                    "Routers": c["config"].get("num_routers"),
                    "Servers": c["config"].get("num_servers"),
                    "Printers": c["config"].get("num_printers"),
                    "Topology": c["config"].get("topology_type"),
                }
                for c in my_configs
            ]),
            use_container_width=True,
            hide_index=True,
        )

# ------------------------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------------------------
st.markdown("---")
st.caption(
    "Network Lab Simulator – Streamlit · pyvis · NetworkX · fpdf2 · SQLite. "
    "All simulations are educational and do not interact with real network hardware."
)
