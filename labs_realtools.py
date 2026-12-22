"""
Labs L00 and L41-L44: practical labs for REAL Packet Tracer, Wireshark and GNS3, plus the environment-setup lab.

Each lab = the procedure for the real tool (from realtools/docs, with expected evidence generated from the network model)
         + a Python task that is run and verified on this platform (parsers, graders, models).
The Python task never replaces the real tool: native evidence (screenshots / pasted output) is still the main deliverable,
and the rubric gives it the largest share of the marks.
"""
import os

import labgrade as G
import netmodel as N
from labs_core import RT_DIR, lab
from labs_part1 import RUB as _R

DOCS = os.path.join(RT_DIR, "docs")


def doc(name: str) -> str:
    return open(os.path.join(DOCS, name), encoding="utf-8").read().strip()


def expected_md() -> str:
    """Evidence tables for GNS3 scenario B generated from the model (before and after the R1-R2 failure)."""
    rows = ["### Expected evidence (generated from the model, not typed by hand)", "", "| Test | Path (routers) | OSPF cost | Reply TTL seen by VPCS | `trace` hops |", "|---|---|---|---|---|"]
    for label, down in (("baseline", None), ("R1-R2 link down", ("R1", "R2"))):
        for pair in ("PC1->PC2", "PC1->PC3", "PC2->PC3"):
            a, b = pair.split("->")
            cost, path = N.shortest(N.WAN["pcs"][a][0], N.WAN["pcs"][b][0], down)
            rows.append(f"| {pair} ({label}) | {' > '.join(path)} | {cost} | {G.expected_ttl(a, b, down)} | {', '.join(G.expected_trace(a, b, down))} |")
    rows += ["", "VPCS echo replies carry TTL 64 minus the routers crossed on the way back, so a path with *more* routers shows a *smaller* TTL. "
             "Note that after the failure PC1->PC3 has fewer router hops (TTL up) but a higher OSPF cost (30 vs 20)."]
    return "\n".join(rows)


RUB = [("Python task passes its checks on this platform", 3), ("Native tool evidence recorded in the capture table (screenshots / pasted output from the REAL tool)", 4),
       ("Analysis: faults or findings explained from evidence", 2), ("Report clarity and an honest scope statement", 1)]

# ------------------------------------------------------------------------------------------------ L00
lab(id="L00", chapter=1, source="platform", title="Lab 0 - Environment: install and verify Packet Tracer, Wireshark and GNS3", tool="Packet Tracer + Wireshark + GNS3 + Python", level="UG core",
    objectives=["Install the three tools from their vendor sources and verify each with evidence", "Read tool versions programmatically and judge them against minimums", "Diagnose a missing component from the environment report"],
    background="Every later practical depends on a working environment. The platform's checker reads versions and capture permissions where it can; Packet Tracer's version cannot be read from outside the program, so it is only located. The guide was written from vendor documentation checked on 2026-11-13, not from installing the tools in the authoring environment.",
    procedure=["Run `python env_check.py` and keep the output.", "Follow the installation guide below for your OS; collect evidence E1-E4.", "Implement parse_version (task) and confirm the checker logic on a simulated machine.", "Re-run env_check on your own machine and fix every 'missing' item."],
    code=r'''
import re, env_check as E
def parse_version(text):
    #<<
    m = re.search(r"(\d+\.\d+(?:\.\d+)+)", text) or re.search(r"(\d+\.\d+)", text)
    return m.group(1) if m else None
    #>>
samples = {"TShark (Wireshark) 4.6.0 (v4.6.0-0-g1234abcd).": "4.6.0", "2.2.59": "2.2.59", "Welcome to Virtual PC Simulator, version 0.8.2": "0.8.2",
           "Docker version 27.3.1, build ce12230": "27.3.1", "ubridge version 0.9.19": "0.9.19", "no version here": None}
for text, want in samples.items():
    assert parse_version(text) == want == E.parse_version(text), text
print("version parsing: OK for", len(samples), "tool outputs")
class R:
    def __init__(self, out, rc=0): self.stdout, self.stderr, self.returncode = out, "", rc
FAKE = {n: f"/usr/bin/{n}" for n in ("tshark", "dumpcap", "gns3server", "gns3", "docker", "vpcs", "ubridge", "dynamips")}
OUT = {"tshark": "TShark (Wireshark) 4.6.0 (v4.6.0-0-g1)\n", "dumpcap": "1. eth0\n2. any\n3. lo (Loopback)\n", "gns3server": "2.2.59\n", "docker": "27.3.1\n",
       "vpcs": "Welcome to Virtual PC Simulator, version 0.8.2\n", "ubridge": "ubridge version 0.9.19\n", "dynamips": "Cisco 7200 Simulation Platform (version 0.2.23-amd64/Linux stable)\n"}
fake_run = lambda cmd, timeout=10: R(OUT.get(cmd[0].split("/")[-1], ""))
good = E.check_environment("Linux", run=fake_run, which=lambda n: FAKE.get(n), read=lambda p: "flags : fpu vmx" if "cpuinfo" in p else "MemTotal: 16777216 kB")
st = {c["name"]: c["status"] for c in good}
assert all(st[k] == "ok" for k in ("Wireshark", "Capture permission", "GNS3", "Docker", "VPCS")) and E.summary(good)["ready_for_gns3"] and E.summary(good)["ready_for_wireshark"]
print("simulated fully-equipped machine:", E.summary(good))
bad = E.check_environment("Windows", run=fake_run, which=lambda n: None, read=lambda p: "")
sb = {c["name"]: c for c in bad}
assert sb["Wireshark"]["status"] == "missing" and "Npcap" in sb["Wireshark"]["fix"] and sb["GNS3"]["status"] == "missing" and sb["Docker"]["status"] == "missing"
assert sb["Packet Tracer"]["status"] == "info"              # never claimed as verified
print("simulated empty Windows machine -> fixes offered:", [c["name"] for c in bad if c["status"] == "missing"])
real = E.check_environment()
print("THIS machine:"); [print(f"  [{c['status']:7s}] {c['name']:22s} {c['detail'][:90]}") for c in real]
print("summary:", E.summary(real))
''',
    exercises=[("Which checks would you fix first on a laptop with Wireshark but no capture permission?", 'print([c["name"] for c in good][:6], "-> start with Capture permission: on Linux add the user to the wireshark group and log in again")')],
    rubric=RUB, device_track=doc("00_environment_setup.md"), configs=[])

