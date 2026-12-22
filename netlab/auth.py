"""Authentication: pre-registration, login, lockout, forced password change, admin-only role management."""
import datetime
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import time

import pandas as pd
import streamlit as st


def _resolve_db_path():
    """Default: netlab_users.db in the same folder as this app file.
    Optional override: NETLAB_DB env var. Falls back to ~/.netlab, then the temp folder, if a location is not writable."""
    import tempfile
    cands = []
    env = os.environ.get("NETLAB_DB", "").strip().strip(";").strip().strip('"')   # tolerate stray ';' or quotes from `set`
    if env: cands.append(os.path.abspath(os.path.expanduser(env)))
    dd = os.environ.get("CPE451_DATA_DIR", "").strip()          # sealed deployments keep accounts outside the sealed content
    if dd: cands.append(os.path.join(os.path.abspath(os.path.expanduser(dd)), "netlab_users.db"))
    try: cands.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "netlab_users.db"))   # app/code directory
    except NameError: cands.append(os.path.join(os.getcwd(), "netlab_users.db"))
    cands += [os.path.join(os.path.expanduser("~"), ".netlab", "netlab_users.db"),
              os.path.join(tempfile.gettempdir(), "netlab_users.db")]
    for p in cands:
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            sqlite3.connect(p).close()          # proves the file can be created/opened
            try: os.chmod(p, 0o600)             # accounts database: owner read/write only (POSIX)
            except OSError: pass
            return p
        except (OSError, sqlite3.Error):
            continue
    raise RuntimeError("No writable location found for the user database. Set the NETLAB_DB environment variable to a writable file path.")


DB_PATH = _resolve_db_path()
REQUIRE_APPROVAL = os.environ.get("NETLAB_REQUIRE_APPROVAL", "0") == "1"   # set to 1 for admin-approved sign-ups
MAX_FAILS, LOCK_SECS = 5, 15 * 60
DEFAULT_ADMIN_USER, DEFAULT_ADMIN_PW = "admin", "Admin@12345"   # seeded on first run; must be changed at first login
ROLES = ["Student", "Lecturer / Instructor", "Researcher", "Network Engineer", "IT Administrator", "Other"]
REG_ROLES = ["Student", "Other"]   # the only roles a person can pick when pre-registering; the administrator assigns any of ROLES later


def _q(sql, args=(), fetch=None):
    c = sqlite3.connect(DB_PATH); c.row_factory = sqlite3.Row
    try:
        cur = c.execute(sql, args)
        res = cur.fetchone() if fetch == "one" else cur.fetchall() if fetch == "all" else None
        c.commit(); return res
    finally:
        c.close()


def _audit(action, detail="", username="-"):
    """Tamper-evident audit event (never raises, never receives secrets)."""
    try:
        from security import audit
        audit.log(action, detail, username)
    except Exception:
        pass


