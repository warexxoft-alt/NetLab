"""CPE 451 + NetLab - unified teaching platform.
Run:  pip install -r requirements.txt   then   streamlit run app.py
First run: sign in as the default administrator (see docs/TUTORIAL.md) and change the password when asked.
"""
import os
import sys

import streamlit as st

st.set_page_config(page_title="CPE 451 + NetLab", page_icon="🌐", layout="wide")   # must be the first Streamlit call
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import assessment as AS                                                                  # noqa: E402
import labs as L                                                                         # noqa: E402
import lecture_notes as N                                                                # noqa: E402
from netlab import pages as NP                                                           # noqa: E402
from netlab.auth import auth_gate, change_password_form, init_db, page_admin             # noqa: E402
from netlab.handson import CATEGORIES                                                    # noqa: E402
from netlab.projects import PROJECTS                                                     # noqa: E402
from security import audit, frontend, guard, integrity, policy                           # noqa: E402
from security import session as sess                                                     # noqa: E402
from ui import platform_pages as PP                                                      # noqa: E402
from ui.common import is_lecturer                                                        # noqa: E402
from ui.design_page import page_design                                                   # noqa: E402
from ui.handson_page import page_handson                                                 # noqa: E402
from ui.notes_page import page_notes                                                     # noqa: E402
from ui.security_page import page_security                                               # noqa: E402
from ui.toolbridge_page import page_real_tools                                           # noqa: E402
from ui.sim_labs import page_sim_labs                                                    # noqa: E402
from ui.tutorial_page import page_tutorial                                               # noqa: E402


def page_home():
    PP.page_course_map()
    with st.expander("What is in this unified platform?", expanded=False):
        c = st.columns(5)
        c[0].metric("Lecture-note chapters", len(N.chapter_files())); c[1].metric("Practical labs", len(L.LABS)); c[2].metric("Hands-on projects", sum(len(v) for v in CATEGORIES.values()))
        c[3].metric("LAN design projects", len(PROJECTS)); c[4].metric("Graded items", len(AS.graded_bank()))
        st.markdown("Start with **Tutorial**, read the chapter in **Lecture Notes**, practise in **Problem Bank**, **Lab Practice** and **Hands-on Projects**, "
                    "design in the **LAN Design Studio**, then check yourself in **Assessment**.")


def page_crosswalk():
    PP.page_crosswalk()
    with st.expander("NetLab protocol and security reference + all 500 design projects"):
        NP.page_reference()


@st.cache_resource(show_spinner=False)
def _integrity_state():
    return integrity.verify() if integrity.mode() != "off" else {"ok": None, "modified": [], "missing": [], "added": [], "checked": 0}


def check_integrity():
    r = _integrity_state()
    if r["ok"] is False:
        if policy.is_admin():
            st.warning(f"Package integrity: {len(r['modified'])} modified, {len(r['missing'])} missing, {len(r['added'])} added file(s) since MANIFEST.json "
                       "(see Security & Audit). If the edits are yours, run `python tools/seal_package.py manifest`.")
        elif integrity.mode() == "enforce":
            audit.log("integrity", "blocked non-admin: package modified")
            st.error("This installation failed its integrity check. Please contact the administrator."); st.stop()


guard.install_guards()                         # server-side: downloads are administrator-only on every page
init_db()
USER = auth_gate()
sess.enforce()                                 # idle-session timeout
check_integrity()

st.sidebar.title("🌐 CPE 451 + NetLab")
st.sidebar.markdown(f"👤 **{USER['full_name']}**  \n{USER['role']}" + ("  ·  admin" if USER["is_admin"] else ""))
if os.environ.get("CPE451_PASSCODE") and AS.edition() == "lecturer" and not (USER["is_admin"] or USER["role"] == "Lecturer / Instructor"):
    st.sidebar.text_input("Lecturer passcode", type="password", key="lec_pass")
st.sidebar.caption(f"Edition: {AS.edition()} | lecturer features: {'on' if is_lecturer() else 'off'}")

PAGES = {
    "🏠 Course Map": page_home,
    "📖 Lecture Notes": page_notes,
    "🎓 Tutorial": page_tutorial,
    "📘 Problem Bank (500)": PP.page_problem_bank,
    "🏛️ Graded Bank (150 official)": PP.page_graded_bank,
    "🧪 Lab Practice (45)": PP.page_labs,
    "🛠️ Lab 0 & Real Tools": page_real_tools,
    "🔧 Device Config Checker": PP.page_config_checker,
    "📡 Simulation Labs (NetLab)": page_sim_labs,
    "🧩 Hands-on Projects (50)": page_handson,
    "🗺️ LAN Design Studio (500)": page_design,
    "📝 Assessment": PP.page_assessment,
    "📂 Datasets": PP.page_datasets,
    "🧮 Calculators": PP.page_calculators,
    "🔀 Chapter Crosswalk & Resources": page_crosswalk,
    "📊 Progress & Export": PP.page_progress,
}
if USER["is_admin"]:
    PAGES["⚙️ Admin: user accounts"] = page_admin
    PAGES["🔐 Security & Audit"] = page_security
choice = st.sidebar.radio("Section", list(PAGES), key="nav")
SECTION_OF = {"🗺️ LAN Design Studio (500)": "lan_design", "🛠️ Lab 0 & Real Tools": "real_tools", "🧩 Hands-on Projects (50)": "handson"}
policy.set_section(SECTION_OF.get(choice, "restricted"))     # the three open sections: full access for every signed-in user
frontend.inject()                                            # browser deterrents + watermark on RESTRICTED sections for non-administrators
with st.sidebar.expander("Change password"):
    change_password_form(USER)
if st.sidebar.button("Log out"):
    audit.log("logout", "", USER["username"])
    st.session_state.clear(); st.rerun()
if not policy.is_admin():
    if policy.section_open():
        st.sidebar.success("🔓 Open section: full access (downloads, exports and tool connections are enabled).")
    else:
        st.sidebar.info("🔒 Read-only section: copying, printing, downloading and exporting are restricted to administrators. Your screen is watermarked. The LAN Design Studio, Lab 0 & Real Tools and Hands-on Projects are open to everyone.")
st.sidebar.caption("All data are synthetic/hypothetical teaching values. Decimal networking units (1 Mbit = 10^6 bit).")
PAGES[choice]()
