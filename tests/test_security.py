"""Data protection: role policy, guarded downloads and code execution, audit chain, browser deterrents, idle timeout,
integrity manifest, sealed package (encryption, wrong passphrase, tampering, machine binding, launcher round trip)."""
import os, sys, shutil, subprocess, tempfile, time, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
tmp = tempfile.mkdtemp(); os.environ["NETLAB_DB"] = os.path.join(tmp, "users.db")
import fake_st; st = fake_st.install(); root_fake = st._fake_root
import netlab.auth as A
from security import audit, guard, policy, frontend, integrity, session as sess
import vault_core as V
fails = []
def ok(label, cond):
    if not cond: fails.append(label)
A.init_db()
admin = A.authenticate("admin", A.DEFAULT_ADMIN_PW)[0]; assert admin
assert A.register_user("Stu Dent", "s@x.com", "stud1", "RSU", "Student", "Strong123", "Strong123")[0]
assert A.register_user("Lec Turer", "l@x.com", "lect1", "RSU", "Other", "Strong123", "Strong123")[0]
A.set_user_role(admin["id"], "lect1", "Lecturer / Instructor")
stud, lect = A.authenticate("stud1", "Strong123")[0], A.authenticate("lect1", "Strong123")[0]
def as_user(u): st.session_state.clear(); st.session_state["user"] = u

# ---------------------------------------------------------------- policy
as_user(admin); ok("admin is admin", policy.is_admin() and policy.can("download") and policy.can("run_code"))
for nm, u in (("student", stud), ("lecturer", lect)):
    as_user(u); ok(f"{nm} not admin, no download/run_code/user_admin", not policy.is_admin() and not policy.can("download") and not policy.can("run_code") and not policy.can("user_admin"))
    ok(f"{nm} may use read-only features", policy.can("view_notes"))
as_user({"username": "x", "is_admin": 1, "status": "disabled"}); ok("disabled admin has no rights", not policy.is_admin())
as_user({}); ok("anonymous has no rights", not policy.is_admin())

# ---------------------------------------------------------------- guarded downloads (all call styles)
guard.install_guards(); guard.install_guards()            # idempotent
F = fake_st.Fake
def n_downloads(): return sum(1 for c in root_fake.calls if c[0] == "download")
for nm, u, expect in (("admin", admin, 3), ("student", stud, 0), ("lecturer", lect, 0)):
    as_user(u); root_fake.calls.clear()
    st.download_button("Top-level", "data"); st.sidebar.download_button("Sidebar", "data"); st.columns(2)[0].download_button("Column", "data")
    ok(f"{nm}: {expect} downloads reached the real widget (got {n_downloads()})", n_downloads() == expect)
    if expect == 0: ok(f"{nm}: locked notice shown", sum(1 for c in root_fake.calls if c[0] == "caption" and "restricted to administrators" in c[1]) == 3)
ok("guard not stacked", F.download_button.__wrapped__.__name__ == "download_button" and not hasattr(F.download_button.__wrapped__, "_cpe451"))
as_user(stud); ok("code execution refused for student", not guard.allow_code_execution())
as_user(admin); ok("code execution allowed for admin", guard.allow_code_execution())

# Run-my-code button on the Lab Practice page
import ui.platform_pages as PP
calls = []; PP.run_isolated = lambda code, timeout=20: (calls.append(1) or (True, "ran"))
for nm, u, expect in (("student", stud, 0), ("admin", admin, 1)):
    as_user(u); calls.clear(); st.press = True; st.sidebar.press = True; root_fake.press = True
    try: PP.page_labs()
    except SystemExit: pass
    root_fake.press = False
    ok(f"Run my code reached the sandbox runner for {nm}: {len(calls)} call(s) (expected {expect}+)", (len(calls) == 0) if expect == 0 else (len(calls) >= 1))

# ---------------------------------------------------------------- audit chain
as_user(stud); audit.log("probe", "one"); audit.log("probe", "two"); audit.log("probe", "three")
good, n, bad = audit.verify(); ok("audit chain verifies", good and n >= 8)
acts = {r["action"] for r in audit.recent(500)}
ok("audit captured login, register, role_change, download_denied, code_run_denied", {"login", "register", "role_change", "download_denied", "code_run_denied", "download", "code_run"} <= acts)
import sqlite3
c = sqlite3.connect(A.DB_PATH); rid = c.execute("SELECT id FROM audit WHERE action='probe' ORDER BY id LIMIT 1 OFFSET 1").fetchone()[0]
c.execute("UPDATE audit SET detail='forged' WHERE id=?", (rid,)); c.commit()
good2, _, bad2 = audit.verify(); ok("edited audit row is detected at the right id", (not good2) and bad2 == rid)
c.execute("UPDATE audit SET detail='two' WHERE id=?", (rid,)); c.commit()
c.execute("DELETE FROM audit WHERE id=?", (rid,)); c.commit(); ok("deleted audit row is detected", not audit.verify()[0]); c.close()
ok("no secrets in the audit log", all("Strong123" not in json.dumps(r) and A.DEFAULT_ADMIN_PW not in json.dumps(r) for r in audit.recent(500)))