# ------------------------------------------------------------------------------------------------ L41
lab(id="L41", chapter=4, source="platform", title="Wireshark I: read real capture files - handshakes, ARP, DNS, DHCP (casebook C1-C4)", tool="Wireshark + Python", level="UG core",
    objectives=["Open pcap and pcapng files, apply display filters, use Statistics windows", "Measure a TCP handshake RTT and match it to the analyzer", "Identify a rogue DHCP server and a DNS typo from packets"],
    background="The casebook files are synthetic captures with known construction. Work in Wireshark first, then use the platform's analyzer (a separate parser) to check your numbers; any disagreement is a finding to explain. TCP/DNS analysis flags here approximate Wireshark's.",
    procedure=["Open each capture in Wireshark and answer the case questions (guide below).", "Implement handshake_rtt_ms with pcap_tools.dissect and test it on the pcap and pcapng versions of case C4.", "Compare analyzer facts with your Wireshark readings.", "Record screenshots with the filter visible."],
    code=r'''
import os, pcap_tools as P, pcap_cases as C
cap = lambda name: os.path.join(RT, "captures", name)
def handshake_rtt_ms(packets):
    """ms from the first SYN to the final ACK of the first TCP connection (None if no handshake)."""
    syn = synack = None
    for p in packets:
        d = P.dissect(p)
        if "tcp" not in d: continue
        f, pay = d["tcp"]["flags"], d["tcp"]["payload"]
        #<<
        if f & P.SYN and not f & P.ACK and syn is None: syn = p.ts
        elif f & P.SYN and f & P.ACK and synack is None: synack = p.ts
        elif synack is not None and f & P.ACK and not pay: return round((p.ts - syn) * 1000, 3)
        #>>
    return None
pcap, ng = P.read_capture(cap("04_http_session.pcap")), P.read_capture(cap("04_http_session.pcapng"))
assert [p.data for p in pcap] == [p.data for p in ng]                      # same frames in both file formats
rtt = handshake_rtt_ms(pcap); print("C4 handshake RTT (SYN -> final ACK):", rtt, "ms")
assert rtt == handshake_rtt_ms(ng) == 40.1
A = {c["id"]: P.analyze(P.read_capture(cap(c["file"]))) for c in C.CASES if c["id"] in ("C1", "C2", "C3", "C4")}
assert A["C4"]["tcp"][0]["initial_rtt_ms"] == rtt
for cid, a in A.items(): print(cid, "packets", a["packets"], "protocols", a["protocols"])
print("C1 ARP:", A["C1"]["arp"], "| echo RTTs (ms):", A["C1"]["icmp"]["echo_rtts_ms"], "| unreachable:", A["C1"]["icmp"]["unreachable"])
nx = [t for t in A["C2"]["dns"] if t["rcode"] == 3]; print("C2 NXDOMAIN:", [t["qname"] for t in nx], "| retried name:", [(t["qname"], t["queries"], t["servers"]) for t in A["C2"]["dns"] if t["queries"] > 1])
print("C3 sequence:", A["C3"]["dhcp"]["sequence"], "| offers:", [(o["server"], o["yiaddr"]) for o in A["C3"]["dhcp"]["offers"]])
print("C4 server bytes:", A["C4"]["tcp"][0]["bytes_server"], "| refused:", [t["server"] for t in A["C4"]["tcp"] if t["reset"]])
for cid in ("C1", "C2", "C3", "C4"): print(cid, "expert:", A[cid]["expert"])
assert len(A["C3"]["dhcp"]["offers"]) == 2 and nx[0]["qname"] == "wwww.example.org"
''',
    exercises=[("Which display filter isolates only the refused connection in C4?", 'print("tcp.flags.reset == 1   (or tcp.port == 8080)")'),
               ("How long did the DNS resolver take for the first successful name in C2 (ms)?", 'print(A["C2"]["dns"][0]["delay_ms"])')],
    rubric=RUB, device_track=doc("01_wireshark_casebook.md"), configs=[])

