"""Lab 0 & Real Tools - OPEN to every signed-in user: live connections to Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker and Packet Tracer,
system readiness (CPU virtualization, RAM, free disk), plus the existing Lab 0 guides, Wireshark casebook and graders."""
import json
import os
import shutil

import pandas as pd
import streamlit as st

from security import audit, policy
from toolbridge import consoles, docker_ctl, gns3, inventory, packet_tracer, safe, system, wireshark
from toolbridge.safe import ToolError
from ui import platform_pages as PP

ICON = {"ok": "✅", "warn": "⚠️", "missing": "❌", "info": "ℹ️"}


def _user() -> str:
    return policy.current_user().get("username", "user")


def _act(label: str) -> bool:
    """Tool actions run commands on the machine hosting this app; allowed for everyone in local mode, administrators only in server mode."""
    if policy.can("tool_actions"):
        return True
    st.warning(f"{label}: this installation runs in *server* mode - tool actions are restricted to administrators "
               "(they would run on the shared server). Run your own copy of the app on your PC to use them, or ask the administrator.")
    return False


def _run(label: str, detail: str, fn):
    audit.log("tool_action", f"{label}: {detail}"[:200])
    try:
        return fn()
    except ToolError as e:
        st.error(str(e))
    except Exception as e:                                                  # noqa: BLE001
        st.error(f"{label} failed: {type(e).__name__}: {str(e)[:200]}")
    return None


def _scan():
    if "tb_scan" not in st.session_state or st.session_state.pop("tb_rescan", False):
        with st.spinner("Scanning this computer (PowerShell / system tools can take a few seconds)..."):
            st.session_state["tb_scan"] = {"inventory": inventory.inventory(), "cpu": system.cpu(), "virt": system.virtualization(), "ram": system.ram(), "disks": system.disks()}
    return st.session_state["tb_scan"]


def tab_readiness():
    s = _scan()
    if st.button("Re-scan", key="tb_rescan_btn"):
        st.session_state["tb_rescan"] = True; st.rerun()
    c, v, m, d, rows = s["cpu"], s["virt"], s["ram"], s["disks"], s["inventory"]
    a = st.columns(4)
    a[0].metric("CPU", f"{c.get('logical')} logical"); a[1].metric("Virtualization", {"ok": "enabled", "warn": "off / n.a.", "info": "unknown"}[v["status"]])
    a[2].metric("RAM (total / available)", f"{m['total_gb']} / {m['available_gb']} GB" if m["total_gb"] else "unreadable"); a[3].metric("Best free disk", f"{max((x['free_gb'] for x in d), default=0)} GB")
    st.caption(f"{c.get('model')} - {c.get('arch')} - {c.get('os')}.  Virtualization: {v['detail']} ({v['method'] or 'no method available'}).")
    st.dataframe(pd.DataFrame([{"Check": n, "State": ICON[k] + " " + k, "Detail": t} for n, k, t in system.readiness(c, v, m, d, inventory.MIN["ram_gb"], inventory.MIN["free_disk_gb"])]), hide_index=True, use_container_width=True)
    st.dataframe(pd.DataFrame(d), hide_index=True, use_container_width=True)
    sm = inventory.summary(rows)
    (st.success if sm["ready_for_gns3_labs"] else st.warning)("Ready for the GNS3 + Docker labs." if sm["ready_for_gns3_labs"] else f"Not fully ready: {sm['warn']} warning(s), {sm['missing']} missing. See the Inventory tab for the fix of each item.")
    report = {"summary": sm, "cpu": c, "virtualization": v, "ram": m, "disks": d, "inventory": rows}
    st.download_button("Download readiness report (JSON)", json.dumps(report, indent=1), "cpe451_readiness.json", key="tb_rep")


