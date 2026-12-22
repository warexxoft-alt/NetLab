"""
config_lint.py - static inspection of the IOS-style lab templates (package/configs/*.cfg).

WHAT THIS IS: a parser plus consistency checks and tiny rule models (hop-by-hop static forwarding, OSPF/RIP
adjacency inference from configuration, ACL intent evaluation).  It catches addressing, next-hop, wildcard,
VLAN-trunk, DHCP and dual-stack mistakes in the TEMPLATES, and reproduces the lab guide's fault exercises on paper.

WHAT THIS IS NOT: execution on Cisco IOS / Packet Tracer / GNS3. It does not model protocol packets, timers,
costs learned from devices, or IOS syntax acceptance. The review report states the templates were never run on a
native simulator; this module narrows, but does not close, that gap.
"""
from __future__ import annotations

import ipaddress
import os
import re
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_DIR = os.path.join(HERE, "package", "configs")


def read_cfg(name: str, cfg_dir: str = CFG_DIR) -> str:
    return open(os.path.join(cfg_dir, name if name.endswith(".cfg") else name + ".cfg"), encoding="utf-8").read()


# --------------------------------------------------------------------------- parsing
def parse(text: str) -> dict:
    """Parse one config file (or several concatenated) into a structure."""
    c = dict(hostname=None, interfaces={}, vlans={}, static=[], rip=None, ospf=None, acls={}, dhcp_excluded=[], dhcp_pools={}, ipv6_routing=False, show=[],
             acls_num={}, nat_rules=[], default_gateway=None)
    ctx = None            # ("if", name) | ("rip",) | ("ospf",) | ("acl", name) | ("vlan", id) | ("pool", name)
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.strip().startswith("!"):
            continue
        ind = len(line) - len(line.lstrip())
        t = line.strip()
        if ind == 0:
            ctx = None
            if t in ("enable", "configure terminal", "end", "exit"):
                continue
            if t.startswith("show "):
                c["show"].append(t)
                continue
            m = re.match(r"hostname (\S+)", t)
            if m: c["hostname"] = m.group(1); continue
            if t == "ipv6 unicast-routing": c["ipv6_routing"] = True; continue
            m = re.match(r"interface (\S+)", t)
            if m: ctx = ("if", m.group(1)); c["interfaces"].setdefault(m.group(1), dict(ip4=None, ip6=[], dot1q=None, mode=None, access=None, trunk=None, acl4=None, acl6=None, shutdown=True,
                                                                                                         admin_down=None, ospf_cost=None, nat=None)); continue
            m = re.match(r"vlan (\d+)$", t)
            if m: ctx = ("vlan", int(m.group(1))); c["vlans"].setdefault(int(m.group(1)), None); continue
            m = re.match(r"access-list (\d+) (permit|deny) (.+)", t)
            if m: c["acls_num"].setdefault(m.group(1), []).append(f"{m.group(2)} {m.group(3)}"); continue
            m = re.match(r"ip nat inside source list (\S+) interface (\S+) overload", t)
            if m: c["nat_rules"].append(dict(acl=m.group(1), interface=m.group(2), overload=True)); continue
            m = re.match(r"ip default-gateway (\S+)", t)
            if m: c["default_gateway"] = m.group(1); continue
            m = re.match(r"ip route (\S+) (\S+) (\S+)", t)
            if m: c["static"].append((m.group(1), m.group(2), m.group(3))); continue
            if t == "router rip": ctx = ("rip",); c["rip"] = dict(version=1, auto_summary=True, networks=[], passive=[]); continue
            m = re.match(r"router ospf (\d+)", t)
            if m: ctx = ("ospf",); c["ospf"] = dict(pid=int(m.group(1)), router_id=None, networks=[], passive=[]); continue
            m = re.match(r"ip access-list extended (\S+)", t)
            if m: ctx = ("acl", m.group(1), 4); c["acls"][m.group(1)] = dict(family=4, rules=[]); continue
            m = re.match(r"ipv6 access-list (\S+)", t)
            if m: ctx = ("acl", m.group(1), 6); c["acls"][m.group(1)] = dict(family=6, rules=[]); continue
            m = re.match(r"ip dhcp excluded-address (\S+) (\S+)", t)
            if m: c["dhcp_excluded"].append((m.group(1), m.group(2))); continue
            m = re.match(r"ip dhcp pool (\S+)", t)
            if m: ctx = ("pool", m.group(1)); c["dhcp_pools"][m.group(1)] = dict(network=None, default_router=None, dns=None); continue
            continue
        if ctx is None:
            continue
        if t == "exit":
            ctx = None
            continue
        kind = ctx[0]
        if kind == "if":
            i = c["interfaces"][ctx[1]]
            m = re.match(r"ip address (\S+) (\S+)", t)
            if m: i["ip4"] = (m.group(1), m.group(2)); continue
            if t == "no ip address": i["ip4"] = None; continue
            m = re.match(r"ipv6 address (\S+)", t)
            if m: i["ip6"].append(m.group(1)); continue
            m = re.match(r"encapsulation dot1Q (\d+)", t)
            if m: i["dot1q"] = int(m.group(1)); continue
            if t == "no shutdown": i["shutdown"] = False; i["admin_down"] = False; continue
            if t == "shutdown": i["admin_down"] = True; continue
            m = re.match(r"ip ospf cost (\d+)", t)
            if m: i["ospf_cost"] = int(m.group(1)); continue
            if t in ("ip nat inside", "ip nat outside"): i["nat"] = t.split()[-1]; continue
            m = re.match(r"switchport mode (\w+)", t)
            if m: i["mode"] = m.group(1); continue
            m = re.match(r"switchport access vlan (\d+)", t)
            if m: i["access"] = int(m.group(1)); continue
            m = re.match(r"switchport trunk allowed vlan (\S+)", t)
            if m: i["trunk"] = [int(x) for x in m.group(1).split(",")]; continue
            m = re.match(r"ip access-group (\S+) (in|out)", t)
            if m: i["acl4"] = (m.group(1), m.group(2)); continue
            m = re.match(r"ipv6 traffic-filter (\S+) (in|out)", t)
            if m: i["acl6"] = (m.group(1), m.group(2)); continue
        elif kind == "vlan":
            m = re.match(r"name (\S+)", t)
            if m: c["vlans"][ctx[1]] = m.group(1)
        elif kind == "rip":
            r = c["rip"]
            m = re.match(r"version (\d)", t)
            if m: r["version"] = int(m.group(1)); continue
            if t == "no auto-summary": r["auto_summary"] = False; continue
            m = re.match(r"network (\S+)", t)
            if m: r["networks"].append(m.group(1)); continue
            m = re.match(r"passive-interface (\S+)", t)
            if m: r["passive"].append(m.group(1)); continue
        elif kind == "ospf":
            o = c["ospf"]
            m = re.match(r"router-id (\S+)", t)
            if m: o["router_id"] = m.group(1); continue
            m = re.match(r"network (\S+) (\S+) area (\S+)", t)
            if m: o["networks"].append((m.group(1), m.group(2), m.group(3))); continue
            m = re.match(r"passive-interface (\S+)", t)
            if m: o["passive"].append(m.group(1)); continue
        elif kind == "acl":
            m = re.match(r"(permit|deny) (\S+) (\S+)(?: (\S+))?(?: (\S+))?(?: (\S+))?", t)
            if m: c["acls"][ctx[1]]["rules"].append(t); continue
        elif kind == "pool":
            p = c["dhcp_pools"][ctx[1]]
            m = re.match(r"network (\S+) (\S+)", t)
            if m: p["network"] = (m.group(1), m.group(2)); continue
            m = re.match(r"default-router (\S+)", t)
            if m: p["default_router"] = m.group(1); continue
            m = re.match(r"dns-server (\S+)", t)
            if m: p["dns"] = m.group(1); continue
    return c


