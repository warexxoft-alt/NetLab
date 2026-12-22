"""Platform pages (course map, problem bank, graded bank, labs, real tools, config checker, assessment, datasets,
calculators, crosswalk, progress). Refactored out of the former monolithic app.py: one function per page."""
import os
import random
import sqlite3
from datetime import datetime

import pandas as pd
import streamlit as st

import assessment as AS
from security import guard as SEC_GUARD
import config_lint as cl
import labs as L
from bank_core import check_answer, regenerate
from chapters import CHAPTERS, CLO_TABLE, LEGACY_CHAPTERS, WEEK_PLAN, clos_for, weeks_for
from labs_core import clean_solution, make_starter, run_code, run_isolated
from problem_bank import BANK, summary, to_csv, to_json, to_markdown
from ui.common import DATA_OLD, DATA_PKG, DB_PATH, HERE, chap_label, current_student, is_lecturer, load_attempts, record, run_lab_cached, lab_manual_markdown


def page_course_map():
    """Course Map."""
    student, LECTURER = current_student(), is_lecturer()
    st.title("CPE 451 - Data Communication and Networks: Integrated Lab Sections Platform")
    s = summary()
    gb = AS.graded_bank()
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Generated problems", s["total"])
    c2.metric("Official graded items", len(gb))
    c3.metric("Practical labs", len(L.LABS))
    c4.metric("Chapter datasets", len([f for f in os.listdir(DATA_PKG) if f.endswith(".csv")]) if os.path.isdir(DATA_PKG) else 0)
    c5.metric("Device configs", len(os.listdir(cl.CFG_DIR)) + 12 if os.path.isdir(cl.CFG_DIR) else 0, help="17 package templates + 12 rendered for the real-tool labs")
    st.subheader("Chapters, outcomes and coverage")
    rows = []
    for ch, title in CHAPTERS.items():
        ps = [p for p in BANK if p.chapter == ch]
        rows.append({"Ch": ch, "Chapter": title, "Weeks": weeks_for(ch), "CLOs": " ".join(clos_for(ch)), "Generated": len(ps),
                     "of which UG/PG": f"{sum(p.level == 'UG core' for p in ps)}/{sum(p.level == 'PG extension' for p in ps)}", "Official items": sum(1 for x in gb if x["chapter"] == ch),
                     "Labs": ", ".join(l.id for l in L.labs_for_chapter(ch))})
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.subheader("15-week teaching plan")
    st.dataframe(pd.DataFrame([{"Weeks": w, "Chapters": ", ".join(map(str, chs)), "Focus": f} for w, chs, f in WEEK_PLAN]), use_container_width=True, hide_index=True)
    st.subheader("Course learning outcomes")
    st.dataframe(pd.DataFrame([{"CLO": k, "Capability": v["capability"], "Main chapters": ", ".join(map(str, v["chapters"]))} for k, v in CLO_TABLE.items()]), use_container_width=True, hide_index=True)
    st.info("Chapter numbering follows the Complete Teaching Package textbook (31 Oct 2026). Material written against the earlier layout is re-keyed and traceable on the Crosswalk page.")
    st.warning("Scope notes: device templates (Packet Tracer / GNS3 / IOS / Wireshark) were not executed on those tools - the Config Checker does static inspection only. "
               "Routing labs model algorithms, not RIP/OSPF packets or timers. Historical platforms (Token Ring/Bus, FDDI, NetWare, OS/2, NT) are taught as history. All datasets are synthetic.")


