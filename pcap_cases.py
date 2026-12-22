"""
pcap_cases.py - the Wireshark casebook: six real-life troubleshooting captures (synthetic, byte-accurate) with ground truth.

Each case builder returns (packets, truth). `truth` is computed from the construction parameters (times, addresses, loss events),
NOT from the analyzer, so tests can compare two independent code paths.  Run:  python pcap_cases.py   to (re)write realtools/captures/.
"""
import json
import os
import struct
from typing import Dict, List, Tuple

from pcap_tools import (ACK, FIN, MSS_OPT, PSH, RST, SYN, arp, dhcp, dns, eth, icmp, icmp_echo, icmpv6, ip4, ip6, ipv4, ipv6, ospf_hello,
                        tcp, udp, write_pcap, write_pcapng)

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "realtools", "captures")
T0 = 1_767_225_600_000_000            # 2026-01-01 00:00:00 UTC in microseconds
BC = "ff:ff:ff:ff:ff:ff"
PC1, GW, DNS1, DNS2, WEB = "192.168.10.10", "192.168.10.1", "192.168.10.53", "192.168.10.54", "203.0.113.80"
M_PC1, M_GW, M_DNS1, M_DNS2 = "02:00:00:00:0a:10", "02:00:00:00:0a:01", "02:00:00:00:0a:35", "02:00:00:00:0a:36"
MS = 1000
Pk = List[Tuple[int, bytes]]


def _ip(src, dst, proto, payload, **k):
    return ipv4(src, dst, proto, payload, **k)


# ---------------------------------------------------------------------------------- case 1: ARP, ping, unreachable
def case1() -> Tuple[Pk, dict]:
    p: Pk = []
    t = T0
    p.append((t, eth(BC, M_PC1, 0x0806, arp(1, M_PC1, PC1, "00:00:00:00:00:00", GW))))
    p.append((t + 400, eth(M_PC1, M_GW, 0x0806, arp(2, M_GW, GW, M_PC1, PC1))))
    rtts_us = [1200, 900, 1100, 1000]
    for i, rtt in enumerate(rtts_us):
        ts = T0 + 1_000_000 * (i + 1)
        p.append((ts, eth(M_GW, M_PC1, 0x0800, _ip(PC1, GW, 1, icmp_echo(True, 1, i + 1), ident=100 + i))))
        p.append((ts + rtt, eth(M_PC1, M_GW, 0x0800, _ip(GW, PC1, 1, icmp_echo(False, 1, i + 1), ident=200 + i))))
    ts = T0 + 6_000_000
    req_ip = _ip(PC1, "203.0.113.99", 1, icmp_echo(True, 1, 5), ident=105)
    p.append((ts, eth(M_GW, M_PC1, 0x0800, req_ip)))
    p.append((ts + 3_000_000, eth(M_PC1, M_GW, 0x0800, _ip(GW, PC1, 1, icmp(3, 1, bytes(4) + req_ip[:28]), ident=300, ttl=255))))
    truth = dict(packets=len(p), arp_requests=1, arp_replies=1, echo_rtts_ms=[1.2, 0.9, 1.1, 1.0], echo_unanswered=1, unreachable_codes=[1], unreachable_from=GW,
                 protocols={"ARP": 2, "ICMP": 10}, duration_s=9.0)
    return p, truth


