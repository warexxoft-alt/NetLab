"""
labgrade.py - check what a student pastes back from the REAL tools.

  * grade_branch(...)      : `show running-config` text from Packet Tracer devices BR-R1 / BR-SW1 / ISP-R  vs the scenario-A model
  * check_* functions      : command OUTPUT (ping, show vlan brief, show ip route, show access-lists, show ip nat translations,
                             VPCS ping/trace, FRR 'show ip ospf neighbor')
  * expected_ttl / expected_trace : evidence expected in GNS3 scenario B, derived from the model, before and after a link failure

Every check returns {id, device, desc, ok, hint}. These are textual checks of pasted evidence: they cannot prove the student ran the
tool, only that the pasted text is consistent with a correct build. Output formats are the usual IOS / VPCS / FRR layouts; if a tool
version prints something slightly different, the check says what it could not find rather than guessing.
"""
from __future__ import annotations

import ipaddress
import re
from typing import Dict, List

import config_lint as cl
import netmodel as N


def _c(id_, device, desc, ok, hint=""):
    return dict(id=id_, device=device, desc=desc, ok=bool(ok), hint=hint)


def _wild_covers(rule: str, net: str) -> bool:
    """'permit 192.168.0.0 0.0.255.255' covers network `net`?"""
    w = rule.split()
    if w[0] != "permit" or len(w) < 3:
        return False
    p = cl.wildcard_to_prefix(w[2])
    return p is not None and ipaddress.ip_network(net).subnet_of(ipaddress.ip_network(f"{w[1]}/{p}", strict=False))