def merge(*cfgs: dict) -> dict:
    """Overlay several parsed files for the same device (e.g. baseline + static)."""
    out = parse("")
    for c in cfgs:
        for k, v in c.items():
            if k == "interfaces":
                out["interfaces"].update(v)
            elif k in ("static", "dhcp_excluded", "show", "nat_rules"):
                out[k] += v
            elif k in ("vlans", "acls", "dhcp_pools", "acls_num"):
                out[k].update(v)
            elif v not in (None, False):
                out[k] = v
    return out


def iface_net(i) -> ipaddress.IPv4Interface | None:
    return ipaddress.ip_interface(f"{i['ip4'][0]}/{i['ip4'][1]}") if i["ip4"] else None


def connected(cfg: dict) -> List[ipaddress.IPv4Network]:
    return [iface_net(i).network for i in cfg["interfaces"].values() if i["ip4"]]


def wildcard_to_prefix(wild: str) -> int | None:
    """0.0.0.3 -> 30 ; None if the wildcard is not a contiguous host mask."""
    n = int(ipaddress.ip_address(wild))
    if n & (n + 1):
        return None
    return 32 - n.bit_length()


# --------------------------------------------------------------------------- checks (each returns a list of findings)
def check_addressing(topology: Dict[str, dict]) -> List[str]:
    """Transit subnets must be /30 with exactly two routers on distinct usable addresses; no duplicate IPs."""
    f, subnets, ips = [], {}, {}
    for r, cfg in topology.items():
        for n, i in cfg["interfaces"].items():
            if not i["ip4"]:
                continue
            ifc = iface_net(i)
            if ifc.ip in (ifc.network.network_address, ifc.network.broadcast_address):
                f.append(f"{r} {n}: {ifc.ip} is a network/broadcast address of {ifc.network}")
            if ifc.ip in ips:
                f.append(f"duplicate address {ifc.ip}: {ips[ifc.ip]} and {r} {n}")
            ips[ifc.ip] = f"{r} {n}"
            subnets.setdefault(ifc.network, []).append((r, n))
    for net, members in subnets.items():
        if net.prefixlen == 30 and len(members) != 2:
            f.append(f"transit {net} has {len(members)} member(s), expected 2: {members}")
    return f