# ---------------------------------------------------------------------------------- case 2: DNS
def case2() -> Tuple[Pk, dict]:
    p: Pk = []
    sp = 50123

    def q(ts, tid, name, server, msrv):
        p.append((ts, eth(msrv, M_PC1, 0x0800, _ip(PC1, server, 17, udp(PC1, server, sp, 53, dns(tid, name))))))

    def r(ts, tid, name, server, msrv, rcode=0, ans=()):
        p.append((ts, eth(M_PC1, msrv, 0x0800, _ip(server, PC1, 17, udp(server, PC1, 53, sp, dns(tid, name, True, rcode, ans))))))
    q(T0, 0x1A2B, "www.example.org", DNS1, M_DNS1);                 r(T0 + 12_500, 0x1A2B, "www.example.org", DNS1, M_DNS1, 0, [(WEB, 300)])
    q(T0 + 1_000_000, 0x1A2C, "wwww.example.org", DNS1, M_DNS1);    r(T0 + 1_008_000, 0x1A2C, "wwww.example.org", DNS1, M_DNS1, 3)
    q(T0 + 2_000_000, 0x1A2D, "intranet.campus.example", DNS1, M_DNS1)
    q(T0 + 3_000_000, 0x1A2D, "intranet.campus.example", DNS1, M_DNS1)
    q(T0 + 5_000_000, 0x1A2D, "intranet.campus.example", DNS2, M_DNS2)
    r(T0 + 5_020_000, 0x1A2D, "intranet.campus.example", DNS2, M_DNS2, 0, [("192.168.10.80", 60)])
    truth = dict(packets=len(p), queries=[
        dict(qname="www.example.org", queries=1, answered=True, rcode=0, answers=[WEB], delay_ms=12.5),
        dict(qname="wwww.example.org", queries=1, answered=True, rcode=3, answers=[], delay_ms=8.0),
        dict(qname="intranet.campus.example", queries=3, answered=True, rcode=0, answers=["192.168.10.80"], delay_ms=3020.0, servers=[DNS1, DNS2])], protocols={"DNS": 8})
    return p, truth


# ---------------------------------------------------------------------------------- case 3: DHCP with a rogue server
def case3() -> Tuple[Pk, dict]:
    cm, xid = "02:00:00:00:0a:77", 0x3903F326
    opts_ok = [(1, ip4("255.255.255.0")), (3, ip4(GW)), (6, ip4(DNS1)), (51, struct.pack("!I", 86400)), (54, ip4(GW))]
    opts_rogue = [(1, ip4("255.255.255.0")), (3, ip4("192.168.10.250")), (6, ip4("8.8.8.8")), (51, struct.pack("!I", 3600)), (54, ip4("192.168.10.250"))]

    def to_client(src, msrc, ts, body):
        return (ts, eth(BC, msrc, 0x0800, _ip(src, "255.255.255.255", 17, udp(src, "255.255.255.255", 67, 68, body))))
    p: Pk = []
    p.append((T0, eth(BC, cm, 0x0800, _ip("0.0.0.0", "255.255.255.255", 17, udp("0.0.0.0", "255.255.255.255", 68, 67, dhcp(1, xid, cm, 1, options=[(55, bytes([1, 3, 6, 51]))]))))))
    p.append(to_client(GW, M_GW, T0 + 3 * MS, dhcp(2, xid, cm, 2, "192.168.10.101", GW, opts_ok)))
    p.append(to_client("192.168.10.250", "02:00:00:00:0a:fa", T0 + 6 * MS, dhcp(2, xid, cm, 2, "192.168.10.150", "192.168.10.250", opts_rogue)))
    p.append((T0 + 50 * MS, eth(BC, cm, 0x0800, _ip("0.0.0.0", "255.255.255.255", 17, udp("0.0.0.0", "255.255.255.255", 68, 67, dhcp(1, xid, cm, 3, options=[(50, ip4("192.168.10.101")), (54, ip4(GW))]))))))
    p.append(to_client(GW, M_GW, T0 + 53 * MS, dhcp(2, xid, cm, 5, "192.168.10.101", GW, opts_ok)))
    truth = dict(packets=5, sequence=["Discover", "Offer", "Offer", "Request", "Ack"], offers=[dict(server=GW, yiaddr="192.168.10.101", router=GW), dict(server="192.168.10.250", yiaddr="192.168.10.150", router="192.168.10.250")],
                 lease_s=86400, router=GW, dns=DNS1, mask="255.255.255.0", server=GW, rogue_server="192.168.10.250", protocols={"DHCP": 5})
    return p, truth


