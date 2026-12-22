"""
pcap_tools.py - capture-file toolkit for the Wireshark labs (pure Python, standard library only).

  * writers/readers for classic pcap (what Wireshark calls "pcap") and pcapng (Wireshark's default save format)
  * packet builders with CORRECT checksums: Ethernet/802.1Q, ARP, IPv4, IPv6, ICMP, ICMPv6, UDP, TCP, DNS, DHCP, OSPF Hello
  * a dissector that independently re-verifies every checksum
  * an analyzer that reports facts comparable with Wireshark's Statistics / Analyze menus
    (protocol hierarchy, conversations, TCP streams with handshake/retransmission/dup-ACK analysis, DNS, DHCP, ICMP RTT, ARP, OSPF, "expert" findings)

HONESTY NOTE: files made here are SYNTHETIC captures, not recordings of a live network; they were validated with this module's own
independent parser, not with Wireshark itself (not installable in the build sandbox). The TCP/DNS analysis flags are an approximation
of Wireshark's, defined in the docstrings below; always compare with Wireshark on the same file.
"""
from __future__ import annotations

import ipaddress
import socket
import struct
from collections import Counter, OrderedDict
from typing import Dict, Iterable, List, Optional, Tuple

# =========================================================================== basics
def csum(data: bytes) -> int:
    """Internet checksum (RFC 1071) of data."""
    if len(data) % 2:
        data += b"\0"
    s = sum(struct.unpack(f"!{len(data) // 2}H", data))
    while s >> 16:
        s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF


def mac(s: str) -> bytes:
    return bytes(int(x, 16) for x in s.split(":"))


def macs(b: bytes) -> str:
    return ":".join(f"{x:02x}" for x in b)


def ip4(s: str) -> bytes:
    return socket.inet_aton(s)


def ip6(s: str) -> bytes:
    return socket.inet_pton(socket.AF_INET6, s)


# =========================================================================== builders
def eth(dst: str, src: str, ethertype: int, payload: bytes, vlan: Optional[int] = None, prio: int = 0) -> bytes:
    hdr = mac(dst) + mac(src)
    if vlan is not None:
        hdr += struct.pack("!HH", 0x8100, (prio << 13) | vlan)
    return hdr + struct.pack("!H", ethertype) + payload


def arp(op: int, smac: str, sip: str, tmac: str, tip: str) -> bytes:
    return struct.pack("!HHBBH", 1, 0x0800, 6, 4, op) + mac(smac) + ip4(sip) + mac(tmac) + ip4(tip)


def ipv4(src: str, dst: str, proto: int, payload: bytes, ttl: int = 64, ident: int = 0, flags: int = 0x4000, tos: int = 0) -> bytes:
    h = struct.pack("!BBHHHBBH4s4s", 0x45, tos, 20 + len(payload), ident, flags, ttl, proto, 0, ip4(src), ip4(dst))
    return h[:10] + struct.pack("!H", csum(h)) + h[12:] + payload


def ipv6(src: str, dst: str, nh: int, payload: bytes, hlim: int = 255) -> bytes:
    return struct.pack("!IHBB", 6 << 28, len(payload), nh, hlim) + ip6(src) + ip6(dst) + payload


def icmp(type_: int, code: int, rest: bytes) -> bytes:
    h = struct.pack("!BBH", type_, code, 0) + rest
    return h[:2] + struct.pack("!H", csum(h)) + h[4:]


def icmp_echo(request: bool, ident: int, seq: int, data: bytes = b"abcdefghijklmnopqrstuvwabcdefghi") -> bytes:
    return icmp(8 if request else 0, 0, struct.pack("!HH", ident, seq) + data)


def _pseudo4(src: str, dst: str, proto: int, length: int) -> bytes:
    return ip4(src) + ip4(dst) + struct.pack("!BBH", 0, proto, length)


def _pseudo6(src: str, dst: str, nh: int, length: int) -> bytes:
    return ip6(src) + ip6(dst) + struct.pack("!IBBBB", length, 0, 0, 0, nh)


