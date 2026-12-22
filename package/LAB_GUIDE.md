# Configuration and simulator laboratory guide

Use isolated institution-authorised devices or simulators. Record application version, device model, interface mapping and supported commands before applying a template. Each exercise below distinguishes expected behaviour from output the student must obtain.

## Three-router addressing reference

| Device | Interface | Address | Role |
|---|---|---|---|
| R1 | G0/0 | 192.168.10.1/24 | LAN10 |
| R1 | G0/1 | 10.0.12.1/30 | R1–R2 |
| R2 | G0/0 | 10.0.12.2/30 | R1–R2 |
| R2 | G0/1 | 10.0.23.1/30 | R2–R3 |
| R3 | G0/0 | 10.0.23.2/30 | R2–R3 |
| R3 | G0/1 | 192.168.30.1/24 | LAN30 |

Connect PC-A through an access switch to R1 LAN10 and PC-B through an access switch to R3 LAN30. Connect the listed transit pairs directly. Substitute supported interface names consistently. Use only one routing method at a time.

## L1 VLANs and router on a stick

Textbook chapter 8. Templates: access_vlans.cfg, trunk_switch.cfg, router_on_a_stick.cfg.

Use one switch uplink G0/1 to router G0/0. Switch F0/1 hosts students VLAN10, F0/2 staff VLAN20 and F0/3 management VLAN30. Use static PC addresses .10 in each 192.168.VLAN.0/24 and gateway .1. Add corresponding 2001:db8:451:VLAN::10/64 addresses and ::1 gateways where supported.

1. Save an empty topology and record device models and actual interface names.
2. Create VLANs and access membership. Confirm show vlan brief before adding routing.
3. Configure the trunk allowed list 10,20,30 on the switch uplink. Do not configure a switchport access VLAN on that uplink.
4. On router G0/0 use no IP address and enable the link. Create subinterfaces with matching dot1Q VLAN IDs and the stated IPv4/IPv6 addresses.
5. Assign host settings. Test local gateway, then remote authorised hosts, first IPv4 and then IPv6.
6. Inspect show interfaces trunk, show ip route, show ipv6 route and show ipv6 neighbors. Save actual outputs and project file.

**Expected behaviour:** All three connected subnets should exist on the router. Correctly attached hosts reach their local gateway and remote authorised hosts. The initial L1 design permits inter-VLAN forwarding and is not yet a security policy.

**Fault exercise:** Remove VLAN20 from the trunk allowed list in a saved fault copy. Isolate the resulting symptom by comparing link state, VLAN membership and trunk output, then restore and retest.

**Actual screenshot evidence required:** Capture S1 VLAN table, trunk output, router connected routes and one IPv4/IPv6 endpoint success. These screenshots must come from the actual selected simulator.

## L2 Static routing and return paths

Textbook chapter 10. Templates: R1_baseline.cfg, R2_baseline.cfg, R3_baseline.cfg and matching static files.

Use the Appendix C three-router topology. R1 G0/0 LAN10, G0/1 transit12; R2 G0/0 transit12 and G0/1 transit23; R3 G0/0 transit23 and G0/1 LAN30. PC-A is 192.168.10.10/24 gateway .1; PC-B is 192.168.30.10/24 gateway .1.

1. Apply only the baseline interface blocks first and inspect connected routes.
2. Test R1 to its directly connected R2 transit neighbour and R2 to R3.
3. Enter each routers corresponding static route file. Check next-hop membership rather than guessing an exit interface.
4. From PC-A test PC-B and reverse the direction.
5. Inspect remote LAN route entries on R1 and R3 plus both LAN routes on R2.
6. Remove one return-path route in a saved copy and compare endpoint and router-sourced tests.

**Expected behaviour:** Both endpoint directions should work if hosts and policy allow them. Static templates intentionally cover remote LAN reachability; they do not assert full reachability to every transit address from every router source.

**Fault exercise:** Delete R3 remote LAN10 route and demonstrate why the forward route on R1 alone is insufficient. Restore the exact route and repeat both endpoint tests.

**Actual screenshot evidence required:** Capture interface state, endpoint gateways, relevant route entries and the fault/repaired tests.

## L3 RIPv2 comparison

Textbook chapter 10. Templates: Baseline files plus R1_rip.cfg, R2_rip.cfg, R3_rip.cfg.

Use a fresh copy of L2 baseline with static remote routes removed. Keep the same link and host addressing.

1. Verify that no static route from L2 remains, because its preference could mask RIP results.
2. Apply version2, no auto-summary and intended network statements.
3. Keep access LAN interfaces passive and transit interfaces active.
4. Inspect show ip protocols and show ip route. Wait for actual route learning rather than assigning a fabricated convergence time.
5. Test both endpoint directions and identify R-coded remote routes.
6. Record a protocol comparison: hop metric, masks carried and the stated reachable-hop limitation.

**Expected behaviour:** Remote LANs appear as RIP-learned routes and support the intended traffic. The supplied custom distance-vector model illustrates a recurrence but is not execution of these IOS commands.

