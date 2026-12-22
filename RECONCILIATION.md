# Reconciliation report - CPE 451 Integrated Lab Sections Platform

Reconciles the platform built in the previous step (500 generated problems, 30 labs, keyed to the *earlier* 15-chapter layout) with the newly supplied **CPE451 Complete Teaching Package** (31 Oct 2026), and with the earlier uploads (CEN 451 manual, lab manual v7, practical textbook v5, lecturer package v2, review reports, 50-project simulator).

## 1. Decision

The Complete Teaching Package is the newest and most complete master set (restructured textbook with a CLO table and 15-week plan, 150 graded items, 4 papers with marking schemes, 15 chapter datasets, 17 device templates, executed teaching models). Its chapter structure is therefore the **canonical layout** (`chapters.py`). Everything written against the earlier layout was re-keyed and keeps a `legacy_chapter`.

## 2. What changed in the platform

| Item | Before | After |
|---|---|---|
| Chapter structure | earlier 15-chapter layout | Complete Package layout (titles, CLOs, weeks) |
| Generated problems | 500 (146 templates) | 500 (181 templates); 84 problems from 35 new templates; IDs re-issued (C06-xx = chapter 6) |
| Official graded items | - | 150 imported (75 UG x 5 marks, 75 PG x 10 marks), CLO-tagged, guidance lecturer-only |
| Papers and marking | - | 4 papers (70/70/100/20) and 4 marking schemes imported and arithmetic-checked; lecturer-only |
| Labs | 30 | 45: 30 re-keyed + 6 package labs (L31-L36, device track + runnable static verification) + 4 dataset-driven labs (L37-L40) so every chapter has >= 2 + 5 real-tool labs (L00 environment, L41-L42 Wireshark, L43 Packet Tracer, L44 GNS3) |
| Datasets | 4 (lecturer package v2) | 4 + 15 chapter datasets from the package, with dictionary |
| Device templates | - | 17 .cfg files, parsed and linted; every lab-guide fault exercise reproduced statically |
| Access control | answer keys open to everyone | lecturer / student editions; `tools/build_student_edition.py` removes keys, papers, guidance and speaker notes |
| Verification | 23 groups | 114 groups in 7 suites (`python run_all_tests.py`) |

## 3. Chapter crosswalk (earlier layout -> canonical)

| Earlier ch | Earlier title | Problems now in canonical chapters | Labs |
|---|---|---|---|
| 1 | Foundations of Data Communication | ch1: 24 | L01->1, L02->1 |
| 2 | Transmission Fundamentals, Codes and Modulation | ch2: 29 | L03->2, L04->2 |
| 3 | Parallel and Serial Transmission, Synchronization and Efficiency | ch3: 27 | L05->3, L06->3 |
| 4 | Introduction to Error Detection and Data Compression | ch6: 14, ch7: 6 | L07->6, L08->7 |
| 5 | Protocols and Layered Architecture | ch4: 21, ch13: 4 | L09->4, L10->4 |
| 6 | Transport, Session and Network Layer Services; IEEE 802 Standards | ch4: 3, ch5: 27, ch9: 6 | L11->5, L12->9 |
| 7 | Error Control Coding | ch6: 20 | L13->6, L14->6 |
| 8 | Data Compression: Huffman and Dynamic Huffman Coding | ch7: 22 | L15->7, L16->7 |
| 9 | LAN Access Methods, Standards and MANs | ch8: 28 | L17->8, L18->8 |
| 10 | Peer-to-Peer and Client-Server Computing | ch11: 27, ch13: 4, ch14: 9 | L19->13, L20->11 |
| 11 | Network Operating Systems and Information Network Software | ch12: 22, ch14: 9 | L21->12, L22->14 |
| 12 | The Internet, IP Addressing, IPv4 and IPv6 | ch9: 32 | L23->10, L24->9 |
| 13 | Internet Services, Programming, Intranets, Administration and Security | ch10: 12, ch13: 16, ch14: 10 | L25->10, L26->13 |
| 14 | Emerging Trends, Performance Measurement and Troubleshooting | ch3: 3, ch14: 2, ch15: 18 | L27->15, L28->15 |
| 15 | Course Project, Laboratory Plan and Examination Practice | ch1: 3, ch6: 2, ch8: 6, ch9: 6, ch15: 4 | L29->15, L30->15 |

## 4. Canonical chapters: coverage