def page_problem_bank():
    """Problem Bank."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Problem Bank - 500 generated problems with worked solutions")
    f1, f2, f3, f4, f5 = st.columns([2, 1, 1, 1, 2])
    chs = f1.multiselect("Chapter", list(CHAPTERS), format_func=chap_label, key="f_ch")
    diffs = f2.multiselect("Difficulty", ["Basic", "Intermediate", "Advanced"], key="f_d")
    levels = f3.multiselect("Level", ["UG core", "PG extension"], key="f_l")
    clo = f4.multiselect("CLO", list(CLO_TABLE), key="f_clo")
    text = f5.text_input("Search topic / text", key="f_t").lower()
    pool = [p for p in BANK if (not chs or p.chapter in chs) and (not diffs or p.difficulty in diffs) and (not levels or p.level in levels)
            and (not clo or set(clo) & set(p.clos)) and (not text or text in (p.topic + " " + p.question).lower())]
    st.caption(f"{len(pool)} problems match")
    if pool:
        labels = {p.id: f"{p.id} | {p.topic} | {p.difficulty}" for p in pool}
        pid = st.selectbox("Problem", list(labels), format_func=labels.get, key="sel_problem")
        base = next(p for p in pool if p.id == pid)
        bump = st.session_state.get(f"bump_{pid}", 0)
        p = regenerate(base, bump) if bump else base
        st.subheader(f"{p.id} - {p.topic}")
        origin = f"earlier-layout chapter {p.legacy_chapter}" if p.legacy_chapter else "added from the 2026-10-31 package"
        st.caption(f"Chapter {p.chapter}: {p.chapter_title} | {p.weeks} | {' '.join(p.clos)} | {p.difficulty} | {p.level} | {origin}" + (f" | variant {bump}" if bump else ""))
        st.markdown(p.question)
        ans = st.text_input("Your answer" + (f" ({p.unit})" if p.unit else ""), key=f"ans_{pid}_{bump}")
        b1, b2, b3 = st.columns(3)
        if b1.button("Check answer", key=f"chk_{pid}_{bump}"):
            ok, msg = check_answer(p, ans)
            (st.success if ok else st.error)(msg)
            if ans.strip():
                record(student, p.id if not bump else f"{p.id}#v{bump}", ok)
        if b2.button("New numerical variant", key=f"var_{pid}"):
            st.session_state[f"bump_{pid}"] = bump + 1
            st.rerun()
        if b3.checkbox("Show worked solution", key=f"show_{pid}_{bump}"):
            st.markdown("**Worked solution**")
            for i, s_ in enumerate(p.steps, 1):
                st.markdown(f"{i}. {s_}")
            st.success(f"Answer: {p.answer}")


def page_graded_bank():
    """Graded Bank."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Graded Bank - 150 official items (75 UG core x 5 marks, 75 PG extension x 10 marks)")
    gb = AS.graded_bank()
    if not gb:
        st.error("The graded bank file is not present in this build.")
    else:
        g1, g2, g3 = st.columns(3)
        ch = g1.selectbox("Chapter", list(CHAPTERS), format_func=chap_label, key="gb_ch")
        lvl = g2.selectbox("Level", ["UG core", "PG extension"], key="gb_lvl")
        items = [x for x in gb if x["chapter"] == ch and x["level"] == lvl]
        pick = g3.selectbox("Item", [x["id"] for x in items], key="gb_item")
        x = next(i for i in items if i["id"] == pick)
        st.subheader(f"{x['id']}  [{x['marks']} marks]")
        st.caption(f"{x['chapter_title']} | {' '.join(x['clos'])} | {x['level']}")
        st.markdown(x["question"])
        related = [p for p in BANK if p.chapter == ch and p.level == lvl][:5]
        if related:
            st.caption("Practice with similar generated problems: " + ", ".join(p.id for p in related))
        if LECTURER and x.get("guidance"):
            st.markdown("**Solution guidance (lecturer)**")
            st.success(x["guidance"])
        else:
            st.info("Solution guidance is available in the lecturer edition only. Check your working against the textbook's worked examples.")