def tab_inventory():
    rows = _scan()["inventory"]
    st.dataframe(pd.DataFrame([{"Item": r["name"], "State": ICON[r["status"]] + " " + r["status"], "Version": r["version"], "Detail": r["detail"], "Path": r["path"], "Fix": r["fix"]} for r in rows]), hide_index=True, use_container_width=True)
    st.caption("Detection runs on the machine hosting this app. Version flags are each tool's documented options; Packet Tracer's version cannot be read from outside the program.")


def tab_wireshark():
    st.markdown("List interfaces, capture a short bounded sample (1-30 s, up to 1000 packets) into **your own sandbox**, then summarise it.")
    if st.button("List capture interfaces", key="ws_list"):
        r = _run("wireshark", "list interfaces", lambda: wireshark.interfaces())
        if r is not None: st.session_state["tb_ifs"] = r
    ifs = st.session_state.get("tb_ifs", [])
    if ifs:
        st.dataframe(pd.DataFrame(ifs), hide_index=True, use_container_width=True)
        c = st.columns(4)
        idx = c[0].selectbox("Interface", [i["index"] for i in ifs], format_func=lambda i: next(f"{x['index']}. {x['name']} {x['description']}" for x in ifs if x["index"] == i), key="ws_if")
        secs, pk = c[1].slider("Seconds", 1, wireshark.MAX_SECONDS, 10, key="ws_s"), c[2].slider("Max packets", 10, wireshark.MAX_PACKETS, 200, key="ws_p")
        flt = c[3].text_input("Capture filter (optional)", "", key="ws_f", placeholder="e.g. tcp port 80")
        if st.button("Capture", key="ws_cap") and _act("Capture"):
            r = _run("wireshark", f"capture if={idx} {secs}s", lambda: wireshark.capture(idx, secs, pk, _user(), flt, policy.is_admin()))
            if r: st.session_state["tb_cap"] = r
    cap = st.session_state.get("tb_cap")
    if cap:
        (st.success if cap["ok"] else st.error)(f"{cap['bytes']:,} bytes captured on {cap['interface']}" if cap["ok"] else f"Nothing captured: {cap['message']}")
        if cap["ok"]:
            if st.button("Summarise (tshark)", key="ws_sum") and _act("Summarise"):
                rows = _run("wireshark", "summarise", lambda: wireshark.summarize(cap["path"], _user()))
                if rows is not None: st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
            st.download_button("Download this capture (open it in Wireshark)", open(cap["path"], "rb").read(), os.path.basename(cap["path"]), key="ws_dl")


