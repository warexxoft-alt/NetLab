"""50 hands-on projects (5 categories x 10) - every one is a working simulation, calculation or generator.

Reconciliation note: the original 'Network Lab Simulator - 50 Hands-on Projects' implemented about 15 of its 50 projects;
the rest printed a placeholder line. All 50 are implemented here, driven by the shared network-design parameters.
"""
import binascii
import heapq
import ipaddress
import json
import math
import struct
import threading
import zlib
from datetime import datetime

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
import pandas as pd
import streamlit as st

from .design import build_doc, build_graph, capacity, gen_router, gen_server, gen_switch, ip_plan, validate
from .icons import draw_graph
from .knowledge import SECURITY_LEVELS, SERVICES
from .simulations import CRCS, check, encode

CATEGORIES = {
    "1. Data Transmission": ["1.1 Stop-and-Wait ARQ", "1.2 Go-Back-N", "1.3 Selective Repeat", "1.4 TCP vs UDP throughput", "1.5 Fragmentation and reassembly",
                             "1.6 Jitter and delay", "1.7 Bandwidth throttling", "1.8 Loss and retransmission", "1.9 Flow-control window", "1.10 Slow start"],
    "2. Protocol Configuration": ["2.1 DHCP lease process", "2.2 DNS resolution", "2.3 Static routing", "2.4 OSPF", "2.5 RIP", "2.6 VLAN configuration",
                                  "2.7 Inter-VLAN routing", "2.8 NAT / PAT", "2.9 HTTP server (live)", "2.10 FTP session"],
    "3. Error Detection": ["3.1 Parity", "3.2 Internet checksum", "3.3 CRC-32", "3.4 Hamming(7,4)", "3.5 Single-bit detection", "3.6 Burst errors and CRC",
                           "3.7 Parity vs checksum vs CRC", "3.8 Error-injection pipeline", "3.9 UDP checksum", "3.10 Ethernet FCS"],
    "4. Network Setup": ["4.1 Star LAN", "4.2 Client-server network", "4.3 VLSM exercise", "4.4 IP allocation plan", "4.5 Wireless LAN design",
                         "4.6 Multi-floor office", "4.7 Campus core-distribution-access", "4.8 Interconnect two LANs", "4.9 DMZ with firewall", "4.10 Redundancy with STP"],
    "5. Security & Documentation": ["5.1 Security policy", "5.2 Router ACL", "5.3 Firewall ruleset", "5.4 VLAN segmentation", "5.5 Site-to-site VPN",
                                    "5.6 Protocol and IP documentation", "5.7 Security-zone diagram", "5.8 Risk assessment", "5.9 Incident response plan", "5.10 Compliance report"],
}
# project -> platform lab (from the platform's original 50-project map)
PROJECT_LAB = {"1.1": "L14", "1.2": "L14", "1.3": "L14", "1.4": "L11", "1.5": "L24", "1.6": "L28", "1.7": "L01", "1.8": "L14", "1.9": "L37", "1.10": "L11", "2.1": "L35", "2.2": "L25", "2.3": "L32", "2.4": "L34", "2.5": "L33", "2.6": "L31", "2.7": "L31", "2.8": "L12", "2.9": "L26", "2.10": "L38", "3.1": "L07", "3.2": "L07", "3.3": "L13", "3.4": "L13", "3.5": "L07", "3.6": "L13", "3.7": "L07", "3.8": "L07", "3.9": "L09", "3.10": "L09", "4.1": "L29", "4.2": "L38", "4.3": "L12", "4.4": "L12", "4.5": "L29", "4.6": "L29", "4.7": "L29", "4.8": "L32", "4.9": "L21", "4.10": "L31", "5.1": "L40", "5.2": "L35", "5.3": "L21", "5.4": "L31", "5.5": "L29", "5.6": "L29", "5.7": "L29", "5.8": "L30", "5.9": "L30", "5.10": "L22"}
DEFAULT_PARAMS = dict(clients=40, switches=3, routers=1, servers=3, printers=2, aps=4, vlans=3, ports=24, topology="Star / Tree", firewall=True, dmz=False,
                      security="Standard", base="10.20.0.0/16", uplink=1, mbps=5.0, wan="DHCP (ISP)", services=["DHCP", "DNS", "NAT", "NTP", "SSH", "Syslog"])


# ---------------------------------------------------------------------------------------------------- small helpers
def _rng(seed):
    return np.random.default_rng(int(seed))


def _tbl(rows, cols):
    st.dataframe(pd.DataFrame(rows, columns=cols), hide_index=True, use_container_width=True)


def _bits(label, default, key):
    return "".join(c for c in st.text_input(label, default, key=key) if c in "01")


def _fold(words):
    s = sum(words)
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return s