def init_db():
    _q("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, email TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL, institution TEXT, role TEXT, salt TEXT NOT NULL, pw_hash TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0, status TEXT DEFAULT 'active', failed INTEGER DEFAULT 0,
            locked_until REAL DEFAULT 0, created TEXT, last_login TEXT)""")
    if "must_change" not in [r["name"] for r in _q("PRAGMA table_info(users)", fetch="all")]:
        _q("ALTER TABLE users ADD COLUMN must_change INTEGER DEFAULT 0")
    if _q("SELECT COUNT(*) AS c FROM users", fetch="one")["c"] == 0:      # fresh database -> create default administrator
        salt = secrets.token_bytes(16)
        pw = os.environ.get("NETLAB_ADMIN_PASSWORD") or DEFAULT_ADMIN_PW
        _q("INSERT INTO users (username,email,full_name,institution,role,salt,pw_hash,is_admin,status,created,must_change) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
           (DEFAULT_ADMIN_USER, "admin@netlab.local", "Default Administrator", "NetLab", "IT Administrator", salt.hex(),
            _hash(pw, salt), 1, "active", datetime.datetime.now().isoformat(timespec="seconds"), 1))


def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 200_000).hex()


def pw_issues(pw):
    out = []
    if len(pw) < 8: out.append("Password must be at least 8 characters.")
    if not re.search(r"[A-Z]", pw): out.append("Password needs an uppercase letter.")
    if not re.search(r"[a-z]", pw): out.append("Password needs a lowercase letter.")
    if not re.search(r"\d", pw): out.append("Password needs a digit.")
    return out


def register_user(full_name, email, username, institution, role, pw, pw2):
    errs = []
    if len(full_name.strip()) < 3: errs.append("Enter your full name.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email.strip()): errs.append("Enter a valid email address.")
    if not re.fullmatch(r"[A-Za-z0-9_.-]{3,30}", username.strip()): errs.append("Username: 3-30 letters, digits, _ . -")
    if role not in REG_ROLES: errs.append("Role must be Student or Other.")
    errs += pw_issues(pw)
    if pw != pw2: errs.append("Passwords do not match.")
    if errs: return False, errs, None
    first = _q("SELECT COUNT(*) AS c FROM users", fetch="one")["c"] == 0
    status = "active" if (first or not REQUIRE_APPROVAL) else "pending"
    salt = secrets.token_bytes(16)
    try:
        _q("INSERT INTO users (username,email,full_name,institution,role,salt,pw_hash,is_admin,status,created) VALUES (?,?,?,?,?,?,?,?,?,?)",
           (username.strip(), email.strip().lower(), full_name.strip(), institution.strip(), role, salt.hex(),
            _hash(pw, salt), int(first), status, datetime.datetime.now().isoformat(timespec="seconds")))
    except sqlite3.IntegrityError:
        return False, ["That username or email is already registered."], None
    _audit("register", f"role={role}, status={status}", username.strip())
    return True, [], ("admin" if first else status)


def authenticate(ident, pw):
    ident = ident.strip().lower()
    u = _q("SELECT * FROM users WHERE lower(username)=? OR email=?", (ident, ident), "one")
    if not u:
        _hash(pw, b"0" * 16)  # keep timing similar
        _audit("login_failed", "unknown account", "-")
        return None, "Invalid username/email or password."
    if time.time() < u["locked_until"]:
        _audit("login_locked", "", u["username"])
        return None, f"Too many failed attempts. Try again in {int((u['locked_until'] - time.time()) / 60) + 1} minute(s)."
    if not hmac.compare_digest(_hash(pw, bytes.fromhex(u["salt"])), u["pw_hash"]):
        fails = u["failed"] + 1
        lock = time.time() + LOCK_SECS if fails >= MAX_FAILS else 0
        _q("UPDATE users SET failed=?, locked_until=? WHERE id=?", (0 if lock else fails, lock, u["id"]))
        _audit("login_failed", f"bad password ({fails} of {MAX_FAILS})", u["username"])
        return None, "Invalid username/email or password."
    if u["status"] in ("pending", "disabled"): _audit("login_blocked", u["status"], u["username"])
    if u["status"] == "pending": return None, "Your registration is awaiting administrator approval."
    if u["status"] == "disabled": return None, "This account has been disabled. Contact the administrator."
    _q("UPDATE users SET failed=0, locked_until=0, last_login=? WHERE id=?",
       (datetime.datetime.now().isoformat(timespec="seconds"), u["id"]))
    _audit("login", "", u["username"])
    return dict(u), ""


def change_password_form(user, forced=False):
    with st.form("chpw_forced" if forced else "chpw_side", clear_on_submit=True):
        old = st.text_input("Current password", type="password")
        n1 = st.text_input("New password", type="password"); n2 = st.text_input("Confirm new password", type="password")
        go = st.form_submit_button("Update password", type="primary")
    if go:
        row = _q("SELECT * FROM users WHERE id=?", (user["id"],), "one")
        errs = pw_issues(n1)
        if not hmac.compare_digest(_hash(old, bytes.fromhex(row["salt"])), row["pw_hash"]): errs.append("Current password is incorrect.")
        if n1 != n2: errs.append("New passwords do not match.")
        if n1 == old: errs.append("New password must differ from the current one.")
        if errs:
            for e in errs: st.error(e)
            return
        salt = secrets.token_bytes(16)
        _q("UPDATE users SET salt=?, pw_hash=?, must_change=0 WHERE id=?", (salt.hex(), _hash(n1, salt), user["id"]))
        user["must_change"] = 0
        _audit("password_change", "", user.get("username", "-"))
        st.success("Password updated.")
        if forced: st.rerun()


def set_user_role(actor_id, username, new_role):
    """Only a database-verified administrator may change a role."""
    actor = _q("SELECT is_admin, status FROM users WHERE id=?", (actor_id,), "one")
    if not actor or not actor["is_admin"] or actor["status"] != "active":
        return False, "Only the administrator can change roles."
    if new_role not in ROLES: return False, "Unknown role."
    if not _q("SELECT 1 AS x FROM users WHERE username=?", (username,), "one"): return False, "User not found."
    _q("UPDATE users SET role=? WHERE username=?", (new_role, username))
    _audit("role_change", f"{username} -> {new_role}", (_q("SELECT username FROM users WHERE id=?", (actor_id,), "one") or {"username": "?"})["username"])
    return True, f"{username} is now: {new_role}."


def auth_gate():
    """Block the app until the visitor has registered and logged in."""
    u = st.session_state.get("user")
    if u:
        row = _q("SELECT * FROM users WHERE id=?", (u["id"],), "one")
        if not row or row["status"] != "active":
            st.session_state.clear(); st.rerun(); st.stop()      # account deleted/disabled -> back to the login screen
        u.clear(); u.update(dict(row))
        if u.get("must_change"):
            st.title("🔒 Set a new password")
            st.warning("You signed in with a default/temporary password. Choose a new one to continue.")
            change_password_form(u, forced=True)
            st.stop()
        return u
    st.title("🌐 NetLab - Practical Networking Labs")
    st.caption("Pre-register for an account, then log in to access the labs and the 500-project Design Studio.")
    t_login, t_reg = st.tabs(["🔑 Login", "📝 Pre-register"])
    with t_login:
        d = _q("SELECT must_change FROM users WHERE username=? AND last_login IS NULL", (DEFAULT_ADMIN_USER,), "one")
        if d and d["must_change"] and not os.environ.get("NETLAB_ADMIN_PASSWORD"):
            st.info(f"First run - default administrator: username **{DEFAULT_ADMIN_USER}**, password **{DEFAULT_ADMIN_PW}** (you will be asked to change it).")
        with st.form("login_form"):
            ident = st.text_input("Username or email")
            pw = st.text_input("Password", type="password")
            go = st.form_submit_button("Log in", type="primary")
        if go:
            user, msg = authenticate(ident, pw)
            if user:
                st.session_state["user"] = user; st.rerun()
            else:
                st.error(msg)
    with t_reg:
        with st.form("register_form"):
            c1, c2 = st.columns(2)
            full = c1.text_input("Full name"); email = c2.text_input("Email")
            user_ = c1.text_input("Username"); inst = c2.text_input("Institution / Organisation")
            role = c1.selectbox("Role", REG_ROLES, help="Other roles (e.g. Lecturer, Researcher) can only be assigned by the administrator.")
            p1 = c1.text_input("Password", type="password", help="Min 8 chars with upper, lower case and a digit")
            p2 = c2.text_input("Confirm password", type="password")
            agree = st.checkbox("I will use this platform for learning and lawful network experimentation only.")
            sub = st.form_submit_button("Register", type="primary")
        if sub:
            if not agree: st.error("Please accept the usage statement.")
            else:
                ok, errs, status = register_user(full, email, user_, inst, role, p1, p2)
                if not ok:
                    for e in errs: st.error(e)
                elif status == "admin": st.success("Registered. You are the first user, so you are the administrator. Go to the Login tab.")
                elif status == "pending": st.info("Registered. An administrator must approve your account before you can log in.")
                else: st.success("Registration complete. Go to the Login tab to sign in.")
    st.stop()


def page_admin():
    if not (st.session_state.get("user") or {}).get("is_admin"):
        st.error("Administrators only."); return
    st.header("Administration - user accounts")
    rows = _q("SELECT id,username,full_name,email,role,institution,status,is_admin,created,last_login FROM users ORDER BY id", fetch="all")
    st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True)
    st.subheader("Change a user's role")
    with st.form("role_form"):
        c1, c2 = st.columns(2)
        tu = c1.selectbox("User", [r["username"] for r in rows]); nr = c2.selectbox("New role", ROLES)
        if st.form_submit_button("Update role", type="primary"):
            ok, msg = set_user_role(st.session_state["user"]["id"], tu, nr)
            (st.success if ok else st.error)(msg)
    st.caption("New sign-ups can only choose Student or Other; every other role is assigned here.")
    st.subheader("Account actions")
    me = st.session_state["user"]["username"]
    others = [r["username"] for r in rows if r["username"] != me]
    if not others: st.info("No other users yet."); return
    target = st.selectbox("Select user", others)
    c = st.columns(5)
    if c[0].button("Approve / enable"): _audit("admin_action", "enable " + target, st.session_state["user"]["username"]); _q("UPDATE users SET status='active', failed=0, locked_until=0 WHERE username=?", (target,)); st.rerun()
    if c[1].button("Disable"): _audit("admin_action", "disable " + target, st.session_state["user"]["username"]); _q("UPDATE users SET status='disabled' WHERE username=?", (target,)); st.rerun()
    if c[2].button("Toggle admin"): _audit("admin_action", "toggle_admin " + target, st.session_state["user"]["username"]); _q("UPDATE users SET is_admin=1-is_admin WHERE username=?", (target,)); st.rerun()
    if c[3].button("Delete"): _audit("admin_action", "delete " + target, st.session_state["user"]["username"]); _q("DELETE FROM users WHERE username=?", (target,)); st.rerun()
    with st.form("reset_pw"):
        new = st.text_input("Set temporary password for selected user", type="password")
        if st.form_submit_button("Reset password"):
            iss = pw_issues(new)
            if iss: [st.error(i) for i in iss]
            else:
                salt = secrets.token_bytes(16)
                _q("UPDATE users SET salt=?, pw_hash=?, failed=0, locked_until=0 WHERE username=?", (salt.hex(), _hash(new, salt), target))
                st.success("Password reset.")
    st.caption("Tip: set the environment variable NETLAB_REQUIRE_APPROVAL=1 so new sign-ups stay 'pending' until approved here.")