def check_static(topology: Dict[str, dict]) -> List[str]:
    f = []
    owner = {}
    for r, cfg in topology.items():
        for i in cfg["interfaces"].values():
            if i["ip4"]:
                owner[iface_net(i).ip] = r
    for r, cfg in topology.items():
        conn = connected(cfg)
        for net, mask, nh in cfg["static"]:
            nhip = ipaddress.ip_address(nh)
            dest = ipaddress.ip_network(f"{net}/{mask}")
            if not any(nhip in c for c in conn):
                f.append(f"{r}: next hop {nh} for {dest} is not inside any connected subnet")
            elif nhip not in owner:
                f.append(f"{r}: next hop {nh} is not an interface address of any lab router")
            elif owner[nhip] == r:
                f.append(f"{r}: next hop {nh} is this router's own address")
            if dest in conn:
                f.append(f"{r}: static route to {dest} duplicates a connected network")
    return f


def check_rip(cfg: dict, name: str = "router") -> List[str]:
    f, r = [], cfg["rip"]
    if not r:
        return [f"{name}: no RIP process"]
    if r["version"] != 2:
        f.append(f"{name}: RIP version {r['version']} (lab requires version 2)")
    if r["auto_summary"]:
        f.append(f"{name}: auto-summary is on (lab requires 'no auto-summary')")
    nets = []
    for n in r["networks"]:
        a = ipaddress.ip_address(n)
        cls = ipaddress.ip_network(f"{n}/8") if a.packed[0] < 128 else ipaddress.ip_network(f"{n}/16") if a.packed[0] < 192 else ipaddress.ip_network(f"{n}/24")
        nets.append(cls)
    for ifn, i in cfg["interfaces"].items():
        if i["ip4"] and not any(iface_net(i).ip in n for n in nets):
            f.append(f"{name} {ifn}: {iface_net(i).ip} is not covered by any RIP network statement")
    for p in r["passive"]:
        if p not in cfg["interfaces"]:
            f.append(f"{name}: passive-interface {p} does not exist")
    return f