# =========================================================================== running-config grader (scenario A)
def grade_branch(configs: Dict[str, str]) -> List[dict]:
    B = N.BRANCH
    out: List[dict] = []
    P = {d: cl.parse(configs.get(d, "")) for d in N.BRANCH_DEVICES}
    r, sw, isp = P["BR-R1"], P["BR-SW1"], P["ISP-R"]
    for dev in N.BRANCH_DEVICES:
        out.append(_c(f"{dev}-present", dev, f"{dev} configuration supplied and hostname {dev}", bool(configs.get(dev)) and P[dev]["hostname"] == dev, "paste the full `show running-config` of this device"))
    ifs = r["interfaces"]
    out.append(_c("r1-trunk-up", "BR-R1", "G0/0 is not administratively shut down", "GigabitEthernet0/0" in ifs and ifs["GigabitEthernet0/0"]["admin_down"] is not True, "interface g0/0 -> no shutdown"))
    for v, (name, pre) in B["vlans"].items():
        i = ifs.get(f"GigabitEthernet0/0.{v}")
        ok = bool(i and i["dot1q"] == v and i["ip4"] == (f"{pre}.1", N.MASK24))
        out.append(_c(f"r1-subif-{v}", "BR-R1", f"sub-interface G0/0.{v}: dot1Q {v}, {pre}.1/24 ({name})", ok, f"encapsulation dot1Q {v} then ip address {pre}.1 {N.MASK24}"))
    i10 = ifs.get("GigabitEthernet0/0.10")
    out.append(_c("r1-acl-attached", "BR-R1", "STUDENT-IN applied inbound on G0/0.10", bool(i10 and i10["acl4"] == ("STUDENT-IN", "in")), "ip access-group STUDENT-IN in (on the student sub-interface)"))
    rules = r["acls"].get("STUDENT-IN", {}).get("rules", [])
    deny_first = bool(rules) and rules[0].split()[:6] == ["deny", "ip", "192.168.10.0", "0.0.0.255", "192.168.30.0", "0.0.0.255"]
    out.append(_c("r1-acl-order", "BR-R1", "STUDENT-IN denies students -> management BEFORE a permit", deny_first and any(x.startswith("permit ip any any") for x in rules[1:]), "first-match: deny line first, `permit ip any any` last (implicit deny otherwise)"))
    out.append(_c("r1-nat-inside", "BR-R1", "all three VLAN sub-interfaces are `ip nat inside`", all(ifs.get(f"GigabitEthernet0/0.{v}", {}).get("nat") == "inside" for v in B["vlans"]), "ip nat inside on each sub-interface"))
    wan = ifs.get("GigabitEthernet0/1")
    out.append(_c("r1-nat-outside", "BR-R1", "G0/1 is `ip nat outside` with 203.0.113.2/30", bool(wan and wan["nat"] == "outside" and wan["ip4"] == (B["br_wan"], "255.255.255.252")), "ip address 203.0.113.2 255.255.255.252 / ip nat outside"))
    nat_ok = any(n["acl"] == "1" and n["interface"] == "GigabitEthernet0/1" and n["overload"] for n in r["nat_rules"])
    out.append(_c("r1-nat-rule", "BR-R1", "ip nat inside source list 1 interface G0/1 overload", nat_ok, "ip nat inside source list 1 interface GigabitEthernet0/1 overload"))
    acl1 = r["acls_num"].get("1", [])
    out.append(_c("r1-nat-acl", "BR-R1", "access-list 1 permits all three inside networks", all(any(_wild_covers(x, f"{pre}.0/24") for x in acl1) for _n, pre in B["vlans"].values()), "access-list 1 permit 192.168.0.0 0.0.255.255"))
    out.append(_c("r1-default-route", "BR-R1", f"default route via the ISP ({B['isp_wan']})", ("0.0.0.0", "0.0.0.0", B["isp_wan"]) in r["static"], f"ip route 0.0.0.0 0.0.0.0 {B['isp_wan']}"))
    for v, (a, b) in B["dhcp"].items():
        name, pre = B["vlans"][v]
        p = r["dhcp_pools"].get(name)
        ok = bool(p and p["network"] == (f"{pre}.0", N.MASK24) and p["default_router"] == f"{pre}.1" and p["dns"] == B["server"])
        out.append(_c(f"r1-dhcp-{v}", "BR-R1", f"DHCP pool {name}: network, default-router {pre}.1, dns-server {B['server']}", ok, "ip dhcp pool / network / default-router / dns-server"))
        gw = ipaddress.ip_address(f"{pre}.1")
        ex = any(ipaddress.ip_address(x) <= gw <= ipaddress.ip_address(y) for x, y in r["dhcp_excluded"])
        out.append(_c(f"r1-dhcp-excl-{v}", "BR-R1", f"gateway {pre}.1 excluded from the {name} pool", ex, f"ip dhcp excluded-address {pre}.1 {pre}.{b}"))
    tr = sw["interfaces"].get("GigabitEthernet0/1")
    out.append(_c("sw-trunk", "BR-SW1", "G0/1 is a trunk allowing VLANs 10,20,30", bool(tr and tr["mode"] == "trunk" and set(B["vlans"]) <= set(tr["trunk"] or [])), "switchport mode trunk / switchport trunk allowed vlan 10,20,30"))
    for h, (v, port) in B["hosts"].items():
        i = sw["interfaces"].get(port)
        out.append(_c(f"sw-access-{h}", "BR-SW1", f"{port} ({h}) is an access port in VLAN {v}", bool(i and i["mode"] == "access" and i["access"] == v), f"switchport mode access / switchport access vlan {v}"))
    sv = sw["interfaces"].get("Vlan30")
    out.append(_c("sw-mgmt", "BR-SW1", "management SVI Vlan30 192.168.30.2/24 and default-gateway 192.168.30.1", bool(sv and sv["ip4"] == ("192.168.30.2", N.MASK24) and sw["default_gateway"] == "192.168.30.1"), "interface vlan 30 / ip address ...; ip default-gateway 192.168.30.1"))
    a, b = isp["interfaces"].get("GigabitEthernet0/0"), isp["interfaces"].get("GigabitEthernet0/1")
    out.append(_c("isp-wan", "ISP-R", f"G0/0 {B['isp_wan']}/30 (same subnet as BR-R1 G0/1)", bool(a and a["ip4"] == (B["isp_wan"], "255.255.255.252") and a["admin_down"] is not True), f"ip address {B['isp_wan']} 255.255.255.252 / no shutdown"))
    out.append(_c("isp-lan", "ISP-R", f"G0/1 {B['isp_lan']}/24 (server LAN)", bool(b and b["ip4"] == (B["isp_lan"], N.MASK24) and b["admin_down"] is not True), f"ip address {B['isp_lan']} {N.MASK24} / no shutdown"))
    out.append(_c("x-wan-subnet", "BR-R1+ISP-R", "BR-R1 G0/1 and ISP-R G0/0 are in the same /30", bool(wan and a and wan["ip4"] and a["ip4"] and cl.iface_net({"ip4": wan["ip4"]}).network == cl.iface_net({"ip4": a["ip4"]}).network), "both ends of the WAN link must share 203.0.113.0/30"))
    return out


def score(checks: List[dict]) -> dict:
    ok = sum(c["ok"] for c in checks)
    return dict(passed=ok, total=len(checks), percent=round(100 * ok / len(checks), 1) if checks else 0.0, failed=[c for c in checks if not c["ok"]])


# =========================================================================== command-output checkers
def check_ping_ios(text: str, need_percent: int = 100) -> dict:
    m = re.search(r"Success rate is (\d+) percent \((\d+)/(\d+)\)", text)
    if not m:
        return _c("ping", "", "IOS/Packet Tracer ping summary line found", False, "paste the whole ping output including 'Success rate is ...'")
    return _c("ping", "", f"ping success >= {need_percent} % (got {m.group(1)} %, {m.group(2)}/{m.group(3)})", int(m.group(1)) >= need_percent, "check addressing, gateway, ACL and routing; the first ping often loses one packet to ARP")


