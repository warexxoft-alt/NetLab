"""
netmodel.py - ONE source of truth per real-life lab scenario, rendered for each tool.

  Scenario A  "Faculty branch office"  (Packet Tracer 8.2.x / 9.0): router-on-a-stick, 3 VLANs, DHCP, student ACL, NAT overload to an ISP.
  Scenario B  "Three-site WAN"          (GNS3 + FRR containers + VPCS; also renderable as IOS for Packet Tracer): OSPF triangle with failover.

Rendering from one model means the Packet Tracer, GNS3 and checker views cannot drift apart. Tests parse every rendering back and
verify addressing, routing and the failover paths with independent code (Dijkstra, hop-by-hop forwarding).

NOT EXECUTED on Packet Tracer, GNS3, FRR or IOS in the build sandbox: the renderings follow documented syntax for those tools and are
checked structurally by this repository's parsers; the first run in the real tool is the real test (see the lab evidence tables).
"""
from __future__ import annotations

import heapq
import ipaddress
import os
import re
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "realtools", "configs")

# =========================================================================== Scenario A: branch office (Packet Tracer)
BRANCH = dict(
    vlans={10: ("STUDENTS", "192.168.10"), 20: ("STAFF", "192.168.20"), 30: ("MGMT", "192.168.30")},
    isp_net="203.0.113.0/30", br_wan="203.0.113.2", isp_wan="203.0.113.1", isp_lan="198.51.100.1", server="198.51.100.10",
    dhcp={10: (1, 20), 20: (1, 10)},                      # excluded ranges (host parts)
    hosts={"PC-S1": (10, "FastEthernet0/2"), "PC-T1": (20, "FastEthernet0/3"), "PC-M1": (30, "FastEthernet0/4")},
)
BRANCH_DEVICES = ["BR-R1", "BR-SW1", "ISP-R"]
MASK24 = "255.255.255.0"


def render_branch(device: str) -> str:
    B = BRANCH
    L: List[str] = []
    if device == "BR-R1":
        L += ["hostname BR-R1", "no ip domain-lookup", "!", "interface GigabitEthernet0/0", " no ip address", " no shutdown", "!"]
        for v, (name, pre) in B["vlans"].items():
            L += [f"interface GigabitEthernet0/0.{v}", f" description {name}", f" encapsulation dot1Q {v}", f" ip address {pre}.1 {MASK24}"]
            if v == 10:
                L.append(" ip access-group STUDENT-IN in")
            L += [" ip nat inside", "!"]
        L += ["interface GigabitEthernet0/1", " description to ISP", f" ip address {B['br_wan']} 255.255.255.252", " ip nat outside", " no shutdown", "!",
              f"ip route 0.0.0.0 0.0.0.0 {B['isp_wan']}", "access-list 1 permit 192.168.0.0 0.0.255.255",
              "ip nat inside source list 1 interface GigabitEthernet0/1 overload", "!",
              "ip access-list extended STUDENT-IN", " deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255", " permit ip any any", "!"]
        for v, (a, b) in B["dhcp"].items():
            pre = B["vlans"][v][1]
            L.append(f"ip dhcp excluded-address {pre}.{a} {pre}.{b}")
        for v in B["dhcp"]:
            name, pre = B["vlans"][v]
            L += [f"ip dhcp pool {name}", f" network {pre}.0 {MASK24}", f" default-router {pre}.1", f" dns-server {B['server']}"]
        L.append("!")
    elif device == "BR-SW1":
        L += ["hostname BR-SW1", "!"]
        for v, (name, _) in B["vlans"].items():
            L += [f"vlan {v}", f" name {name}"]
        L += ["!", "interface GigabitEthernet0/1", " description trunk to BR-R1", " switchport mode trunk", f" switchport trunk allowed vlan {','.join(map(str, B['vlans']))}", "!"]
        for h, (v, port) in B["hosts"].items():
            L += [f"interface {port}", f" description {h}", " switchport mode access", f" switchport access vlan {v}", "!"]
        L += ["interface Vlan30", " description switch management", f" ip address 192.168.30.2 {MASK24}", " no shutdown", "!", "ip default-gateway 192.168.30.1"]
    elif device == "ISP-R":
        L += ["hostname ISP-R", "!", "interface GigabitEthernet0/0", " description to BR-R1", f" ip address {B['isp_wan']} 255.255.255.252", " no shutdown", "!",
              "interface GigabitEthernet0/1", " description Internet LAN (web/DNS server)", f" ip address {B['isp_lan']} {MASK24}", " no shutdown"]
    else:
        raise KeyError(device)
    return "\n".join(L) + "\n"