def page_labs():
    """Lab Practice."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Lab Practice - 45 labs with solutions")
    ch = st.selectbox("Chapter", list(CHAPTERS), format_func=chap_label, key="lab_ch")
    lab = st.selectbox("Lab", L.labs_for_chapter(ch), format_func=lambda l: f"{l.id} - {l.title}", key=f"lab_{ch}")
    origin = f"package lab {lab.package_id}" if lab.source == "package" else (f"earlier-layout chapter {lab.legacy_chapter}" if lab.legacy_chapter else "added in reconciliation")
    st.caption(f"{lab.tool} | {lab.level} | {lab.marks} marks | {origin}" + (f" | dataset: {lab.dataset}" if lab.dataset else ""))
    t_bg, t_code, t_sol, t_ex, t_dev, t_cfg, t_rub = st.tabs(["Background & procedure", "Starter code (run it)", "Reference solution", "Guided exercises", "Device track", "Config templates", "Rubric"])
    with t_bg:
        st.markdown("**Objectives**")
        for o in lab.objectives:
            st.markdown(f"- {o}")
        st.markdown(lab.background)
        st.markdown("**Procedure**")
        for i, s_ in enumerate(lab.procedure, 1):
            st.markdown(f"{i}. {s_}")
    with t_code:
        st.caption("Complete the TODO blocks, then run. Code runs in a separate process with a 20 s limit on the machine hosting this app - use it locally for teaching, not as a public service.")
        starter = make_starter(lab.code)
        code = st.text_area("Your code", starter, height=380, key=f"code_{lab.id}")
        st.download_button("Download starter file", starter, file_name=f"{lab.id}_starter.py", key=f"dl_st_{lab.id}")
        if st.button("Run my code", key=f"run_{lab.id}"):
            if not SEC_GUARD.allow_code_execution():
                st.warning("Running your own code on the server is restricted to administrators (arbitrary code could read or copy the package). "
                           "Study the starter code, then compare with the verified output in the *Reference solution* tab; run coding work in your own lab environment.")
            else:
                ok, out = run_isolated(code, timeout=20)
                (st.success if ok else st.error)("Ran without errors." if ok else "Error - read the traceback (NotImplementedError means a TODO is still open).")
                st.code(out or "(no output)")
    with t_sol:
        if st.checkbox("Reveal reference solution", key=f"rev_{lab.id}"):
            st.code(clean_solution(lab.code), language="python")
            res = run_lab_cached(lab.id)
            st.markdown("**Verified output** (built-in assertions passed)" if res["ok"] else "**Output (a check failed)**")
            st.code(res["output"] or "(none)")
    with t_ex:
        res = run_lab_cached(lab.id)
        for i, (ex, exr) in enumerate(zip(lab.exercises, res["exercises"]), 1):
            st.markdown(f"**Exercise {i}.** {ex[0]}")
            if st.checkbox(f"Show solution {i}", key=f"exs_{lab.id}_{i}"):
                st.code(ex[1], language="python")
                st.code(exr["output"] or "(none)")
        if not lab.exercises:
            st.write("No guided exercises for this lab.")
    with t_dev:
        if lab.device_track:
            st.markdown(lab.device_track)
            st.caption("Package procedure, expected behaviour, fault exercise and evidence requirement. Templates were not executed in a native simulator by the authoring tool; capture real evidence.")
            st.download_button("Download native capture record (CSV)", "Capture,Application/version,Device,Command or test,Expected,Actual,Image filename\n" + "\n".join(
                f"{c},,,,,," for c in ("Topology", "Interfaces", "VLAN/trunk", "Routing", "OSPF")), file_name=f"{lab.id}_capture_record.csv", key=f"cap_{lab.id}")
        else:
            st.write("This lab is Python-only.")
    with t_cfg:
        if lab.configs:
            for f in lab.configs:
                with st.expander(f):
                    st.code(open(os.path.join(HERE, f) if f.startswith("realtools/") else os.path.join(cl.CFG_DIR, f), encoding="utf-8").read(), language="text")
        else:
            st.write("No configuration templates for this lab.")
    with t_rub:
        st.dataframe(pd.DataFrame(lab.rubric, columns=["Criterion", "Marks"]), hide_index=True, use_container_width=True)
        st.write(f"Total: {lab.marks} marks")


def page_realtools():
    """Lab 0 and real tools."""
    student, LECTURER = current_student(), is_lecturer()
    import env_check as E
    import gns3_build as GB
    import labgrade as G
    import netmodel as NM
    import pcap_cases as PC
    import pcap_tools as PT
    st.header("Lab 0 and the real tools - Packet Tracer, Wireshark, GNS3")
    st.warning("This page supports the real tools; it does not replace them. Nothing here runs Packet Tracer, GNS3 or Wireshark: captures are synthetic, configurations were not executed on those tools in the build environment, "
               "and the graders check TEXT you paste from the real tools. The first real run is the real test.")
    t_env, t_ws, t_pt, t_gns = st.tabs(["Lab 0: Environment", "Wireshark casebook", "Packet Tracer grader", "GNS3 WAN failover"])
    with t_env:
        st.markdown(open(os.path.join(HERE, "realtools", "docs", "00_environment_setup.md"), encoding="utf-8").read())
        st.caption("The check below runs on the machine hosting this app. If the app is hosted elsewhere, run `python env_check.py` on your own computer instead.")
        if st.button("Run environment check here", key="env_run"):
            res = E.check_environment()
            st.dataframe(pd.DataFrame(res), hide_index=True, use_container_width=True)
            st.write(E.summary(res))
    with t_ws:
        cid = st.selectbox("Case", [c["id"] for c in PC.CASES], format_func=lambda i: f"{i} - " + next(c["title"] for c in PC.CASES if c["id"] == i), key="ws_case")
        case = next(c for c in PC.CASES if c["id"] == cid)
        st.markdown(f"**Scenario.** {case['scenario']}")
        st.markdown("**Display filters to try:** " + ", ".join(f"`{f}`" for f in case["filters"]))
        path = os.path.join(HERE, "realtools", "captures", case["file"])
        st.download_button(f"Download {case['file']} (open it in Wireshark)", open(path, "rb").read(), file_name=case["file"], key=f"ws_dl_{cid}")
        for i, (q, a) in enumerate(case["tasks"], 1):
            st.markdown(f"**Task {i}.** {q}")
            if LECTURER:
                st.caption("Answer (lecturer): " + a)
        if st.button("Analyze this capture (compare with your Wireshark readings)", key=f"ws_an_{cid}"):
            st.write(PT.analyze(PT.read_capture(path)))
        st.subheader("Analyze your own capture")
        up = st.file_uploader("Upload a .pcap / .pcapng (max 20 MB)", type=["pcap", "pcapng", "cap"], key="ws_up")
        if up is not None:
            data = up.getvalue()
            if len(data) > 20 * 1024 * 1024:
                st.error("File too large for the in-app analyzer.")
            else:
                try:
                    st.write(PT.analyze(PT.read_capture_bytes(data)))
                except Exception as e:  # noqa: BLE001
                    st.error(f"Could not read the capture: {e}")
    with t_pt:
        st.markdown("Paste `show running-config` from each Packet Tracer device (see lab L43), plus command output as evidence.")
        cfgs = {d: st.text_area(f"{d} running-config", "", height=140, key=f"pt_{d}") for d in NM.BRANCH_DEVICES}
        outs = {k: st.text_area(lbl, "", height=80, key=f"pto_{k}") for k, lbl in (("ping", "ping output (e.g. PC-T1 -> server, from the router CLI)"), ("vlan", "BR-SW1: show vlan brief"), ("route", "BR-R1: show ip route"), ("nat", "BR-R1: show ip nat translations"), ("acl", "BR-R1: show access-lists"))}
        if st.button("Grade my build", key="pt_grade"):
            checks = G.grade_branch(cfgs)
            ev = [G.check_ping_ios(outs["ping"]), G.check_vlan_brief(outs["vlan"]), G.check_ip_route(outs["route"]), G.check_nat_translations(outs["nat"]), G.check_acl_hits(outs["acl"])] if any(outs.values()) else []
            sc = G.score(checks)
            st.metric("Configuration checks passed", f"{sc['passed']}/{sc['total']}")
            st.dataframe(pd.DataFrame([{"ok": "✅" if c["ok"] else "❌", "device": c["device"], "requirement": c["desc"], "hint": "" if c["ok"] else c["hint"]} for c in checks + ev]), hide_index=True, use_container_width=True)
            st.caption("Textual checks of pasted evidence: they cannot prove you ran Packet Tracer.")
        st.markdown("**Reference configuration files** (the lab procedure):")
        for d in NM.BRANCH_DEVICES:
            with st.expander(f"{d}.cfg"):
                st.code(NM.render_branch(d), language="text")
    with t_gns:
        st.markdown("**Topology and OSPF costs** (single source of truth: `netmodel.py`)")
        st.dataframe(pd.DataFrame([{"Link": f"{a}-{b}", f"{a} side": aa, f"{b} side": ab, "OSPF cost": c} for a, ia, aa, b, ib, ab, c in NM.WAN["links"]]), hide_index=True, use_container_width=True)
        rows = []
        for label, down in (("baseline", None), ("R1-R2 link down", ("R1", "R2"))):
            for pair in ("PC1->PC2", "PC1->PC3", "PC2->PC3"):
                a, b = pair.split("->")
                cost, p = NM.shortest(NM.WAN["pcs"][a][0], NM.WAN["pcs"][b][0], down)
                rows.append({"State": label, "Pair": pair, "Router path": " > ".join(p), "OSPF cost": cost, "Reply TTL (VPCS)": G.expected_ttl(a, b, down), "Trace hops": ", ".join(G.expected_trace(a, b, down))})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        who = st.selectbox("Rendered file", [f"FRR {r}" for r in NM.WAN["routers"]] + [f"VPCS {p}" for p in NM.WAN["pcs"]] + [f"IOS {r}" for r in NM.WAN["routers"]], key="gn_file")
        kind, name = who.split()
        st.code({"FRR": NM.render_wan_frr, "VPCS": NM.render_wan_vpcs, "IOS": NM.render_wan_ios}[kind](name), language="text")
        if st.button("Show the GNS3 REST calls (dry run, nothing is sent)", key="gn_dry"):
            cl_ = GB.Gns3Client(dry_run=True)
            GB.build_wan(cl_)
            st.code("\n".join(f"{x['method']} {x['path']} {x['body'] if x['body'] is not None else ''}" for x in cl_.calls))
        st.subheader("Check your GNS3 evidence")
        g1, g2 = st.columns(2)
        pair = g1.selectbox("Test", ["PC1->PC2", "PC1->PC3", "PC2->PC3"], index=1, key="gn_pair")
        state = g2.selectbox("State", ["baseline", "R1-R2 link down"], key="gn_state")
        down = None if state == "baseline" else ("R1", "R2")
        a, b = pair.split("->")
        vp = st.text_area("VPCS ping output", "", height=90, key="gn_ping")
        tr = st.text_area("VPCS trace output", "", height=90, key="gn_trace")
        nb = st.text_area("FRR: show ip ospf neighbor (on R1)", "", height=90, key="gn_nb")
        if st.button("Check evidence", key="gn_check"):
            res = []
            if vp: res.append(G.check_vpcs_ping(vp, G.expected_ttl(a, b, down)))
            if tr: res.append(G.check_vpcs_trace(tr, G.expected_trace(a, b, down)))
            if nb: res.append(G.check_frr_ospf_neighbors(nb, ["2.2.2.2", "3.3.3.3"] if down is None else ["3.3.3.3"]))
            st.dataframe(pd.DataFrame([{"ok": "✅" if r["ok"] else "❌", "check": r["desc"], "hint": "" if r["ok"] else r["hint"]} for r in res]) if res else pd.DataFrame([{"info": "paste at least one output"}]), hide_index=True)


def page_config_checker():
    """Device config checker."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Device Config Checker - static inspection of the lab templates")
    st.warning("This inspects the supplied templates and reproduces the lab guide's fault exercises on paper. It does NOT run IOS, Packet Tracer or GNS3.")

    def topo(method, mutate=None):
        t = {}
        for r in ("R1", "R2", "R3"):
            text = cl.read_cfg(f"{r}_baseline") + ("\n" + cl.read_cfg(f"{r}_{method}") if method != "baseline" else "")
            if mutate:
                text = mutate(r, text)
            t[r] = cl.parse(text)
            t[r]["hostname"] = r
        return t

    def scenario(name):
        out = []
        sw, rt = cl.parse(cl.read_cfg("trunk_switch")), cl.parse(cl.read_cfg("router_on_a_stick"))
        if name == "L1 VLANs: baseline":
            out = cl.check_vlan_trunk(sw, rt) + cl.check_dual_stack(rt)
        elif name == "L1 fault: VLAN 20 removed from trunk":
            out = cl.check_vlan_trunk(cl.parse(cl.read_cfg("trunk_switch").replace("allowed vlan 10,20,30", "allowed vlan 10,30")), rt)
        elif name == "L2 static: baseline":
            t = topo("static")
            out = cl.check_addressing(t) + cl.check_static(t) + [f"PC-A -> PC-B: {cl.trace(t, 'R1', '192.168.30.10')}", f"PC-B -> PC-A: {cl.trace(t, 'R3', '192.168.10.10')}"]
        elif name == "L2 fault: R3 return route deleted":
            t = topo("static", lambda r, x: "\n".join(l for l in x.splitlines() if not (r == "R3" and "ip route 192.168.10.0" in l)))
            out = [f"PC-A -> PC-B: {cl.trace(t, 'R1', '192.168.30.10')}", f"PC-B -> PC-A: {cl.trace(t, 'R3', '192.168.10.10')}"]
        elif name == "L3 RIP: baseline":
            t = topo("rip")
            out = sum((cl.check_rip(c, r) for r, c in t.items()), []) + [f"links that can exchange updates: {[(a, b) for a, b, _ in cl.adjacencies(t, 'rip')]}"]
        elif name == "L3 fault: R1 transit passive":
            t = topo("rip", lambda r, x: x.replace(" passive-interface GigabitEthernet0/0\n", " passive-interface GigabitEthernet0/0\n passive-interface GigabitEthernet0/1\n") if r == "R1" else x)
            out = [f"links that can exchange updates: {[(a, b) for a, b, _ in cl.adjacencies(t, 'rip')]}"]
        elif name == "L4 OSPF: baseline":
            t = topo("ospf")
            out = sum((cl.check_ospf(c, r) for r, c in t.items()), []) + cl.check_unique_router_ids(t) + [f"neighbour pairs: {[(a, b) for a, b, _ in cl.adjacencies(t, 'ospf')]}"]
        elif name == "L4 fault: R3 in area 1":
            t = topo("ospf", lambda r, x: x.replace("area 0", "area 1") if r == "R3" else x)
            out = cl.check_ospf(t["R3"], "R3") + [f"neighbour pairs: {[(a, b) for a, b, _ in cl.adjacencies(t, 'ospf')]}"]
        elif name == "L5 DHCP + dual-stack policy":
            p4, p6 = cl.parse(cl.read_cfg("management_policy_ipv4")), cl.parse(cl.read_cfg("management_policy_ipv6"))
            flows = [(4, "192.168.10.10", "192.168.30.10"), (4, "192.168.10.10", "192.168.20.10"), (6, "2001:db8:451:10::10", "2001:db8:451:30::10"), (6, "2001:db8:451:10::10", "2001:db8:451:20::10")]
            out = cl.check_dhcp(rt) + [f"both lists: {x}" for x in cl.policy_matrix(p4, p6, flows)]
        elif name == "L5 fault: IPv6 list omitted":
            p4 = cl.parse(cl.read_cfg("management_policy_ipv4"))
            flows = [(4, "192.168.10.10", "192.168.30.10"), (6, "2001:db8:451:10::10", "2001:db8:451:30::10")]
            out = [f"IPv4 list only: {x}" for x in cl.policy_matrix(p4, None, flows)]
        return out or ["no findings"]

    names = ["L1 VLANs: baseline", "L1 fault: VLAN 20 removed from trunk", "L2 static: baseline", "L2 fault: R3 return route deleted", "L3 RIP: baseline", "L3 fault: R1 transit passive",
             "L4 OSPF: baseline", "L4 fault: R3 in area 1", "L5 DHCP + dual-stack policy", "L5 fault: IPv6 list omitted"]
    pick = st.selectbox("Scenario", names, key="cfg_scn")
    for line in scenario(pick):
        st.write("- " + str(line))
    st.subheader("Template files")
    fname = st.selectbox("File", sorted(os.listdir(cl.CFG_DIR)), key="cfg_file")
    st.code(open(os.path.join(cl.CFG_DIR, fname), encoding="utf-8").read(), language="text")