def udp(src: str, dst: str, sport: int, dport: int, payload: bytes, v6: bool = False) -> bytes:
    ln = 8 + len(payload)
    h = struct.pack("!HHHH", sport, dport, ln, 0) + payload
    ps = _pseudo6(src, dst, 17, ln) if v6 else _pseudo4(src, dst, 17, ln)
    c = csum(ps + h) or 0xFFFF
    return h[:6] + struct.pack("!H", c) + h[8:]


def tcp(src: str, dst: str, sport: int, dport: int, seq: int, ack: int, flags: int, payload: bytes = b"", win: int = 64240, options: bytes = b"") -> bytes:
    off = (20 + len(options)) // 4
    h = struct.pack("!HHIIBBHHH", sport, dport, seq & 0xFFFFFFFF, ack & 0xFFFFFFFF, off << 4, flags, win, 0, 0) + options + payload
    c = csum(_pseudo4(src, dst, 6, len(h)) + h)
    return h[:16] + struct.pack("!H", c) + h[18:]


FIN, SYN, RST, PSH, ACK = 0x01, 0x02, 0x04, 0x08, 0x10
MSS_OPT = b"\x02\x04\x05\xb4"


def icmpv6(src: str, dst: str, type_: int, code: int, body: bytes) -> bytes:
    h = struct.pack("!BBH", type_, code, 0) + body
    c = csum(_pseudo6(src, dst, 58, len(h)) + h)
    return h[:2] + struct.pack("!H", c) + h[4:]


def _qname(name: str) -> bytes:
    return b"".join(bytes([len(p)]) + p.encode() for p in name.rstrip(".").split(".")) + b"\0"


def dns(txid: int, qname: str, response: bool = False, rcode: int = 0, answers: Iterable[Tuple[str, int]] = (), qtype: int = 1) -> bytes:
    """answers = [(ipv4, ttl)] for A records (name compressed to the question)."""
    answers = list(answers)
    flags = (0x8180 if response else 0x0100) | rcode
    h = struct.pack("!HHHHHH", txid, flags, 1, len(answers), 0, 0) + _qname(qname) + struct.pack("!HH", qtype, 1)
    for ipaddr, ttl in answers:
        h += struct.pack("!HHHIH", 0xC00C, 1, 1, ttl, 4) + ip4(ipaddr)
    return h


def dhcp(op: int, xid: int, client_mac: str, msg_type: int, yiaddr: str = "0.0.0.0", siaddr: str = "0.0.0.0", options: Optional[List[Tuple[int, bytes]]] = None) -> bytes:
    h = struct.pack("!BBBBIHH4s4s4s4s", op, 1, 6, 0, xid, 0, 0x8000, ip4("0.0.0.0"), ip4(yiaddr), ip4(siaddr), ip4("0.0.0.0")) + mac(client_mac) + bytes(10) + bytes(64) + bytes(128)
    opts = bytes([53, 1, msg_type])
    for code, val in (options or []):
        opts += bytes([code, len(val)]) + val
    return h + b"\x63\x82\x53\x63" + opts + b"\xff"


def ospf_hello(router_id: str, area: str, mask: str, hello: int, dead: int, neighbors: Iterable[str] = (), dr: str = "0.0.0.0", bdr: str = "0.0.0.0", prio: int = 1) -> bytes:
    nb = b"".join(ip4(n) for n in neighbors)
    body = ip4(mask) + struct.pack("!HBBI", hello, 0x02, prio, dead) + ip4(dr) + ip4(bdr) + nb
    hdr = struct.pack("!BBH4s4sHH8s", 2, 1, 24 + len(body), ip4(router_id), ip4(area), 0, 0, bytes(8))
    c = csum(hdr + body)                                   # checksum field is 0 here; the 8-byte auth field is zero, so including it changes nothing
    return hdr[:12] + struct.pack("!H", c) + hdr[14:] + body