def inet_checksum(data: bytes) -> int:
    data = data + b"\x00" if len(data) % 2 else data
    return (~_fold(struct.unpack("!%dH" % (len(data) // 2), data))) & 0xFFFF


def _design(P):
    d = dict(P); d["name"] = "Hands-on design"
    return d, ip_plan(d)


# ---------------------------------------------------------------------------------------------------- simulators
def stop_and_wait(n, p_data, p_ack, seed, max_tries=50):
    rng, log, tx, dup = _rng(seed), [], 0, 0
    for i in range(n):
        seq, delivered = i % 2, False
        for t in range(max_tries):
            tx += 1; log.append(f"S: send seq={seq} (frame {i+1}) try {t+1}")
            if rng.random() < p_data:
                log.append("   X data lost -> timeout"); continue
            if delivered:
                dup += 1; log.append("   R: duplicate discarded, ACK repeated")
            else:
                delivered = True; log.append(f"   R: deliver frame {i+1}, ACK {seq}")
            if rng.random() < p_ack:
                log.append("   X ACK lost -> timeout"); continue
            log.append("   S: ACK received"); break
    return log, tx, dup


def window_arq(n, window, p, mode, seed):
    """Round-based Go-Back-N / Selective Repeat model (cumulative ACK for GBN, per-frame ACK for SR)."""
    rng, base, tx, rnd, log = _rng(seed), 0, 0, 0, []
    acked = [False] * n
    while base < n and rnd < 5000:
        rnd += 1
        win = list(range(base, min(base + window, n)))
        send = win if mode == "Go-Back-N" else [i for i in win if not acked[i]]
        tx += len(send); lost = [i for i in send if rng.random() < p]
        log.append(f"round {rnd}: send {send} lost {lost}")
        if mode == "Go-Back-N":
            base = min(lost) if lost else win[-1] + 1
        else:
            for i in send:
                if i not in lost: acked[i] = True
            while base < n and acked[base]: base += 1
    return log, tx, rnd


def fragments(total, mtu, hdr=20):
    payload, maxp, off, out = total - hdr, ((mtu - hdr) // 8) * 8, 0, []
    while payload > 0:
        n = min(maxp, payload); out.append((off // 8, n, n + hdr, int(payload > n))); off += n; payload -= n
    return out


def slow_start(rounds, ssthresh, loss_rounds):
    cwnd, rows = 1, []
    for r in range(rounds):
        rows.append((r, cwnd, ssthresh))
        if r in loss_rounds: ssthresh, cwnd = max(cwnd // 2, 2), 1
        elif cwnd < ssthresh: cwnd = min(cwnd * 2, ssthresh)
        else: cwnd += 1
    return rows


def dijkstra(edges, src):
    adj = {}
    for a, b, w in edges: adj.setdefault(a, []).append((b, w)); adj.setdefault(b, []).append((a, w))
    dist, prev, pq = {src: 0}, {}, [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e18): continue
        for v, w in adj.get(u, []):
            if d + w < dist.get(v, 1e18): dist[v], prev[v] = d + w, u; heapq.heappush(pq, (d + w, v))
    return dist, prev


def _path(prev, dst):
    out = [dst]
    while out[-1] in prev: out.append(prev[out[-1]])
    return " -> ".join(reversed(out))


def rip_rounds(edges, split_horizon, failed=None, state=None, limit=40):
    INF = 16
    nodes = sorted({x for e in edges for x in e[:2]})
    live = [e for e in edges if (e[0], e[1]) != failed and (e[1], e[0]) != failed]
    nb = {n: [] for n in nodes}
    for a, b, _ in live: nb[a].append(b); nb[b].append(a)
    dist = state[0] if state else {x: {y: (0 if x == y else INF) for y in nodes} for x in nodes}
    nh = state[1] if state else {x: {y: None for y in nodes} for x in nodes}
    hist = []
    for r in range(1, limit + 1):
        nd, nn, changed = {x: {} for x in nodes}, {x: {} for x in nodes}, False
        for x in nodes:
            for y in nodes:
                if x == y: nd[x][y], nn[x][y] = 0, None; continue
                best, bn = INF, None
                for v in nb[x]:
                    adv = INF if (split_horizon and nh[v][y] == x) else dist[v][y]
                    c = min(INF, adv + 1)
                    if c < best: best, bn = c, v
                if nh[x][y] in nb[x] and dist[x][y] < INF and best >= dist[x][y] and nh[x][y] is not None:
                    c = min(INF, dist[nh[x][y]][y] + 1)           # keep following the current next hop (RIP trusts its next hop)
                    if split_horizon and nh[nh[x][y]][y] == x: c = INF
                    best, bn = (c, nh[x][y]) if c >= best else (best, bn)
                nd[x][y], nn[x][y] = best, (bn if best < INF else None)
                changed |= (best != dist[x][y])
        dist, nh = nd, nn
        hist.append((r, {x: dist[x][nodes[-1]] for x in nodes}))
        if not changed: break
    return dist, nh, hist


def stp(G, priorities, failed=None, cost=4):
    H = nx.Graph(G); 
    if failed and H.has_edge(*failed): H.remove_edge(*failed)
    bid = {n: (priorities.get(n, 32768), int(n[2:])) for n in H.nodes}
    root = min(bid, key=bid.get)
    dist, prev = {root: 0}, {}
    pq = [(0, bid[root], root)]
    while pq:
        d, _, u = heapq.heappop(pq)
        if d > dist[u]: continue
        for v in sorted(H[u], key=lambda z: bid[z]):
            if d + cost < dist.get(v, 1e9) or (d + cost == dist.get(v, 1e9) and bid[u] < bid[prev[v]]):
                dist[v], prev[v] = d + cost, u; heapq.heappush(pq, (d + cost, bid[v], v))
    blocked = []
    for u, v in H.edges:
        if (prev.get(v) == u) or (prev.get(u) == v): continue        # root-port link of one end -> forwarding
        blocked.append((u, v))
    return root, dist, blocked, bid


def vlsm(reqs, parent):
    base, rows, cursor = ipaddress.ip_network(parent, strict=False), [], None
    cursor = int(base.network_address)
    for name, h in sorted(reqs, key=lambda x: -x[1]):
        bits = max(2, math.ceil(math.log2(h + 2))); size = 2 ** bits
        cursor = (cursor + size - 1) // size * size
        net = ipaddress.ip_network((cursor, 32 - bits)); cursor += size
        if not net.subnet_of(base): raise ValueError("parent block too small")
        rows.append((name, h, str(net), net.num_addresses - 2, net.num_addresses - 2 - h))
    return rows


def eval_rules(rules, pkt):
    """First-match evaluation with implicit deny. rule = (action, proto, src_cidr, dst_cidr, dport)."""
    for i, (act, proto, src, dst, dport) in enumerate(rules, 1):
        if proto not in ("ip", pkt["proto"]): continue
        if ipaddress.ip_address(pkt["src"]) not in ipaddress.ip_network(src): continue
        if ipaddress.ip_address(pkt["dst"]) not in ipaddress.ip_network(dst): continue
        if dport not in ("any", str(pkt["dport"])): continue
        return act, i
    return "deny", 0


# ---------------------------------------------------------------------------------------------------- 1. data transmission
def p_1_1(P, seed):
    n = st.slider("Frames", 3, 30, 8); pd_, pa = st.slider("Data-frame loss", 0.0, 0.6, 0.2), st.slider("ACK loss", 0.0, 0.6, 0.1)
    log, tx, dup = stop_and_wait(n, pd_, pa, seed)
    st.code("\n".join(log)); c = st.columns(3)
    c[0].metric("Transmissions", tx); c[1].metric("Efficiency (frames/tx)", f"{n/tx:.1%}"); c[2].metric("Duplicates discarded", dup)
    st.caption(f"Analytic expectation 1/((1-p_d)(1-p_a)) = {1/((1-pd_)*(1-pa)):.2f} transmissions per frame. The alternating sequence bit is what lets the receiver discard duplicates.")


def _arq_page(mode, seed, fixed_window=None):
    n = st.slider("Frames", 5, 60, 20); w = fixed_window or st.slider("Window", 1, 16, 4); p = st.slider("Frame loss", 0.0, 0.5, 0.15)
    log, tx, rnd = window_arq(n, w, p, mode, seed)
    st.code("\n".join(log[:25]) + ("\n..." if len(log) > 25 else ""))
    rows = [(m, *window_arq(n, w, p, m, seed)[1:]) for m in ("Go-Back-N", "Selective Repeat")]
    _tbl([(m, t, r, f"{n/t:.1%}") for m, t, r in rows], ["Protocol", "Transmissions", "Rounds", "Efficiency"])
    st.caption("Round-based model: GBN resends the whole window from the first loss; SR resends only the lost frames.")


def p_1_2(P, seed): _arq_page("Go-Back-N", seed)
def p_1_3(P, seed): _arq_page("Selective Repeat", seed)


def p_1_4(P, seed):
    c = st.columns(5); link = c[0].number_input("Link Mb/s", 1.0, 10000.0, 100.0); rtt = c[1].number_input("RTT ms", 1.0, 1000.0, 40.0)
    loss = c[2].number_input("Loss", 0.0, 0.5, 0.01, format="%.4f"); mss = c[3].number_input("MSS bytes", 200, 9000, 1460); win = c[4].number_input("Window bytes", 1000, 10_000_000, 262144)
    mathis = (mss * 8 / (rtt / 1000)) * 1.22 / math.sqrt(loss) / 1e6 if loss > 0 else float("inf")
    tcp = min(link * mss / (mss + 40), win * 8 / (rtt / 1000) / 1e6, mathis)
    udp = link * (1 - loss) * 1200 / (1200 + 28)
    _tbl([("TCP (window / Mathis / link limited)", round(tcp, 2)), ("UDP goodput (1200 B datagrams, no recovery)", round(udp, 2))], ["Flow", "Goodput Mb/s"])
    st.caption("Mathis et al. approximation BW = (MSS/RTT) x 1.22/sqrt(p) is a steady-state teaching bound, not a prediction for every TCP variant.")


def p_1_5(P, seed):
    total = st.number_input("IP packet length (bytes)", 100, 65535, 4000); mtu = st.number_input("Link MTU", 68, 9000, 1500); loss = st.slider("Per-fragment loss", 0.0, 0.3, 0.05)
    fr = fragments(int(total), int(mtu)); _tbl([(i + 1, *f) for i, f in enumerate(fr)], ["#", "Offset (8-byte units)", "Payload", "Total length", "MF"])
    ok = sorted(fr)[0][0] == 0 and fr[-1][3] == 0 and sum(f[1] for f in fr) == total - 20
    st.success("Reassembly check passed: contiguous, last fragment has MF=0.") if ok else st.error("Reassembly check failed")
    st.metric("P(datagram delivered)", f"{(1-loss)**len(fr):.1%}"); st.caption("Loss of any one fragment loses the datagram: s^f. IPv6 routers never fragment.")


def p_1_6(P, seed):
    n = st.slider("Packets", 50, 500, 200); base = st.slider("Base delay ms", 5, 200, 40); scale = st.slider("Queueing scale ms", 0.5, 30.0, 5.0)
    d = base + _rng(seed).gamma(2.0, scale, n); J, js = 0.0, []
    for a, b in zip(d, d[1:]): J += (abs(b - a) - J) / 16; js.append(J)
    k = st.slider("Playout margin (std devs)", 0.0, 5.0, 2.0); play = d.mean() + k * d.std(); late = float((d > play).mean())
    fig, ax = plt.subplots(figsize=(8, 3)); ax.plot(d, lw=.8, label="delay"); ax.plot(js, label="RFC 3550 jitter"); ax.axhline(play, color="r", ls="--", label="playout delay"); ax.legend(); st.pyplot(fig); plt.close(fig)
    c = st.columns(3); c[0].metric("Mean delay", f"{d.mean():.1f} ms"); c[1].metric("Final jitter", f"{js[-1]:.2f} ms"); c[2].metric("Late packets", f"{late:.1%}")


def p_1_7(P, seed):
    size = st.number_input("File (MB, decimal)", 0.1, 10000.0, 100.0); rates = [1, 2, 5, 10, 20, 50, 100, 1000]; cap = st.slider("Throttle Mb/s", 1, 1000, 20)
    _tbl([(r, round(size * 8 / r, 1), "<- throttle" if r == cap else "") for r in rates], ["Rate Mb/s", "Seconds", ""])
    bucket = st.slider("Token-bucket depth (KB)", 1, 500, 100)
    st.metric("Burst at line rate before throttling (ms, 1 Gb/s line)", f"{bucket*8/1000/(1000-cap)*1000:.2f}" if cap < 1000 else "n/a")


def p_1_8(P, seed):
    p = st.slider("Loss probability", 0.0, 0.8, 0.2); r = st.slider("Max retries", 0, 10, 3); rng = _rng(seed); trials = 5000
    att = [next((a for a in range(1, r + 2) if rng.random() >= p), None) for _ in range(trials)]
    ok = [a for a in att if a]; _tbl([("Expected tx (unbounded) 1/(1-p)", round(1 / (1 - p), 3)), ("Simulated mean tx (delivered)", round(float(np.mean(ok)), 3) if ok else "n/a"),
                                       ("P(delivery) analytic 1-p^(R+1)", round(1 - p ** (r + 1), 4)), ("P(delivery) simulated", round(len(ok) / trials, 4))], ["Quantity", "Value"])


def p_1_9(P, seed):
    link = st.number_input("Link Mb/s", 1.0, 10000.0, 100.0); rtt = st.number_input("RTT ms", 1.0, 500.0, 50.0); bdp = link * 1e6 * rtt / 1000 / 8
    ws = [2 ** k * 1024 for k in range(2, 12)]; fig, ax = plt.subplots(figsize=(7, 3)); ax.semilogx(ws, [min(1, w / bdp) for w in ws], marker="o"); ax.axvline(bdp, ls="--", c="r"); ax.set_ylabel("link utilisation"); ax.set_xlabel("window bytes"); st.pyplot(fig); plt.close(fig)
    st.metric("Bandwidth-delay product", f"{bdp:,.0f} bytes"); st.caption("Utilisation = min(1, W/BDP) in the simple no-loss window model; the receive window must reach the BDP to fill the pipe.")


def p_1_10(P, seed):
    rounds = st.slider("RTT rounds", 5, 40, 20); ss = st.slider("Initial ssthresh (segments)", 4, 64, 16); lr = {int(x) for x in st.text_input("Timeout-loss rounds (comma separated)", "10").split(",") if x.strip().isdigit()}
    rows = slow_start(rounds, ss, lr); df = pd.DataFrame(rows, columns=["round", "cwnd", "ssthresh"]); st.line_chart(df.set_index("round")); st.caption("Tahoe-style: exponential growth below ssthresh, +1 per RTT above it, cwnd=1 and ssthresh=cwnd/2 on timeout.")


# ---------------------------------------------------------------------------------------------------- 2. protocol configuration
def p_2_1(P, seed):
    d, df = _design(P); u = df[df["Name"].str.startswith("Users")].iloc[0]; net = ipaddress.ip_network(u["Subnet"])
    n = st.slider("Clients requesting a lease", 1, 300, 20); hrs = st.slider("Lease time (hours)", 1, 72, 8); rng = _rng(seed)
    pool = list(net.hosts())[9:]; rows = [(f"02:00:00:{rng.integers(0,255):02x}:{rng.integers(0,255):02x}:{i:02x}", str(pool[i]) if i < len(pool) else "NO LEASE (pool exhausted)", f"{hrs} h") for i in range(n)]
    _tbl(rows[:40], ["Client MAC", "Leased IP", "Lease"]); st.write(f"Pool {pool[0]} - {pool[-1]} ({len(pool)} addresses), gateway {u['Gateway']}")
    st.code(f"1 DISCOVER  client 0.0.0.0 -> 255.255.255.255 (xid 0x{int(rng.integers(1,2**31)):08x})\n2 OFFER     server -> client: {rows[0][1]} mask {u['Mask']} gw {u['Gateway']}\n3 REQUEST   client -> broadcast: accept {rows[0][1]}\n4 ACK       server -> client: lease {hrs} h (T1 {hrs//2} h, T2 {hrs*7//8} h)")
    st.error("Pool exhausted - enlarge the subnet or shorten leases.") if n > len(pool) else st.success("All clients received leases.")


def p_2_2(P, seed):
    zone = {f"srv{i+1}.lab.local": f"{P['base'].split('/')[0].rsplit('.',2)[0]}.{i+1}.10" for i in range(max(P["servers"], 1))}; zone["www.lab.local"] = list(zone.values())[0]
    q = st.selectbox("Query", list(zone) + ["missing.lab.local"]); ttl = st.slider("TTL (s)", 5, 600, 60); cache = st.session_state.setdefault("ho_dns_cache", {})
    now = len(st.session_state.setdefault("ho_dns_clock", [])); st.session_state["ho_dns_clock"].append(1)
    if q in cache and now - cache[q][1] < 3:
        st.success(f"Cache hit: {q} A {cache[q][0]} (stub resolver, no network traffic)")
    else:
        steps = [f"stub -> recursive resolver: A? {q}", "resolver -> root: A? (referral to .local)", "resolver -> .local TLD: referral to lab.local", f"resolver -> lab.local authoritative: A? {q}"]
        if q in zone: steps.append(f"authoritative -> resolver: {q} A {zone[q]} TTL {ttl}"); cache[q] = (zone[q], now)
        else: steps.append("authoritative -> resolver: NXDOMAIN")
        st.code("\n".join(steps))
    st.caption("Press the page's rerun (change the query) twice to see the cache answer. Zone contents come from your server count.")
    _tbl([(k, "A", v) for k, v in zone.items()], ["Name", "Type", "Address"])


def _chain(n):
    lans = {i: ipaddress.ip_network(f"192.168.{10*i}.0/24") for i in range(1, n + 1)}
    tables = {}
    for i in range(1, n + 1):
        t = [(lans[i], "connected")] + [(ipaddress.ip_network(f"10.0.{k}.0/30"), "connected") for k in (i - 1, i) if 1 <= k < n]
        for j in range(1, n + 1):
            if j > i: t.append((lans[j], f"10.0.{i}.2"))
            elif j < i: t.append((lans[j], f"10.0.{i-1}.1"))
        tables[i] = t
    return lans, tables


def _lookup(table, ip):
    m = [(net, nh) for net, nh in table if ipaddress.ip_address(ip) in net]
    return max(m, key=lambda x: x[0].prefixlen) if m else None


def p_2_3(P, seed, n=None):
    n = n or st.slider("Routers in chain", 2, 6, max(2, P["routers"])); lans, tables = _chain(n)
    drop = st.checkbox("Remove the return route on the last router (fault)"); 
    if drop: tables[n] = [(a, b) for a, b in tables[n] if not (a == lans[1])]
    for i in range(1, n + 1): st.code(f"! R{i}\n" + "\n".join(f"ip route {a.network_address} {a.netmask} {b}" for a, b in tables[i] if b != "connected"))
    src, dst = str(lans[1][10]), str(lans[n][10]); path, cur, ok = [], 1, True
    while True:
        e = _lookup(tables[cur], dst); path.append(f"R{cur}")
        if not e: ok = False; break
        if e[1] == "connected": break
        cur += 1
    back, cur, ok2 = [], n, ok
    while ok2:
        e = _lookup(tables[cur], src); back.append(f"R{cur}")
        if not e: ok2 = False; break
        if e[1] == "connected": break
        cur -= 1
    st.write(f"Echo request {src} -> {dst}: {' -> '.join(path)} {'delivered' if ok else 'DROPPED (no route)'}")
    st.write(f"Echo reply  {dst} -> {src}: {' -> '.join(back) if ok else '-'} {'delivered' if ok2 else 'DROPPED (no return route)'}")
    (st.success if ok and ok2 else st.error)("Ping succeeds" if ok and ok2 else "Ping fails - a working forward route is not enough")


def _edges_input(default):
    txt = st.text_area("Links (A-B:cost per line)", default); out = []
    for line in txt.splitlines():
        try: ab, c = line.split(":"); a, b = ab.split("-"); out.append((a.strip(), b.strip(), float(c)))
        except ValueError: pass
    return out


EDGES = "R1-R2:10\nR2-R4:10\nR1-R3:5\nR3-R4:30\nR2-R3:5"


def p_2_4(P, seed):
    ed = _edges_input(EDGES); nodes = sorted({x for e in ed for x in e[:2]}); src = st.selectbox("Source router", nodes)
    fail = st.selectbox("Fail a link", ["none"] + [f"{a}-{b}" for a, b, _ in ed]); live = [e for e in ed if f"{e[0]}-{e[1]}" != fail]
    for title, eds in (("Baseline", ed), ("After failure", live)):
        dist, prev = dijkstra(eds, src); st.markdown(f"**{title}**"); _tbl([(n, dist.get(n, "unreachable"), _path(prev, n) if n in dist else "-") for n in nodes], ["To", "Cost", "Path"])
    st.code("router ospf 1\n router-id 1.1.1.1\n network 10.0.0.0 0.255.255.255 area 0\n passive-interface default\n no passive-interface GigabitEthernet0/1\n! cost = reference-bandwidth / interface bandwidth (set with ip ospf cost)")


def p_2_5(P, seed):
    ed = [(a, b, 1) for a, b, _ in _edges_input(EDGES)]; sh = st.checkbox("Split horizon with poisoned reverse", True)
    dist, nh, h0 = rip_rounds(ed, sh); nodes = sorted(dist); st.write(f"Converged in {len(h0)} round(s). Metric 16 = unreachable (max 15 hops).")
    _tbl([(x, *[dist[x][y] for y in nodes]) for x in nodes], ["from \\ to"] + nodes)
    fail = st.selectbox("Fail a link", ["none"] + [f"{a}-{b}" for a, b, _ in ed], key="rip_fail")
    if fail != "none":
        a, b = fail.split("-"); _, _, h1 = rip_rounds(ed, sh, failed=(a, b), state=(dist, nh)); st.write(f"After failing {fail}: {len(h1)} round(s) to settle."); _tbl([(r, str(v)) for r, v in h1[:16]], ["Round", f"Metric to {nodes[-1]} at each router"])
    st.caption("Distance-vector model of RIPv2 (hop count, infinity=16). Without split horizon, count-to-infinity makes the settling time visibly longer.")


def p_2_6(P, seed):
    d, df = _design(P); _tbl(df[["VLAN", "Name", "Subnet", "Gateway", "Hosts needed"]].values.tolist(), ["VLAN", "Name", "Subnet", "Gateway", "Hosts"]); st.code(gen_switch(d, df))


def p_2_7(P, seed):
    d, df = _design(P); names = list(df["Name"]); rows = []
    for a in names:
        row = [a]
        for b in names:
            if a == b: row.append("L2 same VLAN")
            elif P["security"] != "Basic" and a == "Guest-WiFi" and b != "Guest-WiFi": row.append("DENY (ACL)")
            else: row.append("routed via gateway")
        rows.append(row)
    _tbl(rows, ["from \\ to"] + names); st.code(gen_router(d, df))


def p_2_8(P, seed):
    n = st.slider("Inside hosts", 1, 20, 6); ext = ["203.0.113.10:443", "198.51.100.7:80", "203.0.113.10:80"]; pub = st.text_input("Outside (public) address", "192.0.2.1"); rng = _rng(seed); port, rows = 1024, []
    for i in range(n):
        dst = ext[int(rng.integers(0, len(ext)))]; rows.append((f"10.20.1.{i+10}:{40000+int(rng.integers(0,20000))}", f"{pub}:{port}", dst)); port += 1
    _tbl(rows, ["Inside local", "Inside global", "Destination"]); st.caption(f"PAT allows ~{65535-1024:,} concurrent translations per public address per protocol. NAT hides addressing; it is not a firewall.")
    st.code("access-list 1 permit 10.20.0.0 0.0.255.255\nip nat inside source list 1 interface GigabitEthernet0/1 overload")


def http_demo(method, path, body=b""):
    import http.server, urllib.request, urllib.error

    class H(http.server.BaseHTTPRequestHandler):
        def _send(s, code, data, ctype="text/plain"):
            s.send_response(code); s.send_header("Content-Type", ctype); s.send_header("Content-Length", str(len(data))); s.end_headers()
            if s.command != "HEAD": s.wfile.write(data)
        def do_GET(s): s._send(200, b"<h1>CPE451 lab server</h1>", "text/html") if s.path == "/" else (s._send(200, json.dumps({"courses": ["CPE451"]}).encode(), "application/json") if s.path == "/courses" else s._send(404, b"not found"))
        do_HEAD = do_GET
        def do_POST(s): n = int(s.headers.get("Content-Length", 0)); s._send(201, f"received {len(s.rfile.read(n))} bytes".encode())
        def log_message(s, *a): pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        req = urllib.request.Request(f"http://127.0.0.1:{srv.server_port}{path}", data=body or None, method=method)
        try: r = urllib.request.urlopen(req, timeout=3); code, hdr, data = r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e: code, hdr, data = e.code, dict(e.headers), e.read()
    finally:
        srv.shutdown(); srv.server_close()
    return code, hdr, data


def p_2_9(P, seed):
    c = st.columns(2); m = c[0].selectbox("Method", ["GET", "HEAD", "POST"]); path = c[1].selectbox("Path", ["/", "/courses", "/missing"])
    code, hdr, data = http_demo(m, path, b"x" * 10 if m == "POST" else b""); st.code(f"{m} {path} HTTP/1.1  ->  {code}\n" + "\n".join(f"{k}: {v}" for k, v in hdr.items()) + f"\n\n{data.decode()[:200]}")
    st.info("A real server was started on 127.0.0.1 for this request and stopped afterwards. 404 proves the web service answered. For HTTPS add a certificate and redirect port 80 to 443 (TLS 1.2+, HSTS).")


def p_2_10(P, seed):
    fs = {"readme.txt": b"CPE451 FTP lab", "data.csv": b"a,b\n1,2"}; cmds = st.text_area("Commands (one per line)", "USER student\nPASS secret\nPASV\nLIST\nRETR readme.txt\nSTOR upload.txt hello\nLIST\nQUIT"); out, auth = [], False
    for line in cmds.splitlines():
        v, _, arg = line.partition(" "); v = v.upper(); out.append(f"> {line}")
        if v == "USER": out.append("331 Password required")
        elif v == "PASS": auth = arg == "secret"; out.append("230 Logged in" if auth else "530 Login incorrect")
        elif not auth and v != "QUIT": out.append("530 Not logged in")
        elif v == "PASV": out.append("227 Entering Passive Mode (127,0,0,1,195,80)")
        elif v == "LIST": out.append("150 Here comes the listing\n" + "\n".join(f"  {k} {len(x)}B" for k, x in fs.items()) + "\n226 Transfer complete")
        elif v == "RETR": out.append(f"150 Opening data connection\n  [{fs[arg].decode()}]\n226 Complete" if arg in fs else "550 File not found")
        elif v == "STOR": nm, _, body = arg.partition(" "); fs[nm] = body.encode(); out.append("226 Stored")
        elif v == "QUIT": out.append("221 Goodbye")
        else: out.append("502 Command not implemented")
    st.code("\n".join(out)); st.warning("FTP sends credentials and data in clear text - prefer SFTP (SSH) or FTPS in any real deployment.")


# ---------------------------------------------------------------------------------------------------- 3. error detection
def p_3_1(P, seed):
    b = _bits("Data bits", "1011001", "h31"); e, o = encode("Even parity", [int(x) for x in b]), [int(x) for x in b] + [1 - sum(int(x) for x in b) % 2]
    st.write(f"Even parity: `{''.join(map(str, e))}`   Odd parity: `{''.join(map(str, o))}`"); k = st.slider("Bits flipped", 0, 4, 2)
    r = list(e)
    for i in _rng(seed).choice(len(r), min(k, len(r)), replace=False): r[i] ^= 1
    st.write(f"Received `{''.join(map(str, r))}` -> " + ("passes the parity check" if sum(r) % 2 == 0 else "ERROR detected")); st.caption("Odd numbers of flips are always detected; even numbers never are.")


def p_3_2(P, seed):
    t = st.text_input("Text", "Hello Lab").encode(); ck = inet_checksum(t); st.write(f"Checksum `{ck:04X}`"); data = bytearray(t + b"\x00" * (len(t) % 2)); data[0] ^= 1
    st.write(f"After flipping one bit: `{inet_checksum(bytes(data[:len(t)])):04X}` -> mismatch, error detected")
    st.write("Textbook check 0x1234 + 0xF234 ->", f"`{(~_fold([0x1234, 0xF234])) & 0xFFFF:04X}` (expected FB96)")
    swap = bytearray(t); swap[0:2] = swap[0:2][::-1]; st.caption(f"Weakness: swapping two bytes in one 16-bit word leaves a sum-based checksum equal? {inet_checksum(bytes(swap)) == ck} (word order changes only the byte positions).")


def p_3_3(P, seed):
    t = st.text_input("Message", "Hello Lab").encode(); c = zlib.crc32(t) & 0xFFFFFFFF; bad = bytearray(t); bad[0] ^= 1
    st.write(f"CRC-32 `{c:08X}`; after one bit flip `{zlib.crc32(bytes(bad)) & 0xFFFFFFFF:08X}`"); st.write("Self-check against binascii:", binascii.crc32(t) & 0xFFFFFFFF == c)
    st.write("Residue property: CRC of (message + CRC, little-endian) =", f"`{zlib.crc32(t + struct.pack('<I', c)) & 0xFFFFFFFF:08X}` (constant 2144DF1C)")


def p_3_4(P, seed):
    b = _bits("4 data bits", "1011", "h34")[:4].ljust(4, "0"); cw = encode("Hamming(7,4)", [int(x) for x in b]); st.write(f"Codeword `{''.join(map(str, cw))}` (positions 1-7: p1 p2 d1 p4 d2 d3 d4)")
    pos = st.slider("Corrupt position (0 = none)", 0, 7, 6); r = list(cw)
    if pos: r[pos - 1] ^= 1
    ok, fx = check("Hamming(7,4)", r); s = (r[0] ^ r[2] ^ r[4] ^ r[6]) + 2 * (r[1] ^ r[2] ^ r[5] ^ r[6]) + 4 * (r[3] ^ r[4] ^ r[5] ^ r[6])
    st.write(f"Received `{''.join(map(str, r))}`, syndrome = {s}, corrected `{''.join(map(str, fx))}` -> {'OK' if fx == cw else 'WRONG'}"); st.caption("Single-error correction only: two errors give a wrong 'correction'.")


def p_3_5(P, seed):
    rng, n = _rng(seed), 2000; res = {}
    for k in (1, 2, 3):
        det = 0
        for _ in range(n):
            d0 = [int(x) for x in rng.integers(0, 2, 32)]; cw = encode("Even parity", d0)
            for i in rng.choice(len(cw), k, replace=False): cw[i] ^= 1
            det += sum(cw) % 2 == 1
        res[k] = det / n
    _tbl([(k, f"{v:.1%}") for k, v in res.items()], ["Bits flipped", "Detected by parity"])


def p_3_6(P, seed):
    rng, n = _rng(seed), 300; rows = []
    for name in ("CRC-8 (x^8+x^2+x+1)", "CRC-16-CCITT", "CRC-32"):
        poly = CRCS[name]; r = len(poly) - 1
        for L in (r - 1, r, r + 1, 2 * r):
            det = 0
            for _ in range(n):
                d0 = [int(x) for x in rng.integers(0, 2, 64)]; cw = encode("CRC", d0, poly); s = int(rng.integers(0, len(cw) - L)); cw[s] ^= 1; cw[s + L - 1] ^= 1
                for j in range(s + 1, s + L - 1): cw[j] ^= int(rng.integers(0, 2))
                det += not check("CRC", cw, poly)[0]
            rows.append((name, L, f"{det/n:.2%}", "guaranteed (burst <= r)" if L <= r else "probabilistic"))
    _tbl(rows, ["CRC", "Burst length", "Detected", "Theory"])


def p_3_7(P, seed):
    n = st.slider("Trials per cell", 100, 1000, 300); rng = _rng(seed); meths = {"Parity": ("Even parity", None), "Checksum": ("Internet checksum", None), "CRC-16": ("CRC", CRCS["CRC-16-CCITT"]), "CRC-32": ("CRC", CRCS["CRC-32"])}; rows = []
    for nm, (m, p) in meths.items():
        row = [nm]
        for k in (1, 2, 3, 5):
            det = 0
            for _ in range(n):
                d0 = [int(x) for x in rng.integers(0, 2, 64)]; cw = encode(m, d0, p); r = list(cw)
                for i in rng.choice(len(cw), k, replace=False): r[i] ^= 1
                det += not check(m, r, p)[0]
            row.append(f"{det/n:.1%}")
        rows.append(row)
    _tbl(rows, ["Method", "1 bit", "2 bits", "3 bits", "5 bits"])


def p_3_8(P, seed):
    ber = st.select_slider("Bit error rate", [1e-6, 1e-5, 1e-4, 1e-3, 5e-3], 1e-4); L = st.slider("Frame bytes", 32, 1500, 256); rng = _rng(seed); trials, bad, undet = 3000, 0, 0
    for _ in range(trials):
        f = rng.integers(0, 256, L, dtype=np.uint8).tobytes(); c = zlib.crc32(f); mask = rng.random(L * 8) < ber
        if mask.any():
            arr = bytearray(f)
            for idx in np.flatnonzero(mask): arr[idx // 8] ^= 1 << (idx % 8)
            bad += 1; undet += zlib.crc32(bytes(arr)) == c
    pf = 1 - (1 - ber) ** (L * 8); _tbl([("Frame error probability (analytic)", f"{pf:.4f}"), ("Frames corrupted (simulated)", f"{bad/trials:.4f}"), ("Undetected by CRC-32", undet), ("Expected transmissions per frame 1/(1-pf)", f"{1/(1-pf):.3f}")], ["Quantity", "Value"])
    st.caption("Pipeline: frame + CRC-32 -> noisy channel -> receiver check -> ARQ retransmits detected errors.")


def udp_checksum(src, dst, sport, dport, payload):
    ln = 8 + len(payload); pseudo = ipaddress.IPv4Address(src).packed + ipaddress.IPv4Address(dst).packed + struct.pack("!BBH", 0, 17, ln)
    return inet_checksum(pseudo + struct.pack("!HHHH", sport, dport, ln, 0) + payload) or 0xFFFF


def p_3_9(P, seed):
    c = st.columns(4); s = c[0].text_input("Source IP", "192.168.10.10"); d = c[1].text_input("Destination IP", "192.168.10.1"); sp = c[2].number_input("Src port", 1, 65535, 5000); dp = c[3].number_input("Dst port", 1, 65535, 53)
    pl = st.text_input("Payload", "CPE451").encode(); ck = udp_checksum(s, d, int(sp), int(dp), pl); st.write(f"UDP checksum `{ck:04X}` (pseudo-header + header + data)")
    wrong = udp_checksum("192.168.10.99", d, int(sp), int(dp), pl); st.write(f"If the packet is misdelivered (different source IP) the checksum would be `{wrong:04X}` -> pseudo-header detects misdelivery. A checksum is not authentication.")


def p_3_10(P, seed):
    pl = st.text_input("Payload", "CPE451 frame").encode().ljust(46, b"\x00"); frame = bytes.fromhex("ffffffffffff") + bytes.fromhex("020000000001") + b"\x08\x00" + pl
    fcs = struct.pack("<I", zlib.crc32(frame) & 0xFFFFFFFF); st.write(f"Frame (without preamble) {len(frame)} bytes + FCS `{fcs.hex(' ')}` = {len(frame)+4} bytes (minimum 64)")
    bad = bytearray(frame + fcs); bad[20] ^= 0x10; st.write("Receiver residue, intact:", f"`{zlib.crc32(frame + fcs) & 0xFFFFFFFF:08X}`", "| after corruption:", f"`{zlib.crc32(bytes(bad)) & 0xFFFFFFFF:08X}`")


# ---------------------------------------------------------------------------------------------------- 4. network setup
def _show_design(P, title):
    d, df = _design(P); G, agg = build_graph(d); fig = draw_graph(G, st.session_state.get("custom_icons", {})); st.pyplot(fig); plt.close(fig); need, have, demand, uplink = capacity(d)
    c = st.columns(3); c[0].metric("Ports needed / available", f"{need} / {have}"); c[1].metric("Peak demand Mb/s", f"{demand:.0f}"); c[2].metric("Uplink Mb/s", f"{uplink:.0f}")
    for w in validate(d, df): st.warning(w)
    return d, df


def p_4_1(P, seed): P = dict(P, topology="Star / Tree"); d, df = _show_design(P, "Star"); st.dataframe(df, hide_index=True, use_container_width=True)
def p_4_2(P, seed): d, df = _show_design(dict(P, servers=max(P["servers"], 2)), "CS"); st.dataframe(df, hide_index=True, use_container_width=True); st.code(gen_server(d, df))
def p_4_4(P, seed): d, df = _design(P); st.dataframe(df, hide_index=True, use_container_width=True); st.download_button("Download IP plan (CSV)", df.to_csv(index=False), "ip_plan.csv", key="ho44")


def p_4_3(P, seed):
    txt = st.text_area("Requirement per line (name:hosts)", "Engineering:50\nSales:25\nSupport:10\nWAN link:2"); parent = st.text_input("Parent block", "192.168.50.0/24"); reqs = []
    for l in txt.splitlines():
        try: n, h = l.split(":"); reqs.append((n.strip(), int(h)))
        except ValueError: pass
    try: rows = vlsm(reqs, parent); _tbl(rows, ["Group", "Hosts needed", "Subnet", "Usable", "Spare"]); st.caption("Largest first, binary-aligned; each size is the smallest 2^h-2 >= hosts.")
    except ValueError as e: st.error(str(e))


def p_4_5(P, seed):
    c = st.columns(4); area = c[0].number_input("Floor area m2", 50, 50000, 1200); cov = c[1].number_input("Coverage per AP m2", 50, 800, 250); cl = c[2].number_input("Wireless clients", 1, 2000, P["clients"]); per = c[3].number_input("Clients per AP", 10, 100, 30)
    n = max(math.ceil(area / cov), math.ceil(cl / per)); chan = [1, 6, 11]; _tbl([(f"AP{i+1}", f"2.4 GHz ch {chan[i % 3]}", f"5 GHz ch {[36, 40, 44, 48][i % 4]}", "WPA3-SAE / 802.1X") for i in range(n)], ["AP", "2.4 GHz", "5 GHz", "Security"])
    st.metric("Access points", n); st.caption("Adjacent APs reuse channels 1/6/11 cyclically to limit co-channel interference; verify with a site survey.")


def p_4_6(P, seed):
    c = st.columns(4); fl = c[0].number_input("Floors", 1, 30, 4); u = c[1].number_input("Users per floor", 1, 500, 40); pr = c[2].number_input("Printers per floor", 0, 20, 1); ap = c[3].number_input("APs per floor", 0, 20, 2)
    sw = math.ceil((u + pr + ap + 2) / (24 * 0.8)); rows = [(f"Floor {i+1}", u + pr + ap, sw, f"{sw*2} x 1G uplinks to riser", f"~{(i*4)+30} m riser+horizontal") for i in range(int(fl))]
    _tbl(rows, ["Floor", "Wired ports", "24-port switches", "Uplinks", "Worst cable run"]); st.caption("Copper channel limit 100 m: floors beyond ~15 need fibre risers or per-floor closets. Plan 20 % spare ports.")


def p_4_7(P, seed):
    c = st.columns(3); b = c[0].number_input("Buildings", 2, 20, 5); u = c[1].number_input("Users per building", 10, 2000, 200); ov = c[2].number_input("Target access oversubscription", 2, 40, 20)
    acc = math.ceil(u / 40); rows = [(f"Building {i+1}", acc, 1, f"{u*0.1:.0f} Mb/s @10% duty", f"{acc*1}G -> distribution ({acc/1:.0f}:1 per uplink)") for i in range(int(b))]
    _tbl(rows, ["Building", "Access switches (48p)", "Distribution", "Offered load", "Uplink plan"]); st.write(f"Core: 2 x L3 switches, {int(b)*2} x 10G links; access:distribution oversubscription target {int(ov)}:1.")


def p_4_8(P, seed): st.caption("Two LANs joined by routers (see 2.3 for the routing model with 2 routers)."); p_2_3(P, seed, n=2)


def p_4_9(P, seed):
    rules = [("permit", "tcp", "0.0.0.0/0", "172.16.1.0/24", "443"), ("permit", "tcp", "172.16.1.0/24", "10.20.2.0/24", "5432"), ("permit", "ip", "10.20.1.0/24", "0.0.0.0/0", "any"), ("deny", "ip", "172.16.1.0/24", "10.20.1.0/24", "any")]
    st.write("Zones: Internet (any) | DMZ 172.16.1.0/24 | Users 10.20.1.0/24 | DB 10.20.2.0/24"); _tbl(rules, ["Action", "Proto", "Source", "Destination", "Port"])
    tests = [("Internet -> DMZ web", dict(proto="tcp", src="203.0.113.5", dst="172.16.1.10", dport=443), "permit"), ("Internet -> DB", dict(proto="tcp", src="203.0.113.5", dst="10.20.2.10", dport=5432), "deny"),
             ("DMZ -> DB", dict(proto="tcp", src="172.16.1.10", dst="10.20.2.10", dport=5432), "permit"), ("DMZ -> Users", dict(proto="tcp", src="172.16.1.10", dst="10.20.1.20", dport=445), "deny"), ("Users -> Internet", dict(proto="tcp", src="10.20.1.20", dst="8.8.8.8", dport=443), "permit")]
    _tbl([(n, (a := eval_rules(rules, p))[0], f"rule {a[1]}" if a[1] else "implicit deny", "PASS" if a[0] == e else "FAIL") for n, p, e in tests], ["Flow", "Result", "Matched", "Expected"])


def p_4_10(P, seed):
    d, _ = _design(dict(P, switches=max(P["switches"], 4), topology=st.selectbox("Topology", ["Dual-homed (redundant)", "Ring"]))); G, _ = build_graph(d); S = G.subgraph([n for n, a in G.nodes(data=True) if a["kind"] == "switch"]).copy()
    pri = {n: st.number_input(f"Priority {n}", 0, 61440, 4096 if n == "SW1" else 32768, step=4096, key=f"pri{n}") for n in S.nodes}; fail = st.selectbox("Fail link", ["none"] + [f"{a}-{b}" for a, b in S.edges])
    root, dist, blocked, bid = stp(S, pri, tuple(fail.split("-")) if fail != "none" else None); st.write(f"Root bridge **{root}**"); _tbl([(n, dist.get(n, "unreachable")) for n in S.nodes], ["Switch", "Root path cost"])
    fig, ax = plt.subplots(figsize=(6, 3.5)); pos = nx.circular_layout(S); nx.draw(S, pos, ax=ax, with_labels=True, node_color="#a5d6a7", node_size=1100)
    nx.draw_networkx_edges(S, pos, edgelist=blocked, style="dashed", edge_color="red", ax=ax); st.pyplot(fig); plt.close(fig); st.write("Blocked (dashed red):", blocked or "none - the topology is already loop-free")


# ---------------------------------------------------------------------------------------------------- 5. security and documentation
SECURITY_OPTIONS = list(SECURITY_LEVELS["Standard"]) + list(SECURITY_LEVELS["Hardened"])


def p_5_1(P, seed):
    sel = st.multiselect("Measures to include", SECURITY_OPTIONS, SECURITY_LEVELS[P["security"]][:4]); d, df = _design(P)
    md = f"# LAN Security Policy ({datetime.now():%Y-%m-%d})\n\nScope: {P['clients']} clients, {P['servers']} servers, {P['printers']} printers, {P['switches']} switches.\n\n## Segments\n" + "\n".join(f"- VLAN {r.VLAN} {r.Name}: {r.Subnet}" for r in df.itertuples()) + "\n\n## Controls\n" + "\n".join(f"- {m}" for m in sel) + "\n\n## Review\nQuarterly review; exceptions need written approval.\n"
    st.markdown(md); st.download_button("Download policy (.md)", md, "security_policy.md", key="ho51")


def _acl_editor(default, key):
    df = st.data_editor(pd.DataFrame(default, columns=["Action", "Proto", "Source", "Destination", "Port"]), num_rows="dynamic", key=key, use_container_width=True)
    return [tuple(map(str, r)) for r in df.values.tolist() if all(str(x) not in ("", "None", "nan") for x in r)]


def _probe(rules, key):
    c = st.columns(4); pkt = dict(proto=c[0].selectbox("Proto", ["tcp", "udp", "icmp"], key=key + "p"), src=c[1].text_input("Src", "10.20.1.20", key=key + "s"), dst=c[2].text_input("Dst", "10.20.2.10", key=key + "d"), dport=c[3].text_input("Port", "443", key=key + "o"))
    try: a, i = eval_rules(rules, pkt); st.write(f"Result: **{a}** ({'rule ' + str(i) if i else 'implicit deny'})")
    except ValueError as e: st.error(e)


def p_5_2(P, seed):
    rules = _acl_editor([("permit", "tcp", "10.20.1.0/24", "10.20.2.0/24", "443"), ("deny", "ip", "10.20.1.0/24", "10.20.9.0/24", "any"), ("permit", "ip", "10.20.0.0/16", "0.0.0.0/0", "any")], "acl52")
    st.code("ip access-list extended STUDENT-IN\n" + "\n".join(f" {a} {p} {ipaddress.ip_network(s).network_address} {ipaddress.ip_network(s).hostmask} {ipaddress.ip_network(t).network_address} {ipaddress.ip_network(t).hostmask}" + (f" eq {o}" if o != "any" else "") for a, p, s, t, o in rules) + "\n deny ip any any log   ! implicit deny, made visible"); _probe(rules, "p52")
    st.caption("Rules are evaluated top to bottom, first match wins; an IPv4 ACL does not filter IPv6.")


def p_5_3(P, seed):
    rules = _acl_editor([("permit", "tcp", "0.0.0.0/0", "172.16.1.0/24", "443"), ("permit", "tcp", "10.20.0.0/16", "172.16.1.0/24", "22"), ("deny", "ip", "0.0.0.0/0", "10.20.0.0/16", "any")], "fw53")
    st.code("\n".join(f"nft add rule inet filter forward ip saddr {s} ip daddr {t} " + (f"{p} dport {o} " if p != "ip" and o != "any" else "") + ("accept" if a == "permit" else "drop") for a, p, s, t, o in rules) + "\nnft add chain inet filter forward { policy drop \\; }"); _probe(rules, "p53")


def p_5_4(P, seed):
    d, df = _design(P); names = list(df["Name"]); base = {("Users", "Servers"): "443/tcp only", ("Guest", "Users"): "deny", ("Guest", "Servers"): "deny", ("Printers", "Users"): "deny", ("Users", "Printers"): "631/tcp"}
    def pol(a, b):
        ka, kb = a.split("-")[0], b.split("-")[0]
        if a == b: return "same VLAN"
        if "Management" in (a, b): return "admin hosts only"
        return base.get((ka, kb), "deny" if P["security"] != "Basic" else "permit")
    _tbl([[a] + [pol(a, b) for b in names] for a in names], ["from \\ to"] + names); st.caption(f"Default for unlisted pairs under {P['security']}: {'deny' if P['security'] != 'Basic' else 'permit'} - least privilege between VLANs.")


def p_5_5(P, seed):
    c = st.columns(2); a = c[0].text_input("Site A LAN", "10.20.0.0/16"); b = c[1].text_input("Site B LAN", "10.30.0.0/16"); mtu = st.number_input("Path MTU", 576, 9000, 1500)
    try:
        if ipaddress.ip_network(a).overlaps(ipaddress.ip_network(b)): st.error("Site subnets overlap - a routed VPN needs distinct prefixes."); return
    except ValueError as e: st.error(e); return
    ov = 73; st.metric("Inner MTU after IPsec ESP (tunnel, AES-GCM, approx.)", mtu - ov); st.metric("Suggested TCP MSS clamp", mtu - ov - 40)
    st.code(f"conn site-to-site\n  keyexchange=ikev2\n  left=%defaultroute  leftsubnet={a}\n  right=<PEER_PUBLIC_IP>  rightsubnet={b}\n  ike=aes256-sha256-modp2048!   esp=aes256gcm16!\n  authby=secret   # prefer certificates\n  dpdaction=restart  auto=start")


def p_5_6(P, seed):
    d, df = _design(P); doc = build_doc(d, df, validate(d, df)); st.markdown(doc[:6000] + ("\n\n...(truncated on screen; the download holds the full report)" if len(doc) > 6000 else "")); st.download_button("Download full report (.md)", doc, "network_report.md", key="ho56")


def p_5_7(P, seed):
    d, df = _design(P); zones = ["Internet", "DMZ"] * bool(P["dmz"] or P["servers"]) + [f"{n}" for n in df["Name"] if n not in ("DMZ",)]; zones = list(dict.fromkeys(zones))
    fig, ax = plt.subplots(figsize=(10, 4)); ax.axis("off"); ax.set_xlim(0, len(zones) * 3); ax.set_ylim(0, 4)
    for i, z in enumerate(zones):
        col = "#ffcdd2" if z == "Internet" else "#fff9c4" if z == "DMZ" else "#c8e6c9"; ax.add_patch(plt.Rectangle((i * 3 + .2, 1), 2.4, 2, fc=col, ec="k")); ax.text(i * 3 + 1.4, 2, z, ha="center", va="center", fontsize=8)
        if i: ax.annotate("", xy=(i * 3 + .2, 2), xytext=(i * 3 - .4, 2), arrowprops=dict(arrowstyle="<->", color="#1565c0"))
    ax.text(0.2, 3.6, "Firewall policy between neighbouring zones; Management VLAN reachable from admin hosts only", fontsize=8); st.pyplot(fig); plt.close(fig)


def p_5_8(P, seed):
    rows = [("Student records DB", "Unauthorised access", 3, 5), ("Core router", "Misconfiguration / outage", 3, 4), ("User workstations", "Malware", 4, 3), ("Guest Wi-Fi", "Lateral movement", 3, 4), ("Backups", "Ransomware encryption", 2, 5), ("Printers", "Default credentials", 3, 2), ("Switches", "VLAN hopping / ARP spoofing", 2, 3)]
    df = st.data_editor(pd.DataFrame(rows, columns=["Asset", "Threat", "Likelihood 1-5", "Impact 1-5"]), num_rows="dynamic", use_container_width=True, key="risk58")
    df["Score"] = df["Likelihood 1-5"].astype(float) * df["Impact 1-5"].astype(float); df["Rating"] = pd.cut(df["Score"], [0, 5, 11, 25], labels=["Low", "Medium", "High"]); df = df.sort_values("Score", ascending=False)
    st.dataframe(df, hide_index=True, use_container_width=True); st.bar_chart(df.set_index("Asset")["Score"]); st.caption("Risk = likelihood x impact. Treat High risks first (mitigate, transfer, accept with sign-off).")


def p_5_9(P, seed):
    rpo = st.number_input("RPO (hours)", 0.0, 72.0, 4.0); rto = st.number_input("RTO (hours)", 0.0, 72.0, 8.0)
    md = f"# Incident Response Plan\n\nAssets: {P['servers']} servers, {P['clients']} clients, {P['switches']} switches. RPO {rpo} h, RTO {rto} h.\n\n" + "\n".join(f"## {t}\n" + "\n".join(f"- {x}" for x in items) + "\n" for t, items in {
        "1 Preparation": ["Asset inventory and network diagram current", "On-call list and escalation contacts", "Log forwarding and time sync working", "Backups tested within the last quarter"],
        "2 Detection and analysis": ["Triage alert: scope, affected VLANs, time (UTC)", "Preserve evidence before changes (logs, memory, captures)", "Classify severity (S1-S4)"],
        "3 Containment": ["Isolate affected switch ports or VLAN", "Disable compromised accounts; rotate secrets", "Keep a management path open"],
        "4 Eradication and recovery": ["Rebuild from trusted images", f"Restore data to within RPO ({rpo} h)", f"Return service within RTO ({rto} h); verify with the test matrix"],
        "5 Lessons learned": ["Post-incident review within 5 working days", "Update ACLs, monitoring and this plan"]}.items())
    st.markdown(md); st.download_button("Download plan (.md)", md, "incident_response_plan.md", key="ho59")


COMPLIANCE = {"PCI-DSS (simplified)": ["Firewall between cardholder data and untrusted networks", "No vendor-default passwords", "Cardholder data encrypted in transit (TLS 1.2+)", "Anti-malware on endpoints", "Patches within 30 days (critical)", "Role-based access, unique IDs", "MFA for administrative access", "Physical access to servers restricted", "Logs retained 12 months, reviewed daily", "Quarterly vulnerability scans", "Network segmentation tested yearly", "Written security policy"],
              "HIPAA Security Rule (simplified)": ["Risk analysis performed and documented", "Unique user identification", "Automatic logoff", "Encryption of ePHI at rest and in transit", "Audit controls and log review", "Integrity controls (hashing / checksums)", "Person or entity authentication", "Contingency plan with tested backups", "Workforce security training", "Business associate agreements", "Facility access controls", "Device and media disposal procedure"]}


def p_5_10(P, seed):
    fw = st.selectbox("Framework", list(COMPLIANCE)); done = [st.checkbox(c, key=f"cmp{fw}{i}") for i, c in enumerate(COMPLIANCE[fw])]; pct = sum(done) / len(done)
    st.progress(pct); st.metric("Controls met", f"{sum(done)}/{len(done)} ({pct:.0%})"); md = f"# Compliance report - {fw}\n\n" + "\n".join(f"- [{'x' if d else ' '}] {c}" for c, d in zip(COMPLIANCE[fw], done)) + f"\n\nScore {pct:.0%}. Educational checklist only - not legal advice or a certification.\n"
    st.download_button("Download report (.md)", md, "compliance_report.md", key="ho510")


RUN = {k: v for k, v in globals().items() if k.startswith("p_") and k[2].isdigit()}


def run_project(code, P, seed):
    """Run project e.g. '3.4' with parameters P."""
    RUN["p_" + code.replace(".", "_")](P, seed)


# ---------------------------------------------------------------------------------------------------- page
def _params():
    P = dict(DEFAULT_PARAMS)
    with st.expander("Network design parameters (shared by all projects)", expanded=False):
        if st.session_state.get("design_params") and st.checkbox("Use the parameters from the LAN Design Studio selection", False, key="ho_use_ds"):
            P.update({k: v for k, v in st.session_state["design_params"].items() if k in P})
            st.caption("Using the Design Studio parameters.")
        else:
            c = st.columns(5); P["clients"] = c[0].number_input("Clients", 1, 1000, P["clients"], key="ho_cl"); P["switches"] = c[1].number_input("Switches", 1, 40, P["switches"], key="ho_sw")
            P["routers"] = c[2].number_input("Routers", 1, 8, P["routers"], key="ho_rt"); P["servers"] = c[3].number_input("Servers", 0, 100, P["servers"], key="ho_sv"); P["printers"] = c[4].number_input("Printers", 0, 50, P["printers"], key="ho_pr")
            c = st.columns(5); P["aps"] = c[0].number_input("APs", 0, 50, P["aps"], key="ho_ap"); P["vlans"] = c[1].number_input("User VLANs", 1, 10, P["vlans"], key="ho_vl")
            P["topology"] = c[2].selectbox("Topology", ["Star / Tree", "Ring", "Dual-homed (redundant)"], key="ho_to"); P["base"] = c[3].text_input("Base network", P["base"], key="ho_ba"); P["security"] = c[4].selectbox("Security", list(SECURITY_LEVELS), 1, key="ho_se")
            P["services"] = st.multiselect("Services", list(SERVICES), P["services"], key="ho_ms")
    return P


def page_handson():
    st.header("Hands-on Projects - 50 working simulations")
    st.caption("Five categories x ten projects. Every project runs a real model; shared design parameters below feed the network-setup and documentation projects.")
    P = _params(); c = st.columns([2, 3, 1]); cat = c[0].selectbox("Category", list(CATEGORIES)); proj = c[1].selectbox("Project", CATEGORIES[cat]); seed = c[2].number_input("Seed", 0, 99999, 451, key="ho_seed")
    code = proj.split()[0]; st.subheader(proj); st.caption(f"Related platform lab: {PROJECT_LAB[code]} (see Lab Practice).")
    try: run_project(code, P, seed)
    except (ValueError, KeyError, ZeroDivisionError) as e: st.error(f"Check the inputs: {type(e).__name__}: {e}")
    with st.expander("Save / load this parameter set"):
        from .auth import _q
        _q("CREATE TABLE IF NOT EXISTS lab_configs(username TEXT, name TEXT, config TEXT, created TEXT, PRIMARY KEY(username,name))")
        user = (st.session_state.get("user") or {}).get("username", "")
        nm = st.text_input("Configuration name", key="ho_cfgname")
        if st.button("Save configuration", key="ho_save") and nm.strip() and user:
            _q("INSERT OR REPLACE INTO lab_configs VALUES (?,?,?,?)", (user, nm.strip(), json.dumps(P), datetime.now().isoformat(timespec="seconds"))); st.success("Saved.")
        rows = _q("SELECT name, config FROM lab_configs WHERE username=? ORDER BY name", (user,), "all") if user else []
        if rows: st.write("Saved:", ", ".join(r["name"] for r in rows)); st.download_button("Download all saved configurations (JSON)", json.dumps({r["name"]: json.loads(r["config"]) for r in rows}, indent=1), "my_configs.json", key="ho_dl")
