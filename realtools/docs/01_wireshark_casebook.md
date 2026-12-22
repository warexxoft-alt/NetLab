## Wireshark casebook (labs L41 and L42)

**Files:** `realtools/captures/*.pcap` (and `04_http_session.pcapng`). They are **synthetic, byte-accurate captures** built for teaching - not recordings of a live network - so addresses are documentation/private ranges and timings are exact round numbers.

### Workflow for every case
1. File > Open the capture. Note packet count and duration (Statistics > Capture File Properties).
2. Statistics > **Protocol Hierarchy** and **Conversations** (IPv4 / TCP / UDP tabs). Record the top talkers.
3. Apply the display filters listed for the case. Colour rules and the *Info* column tell the story; add a column for `frame.time_delta_displayed` (View > Time Display Format > *Seconds Since Previous Displayed Packet*).
4. **Analyze > Expert Information** - list every warning and note.
5. Answer the case questions, **then** run `python -c "import pcap_tools as P; import json; print(json.dumps(P.analyze(P.read_capture('realtools/captures/FILE')), indent=1))"` (or the platform page) and compare with what you found. A difference is a finding: investigate it.
6. To see the checksums verified: Edit > Preferences > Protocols > TCP / UDP / IPv4 > tick *Validate the checksum if possible*; correct frames show `[correct]`.

### Cases
| Case | File | Skills | Useful filters |
|---|---|---|---|
| C1 ARP, ping, unreachable | `01_arp_icmp_unreachable.pcap` | ARP resolution, ICMP echo RTT, ICMP type 3 | `arp`, `icmp.type == 8`, `icmp.type == 3` |
| C2 DNS failures | `02_dns_failures.pcap` | transaction IDs, NXDOMAIN, retransmitted queries, second resolver | `dns`, `dns.flags.rcode == 3`, `dns.flags.response == 0` |
| C3 DHCP and a rogue server | `03_dhcp_rogue_server.pcap` | DORA, option 53/54/51/3/6, two offers | `dhcp` (older builds: `bootp`), `dhcp.option.dhcp == 2` |
| C4 One web page | `04_http_session.pcap(ng)` | handshake RTT, Follow TCP Stream, segmentation, FIN vs RST | `tcp.stream eq 0`, `http`, `tcp.flags.reset == 1` |
| C5 TCP loss recovery | `05_tcp_loss_recovery.pcap` | duplicate ACKs, fast retransmit, RTO, sequence graph | `tcp.analysis.retransmission`, `tcp.analysis.duplicate_ack`, `tcp.analysis.fast_retransmission` |
| C6 Trunk, OSPF, IPv6 ND | `06_trunk_ospf_nd.pcap` | 802.1Q tags, OSPF Hello timers, ICMPv6 NS/NA | `vlan.id == 10`, `ospf.msg.hello`, `icmpv6.type == 135 \|\| icmpv6.type == 136` |

### Extra tools to practise (all in Wireshark)
* **Statistics > I/O Graphs** (C5: spot the 250 ms stall), **TCP Stream Graphs > Time Sequence (tcptrace)** (C5), **Statistics > Flow Graph** (C2, C4), **Analyze > Follow > TCP Stream** (C4), **File > Export Objects > HTTP** (C4).
* **Capture filters (BPF)** are typed *before* capturing and use a different syntax from display filters: `host 192.168.10.10`, `port 53`, `tcp port 80`, `icmp`, `vlan 10`. Display filters use field names: `ip.addr == 192.168.10.10`.
* **Export:** File > Save As to pcapng (default) or pcap; both open in `pcap_tools.read_capture`.

### Capture your own (real) traffic
Start a capture on your Wi-Fi/Ethernet interface with the capture filter `port 53 or icmp`, run `ping 8.8.8.8` and `nslookup example.org`, stop, save, then run the platform analyzer on **your** file. Do this only on networks you are allowed to monitor.