# ---------------------------------------------------------------- browser deterrents
as_user(admin); root_fake.html.clear(); ok("no deterrents for admin (script emitted in inactive mode)", frontend.inject() is False and len(root_fake.html) == 1 and '"active": false' in root_fake.html[0])
as_user(stud); root_fake.html.clear(); ok("deterrents for student on restricted sections", frontend.inject() is True and len(root_fake.html) == 1 and '"active": true' in root_fake.html[0])
js = frontend.build_js('evil"</script><b>'); ok("script cannot be closed from the label", "</script>" not in js)
open(os.path.join(tmp, "g.js"), "w").write(js)
if shutil.which("node"): ok("injected JavaScript parses (node --check)", subprocess.run(["node", "--check", os.path.join(tmp, "g.js")], capture_output=True).returncode == 0)
for needle in ("contextmenu", "'copy', 'cut'", "beforeprint", "printscreen", "cpe451-wm", "visibilitychange", "f12"):
    ok(f"JS handles {needle}", needle in js)
ok("CSS: no selection, print blanked, copy buttons hidden", "user-select:none" in frontend.CSS and "@media print" in frontend.CSS and "stCodeCopyButton" in frontend.CSS)

# ---------------------------------------------------------------- idle timeout
os.environ["CPE451_IDLE_MINUTES"] = "5"; as_user(stud); st.session_state["_last_seen"] = time.time() - 600
try: sess.enforce(); ok("idle session cleared", False)
except SystemExit: ok("idle session cleared", not st.session_state.get("user"))
as_user(stud); st.session_state["_last_seen"] = time.time() - 60; sess.enforce(); ok("active session kept", bool(st.session_state.get("user")))
os.environ["CPE451_IDLE_MINUTES"] = "0"; as_user(stud); st.session_state["_last_seen"] = 0; sess.enforce(); ok("timeout 0 disables", bool(st.session_state.get("user")))

# ---------------------------------------------------------------- integrity manifest
pkg = os.path.join(tmp, "pkg"); os.makedirs(os.path.join(pkg, "sub")); open(os.path.join(pkg, "a.py"), "w").write("print(1)"); open(os.path.join(pkg, "sub", "b.md"), "w").write("notes")
ok("manifest written", integrity.write(pkg) == 2); ok("pristine package verifies", integrity.verify(pkg)["ok"] is True)
open(os.path.join(pkg, "a.py"), "w").write("print(2)"); open(os.path.join(pkg, "new.txt"), "w").write("x"); os.remove(os.path.join(pkg, "sub", "b.md"))
r = integrity.verify(pkg); ok("modified/added/missing detected", r["ok"] is False and r["modified"] == ["a.py"] and r["added"] == ["new.txt"] and r["missing"] == ["sub/b.md"])
ok("modes", integrity.mode() == "warn")

# ---------------------------------------------------------------- sealed package
src = os.path.join(tmp, "src"); os.makedirs(os.path.join(src, "lecture_notes")); open(os.path.join(src, "lecture_notes", "ch01.md"), "w").write("CONFIDENTIAL lecture note: syndrome table")
open(os.path.join(src, "x.db"), "w").write("accounts"); sealed = os.path.join(tmp, "p.sealed")
ok("seal skips databases", V.seal(src, sealed, "correct horse battery") == 1)
blob = open(sealed, "rb").read(); ok("no plaintext in the sealed file", b"CONFIDENTIAL" not in blob and b"syndrome" not in blob and b"lecture_notes" not in blob)
d1 = os.path.join(tmp, "out1"); ok("unseal with the right passphrase", V.unseal(sealed, "correct horse battery", d1) == 1 and "syndrome" in open(os.path.join(d1, "lecture_notes", "ch01.md")).read())
for label, fn in (("wrong passphrase", lambda: V.unseal(sealed, "wrong", os.path.join(tmp, "o2"))), ("empty passphrase", lambda: V.unseal(sealed, "", os.path.join(tmp, "o3")))):
    try: fn(); ok(label + " refused", False)
    except V.VaultError: ok(label + " refused", True)