# ---------------------------------------------------------------------------------- case 4: HTTP session + refused connection
def case4() -> Tuple[Pk, dict]:
    p: Pk = []
    C, S, cp = PC1, WEB, 51000
    cs, ss = 1000, 5000
    req = b"GET /index.html HTTP/1.1\r\nHost: www.example.org\r\nUser-Agent: lab\r\nAccept: */*\r\n\r\n"
    body = (b"<html><body>CPE451 sample page. " + b"x" * 2900)[:2900]
    resp = b"HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: " + str(len(body)).encode() + b"\r\n\r\n" + body
    mg, ms_ = M_PC1, M_GW

    def c2s(ts, flags, seq, ack, pay=b"", opt=b"", dport=80, sport=cp):
        p.append((ts, eth(ms_, mg, 0x0800, _ip(C, S, 6, tcp(C, S, sport, dport, seq, ack, flags, pay, options=opt)))))

    def s2c(ts, flags, seq, ack, pay=b"", opt=b"", sport=80, dport=cp):
        p.append((ts, eth(mg, ms_, 0x0800, _ip(S, C, 6, tcp(S, C, sport, dport, seq, ack, flags, pay, options=opt)))))
    c2s(T0, SYN, cs, 0, opt=MSS_OPT)
    s2c(T0 + 40_000, SYN | ACK, ss, cs + 1, opt=MSS_OPT)
    c2s(T0 + 40_100, ACK, cs + 1, ss + 1)
    c2s(T0 + 40_200, PSH | ACK, cs + 1, ss + 1, req)
    s2c(T0 + 80_200, ACK, ss + 1, cs + 1 + len(req))
    segs = [resp[i:i + 1460] for i in range(0, len(resp), 1460)]
    seq = ss + 1
    for i, sg in enumerate(segs):
        s2c(T0 + 80_300 + 50 * i, PSH | ACK if i == len(segs) - 1 else ACK, seq, cs + 1 + len(req), sg)
        seq += len(sg)
    c2s(T0 + 120_500, ACK, cs + 1 + len(req), seq)
    s2c(T0 + 121_000, FIN | ACK, seq, cs + 1 + len(req))
    c2s(T0 + 121_100, ACK, cs + 1 + len(req), seq + 1)
    c2s(T0 + 121_200, FIN | ACK, cs + 1 + len(req), seq + 1)
    s2c(T0 + 161_300, ACK, seq + 1, cs + 2 + len(req))
    c2s(T0 + 2_000_000, SYN, 7000, 0, opt=MSS_OPT, dport=8080, sport=51001)
    s2c(T0 + 2_040_000, RST | ACK, 0, 7001, sport=8080, dport=51001)
    truth = dict(packets=len(p), streams=[
        dict(server=f"{S}:80", handshake=True, reset=False, syn_to_synack_ms=40.0, initial_rtt_ms=40.1, bytes_client=len(req), bytes_server=len(resp), retransmissions=0, dup_acks=0, closed_with_fin=True),
        dict(server=f"{S}:8080", handshake=False, reset=True, bytes_client=0, bytes_server=0)], http_response_bytes=len(resp), http_segments=len(segs), protocols={"TCP": 13, "HTTP": 2})
    return p, truth


