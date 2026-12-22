## Packet Tracer lab (L43): Faculty branch office with VLANs, DHCP, ACL and NAT

**Scenario.** The faculty's branch office has students (VLAN 10), staff (VLAN 20) and management (VLAN 30) on one switch and one router (router-on-a-stick). Students must not reach management. All three VLANs use DHCP (management host is static), and everyone reaches a web/DNS server on the "Internet" side through NAT. Tool: **Cisco Packet Tracer 8.2.x or 9.0.x**. Config files: `realtools/configs/packet_tracer/branch/*.cfg` (rendered from `netmodel.py`).

### Devices and cabling (use *Automatically Choose Connection Type*)
| Device (PT model) | Port | Connects to |
|---|---|---|
| BR-R1 (2911) | G0/0 | BR-SW1 G0/1 (trunk) |
| BR-R1 (2911) | G0/1 | ISP-R G0/0 |
| ISP-R (2911) | G0/1 | Server-PT FastEthernet0 |
| BR-SW1 (2960-24TT) | Fa0/2 / Fa0/3 / Fa0/4 | PC-S1 (VLAN 10) / PC-T1 (VLAN 20) / PC-M1 (VLAN 30) |

Name the devices exactly as in the table - the grader checks hostnames. Router port names differ on other PT models; stay with the 2911 and 2960.

### Addressing
| Network | Address plan |
|---|---|
| VLAN 10 STUDENTS | 192.168.10.0/24, gateway .1, DHCP (.1-.20 excluded) |
| VLAN 20 STAFF | 192.168.20.0/24, gateway .1, DHCP (.1-.10 excluded) |
| VLAN 30 MGMT | 192.168.30.0/24, gateway .1, switch SVI .2, PC-M1 static .10 |
| BR-R1 - ISP-R | 203.0.113.0/30 (BR-R1 .2, ISP-R .1) - documentation range, standing in for a public link |
| ISP LAN | 198.51.100.0/24, ISP-R .1, **Server-PT 198.51.100.10** (HTTP + DNS) |

### Build procedure
1. Place and cable the devices; open each device's **CLI** tab.
2. Paste the matching file: `enable`, `configure terminal`, paste the whole `.cfg`, `end`, then `write memory`. Do ISP-R and BR-SW1 first, then BR-R1.
3. **Server-PT:** Desktop > IP Configuration: 198.51.100.10 / 255.255.255.0 / gateway 198.51.100.1. Services > **HTTP** On; Services > **DNS** On, add record `www.example.test` type A -> 198.51.100.10.
4. **PC-M1:** static 192.168.30.10 / 255.255.255.0 / gateway 192.168.30.1. **PC-S1, PC-T1:** Desktop > IP Configuration > **DHCP**.
5. Wait for link lights to turn green (Realtime/Simulation toggle at bottom right can fast-forward).

### Verification (record the output as evidence)
| Test | Command / action | Expected |
|---|---|---|
| V1 VLANs | BR-SW1: `show vlan brief` | 10 STUDENTS, 20 STAFF, 30 MGMT active with Fa0/2-4 in the right VLAN |
| V2 trunk | BR-SW1: `show interfaces trunk` | G0/1 trunking, allowed 10,20,30 |
| V3 DHCP | PC-S1 `ipconfig` | 192.168.10.2x address, gateway .1, DNS 198.51.100.10 |
| V4 inter-VLAN | PC-T1 `ping 192.168.30.10` | succeeds (staff may reach management) |
| V5 ACL | PC-S1 `ping 192.168.30.10` | **fails** (administratively prohibited); BR-R1 `show access-lists` shows a non-zero match count on the deny line |
| V6 routing | BR-R1 `show ip route` | `S*  0.0.0.0/0 [1/0] via 203.0.113.1` plus connected networks |
| V7 NAT | PC-T1 `ping 198.51.100.10`; BR-R1 `show ip nat translations` | translations with inside global **203.0.113.2** |
| V8 name + web | PC-T1 Desktop > Web Browser `http://www.example.test` | the server page loads |

The first ping of a series often loses one packet while ARP completes; judge by the success rate of a second run.

### Simulation mode (what the packets do)
Switch to **Simulation**, add a simple PDU PC-T1 -> Server, and step with *Capture / Forward*. Click a PDU in the event list to see the layered details: 802.1Q tag on the trunk, the source address rewritten at BR-R1 (NAT), TTL decreasing. Packet Tracer shows PDU layers, not raw bytes; for byte-accurate analysis use Wireshark (L41/L42) or GNS3 (L44).

### Fault exercises (one at a time, on a saved copy)
| # | Fault | Expected symptom | Evidence to explain it |
|---|---|---|---|
| F1 | remove VLAN 20 from the trunk: `switchport trunk allowed vlan 10,30` on BR-SW1 | staff PCs lose DHCP and their gateway | `show interfaces trunk`, PC `ipconfig` |
| F2 | apply STUDENT-IN with `out` instead of `in` | students can reach management; ACL counters stay at zero | `show ip interface g0/0.10`, `show access-lists` |
| F3 | delete `ip nat inside` on `g0/0.20` | staff cannot reach the server; students can | `show ip nat translations`, `show running-config` |
| F4 | delete the default route | nobody reaches 198.51.100.10; local VLAN tests still pass | `show ip route` |

### Grade your build on the platform
Paste `show running-config` from BR-R1, BR-SW1 and ISP-R, and the outputs of V1, V5-V7, on the **Real Tools Grader** page. It reports each requirement as pass/fail with a hint. It checks pasted text only and cannot prove you ran the tool. (A 2960 does not list VLAN names in its running-config, which is why V1 uses `show vlan brief`.)

### Evidence table (template)
`Capture | Tool+version | Device | Command/test | Expected | Actual | Image file` for topology, V1-V8 and each fault.