bad = bytearray(blob); bad[-5] ^= 1; open(sealed + ".bad", "wb").write(bytes(bad))
try: V.unseal(sealed + ".bad", "correct horse battery", os.path.join(tmp, "o4")); ok("tampered file refused", False)
except V.VaultError: ok("tampered file refused", True)
open(sealed + ".junk", "wb").write(b"not a package")
try: V.unseal(sealed + ".junk", "x", os.path.join(tmp, "o5")); ok("non-package refused", False)
except V.VaultError: ok("non-package refused", True)
bound = os.path.join(tmp, "b.sealed"); V.seal(src, bound, "correct horse battery", bind_machine=True); ok("machine-bound flag", V.is_machine_bound(bound) and not V.is_machine_bound(sealed))
ok("bound package opens on this machine", V.unseal(bound, "correct horse battery", os.path.join(tmp, "o6")) == 1)
real = V.machine_fingerprint; V.machine_fingerprint = lambda: "another-computer"
try: V.unseal(bound, "correct horse battery", os.path.join(tmp, "o7")); ok("cloned/imaged copy on another machine refused", False)
except V.VaultError: ok("cloned/imaged copy on another machine refused", True)
V.machine_fingerprint = real
r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import vault_core as V; print(V.machine_fingerprint())" % ROOT], capture_output=True, text=True)
r2 = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, %r); import vault_core as V; print(V.machine_fingerprint())" % ROOT], capture_output=True, text=True)
ok("machine fingerprint is identical across processes (regression: random MAC)", r.returncode == 0 and r.stdout == r2.stdout == V.machine_fingerprint() + "\n")
sid = V._stable_machine_id; V._stable_machine_id = lambda: ""
try: V.seal(src, os.path.join(tmp, "nb.sealed"), "correct horse battery", bind_machine=True); ok("binding refused when no stable machine id", False)
except V.VaultError: ok("binding refused when no stable machine id", True)
V._stable_machine_id = sid
ok("unbound package opens anywhere", V.unseal(sealed, "correct horse battery", os.path.join(tmp, "o8")) == 1)

# ---------------------------------------------------------------- launcher round trip with the REAL package
full = os.path.join(tmp, "full.sealed"); n = V.seal(ROOT, full, "a long test passphrase"); out = os.path.join(tmp, "runtime")
env = dict(os.environ, CPE451_VAULT_PASSPHRASE="a long test passphrase")
r = subprocess.run([sys.executable, os.path.join(ROOT, "launcher.py"), full, "--extract-to", out, "--no-run"], capture_output=True, text=True, env=env)
ok("launcher decrypts the real package", r.returncode == 0 and os.path.exists(os.path.join(out, "app.py")) and "unsealed" in r.stdout)
fullb = os.path.join(tmp, "fullb.sealed"); V.seal(ROOT, fullb, "a long test passphrase", bind_machine=True)
r = subprocess.run([sys.executable, os.path.join(ROOT, "launcher.py"), fullb, "--extract-to", os.path.join(tmp, "rb"), "--no-run"], capture_output=True, text=True, env=env)
ok("launcher opens a machine-bound package (separate process)", r.returncode == 0 and "machine-bound" in r.stdout and os.path.exists(os.path.join(tmp, "rb", "app.py")))
r = subprocess.run([sys.executable, os.path.join(ROOT, "launcher.py"), full, "--extract-to", os.path.join(tmp, "r2"), "--no-run"], capture_output=True, text=True, env=dict(env, CPE451_VAULT_PASSPHRASE="wrong wrong wrong"))
ok("launcher refuses a wrong passphrase", r.returncode != 0 and not os.path.exists(os.path.join(tmp, "r2", "app.py")))
for t in ("tests/test_lecture_notes.py", "tests/test_netlab.py"):
    r = subprocess.run([sys.executable, t], cwd=out, capture_output=True, text=True, env=dict(os.environ, NETLAB_DB=os.path.join(tmp, "rt.db")))
    ok(f"unsealed copy passes {t} ({r.stdout.strip().splitlines()[-1:] or r.stderr[-120:]})", r.returncode == 0)
if os.name == "posix": ok("accounts DB is owner-only", oct(os.stat(A.DB_PATH).st_mode & 0o777) == "0o600")
print(f"security: {n} files sealed in the full-package test")
if fails: print("FAILED:", *fails, sep="\n  "); sys.exit(1)
print("PASS: role policy, guarded downloads/code, audit chain, deterrents, timeout, integrity manifest, sealed package")