def tab_gns3():
    c = st.columns([3, 1, 2, 2])
    url = c[0].text_input("GNS3 server URL", "http://127.0.0.1:3080", key="g_url"); api = c[1].selectbox("API", ["v2", "v3"], key="g_api")
    user = c[2].text_input("User (v3 only)", "", key="g_user"); pw = c[3].text_input("Password", "", type="password", key="g_pw")
    if st.button("Connect", key="g_conn") and _act("Connect"):
        cl = _run("gns3", f"connect {url}", lambda: gns3.connect(url, api, user, pw, allow_remote=policy.is_admin()))
        if cl is not None:
            v = _run("gns3", "version", lambda: gns3.version(cl))
            if v is not None: st.session_state["g_client"] = cl; st.session_state["g_ver"] = v
    cl = st.session_state.get("g_client")
    if not cl:
        st.info("Start GNS3 (the GNS3 GUI starts its server; the default is http://127.0.0.1:3080) and press Connect. Only the local machine is reachable unless the administrator allow-lists hosts.")
        return
    st.success(f"Connected - GNS3 {st.session_state['g_ver'].get('version')}")
    projs = _run("gns3", "projects", lambda: gns3.projects(cl)) or []
    st.dataframe(pd.DataFrame(projs), hide_index=True, use_container_width=True)
    n = st.columns([3, 1])
    nm = n[0].text_input("New project name", "CPE451-lab", key="g_new")
    if n[1].button("Create", key="g_create") and _act("Create project"):
        _run("gns3", f"create {nm}", lambda: gns3.create_project(cl, nm)); st.rerun()
    if projs:
        pid = st.selectbox("Project", [p["project_id"] for p in projs], format_func=lambda i: next(p["name"] for p in projs if p["project_id"] == i), key="g_pid")
        b = st.columns(5)
        for col, act in zip(b, ("open", "close", "start", "stop")):
            if col.button(act.capitalize(), key=f"g_{act}") and _act(act.capitalize()):
                _run("gns3", f"{act} {pid}", lambda a=act: gns3.project_action(cl, pid, a)); st.rerun()
        if b[4].button("Build lab L44 (WAN failover)", key="g_l44") and _act("Build L44"):
            import gns3_build
            r = _run("gns3", "build_wan L44", lambda: gns3_build.build_wan(cl, project=f"CPE451-WAN-{_user()}"))
            if r is not None: st.success("Topology created: " + ", ".join(r)); st.rerun()
        nodes = _run("gns3", f"nodes {pid}", lambda: gns3.nodes(cl, pid)) or []
        st.dataframe(pd.DataFrame(nodes), hide_index=True, use_container_width=True)
        if nodes:
            d = st.columns([3, 4, 1])
            nid = d[0].selectbox("Node console", [x["node_id"] for x in nodes], format_func=lambda i: next(f"{x['name']} ({x['type']})" for x in nodes if x["node_id"] == i), key="g_nid")
            cmd = d[1].text_input("Command (blank = just read the banner)", "", key="g_cmd")
            if d[2].button("Send", key="g_send") and _act("Console"):
                out = _run("gns3", f"console {nid[:8]} cmd={cmd[:30]}", lambda: gns3.node_console(cl, pid, nid, cmd or None, allow_remote=policy.is_admin()))
                if out is not None: st.code(out or "(no output)")


def tab_emulators():
    c = st.columns(3)
    for col, key, label in ((c[0], "dynamips", "Dynamips (IOS emulator)"), (c[1], "ubridge", "ubridge")):
        with col:
            st.markdown(f"**{label}**")
            exe = inventory.find(key, __import__("platform").system())
            st.caption(exe or "not found")
            if exe and st.button(f"Self-test {key}", key=f"st_{key}") and _act(label):
                r = _run(key, "hypervisor self-test", lambda e=exe: consoles.hypervisor_selftest(e))
                if r: (st.success if r["ok"] else st.error)(("Answered: " if r["ok"] else "No answer: ") + r["detail"])
    with c[2]:
        st.markdown("**VPCS**")
        vpcs_exe = inventory.find("vpcs", __import__("platform").system()); st.caption(vpcs_exe or "not found")
    st.caption("Self-test starts the tool's own hypervisor on a free loopback port, sends `hypervisor version`, then stops it.")
    with st.expander("Query a running Dynamips / ubridge hypervisor (started by GNS3)"):
        q = st.columns([2, 1, 3])
        host, port = q[0].text_input("Host", "127.0.0.1", key="h_host"), q[1].number_input("Port", 1, 65535, 7200, key="h_port")
        cmd = q[2].selectbox("Command", ["hypervisor version", "hypervisor module_list", "hypervisor cpuinfo", "hypervisor uuid"], key="h_cmd")
        if st.button("Send", key="h_send") and _act("Hypervisor query"):
            r = _run("hypervisor", f"{host}:{port} {cmd}", lambda: consoles.hypervisor_exchange(host, int(port), cmd, allow_remote=policy.is_admin()))
            if r is not None: st.code("\n".join(r) or "(no text)")
    with st.expander("VPCS quick session (a private simulator process, no real network)", expanded=True):
        txt = st.text_area("Commands (one per line)", "ip 10.0.0.2/24 10.0.0.1\nshow ip\nping 127.0.0.1 -c 1", height=110, key="v_txt")
        st.caption("Allowed: " + ", ".join(sorted(v for v in consoles.VPCS_VERBS if v not in ("save", "rlogin"))))
        if vpcs_exe and st.button("Run in VPCS", key="v_run") and _act("VPCS"):
            r = _run("vpcs", "session", lambda: consoles.vpcs_session(vpcs_exe, txt))
            if r: st.code(r["output"] or "(no output)"); st.caption("timed out" if r["timed_out"] else "finished")


