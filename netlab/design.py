"""Design engine: VLSM IP plan, topology graph, capacity checks, device configs, documentation."""
import ipaddress
import math

import networkx as nx
import pandas as pd

from .knowledge import CORE_PROTOCOLS, SERVICES, SECURITY_LEVELS, SERVICE_EXERCISES


def ip_plan(d):
    """VLSM allocation. Returns DataFrame; raises ValueError if base is too small."""
    groups, n, c = [], d["vlans"], d["clients"]
    for i in range(n):
        groups.append((f"Users-{i+1}", c // n + (1 if i < c % n else 0)))
    if d["servers"]: groups.append(("Servers", d["servers"]))
    if d["printers"]: groups.append(("Printers", d["printers"]))
    if d["aps"]: groups.append(("Guest-WiFi", max(10, d["aps"] * 20)))
    groups.append(("Management", d["switches"] + d["routers"] + d["aps"] + 2))
    if d["dmz"]: groups.append(("DMZ", max(2, d["servers"] // 2 + 1)))
    base = ipaddress.ip_network(d["base"], strict=False)
    cursor, nets = int(base.network_address), {}
    for i in sorted(range(len(groups)), key=lambda k: -groups[k][1]):
        bits = max(2, math.ceil(math.log2(max(groups[i][1], 1) + 3)))
        size = 2 ** bits
        cursor = (cursor + size - 1) // size * size
        net = ipaddress.ip_network((cursor, 32 - bits))
        cursor += size
        if not net.subnet_of(base):
            raise ValueError(f"Base network {base} is too small. Use a larger block (e.g. /16 or /20).")
        nets[i] = net
    rows = []
    for i, (name, h) in enumerate(groups):
        net = nets[i]
        dhcp = name.startswith("Users") or name == "Guest-WiFi"
        start = net[10] if net.num_addresses >= 32 else net[2]
        rows.append({"VLAN": 10 * (i + 1), "Name": name, "Hosts needed": h, "Subnet": str(net),
                     "Mask": str(net.netmask), "Gateway": str(net[1]), "Usable range": f"{net[2]} - {net[-2]}",
                     "Broadcast": str(net[-1]), "DHCP pool": f"{start} - {net[-2]}" if dhcp else "static",
                     "Capacity": net.num_addresses - 3})
    return pd.DataFrame(rows).sort_values("VLAN").reset_index(drop=True)


def build_graph(d):
    G = nx.Graph()
    G.add_node("Internet", kind="cloud", layer=4)
    top = "Internet"
    if d["firewall"]:
        G.add_node("FW1", kind="firewall", layer=3); G.add_edge("Internet", "FW1"); top = "FW1"
    routers = [f"R{i+1}" for i in range(d["routers"])]
    for r in routers:
        G.add_node(r, kind="router", layer=2); G.add_edge(top, r)
    for a, b in zip(routers, routers[1:]): G.add_edge(a, b)
    sws = [f"SW{i+1}" for i in range(d["switches"])]
    for s in sws: G.add_node(s, kind="switch", layer=1)
    core, access = sws[0], (sws[1:] or [sws[0]])
    for r in routers: G.add_edge(r, core)
    for s in sws[1:]: G.add_edge(core, s)
    if d["topology"] == "Ring" and len(access) > 1:
        for a, b in zip(access, access[1:]): G.add_edge(a, b)
        G.add_edge(access[-1], core)
    if d["topology"] == "Dual-homed (redundant)" and len(access) > 1:
        for k, a in enumerate(access): G.add_edge(a, access[(k + 1) % len(access)])
    # endpoints
    placement = {s: {"PC": 0, "Server": 0, "Printer": 0, "AP": 0} for s in sws}
    for k in range(d["clients"]): placement[access[k % len(access)]]["PC"] += 1
    for k in range(d["servers"]): placement[core]["Server"] += 1
    for k in range(d["printers"]): placement[access[k % len(access)]]["Printer"] += 1
    for k in range(d["aps"]): placement[access[k % len(access)]]["AP"] += 1
    aggregate = (d["clients"] + d["servers"] + d["printers"] + d["aps"]) > 30
    for s, kinds in placement.items():
        for kind, n in kinds.items():
            if n == 0: continue
            if aggregate or n > 8:
                nm = f"{kind}s x{n}\n({s})"; G.add_node(nm, kind=kind, layer=0); G.add_edge(s, nm)
            else:
                for j in range(n):
                    nm = f"{kind}{j+1}\n({s})"; G.add_node(nm, kind=kind, layer=0); G.add_edge(s, nm)
    return G, aggregate


def capacity(d):
    ports_needed = d["clients"] + d["servers"] + d["printers"] + d["aps"] + d["routers"] + 2 * max(d["switches"] - 1, 0)
    ports_have = d["switches"] * d["ports"]
    demand = d["clients"] * d["mbps"]
    uplink = d["uplink"] * 1000
    return ports_needed, ports_have, demand, uplink


def validate(d, df):
    w = []
    need, have, demand, uplink = capacity(d)
    if need > have: w.append(f"Not enough switch ports: need ~{need}, have {have}. Add switches or use higher-density models.")
    if need < have * 0.5 and d["switches"] > 1: w.append("Switch capacity is under 50% used - you may be over-provisioned.")
    if demand > uplink: w.append(f"Estimated peak demand {demand:.0f} Mbps exceeds uplink {uplink:.0f} Mbps - oversubscribed.")
    if d["routers"] == 1: w.append("Single router = single point of failure. Consider a second router with HSRP/VRRP or OSPF.")
    if d["servers"] and not d["dmz"] and any(s in d["services"] for s in ("HTTP/HTTPS", "SMTP/IMAP")):
        w.append("Public-facing services detected but no DMZ - consider enabling the DMZ option.")
    if d["security"] == "Basic" and d["servers"] > 3: w.append("Basic security with several servers is risky; choose Standard or Hardened.")
    if d["vlans"] > 1 and d["switches"] < 2 and d["routers"] < 1: w.append("VLANs need a Layer-3 device for inter-VLAN routing.")
    return w


def gen_router(d, df):
    L = ["! ===== Core router R1 (Cisco IOS style) =====", "hostname R1", "service password-encryption",
         "no ip domain-lookup", "ip domain-name lab.local", "username admin secret <CHANGE_ME>",
         "enable secret <CHANGE_ME>", "crypto key generate rsa modulus 2048", "ip ssh version 2",
         "line vty 0 4", " transport input ssh", " login local", "!", "interface GigabitEthernet0/0",
         " description LAN trunk to SW1", " no shutdown", "!"]
    for _, r in df.iterrows():
        L += [f"interface GigabitEthernet0/0.{r['VLAN']}", f" description {r['Name']}",
              f" encapsulation dot1Q {r['VLAN']}", f" ip address {r['Gateway']} {r['Mask']}"]
        if "NAT" in d["services"]: L.append(" ip nat inside")
        L.append("!")
    L += ["interface GigabitEthernet0/1", " description WAN/ISP"]
    L.append(" ip address dhcp" if d["wan"] == "DHCP (ISP)" else " ip address <ISP_IP> <ISP_MASK>")
    if "NAT" in d["services"]: L.append(" ip nat outside")
    L += [" no shutdown", "!"]
    if "DHCP" in d["services"]:
        for _, r in df[df["DHCP pool"] != "static"].iterrows():
            net = ipaddress.ip_network(r["Subnet"]); lo, hi = str(net[1]), str(net[9] if net.num_addresses >= 32 else net[2])
            L += [f"ip dhcp excluded-address {lo} {hi}", f"ip dhcp pool {r['Name']}",
                  f" network {net.network_address} {r['Mask']}", f" default-router {r['Gateway']}",
                  " dns-server 8.8.8.8 1.1.1.1", "!"]
    if "NAT" in d["services"]:
        L += ["access-list 1 permit " + str(ipaddress.ip_network(d["base"], strict=False).network_address) + " " +
              str(ipaddress.ip_network(d["base"], strict=False).hostmask),
              "ip nat inside source list 1 interface GigabitEthernet0/1 overload", "!"]
    if "OSPF" in d["services"] and d["routers"] > 1:
        L += ["router ospf 1", " router-id 1.1.1.1"] + [f" network {r['Subnet'].split('/')[0]} {ipaddress.ip_network(r['Subnet']).hostmask} area 0" for _, r in df.iterrows()] + [" passive-interface default", " no passive-interface GigabitEthernet0/0", "!"]
    if d["security"] != "Basic":
        guest = df[df["Name"] == "Guest-WiFi"]
        L += ["ip access-list extended INTER-VLAN-POLICY"]
        if len(guest):
            L.append(f" deny ip {guest.iloc[0]['Subnet'].split('/')[0]} {ipaddress.ip_network(guest.iloc[0]['Subnet']).hostmask} any 10.0.0.0 0.255.255.255 ! block guest -> internal")
        L += [" permit ip any any", "!"]
    if "NTP" in d["services"]: L.append("ntp server <NTP_SERVER_IP>")
    if "Syslog" in d["services"]: L.append("logging host <SYSLOG_SERVER_IP>")
    if "SNMP" in d["services"]: L += ["snmp-server group LABGRP v3 priv", "snmp-server user labuser LABGRP v3 auth sha <AUTH> priv aes 128 <PRIV>"]
    if d["security"] == "Hardened": L += ["no ip http server", "no cdp run", "banner motd # Authorised access only #"]
    return "\n".join(L)


def gen_switch(d, df):
    vl = "\n".join(f"vlan {r['VLAN']}\n name {r['Name']}" for _, r in df.iterrows())
    users = df[df["Name"].str.startswith("Users")].iloc[0]["VLAN"]
    s = f"""! ===== Core switch SW1 =====
hostname SW1
spanning-tree mode rapid-pvst
spanning-tree vlan 1-4094 priority 4096
{vl}
interface range GigabitEthernet1/0/1-{max(d['switches']+d['routers'],2)}
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk native vlan 999
!
! ===== Access switch template (SW2..SWn) =====
interface range FastEthernet0/1-{d['ports']-2}
 switchport mode access
 switchport access vlan {users}
 spanning-tree portfast
 spanning-tree bpduguard enable
"""
    if d["security"] != "Basic":
        s += " switchport port-security\n switchport port-security maximum 2\n switchport port-security violation restrict\n"
    s += f"interface range GigabitEthernet0/1-2\n switchport mode trunk\n switchport trunk native vlan 999\n!\n"
    if d["security"] == "Hardened":
        s += "ip dhcp snooping\nip dhcp snooping vlan " + ",".join(str(v) for v in df['VLAN']) + "\nip arp inspection vlan " + ",".join(str(v) for v in df['VLAN']) + "\n! unused ports: shutdown + assign to blackhole VLAN 999\n"
    return s


def gen_server(d, df):
    sv = df[df["Name"] == "Servers"]
    ip = sv.iloc[0]["Gateway"].rsplit(".", 1)[0] + ".10" if len(sv) else "<SERVER_IP>"
    gw = sv.iloc[0]["Gateway"] if len(sv) else "<GATEWAY>"
    ufw = {"HTTP/HTTPS": "ufw allow 80,443/tcp", "SSH": "ufw allow from <ADMIN_NET> to any port 22 proto tcp",
           "SFTP": "ufw allow from <ADMIN_NET> to any port 22 proto tcp", "DNS": "ufw allow 53",
           "DHCP": "ufw allow 67/udp", "NTP": "ufw allow 123/udp", "SMTP/IMAP": "ufw allow 587,993/tcp",
           "SQL Database": "ufw allow from <APP_SERVER_IP> to any port 5432 proto tcp",
           "SMB File Share": "ufw allow from <USER_NET> to any port 445 proto tcp", "Syslog": "ufw allow 514/udp"}
    rules = "\n".join(ufw[s] for s in d["services"] if s in ufw)
    return f"""# ===== Linux server (Ubuntu) =====
# /etc/netplan/01-lan.yaml
network:
  version: 2
  ethernets:
    eth0:
      addresses: [{ip}/{sv.iloc[0]['Mask'] and ipaddress.ip_network(sv.iloc[0]['Subnet']).prefixlen if len(sv) else 24}]
      routes: [{{to: default, via: {gw}}}]
      nameservers: {{addresses: [8.8.8.8, 1.1.1.1]}}
# firewall (default deny)
ufw default deny incoming
ufw default allow outgoing
{rules}
ufw enable
"""


def build_doc(d, df, warns):
    need, have, demand, uplink = capacity(d)
    L = [f"# Network Design Report - {d['name']}", "",
         "## 1. Design parameters", "",
         f"| Item | Value |\n|---|---|\n| Client nodes | {d['clients']} |\n| Switches ({d['ports']}-port) | {d['switches']} |\n| Routers | {d['routers']} |\n| Servers | {d['servers']} |\n| Printers | {d['printers']} |\n| Wi-Fi access points | {d['aps']} |\n| VLANs (user) | {d['vlans']} |\n| Firewall | {'Yes' if d['firewall'] else 'No'} |\n| DMZ | {'Yes' if d['dmz'] else 'No'} |\n| Topology | {d['topology']} |\n| Base network | {d['base']} |\n| Uplink | {d['uplink']} Gbps |\n| WAN | {d['wan']} |\n| Security profile | {d['security']} |", "",
         "## 2. Capacity check", "",
         f"- Switch ports required ~{need}, available {have}.\n- Estimated peak demand {demand:.0f} Mbps vs uplink {uplink:.0f} Mbps (oversubscription {demand/uplink:.2f}:1).", ""]
    if warns: L += ["### Warnings", ""] + [f"- {w}" for w in warns] + [""]
    L += ["## 3. IP addressing plan (VLSM)", "", df.to_markdown(index=False) if _has_tabulate() else df.to_string(index=False), "",
          "## 4. Protocols used", "", "### Core protocols (always present)", "",
          "| Protocol | Layer | Port | Purpose | Security note |", "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {e} | {f} |" for a, b, c, e, f in CORE_PROTOCOLS]
    L += ["", "### Services selected for this design", "", "| Service | Layer | Port | Purpose | Security note |", "|---|---|---|---|---|"]
    L += [f"| {s} | {SERVICES[s][0]} | {SERVICES[s][1]} | {SERVICES[s][2]} | {SERVICES[s][3]} |" for s in d["services"] if s in SERVICES]
    L += ["", f"## 5. Security measures ({d['security']} profile)", ""]
    for lvl in ["Basic", "Standard", "Hardened"]:
        L += [f"- {m}" for m in SECURITY_LEVELS[lvl]]
        if lvl == d["security"]: break
    L += ["", "### Threats and mitigations", "",
          "| Threat | Mitigation |\n|---|---|\n| ARP spoofing / MITM | DAI, port security, encrypted protocols |\n| Rogue DHCP | DHCP snooping |\n| VLAN hopping | Native VLAN unused, disable DTP, prune trunks |\n| Brute-force login | SSH keys, lockout, MFA, source ACLs |\n| Lateral movement | Inter-VLAN ACL/firewall default deny |\n| DoS / SYN flood | Rate limiting, SYN cookies, upstream filtering |\n| Eavesdropping | TLS, SSH, IPsec, WPA3 |", "",
          "## 6. Hands-on lab exercises", ""]
    L += [f"{i}. **{s}** - {SERVICE_EXERCISES[s]}" for i, s in enumerate([x for x in d["services"] if x in SERVICE_EXERCISES], 1)]
    L += ["", "## 7. Verification checklist", "",
          "- [ ] Each client receives an IP from the correct VLAN pool",
          "- [ ] Clients reach their default gateway and the Internet (`ping`, `traceroute`)",
          "- [ ] Inter-VLAN policy enforced (guest cannot reach servers)",
          "- [ ] Printers reachable only via print server / permitted VLAN",
          "- [ ] Shut one uplink and confirm failover (if redundant)",
          "- [ ] Capture traffic in Wireshark and confirm sensitive services are encrypted"]
    return "\n".join(L)


def _has_tabulate():
    try:
        import tabulate  # noqa
        return True
    except Exception:
        return False