# =========================================================================== Scenario B: three-site WAN (GNS3 + FRR + VPCS)
WAN = dict(
    routers={"R1": dict(rid="1.1.1.1", lan="192.168.10.1/24"), "R2": dict(rid="2.2.2.2", lan="192.168.20.1/24"), "R3": dict(rid="3.3.3.3", lan="192.168.30.1/24")},
    # (router A, iface A, addr A, router B, iface B, addr B, subnet, ospf cost)
    links=[("R1", "eth1", "10.0.12.1/30", "R2", "eth1", "10.0.12.2/30", 10), ("R2", "eth2", "10.0.23.1/30", "R3", "eth1", "10.0.23.2/30", 10),
           ("R1", "eth2", "10.0.13.1/30", "R3", "eth2", "10.0.13.2/30", 30)],
    pcs={"PC1": ("R1", "192.168.10.10/24", "192.168.10.1"), "PC2": ("R2", "192.168.20.10/24", "192.168.20.1"), "PC3": ("R3", "192.168.30.10/24", "192.168.30.1")},
)
IOS_IF = {"eth0": "GigabitEthernet0/0", "eth1": "GigabitEthernet0/1", "eth2": "GigabitEthernet0/2"}


def _wan_ifaces(r: str) -> List[Tuple[str, str, int, str]]:
    """[(iface, cidr, cost or 0, peer)] for router r, LAN first."""
    out = [("eth0", WAN["routers"][r]["lan"], 0, "")]
    for a, ia, aa, b, ib, ab, cost in WAN["links"]:
        if a == r: out.append((ia, aa, cost, b))
        if b == r: out.append((ib, ab, cost, a))
    return out


def render_wan_frr(r: str) -> str:
    """vtysh configuration block (paste into `vtysh` on the FRR container, or save as /etc/frr/frr.conf)."""
    rid = WAN["routers"][r]["rid"]
    L = ["frr defaults traditional", f"hostname {r}", "no ipv6 forwarding", "!"]
    nets = []
    for ifn, cidr, cost, _peer in _wan_ifaces(r):
        L += [f"interface {ifn}", f" ip address {cidr}"]
        if cost:
            L.append(f" ip ospf cost {cost}")
        L.append("!")
        nets.append(str(ipaddress.ip_interface(cidr).network))
    L += ["router ospf", f" ospf router-id {rid}"] + [f" network {n} area 0" for n in nets] + [" passive-interface eth0", "!", "line vty", "!"]
    return "\n".join(L) + "\n"


def render_wan_vpcs(pc: str) -> str:
    _r, cidr, gw = WAN["pcs"][pc]
    return f"ip {cidr} {gw}\nsave\n"


def render_wan_ios(r: str) -> str:
    """The same router as Cisco IOS (Packet Tracer 2911, or IOSv/Dynamips in GNS3 if you hold the image)."""
    rid = WAN["routers"][r]["rid"]
    L = [f"hostname {r}", "!"]
    nets = []
    for ifn, cidr, cost, _p in _wan_ifaces(r):
        i = ipaddress.ip_interface(cidr)
        L += [f"interface {IOS_IF[ifn]}", f" ip address {i.ip} {i.network.netmask}"]
        if cost:
            L.append(f" ip ospf cost {cost}")
        L += [" no shutdown", "!"]
        nets.append(i.network)
    L += ["router ospf 1", f" router-id {rid}"] + [f" network {n.network_address} {n.hostmask} area 0" for n in nets] + [" passive-interface GigabitEthernet0/0", "!"]
    return "\n".join(L) + "\n"


def parse_frr(text: str) -> dict:
    """Parse the FRR text above back into interfaces / OSPF settings (used by tests and by the in-app checker)."""
    c = dict(hostname=None, interfaces={}, ospf=None)
    ctx = None
    for raw in text.splitlines():
        t = raw.strip()
        if not t or t.startswith("!"):
            continue
        ind = len(raw) - len(raw.lstrip())
        if ind == 0:
            m = re.match(r"hostname (\S+)", t)
            if m: c["hostname"] = m.group(1); ctx = None; continue
            m = re.match(r"interface (\S+)", t)
            if m: ctx = ("if", m.group(1)); c["interfaces"][m.group(1)] = dict(ip=None, cost=None); continue
            if t == "router ospf": ctx = ("ospf",); c["ospf"] = dict(router_id=None, networks=[], passive=[]); continue
            ctx = None
            continue
        if ctx and ctx[0] == "if":
            m = re.match(r"ip address (\S+)", t)
            if m: c["interfaces"][ctx[1]]["ip"] = m.group(1)
            m = re.match(r"ip ospf cost (\d+)", t)
            if m: c["interfaces"][ctx[1]]["cost"] = int(m.group(1))
        elif ctx and ctx[0] == "ospf":
            m = re.match(r"ospf router-id (\S+)", t)
            if m: c["ospf"]["router_id"] = m.group(1)
            m = re.match(r"network (\S+) area (\S+)", t)
            if m: c["ospf"]["networks"].append((m.group(1), m.group(2)))
            m = re.match(r"passive-interface (\S+)", t)
            if m: c["ospf"]["passive"].append(m.group(1))
    return c


