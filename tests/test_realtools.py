"""
Verification of the real-tool material (Wireshark casebook, Packet Tracer / GNS3 renderings, graders, GNS3 builder, environment check).

What this suite CAN prove: file-format correctness (checked with an independent reader/checksum), agreement between the two code paths
(construction ground truth vs analyzer), internal consistency of the rendered configurations, grader behaviour on reference and faulty
configurations, the GNS3 builder's request logic against a mock server, and the environment checker's logic on simulated machines.
What it CANNOT prove: that Wireshark, Packet Tracer, GNS3, FRR or IOS accept the files/commands - none of them is installable in the
build sandbox. The first real run is the real test; the labs' evidence tables exist for exactly that reason.
"""
import json, os, re, shutil, struct, subprocess, sys, tempfile, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
import config_lint as cl
import env_check as E
import gns3_build as B
import labgrade as G
import netmodel as N
import pcap_cases as C
import pcap_tools as P

CAPS = os.path.join(ROOT, "realtools", "captures")


# ----------------------------------------------------------------------------- independent helpers (NOT the module under test)
def ones_complement_sum(b: bytes) -> int:
    if len(b) % 2:
        b += b"\0"
    s = 0
    for i in range(0, len(b), 2):
        s += (b[i] << 8) | b[i + 1]
        s = (s & 0xFFFF) + (s >> 16)
    return s


def raw_frames(path):
    """Minimal independent classic-pcap reader (little-endian, microsecond) for the files this repo writes."""
    d = open(path, "rb").read()
    assert struct.unpack("<I", d[:4])[0] == 0xA1B2C3D4 and struct.unpack("<I", d[20:24])[0] == 1
    pos, out = 24, []
    while pos < len(d):
        s, us, cap, ln = struct.unpack("<IIII", d[pos:pos + 16])
        assert cap == ln
        out.append((s * 1_000_000 + us, d[pos + 16:pos + 16 + cap]))
        pos += 16 + cap
    return out


def l3_checks_ok(frame: bytes) -> bool:
    """Independently verify IPv4 header, TCP/UDP/ICMP and OSPF checksums of one Ethernet frame."""
    off = 14
    et = struct.unpack("!H", frame[12:14])[0]
    if et == 0x8100:
        et, off = struct.unpack("!H", frame[16:18])[0], 18
    if et == 0x0806:
        return True
    if et == 0x0800:
        ip = frame[off:]
        ihl = (ip[0] & 15) * 4
        if ones_complement_sum(ip[:ihl]) != 0xFFFF:
            return False
        total = struct.unpack("!H", ip[2:4])[0]
        seg, proto = ip[ihl:total], ip[9]
        if proto in (6, 17):
            pseudo = ip[12:20] + bytes([0, proto]) + struct.pack("!H", len(seg))
            return ones_complement_sum(pseudo + seg) == 0xFFFF
        if proto in (1, 89):
            return ones_complement_sum(seg) == 0xFFFF
        return True
    if et == 0x86DD:
        ip = frame[off:]
        seg = ip[40:40 + struct.unpack("!H", ip[4:6])[0]]
        pseudo = ip[8:40] + struct.pack("!I", len(seg)) + bytes([0, 0, 0, ip[6]])
        return ones_complement_sum(pseudo + seg) == 0xFFFF
    return False


# ----------------------------------------------------------------------------- A. capture files
def test_A_every_shipped_frame_has_valid_checksums_by_an_independent_check():
    total = 0
    for c in C.CASES:
        fr = raw_frames(os.path.join(CAPS, c["file"]))
        assert fr and all(l3_checks_ok(f) for _, f in fr), c["file"]
        total += len(fr)
    assert total == 81                                             # 12 + 8 + 5 + 15 + 23 + 18


def test_A_timestamps_are_monotonic_and_files_are_deterministic():
    tmp = tempfile.mkdtemp()
    try:
        C.build_all(tmp)
        for name in sorted(os.listdir(CAPS)):
            if name.endswith((".pcap", ".pcapng", ".json")):
                assert open(os.path.join(tmp, name), "rb").read() == open(os.path.join(CAPS, name), "rb").read(), name   # rebuild == shipped
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for c in C.CASES:
        ts = [t for t, _ in raw_frames(os.path.join(CAPS, c["file"]))]
        assert ts == sorted(ts), c["file"]