# ------------------------------------------------------------------------------------------------ L42
lab(id="L42", chapter=15, source="platform", title="Wireshark II: troubleshooting casebook - TCP loss recovery, OSPF timers, VLAN trunk (C5, C6)", tool="Wireshark + Python", level="PG extension",
    objectives=["Read duplicate ACKs, fast retransmit and a retransmission timeout from a capture", "Detect an OSPF Hello-timer mismatch and 802.1Q tagging", "Write a retransmission detector and validate it against the analyzer"],
    background="C5 is captured at the sender, so original and retransmitted segments both appear: three duplicate ACKs trigger a fast retransmission, a tail loss needs the timeout. In C6 one router's Hello/Dead timers differ, so it can never become a neighbour. Both files are synthetic.",
    procedure=["Open C5; filter `tcp.analysis.flags`; open Statistics > TCP Stream Graphs > Time Sequence (tcptrace).", "Open C6; filter `ospf.msg.hello` and add columns for hello and dead intervals.", "Implement `retransmissions` with dissect() and compare with the analyzer.", "Write a one-paragraph diagnosis for each case."],
    code=r'''
import os, pcap_tools as P, pcap_cases as C
cap = lambda name: os.path.join(RT, "captures", name)
c5 = P.read_capture(cap("05_tcp_loss_recovery.pcap"))
def retransmissions(packets):
    """frame numbers of data segments whose bytes were already sent in the same direction"""
    maxend, out = {}, []
    for p in packets:
        d = P.dissect(p)
        if "tcp" not in d or not d["tcp"]["payload"]: continue
        key = (d["ip"]["src"], d["tcp"]["sport"], d["ip"]["dst"], d["tcp"]["dport"])
        end = d["tcp"]["seq"] + len(d["tcp"]["payload"])
        #<<
        if end <= maxend.get(key, 0): out.append(p.number)
        maxend[key] = max(maxend.get(key, 0), end)
        #>>
    return out
mine = retransmissions(c5); a5 = P.analyze(c5)["tcp"][0]
print("retransmitted frames:", mine, "| analyzer:", a5["retransmissions"], "(fast", a5["fast_retransmissions"], "timeout", a5["timeout_retransmissions"], ") duplicate ACKs:", a5["dup_acks"])
assert len(mine) == a5["retransmissions"] == 2 and a5["dup_acks"] == 3 and a5["fast_retransmissions"] == 1
D = {p.number: P.dissect(p) for p in c5}
orig10 = next(p for p in c5 if P.dissect(p)["tcp"]["payload"] and P.dissect(p)["tcp"]["seq"] == D[mine[1]]["tcp"]["seq"])
gap = round((c5[mine[1] - 1].ts - orig10.ts) * 1000, 1); print("timeout retransmission gap:", gap, "ms (retransmission timer)"); assert gap == 250.0
fast_gap = round((c5[mine[0] - 1].ts - c5[mine[0] - 2].ts) * 1000, 2); print("fast retransmit left", fast_gap, "ms after the third duplicate ACK")
a6 = P.analyze(P.read_capture(cap("06_trunk_ospf_nd.pcap")))
print("C6 VLANs on the trunk:", a6["vlans"]); print("C6 OSPF parameters by router:", a6["ospf"]["params"]); print("C6 mismatch:", a6["ospf"]["mismatch"], "| ND:", a6["nd"])
odd = [r for r, p in a6["ospf"]["params"].items() if (p["hello"], p["dead"]) != (10, 40)]
print("router that cannot form an adjacency:", odd); assert odd == ["3.3.3.3"] and a6["vlans"] == [10, 20]
for cid in ("C5", "C6"):
    print(cid, "expert findings:")
    for e in P.analyze(P.read_capture(cap(next(c["file"] for c in C.CASES if c["id"] == cid))))["expert"]: print("  -", e)
''',
    exercises=[("Why must the capture point be the sender for `tcp.analysis.retransmission` to fire?", 'print("Wireshark flags a retransmission when it has already seen the bytes; at the receiver the lost original never appears, so the retransmission looks like out-of-order data.")'),
               ("What would a Hello interval of 10 s but a Dead interval of 20 s on one router do?", 'print("The dead timers must match as well: the adjacency would not form (or flap), just as with the 5 s / 20 s router in C6.")')],
    rubric=RUB, device_track=doc("01_wireshark_casebook.md"), configs=[])