def page_assessment():
    """Assessment."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Assessment")
    tabs = st.tabs(["Course mark calculator", "Examination papers", "Marking schemes (lecturer)", "Worksheet builder"])
    with tabs[0]:
        st.caption("Package scheme: continuous assessment 10 + practical 20 + final examination 70 = 100.")
        a, b, c = st.columns(3)
        ca = a.number_input("Continuous assessment (/10)", 0.0, 10.0, 8.0, key="m_ca")
        pr = b.number_input("Practical (/20)", 0.0, 20.0, 15.0, key="m_pr")
        fe = c.number_input("Final examination (/70)", 0.0, 70.0, 50.0, key="m_fe")
        st.metric("Course total (/100)", AS.grade(ca, pr, fe)["total"])
        st.caption("Practical mark: lab scores can be weighted with the rubrics on the Lab Practice page (typically 10 marks per lab, scaled to 20).")
    with tabs[1]:
        papers = AS.papers() if LECTURER else None
        if not papers:
            st.info("Examination papers are released in the lecturer edition only (specimen papers should not circulate before the examination).")
        else:
            t = st.selectbox("Paper", [p["title"] for p in papers], key="ex_paper")
            p = next(x for x in papers if x["title"] == t)
            st.write(f"{p['level']} | {p['minutes']} minutes | {p['total']} marks")
            st.caption(p["instructions"])
            for q in p["questions"]:
                st.markdown(f"**Question {q['number']}**")
                for pt in q["parts"]:
                    st.markdown(f"({pt['part']}) {pt['text']} *[{pt['marks']} marks]*")
    with tabs[2]:
        marking = AS.marking() if LECTURER else None
        if not marking:
            st.info("Marking schemes are available in the lecturer edition only, as the package requires.")
        else:
            t = st.selectbox("Scheme", [m["title"] for m in marking], key="mk_paper")
            m = next(x for x in marking if x["title"] == t)
            st.write(f"Total {m['total']} marks")
            for q in m["questions"]:
                for pt in q["parts"]:
                    with st.expander(f"Q{q['number']}({pt['part']}) - {pt['marks']} marks"):
                        st.markdown("**Task** " + pt["task"])
                        st.markdown("**Model answer** " + pt["answer"])
                        st.dataframe(pd.DataFrame(pt["credits"]), hide_index=True)
    with tabs[3]:
        st.caption("Draw a practice worksheet from the 500 generated problems (seeded so it can be reproduced).")
        seed = st.number_input("Random seed", 0, 99999, 451, key="ex_seed")
        diffs = st.multiselect("Allowed difficulty", ["Basic", "Intermediate", "Advanced"], default=["Basic", "Intermediate"], key="ex_diff")
        cols = st.columns(5)
        counts = {ch: cols[(ch - 1) % 5].number_input(f"Ch {ch}", 0, 10, 1 if ch in (1, 6, 9, 14) else 0, key=f"ex_c{ch}") for ch in CHAPTERS}
        rnd = random.Random(int(seed))
        chosen = []
        for ch, n in counts.items():
            cand = [p for p in BANK if p.chapter == ch and p.difficulty in diffs]
            chosen += rnd.sample(cand, min(int(n), len(cand)))
        st.write(f"{len(chosen)} problems selected")
        with_sol = st.checkbox("Include solutions (lecturer copy)", key="ex_sol") if LECTURER else False
        if chosen:
            md = to_markdown(chosen, with_solutions=with_sol)
            st.download_button("Download worksheet (Markdown)", md, file_name="cpe451_worksheet.md", key="ex_dl")
            with st.expander("Preview"):
                st.markdown(md)


def page_datasets():
    """Datasets."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Synthetic datasets")
    st.caption("All values are synthetic and cannot support claims about a real network.")
    sets = {}
    if os.path.isdir(DATA_PKG):
        for f in sorted(os.listdir(DATA_PKG)):
            if f.endswith(".csv"):
                sets[f"[package, chapter {int(f[2:4])}] {f}"] = os.path.join(DATA_PKG, f)
    for f in sorted(os.listdir(DATA_OLD)):
        if f.endswith(".csv"):
            sets[f"[lecturer package v2] {f}"] = os.path.join(DATA_OLD, f)
    name = st.selectbox("Dataset", list(sets), key="ds")
    df = pd.read_csv(sets[name], dtype=str if "ch06" in name else None)
    st.dataframe(df, use_container_width=True)
    dd = os.path.join(HERE, "package", "DATASET_DICTIONARY.md")
    if os.path.exists(dd) and "[package" in name:
        with st.expander("Dataset dictionary (units, purpose, caveats)"):
            st.markdown(open(dd, encoding="utf-8").read())
    if name.endswith("link_performance.csv"):
        site = st.selectbox("Site", sorted(df.site.unique()), key="ds_site")
        st.line_chart(df[df.site == site].set_index("offered_load_mbps")[["measured_throughput_mbps"]])
    st.download_button("Download CSV", df.to_csv(index=False), file_name=os.path.basename(sets[name]), key="ds_dl")