def check_ospf(cfg: dict, name: str = "router") -> List[str]:
    f, o = [], cfg["ospf"]
    if not o:
        return [f"{name}: no OSPF process"]
    if not o["router_id"]:
        f.append(f"{name}: no router-id")
    else:
        try:
            ipaddress.IPv4Address(o["router_id"])
        except ValueError:
            f.append(f"{name}: router-id {o['router_id']} is not dotted-quad")
    for net, wild, area in o["networks"]:
        p = wildcard_to_prefix(wild)
        if p is None:
            f.append(f"{name}: wildcard {wild} is not a contiguous mask")
            continue
        n = ipaddress.ip_network(f"{net}/{p}", strict=False)
        match = [ifn for ifn, i in cfg["interfaces"].items() if i["ip4"] and iface_net(i).ip in n]
        if not match:
            f.append(f"{name}: network statement {net} {wild} matches no interface")
        for ifn in match:
            if iface_net(cfg["interfaces"][ifn]).network.prefixlen != p:
                f.append(f"{name} {ifn}: wildcard /{p} differs from interface prefix /{iface_net(cfg['interfaces'][ifn]).network.prefixlen}")
        if area != "0":
            f.append(f"{name}: area {area} (lab is single-area, area 0)")
    for ifn, i in cfg["interfaces"].items():
        if i["ip4"] and not any(iface_net(i).ip in ipaddress.ip_network(f"{n}/{wildcard_to_prefix(w)}", strict=False) for n, w, _ in o["networks"] if wildcard_to_prefix(w) is not None):
            f.append(f"{name} {ifn}: not enabled for OSPF by any network statement")
    for p in o["passive"]:
        if p not in cfg["interfaces"]:
            f.append(f"{name}: passive-interface {p} does not exist")
    return f


def check_unique_router_ids(topology: Dict[str, dict]) -> List[str]:
    ids = {}
    f = []
    for r, c in topology.items():
        if c["ospf"] and c["ospf"]["router_id"]:
            if c["ospf"]["router_id"] in ids:
                f.append(f"router-id {c['ospf']['router_id']} used by {ids[c['ospf']['router_id']]} and {r}")
            ids[c["ospf"]["router_id"]] = r
    return f


def check_vlan_trunk(switch: dict, router: dict | None = None) -> List[str]:
    f = []
    trunks = [i for i in switch["interfaces"].values() if i["mode"] == "trunk"]
    allowed = set(trunks[0]["trunk"]) if trunks and trunks[0]["trunk"] else set()
    for n, i in switch["interfaces"].items():
        if i["mode"] == "access" and i["access"] is not None:
            if i["access"] not in switch["vlans"]:
                f.append(f"{n}: access VLAN {i['access']} is not defined")
            if allowed and i["access"] not in allowed:
                f.append(f"{n}: VLAN {i['access']} is not in the trunk allowed list {sorted(allowed)}")
    if router:
        for n, i in router["interfaces"].items():
            if i["dot1q"] is not None and allowed and i["dot1q"] not in allowed:
                f.append(f"router {n}: dot1Q {i['dot1q']} is not in the trunk allowed list")
    return f


def check_dual_stack(router: dict) -> List[str]:
    f = []
    for n, i in router["interfaces"].items():
        if i["dot1q"] is None or not i["ip4"]:
            continue
        v = i["dot1q"]
        if iface_net(i).ip != ipaddress.ip_address(f"192.168.{v}.1"):
            f.append(f"{n}: IPv4 {iface_net(i).ip} does not follow 192.168.{v}.1")
        if not any(ipaddress.ip_interface(a) == ipaddress.ip_interface(f"2001:db8:451:{v}::1/64") for a in i["ip6"]):
            f.append(f"{n}: no IPv6 address 2001:db8:451:{v}::1/64 (found {i['ip6']})")
    if not router["ipv6_routing"]:
        f.append("ipv6 unicast-routing is not enabled")
    return f