# ------------------------------------------------------------------------------------------------ L43
BR_CFGS = [f"realtools/configs/packet_tracer/branch/{d}.cfg" for d in N.BRANCH_DEVICES]
lab(id="L43", chapter=9, source="platform", title="Packet Tracer: faculty branch office - VLANs, DHCP, student ACL and NAT (real tool + grader)", tool="Cisco Packet Tracer + Python grader", level="UG core",
    objectives=["Build a router-on-a-stick branch network in Packet Tracer with DHCP, an ACL and NAT overload", "Prove each requirement with command output", "Diagnose four injected faults from their symptoms"],
    background="A realistic small-office design: the rendered configurations come from one model (netmodel.py). The platform grader checks the pasted `show running-config` and command output against that model; it cannot prove you used Packet Tracer. Configurations were not executed in Packet Tracer by the authoring tool: the first real run is the real test.",
    procedure=["Read the guide below, build and configure the topology in Packet Tracer 8.2.x/9.0.x.", "Collect V1-V8 evidence and the three running-configs.", "Paste them into the Real Tools Grader page (or run this lab) and fix failures.", "Inject faults F1-F4 one at a time and explain each symptom."],
    code=r'''
import config_lint as cl, netmodel as N, labgrade as G
ref = {d: N.render_branch(d) for d in N.BRANCH_DEVICES}
def grade_nat(cfg_text):
    """True when BR-R1 has inside/outside NAT, an overload rule and an ACL covering all three VLANs."""
    c = cl.parse(cfg_text)
    #<<
    inside = all(c["interfaces"].get(f"GigabitEthernet0/0.{v}", {}).get("nat") == "inside" for v in (10, 20, 30))
    outside = c["interfaces"].get("GigabitEthernet0/1", {}).get("nat") == "outside"
    rule = any(n["acl"] == "1" and n["overload"] for n in c["nat_rules"])
    covered = all(any(G._wild_covers(x, f"192.168.{v}.0/24") for x in c["acls_num"].get("1", [])) for v in (10, 20, 30))
    return inside and outside and rule and covered
    #>>
assert grade_nat(ref["BR-R1"])
checks = G.grade_branch(ref); s = G.score(checks)
print(f"reference configuration: {s['passed']}/{s['total']} checks pass ({s['percent']} %)"); assert s["percent"] == 100.0
faults = {
    "F1 VLAN 20 missing from trunk": ("BR-SW1", lambda t: t.replace("allowed vlan 10,20,30", "allowed vlan 10,30"), {"sw-trunk"}),
    "F2 ACL applied out instead of in": ("BR-R1", lambda t: t.replace("ip access-group STUDENT-IN in", "ip access-group STUDENT-IN out"), {"r1-acl-attached"}),
    "F3 ip nat inside missing on G0/0.20": ("BR-R1", lambda t: t.replace(" description STAFF\n encapsulation dot1Q 20\n ip address 192.168.20.1 255.255.255.0\n ip nat inside\n", " description STAFF\n encapsulation dot1Q 20\n ip address 192.168.20.1 255.255.255.0\n"), {"r1-nat-inside"}),
    "F4 default route missing": ("BR-R1", lambda t: t.replace("ip route 0.0.0.0 0.0.0.0 203.0.113.1\n", ""), {"r1-default-route"}),
}
for name, (dev, mut, expect) in faults.items():
    cfg = dict(ref); cfg[dev] = mut(ref[dev]); failed = {c["id"] for c in G.grade_branch(cfg) if not c["ok"]}
    print(f"{name:40s} -> failing checks: {sorted(failed)}"); assert failed == expect, (name, failed)
assert not grade_nat(faults["F3 ip nat inside missing on G0/0.20"][1](ref["BR-R1"]))
sample = {
 "ping": "Type escape sequence to abort.\nSending 5, 100-byte ICMP Echos to 198.51.100.10, timeout is 2 seconds:\n!!!!!\nSuccess rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms\n",
 "vlan": "VLAN Name                             Status    Ports\n---- -------------------------------- --------- -------------------------------\n1    default                          active    Fa0/1\n10   STUDENTS                         active    Fa0/2\n20   STAFF                            active    Fa0/3\n30   MGMT                             active    Fa0/4\n",
 "route": "Gateway of last resort is 203.0.113.1 to network 0.0.0.0\nS*    0.0.0.0/0 [1/0] via 203.0.113.1\n",
 "nat": "Pro Inside global      Inside local       Outside local      Outside global\nicmp 203.0.113.2:1     192.168.20.10:1    198.51.100.10:1    198.51.100.10:1\n",
 "acl": "Extended IP access list STUDENT-IN\n    10 deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255 (4 match(es))\n    20 permit ip any any\n"}
res = [G.check_ping_ios(sample["ping"]), G.check_vlan_brief(sample["vlan"]), G.check_ip_route(sample["route"]), G.check_nat_translations(sample["nat"]), G.check_acl_hits(sample["acl"])]
for r in res: print(("PASS " if r["ok"] else "FAIL "), r["desc"])
assert all(r["ok"] for r in res) and not G.check_ping_ios(sample["ping"].replace("100 percent (5/5)", "0 percent (0/5)"))["ok"]
print("SCOPE: textual checks of pasted evidence from your Packet Tracer build; sample outputs above are typical IOS layouts.")
''',
    exercises=[("Which single check fails if you forget `no shutdown` on ISP-R G0/0?", 'bad = dict(ref); bad["ISP-R"] = ref["ISP-R"].replace(" ip address 203.0.113.1 255.255.255.252\\n no shutdown", " ip address 203.0.113.1 255.255.255.252\\n shutdown"); print([c["id"] for c in G.grade_branch(bad) if not c["ok"]])')],
    rubric=RUB, device_track=doc("02_packet_tracer_branch.md"), configs=BR_CFGS)