# ---------------------------------------------------------------------------------- case 5: loss, duplicate ACKs, fast retransmit, RTO (captured at the SENDER)
def case5() -> Tuple[Pk, dict]:
    p: Pk = []
    C, S, cp = PC1, WEB, 52000
    cs, ss = 3000, 9000
    mss = 1460
    mg, ms_ = M_PC1, M_GW

    def s2c(ts, flags, seq, ack, pay=b""):
        p.append((ts, eth(mg, ms_, 0x0800, _ip(S, C, 6, tcp(S, C, 80, cp, seq, ack, flags, pay)))))

    def c2s(ts, flags, seq, ack, pay=b"", opt=b""):
        p.append((ts, eth(ms_, mg, 0x0800, _ip(C, S, 6, tcp(C, S, cp, 80, seq, ack, flags, pay, options=opt)))))
    c2s(T0, SYN, cs, 0, opt=MSS_OPT)
    s2c(T0 + 20_000, SYN | ACK, ss, cs + 1)
    c2s(T0 + 20_100, ACK, cs + 1, ss + 1)
    base = T0 + 20_200
    S0 = ss + 1
    seg = lambda i: S0 + mss * (i - 1)
    data = bytes(range(256)) * 6
    d = lambda i: data[:mss]
    # sender transmits 1..7 (4 is lost downstream but still visible at the sender)
    for i in range(1, 8):
        s2c(base + 100 * (i - 1), ACK, seg(i), cs + 1, d(i))
    a = lambda off, ackseq: c2s(base + off, ACK, cs + 1, ackseq)
    a(20_100, seg(3)); a(20_200, seg(4))                                  # cumulative ACKs for segs 1-2 and 3
    a(20_400, seg(4)); a(20_500, seg(4)); a(20_600, seg(4))               # 3 duplicate ACKs (segs 5,6,7 arrived, 4 missing)
    s2c(base + 20_650, ACK, seg(4), cs + 1, d(4))                         # fast retransmission (< 20 ms after last dup ACK)
    a(40_650, seg(8))                                                     # ACK jumps over 4..7
    for i in (8, 9, 10):                                                  # 10 is lost with nothing behind it
        s2c(base + 41_000 + 100 * (i - 8), ACK, seg(i), cs + 1, d(i))
    a(61_100, seg(10))
    s2c(base + 291_200, ACK, seg(10), cs + 1, d(10))                      # retransmission timeout (250 ms after the original)
    a(311_300, seg(11))
    truth = dict(packets=len(p), stream=dict(handshake=True, bytes_server=10 * mss, retransmissions=2, fast_retransmissions=1, timeout_retransmissions=1, dup_acks=3,
                                             initial_rtt_ms=20.1, syn_to_synack_ms=20.0, closed_with_fin=False), segments_sent=12, protocols={"TCP": len(p)})
    return p, truth


