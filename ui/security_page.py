"""Administrator-only Security & Audit page."""
import os

import pandas as pd
import streamlit as st

from security import audit, integrity, policy
from toolbridge import safe as tool_safe
from security import session as sess


def page_security():
    st.header("Security & Audit")
    if not policy.require_admin("security_admin"):
        return
    t1, t2, t3, t4, t5 = st.tabs(["Status", "Permissions", "Audit log", "Package integrity", "Sealed package"])
    with t1:
        rows = [("Role policy (admin-only downloads, code execution, admin pages)", "enforced on the server", "on"),
                ("Download guard (all pages, sidebar, columns)", "enforced on the server", "on"),
                ("Code execution (Run my code)", "enforced on the server", "administrators only"),
                ("Audit log (hash-chained)", "tamper-evident", "on"),
                ("Idle-session timeout", "enforced on the server", f"{sess.timeout_minutes()} min" if sess.timeout_minutes() else "off"),
                ("Browser deterrents (no copy / print / right-click, blur, watermark)", "deterrent only - bypassable", "on for non-administrators"),
                ("Integrity manifest", "detects modification", integrity.mode()),
                ("Sealed (encrypted) package", "protects the files at rest", "running sealed" if os.environ.get("CPE451_SEALED") == "1" else "not sealed (plain folder)"),
                ("Open sections (full access for every signed-in user)", "policy", ", ".join(policy.OPEN_SECTIONS.values())),
                ("Tool actions (capture, GNS3, Docker, launch Packet Tracer)", "run on the machine hosting the app", f"mode: {tool_safe.mode()} - " + ("every user in Lab 0" if tool_safe.mode() == "local" else "administrators only")),
                ("Accounts database", "PBKDF2-SHA256 hashes, owner-only file mode (POSIX)", "on")]
        st.dataframe(pd.DataFrame(rows, columns=["Protection", "Kind", "State"]), hide_index=True, use_container_width=True)
        st.caption("Screenshots, phone photographs and screen recorders cannot be prevented by a web application; the watermark makes them traceable. See docs/SECURITY.md.")
    with t2:
        st.markdown("**Administrators only**")
        for k, v in policy.ADMIN_ONLY.items():
            st.markdown(f"- `{k}` - {v}")
        st.markdown("**Open to every signed-in user (full access in these sections only)**")
        for v in policy.OPEN_SECTIONS.values():
            st.markdown(f"- {v}: downloads and exports enabled, no copy/print deterrents" + (" , tool connections (capture, GNS3, Docker, Packet Tracer launch) enabled in local mode" if "Lab 0" in v else ""))
        st.markdown("**Everyone else, everywhere else (read-only use)**")
        for v in policy.READ_ONLY:
            st.markdown(f"- {v}")
    with t3:
        if st.button("Verify the audit chain", key="aud_verify"):
            ok, n, bad = audit.verify()
            (st.success if ok else st.error)(f"Chain intact: {n} events." if ok else f"CHAIN BROKEN at event id {bad} ({n} events checked).")
        st.dataframe(pd.DataFrame(audit.recent(300)), hide_index=True, use_container_width=True)
        st.caption("Events: login, login_failed, login_locked, register, password_change, role_change, admin_action, download, download_denied, code_run, code_run_denied, idle_logout, logout, integrity.")
    with t4:
        if st.button("Verify the package now", key="int_verify"):
            r = integrity.verify()
            if r["ok"] is None:
                st.info("No MANIFEST.json - create one with: python tools/seal_package.py manifest")
            else:
                (st.success if r["ok"] else st.error)(f"{r['checked']} files checked; modified {len(r['modified'])}, missing {len(r['missing'])}, added {len(r['added'])}.")
                for k in ("modified", "missing", "added"):
                    if r[k]:
                        st.write(k, r[k][:50])
    with t5:
        st.markdown("""Seal the package so a copied, cloned or imaged folder is unreadable without the passphrase:
```
python tools/seal_package.py seal ../cpe451_sealed             # add --bind-machine to tie it to this computer
cd ../cpe451_sealed && pip install -r requirements.txt && python launcher.py
```
The passphrase (12+ characters) is read from `CPE451_VAULT_PASSPHRASE` or a prompt, never from a command-line argument. Accounts and progress live in `./data/`.""")