| Ch | Title | Weeks | CLOs | Generated | New-from-package | Official | Labs |
|---|---|---|---|---|---|---|---|
| 1 | Foundations of Data Communication | Weeks 1-2 | CLO1 CLO6 | 32 | 5 | 10 | L01, L02, L00 |
| 2 | Signals, Transmission Media and Communication Modes | Weeks 3 | CLO1 CLO2 CLO6 | 32 | 3 | 10 | L03, L04 |
| 3 | Serial Transmission, Synchronisation and Efficiency | Weeks 4-5 | CLO2 CLO6 | 34 | 4 | 10 | L05, L06 |
| 4 | Protocols, OSI and TCP/IP Architecture | Weeks 7-8 | CLO3 CLO5 | 28 | 4 | 10 | L09, L10, L41 |
| 5 | Transport Protocols, Session Services and Reliable Delivery | Weeks 9 | CLO3 CLO6 CLO9 | 33 | 6 | 10 | L11, L37 |
| 6 | Error Detection, Forward Correction and Feedback Control | Weeks 6, 10-11 | CLO4 CLO9 | 40 | 4 | 10 | L07, L13, L14 |
| 7 | Lossless Compression: Huffman and Adaptive Coding | Weeks 6, 10-11 | CLO4 CLO6 | 32 | 4 | 10 | L08, L15, L16 |
| 8 | Local Area Networks, Medium Access and Metropolitan Networks | Weeks 12 | CLO5 CLO6 | 38 | 4 | 10 | L17, L18, L31 |
| 9 | IPv4, IPv6 and Subnet Design | Weeks 15 | CLO8 CLO10 | 44 | 0 | 10 | L12, L24, L43, L35 |
| 10 | Routing, Name Services and Automatic Configuration | Weeks 9, 15 | CLO3 CLO8 | 34 | 22 | 10 | L23, L25, L44, L32, L33, L34 |
| 11 | Peer Systems, Client-Server Design and Transactions | Weeks 13 | CLO7 CLO10 | 31 | 4 | 10 | L20, L38 |
| 12 | Network Operating Systems and Shared Services | Weeks 14 | CLO7 CLO9 | 28 | 6 | 10 | L21, L39 |
| 13 | Internet, Intranet Services and Network Programming | Weeks 15 | CLO3 CLO7 CLO10 | 30 | 6 | 10 | L19, L26 |
| 14 | System Administration, Security, Backup and Recovery | Weeks 15 | CLO9 CLO10 | 36 | 6 | 10 | L22, L40 |
| 15 | Performance, Troubleshooting, Emerging Trends and Design Project | Weeks 15 | CLO6 CLO9 CLO10 | 28 | 6 | 10 | L27, L28, L29, L30, L42, L36 |

## 5. Lab numbering used by each source -> platform labs

| Source | Their lab | Title | Platform labs | Note |
|---|---|---|---|---|
| CEN 451 manual | Lab 0 | Environment Setup | L00 | Covered by L00 (installation guide for all three tools + environment checker). The guide follows vendor documentation checked on 2026-11-13; the authoring tool could not install the tools itself. |
| CEN 451 manual | Lab 1 | Data Representation and Transmission Modes | L03, L04 |  |
| CEN 451 manual | Lab 2 | Line Coding and Modulation | L04, L03 | Line coding is practised (L04); analogue modulation (ASK/FSK/PSK waveforms) appears only as bit-rate/baud problems - no dedicated modulation lab. |
| CEN 451 manual | Lab 3 | Serial/Parallel Transmission, Synchronisation and Efficiency | L05, L06 |  |
| CEN 451 manual | Lab 4 | Error Detection - Parity, Checksum and CRC | L07 |  |
| CEN 451 manual | Lab 5 | Error Correction (Hamming) and ARQ | L13, L14 |  |
| CEN 451 manual | Lab 6 | Huffman and Dynamic Huffman Coding | L15, L16 |  |
| CEN 451 manual | Lab 7 | Ethernet LAN and Switching | L31, L43, L17, L18 | Switch learning is covered by problems (n8_learn) and the L31 device lab; there is no executable switch simulator. |
| CEN 451 manual | Lab 8 | IPv4/IPv6 Addressing and Subnetting | L12, L24 |  |
| CEN 451 manual | Lab 9 | Routing - Static, RIP and OSPF | L32, L33, L34, L44, L23 |  |
| CEN 451 manual | Lab 10 | Protocol Analysis with Wireshark | L41, L42, L09, L10 |  |
| CEN 451 manual | Lab 11 | Client-Server and Peer-to-Peer Programming | L19, L38, L20 | Client-server is practised with real sockets (L19, L38); peer-to-peer appears only as a calculation (distribution time) - no P2P programming lab. |
| CEN 451 manual | Lab 12 | Network Services and NOS Administration | L21, L25, L39, L26 | NOS administration is modelled (permissions, DHCP/DNS behaviour); real Windows/Linux server administration needs a VM. |
| CEN 451 manual | Lab 13 | Performance Evaluation and Troubleshooting | L27, L28, L30, L37 |  |
| CEN 451 manual | Lab 14 | Network Security | L43, L35, L40, L21 |  |
| CEN 451 manual | Lab 15 | Capstone - Design a LAN / Client-Server Network | L29 |  |
| Lab manual v7 | Lab 1 | Introduction to Network Simulation Tools and Basic Topology Design | L00, L02, L43, L29, L31 |  |
| Lab manual v7 | Lab 2 | Modes of Data Transmission, Synchronization and Efficiency | L05, L06, L03 |  |
| Lab manual v7 | Lab 3 | Error Detection - Parity, Checksum and CRC (Python) | L07 |  |
| Lab manual v7 | Lab 4 | Data Compression - Huffman and Dynamic Huffman | L15, L16 |  |
| Lab manual v7 | Lab 5 | Protocol Analysis and OSI/TCP-IP with Wireshark | L41, L42, L09, L10 |  |
| Lab manual v7 | Lab 6 | IP Addressing, Subnetting, VLSM and IPv4 Configuration | L12, L24 |  |
| Lab manual v7 | Lab 7 | Basic LAN Design, Switching and Static Routing | L31, L43, L32, L29 |  |
| Lab manual v7 | Lab 8 | Dynamic Routing Protocols - RIP and OSPF | L33, L34, L44, L23 |  |
| Lab manual v7 | Lab 9 | Client-Server Architecture, DHCP, DNS and Basic Services | L19, L25, L35, L38 |  |
| Lab manual v7 | Lab 10 | Performance Measurement, Troubleshooting and Security Basics | L27, L28, L30, L40 |  |
| Complete package | L1 | VLANs and router-on-a-stick | L31 |  |
| Complete package | L2 | Static routing | L32 |  |
| Complete package | L3 | RIPv2 | L33 |  |
| Complete package | L4 | Single-area OSPF | L34 |  |
| Complete package | L5 | DHCP and dual-stack policy | L35 |  |
| Complete package | L6 | Executed teaching models | L36 |  |