# =========================================================================== file I/O
def write_pcap(path: str, packets: Iterable[Tuple[int, bytes]], linktype: int = 1) -> int:
    """packets = [(timestamp_in_microseconds, frame_bytes)]. Returns packet count."""
    n = 0
    with open(path, "wb") as f:
        f.write(struct.pack("<IHHiIII", 0xA1B2C3D4, 2, 4, 0, 0, 65535, linktype))
        for t_us, data in packets:
            f.write(struct.pack("<IIII", t_us // 1_000_000, t_us % 1_000_000, len(data), len(data)) + data)
            n += 1
    return n


def write_pcapng(path: str, packets: Iterable[Tuple[int, bytes]], linktype: int = 1) -> int:
    def block(btype: int, body: bytes) -> bytes:
        pad = (-len(body)) % 4
        total = 12 + len(body) + pad
        return struct.pack("<II", btype, total) + body + bytes(pad) + struct.pack("<I", total)
    out = block(0x0A0D0D0A, struct.pack("<IHHq", 0x1A2B3C4D, 1, 0, -1))
    out += block(1, struct.pack("<HHI", linktype, 0, 65535))                      # default if_tsresol = 10^-6
    n = 0
    for t_us, data in packets:
        out += block(6, struct.pack("<IIIII", 0, t_us >> 32, t_us & 0xFFFFFFFF, len(data), len(data)) + data)
        n += 1
    open(path, "wb").write(out)
    return n


def read_capture_bytes(data: bytes) -> List["Packet"]:
    """Same as read_capture() for an in-memory file (e.g. an upload in the web app)."""
    import tempfile, os
    fd, path = tempfile.mkstemp(suffix=".cap")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        return read_capture(path)
    finally:
        os.unlink(path)


class Packet:
    __slots__ = ("ts", "data", "linktype", "number")

    def __init__(self, ts: float, data: bytes, linktype: int = 1, number: int = 0):
        self.ts, self.data, self.linktype, self.number = ts, data, linktype, number


def read_capture(path: str) -> List[Packet]:
    """Read classic pcap (either byte order, micro/nanosecond) or pcapng (SHB/IDB/EPB/SPB, if_tsresol)."""
    raw = open(path, "rb").read()
    if len(raw) < 12:
        raise ValueError("file too short to be a capture")
    magic = raw[:4]
    pk: List[Packet] = []
    if magic in (b"\xd4\xc3\xb2\xa1", b"\xa1\xb2\xc3\xd4", b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d"):
        endian = "<" if magic in (b"\xd4\xc3\xb2\xa1", b"\x4d\x3c\xb2\xa1") else ">"
        nano = magic in (b"\x4d\x3c\xb2\xa1", b"\xa1\xb2\x3c\x4d")
        _, _, _, _, _, linktype = struct.unpack(endian + "HHiIII", raw[4:24])
        pos = 24
        while pos + 16 <= len(raw):
            sec, frac, caplen, _ = struct.unpack(endian + "IIII", raw[pos:pos + 16])
            data = raw[pos + 16:pos + 16 + caplen]
            pos += 16 + caplen
            pk.append(Packet(sec + frac / (1e9 if nano else 1e6), data, linktype, len(pk) + 1))
        return pk
    if magic == b"\x0a\x0d\x0d\x0a":
        endian = "<" if raw[8:12] == b"\x4d\x3c\x2b\x1a" else ">"
        pos, ifaces = 0, []
        while pos + 12 <= len(raw):
            btype, blen = struct.unpack(endian + "II", raw[pos:pos + 8])
            if blen < 12 or pos + blen > len(raw):
                raise ValueError("truncated pcapng block")
            body = raw[pos + 8:pos + blen - 4]
            if btype == 1:                                                      # Interface Description
                lt = struct.unpack(endian + "H", body[:2])[0]
                res, o = 1e-6, 8
                while o + 4 <= len(body):
                    code, ln = struct.unpack(endian + "HH", body[o:o + 4])
                    if code == 0:
                        break
                    if code == 9:
                        v = body[o + 4]
                        res = 2.0 ** -(v & 0x7F) if v & 0x80 else 10.0 ** -v
                    o += 4 + ln + (-ln) % 4
                ifaces.append((lt, res))
            elif btype == 6:                                                    # Enhanced Packet
                ifid, hi, lo, cap, _ = struct.unpack(endian + "IIIII", body[:20])
                lt, res = ifaces[ifid]
                pk.append(Packet(((hi << 32) | lo) * res, body[20:20 + cap], lt, len(pk) + 1))
            elif btype == 3:                                                    # Simple Packet
                olen = struct.unpack(endian + "I", body[:4])[0]
                lt, res = ifaces[0]
                pk.append(Packet(0.0, body[4:4 + olen], lt, len(pk) + 1))
            pos += blen
        return pk
    raise ValueError("not a pcap/pcapng file")


# =========================================================================== dissector
def dissect(p: Packet) -> dict:
    """Decode one Ethernet frame into a dict of layers, verifying checksums. Unknown payloads are left undecoded."""
    d = dict(n=p.number, ts=p.ts, len=len(p.data), layers=[], errors=[])
    b = p.data
    if len(b) < 14:
        d["errors"].append("runt frame")
        return d
    dst, src, et = macs(b[:6]), macs(b[6:12]), struct.unpack("!H", b[12:14])[0]
    d["eth"] = dict(dst=dst, src=src)
    off = 14
    d["layers"].append("eth")
    if et == 0x8100:
        tci, et = struct.unpack("!HH", b[14:18])
        d["vlan"] = dict(id=tci & 0xFFF, prio=tci >> 13)
        d["layers"].append("vlan")
        off = 18
    d["ethertype"] = et
    pl = b[off:]
    if et == 0x0806 and len(pl) >= 28:
        hw, pr, hl, pl_, op = struct.unpack("!HHBBH", pl[:8])
        d["arp"] = dict(op=op, smac=macs(pl[8:14]), sip=socket.inet_ntoa(pl[14:18]), tmac=macs(pl[18:24]), tip=socket.inet_ntoa(pl[24:28]))
        d["layers"].append("arp")
    elif et == 0x0800 and len(pl) >= 20:
        ihl = (pl[0] & 15) * 4
        tl = struct.unpack("!H", pl[2:4])[0]
        ipd = dict(src=socket.inet_ntoa(pl[12:16]), dst=socket.inet_ntoa(pl[16:20]), proto=pl[9], ttl=pl[8], id=struct.unpack("!H", pl[4:6])[0],
                   flags=pl[6] >> 5, frag=struct.unpack("!H", pl[6:8])[0] & 0x1FFF, total=tl, hdr_ok=csum(pl[:ihl]) == 0)
        d["ip"] = ipd
        d["layers"].append("ip")
        if not ipd["hdr_ok"]:
            d["errors"].append("bad IPv4 header checksum")
        _l4(d, ipd["proto"], pl[ihl:tl], ipd["src"], ipd["dst"], False)
    elif et == 0x86DD and len(pl) >= 40:
        pls, nh, hl = struct.unpack("!HBB", pl[4:8])
        ipd = dict(src=socket.inet_ntop(socket.AF_INET6, pl[8:24]), dst=socket.inet_ntop(socket.AF_INET6, pl[24:40]), proto=nh, ttl=hl, v6=True)
        d["ip"] = ipd
        d["layers"].append("ip6")
        _l4(d, nh, pl[40:40 + pls], ipd["src"], ipd["dst"], True)
    return d


def _l4(d: dict, proto: int, seg: bytes, src: str, dst: str, v6: bool) -> None:
    ps = (lambda n, pr: _pseudo6(src, dst, pr, n)) if v6 else (lambda n, pr: _pseudo4(src, dst, pr, n))
    if proto == 1 and len(seg) >= 8:
        d["icmp"] = dict(type=seg[0], code=seg[1], ident=struct.unpack("!H", seg[4:6])[0], seq=struct.unpack("!H", seg[6:8])[0], ok=csum(seg) == 0, body=seg[8:])
        d["layers"].append("icmp")
        if not d["icmp"]["ok"]:
            d["errors"].append("bad ICMP checksum")
    elif proto == 58 and len(seg) >= 4:
        d["icmp6"] = dict(type=seg[0], code=seg[1], ok=csum(ps(len(seg), 58) + seg) == 0, body=seg[4:])
        d["layers"].append("icmp6")
        if not d["icmp6"]["ok"]:
            d["errors"].append("bad ICMPv6 checksum")
    elif proto == 17 and len(seg) >= 8:
        sp, dp, ln, ck = struct.unpack("!HHHH", seg[:8])
        u = dict(sport=sp, dport=dp, len=ln, ok=(ck == 0 and not v6) or csum(ps(len(seg), 17) + seg) == 0, payload=seg[8:ln])
        d["udp"] = u
        d["layers"].append("udp")
        if not u["ok"]:
            d["errors"].append("bad UDP checksum")
        if 53 in (sp, dp):
            _dns(d, u["payload"])
        elif {sp, dp} == {67, 68}:
            _dhcp(d, u["payload"])
    elif proto == 6 and len(seg) >= 20:
        sp, dp, sq, ak, off, fl, win = struct.unpack("!HHIIBBH", seg[:16])
        t = dict(sport=sp, dport=dp, seq=sq, ack=ak, flags=fl, win=win, payload=seg[(off >> 4) * 4:], ok=csum(ps(len(seg), 6) + seg) == 0)
        d["tcp"] = t
        d["layers"].append("tcp")
        if not t["ok"]:
            d["errors"].append("bad TCP checksum")
        if t["payload"][:4] in (b"GET ", b"POST", b"HTTP", b"HEAD"):
            d["layers"].append("http")
    elif proto == 89 and len(seg) >= 24:
        ln = struct.unpack("!H", seg[2:4])[0]
        o = dict(type=seg[1], rid=socket.inet_ntoa(seg[4:8]), area=socket.inet_ntoa(seg[8:12]), ok=csum(seg[:ln]) == 0)
        if o["type"] == 1 and ln >= 44:
            o.update(mask=socket.inet_ntoa(seg[24:28]), hello=struct.unpack("!H", seg[28:30])[0], dead=struct.unpack("!I", seg[32:36])[0],
                     neighbors=[socket.inet_ntoa(seg[i:i + 4]) for i in range(44, ln, 4)])
        d["ospf"] = o
        d["layers"].append("ospf")
        if not o["ok"]:
            d["errors"].append("bad OSPF checksum")


def _dns(d: dict, pl: bytes) -> None:
    if len(pl) < 12:
        return
    txid, flags, qd, an = struct.unpack("!HHHH", pl[:8])
    pos, labels = 12, []
    while pos < len(pl) and pl[pos]:
        labels.append(pl[pos + 1:pos + 1 + pl[pos]].decode(errors="replace"))
        pos += 1 + pl[pos]
    pos += 1
    qtype = struct.unpack("!H", pl[pos:pos + 2])[0] if pos + 2 <= len(pl) else 0
    pos += 4
    answers = []
    for _ in range(an):
        if pos + 12 > len(pl):
            break
        pos += 2
        t, _c, ttl, rl = struct.unpack("!HHIH", pl[pos:pos + 10])
        pos += 10
        if t == 1 and rl == 4:
            answers.append((socket.inet_ntoa(pl[pos:pos + 4]), ttl))
        pos += rl
    d["dns"] = dict(id=txid, response=bool(flags & 0x8000), rcode=flags & 0xF, qname=".".join(labels), qtype=qtype, answers=answers)
    d["layers"].append("dns")


def _dhcp(d: dict, pl: bytes) -> None:
    if len(pl) < 240 or pl[236:240] != b"\x63\x82\x53\x63":
        return
    op, xid = pl[0], struct.unpack("!I", pl[4:8])[0]
    o, pos, opts = pl[240:], 0, {}
    while pos < len(o) and o[pos] != 255:
        if o[pos] == 0:
            pos += 1
            continue
        code, ln = o[pos], o[pos + 1]
        opts[code] = o[pos + 2:pos + 2 + ln]
        pos += 2 + ln
    d["dhcp"] = dict(op=op, xid=xid, yiaddr=socket.inet_ntoa(pl[16:20]), chaddr=macs(pl[28:34]), msgtype=opts.get(53, b"\0")[0],
                     lease=struct.unpack("!I", opts[51])[0] if 51 in opts else None, router=socket.inet_ntoa(opts[3][:4]) if 3 in opts else None,
                     dns=socket.inet_ntoa(opts[6][:4]) if 6 in opts else None, mask=socket.inet_ntoa(opts[1]) if 1 in opts else None,
                     server=socket.inet_ntoa(opts[54]) if 54 in opts else None, requested=socket.inet_ntoa(opts[50]) if 50 in opts else None)
    d["layers"].append("dhcp")


# =========================================================================== analyzer
DHCP_NAMES = {1: "Discover", 2: "Offer", 3: "Request", 4: "Decline", 5: "Ack", 6: "Nak", 7: "Release", 8: "Inform"}


def analyze(packets: List[Packet]) -> dict:
    """Facts comparable with Wireshark's Statistics and Analyze menus. TCP/DNS flags are APPROXIMATIONS of Wireshark's (see comments)."""
    D = [dissect(p) for p in packets]
    top = Counter()
    conv: "OrderedDict" = OrderedDict()
    for d in D:
        if "dns" in d["layers"]: top["DNS"] += 1
        elif "dhcp" in d["layers"]: top["DHCP"] += 1
        elif "ospf" in d["layers"]: top["OSPF"] += 1
        elif "http" in d["layers"]: top["HTTP"] += 1
        elif "tcp" in d["layers"]: top["TCP"] += 1
        elif "udp" in d["layers"]: top["UDP"] += 1
        elif "icmp6" in d["layers"]: top["ICMPv6"] += 1
        elif "icmp" in d["layers"]: top["ICMP"] += 1
        elif "arp" in d["layers"]: top["ARP"] += 1
        else: top["Other"] += 1
        if "ip" in d:
            key = tuple(sorted((d["ip"]["src"], d["ip"]["dst"])))
            c = conv.setdefault(key, [0, 0]); c[0] += 1; c[1] += d["len"]
    R = dict(packets=len(D), duration=round(D[-1]["ts"] - D[0]["ts"], 6) if D else 0.0, bytes=sum(d["len"] for d in D), protocols=dict(top),
             conversations=[dict(a=k[0], b=k[1], packets=v[0], bytes=v[1]) for k, v in conv.items()],
             vlans=sorted({d["vlan"]["id"] for d in D if "vlan" in d}), expert=[])
    ex = R["expert"]
    for d in D:
        for e in d["errors"]:
            ex.append(f"#{d['n']}: {e}")
    # ---- ARP
    reqs = [d for d in D if "arp" in d and d["arp"]["op"] == 1]
    reps = [d for d in D if "arp" in d and d["arp"]["op"] == 2]
    owners: Dict[str, set] = {}
    for d in reps:
        owners.setdefault(d["arp"]["sip"], set()).add(d["arp"]["smac"])
    R["arp"] = dict(requests=len(reqs), replies=len(reps), conflicts={ip: sorted(m) for ip, m in owners.items() if len(m) > 1})
    for ip, m in R["arp"]["conflicts"].items():
        ex.append(f"duplicate IP {ip} claimed by {', '.join(m)}")
    # ---- ICMP echo and errors
    echo = {}
    rtts, unreach = [], []
    for d in D:
        if "icmp" in d:
            ic = d["icmp"]
            if ic["type"] == 8: echo[(d["ip"]["src"], d["ip"]["dst"], ic["ident"], ic["seq"])] = d["ts"]
            elif ic["type"] == 0:
                k = (d["ip"]["dst"], d["ip"]["src"], ic["ident"], ic["seq"])
                if k in echo: rtts.append(round((d["ts"] - echo.pop(k)) * 1000, 3))
            elif ic["type"] == 3: unreach.append(dict(n=d["n"], code=ic["code"], from_=d["ip"]["src"]))
    R["icmp"] = dict(echo_rtts_ms=rtts, unanswered=len(echo), unreachable=unreach)
    for u in unreach:
        ex.append(f"#{u['n']}: ICMP destination unreachable (code {u['code']}) from {u['from_']}")
    # ---- DNS transactions (query matched to response by id + client/server pair)
    tx: "OrderedDict" = OrderedDict()
    for d in D:
        if "dns" in d["layers"] and "ip" in d:
            q = d["dns"]
            client, server = (d["ip"]["dst"], d["ip"]["src"]) if q["response"] else (d["ip"]["src"], d["ip"]["dst"])
            t = tx.setdefault((q["id"], client, q["qname"]), dict(id=q["id"], qname=q["qname"], client=client, queries=0, servers=set(), response=None, t0=d["ts"]))
            if q["response"]:
                t["response"] = dict(rcode=q["rcode"], answers=q["answers"], server=server, delay_ms=round((d["ts"] - t["t0"]) * 1000, 3))
            else:
                t["queries"] += 1; t["servers"].add(server)
    R["dns"] = [dict(id=t["id"], qname=t["qname"], queries=t["queries"], servers=sorted(t["servers"]), answered=t["response"] is not None,
                     rcode=t["response"]["rcode"] if t["response"] else None, answers=[a[0] for a in t["response"]["answers"]] if t["response"] else [],
                     delay_ms=t["response"]["delay_ms"] if t["response"] else None) for t in tx.values()]
    for t in R["dns"]:
        if t["rcode"] == 3: ex.append(f"DNS NXDOMAIN for {t['qname']}")
        if t["queries"] > 1: ex.append(f"DNS query for {t['qname']} sent {t['queries']} times")
        if not t["answered"]: ex.append(f"DNS query for {t['qname']} never answered")
    # ---- DHCP
    dh = [(DHCP_NAMES.get(d["dhcp"]["msgtype"], "?"), d["dhcp"]) for d in D if "dhcp" in d]
    ack = next((x for n, x in dh if n == "Ack"), None)
    offers = [dict(server=x["server"], yiaddr=x["yiaddr"], router=x["router"]) for n, x in dh if n == "Offer"]
    if len({o["server"] for o in offers}) > 1:
        ex.append("DHCP: offers from more than one server (" + ", ".join(sorted({o["server"] for o in offers})) + ") - possible rogue DHCP server")
    R["dhcp"] = dict(sequence=[n for n, _ in dh], xids=sorted({x["xid"] for _, x in dh}), offers=offers, offered=next((x["yiaddr"] for n, x in dh if n == "Offer"), None),
                     lease_s=ack["lease"] if ack else None, router=ack["router"] if ack else None, dns=ack["dns"] if ack else None, mask=ack["mask"] if ack else None,
                     server=ack["server"] if ack else None)
    # ---- TCP streams (4-tuple). Retransmission = data segment whose bytes were already sent in that direction (approximates tcp.analysis.retransmission);
    # 'fast' when >=3 duplicate ACKs from the peer were seen and the segment follows within 20 ms of the last one (approximates tcp.analysis.fast_retransmission).
    streams: "OrderedDict" = OrderedDict()
    for d in D:
        if "tcp" not in d: continue
        t, ip = d["tcp"], d["ip"]
        a, b = (ip["src"], t["sport"]), (ip["dst"], t["dport"])
        key = tuple(sorted([a, b]))
        s = streams.setdefault(key, dict(client=None, server=None, syn=None, synack=None, ack3=None, bytes={}, maxend={}, retrans=[], dup=0, rst=0, fin=0, dupstate={}, pkts=0, first=d["ts"], last=d["ts"]))
        s["pkts"] += 1; s["last"] = d["ts"]
        fl = t["flags"]
        if fl & SYN and not fl & ACK: s["client"], s["server"], s["syn"] = a, b, d["ts"]
        elif fl & SYN and fl & ACK: s["synack"] = d["ts"]
        elif fl & ACK and s["syn"] is not None and s["synack"] is not None and s["ack3"] is None and not t["payload"]: s["ack3"] = d["ts"]
        if fl & RST: s["rst"] += 1
        if fl & FIN: s["fin"] += 1
        n = len(t["payload"])
        st = s["dupstate"].setdefault(a, dict(last_ack=None, count=0, last_ts=None))
        peer = s["dupstate"].setdefault(b, dict(last_ack=None, count=0, last_ts=None))
        if n == 0 and fl & ACK and not fl & (SYN | FIN | RST):
            if st["last_ack"] == t["ack"] and s["maxend"].get(b, 0) > t["ack"]:
                st["count"] += 1; s["dup"] += 1; st["last_ts"] = d["ts"]
            else:
                st["last_ack"], st["count"] = t["ack"], 0
        if n:
            end = t["seq"] + n
            if end <= s["maxend"].get(a, 0):
                fast = peer["count"] >= 3 and peer["last_ts"] is not None and d["ts"] - peer["last_ts"] <= 0.020
                s["retrans"].append(dict(n=d["n"], seq=t["seq"], kind="fast" if fast else "timeout"))
                ex.append(f"#{d['n']}: TCP {'fast ' if fast else ''}retransmission seq={t['seq']}")
            else:
                s["bytes"][a] = s["bytes"].get(a, 0) + n
            s["maxend"][a] = max(s["maxend"].get(a, 0), end)
            peer["count"], peer["last_ack"] = 0, None
    R["tcp"] = []
    for k, s in streams.items():
        c, sv = s["client"] or k[0], s["server"] or k[1]
        R["tcp"].append(dict(client=f"{c[0]}:{c[1]}", server=f"{sv[0]}:{sv[1]}", handshake=bool(s["syn"] and s["synack"] and s["ack3"]), reset=s["rst"] > 0,
                             syn_to_synack_ms=round((s["synack"] - s["syn"]) * 1000, 3) if s["syn"] and s["synack"] else None,
                             initial_rtt_ms=round((s["ack3"] - s["syn"]) * 1000, 3) if s["syn"] and s["ack3"] else None,
                             bytes_client=s["bytes"].get(c, 0), bytes_server=s["bytes"].get(sv, 0), retransmissions=len(s["retrans"]),
                             fast_retransmissions=sum(r["kind"] == "fast" for r in s["retrans"]), timeout_retransmissions=sum(r["kind"] == "timeout" for r in s["retrans"]),
                             dup_acks=s["dup"], closed_with_fin=s["fin"] >= 2, packets=s["pkts"], duration_s=round(s["last"] - s["first"], 6)))
        if s["rst"] and not (s["synack"]): ex.append(f"TCP connection {c[0]}:{c[1]} -> {sv[0]}:{sv[1]} refused (RST)")
        if s["dup"]: ex.append(f"TCP {s['dup']} duplicate ACK(s) on {c[0]}:{c[1]} <-> {sv[0]}:{sv[1]}")
    # ---- OSPF hellos
    hellos = [(d["ospf"], d["vlan"]["id"] if "vlan" in d else None) for d in D if "ospf" in d and d["ospf"]["type"] == 1]
    rid_params = {}
    for o, _v in hellos:
        rid_params[o["rid"]] = (o["hello"], o["dead"], o["area"], o["mask"])
    R["ospf"] = dict(hellos=len(hellos), routers=sorted(rid_params), params={r: dict(hello=v[0], dead=v[1], area=v[2], mask=v[3]) for r, v in sorted(rid_params.items())},
                     neighbors_seen=sorted({(o["rid"], n) for o, _ in hellos for n in o["neighbors"]}))
    if len({(v[0], v[1], v[2]) for v in rid_params.values()}) > 1:
        R["ospf"]["mismatch"] = True
        ex.append("OSPF hello/dead/area parameters differ between routers: no adjacency can form with the odd one out")
    else:
        R["ospf"]["mismatch"] = False
    # ---- IPv6 neighbour discovery
    R["nd"] = dict(solicitations=sum(1 for d in D if "icmp6" in d and d["icmp6"]["type"] == 135), advertisements=sum(1 for d in D if "icmp6" in d and d["icmp6"]["type"] == 136))
    return R
