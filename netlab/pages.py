"""Streamlit pages: the three labs, the Design Studio and the reference tables."""
import io
import ipaddress
import json
import random
import zipfile

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from .design import (build_doc, build_graph, capacity, gen_router, gen_server, gen_switch, ip_plan, validate)
from .icons import ICON_KINDS, draw_graph
from .knowledge import CORE_PROTOCOLS, SECURITY_LEVELS, SERVICES
from .projects import PROJECTS, SECTORS, VARIANT_LABELS
from .simulations import (CRCS, add_noise, check, demodulate, encode, hamming_data, line_code, modulate, tcp_demo, udp_demo)


def page_data_transmission():
    st.header("Lab 1 - Data Transmission")
    tab1, tab2, tab3 = st.tabs(["Line coding", "Modulation + noise", "Delay calculator"])
    with tab1:
        bits = [int(c) for c in st.text_input("Bit string", "10110010") if c in "01"]
        schemes = st.multiselect("Encodings", ["NRZ-L", "NRZ-I", "RZ", "Manchester", "AMI"], ["NRZ-L", "Manchester", "AMI"])
        if bits and schemes:
            fig, axs = plt.subplots(len(schemes), 1, figsize=(10, 1.6 * len(schemes)), sharex=True, squeeze=False)
            for ax, s in zip(axs[:, 0], schemes):
                lv = line_code(bits, s); ax.step(np.arange(len(lv) + 1) / 2, lv + [lv[-1]], where="post")
                ax.set_ylabel(s); ax.set_ylim(-1.5, 1.5); ax.grid(alpha=.3)
                for i, b in enumerate(bits): ax.text(i + .5, 1.25, str(b), ha="center", fontsize=8)
            st.pyplot(fig)
    with tab2:
        c1, c2, c3 = st.columns(3)
        scheme = c1.selectbox("Scheme", ["ASK", "FSK", "PSK"]); snr = c2.slider("SNR (dB)", -5, 30, 8); fc = c3.slider("Carrier cycles/bit", 2, 8, 4)
        bits = [int(c) for c in st.text_input("Bits to transmit", "1011001", key="modbits") if c in "01"]
        if bits:
            tx = modulate(bits, scheme, fc=fc); rx = add_noise(tx, snr)
            out = demodulate(rx, scheme, fc=fc)
            fig, ax = plt.subplots(2, 1, figsize=(10, 4), sharex=True)
            ax[0].plot(tx); ax[0].set_ylabel("Tx"); ax[1].plot(rx, lw=.7); ax[1].set_ylabel("Rx + noise")
            st.pyplot(fig)
            st.write(f"Sent `{''.join(map(str, bits))}` -> Received `{''.join(map(str, out))}`  ({'OK' if out == bits else 'ERRORS'})")
        if st.button("Measure BER vs SNR (all schemes)"):
            rnd = [random.randint(0, 1) for _ in range(400)]; rows = []
            for s in ["ASK", "FSK", "PSK"]:
                for q in range(-4, 15, 2):
                    o = demodulate(add_noise(modulate(rnd, s, fc=fc), q), s, fc=fc)
                    rows.append({"SNR": q, "Scheme": s, "BER": max(sum(a != b for a, b in zip(rnd, o)) / len(rnd), 1e-4)})
            p = pd.DataFrame(rows).pivot(index="SNR", columns="Scheme", values="BER")
            fig, ax = plt.subplots(figsize=(8, 3.5)); p.plot(ax=ax, logy=True, marker="o"); ax.grid(alpha=.3); ax.set_ylabel("BER")
            st.pyplot(fig)
    with tab3:
        c1, c2, c3, c4 = st.columns(4)
        size = c1.number_input("File size (MB)", 0.001, 1e5, 10.0); bw = c2.number_input("Bandwidth (Mbps)", 0.1, 1e5, 100.0)
        dist = c3.number_input("Distance (km)", 0.001, 4e4, 100.0); hops = c4.number_input("Hops", 1, 50, 5)
        proc = st.slider("Processing delay per hop (ms)", 0.0, 5.0, 0.1); queue = st.slider("Queuing delay per hop (ms)", 0.0, 50.0, 1.0)
        trans = size * 8 / bw * 1000; prop = dist / 200000 * 1000
        st.dataframe(pd.DataFrame({"Component": ["Transmission", "Propagation", "Processing", "Queuing", "TOTAL"],
                                   "ms": [trans, prop, proc * hops, queue * hops, trans + prop + (proc + queue) * hops]}).round(3))
        st.caption("Transmission = L/R; Propagation = d/(2x10^8 m/s) in copper/fibre.")


