"""LAN Design Studio: the 500-project designer (NetLab) plus the quick planner from lab L29."""
import pandas as pd
import streamlit as st

import labs as L
from labs_core import run_code
from netlab import pages as NP


def quick_planner():
    ns = run_code(L.get_lab("L29").code)[2]
    design, validate = ns["design"], ns["validate"]
    st.subheader("Design a basic LAN / client-server network (user-specified parameters)")
    a, b, c, d = st.columns(4)
    clients = a.number_input("Client nodes", 1, 600, 120, key="d_cl")
    servers = b.number_input("Servers", 0, 100, 6, key="d_sv")
    printers = c.number_input("Printers", 0, 100, 4, key="d_pr")
    parent = d.selectbox("Parent block", ["10.30.0.0/22", "10.30.0.0/21", "10.30.0.0/20"], key="d_par")
    try:
        des = design(int(clients), int(servers), int(printers), parent)
        validate(des)
        df = pd.DataFrame([{"VLAN": k, "Subnet": str(v), "Gateway": str(v.network_address + 1), "Usable hosts": v.num_addresses - 2} for k, v in des["plan"].items()])
        st.dataframe(df, hide_index=True, use_container_width=True)
        st.write(f"Switch ports needed (20 % spare + 2 uplinks): **{des['ports']}** -> **{des['switches']}** x 24-port switches")
        bom = pd.DataFrame([("24-port access switch", des["switches"]), ("Router (router-on-a-stick)", 1), ("Firewall", 1), ("Server rack units", int(servers)), ("Printers", int(printers))], columns=["Item", "Qty"])
        st.dataframe(bom, hide_index=True)
        acl = [f"permit tcp {des['plan']['USERS']} {des['plan']['SERVERS']} eq 443", f"deny ip {des['plan']['USERS']} {des['plan']['MGMT']}", "permit ip any any"]
        st.code("\n".join(acl))
        st.caption("Dual-stack note: an IPv4 ACL does not constrain IPv6 - add an equivalent IPv6 list (lab L35).")

        def md(frame):
            head = "| " + " | ".join(map(str, frame.columns)) + " |\n| " + " | ".join("---" for _ in frame.columns) + " |\n"
            return head + "\n".join("| " + " | ".join(map(str, r)) + " |" for r in frame.itertuples(index=False)) + "\n"
        st.download_button("Download design record", "# LAN design record\n\n" + md(df) + "\n" + md(bom) + "\n## ACL (template)\n```\n" + "\n".join(acl) + "\n```\n", file_name="lan_design.md", key="d_dl")
    except (StopIteration, ValueError, AssertionError) as e:
        st.error(f"Design does not fit in {parent}: choose a larger parent block. ({type(e).__name__})")


def page_design():
    st.header("LAN Design Studio")
    st.caption("500 parameterised projects (50 sector templates x 10 variants) with device-image topology, VLSM plan, device configs, "
               "bill of materials and a protocol/security report. Related labs: L29 (capstone), L31-L35 (device labs), L40.")
    t1, t2 = st.tabs(["Project designer (500 projects)", "Quick planner (lab L29 model)"])
    with t1:
        NP.page_designer()
    with t2:
        quick_planner()