def page_calculators():
    """Calculators."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Calculators")
    import ipaddress
    import math
    t1, t2, t3, t4 = st.tabs(["Subnet / VLSM", "Channel capacity", "CRC", "Hamming(7,4) & checksum"])
    with t1:
        cidr = st.text_input("Host in CIDR form", "192.168.10.77/26", key="c_cidr")
        try:
            n = ipaddress.ip_interface(cidr).network
            st.write({"network": str(n.network_address), "mask": str(n.netmask), "broadcast": str(n.broadcast_address), "usable hosts": max(n.num_addresses - 2, 0),
                      "first usable": str(n.network_address + 1), "last usable": str(n.broadcast_address - 1)})
        except ValueError as e:
            st.error(str(e))
        hosts = st.text_input("VLSM: host counts (comma separated, include the gateway)", "100, 50, 20, 10", key="c_hosts")
        parent = st.text_input("Parent block", "192.168.50.0/24", key="c_parent")
        try:
            need = sorted((int(x) for x in hosts.split(",")), reverse=True)
            par = ipaddress.ip_network(parent)
            cur, rows = int(par.network_address), []
            for h in need:
                p = next(p for p in range(30, 0, -1) if 2 ** (32 - p) - 2 >= h)
                net = ipaddress.ip_network((cur, p))
                rows.append({"hosts needed": h, "subnet": str(net), "usable": net.num_addresses - 2})
                cur += net.num_addresses
            ok = cur <= int(par.broadcast_address) + 1
            st.dataframe(pd.DataFrame(rows), hide_index=True)
            (st.success if ok else st.error)("Fits in the parent block." if ok else "Does NOT fit in the parent block.")
        except Exception as e:  # noqa: BLE001
            st.error(f"Check inputs: {e}")
    with t2:
        B = st.number_input("Bandwidth (Hz)", 1.0, 1e10, 3100.0, key="c_B")
        snr = st.slider("SNR (dB)", 0, 60, 30, key="c_snr")
        lv = st.selectbox("Signal levels", [2, 4, 8, 16, 64, 256], key="c_lv")
        sh, ny = B * math.log2(1 + 10 ** (snr / 10)), 2 * B * math.log2(lv)
        st.write({"Shannon capacity (bit/s)": round(sh), "Nyquist rate (bit/s)": round(ny), "Usable bound = smaller (bit/s)": round(min(sh, ny)), "Binding limit": "Nyquist (states)" if ny < sh else "Shannon (noise)"})
    with t3:
        from bank_core import xor_div_remainder
        data = st.text_input("Data bits", "1101011011", key="c_data")
        gen = st.text_input("Generator bits", "10011", key="c_gen")
        if set(data) <= {"0", "1"} and set(gen) <= {"0", "1"} and len(gen) > 1 and gen[0] == "1" and data:
            rem = xor_div_remainder(data, gen)
            st.write({"CRC remainder": rem, "transmitted frame": data + rem})
        else:
            st.error("Enter binary strings; the generator must start with 1 and have at least 2 bits.")
    with t4:
        from bank_ch06_10 import ham74_decode, ham74_encode
        from bank_core import csum16
        d = st.text_input("4 data bits", "1011", key="c_h")
        if len(d) == 4 and set(d) <= {"0", "1"}:
            w = ham74_encode(d)
            st.write({"codeword (p1 p2 d1 p3 d2 d3 d4)": w})
            r = st.text_input("Received 7 bits (try flipping one)", w, key="c_hr")
            if len(r) == 7 and set(r) <= {"0", "1"}:
                s_, fixed, data4 = ham74_decode(r)
                st.write({"syndrome": s_, "corrected word": fixed, "data": data4})
        wds = st.text_input("16-bit words (hex, comma separated)", "0001, f203, f4f5, f6f7", key="c_cs")
        try:
            st.write({"Internet checksum": f"{csum16([int(x, 16) for x in wds.split(',')]):04X}"})
        except ValueError:
            st.error("Enter hex words such as 0001, f203")


def page_crosswalk():
    """Chapter crosswalk and resources."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Chapter crosswalk and teaching resources")
    st.subheader("Earlier layout -> canonical (Complete Package) layout")
    legacy_rows = []
    for old, title in LEGACY_CHAPTERS.items():
        ps = [p for p in BANK if p.legacy_chapter == old]
        legacy_rows.append({"Earlier ch": old, "Earlier title": title, "Now in chapters": ", ".join(str(c) for c in sorted({p.chapter for p in ps})) or "-",
                            "Problems carried over": len(ps), "Labs carried over": ", ".join(f"{l.id}->{l.chapter}" for l in L.LABS if l.legacy_chapter == old)})
    st.dataframe(pd.DataFrame(legacy_rows), hide_index=True, use_container_width=True)
    st.caption("Problem IDs were re-issued: they now carry the canonical chapter (C06-xx = chapter 6). Each problem records its earlier chapter.")
    st.subheader("Lab numbering used by each source -> platform labs")
    from chapters import CROSSWALK_NOTES, LAB_CROSSWALK
    st.dataframe(pd.DataFrame([{"Source": s_, "Their lab": n_, "Title": t_, "Platform labs": ", ".join(ls) or "(gap)", "Note": CROSSWALK_NOTES.get((s_, n_), "")} for s_, n_, t_, ls in LAB_CROSSWALK]), hide_index=True, use_container_width=True)
    st.subheader("Resources by chapter")
    ch = st.selectbox("Chapter", list(CHAPTERS), format_func=chap_label, key="rs_ch")
    st.write(f"{weeks_for(ch)} | {' '.join(clos_for(ch))}")
    sl = [s for s in AS.slides() if s["chapter"] == ch]
    if sl:
        st.markdown("**Lecturer slides**")
        for s in sl:
            st.markdown(f"- slide {s['number']}: {s['title']}")
            if LECTURER and s.get("notes"):
                with st.expander(f"speaker notes - slide {s['number']}"):
                    st.write(s["notes"])
    ds = [f for f in os.listdir(DATA_PKG) if f.startswith(f"ch{ch:02d}_")] if os.path.isdir(DATA_PKG) else []
    st.markdown("**Dataset:** " + (", ".join(ds) if ds else "none"))
    st.markdown("**Labs:** " + (", ".join(f"{l.id} {l.title}" for l in L.labs_for_chapter(ch)) or "none"))
    st.markdown(f"**Generated problems:** {len([p for p in BANK if p.chapter == ch])} | **Official items:** {len([x for x in AS.graded_bank() if x['chapter'] == ch])}")
    guide = os.path.join(HERE, "package", "LAB_GUIDE.md")
    with st.expander("Package lab guide (addressing reference and capture record)"):
        st.markdown(open(guide, encoding="utf-8").read().split("## L1 ")[0])
    rec = os.path.join(HERE, "RECONCILIATION.md")
    if os.path.exists(rec):
        with st.expander("Reconciliation report"):
            st.markdown(open(rec, encoding="utf-8").read())