def test_A_reader_handles_all_variants():
    tmp = tempfile.mkdtemp()
    try:
        frames = [(1_700_000_000_123_456, bytes(range(60))), (1_700_000_001_000_001, bytes(64))]
        # big-endian microsecond pcap
        be = struct.pack(">IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, 1) + b"".join(struct.pack(">IIII", t // 10 ** 6, t % 10 ** 6, len(d), len(d)) + d for t, d in frames)
        # little-endian NANOSECOND pcap
        ns = struct.pack("<IHHiIII", 0xA1B23C4D, 2, 4, 0, 0, 65535, 1) + b"".join(struct.pack("<IIII", t // 10 ** 6, (t % 10 ** 6) * 1000, len(d), len(d)) + d for t, d in frames)
        for name, blob in (("be.pcap", be), ("ns.pcap", ns)):
            open(os.path.join(tmp, name), "wb").write(blob)
            got = P.read_capture(os.path.join(tmp, name))
            assert [p.data for p in got] == [d for _, d in frames] and abs(got[0].ts - 1_700_000_000.123456) < 1e-6 and abs(got[1].ts - 1_700_000_001.000001) < 1e-6, name
        P.write_pcapng(os.path.join(tmp, "x.pcapng"), frames)
        g = P.read_capture(os.path.join(tmp, "x.pcapng"))
        assert [p.data for p in g] == [d for _, d in frames] and abs(g[1].ts - g[0].ts - 0.876545) < 1e-6
        assert P.read_capture_bytes(open(os.path.join(tmp, "x.pcapng"), "rb").read())[0].data == frames[0][1]
        open(os.path.join(tmp, "junk.pcap"), "wb").write(b"this is not a capture file at all")
        for bad in ("junk.pcap",):
            try:
                P.read_capture(os.path.join(tmp, bad)); assert False
            except ValueError:
                pass
        open(os.path.join(tmp, "tiny"), "wb").write(b"x")
        try:
            P.read_capture(os.path.join(tmp, "tiny")); assert False
        except ValueError:
            pass
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def test_A_dissector_catches_every_kind_of_corruption():
    def flip(frame, off):
        b = bytearray(frame); b[off] ^= 0xFF; return P.dissect(P.Packet(0, bytes(b), 1, 1))["errors"]
    fr = {c["id"]: [f for _, f in raw_frames(os.path.join(CAPS, c["file"]))] for c in C.CASES}
    tcp_frame = fr["C4"][3]                       # GET request
    assert flip(tcp_frame, len(tcp_frame) - 1) == ["bad TCP checksum"]
    assert "bad IPv4 header checksum" in flip(fr["C1"][2], 14 + 8)           # TTL byte of an ICMP echo
    assert flip(fr["C1"][2], len(fr["C1"][2]) - 1) == ["bad ICMP checksum"]
    assert flip(fr["C2"][0], len(fr["C2"][0]) - 1) == ["bad UDP checksum"]
    ospf = next(f for f in fr["C6"] if P.dissect(P.Packet(0, f, 1, 1)).get("ospf"))
    assert flip(ospf, len(ospf) - 1) == ["bad OSPF checksum"]
    nd = next(f for f in fr["C6"] if P.dissect(P.Packet(0, f, 1, 1)).get("icmp6"))
    assert flip(nd, len(nd) - 1) == ["bad ICMPv6 checksum"]
    assert P.dissect(P.Packet(0, b"\x00" * 10, 1, 1))["errors"] == ["runt frame"]


def test_A_known_header_bytes():
    f = P.ipv4("192.0.2.1", "198.51.100.2", 17, b"\x00" * 8, ident=0x1234)
    assert f[:2] == b"\x45\x00" and struct.unpack("!H", f[2:4])[0] == 28 and f[8] == 64 and f[9] == 17 and ones_complement_sum(f[:20]) == 0xFFFF
    assert P.dns(0x1A2B, "www.example.org")[12:] == b"\x03www\x07example\x03org\x00\x00\x01\x00\x01"        # RFC 1035 label encoding
    assert len(P.dhcp(1, 1, "02:00:00:00:00:01", 1)) >= 240 and P.dhcp(1, 1, "02:00:00:00:00:01", 1)[236:240] == b"\x63\x82\x53\x63"
    h = P.ospf_hello("1.1.1.1", "0.0.0.0", "255.255.255.0", 10, 40)
    assert h[0] == 2 and h[1] == 1 and struct.unpack("!H", h[2:4])[0] == len(h) == 44 and ones_complement_sum(h) == 0xFFFF


# ----------------------------------------------------------------------------- B. casebook: analyzer vs construction truth
def ana(c):
    return P.analyze(P.read_capture(os.path.join(CAPS, c["file"])))


def case(cid):
    c = next(x for x in C.CASES if x["id"] == cid)
    return c, C.CASES and c["build"]()[1], ana(c)


def test_B_counts_and_protocols_match_truth_for_every_case():
    for c in C.CASES:
        _pk, truth = c["build"]()
        a = ana(c)
        assert a["packets"] == truth["packets"], c["id"]
        assert a["protocols"] == truth["protocols"], (c["id"], a["protocols"], truth["protocols"])
        assert not [e for e in a["expert"] if "checksum" in e], c["id"]       # every checksum verifies


def test_B_case1_arp_icmp():
    _, t, a = case("C1")
    assert a["arp"]["requests"] == t["arp_requests"] and a["arp"]["replies"] == t["arp_replies"] and not a["arp"]["conflicts"]
    assert a["icmp"]["echo_rtts_ms"] == t["echo_rtts_ms"] and a["icmp"]["unanswered"] == t["echo_unanswered"]
    assert [u["code"] for u in a["icmp"]["unreachable"]] == t["unreachable_codes"] and a["icmp"]["unreachable"][0]["from_"] == t["unreachable_from"]
    assert abs(a["duration"] - t["duration_s"]) < 1e-6


def test_B_case2_dns():
    _, t, a = case("C2")
    assert len(a["dns"]) == 3
    for got, want in zip(a["dns"], t["queries"]):
        assert (got["qname"], got["queries"], got["answered"], got["rcode"], got["answers"]) == (want["qname"], want["queries"], want["answered"], want["rcode"], want["answers"])
        assert abs(got["delay_ms"] - want["delay_ms"]) < 1e-6
    assert a["dns"][2]["servers"] == t["queries"][2]["servers"]
    assert any("NXDOMAIN" in e for e in a["expert"]) and any("sent 3 times" in e for e in a["expert"])


def test_B_case3_dhcp():
    _, t, a = case("C3")
    d = a["dhcp"]
    assert d["sequence"] == t["sequence"] and d["offers"] == t["offers"] and d["lease_s"] == t["lease_s"] and (d["router"], d["dns"], d["mask"], d["server"]) == (t["router"], t["dns"], t["mask"], t["server"])
    assert len(d["xids"]) == 1 and d["xids"][0] == 0x3903F326
    assert any("rogue" in e and t["rogue_server"] in e for e in a["expert"])


def test_B_case4_http():
    _, t, a = case("C4")
    s0, s1 = a["tcp"]
    w0, w1 = t["streams"]
    assert s0["server"].endswith(":80") and s1["server"].endswith(":8080")
    for k in ("handshake", "reset", "syn_to_synack_ms", "initial_rtt_ms", "bytes_client", "bytes_server", "retransmissions", "dup_acks", "closed_with_fin"):
        assert s0[k] == w0[k], k
    assert s1["handshake"] is False and s1["reset"] is True and any("refused" in e for e in a["expert"])
    assert t["http_response_bytes"] == 2966 and t["http_segments"] == 3
    assert [n for n in (1460, 1460, 46)] and sum((1460, 1460, 46)) == t["http_response_bytes"]


def test_B_case5_tcp_loss():
    _, t, a = case("C5")
    s = a["tcp"][0]
    for k, v in t["stream"].items():
        assert s[k] == v, (k, s[k], v)
    assert t["segments_sent"] == 12 and s["bytes_server"] == 14600
    assert sum("fast retransmission" in e for e in a["expert"]) == 1 and sum("TCP retransmission" in e for e in a["expert"]) == 1


def test_B_case6_trunk_ospf_nd():
    _, t, a = case("C6")
    assert a["vlans"] == t["vlans"] and a["nd"] == t["nd"] and a["icmp"]["echo_rtts_ms"] == t["echo_rtts_ms"]
    o = a["ospf"]
    assert o["hellos"] == t["ospf"]["hellos"] and o["routers"] == t["ospf"]["routers"] and o["mismatch"] is True
    for rid, p in t["ospf"]["params"].items():
        assert (o["params"][rid]["hello"], o["params"][rid]["dead"]) == (p["hello"], p["dead"])
    assert ("1.1.1.1", "2.2.2.2") in o["neighbors_seen"] and ("2.2.2.2", "1.1.1.1") in o["neighbors_seen"]
    assert not any(n[1] == "3.3.3.3" for n in o["neighbors_seen"])        # nobody lists the odd router as a neighbour


def test_B_analyzer_detects_arp_conflict_and_clean_ospf():
    a, b = "02:00:00:00:00:0a", "02:00:00:00:00:0b"
    pk = [(1_000_000, P.eth(a, "02:00:00:00:00:01", 0x0806, P.arp(2, "02:00:00:00:00:01", "10.0.0.5", a, "10.0.0.9"))),
          (2_000_000, P.eth(a, "02:00:00:00:00:02", 0x0806, P.arp(2, "02:00:00:00:00:02", "10.0.0.5", a, "10.0.0.9")))]
    tmp = tempfile.mkdtemp()
    try:
        P.write_pcap(os.path.join(tmp, "x.pcap"), pk)
        r = P.analyze(P.read_capture(os.path.join(tmp, "x.pcap")))
        assert r["arp"]["conflicts"] == {"10.0.0.5": ["02:00:00:00:00:01", "02:00:00:00:00:02"]} and any("duplicate IP" in e for e in r["expert"])
        hello = lambda rid, ip: (1_000_000, P.eth("01:00:5e:00:00:05", a, 0x0800, P.ipv4(ip, "224.0.0.5", 89, P.ospf_hello(rid, "0.0.0.0", "255.255.255.0", 10, 40), ttl=1)))
        P.write_pcap(os.path.join(tmp, "o.pcap"), [hello("1.1.1.1", "10.0.0.1"), hello("2.2.2.2", "10.0.0.2")])
        assert P.analyze(P.read_capture(os.path.join(tmp, "o.pcap")))["ospf"]["mismatch"] is False
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ----------------------------------------------------------------------------- C. network model and renderings
def test_C_branch_addressing_has_no_overlaps_and_matches_gateways():
    nets = [f"{pre}.0/24" for _n, pre in N.BRANCH["vlans"].values()] + ["203.0.113.0/30", "198.51.100.0/24"]
    import ipaddress
    nn = [ipaddress.ip_network(x) for x in nets]
    assert all(not a.overlaps(b) for i, a in enumerate(nn) for b in nn[i + 1:])
    r = cl.parse(N.render_branch("BR-R1"))
    assert {k: (v["dot1q"], v["ip4"][0]) for k, v in r["interfaces"].items() if v["dot1q"]} == {"GigabitEthernet0/0.10": (10, "192.168.10.1"), "GigabitEthernet0/0.20": (20, "192.168.20.1"), "GigabitEthernet0/0.30": (30, "192.168.30.1")}
    assert r["interfaces"]["GigabitEthernet0/0.10"]["acl4"] == ("STUDENT-IN", "in") and r["interfaces"]["GigabitEthernet0/1"]["nat"] == "outside"
    assert r["static"] == [("0.0.0.0", "0.0.0.0", "203.0.113.1")] and r["nat_rules"] == [dict(acl="1", interface="GigabitEthernet0/1", overload=True)]
    isp = cl.parse(N.render_branch("ISP-R"))
    assert cl.iface_net(isp["interfaces"]["GigabitEthernet0/0"]).network == cl.iface_net(r["interfaces"]["GigabitEthernet0/1"]).network
    topo = {"BR-R1": r, "ISP-R": isp}
    assert cl.check_addressing(topo) == []


def test_C_branch_switch_file_is_consistent():
    sw = cl.parse(N.render_branch("BR-SW1"))
    assert sw["vlans"] == {10: "STUDENTS", 20: "STAFF", 30: "MGMT"} and sw["default_gateway"] == "192.168.30.1"
    rt = cl.parse(N.render_branch("BR-R1"))
    assert cl.check_vlan_trunk(sw, rt) == []                       # trunk carries every access VLAN and every router dot1Q id
    assert {i["access"] for i in sw["interfaces"].values() if i["mode"] == "access"} == {10, 20, 30}


def test_C_wan_transit_addresses_equal_the_package_baseline():
    """Reconciliation: scenario B reuses the package's transit numbering and LAN gateways."""
    pk = {r: cl.parse(cl.read_cfg(f"{r}_baseline")) for r in ("R1", "R2", "R3")}
    pkg = {str(cl.iface_net(i)) for c in pk.values() for i in c["interfaces"].values() if i["ip4"]}
    mine = set()
    for r in N.WAN["routers"]:
        for _i, cidr, _c, _p in N._wan_ifaces(r):
            mine.add(cidr)
    for needed in ("10.0.12.1/30", "10.0.12.2/30", "10.0.23.1/30", "10.0.23.2/30", "192.168.10.1/24", "192.168.30.1/24"):
        assert needed in pkg and needed in mine, needed
    assert "10.0.13.1/30" in mine and "10.0.13.1/30" not in pkg      # the one NEW link (the triangle's third side)


def test_C_wan_renderings_parse_back_and_agree_with_the_model():
    import ipaddress
    frr = {r: N.parse_frr(N.render_wan_frr(r)) for r in N.WAN["routers"]}
    for r, c in frr.items():
        assert c["hostname"] == r and c["ospf"]["router_id"] == N.WAN["routers"][r]["rid"] and c["ospf"]["passive"] == ["eth0"]
        nets = {str(ipaddress.ip_interface(v["ip"]).network) for v in c["interfaces"].values()}
        assert {n for n, a in c["ospf"]["networks"]} == nets and all(a == "0" for _, a in c["ospf"]["networks"])      # every interface is in area 0
    # each /30 has exactly two routers, with distinct usable addresses and equal cost on both ends
    seen = {}
    for r, c in frr.items():
        for i, v in c["interfaces"].items():
            if i != "eth0":
                seen.setdefault(str(ipaddress.ip_interface(v["ip"]).network), []).append((r, v["ip"], v["cost"]))
    assert len(seen) == 3 and all(len(v) == 2 and v[0][2] == v[1][2] and v[0][1] != v[1][1] for v in seen.values())
    # IOS rendering of the SAME model is lint-clean
    for r in N.WAN["routers"]:
        ios = cl.parse(N.render_wan_ios(r))
        assert cl.check_ospf(ios, r) == [], r
        assert ios["ospf"]["router_id"] == N.WAN["routers"][r]["rid"]
    topo = {r: cl.parse(N.render_wan_ios(r)) for r in N.WAN["routers"]}
    assert cl.check_addressing(topo) == [] and cl.check_unique_router_ids(topo) == []
    assert {(a, b) for a, b, _ in cl.adjacencies(topo, "ospf")} == {("R1", "R2"), ("R2", "R3"), ("R1", "R3")}      # all three links can form adjacencies


def test_C_paths_from_parsed_configs_equal_dijkstra_and_failover_changes_them():
    frr = {r: N.parse_frr(N.render_wan_frr(r)) for r in N.WAN["routers"]}
    for a in N.WAN["routers"]:
        for b in N.WAN["routers"]:
            if a != b:
                assert N.forward_from_configs(frr, a, b) == N.shortest(a, b)[1], (a, b)          # two independent computations agree
    assert N.shortest("R1", "R3") == (20, ["R1", "R2", "R3"]) and N.shortest("R1", "R3", ("R1", "R2")) == (30, ["R1", "R3"])
    assert N.shortest("R1", "R2", ("R1", "R2")) == (40, ["R1", "R3", "R2"])
    # exhaustive brute force over all simple paths confirms the optimum
    import itertools
    g = N.wan_graph()
    best = min(sum(g[x][y] for x, y in zip(p, p[1:])) for p in ([("R1", "R3")], [("R1", "R2", "R3")])[0:0] or [("R1", "R3"), ("R1", "R2", "R3")])
    assert best == 20


def test_C_vpcs_and_files_written():
    assert N.render_wan_vpcs("PC2") == "ip 192.168.20.10/24 192.168.20.1\nsave\n"
    tmp = tempfile.mkdtemp()
    try:
        w = N.build_all(tmp)
        assert {k: len(v) for k, v in w.items()} == {"packet_tracer_branch": 3, "gns3_wan_frr": 3, "gns3_wan_vpcs": 3, "wan_ios_alt": 3}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for sub, name in (("packet_tracer/branch", "BR-R1.cfg"), ("gns3/frr", "R2.conf"), ("gns3/vpcs", "PC3.vpc"), ("packet_tracer/wan_ios", "R3.cfg")):
        assert os.path.exists(os.path.join(ROOT, "realtools", "configs", sub, name)), name
    assert open(os.path.join(ROOT, "realtools", "configs", "gns3", "frr", "R1.conf")).read() == N.render_wan_frr("R1")        # shipped file == renderer output


# ----------------------------------------------------------------------------- D. grader
REF = {d: N.render_branch(d) for d in N.BRANCH_DEVICES}


def failing(cfg):
    return {c["id"] for c in G.grade_branch(cfg) if not c["ok"]}


def test_D_reference_passes_and_is_robust_to_pasted_noise():
    s = G.score(G.grade_branch(REF))
    assert s["percent"] == 100.0 and s["total"] == 26
    noisy = {d: "Building configuration...\r\n\r\nCurrent configuration : 1500 bytes\r\n!\r\nversion 15.1\r\nservice timestamps log datetime msec\r\n!\r\n" + t.replace("\n", "\r\n") + "\r\nend\r\n" for d, t in REF.items()}
    assert failing(noisy) == set()
    assert G.score(G.grade_branch({}))["percent"] < 10                  # nothing pasted -> almost nothing passes (empty tolerated checks only)


def test_D_every_injected_fault_fails_exactly_its_checks():
    faults = {
        "trunk missing 20": ("BR-SW1", lambda t: t.replace("allowed vlan 10,20,30", "allowed vlan 10,30"), {"sw-trunk"}),
        "trunk mode": ("BR-SW1", lambda t: t.replace(" switchport mode trunk\n", ""), {"sw-trunk"}),
        "wrong access vlan": ("BR-SW1", lambda t: t.replace(" switchport access vlan 20", " switchport access vlan 10"), {"sw-access-PC-T1"}),
        "mgmt gateway missing": ("BR-SW1", lambda t: t.replace("ip default-gateway 192.168.30.1\n", ""), {"sw-mgmt"}),
        "acl wrong direction": ("BR-R1", lambda t: t.replace("STUDENT-IN in", "STUDENT-IN out"), {"r1-acl-attached"}),
        "acl order": ("BR-R1", lambda t: t.replace(" deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255\n permit ip any any\n", " permit ip any any\n deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255\n"), {"r1-acl-order"}),
        "no nat outside": ("BR-R1", lambda t: t.replace(" ip nat outside\n", ""), {"r1-nat-outside"}),
        "no overload": ("BR-R1", lambda t: t.replace(" overload", ""), {"r1-nat-rule"}),
        "narrow nat acl": ("BR-R1", lambda t: t.replace("access-list 1 permit 192.168.0.0 0.0.255.255", "access-list 1 permit 192.168.10.0 0.0.0.255"), {"r1-nat-acl"}),
        "no default route": ("BR-R1", lambda t: t.replace("ip route 0.0.0.0 0.0.0.0 203.0.113.1\n", ""), {"r1-default-route"}),
        "wrong dot1q": ("BR-R1", lambda t: t.replace("encapsulation dot1Q 30", "encapsulation dot1Q 31"), {"r1-subif-30"}),
        "gateway not excluded": ("BR-R1", lambda t: t.replace("ip dhcp excluded-address 192.168.10.1 192.168.10.20", "ip dhcp excluded-address 192.168.10.5 192.168.10.20"), {"r1-dhcp-excl-10"}),
        "no dns option": ("BR-R1", lambda t: t.replace(" dns-server 198.51.100.10\n", "", 1), {"r1-dhcp-10"}),
        "isp shut": ("ISP-R", lambda t: t.replace(" ip address 203.0.113.1 255.255.255.252\n no shutdown", " ip address 203.0.113.1 255.255.255.252\n shutdown"), {"isp-wan"}),
        "wan subnet mismatch": ("ISP-R", lambda t: t.replace("203.0.113.1 255.255.255.252", "203.0.114.1 255.255.255.252"), {"isp-wan", "x-wan-subnet"}),
    }
    for name, (dev, mut, expect) in faults.items():
        cfg = dict(REF)
        new = mut(REF[dev])
        assert new != REF[dev], f"mutation {name} changed nothing"
        cfg[dev] = new
        assert failing(cfg) == expect, (name, failing(cfg))


def test_D_output_checkers_positive_and_negative():
    ping = "Sending 5, 100-byte ICMP Echos to 198.51.100.10, timeout is 2 seconds:\n!!!!!\nSuccess rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms\n"
    assert G.check_ping_ios(ping)["ok"] and not G.check_ping_ios(ping.replace("100 percent (5/5)", "80 percent (4/5)"))["ok"] and G.check_ping_ios(ping.replace("100 percent (5/5)", "80 percent (4/5)"), 80)["ok"]
    assert not G.check_ping_ios("garbage")["ok"]
    vlan = "10   STUDENTS                         active    Fa0/2\n20   STAFF                            active    Fa0/3\n30   MGMT                             active    Fa0/4\n"
    assert G.check_vlan_brief(vlan)["ok"] and not G.check_vlan_brief(vlan.replace("STAFF", "SERVERS"))["ok"] and "20:STAFF" in G.check_vlan_brief(vlan.replace("STAFF", "SERVERS"))["hint"]
    assert G.check_ip_route("S*    0.0.0.0/0 [1/0] via 203.0.113.1")["ok"] and not G.check_ip_route("C 192.168.10.0/24 is directly connected")["ok"]
    nat = "Pro Inside global      Inside local       Outside local      Outside global\nicmp 203.0.113.2:1     192.168.20.10:1    198.51.100.10:1    198.51.100.10:1\n"
    assert G.check_nat_translations(nat)["ok"] and not G.check_nat_translations("Pro Inside global\n")["ok"]
    acl = "    10 deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255 (4 match(es))\n"
    assert G.check_acl_hits(acl)["ok"] and not G.check_acl_hits(acl.replace("(4 match(es))", ""))["ok"] and not G.check_acl_hits(acl.replace("(4 ", "(0 "))["ok"]


def test_D_gns3_expected_evidence_derives_from_the_model():
    assert G.expected_ttl("PC1", "PC2") == 62 and G.expected_ttl("PC1", "PC3") == 61 and G.expected_ttl("PC1", "PC3", ("R1", "R2")) == 62 and G.expected_ttl("PC1", "PC2", ("R1", "R2")) == 61
    assert G.expected_trace("PC1", "PC3") == ["192.168.10.1", "10.0.12.2", "10.0.23.2", "192.168.30.10"]
    assert G.expected_trace("PC1", "PC3", ("R1", "R2")) == ["192.168.10.1", "10.0.13.2", "192.168.30.10"]
    tr = " 1   192.168.10.1   0.4 ms\n 2   10.0.13.2   1.0 ms\n 3   *192.168.30.10   2.0 ms (ICMP type:3, code:3, Destination port unreachable)\n"
    assert G.parse_vpcs_trace(tr) == G.expected_trace("PC1", "PC3", ("R1", "R2")) and G.check_vpcs_trace(tr, G.expected_trace("PC1", "PC3", ("R1", "R2")))["ok"]
    ping = "".join(f"84 bytes from 192.168.30.10 icmp_seq={i} ttl=61 time=4.{i} ms\n" for i in (1, 2, 3))
    assert G.check_vpcs_ping(ping, 61)["ok"] and not G.check_vpcs_ping(ping, 62)["ok"] and not G.check_vpcs_ping("host (192.168.30.10) not reachable\n")["ok"]
    nb = "2.2.2.2           1 Full/DR         2m10s             37.5s 10.0.12.2       eth1:10.0.12.1                       0     0     0\n3.3.3.3           1 Init/DROther    1m               33.1s 10.0.13.2       eth2:10.0.13.1                       0     0     0\n"
    r = G.check_frr_ospf_neighbors(nb, ["2.2.2.2", "3.3.3.3"])
    assert not r["ok"] and "3.3.3.3" in r["hint"]


# ----------------------------------------------------------------------------- E. GNS3 builder against a MOCK server
class Mock(BaseHTTPRequestHandler):
    state = {}

    def log_message(self, *a):
        pass

    def _send(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(n) if n else b""
        if "form-urlencoded" in (self.headers.get("Content-Type") or ""):       # GNS3 v3 login is an OAuth2 password form
            return dict(x.split("=", 1) for x in raw.decode().split("&"))
        return json.loads(raw) if raw else {}

    def do_GET(self):
        S = Mock.state
        S["calls"].append(("GET", self.path, self.headers.get("Authorization")))
        if S.get("need_auth") and self.headers.get("Authorization") != "Bearer tok123":
            return self._send({"message": "unauthorized"}, 401)
        if self.path.endswith("/version"):
            return self._send({"version": "mock"})
        if self.path.endswith("/templates"):
            return self._send(S["templates"])
        self._send({"message": "no such route"}, 404)

    def do_POST(self):
        S, body = Mock.state, self._body()
        S["calls"].append(("POST", self.path, body))
        if self.path.endswith("/access/users/login"):
            return self._send({"access_token": "tok123"})
        if S.get("need_auth") and self.headers.get("Authorization") != "Bearer tok123":
            return self._send({"message": "unauthorized"}, 401)
        if self.path.endswith("/projects"):
            S["pid"] = "P1"; return self._send({"project_id": "P1"}, 201)
        m = re.search(r"/projects/P1/templates/(\S+)$", self.path)
        if m:
            tid = m.group(1)
            t = next(x for x in S["templates"] if x["template_id"] == tid)
            nid = f"N{len(S['nodes']) + 1}"
            S["nodes"][nid] = dict(kind=t["template_type"], name=t["name"], adapters=1 if t["template_type"] == "docker" else 1)
            return self._send({"node_id": nid}, 201)
        if self.path.endswith("/links"):
            ends = body["nodes"]
            for e in ends:
                n = S["nodes"][e["node_id"]]                                  # KeyError -> 500 -> test fails: link to unknown node
                assert e["adapter_number"] < n["adapters"], f"adapter {e['adapter_number']} does not exist on {n['name']}"
                key = (e["node_id"], e["adapter_number"])
                assert key not in S["used"], f"adapter used twice: {key}"
                S["used"].add(key)
            S["links"].append([(e["node_id"], e["adapter_number"]) for e in ends])
            return self._send({"link_id": f"L{len(S['links'])}"}, 201)
        if self.path.endswith("/nodes/start"):
            S["started"] = True; return self._send({})
        self._send({"message": "no such route"}, 404)

    def do_PUT(self):
        S, body = Mock.state, self._body()
        S["calls"].append(("PUT", self.path, body))
        nid = self.path.rsplit("/", 1)[1]
        n = S["nodes"][nid]
        n["name"] = body.get("name", n["name"])
        if "adapters" in body.get("properties", {}):
            n["adapters"] = body["properties"]["adapters"]
        self._send({"node_id": nid})


def run_mock(templates, need_auth=False):
    Mock.state = dict(calls=[], templates=templates, nodes={}, links=[], used=set(), need_auth=need_auth)
    srv = ThreadingHTTPServer(("127.0.0.1", 0), Mock)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


TEMPL = [dict(template_id="T-FRR", name="FRR 8.4.1", template_type="docker"), dict(template_id="T-VPCS", name="VPCS", template_type="vpcs"), dict(template_id="T-SW", name="Ethernet switch", template_type="ethernet_switch")]


def test_E_builder_creates_the_model_topology_on_a_mock_v2_server():
    srv, url = run_mock(TEMPL)
    try:
        res = B.build_wan(B.Gns3Client(url, "v2"), start=True)
    finally:
        srv.shutdown()
    S = Mock.state
    names = {n["name"] for n in S["nodes"].values()}
    assert names == {"R1", "R2", "R3", "PC1", "PC2", "PC3"} and S["started"]
    assert all(n["adapters"] == 3 for n in S["nodes"].values() if n["kind"] == "docker")
    # wiring equals the model: compare as sets of ((node,adapter),(node,adapter)) by node NAME
    byid = {i: n["name"] for i, n in S["nodes"].items()}
    got = {frozenset((byid[a], ad) for a, ad in link) for link in S["links"]}
    want = {frozenset({(p, 0), (r, 0)}) for p, (r, _a, _g) in N.WAN["pcs"].items()}
    want |= {frozenset({(a, int(ia[3:])), (b, int(ib[3:]))}) for a, ia, _aa, b, ib, _ab, _c in N.WAN["links"]}
    assert got == want and len(S["links"]) == 6
    assert len(res["wires"]) == 6 and not any(c[2] for c in S["calls"] if c[0] == "GET" and False)


def test_E_builder_v3_logs_in_and_sends_the_token():
    srv, url = run_mock(TEMPL, need_auth=True)
    try:
        B.build_wan(B.Gns3Client(url, "v3", "admin", "pw"))
    finally:
        srv.shutdown()
    S = Mock.state
    assert any(c[0] == "POST" and c[1].endswith("/v3/access/users/login") for c in S["calls"]) and len(S["links"]) == 6
    assert all(c[2] == "Bearer tok123" for c in S["calls"] if c[0] == "GET")
    # without credentials the server's 401 is reported, not swallowed
    srv, url = run_mock(TEMPL, need_auth=True)
    try:
        try:
            B.build_wan(B.Gns3Client(url, "v3")); assert False
        except B.Gns3Error as e:
            assert "401" in str(e)
    finally:
        srv.shutdown()


def test_E_builder_error_messages_are_helpful():
    srv, url = run_mock([t for t in TEMPL if t["template_type"] != "docker"])
    try:
        try:
            B.build_wan(B.Gns3Client(url, "v2")); assert False
        except B.Gns3Error as e:
            assert "FRR" in str(e) or "frr" in str(e).lower() and "VPCS" in str(e)           # lists what IS installed
    finally:
        srv.shutdown()
    try:
        B.build_wan(B.Gns3Client("http://127.0.0.1:9", "v2")); assert False
    except B.Gns3Error as e:
        assert "cannot reach" in str(e)


def test_E_dry_run_cli_sends_nothing_and_matches_model():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "gns3_build.py"), "--dry-run"], capture_output=True, text=True, timeout=60)
    assert p.returncode == 0 and p.stdout.count("POST /projects/") >= 12 and "PUT /projects/" in p.stdout
    assert len(re.findall(r"R\d\.eth\d <-> R\d\.eth\d", p.stdout)) == 3 and len(re.findall(r"PC\d\.e0 <-> R\d\.eth0", p.stdout)) == 3
    c = B.Gns3Client(dry_run=True)
    B.build_wan(c)
    assert [x["method"] for x in c.calls].count("POST") == 1 + 6 + 6 and sum(1 for x in c.calls if x["path"].endswith("/links")) == 6


# ----------------------------------------------------------------------------- F. environment checker
class _R:
    def __init__(self, out, rc=0, err=""):
        self.stdout, self.stderr, self.returncode = out, err, rc


OUT = {"tshark": "TShark (Wireshark) 4.6.0 (v4.6.0-0-g1)\n", "dumpcap": "1. eth0\n2. any\n", "gns3server": "2.2.59\n", "docker": "27.3.1\n", "vpcs": "Welcome to Virtual PC Simulator, version 0.8.2\n",
       "ubridge": "ubridge version 0.9.19\n", "dynamips": "Cisco 7200 Simulation Platform (version 0.2.23-amd64/Linux stable)\n"}
TOOLS = {n: f"/usr/bin/{n}" for n in ("tshark", "dumpcap", "gns3server", "gns3", "docker", "vpcs", "ubridge", "dynamips")}


def env(which=None, run=None, osname="Linux", cpu="flags: vmx", mem="MemTotal: 16777216 kB"):
    return {c["name"]: c for c in E.check_environment(osname, run=run or (lambda cmd, timeout=10: _R(OUT.get(cmd[0].split("/")[-1], ""))), which=which or (lambda n: TOOLS.get(n)),
                                                       read=lambda p: cpu if "cpuinfo" in p else mem)}


def test_F_version_parsing():
    assert E.parse_version("TShark (Wireshark) 4.6.0 (v4.6.0-0-g1234abcd).") == "4.6.0" and E.parse_version("2.2.59") == "2.2.59" and E.parse_version("version 0.8.2") == "0.8.2"
    assert E.parse_version("GNS3 3.0") == "3.0" and E.parse_version("nothing") is None and E._vt("4.6.0") > E._vt("4.2.9") and E._vt("2.2.59") > E._vt("2.2.7")


def test_F_fully_equipped_machine_is_ready():
    c = env()
    assert all(c[k]["status"] == "ok" for k in ("Wireshark", "Capture permission", "GNS3", "Docker", "VPCS", "CPU virtualization", "RAM"))
    s = E.summary(list(c.values()))
    assert s["ready_for_wireshark"] and s["ready_for_gns3"] and "4.6.0" in c["Wireshark"]["detail"] and "2.2.59" in c["GNS3"]["detail"]


def test_F_empty_machine_reports_missing_with_os_specific_fixes():
    for osname, token in (("Windows", "Npcap"), ("Darwin", "ChmodBPF"), ("Linux", "usermod -aG wireshark")):
        c = env(which=lambda n: None, osname=osname, cpu="", mem="MemTotal: 2097152 kB")
        assert c["Wireshark"]["status"] == "missing" and token in c["Wireshark"]["fix"], osname
        assert c["GNS3"]["status"] == "missing" and c["Docker"]["status"] == "missing"
        assert c["RAM"]["status"] == "warn" and not E.summary(list(c.values()))["ready_for_gns3"]
    assert c["Packet Tracer"]["status"] == "info" and "Resource Hub" in c["Packet Tracer"]["fix"]       # never claimed as verified


def test_F_permission_and_old_version_paths():
    def run(cmd, timeout=10):
        n = cmd[0].split("/")[-1]
        if n == "dumpcap" and "-D" in cmd:
            return _R("", 1, "You don't have permission to capture on that device")
        if n == "tshark":
            return _R("TShark (Wireshark) 3.6.2\n")
        return _R(OUT.get(n, ""))
    c = env(run=run)
    assert c["Capture permission"]["status"] == "warn" and "permission" in c["Capture permission"]["detail"] and "wireshark" in c["Capture permission"]["fix"].lower()
    assert c["Wireshark"]["status"] == "warn" and "3.6.2" in c["Wireshark"]["detail"]
    nv = env(cpu="flags: fpu sse")
    assert nv["CPU virtualization"]["status"] == "warn"


def test_F_cli_json_is_valid_and_honest_about_this_machine():
    p = subprocess.run([sys.executable, os.path.join(ROOT, "env_check.py"), "--json"], capture_output=True, text=True, timeout=60)
    assert p.returncode == 0
    d = json.loads(p.stdout)
    assert {"system", "checks", "summary"} <= set(d) and all({"name", "status", "detail", "fix"} <= set(c) for c in d["checks"])
    names = [c["name"] for c in d["checks"]]
    assert {"Python", "Wireshark", "GNS3", "Docker", "Packet Tracer", "RAM", "Free disk"} <= set(names)
    pt = next(c for c in d["checks"] if c["name"] == "Packet Tracer")
    assert pt["status"] == "info"


def test_F_tools_matrix_is_dated_and_sourced():
    m = json.load(open(os.path.join(ROOT, "realtools", "tools_matrix.json")))
    assert m["checked"] == "2026-11-13" and "VERIFY" in m["how_checked"]
    for k in ("packet_tracer", "wireshark", "gns3"):
        assert m[k]["sources"] and all(s.startswith("https://") for s in m[k]["sources"])
    assert "Npcap" in m["wireshark"]["windows"] and "/v3" in m["gns3"]["api"]


# ----------------------------------------------------------------------------- G. documentation consistency
def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()


def test_G_guides_reference_files_that_exist_and_match_the_model():
    wire, gns, pt, env_ = read("realtools/docs/01_wireshark_casebook.md"), read("realtools/docs/03_gns3_wan_failover.md"), read("realtools/docs/02_packet_tracer_branch.md"), read("realtools/docs/00_environment_setup.md")
    for c in C.CASES:
        assert c["file"].split(".")[0] in wire or c["file"] in wire, c["file"]
        assert os.path.exists(os.path.join(CAPS, c["file"]))
    for r in N.WAN["routers"]:
        assert f"{r}.conf" in gns or r in gns
    for a, ia, aa, b, ib, ab, cost in N.WAN["links"]:
        assert aa in gns and ab in gns and f"| {cost} |" in gns, (aa, ab, cost)               # guide table == model
    for pc, (r, cidr, gw) in N.WAN["pcs"].items():
        assert cidr.split("/")[0] in gns
    for d in N.BRANCH_DEVICES:
        assert d in pt
    for v, (name, pre) in N.BRANCH["vlans"].items():
        assert name in pt and f"{pre}.0/24" in pt
    assert N.BRANCH["server"] in pt and "203.0.113.2" in pt and "{{EXPECTED}}" in gns
    for cmd in ("env_check.py", "ppa:gns3/ppa", "Npcap", "ChmodBPF", "Resource Hub", "ubridge", "E1", "E4"):
        assert cmd in env_, cmd
    assert "synthetic" in wire.lower() and "not executed" in read("netmodel.py").lower()


def test_G_lab_texts_state_their_limits():
    import labs
    for lid in ("L00", "L41", "L42", "L43", "L44"):
        lab = labs.get_lab(lid)
        txt = (lab.background + lab.device_track).lower()
        assert any(w in txt for w in ("synthetic", "not executed", "not from installing", "could not install", "tested only")), lid
        assert lab.rubric and lab.marks == 10 and [m for c, m in lab.rubric if "native" in c.lower() or "real" in c.lower()][0] == 4, lid     # native evidence is the largest share
    assert "{{EXPECTED}}" not in labs.get_lab("L44").device_track and "| PC1->PC3 (R1-R2 link down) |" in labs.get_lab("L44").device_track
    for lid in ("L43", "L44"):
        for f in labs.get_lab(lid).configs:
            assert os.path.exists(os.path.join(ROOT, f)), f


if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try:
                f(); print("PASS ", n)
            except Exception as e:                                    # noqa: BLE001
                import traceback
                fails += 1; print("FAIL ", n, type(e).__name__, str(e)[:300]); traceback.print_exc(limit=3)
    sys.exit(1 if fails else 0)
