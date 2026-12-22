"""Unified app: every section renders headlessly for a student, a lecturer and an administrator, and the access model holds on EVERY page:
non-administrators reach a real download widget only inside the three open sections (LAN Design Studio, Lab 0 & Real Tools, Hands-on Projects)."""
import os, sys, runpy, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
tmp = tempfile.mkdtemp(); os.environ["NETLAB_DB"] = os.path.join(tmp, "users.db"); os.environ["CPE451_TOOL_DIR"] = os.path.join(tmp, "toolwork")
import fake_st
st = fake_st.install()
import netlab.auth as A
A.init_db()
OPEN = {"🗺️ LAN Design Studio (500)", "🛠️ Lab 0 & Real Tools", "🧩 Hands-on Projects (50)"}
fails, rendered, per_page = [], 0, {}
CUR = {"label": None, "i": 0}
orig_radio = fake_st.Fake.radio
def radio(self, label, options=(), index=0, *a, **k):
    o = list(options)
    if label == "Section":
        CUR["label"] = o[CUR["i"]] if CUR["i"] < len(o) else None
        return o[CUR["i"]] if CUR["i"] < len(o) else o[0]
    return o[index] if o else None
fake_st.Fake.radio = radio
st.radio = lambda *a, **k: radio(None, *a, **k); st.sidebar.radio = lambda *a, **k: radio(None, *a, **k)

def run_as(user, role):
    global rendered
    for i in range(0, 20):
        st.session_state.clear(); st.session_state["user"] = user; st._fake_root.calls.clear(); CUR["i"], CUR["label"] = i, None
        try:
            runpy.run_path(os.path.join(ROOT, "app.py"), run_name="__main__")
            rendered += 1
        except SystemExit:
            pass
        except Exception as e:
            fails.append(f"{role} page#{i}: {type(e).__name__}: {str(e)[:100]}")
        if CUR["label"] and i < 18:
            n = sum(1 for c in st._fake_root.calls if c[0] == "download")
            per_page.setdefault(role, {}).setdefault(CUR["label"], 0); per_page[role][CUR["label"]] += n

admin_u, msg = A.authenticate("admin", A.DEFAULT_ADMIN_PW); assert admin_u, msg
assert A.register_user("Test Student", "s@x.com", "stud1", "RSU", "Student", "Strong123", "Strong123")[0]
assert A.register_user("Test Lecturer", "l@x.com", "lect1", "RSU", "Other", "Strong123", "Strong123")[0]
assert A.set_user_role(admin_u["id"], "lect1", "Lecturer / Instructor")[0]
A._q("UPDATE users SET must_change=0 WHERE username='admin'")
student, lecturer = A.authenticate("stud1", "Strong123")[0], A.authenticate("lect1", "Strong123")[0]
admin = dict(admin_u); admin["must_change"] = 0
for u, role in ((student, "student"), (lecturer, "lecturer"), (admin, "admin")):
    run_as(u, role)
pages = len(next(iter(per_page.values())))
print("pages per role:", pages, "| renders:", rendered)
for role in ("student", "lecturer"):
    closed = {k: v for k, v in per_page[role].items() if k not in OPEN and v}
    if closed: fails.append(f"{role} reached a real download widget on restricted page(s): {closed}")
    if not sum(per_page[role].get(k, 0) for k in OPEN): fails.append(f"{role} reached NO download in the open sections (should have full access there)")
    for k in OPEN:
        if k not in per_page[role]: fails.append(f"{role}: open section missing from navigation: {k}")
if not sum(per_page["admin"].values()): fails.append("administrator reached no download widget")
if "⚙️ Admin: user accounts" in per_page["student"] or "🔐 Security & Audit" in per_page["lecturer"]: fails.append("admin pages visible to non-administrators")
if not {"⚙️ Admin: user accounts", "🔐 Security & Audit"} <= set(per_page["admin"]): fails.append("admin pages missing for the administrator")
print("downloads reached by student (per open page):", {k: v for k, v in per_page["student"].items() if k in OPEN}, "| restricted pages:", sum(v for k, v in per_page["student"].items() if k not in OPEN))
fake_st.Fake.radio = orig_radio
if fails:
    print("FAILED:", *fails, sep="\n  "); sys.exit(1)
print("PASS: unified app renders every section for student, lecturer and administrator; downloads only in the three open sections for non-administrators")