def page_error_detection():
    st.header("Lab 2 - Error Detection & Correction")
    c1, c2 = st.columns(2)
    data = [int(c) for c in c1.text_input("Data bits", "1101011011") if c in "01"]
    method = c2.selectbox("Method", ["Even parity", "Internet checksum", "CRC", "Hamming(7,4)"])
    poly = None
    if method == "CRC":
        pk = st.selectbox("Polynomial", list(CRCS)); poly = st.text_input("Generator bits", CRCS[pk] or "10011")
    if not data: return
    cw = encode(method, data, poly)
    st.code("Codeword: " + "".join(map(str, cw)))
    k = st.slider("Random bit errors to inject", 0, 8, 1)
    flips = st.text_input("...or exact positions to flip (0-based, comma-separated)", "")
    if st.button("Transmit over noisy channel"):
        rx = list(cw)
        pos = [int(x) for x in flips.split(",") if x.strip().isdigit() and int(x) < len(cw)] or random.sample(range(len(cw)), min(k, len(cw)))
        for p in pos: rx[p] ^= 1
        ok, fixed = check(method, rx, poly)
        st.code("Received: " + "".join(map(str, rx)) + f"\nFlipped : {sorted(pos)}")
        if method == "Hamming(7,4)":
            st.success("Corrected" if hamming_data(fixed) == hamming_data(cw) else "Miscorrected (multi-bit error)") if not ok else st.info("No error detected" + (" (but data may be wrong)" if rx != cw else ""))
        elif ok: (st.error("UNDETECTED error!") if rx != cw else st.success("No error"))
        else: st.warning("Error DETECTED - frame discarded / retransmission requested")
    st.subheader("Monte-Carlo comparison")
    n = st.slider("Trials per cell", 100, 2000, 400)
    if st.button("Run detection-rate experiment"):
        meths = {"Parity": ("Even parity", None), "Checksum": ("Internet checksum", None),
                 "CRC-8": ("CRC", CRCS["CRC-8 (x^8+x^2+x+1)"]), "CRC-16": ("CRC", CRCS["CRC-16-CCITT"]), "CRC-32": ("CRC", CRCS["CRC-32"])}
        rows = []
        for name, (m, p) in meths.items():
            row = {"Method": name}
            for kk in (1, 2, 3, 5):
                det = 0
                for _ in range(n):
                    d0 = [random.randint(0, 1) for _ in range(64)]; c0 = encode(m, d0, p); r = list(c0)
                    for q in random.sample(range(len(c0)), kk): r[q] ^= 1
                    det += (not check(m, r, p)[0])
                row[f"{kk}-bit errors"] = f"{100*det/n:.1f}%"
            rows.append(row)
        st.dataframe(pd.DataFrame(rows).set_index("Method"))
        st.caption("Parity misses every even number of flips; longer CRCs catch almost everything.")