def check_dhcp(router: dict) -> List[str]:
    f = []
    for name, p in router["dhcp_pools"].items():
        if not p["network"]:
            f.append(f"pool {name}: no network")
            continue
        net = ipaddress.ip_network(f"{p['network'][0]}/{p['network'][1]}")
        sub = [(n, iface_net(i)) for n, i in router["interfaces"].items() if i["ip4"] and iface_net(i).network == net]
        if not sub:
            f.append(f"pool {name}: {net} matches no router interface")
        gw = ipaddress.ip_address(p["default_router"]) if p["default_router"] else None
        if gw is None:
            f.append(f"pool {name}: no default-router")
        elif sub and gw != sub[0][1].ip:
            f.append(f"pool {name}: default-router {gw} is not the interface address {sub[0][1].ip}")
        if gw is not None and not any(ipaddress.ip_address(a) <= gw <= ipaddress.ip_address(b) for a, b in router["dhcp_excluded"]):
            f.append(f"pool {name}: gateway {gw} is not inside an excluded-address range (it could be leased to a client)")
        if p["dns"] is None:
            f.append(f"pool {name}: no dns-server option (design choice in the lab; NOT proof of working name resolution)")
    return f


# --------------------------------------------------------------------------- ACL intent model
def acl_verdict(acl_rules: List[str], family: int, src: str, dst: str) -> str:
    """First-match evaluation of 'permit|deny ip|ipv6 <src> <dst>' rules with wildcard (v4) or prefix (v6) forms.
    ICMPv6 ND rules are ignored for this IP-level model. Implicit deny at the end."""
    s, d = ipaddress.ip_address(src), ipaddress.ip_address(dst)

    def take(tokens, ip):
        """Consume one address specification from the token list; return (matches, remaining tokens)."""
        if tokens[0] == "any":
            return True, tokens[1:]
        if family == 4:
            net, wild = tokens[0], tokens[1]
            return ip in ipaddress.ip_network(f"{net}/{wildcard_to_prefix(wild)}", strict=False), tokens[2:]
        return ip in ipaddress.ip_network(tokens[0], strict=False), tokens[1:]

    for r in acl_rules:
        w = r.split()
        act, proto, rest = w[0], w[1], w[2:]
        if proto not in ("ip", "ipv6"):
            continue
        ok1, rest = take(rest, s)
        ok2, _ = take(rest, d)
        if ok1 and ok2:
            return act
    return "deny"


def policy_matrix(cfg4: dict | None, cfg6: dict | None, flows: List[Tuple[int, str, str]]) -> List[Tuple[int, str, str, str]]:
    """Verdict per flow when ONLY the supplied ACLs exist. A family with no ACL attached is unfiltered ('permit')."""
    out = []
    for fam, s, d in flows:
        cfg = cfg4 if fam == 4 else cfg6
        if not cfg or not cfg["acls"]:
            out.append((fam, s, d, "permit (no filter attached)"))
        else:
            name = next(iter(cfg["acls"]))
            out.append((fam, s, d, acl_verdict(cfg["acls"][name]["rules"], fam, s, d)))
    return out


# --------------------------------------------------------------------------- static forwarding model
def build_fib(cfg: dict) -> List[Tuple[ipaddress.IPv4Network, str, str]]:
    fib = []
    for n, i in cfg["interfaces"].items():
        if i["ip4"]:
            fib.append((iface_net(i).network, "connected", n))
    for net, mask, nh in cfg["static"]:
        fib.append((ipaddress.ip_network(f"{net}/{mask}"), "via", nh))
    return fib