# ---------------------------------------------------------------------------------- case 6: 802.1Q trunk, OSPF hello mismatch, IPv6 ND
def case6() -> Tuple[Pk, dict]:
    p: Pk = []
    sw_mac, r1m, r2m, r3m = "02:00:00:00:00:a1", "02:00:00:00:01:01", "02:00:00:00:02:02", "02:00:00:00:03:03"
    OM = "01:00:5e:00:00:05"
    # ICMP in two VLANs on the trunk
    for i in range(3):
        ts = T0 + 500_000 * i
        p.append((ts, eth(M_GW, M_PC1, 0x0800, _ip(PC1, GW, 1, icmp_echo(True, 7, i + 1), ident=400 + i), vlan=10)))
        p.append((ts + 800, eth(M_PC1, M_GW, 0x0800, _ip(GW, PC1, 1, icmp_echo(False, 7, i + 1), ident=500 + i), vlan=10)))
    for i in range(2):
        ts = T0 + 2_000_000 + 400_000 * i
        p.append((ts, eth("02:00:00:00:14:01", "02:00:00:00:14:10", 0x0800, _ip("192.168.20.10", "192.168.20.1", 1, icmp_echo(True, 8, i + 1), ident=600 + i), vlan=20)))
        p.append((ts + 900, eth("02:00:00:00:14:10", "02:00:00:00:14:01", 0x0800, _ip("192.168.20.1", "192.168.20.10", 1, icmp_echo(False, 8, i + 1), ident=700 + i), vlan=20)))

    def hello(ts, rid, src, m, hello_s, dead_s, nbrs, dr="0.0.0.0", bdr="0.0.0.0"):
        body = ospf_hello(rid, "0.0.0.0", "255.255.255.248", hello_s, dead_s, nbrs, dr, bdr)
        p.append((ts, eth(OM, m, 0x0800, _ip(src, "224.0.0.5", 89, body, ttl=1, tos=0xC0))))
    hello(T0 + 100_000, "1.1.1.1", "10.0.0.1", r1m, 10, 40, [])
    hello(T0 + 3_100_000, "2.2.2.2", "10.0.0.2", r2m, 10, 40, ["1.1.1.1"])
    hello(T0 + 3_200_000, "3.3.3.3", "10.0.0.3", r3m, 5, 20, [])
    hello(T0 + 8_200_000, "3.3.3.3", "10.0.0.3", r3m, 5, 20, [])
    hello(T0 + 10_100_000, "1.1.1.1", "10.0.0.1", r1m, 10, 40, ["2.2.2.2"], "10.0.0.2", "10.0.0.1")
    hello(T0 + 13_100_000, "2.2.2.2", "10.0.0.2", r2m, 10, 40, ["1.1.1.1"], "10.0.0.2", "10.0.0.1")
    # IPv6 neighbour discovery in VLAN 20
    a, b = "fe80::210:1ff:fe00:1", "fe80::210:1ff:fe00:10"
    snm = "ff02::1:ff00:1"
    ns = icmpv6(b, snm, 135, 0, bytes(4) + ip6(a) + bytes([1, 1]) + bytes.fromhex("020000001410"))
    p.append((T0 + 15_000_000, eth("33:33:ff:00:00:01", "02:00:00:00:14:10", 0x86DD, ipv6(b, snm, 58, ns), vlan=20)))
    na = icmpv6(a, b, 136, 0, struct.pack("!I", 0x60000000) + ip6(a) + bytes([2, 1]) + bytes.fromhex("020000001401"))
    p.append((T0 + 15_000_600, eth("02:00:00:00:14:10", "02:00:00:00:14:01", 0x86DD, ipv6(a, b, 58, na), vlan=20)))
    p.sort(key=lambda x: x[0])
    truth = dict(packets=len(p), vlans=[10, 20], ospf=dict(hellos=6, routers=["1.1.1.1", "2.2.2.2", "3.3.3.3"], mismatch=True,
                                                         params={"1.1.1.1": dict(hello=10, dead=40), "2.2.2.2": dict(hello=10, dead=40), "3.3.3.3": dict(hello=5, dead=20)}),
                 nd=dict(solicitations=1, advertisements=1), echo_rtts_ms=[0.8, 0.8, 0.8, 0.9, 0.9], protocols={"ICMP": 10, "OSPF": 6, "ICMPv6": 2})
    return p, truth