# ------------------------------------------------------------------------------------------------ L44
WAN_CFGS = [f"realtools/configs/gns3/frr/{r}.conf" for r in N.WAN["routers"]] + [f"realtools/configs/gns3/vpcs/{p}.vpc" for p in N.WAN["pcs"]]
lab(id="L44", chapter=10, source="platform", title="GNS3 + Wireshark: three-site WAN with OSPF failover (FRR containers, VPCS, live capture)", tool="GNS3 + FRR + VPCS + Wireshark + Python", level="PG extension",
    objectives=["Build an OSPF triangle in GNS3 with free FRR/VPCS nodes", "Predict paths, TTLs and trace hops before and after a link failure", "Capture OSPF Hello/LSU on a GNS3 link in Wireshark and measure the outage"],
    background="One model renders the FRR routers, VPCS PCs and an IOS alternative. The Python task rebuilds each router's OSPF view from its parsed configuration and predicts the evidence you should see. The GNS3 REST script was tested only against a mock server, and the configurations were not executed on FRR or GNS3 in the authoring environment.",
    procedure=["Build the topology (script or by hand), paste configurations, verify neighbours and pings.", "Predict (task) and then observe path/TTL/trace before and after suspending the R1-R2 link.", "Capture the R1-R2 link in Wireshark; identify Hello and LSU; time the outage.", "Write the evidence table with real tool output."],
    code=r'''
import json, heapq, netmodel as N, labgrade as G, gns3_build as B
frr = {r: N.parse_frr(N.render_wan_frr(r)) for r in N.WAN["routers"]}
def path_from_configs(configs, src, dst, down=None):
    """Least-cost router path using ONLY interface addresses and ospf costs found in the parsed FRR configs."""
    addr = {r: {i: v for i, v in c["interfaces"].items() if i != "eth0" and v["ip"]} for r, c in configs.items()}
    import ipaddress
    graph = {r: {} for r in configs}
    for r1, m1 in addr.items():
        for r2, m2 in addr.items():
            if r1 == r2 or (down and {r1, r2} == set(down)): continue
            for a in m1.values():
                for b in m2.values():
                    if ipaddress.ip_interface(a["ip"]).network == ipaddress.ip_interface(b["ip"]).network: graph[r1][r2] = a["cost"] or 1
    #<<
    dist, prev, pq = {src: 0}, {}, [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9): continue
        for v, c in graph[u].items():
            if d + c < dist.get(v, 1e9): dist[v], prev[v] = d + c, u; heapq.heappush(pq, (d + c, v))
    path, n = [dst], dst
    while n != src: n = prev[n]; path.append(n)
    return dist[dst], path[::-1]
    #>>
for down in (None, ("R1", "R2")):
    for a, b in (("PC1", "PC2"), ("PC1", "PC3"), ("PC2", "PC3")):
        ra, rb = N.WAN["pcs"][a][0], N.WAN["pcs"][b][0]
        cost, path = path_from_configs(frr, ra, rb, down)
        assert (cost, path) == N.shortest(ra, rb, down)                       # parsed-config view == model view
        print(f"{'down ' + '-'.join(down) if down else 'baseline':11s} {a}->{b}: {' > '.join(path):12s} cost {cost:2d}  reply TTL {G.expected_ttl(a, b, down)}  trace {G.expected_trace(a, b, down)}")
assert N.shortest("R1", "R3")[1] == ["R1", "R2", "R3"] and N.shortest("R1", "R3", ("R1", "R2"))[1] == ["R1", "R3"]
assert G.expected_ttl("PC1", "PC3") == 61 and G.expected_ttl("PC1", "PC3", ("R1", "R2")) == 62
sample_neighbors = "Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL\n2.2.2.2           1 Full/DR         2m10s             37.5s 10.0.12.2       eth1:10.0.12.1                       0     0     0\n3.3.3.3           1 Full/DR         2m05s             33.1s 10.0.13.2       eth2:10.0.13.1                       0     0     0\n"
print(G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["desc"], "->", G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["ok"])
assert G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["ok"] and not G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "9.9.9.9"])["ok"]
vp = "84 bytes from 192.168.30.10 icmp_seq=1 ttl=61 time=5.1 ms\n84 bytes from 192.168.30.10 icmp_seq=2 ttl=61 time=3.9 ms\n84 bytes from 192.168.30.10 icmp_seq=3 ttl=61 time=4.2 ms\n"
assert G.check_vpcs_ping(vp, 61)["ok"] and not G.check_vpcs_ping(vp, 62)["ok"]
tr = "trace to 192.168.30.10, 8 hops max, press Ctrl+C to stop\n 1   192.168.10.1   0.4 ms  0.3 ms  0.3 ms\n 2   10.0.12.2   1.0 ms  0.9 ms  0.8 ms\n 3   10.0.23.2   1.5 ms  1.2 ms  1.1 ms\n 4   *192.168.30.10   2.0 ms (ICMP type:3, code:3, Destination port unreachable)\n"
assert G.parse_vpcs_trace(tr) == G.expected_trace("PC1", "PC3")
c = B.Gns3Client(dry_run=True); res = B.build_wan(c)
print("GNS3 dry run:", sum(1 for x in c.calls if x["method"] == "POST" and x["path"] == "/projects"), "project,", len(res["nodes"]), "nodes,", len(res["wires"]), "links;", len(c.calls), "API calls")
assert len(res["nodes"]) == 6 and len(res["wires"]) == 6
print("SCOPE: model + parsed-configuration predictions; the live GNS3/FRR behaviour is what your capture table must show.")
''',
    exercises=[("Raise the R1-R3 cost to 5 (both ends). Which path does PC1->PC3 take at baseline?", 'import copy; f2 = copy.deepcopy(frr); f2["R1"]["interfaces"]["eth2"]["cost"] = 5; f2["R3"]["interfaces"]["eth2"]["cost"] = 5; print(path_from_configs(f2, "R1", "R3"))')],
    rubric=RUB, device_track=doc("03_gns3_wan_failover.md").replace("{{EXPECTED}}", expected_md()), configs=WAN_CFGS)