def check_vlan_brief(text: str) -> dict:
    want = {"10": "STUDENTS", "20": "STAFF", "30": "MGMT"}
    found = {m.group(1): m.group(2) for m in re.finditer(r"^(\d+)\s+(\S+)\s+active", text, re.M)}
    bad = [f"{v}:{n}" for v, n in want.items() if found.get(v) != n]
    return _c("vlan-brief", "BR-SW1", "show vlan brief lists VLANs 10 STUDENTS, 20 STAFF, 30 MGMT active", not bad, "missing/misnamed: " + ", ".join(bad) if bad else "")


def check_ip_route(text: str, gateway: str = N.BRANCH["isp_wan"]) -> dict:
    ok = bool(re.search(r"S\*\s+0\.0\.0\.0/0\s+\[1/0\]\s+via\s+" + re.escape(gateway), text)) or (("S*" in text) and gateway in text and "0.0.0.0" in text)
    return _c("route-default", "BR-R1", f"static default route via {gateway} (S*) is in the routing table", ok, "ip route 0.0.0.0 0.0.0.0 <ISP address>; check the WAN interface is up/up")


def check_nat_translations(text: str, inside_global: str = N.BRANCH["br_wan"]) -> dict:
    rows = [m for m in re.finditer(r"^(icmp|tcp|udp)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)", text, re.M | re.I)]
    ok = any(m.group(2).startswith(inside_global) for m in rows)
    return _c("nat-translations", "BR-R1", f"show ip nat translations has entries with inside global {inside_global}", ok, "generate traffic from a VLAN host to the server first; then `show ip nat translations`")


def check_acl_hits(text: str) -> dict:
    m = re.search(r"deny ip 192\.168\.10\.0 0\.0\.0\.255 192\.168\.30\.0 0\.0\.0\.255 \((\d+) match", text)
    return _c("acl-hits", "BR-R1", "the student->management deny line shows a non-zero match count", bool(m and int(m.group(1)) > 0), "ping a MGMT host from a student PC, then `show access-lists`")


def check_vpcs_ping(text: str, expect_ttl: int | None = None) -> dict:
    ok = [m for m in re.finditer(r"bytes from (\S+) icmp_seq=(\d+) ttl=(\d+) time=([\d.]+) ms", text)]
    ttls = {int(m.group(3)) for m in ok}
    good = len(ok) >= 3 and (expect_ttl is None or ttls == {expect_ttl})
    hint = "no replies - check gateway, routes, OSPF neighbours" if not ok else (f"TTL seen {sorted(ttls)}; expected {expect_ttl}" if expect_ttl is not None and ttls != {expect_ttl} else "")
    return _c("vpcs-ping", "", f"VPCS ping: {len(ok)} replies" + (f", TTL {sorted(ttls)} (expected {expect_ttl})" if expect_ttl else ""), good, hint)


def parse_vpcs_trace(text: str) -> List[str]:
    return [m.group(2) for m in re.finditer(r"^\s*(\d+)\s+\*?(\d+\.\d+\.\d+\.\d+)", text, re.M)]


def check_vpcs_trace(text: str, expected: List[str]) -> dict:
    got = parse_vpcs_trace(text)
    return _c("vpcs-trace", "", f"trace hops {got} (expected {expected})", got == expected, "compare each hop with the router interface facing the sender")


def check_frr_ospf_neighbors(text: str, expected_ids: List[str]) -> dict:
    full = {i for i in expected_ids if re.search(rf"^{re.escape(i)}\s+\d+\s+Full", text, re.M)}
    missing = sorted(set(expected_ids) - full)
    return _c("ospf-neighbors", "", f"Full adjacency with {', '.join(expected_ids)}", not missing, ("not Full: " + ", ".join(missing)) if missing else "")


# =========================================================================== evidence expected in scenario B (from the model)
def expected_ttl(src_pc: str, dst_pc: str, down=None, initial: int = 64) -> int:
    """TTL carried by the echo REPLY arriving at the sender: initial TTL minus the routers traversed on the way back."""
    a, b = N.WAN["pcs"][src_pc][0], N.WAN["pcs"][dst_pc][0]
    _cost, path = N.shortest(b, a, down)
    return initial - len(path)


def expected_trace(src_pc: str, dst_pc: str, down=None) -> List[str]:
    """Hop addresses a VPCS `trace` shows: ingress interface of each router, then the destination PC."""
    a, b = N.WAN["pcs"][src_pc][0], N.WAN["pcs"][dst_pc][0]
    _cost, path = N.shortest(a, b, down)
    hops = [str(ipaddress.ip_interface(N.WAN["routers"][a]["lan"]).ip)]
    for prev, cur in zip(path, path[1:]):
        for x, ia, aa, y, ib, ab, _c_ in N.WAN["links"]:
            if {x, y} == {prev, cur}:
                hops.append(str(ipaddress.ip_interface(ab if (x == prev) else aa).ip))
    hops.append(str(ipaddress.ip_interface(N.WAN["pcs"][dst_pc][1]).ip))
    return hops