def page_protocol_lab():
    st.header("Lab 3 - Protocol Configuration")
    t1, t2, t3, t4 = st.tabs(["Subnet calculator", "Client-server sockets", "Config generator", "Connectivity troubleshooter"])
    with t1:
        c1, c2 = st.columns(2)
        cidr = c1.text_input("IPv4 / CIDR", "192.168.10.77/26")
        try:
            i = ipaddress.ip_interface(cidr); n = i.network
            st.dataframe(pd.DataFrame({"Field": ["Network", "Mask", "Wildcard", "Broadcast", "First host", "Last host", "Usable hosts", "Private?"],
                                       "Value": [n.network_address, n.netmask, n.hostmask, n.broadcast_address, n[1], n[-2], n.num_addresses - 2, i.ip.is_private]}).astype(str))
        except ValueError as e: st.error(e)
        new_p = c2.slider("Split into /", 1, 30, 28)
        try:
            if new_p > n.prefixlen: st.dataframe(pd.DataFrame({"Subnets": [str(s) for s in list(n.subnets(new_prefix=new_p))[:32]]}))
        except Exception: pass
    with t2:
        msgs = [m for m in st.text_area("Messages (one per line)", "hello server\nnetworks are fun").splitlines() if m]
        proto = st.radio("Transport", ["TCP", "UDP"], horizontal=True)
        loss = st.slider("Simulated packet loss (UDP)", 0.0, 0.9, 0.4) if proto == "UDP" else 0
        ret = st.slider("Retries (application-level)", 0, 5, 2) if proto == "UDP" else 0
        if st.button("Run localhost client-server exchange"):
            for line in (tcp_demo(msgs) if proto == "TCP" else udp_demo(msgs, loss, ret)): st.text(line)
    with t3:
        kind = st.selectbox("Template", ["VLAN + trunk", "Static route", "DHCP pool", "NAT overload", "Extended ACL", "OSPF"])
        if kind == "VLAN + trunk":
            v, nm = st.number_input("VLAN ID", 2, 4094, 20), st.text_input("Name", "STAFF")
            st.code(f"vlan {v}\n name {nm}\ninterface range fa0/1-10\n switchport mode access\n switchport access vlan {v}\ninterface gi0/1\n switchport mode trunk")
        elif kind == "Static route":
            st.code("ip route 10.2.0.0 255.255.0.0 192.168.1.2 ! destination, mask, next-hop")
        elif kind == "DHCP pool":
            net = st.text_input("Network", "192.168.20.0/24"); nw = ipaddress.ip_network(net, strict=False)
            st.code(f"ip dhcp excluded-address {nw[1]} {nw[9]}\nip dhcp pool LAN20\n network {nw.network_address} {nw.netmask}\n default-router {nw[1]}\n dns-server 8.8.8.8")
        elif kind == "NAT overload":
            st.code("access-list 1 permit 192.168.0.0 0.0.255.255\nip nat inside source list 1 interface gi0/1 overload\ninterface gi0/0\n ip nat inside\ninterface gi0/1\n ip nat outside")
        elif kind == "Extended ACL":
            st.code("ip access-list extended GUEST-IN\n deny ip 192.168.50.0 0.0.0.255 192.168.10.0 0.0.0.255\n permit tcp any any eq 80\n permit tcp any any eq 443\n permit udp any any eq 53\n deny ip any any log\ninterface gi0/0.50\n ip access-group GUEST-IN in")
        else:
            st.code("router ospf 1\n network 192.168.10.0 0.0.0.255 area 0\n network 10.0.0.0 0.0.0.3 area 0\n passive-interface gi0/0")
    with t4:
        c1, c2 = st.columns(2)
        a, b = c1.text_input("Host A  IP/prefix", "192.168.1.10/24"), c2.text_input("Host B  IP/prefix", "192.168.2.20/24")
        gw = st.text_input("Host A default gateway (blank if none)", "192.168.1.1")
        try:
            A, B = ipaddress.ip_interface(a), ipaddress.ip_interface(b)
            if B.ip in A.network: st.success("Same subnet: A uses ARP and sends frames directly (switch only).")
            elif not gw: st.error("Different subnets and no default gateway: A cannot reach B.")
            elif ipaddress.ip_address(gw) not in A.network: st.error("Gateway is not inside A's subnet - misconfiguration.")
            else: st.info("Different subnets: A ARPs for the gateway; the router must have a route to B's network and B needs a return route.")
        except ValueError as e: st.error(e)