## 6. Findings

| # | Finding | Where | Severity | Resolution |
|---|---|---|---|---|
| 1 | CEN 451 Lab 0 (environment setup) had no platform lab. | platform | Medium (gap) | L00 added: installation guide for Packet Tracer / Wireshark / GNS3, environment checker (`env_check.py`), simulated-machine tests. Guide follows vendor documentation checked 2026-11-13; the tools could NOT be installed in the authoring environment. |
| 2 | Packet Tracer `.pkt` files are proprietary and cannot be generated or validated here; Packet Tracer's version cannot be read from outside the program. | tool limitation | Design constraint | Configs rendered from one model + a grader for pasted `show running-config`/command output; Packet Tracer is reported as 'info', never as verified. |
| 3 | A Catalyst 2960 running-config does not list VLAN names (they live in vlan.dat), so a running-config-only grader would be wrong. | platform design | Medium (would mis-grade) | Grader checks trunk/access/SVI in the running-config and VLAN names from `show vlan brief` output. |
| 4 | GNS3 has two API lines (2.2.x /v2 without login; 3.0.x /v3 with token login). | tool limitation | Medium | `gns3_build.py` supports both and is tested against a mock server of each; it has NOT run against a live GNS3 (stated in the script and lab). |
| 5 | VPCS prints the final trace hop with a leading '*' (destination unreachable on the probe port). | platform | Low | Trace parser fixed after the lab test caught it; covered by tests. |
| 6 | Two incompatible chapter layouts (e.g. error control = ch7 vs ch6; VLAN/LAN = ch9 vs ch8; IPv4/IPv6 = ch12 vs ch9; DNS/DHCP = ch13 vs ch10). | platform vs package | High (breaks every cross-reference) | Canonical layout adopted; re-keyed with `legacy_chapter`; crosswalk page and table above. |
| 7 | The platform exposed official-style answer keys to every user, contradicting the package's rule that marking schemes and the answer bank stay out of candidate distributions. | platform | High (policy) | Lecturer/student editions; student build deletes keys, papers, guidance and speaker notes (tested). Generated-problem and lab solutions remain open by design for self-study. |
| 8 | Troubleshooting lab L30 did not flag a host configured with its subnet's network/broadcast address; the package's chapter-9 dataset has such hosts ('reserved host address'). | platform | Medium (gap) | L30 extended and tested against the package dataset. |
| 9 | Marking key PG Q4b prints half-width 1.520721; 2.776445 x 0.5477226 = 1.5207216 rounds to 1.520722 (truncated, not rounded). The stated interval [.47928, 3.52072] is correct. | package: marking scheme | Cosmetic | Recorded and asserted in the audit; recommend editing the key to 1.520722. |
| 10 | `case_results.json` stores ch14 event ids as strings ('2') while other chapters store numbers. | package: results file | Cosmetic | Tests compare as text; no change to package data. |
| 11 | VLAN 20 is named SERVERS in access_vlans.cfg but STAFF in trunk_switch.cfg. | package: configs | Low (naming) | Surfaced by lab L31 and the Config Checker; choose one name before building the topology. |
| 12 | 192.168.10.0/24 and 192.168.30.0/24 are reused with different meanings in L1/L5 (VLAN 10/30) and L2-L4 (three-router LANs). | package: lab guide | Low (learner confusion) | Noted in labs; do not mix topologies. |
| 13 | Guide labels L5 'textbook chapter 9' while DHCP is taught in chapter 10 (IPv6/ACL parts are chapter 9). | package: lab guide | Low | Kept as stated in the guide; L35 text explains the split. |
| 14 | DHCP pool has no DNS option; a working lease does not prove name resolution. | package: configs | Info (documented design choice) | Linter reports it as information; L35 exercise states the point. |
| 15 | CLO table vs the bank's per-chapter CLO alignment. | package: textbook vs bank | none | Identical for all 15 chapters (tested); platform now tags every problem with CLOs and weeks. |
| 16 | Package scripts regenerate their own datasets and results. | package: scripts | none | Run in a scratch copy: all 15 CSVs byte-identical (seed 451), case_results.json identical, validate_package passes. |
| 17 | Package algorithms (Hamming, CRC, Huffman, framing) vs platform implementations. | package vs platform | none | Exhaustive equivalence (all 16 Hamming words x 7 errors; 5 generators x 64 CRC inputs; 200 random Huffman texts); framing bytes identical (UG13.3: 258 -> 00 00 01 02). |
| 18 | Numerical answers in the package's graded bank and marking schemes. | package | none (1 cosmetic, above) | 54 bank items and 12 marking-scheme parts' stated numbers (of 32 parts in the schemes) checked against independent recomputation. |
| 19 | Earlier echo-server lab relied on one recv() per message (fine for an echo, wrong for records). | platform | Low | L38 added with exact-read framing, size validation and a two-records-one-send demonstration. |

