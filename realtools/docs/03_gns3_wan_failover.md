## GNS3 + Wireshark lab (L44): Three-site WAN with OSPF failover

**Scenario.** HQ (R1), Branch 1 (R2) and Branch 2 (R3) are joined in a triangle. OSPF should send traffic along the cheapest path; when the R1-R2 link fails, traffic must reroute through R3 without anyone touching a router. You will build it, prove it with ping/trace, and watch OSPF on the wire with Wireshark. Tool: **GNS3 (2.2.x or 3.0.x) with Docker FRR routers and VPCS PCs** - all free, no Cisco images needed. The same model also renders as Cisco IOS (`realtools/configs/packet_tracer/wan_ios/`) if you prefer Packet Tracer or hold IOSv images.

### Topology and addressing
| Link | A side | B side | OSPF cost |
|---|---|---|---|
| R1-R2 | R1 eth1 10.0.12.1/30 | R2 eth1 10.0.12.2/30 | 10 |
| R2-R3 | R2 eth2 10.0.23.1/30 | R3 eth1 10.0.23.2/30 | 10 |
| R1-R3 | R1 eth2 10.0.13.1/30 | R3 eth2 10.0.13.2/30 | 30 |
| LAN1 | R1 eth0 192.168.10.1/24 | PC1 e0 192.168.10.10 | - |
| LAN2 | R2 eth0 192.168.20.1/24 | PC2 e0 192.168.20.10 | - |
| LAN3 | R3 eth0 192.168.30.1/24 | PC3 e0 192.168.30.10 | - |

Router IDs 1.1.1.1 / 2.2.2.2 / 3.3.3.3, single area 0, LAN interfaces passive.

### Build (choose one)
* **Script:** `python gns3_build.py --dry-run` shows the API calls; then `python gns3_build.py --server http://127.0.0.1:3080 --frr-template "FRR"` (GNS3 3.0: add `--api v3 --user ... --password ...`). It creates the 6 nodes, sets 3 adapters on each router and wires the 6 links. *The script was tested only against a mock server; if your GNS3 rejects a call it prints the server's message - then build by hand.*
* **By hand:** new project; drag 3 **FRR** and 3 **VPCS** nodes; give each FRR node 3 adapters (Configure > Network); wire per the table above (PCx e0 to Rx eth0; the router-router links on eth1/eth2 as listed).

### Configure
1. Start all nodes. FRR routers: open the console (double-click), type `vtysh`, then `configure terminal` and paste the router's file from `realtools/configs/gns3/frr/Rn.conf` (skip the first line `frr defaults traditional` if vtysh complains), `end`, `write memory`.
2. IP forwarding: in the container shell `sysctl net.ipv4.ip_forward` must be 1; if 0, `sysctl -w net.ipv4.ip_forward=1`. If OSPF commands are rejected, the `ospfd` daemon may be disabled in `/etc/frr/daemons`; set `ospfd=yes` and restart the node.
3. VPCS: paste `realtools/configs/gns3/vpcs/PCn.vpc` (`ip 192.168.10.10/24 192.168.10.1` then `save`).

### Verify (baseline)
* FRR: `show ip ospf neighbor` (two neighbours in **Full** after about 40 s), `show ip route ospf`, `show ip ospf interface brief`.
* VPCS: `ping 192.168.30.10`, `trace 192.168.30.10`.

{{EXPECTED}}

### Capture OSPF with Wireshark inside GNS3
Right-click the **R1-R2 link > Start capture**; GNS3 opens Wireshark on that link. Filter `ospf`. Identify Hello (224.0.0.5, IP protocol 89, hello interval 10 s, dead 40 s), then Database Description, LS Request, LS Update and LS Ack as adjacency forms. Compare with `06_trunk_ospf_nd.pcap` (L42, case C6) where one router uses different timers.

### Failover experiment
1. Keep a ping running from PC1 (`ping 192.168.30.10 -t` repeats on VPCS) and the R1-R2 capture open.
2. Right-click the **R1-R2 link > Suspend** (or stop it). Note the time.
3. Watch: hellos stop; after the **dead interval (40 s)** R1 and R2 drop the adjacency; LSAs flood; ping resumes. Count lost replies (the outage ~ the dead interval).
4. `trace` and the reply **TTL** change (see the table above). `show ip route ospf` on R1 now shows the route via 10.0.13.2.
5. Resume the link; the original path returns after the adjacency re-forms.

### Extensions
* `ip ospf network point-to-point` on the /30 links (no DR election, faster adjacency); `ip ospf hello-interval 2` / `dead-interval 8` to shorten the outage - change both ends or the adjacency will not form (compare case C6).
* Raise the R1-R3 cost to 5 and predict the new paths before testing.

### Evidence table (template)
`Capture | Tool+version | Node | Command | Expected | Actual | Image file` for: topology screenshot, `show ip ospf neighbor`, ping/trace before, capture of Hello and LSU, outage time, ping/trace after, restored state.