# =========================================================================== model analysis (independent of the renderers)
def wan_graph(down: Optional[Tuple[str, str]] = None) -> Dict[str, Dict[str, int]]:
    g = {r: {} for r in WAN["routers"]}
    for a, _ia, _aa, b, _ib, _ab, cost in WAN["links"]:
        if down and set(down) == {a, b}:
            continue
        g[a][b] = cost
        g[b][a] = cost
    return g


def shortest(src: str, dst: str, down=None) -> Tuple[int, List[str]]:
    g = wan_graph(down)
    dist, prev, pq = {src: 0}, {}, [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9):
            continue
        for v, c in g[u].items():
            if d + c < dist.get(v, 1e9):
                dist[v], prev[v] = d + c, u
                heapq.heappush(pq, (d + c, v))
    path, n = [dst], dst
    while n != src:
        n = prev[n]
        path.append(n)
    return dist[dst], path[::-1]


def wan_paths(down=None) -> Dict[str, Tuple[int, List[str]]]:
    """Expected router path for each PC pair, with an optional failed link such as ('R1','R2')."""
    pair = lambda a, b: (WAN["pcs"][a][0], WAN["pcs"][b][0])
    return {f"{a}->{b}": shortest(*pair(a, b), down) for a, b in (("PC1", "PC2"), ("PC1", "PC3"), ("PC2", "PC3"))}


def forward_from_configs(configs: Dict[str, dict], src_router: str, dst_lan_router: str) -> List[str]:
    """Rebuild each router's OSPF next hop from the PARSED FRR configs only (interface addresses + costs), then forward hop by hop.
    Independent of wan_graph(): link costs and adjacency are inferred from addresses found in the configs."""
    ifaddr = {r: {i: ipaddress.ip_interface(v["ip"]) for i, v in c["interfaces"].items() if v["ip"]} for r, c in configs.items()}
    cost = {r: {i: (v["cost"] or 1) for i, v in c["interfaces"].items()} for r, c in configs.items()}
    nbr: Dict[str, Dict[str, int]] = {r: {} for r in configs}
    for r1, m1 in ifaddr.items():
        for i1, a1 in m1.items():
            if i1 == "eth0":
                continue
            for r2, m2 in ifaddr.items():
                if r2 == r1:
                    continue
                for i2, a2 in m2.items():
                    if i2 != "eth0" and a1.network == a2.network:
                        nbr[r1][r2] = cost[r1][i1]
    dist, prev, pq = {src_router: 0}, {}, [(0, src_router)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9):
            continue
        for v, c in nbr[u].items():
            if d + c < dist.get(v, 1e9):
                dist[v], prev[v] = d + c, u
                heapq.heappush(pq, (d + c, v))
    path, n = [dst_lan_router], dst_lan_router
    while n != src_router:
        n = prev[n]
        path.append(n)
    return path[::-1]


# =========================================================================== writing the files
def build_all(out: str = OUT) -> Dict[str, List[str]]:
    written: Dict[str, List[str]] = {"packet_tracer_branch": [], "gns3_wan_frr": [], "gns3_wan_vpcs": [], "wan_ios_alt": []}
    for sub, items, fn, ext, key in (
            ("packet_tracer/branch", BRANCH_DEVICES, render_branch, "cfg", "packet_tracer_branch"),
            ("gns3/frr", list(WAN["routers"]), render_wan_frr, "conf", "gns3_wan_frr"),
            ("gns3/vpcs", list(WAN["pcs"]), render_wan_vpcs, "vpc", "gns3_wan_vpcs"),
            ("packet_tracer/wan_ios", list(WAN["routers"]), render_wan_ios, "cfg", "wan_ios_alt")):
        d = os.path.join(out, sub)
        os.makedirs(d, exist_ok=True)
        for it in items:
            p = os.path.join(d, f"{it}.{ext}")
            open(p, "w", encoding="utf-8", newline="\n").write(fn(it))
            written[key].append(os.path.relpath(p, HERE))
    return written


if __name__ == "__main__":
    print({k: len(v) for k, v in build_all().items()})