def page_progress():
    """Progress and export."""
    student, LECTURER = current_student(), is_lecturer()
    st.header("Progress and export")
    if student:
        att = load_attempts(student)
        if len(att):
            att["chapter"] = att.problem_id.str.extract(r"C(\d+)-")[0].astype(int)
            by = att.groupby("chapter").agg(attempts=("correct", "size"), correct=("correct", "sum"))
            by["accuracy_%"] = (by.correct / by.attempts * 100).round(1)
            st.dataframe(by)
            st.bar_chart(by[["accuracy_%"]])
            st.download_button("Download my attempts (CSV)", att.to_csv(index=False), file_name=f"{student}_attempts.csv", key="pg_dl")
        else:
            st.info("No attempts saved yet for your account. (Attempts recorded before the chapter renumbering use the earlier problem IDs and are not comparable.)")
    else:
        st.info("Sign in to save and view progress (attempts are stored under your username).")
    st.subheader("Downloads")
    d1, d2, d3, d4 = st.columns(4)
    d1.download_button("Problems + solutions (CSV)", to_csv(), file_name="cpe451_problems_500.csv", key="x1")
    d2.download_button("Problems + solutions (JSON)", to_json(), file_name="cpe451_problems_500.json", key="x2")
    d3.download_button("Problems + solutions (Markdown)", to_markdown(), file_name="cpe451_problems_500.md", key="x3")
    d4.download_button("Lab manual with verified outputs (Markdown)", lab_manual_markdown(), file_name="cpe451_lab_manual.md", key="x4")