CASES = [
    dict(id="C1", file="01_arp_icmp_unreachable.pcap", build=case1, title="First contact: ARP, ping and a host unreachable",
         scenario="A student cannot reach a server. The capture is taken on the student PC's wire.",
         filters=["arp", "icmp", "icmp.type == 3", "icmp.type == 8 || icmp.type == 0"],
         tasks=[("What does the ARP exchange resolve, and how long did it take (ms)?", "192.168.10.1 -> 02:00:00:00:0a:01 in 0.4 ms (frames 1-2)"),
                ("What are the four ping RTTs (ms)?", "1.2, 0.9, 1.1, 1.0"), ("What happened to the fifth echo request and who reported it?", "ICMP type 3 code 1 (host unreachable) from 192.168.10.1 after 3 s")]),
    dict(id="C2", file="02_dns_failures.pcap", build=case2, title="Name resolution: success, NXDOMAIN and a failing primary resolver",
         scenario="Users report that some names work and some do not.",
         filters=["dns", "dns.flags.rcode == 3", "dns.flags.response == 0", "dns.qry.name contains \"intranet\""],
         tasks=[("Which query returned NXDOMAIN and why?", "wwww.example.org - a typo"), ("How many times was intranet.campus.example queried and to which servers?", "3 times: .53 twice then .54"),
                ("How long did the user wait for the third name?", "about 3,020 ms from the first query")]),
    dict(id="C3", file="03_dhcp_rogue_server.pcap", build=case3, title="DHCP: DORA and a rogue server",
         scenario="A new laptop sometimes gets a gateway that does not exist.",
         filters=["dhcp", "dhcp.option.dhcp == 2", "bootp.option.dhcp == 2"],
         tasks=[("List the four message types in order and the transaction ID.", "Discover, Offer, Offer, Request, Ack; xid 0x3903f326"), ("Which offer is suspicious and why?", "the offer from 192.168.10.250: different gateway/DNS, 1-hour lease"),
                ("What lease, router and DNS did the legitimate server give?", "86400 s, 192.168.10.1, 192.168.10.53")]),
    dict(id="C4", file="04_http_session.pcap", build=case4, title="One web page: handshake, request, segmented response, close, and a refused port",
         scenario="Follow one web fetch end to end, then a connection to a closed port.",
         filters=["tcp.stream eq 0", "http", "tcp.flags.syn == 1 && tcp.flags.ack == 0", "tcp.flags.reset == 1"],
         tasks=[("What is the handshake RTT (SYN to final ACK)?", "40.1 ms"), ("How many bytes did the server send and in how many segments?", "2,966 bytes (headers + 2,900-byte body) in 3 segments of 1,460 + 1,460 + 46"),
                ("What happens on port 8080?", "SYN answered by RST,ACK after 40 ms - the port is closed")]),
    dict(id="C5", file="05_tcp_loss_recovery.pcap", build=case5, title="TCP loss recovery: duplicate ACKs, fast retransmit and a timeout",
         scenario="A download is slow. The capture is taken at the server (sender).",
         filters=["tcp.analysis.retransmission", "tcp.analysis.fast_retransmission", "tcp.analysis.duplicate_ack", "tcp.analysis.flags"],
         tasks=[("How many duplicate ACKs preceded the fast retransmission?", "3"), ("How long after the original did the timeout retransmission occur?", "250 ms"),
                ("How many retransmissions in total and how many unique payload bytes were delivered?", "2 retransmissions; 14,600 unique bytes")]),
    dict(id="C6", file="06_trunk_ospf_nd.pcap", build=case6, title="Trunk, OSPF neighbour that never forms, and IPv6 neighbour discovery",
         scenario="Capture on the switch-router trunk: two VLANs, an OSPF segment where one router will not become a neighbour.",
         filters=["vlan.id == 10", "ospf.msg.hello", "ospf.hello.hello_interval", "icmpv6.type == 135 || icmpv6.type == 136"],
         tasks=[("Which VLANs appear on the trunk?", "10 and 20"), ("Which router cannot form an adjacency and why?", "3.3.3.3 - hello 5 s / dead 20 s versus 10 s / 40 s on the others"),
                ("Which two ICMPv6 messages resolve a neighbour and which VLAN carries them?", "Neighbor Solicitation (135) and Advertisement (136) in VLAN 20")]),
]


def build_all(out_dir: str = OUT) -> Dict[str, dict]:
    os.makedirs(out_dir, exist_ok=True)
    keys = {}
    for c in CASES:
        pk, truth = c["build"]()
        write_pcap(os.path.join(out_dir, c["file"]), pk)
        keys[c["id"]] = dict(file=c["file"], title=c["title"], truth=truth)
    write_pcapng(os.path.join(out_dir, "04_http_session.pcapng"), case4()[0])        # same content in Wireshark's default save format
    json.dump(keys, open(os.path.join(out_dir, "answer_keys.json"), "w", encoding="utf-8"), indent=1)
    return keys


if __name__ == "__main__":
    k = build_all()
    print({v["file"]: v["truth"]["packets"] for v in k.values()})