def tab_docker():
    c = st.columns(4)
    if c[0].button("Daemon info", key="d_info") and _act("Docker"):
        r = _run("docker", "info", docker_ctl.info)
        if r: st.json(r)
    if c[1].button("Containers", key="d_ps") and _act("Docker"):
        r = _run("docker", "ps", lambda: docker_ctl.ps(True))
        if r is not None: st.dataframe(pd.DataFrame(r), hide_index=True, use_container_width=True) if r else st.info("No containers.")
    if c[2].button("Images", key="d_img") and _act("Docker"):
        r = _run("docker", "images", docker_ctl.images)
        if r is not None: st.dataframe(pd.DataFrame(r), hide_index=True, use_container_width=True) if r else st.info("No images.")
    if c[3].button("Run hello-world", key="d_hello") and _act("Docker"):
        r = _run("docker", "hello-world", docker_ctl.hello)
        if r: (st.success if r["ok"] else st.error)("Docker works end to end." if r["ok"] else "Failed"); st.code(r["output"])
    st.caption("Only fixed read-only commands plus the official hello-world test are offered; nothing you type reaches the docker command line.")


def tab_packet_tracer():
    s = packet_tracer.status()
    st.write(f"**Installed:** {'yes' if s['installed'] else 'no'}   **Running:** {s['running']}   **Path:** `{s['path'] or '-'}`")
    st.info("Packet Tracer has no public API for other programs. This page can find it, start it and open a file from your sandbox; it cannot control the Packet Tracer window. "
            "Export your work as .pkt and use the **Packet Tracer grader** (next tab) to check it.")
    up = st.file_uploader("Put a .pkt / .pka / .pkz file in your sandbox (max 20 MB)", type=["pkt", "pka", "pkz"], key="pt_up")
    if up is not None:
        name = safe.safe_name(up.name, "file.pkt")
        with open(os.path.join(safe.sandbox(_user()), name), "wb") as fh:
            fh.write(up.getvalue())
        st.session_state["pt_file"] = name; st.success(f"Saved {name}")
    files = sorted(f for f in os.listdir(safe.sandbox(_user())) if f.lower().endswith(packet_tracer.EXT))
    pick = st.selectbox("File to open", ["(just start Packet Tracer)"] + files, key="pt_pick")
    if st.button("Launch Packet Tracer on this computer", key="pt_go") and _act("Launch"):
        r = _run("packettracer", f"launch {pick}", lambda: packet_tracer.launch(_user(), None if pick.startswith("(") else pick))
        if r: st.success("Started: " + " ".join(r["args"]))


def page_live():
    mode = safe.mode()
    st.caption(f"Tool mode: **{mode}** - " + ("actions run on this computer; every signed-in user may use them here." if mode == "local" else "shared server: actions are administrator-only; detection stays open."))
    tabs = st.tabs(["Readiness (CPU / RAM / disk)", "Inventory", "Wireshark", "GNS3", "Dynamips / VPCS / ubridge", "Docker", "Packet Tracer"])
    for t, fn in zip(tabs, (tab_readiness, tab_inventory, tab_wireshark, tab_gns3, tab_emulators, tab_docker, tab_packet_tracer)):
        with t:
            fn()


def page_real_tools():
    st.header("Lab 0 & Real Tools - connect to Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker and Packet Tracer")
    st.caption("Open to every signed-in user. Actions are allow-listed, bounded, sandboxed and audited.")
    t1, t2 = st.tabs(["🔌 Live connections", "📘 Lab 0 guides, Wireshark casebook and graders"])
    with t1:
        page_live()
    with t2:
        PP.page_realtools()