def trace(topology: Dict[str, dict], start: str, dst_ip: str, max_hops: int = 8) -> Tuple[bool, List[str]]:
    """Hop-by-hop longest-prefix forwarding over each router's connected + static routes. Returns (delivered, path)."""
    owner = {}
    for r, cfg in topology.items():
        for i in cfg["interfaces"].values():
            if i["ip4"]:
                owner[iface_net(i).ip] = r
    dst = ipaddress.ip_address(dst_ip)
    cur, path = start, [start]
    for _ in range(max_hops):
        fib = [e for e in build_fib(topology[cur]) if dst in e[0]]
        if not fib:
            return False, path + [f"no route to {dst_ip} at {cur}"]
        net, kind, target = max(fib, key=lambda e: e[0].prefixlen)
        if kind == "connected":
            return True, path + [f"deliver on {target} (connected {net})"]
        nxt = owner.get(ipaddress.ip_address(target))
        if nxt is None:
            return False, path + [f"next hop {target} unknown"]
        cur = nxt
        path.append(cur)
    return False, path + ["hop limit"]


# --------------------------------------------------------------------------- adjacency inference from configuration
def _enabled(cfg: dict, proto: str, ifn: str) -> bool:
    i = cfg["interfaces"][ifn]
    if not i["ip4"]:
        return False
    if proto == "ospf" and cfg["ospf"]:
        for net, wild, _ in cfg["ospf"]["networks"]:
            p = wildcard_to_prefix(wild)
            if p is not None and iface_net(i).ip in ipaddress.ip_network(f"{net}/{p}", strict=False):
                return True
    if proto == "rip" and cfg["rip"]:
        for n in cfg["rip"]["networks"]:
            a = ipaddress.ip_address(n)
            cls = 8 if a.packed[0] < 128 else 16 if a.packed[0] < 192 else 24
            if iface_net(i).ip in ipaddress.ip_network(f"{n}/{cls}", strict=False):
                return True
    return False


def _area(cfg: dict, ifn: str):
    i = cfg["interfaces"][ifn]
    for net, wild, area in cfg["ospf"]["networks"]:
        p = wildcard_to_prefix(wild)
        if p is not None and iface_net(i).ip in ipaddress.ip_network(f"{net}/{p}", strict=False):
            return area
    return None


def adjacencies(topology: Dict[str, dict], proto: str) -> List[Tuple[str, str, str]]:
    """Which transit links CAN form a neighbour relationship, judged from configuration alone
    (both ends enabled, neither passive, same subnet, same OSPF area, distinct router-ids).
    Returns [(routerA, routerB, subnet)]; absence means the configuration prevents it."""
    links = {}
    for r, cfg in topology.items():
        for ifn, i in cfg["interfaces"].items():
            if i["ip4"] and iface_net(i).network.prefixlen == 30:
                links.setdefault(iface_net(i).network, []).append((r, ifn))
    out = []
    for net, ends in links.items():
        if len(ends) != 2:
            continue
        (ra, ia), (rb, ib) = ends
        ca, cb = topology[ra], topology[rb]
        if not (_enabled(ca, proto, ia) and _enabled(cb, proto, ib)):
            continue
        pa = (ca[proto]["passive"] if ca[proto] else [])
        pb = (cb[proto]["passive"] if cb[proto] else [])
        if ia in pa or ib in pb:
            continue
        if proto == "ospf":
            if _area(ca, ia) != _area(cb, ib):
                continue
            if ca["ospf"]["router_id"] == cb["ospf"]["router_id"]:
                continue
        out.append((ra, rb, str(net)))
    return out


def lab_topology(method: str = "baseline", cfg_dir: str = CFG_DIR) -> Dict[str, dict]:
    """Build the three-router lab (R1, R2, R3) with baseline + one routing method ('baseline','static','rip','ospf')."""
    topo = {}
    for r in ("R1", "R2", "R3"):
        parts = [parse(read_cfg(f"{r}_baseline", cfg_dir))]
        if method != "baseline":
            parts.append(parse(read_cfg(f"{r}_{method}", cfg_dir)))
        topo[r] = merge(*parts)
        topo[r]["hostname"] = r
    return topo