**Fault exercise:** Make one transit interface passive in a fault copy. Inspect neighbour communication and route learning, then repair.

**Actual screenshot evidence required:** Capture RIP version/network/passive settings, remote route entries and endpoint evidence.

## L4 Single area OSPF

Textbook chapter 10. Templates: Baseline files plus R1_ospf.cfg, R2_ospf.cfg, R3_ospf.cfg.

Use a fresh baseline with no static or RIP alternatives. All transit adjacencies are in area0 with unique router IDs.

1. Configure OSPF process1 with unique router IDs and precise wildcard matches.
2. Keep R1 LAN and R3 LAN passive. Keep both sides of each router transit link active.
3. Inspect show ip ospf neighbor and confirm the neighbours appropriate for each link.
4. Inspect route table O entries and the advertised access networks.
5. Test endpoint paths and compare the costs reported by the actual devices.
6. For an optional redundant-link exercise, specify every new address and cost, test before failure, remove one link and record probe-based recovery.

**Expected behaviour:** R2 should discover R1 and R3 on the two transit links. Passive access LANs remain advertised but do not form endpoint adjacencies. Exact neighbour state and cost depend on the selected device/network type and configuration.

**Fault exercise:** Create a mismatched area on one transit end in a saved copy. Explain absent adjacency using the configuration evidence. Restore matching area0 and retest.

**Actual screenshot evidence required:** Capture neighbour table, configured passive interfaces, relevant O routes and actual failure/recovery observations if measured.

## L5 DHCP and dual stack access policy

Textbook chapter 9. Templates: router_on_a_stick.cfg, management_policy_ipv4.cfg, management_policy_ipv6.cfg.

Extend L1 with the supplied student DHCPv4 pool and optional IPv6 access-list support. DNS is deliberately not supplied by this pool because no resolver server is assumed.

1. Set one student host to DHCPv4 and record the actual lease, prefix and gateway.
2. Confirm that lack of a DNS option is a design choice in this isolated exercise, not proof of working name resolution.
3. Read both policy files before attachment. Apply the IPv4 student inbound ACL only to the stated router subinterface.
4. Test student-to-management denial and an allowed student flow to a non-management teaching endpoint.
5. If the simulator supports the supplied IPv6 syntax, attach the IPv6 policy and test corresponding IPv6 flows plus necessary local ND functions.
6. Retain a management access path and assess router-local control separately. These subnet ACLs do not constitute complete device management hardening.

**Expected behaviour:** Permits and denies should match the matrix for the tested address family and interface. IPv4 enforcement alone does not constrain IPv6. ND permissions and platform syntax require local validation.

**Fault exercise:** In a fault copy omit the IPv6 filter while leaving IPv4 restricted. Demonstrate the policy gap using an approved test, then restore equivalent intended controls.

**Actual screenshot evidence required:** Capture lease details, ACL definitions and counters, one permit and one deny in each tested family. Record unsupported syntax rather than inventing output.

## L6 Executed teaching models and report evidence

Textbook chapter 15. Templates: scripts/simulator.py, analyse_cases.py, case_results.json.

Python3.10 or later and the supplied CSV files. The model uses static undirected nonnegative costs and synchronous distance-vector rounds.

1. Run python scripts/generate_data.py, then python scripts/analyse_cases.py and python scripts/validate_package.py from the package root.
2. Inspect the baseline shortest path and remove the R2–R4 edge as specified in code.
3. Compare the resulting graph path with the synchronous distance-vector history.
4. Replay VLAN learning events and inspect each VLAN-scoped action.
5. Review CRC trial outcomes, transaction replays and merged outages.
6. Compare the bundled rendered report captures with case_results.json. They are output records, not Packet Tracer/GNS3 GUI screenshots.

**Expected behaviour:** Baseline path is R1–R2–R4 cost4 and the stated failed-edge path is R1–R3–R4 cost6. Independent algorithms should agree on final costs for the small connected baseline graph.

**Fault exercise:** Change one edge cost in a copy of the CSV, rerun and explain the new path. Preserve the original dataset and avoid interpreting graph iterations as measured seconds.

**Actual screenshot evidence required:** Submit command log, changed input, regenerated results and the explicit model-scope statement.

## Native capture record

| Capture | Application/version | Device | Command or test | Expected | Actual | Image filename |
|---|---|---|---|---|---|---|
| Topology | | | | | | |
| Interfaces | | | show ip interface brief | | | |
| VLAN/trunk | | | show vlan brief / show interfaces trunk | | | |
| Routing | | | show ip route / show ipv6 route | | | |
| OSPF | | | show ip ospf neighbor | | | |
| DHCP | | | show ip dhcp binding | | | |
| IPv4 permit/deny | | | endpoint tests | | | |
| IPv6 permit/deny | | | endpoint tests plus ND | | | |

Keep the original project file with screenshots. A screenshot without configuration, test direction and interpretation is insufficient to demonstrate correct behaviour.