## 7. What the tests prove (and what they do not)

Run `python run_all_tests.py`:

- `test_problem_bank.py` (23): structure of all 500; each answer accepted by its own checker; known textbook values; independent re-derivations parsed back out of the question text; mutation-tested.
- `test_new_templates.py` (7): independent re-derivation of the 35 templates added from the package (brute force, Floyd-Warshall, bounded-edge Bellman-Ford, numerical integration of the Student-t density for every t value used).
- `test_labs.py` (6): all 40 labs run and pass their own assertions; every exercise runs; starters fail until completed; package labs carry the guide text verbatim and reference existing configs.
- `test_config_lint.py` (11): templates consistent; each lab-guide fault exercise is detected by the linter/model.
- `test_package_reconciliation.py` (29): A reproducibility, B cross-implementation, C all 15 datasets re-derived with platform code, D structure (CLOs, weeks, paper totals, credit sums), E numeric audit.
- `test_realtools.py` (35): real-tool material - capture files (independent checksum/reader, determinism, corruption detection), casebook analyzer vs construction truth, model and renderings, Packet Tracer grader vs 16 injected faults, GNS3 builder vs a mock v2/v3 server, environment checker on simulated machines, guide-vs-model consistency. Mutation-tested.
- `test_editions.py` (2): student build contains no keys/guidance/notes and still runs; lecturer gating; mark arithmetic.

**Real-tool material (Packet Tracer / Wireshark / GNS3):** see `realtools/README.md`. Verified: file formats (independent reader and checksum implementation), agreement between construction ground truth and the analyzer for all six captures, rendered configurations parse back to the model, failover paths computed two independent ways, grader behaviour on 16 injected faults, GNS3 request logic against mock servers. **Not verified: acceptance by the real tools** - none of Wireshark, Packet Tracer, GNS3, FRR or IOS could be installed or run in the build environment.

**Not verified / out of scope of this reconciliation:** the textbook body and its Appendix A solutions (38k words) were read at structure level only; the slide worked examples were indexed, not individually audited; figures, rendered report PNGs and `render_reports.py` (needs reportlab/PyMuPDF) were not regenerated; no native Packet Tracer/GNS3/IOS/Wireshark execution (the Config Checker is static inspection); pedagogical quality and wording of questions were not assessed; Streamlit was not installed in the build sandbox, so the UI was exercised against a stub (all pages, both editions, with and without button presses) but not in a real browser.

## 8. Decisions left for the lecturer

1. Confirm the Complete Package layout is the one to teach (this report assumes it; the earlier layout remains traceable).
2. Choose one name for VLAN 20 and decide whether L1/L5 and L2-L4 should use different address blocks.
3. Correct the PG Q4b key to 1.520722 (optional).
4. Decide whether student-facing deployments should also withhold generated-problem and lab solutions (they are open by design).
5. Capture native Packet Tracer/GNS3/Wireshark evidence for L31-L35 using the supplied capture record.