def page_designer():
    st.header(f"Network Design Studio - {len(PROJECTS)} Projects")
    st.sidebar.subheader("Project finder")
    sector = st.sidebar.selectbox("Sector", ["All"] + SECTORS)
    variant = st.sidebar.selectbox("Deployment variant", ["All"] + VARIANT_LABELS)
    q = st.sidebar.text_input("Search by name", "")
    opts = [x for x in PROJECTS if (sector == "All" or x["sector"] == sector)
            and (variant == "All" or x["variant"] == variant) and q.lower() in x["name"].lower()]
    if not opts:
        st.info("No project matches the current filters - adjust the sector, variant or search text in the sidebar.")
        return
    p = st.sidebar.selectbox(f"Project ({len(opts)} match)", opts, format_func=lambda x: f"{x['id']:03d}. {x['name']}")
    pid = p["id"]
    st.caption(f"Project {pid:03d} of {len(PROJECTS)}  |  Sector: {p['sector']}  |  Variant: {p['variant']}")
    st.caption("Defaults come from the selected project - change any parameter below and the whole design regenerates.")
    with st.expander("Design parameters", expanded=True):
        c = st.columns(4)
        d = {"name": p["name"]}
        d["clients"] = c[0].number_input("Client nodes", 1, 1000, p["clients"], key=f"cl{pid}")
        d["switches"] = c[1].number_input("Switches", 1, 40, p["switches"], key=f"sw{pid}")
        d["routers"] = c[2].number_input("Routers", 1, 8, p["routers"], key=f"rt{pid}")
        d["servers"] = c[3].number_input("Servers", 0, 100, p["servers"], key=f"sv{pid}")
        c = st.columns(4)
        d["printers"] = c[0].number_input("Printers", 0, 50, p["printers"], key=f"pr{pid}")
        d["aps"] = c[1].number_input("Wi-Fi APs", 0, 50, p["aps"], key=f"ap{pid}")
        d["vlans"] = c[2].number_input("User VLANs", 1, 10, p["vlans"], key=f"vl{pid}")
        d["ports"] = c[3].selectbox("Ports per switch", [8, 16, 24, 48], index=2, key=f"po{pid}")
        c = st.columns(4)
        d["topology"] = c[0].selectbox("Topology", ["Star / Tree", "Ring", "Dual-homed (redundant)"], index=["Star / Tree", "Ring", "Dual-homed (redundant)"].index(p["topology"]), key=f"to{pid}")
        d["firewall"] = c[1].checkbox("Dedicated firewall", p["firewall"], key=f"fw{pid}")
        d["dmz"] = c[2].checkbox("DMZ subnet", p["dmz"], key=f"dm{pid}")
        d["security"] = c[3].selectbox("Security profile", list(SECURITY_LEVELS), index=list(SECURITY_LEVELS).index(p["security"]), key=f"se{pid}")
        c = st.columns(4)
        d["base"] = c[0].text_input("Base network", "10.10.0.0/16", key=f"ba{pid}")
        d["uplink"] = c[1].selectbox("Uplink speed (Gbps)", [0.1, 1, 10, 40], index=[0.1, 1, 10, 40].index(p.get("uplink", 1)), key=f"up{pid}")
        d["mbps"] = c[2].number_input("Avg Mbps per client", 0.1, 1000.0, 5.0, key=f"mb{pid}")
        d["wan"] = c[3].selectbox("WAN type", ["DHCP (ISP)", "Static IP"], key=f"wa{pid}")
        d["services"] = st.multiselect("Protocols / services", list(SERVICES), [s for s in p["services"] if s in SERVICES], key=f"ms{pid}")
    st.session_state["design_params"] = {k: d[k] for k in ("clients", "switches", "routers", "servers", "printers", "aps", "vlans", "ports", "topology", "firewall", "dmz", "security", "base", "uplink", "mbps", "wan", "services")}
    try:
        df = ip_plan(d)
    except ValueError as e:
        st.error(str(e)); return
    warns = validate(d, df)
    G, agg = build_graph(d)
    custom = st.session_state.setdefault("custom_icons", {})
    with st.sidebar.expander("Device images (optional)"):
        st.caption("Built-in realistic device images are used by default. Upload a photo/PNG to replace any of them.")
        for k_, label in ICON_KINDS.items():
            up = st.file_uploader(label, type=["png", "jpg", "jpeg", "webp"], key=f"icon_{k_}")
            if up is not None: custom[k_] = up.getvalue()
            else: custom.pop(k_, None)
    fig = draw_graph(G, custom)
    tabs = st.tabs(["Topology", "IP plan", "Configs", "BOM & capacity", "Documentation", "Security", "Export"])
    with tabs[0]:
        st.pyplot(fig)
        if agg: st.caption("Endpoints are aggregated per switch for readability (more than 30 devices).")
        for w in warns: st.warning(w)
        if not warns: st.success("No design warnings.")
    with tabs[1]: st.dataframe(df, use_container_width=True)
    cfgs = {"router_R1.txt": gen_router(d, df), "switches.txt": gen_switch(d, df), "server_linux.txt": gen_server(d, df)}
    with tabs[2]:
        for fn, txt in cfgs.items():
            st.subheader(fn); st.code(txt, language="bash")
    need, have, demand, uplink = capacity(d)
    with tabs[3]:
        cables = d["clients"] + d["servers"] + d["printers"] + d["aps"] + d["routers"] + 2 * (d["switches"] - 1)
        bom = pd.DataFrame([["Layer-3 router", d["routers"], "Inter-VLAN routing, NAT, WAN"],
                            ["Managed switch", d["switches"], f"{d['ports']}-port, VLAN/STP capable"],
                            ["Firewall", int(d["firewall"]), "Stateful, DMZ capable"], ["Servers", d["servers"], ", ".join(d["services"][:4])],
                            ["Printers", d["printers"], "Network printers in own VLAN"], ["Access points", d["aps"], "PoE, WPA3"],
                            ["Patch cables / drops (Cat6)", cables, "Add 10% spare"], ["UPS", max(1, d["switches"] // 2), "Protect core gear"]],
                           columns=["Item", "Qty", "Notes"])
        st.dataframe(bom, use_container_width=True)
        m = st.columns(3)
        m[0].metric("Ports needed / available", f"{need} / {have}")
        m[1].metric("Peak demand (Mbps)", f"{demand:.0f}")
        m[2].metric("Oversubscription", f"{demand/uplink:.2f}:1")
    doc = build_doc(d, df, warns)
    with tabs[4]: st.markdown(doc)
    with tabs[5]:
        for lvl in SECURITY_LEVELS:
            st.markdown(f"**{lvl}**" + (" (selected)" if lvl == d["security"] else ""))
            for m_ in SECURITY_LEVELS[lvl]: st.markdown(f"- {m_}")
    with tabs[6]:
        buf = io.BytesIO(); png = io.BytesIO(); fig.savefig(png, format="png", dpi=150)
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("design_report.md", doc); z.writestr("ip_plan.csv", df.to_csv(index=False))
            z.writestr("parameters.json", json.dumps(d, indent=2)); z.writestr("topology.png", png.getvalue())
            for fn, txt in cfgs.items(): z.writestr("configs/" + fn, txt)
        st.download_button("Download full project package (.zip)", buf.getvalue(), f"project_{pid:03d}.zip", "application/zip")
        st.download_button("Download report (.md)", doc, f"project_{pid:03d}_report.md")
    plt.close("all")


def page_reference():
    st.header("Protocol & Security Reference")
    st.dataframe(pd.DataFrame(CORE_PROTOCOLS, columns=["Protocol", "Layer", "Port", "Purpose", "Security note"]), use_container_width=True)
    st.dataframe(pd.DataFrame([(k, *v) for k, v in SERVICES.items()], columns=["Service", "Layer", "Port", "Purpose", "Security note"]), use_container_width=True)
    st.subheader("Security profiles")
    for k, v in SECURITY_LEVELS.items():
        with st.expander(k):
            for m in v: st.markdown(f"- {m}")
    st.subheader(f"All {len(PROJECTS)} projects")
    sec = st.selectbox("Filter by sector", ["All"] + SECTORS, key="ref_sector")
    rows = [{k: (", ".join(v) if isinstance(v, list) else v) for k, v in x.items()} for x in PROJECTS if sec == "All" or x["sector"] == sec]
    st.dataframe(pd.DataFrame(rows), use_container_width=True)


PAGES = {
    "Design Studio (500 projects)": page_designer,
    "Lab 1: Data transmission": page_data_transmission,
    "Lab 2: Error detection": page_error_detection,
    "Lab 3: Protocol configuration": page_protocol_lab,
    "Reference & project list": page_reference,
}
