# Real-tool labs: Packet Tracer, Wireshark, GNS3 (L00, L41-L44)

| Lab | Tool | What you do | Platform support |
|---|---|---|---|
| **L00** | all three | install and verify the environment (Lab 0) | `env_check.py`, guide `docs/00_environment_setup.md`, tools matrix |
| **L41** | Wireshark | read ARP/ICMP/DNS/DHCP/HTTP captures | `captures/01-04*.pcap(ng)`, `pcap_tools.py` analyzer, casebook |
| **L42** | Wireshark | TCP loss recovery, OSPF timers, VLAN trunk, IPv6 ND | `captures/05-06*.pcap` |
| **L43** | Packet Tracer 8.2.x / 9.0.x | branch office: VLANs, DHCP, student ACL, NAT; four fault exercises | `configs/packet_tracer/branch/*.cfg`, `labgrade.py` grader |
| **L44** | GNS3 + FRR + VPCS + Wireshark | three-site OSPF WAN, live capture, link-failure experiment | `configs/gns3/{frr,vpcs}/*`, `gns3_build.py`, expected evidence from the model |

## Layout
```
realtools/
  captures/   6 synthetic captures (81 frames) + a pcapng copy of case C4 + answer_keys.json (lecturer only)
  configs/    packet_tracer/branch (3 IOS), packet_tracer/wan_ios (3 IOS), gns3/frr (3 FRR), gns3/vpcs (3 VPCS)   - all rendered from netmodel.py
  docs/       00 environment, 01 Wireshark casebook, 02 Packet Tracer branch, 03 GNS3 WAN failover
  tools_matrix.json   tool versions / download rules, checked 2026-11-13, with sources
```
Regenerate: `python pcap_cases.py` (captures) and `python netmodel.py` (configs). Verify: `python tests/test_realtools.py`.

## What is real and what is not
* **Real, verified here:** the capture files are valid classic pcap / pcapng with correct IPv4/TCP/UDP/ICMP/ICMPv6/OSPF checksums (checked by an independent implementation); the analyzer, model, grader and builder logic.
* **Synthetic:** the captures are built for teaching with exact timings, not recorded from a live network.
* **Not verified:** that Wireshark, Packet Tracer, GNS3, FRR or IOS accept every file and command. None could be installed in the build environment. Capture real evidence with the tables in each guide.
* Packet Tracer `.pkt` files are proprietary; the labs give configurations and a grader instead. The GNS3 REST script has only run against mock servers.
