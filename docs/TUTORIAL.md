# CPE 451 + NetLab - Platform Tutorial

This tutorial takes you from installation to a finished capstone. It is written for **students** (sections 1-13) and **lecturers** (section 14).
**Access model:** administrators have full access everywhere. **LAN Design Studio, Lab 0 & Real Tools and Hands-on Projects are fully open to every signed-in user** (downloads, exports, tool connections). In all other sections non-administrators have *read-only* use (no downloads/exports, no server-side code execution, no copying or printing, watermarked screen) - see sections 17 and 18.
The platform joins four things in one app: **lecture notes** condensed from the CPE 451 textbook, a **problem bank and 45 practical labs**,
**50 hands-on simulations**, and a **LAN Design Studio with 500 parameterised projects**. Everything uses synthetic teaching data.

## 1. Install and start

You need Python 3.10 or newer.

1. Unzip the package and open a terminal in the folder that contains `app.py`.
2. (Recommended) create an isolated environment:
   * Windows: `py -3.10 -m venv .venv` then `.venv\Scripts\activate`
   * macOS / Linux: `python3 -m venv .venv` then `source .venv/bin/activate`
3. Install: `pip install -r requirements.txt`
4. Start: `streamlit run app.py` - the browser opens at http://localhost:8501.
5. Optional health checks: `python run_all_tests.py` (all verification suites) and `python env_check.py` (is this PC ready for Packet Tracer, Wireshark and GNS3?).

Two small database files are created **in the app folder**: `netlab_users.db` (accounts) and `progress.db` (your answer attempts).
If the folder is read-only the app falls back to your home folder (`~/.netlab`) and then the temp folder; set `NETLAB_DB` to choose a path.

## 2. Create your account and sign in

Nothing is visible until you sign in.

* **Pre-register** (second tab): full name, email, username, institution, role, password. At registration you can choose **Student** or **Other** only.
  Passwords need 8+ characters with an upper-case letter, a lower-case letter and a digit.
* **Log in** (first tab) with your username or email. Five wrong passwords lock the account for 15 minutes.
* **Default administrator (first run):** username `admin`, password `Admin@12345` (or the value of the environment variable `NETLAB_ADMIN_PASSWORD`).
  You are forced to choose a new password at the first login. The login screen shows this hint only until the account has been used.
* **Roles:** only the administrator can change a user's role (Student, Lecturer / Instructor, Researcher, Network Engineer, IT Administrator, Other) under
  **Admin: user accounts**. The administrator can also approve, disable, delete or reset the password of a user. Start the app with `NETLAB_REQUIRE_APPROVAL=1`
  if new sign-ups must be approved before they can log in.
* Your **username is your student identity**: attempts in the Problem Bank and Graded Bank are saved under it automatically (see *Progress & Export*).
* Use **Change password** and **Log out** in the sidebar.

## 3. A tour of the sidebar

| Section | What it is for |
|---|---|
| Course Map | Chapters, learning outcomes (CLO1-CLO10), 15-week plan, coverage counts |
| Lecture Notes | Chapter notes, 105 worked examples, 75 exercises with solutions, formula sheet, glossary, search |
| Tutorial | This document |
| Problem Bank (500) | Generated problems with worked solutions and *New numerical variant* |
| Graded Bank (150 official) | 75 undergraduate (5 marks) + 75 postgraduate (10 marks) items |
| Lab Practice (45) | Labs with starter code, run button, reference solution, rubric |
| Lab 0 & Real Tools **(open to all)** | **Live connections** to Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker and Packet Tracer; CPU virtualization, RAM and disk readiness; plus the Wireshark casebook, Packet Tracer grader and GNS3 evidence checker |
| Device Config Checker | Static inspection of router/switch/dual-stack configurations (17 templates, 10 fault scenarios) |
| Simulation Labs (NetLab) | Data transmission, error detection, protocol configuration (interactive) |
| Hands-on Projects (50) **(open to all)** | Five categories x ten working simulations sharing one set of design parameters |
| LAN Design Studio (500) **(open to all)** | 500 parameterised LAN / client-server projects with images, IP plan, configs, report |
| Assessment | Course-mark calculator (10 % CA, 20 % practical, 70 % exam), worksheet builder, papers (lecturer) |
| Datasets | The 15 chapter case datasets plus earlier datasets |
| Calculators | Quick calculators for delays, subnets, efficiency and more |
| Chapter Crosswalk & Resources | Which lab / problem / project belongs to which chapter; NetLab protocol and security reference |
| Progress & Export | Your attempts and accuracy per chapter; downloads of your attempts (CSV), the 500 problems (CSV / JSON / Markdown) and the lab manual |

## 4. A 15-week study path

Follow the teaching plan; each row tells you what to read, practise and build. (Chapter numbers follow the textbook.)

| Weeks | Chapters | Focus | Labs (Lab Practice) | Hands-on projects |
|---|---|---|---|---|
| 1-2 | 1 | Development, source data, simple networks and topology design | L00, L01, L02 | 1.7 |
| 3 | 2 | Signals, directional modes, codes and media choice | L03, L04 |  |
| 4-5 | 3 | Serial and parallel transfer, synchronisation and efficiency | L05, L06 |  |
| 6 | 6, 7 | Detection, checksum and compression principles (introduction) | L07, L08, L13, L14, L15, L16 | 1.1, 1.2, 1.3, 1.8, 3.1, 3.2, 3.3, 3.4, 3.5 ... |
| 7-8 | 4 | OSI, Internet stack, addressing and encapsulation | L09, L10, L41 | 3.9, 3.10 |
| 9 | 5, 10 | Transport, sessions, standards and routing concepts (introduction) | L11, L23, L25, L32, L33, L34, L37, L44 | 1.4, 1.9, 1.10, 2.2, 2.3, 2.4, 2.5, 4.8 |
| 10-11 | 6, 7 | FEC, ARQ, CRC, block codes and Huffman methods | L07, L08, L13, L14, L15, L16 | 1.1, 1.2, 1.3, 1.8, 3.1, 3.2, 3.3, 3.4, 3.5 ... |
| 12 | 8 | Ethernet, token access, FDDI, WLANs and MANs | L17, L18, L31 | 2.6, 2.7, 4.10, 5.4 |
| 13 | 11 | Client-server design, interfaces and transactions | L20, L38 | 2.10, 4.2 |
| 14 | 12 | Network OS functions and historical comparisons | L21, L39 | 4.9, 5.3 |
| 15 | 9, 10, 13, 14, 15 | IPv4/IPv6, Internet services, security and project presentation (synthesis) | L12, L19, L22, L23, L24, L25, L26, L27 ... | 1.5, 1.6, 2.1, 2.2, 2.3, 2.4, 2.5, 2.8, 2.9 ... |

**Weekly routine (about 3 hours):** read the chapter in *Lecture Notes* (30 min) - redo each worked example by hand and check with *Show solution* (40 min) - attempt the five
exercises before opening their solutions (30 min) - do the matching *Lab Practice* labs and *Hands-on Projects* (60 min) - note what the case dataset expects and reproduce it (20 min).

## 5. Lecture Notes

* Pick a chapter (or *Appendix*). Tabs: **Key ideas**, **Formulas**, **Worked examples**, **Case study**, **Exercises**, and **Practice in this app**
  (the labs, problem counts and dataset for that chapter). Chapters 8-10 also have a **device configuration** tab (labs L1-L5).
* Each example shows the *Problem* first; tick **Show solution** only after you have computed your own answer, including units.
* The search box looks through all notes (try `syndrome`, `VLSM`, `RTO`, `Shannon`).
* Downloading a chapter or the whole set as Markdown is an **administrator** function; other users see a lock notice.
* The notes are a condensed version of the textbook. Their numbers are recomputed by `tests/test_lecture_notes.py` and the textbook's own 42 checks
  (`tools/verify_exercise_models.py`).

## 6. Problem Bank and Graded Bank

* Filter by chapter, difficulty, level (UG core / PG extension) and CLO. Enter your answer; the checker accepts the stated units and tolerances.
* **New numerical variant** regenerates the same problem with different numbers - use it until you can solve any variant.
* Solutions are open by design for self-study. The **Graded Bank** holds the official 150 items; answer guidance and marking schemes appear only in the lecturer edition.

## 7. Lab Practice and Lab 0 / Real Tools

* **Lab Practice**: choose a lab (L01-L44). Read the objectives, edit the *starter code*, **Run my code** is an **administrator** function (it executes code on the server and could read the package) - other users study the starter code and the verified output in the *Reference solution* tab, compare with the *reference solution*, answer the exercises and check the rubric. Device-track labs link to configuration templates.
* **Lab 0 & Real Tools** prepares you for real tools: the environment check, six Wireshark capture exercises ("analyze-your-own-capture"), the Packet Tracer
  grader and the GNS3 evidence checker. *Evidence rule:* take your own screenshots in the real application; the rendered model captures in the package are not Packet Tracer or GNS3 screenshots.

## 8. Device Config Checker

Paste or load a configuration. The checker does **static inspection** (interfaces, masks, gateways, routes, adjacency prerequisites, ACL placement, IPv4/IPv6 parity) and reports faults
such as a missing return route or a mismatched OSPF area. It does not run IOS. Always validate in your simulator and record the software version.

## 9. Simulation Labs (NetLab)

Three tabs, each interactive.

1. **Data transmission** - *Line coding*: enter `10110` and choose NRZ-L and Manchester (compare with textbook example E2.5). *Modulation + noise*: ASK/FSK/PSK with an SNR slider and a BER-vs-SNR experiment.
   *Delay calculator*: transmission + propagation + processing + queuing.
2. **Error detection** - choose Even parity, Internet checksum, CRC (polynomial `1011`) or Hamming(7,4); inject random or exact bit errors. With data `1101` and generator `1011` you get codeword `1101001` (example E6.2).
   The Monte-Carlo table shows why CRC-32 beats parity.
3. **Protocol configuration** - subnet calculator (try `192.168.10.77/26` -> network .64, broadcast .127, 62 hosts), a **real localhost TCP/UDP client-server** exchange (UDP with simulated loss and retries),
   configuration generators, and a connectivity troubleshooter.

## 10. Hands-on Projects (50)

Open **Hands-on Projects**. Pick a *Category* and a *Project*; the *Seed* makes random models reproducible. Open **Network design parameters** to set clients, switches, routers, servers,
printers, APs, VLANs, topology, base network, security level and services - or tick *Use the parameters from the LAN Design Studio selection*. **Save / load this parameter set** stores configurations under your account (the JSON download is administrator-only).

| Category | Projects |
|---|---|
| 1 Data Transmission | Stop-and-Wait ARQ, Go-Back-N, Selective Repeat, TCP vs UDP, fragmentation, jitter, throttling, loss, flow-control window, slow start |
| 2 Protocol Configuration | DHCP, DNS, static routing, OSPF, RIP, VLAN, inter-VLAN, NAT/PAT, live HTTP server, FTP |
| 3 Error Detection | parity, checksum, CRC-32, Hamming, single-bit, bursts, method comparison, error pipeline, UDP checksum, Ethernet FCS |
| 4 Network Setup | star LAN, client-server, VLSM, IP plan, WLAN, multi-floor, campus, two LANs, DMZ, STP |
| 5 Security & Documentation | policy, ACL, firewall, VLAN segmentation, site-to-site VPN, report, zone diagram, risk, incident plan, compliance |

**Four guided examples**

* **1.5 Fragmentation:** packet 4,000 bytes, MTU 1,500 -> 3 fragments (1,480 / 1,480 / 1,020), offsets 0 / 185 / 370. Raise per-fragment loss and watch delivery probability fall as s^f.
* **2.3 Static routing:** 3 routers; ping succeeds. Tick *Remove the return route* - the request is delivered but the reply is dropped: a forward route alone is not enough.
* **3.4 Hamming(7,4):** data `1011` -> `0110011`; corrupt position 6 -> syndrome 6 -> corrected. Try two errors to see a wrong "correction".
* **4.3 VLSM:** default requirements 50 / 25 / 10 / 2 hosts in 192.168.50.0/24 -> /26, /27, /28 and a /30 WAN link, aligned and non-overlapping.

Each project names the platform lab that teaches the same concept (see the *Project map* tab).

## 11. LAN Design Studio (500 projects)

500 projects = 50 sector templates (home office, school, hospital, bank, data centre, factory, airport ...) x 10 variants
(Starter, Standard, Expanded, Large, High-Availability, Secure, Wi-Fi First, Remote & VPN, Server-Centric, Budget).

1. In the sidebar use **Sector**, **Deployment variant** and **Search** to find a project, then pick it.
2. Adjust any parameter (clients, switches, routers, servers, printers, APs, VLANs, topology, firewall, DMZ, security profile, base network, uplink, protocols/services).
3. Read the tabs: **Topology** (with device images and design warnings), **IP plan** (VLSM, gateways, DHCP pools), **Configs** (router, switches, Linux server), **BOM & capacity**
   (ports, demand, oversubscription), **Documentation** (protocols, security measures, threats, lab exercises, verification checklist), **Security**, **Export** (ZIP with report, CSV, JSON, PNG, configs - download is administrator-only).
4. **Device images:** upload your own photo or PNG for any device type in the sidebar (*Device images*); it replaces the built-in drawing in the diagram and in the exported PNG.
5. The *Quick planner* tab is the compact L29 model used in the labs.

## 12. Assessment, Datasets, Calculators, Crosswalk, Progress

* **Assessment:** enter marks to get the course mark with the official weights; build a printable worksheet; lecturers also see papers and marking schemes.
* **Datasets:** preview the 15 synthetic chapter datasets (downloads: administrators) (seed 451). Identifiers and binary/permission strings are strings - import them as text.
* **Chapter Crosswalk:** where each chapter's labs, problems and projects live, and the lab numbering of earlier sources. It also embeds the NetLab protocol/security reference.
* **Progress & Export:** per-chapter attempts and accuracy for your username (bar chart), *Download my attempts (CSV)* (administrators), and downloads of the 500 problems with solutions (CSV / JSON / Markdown) and the lab manual with verified outputs.

## 13. Capstone walkthrough (Chapter 15)

Brief: 30 student PCs, 10 staff PCs, two servers and a management group; segmented, IPv4 + IPv6, a local service, protected administration and a recovery plan.

1. **Design:** in the Design Studio choose *Secure (Hardened)* variant of a small-office or school template, set clients = 40, servers = 2, VLANs = 3, base `192.168.100.0/24`-sized block.
   Check the IP plan (documentation IPv6 example prefix 2001:db8:451::/48).
2. **Policy:** Hands-on 5.2 / 5.3 (ACL and firewall) - permit student HTTPS to the teaching server, deny student SSH; test both.
3. **Build:** reproduce the design in Packet Tracer or GNS3 using the generated configurations as *templates*; run the Device Config Checker first.
4. **Verify:** use the acceptance matrix (reachability IPv4/IPv6, denied student management access, name resolution, keyed duplicate transaction, restore of a synthetic file) and record source, destination, expected, actual, evidence.
5. **Operate:** Hands-on 5.8 (risk register), 5.9 (incident response) and 3.8 (error pipeline) support the report. Present one design trade-off in five minutes.

## 14. Lecturer guide

* **Editions.** The default build is the *lecturer* edition (answer keys, papers, marking schemes). `python tools/build_student_edition.py ../cpe451_student` writes a student copy with lecturer material removed
  (and without accounts, tests, tools and the legacy app). Generated-problem solutions and lab reference solutions stay open by design.
* **Roles and downloads:** only administrators may download, export, run code or manage users. A *Lecturer / Instructor* account sees lecturer content (answer keys, papers) **read-only** in the lecturer edition.
* **Who sees lecturer features:** the lecturer edition **and** an administrator, or a user whose role the administrator set to *Lecturer / Instructor* (or, if `CPE451_PASSCODE` is set, the correct passcode).
  A passcode is a convenience, not a security boundary.
* **Accounts:** create the class by asking students to pre-register; set roles in *Admin: user accounts*; use `NETLAB_REQUIRE_APPROVAL=1` for a closed class.
* **Marking:** the suggested practical rubric (100 marks, scaled to the 20 % practical weight) is in the Lecture Notes appendix; the course weights are 10 % / 20 % / 70 %.
* **Verification:** `python run_all_tests.py` runs the problem-bank, lab, config-linter, package-reconciliation, real-tool, edition, NetLab, hands-on, lecture-notes and unified-app suites.
* **Extending:** add a chapter note by editing `lecture_notes/chNN.md` (keep the front matter, 7 examples `E<n>.<i>` and 5 exercises `<n>.<i>`; the test enforces this);
  add a design template by appending a tuple to `_RAW` in `netlab/projects.py` and a sector in `SECTOR_OF`; add a hands-on project in `netlab/handson.py` (function `p_<c>_<n>` plus an entry in `CATEGORIES` and `PROJECT_LAB`).
* **Student code:** *Run my code* is administrator-only because it executes code on the server; for class use, run student coding work on lab computers.

## 15. Evidence rules and limits

* All datasets and scenarios are **synthetic**; never cite them as measurements of a real network.
* Device configurations are **templates** that were statically checked; they were not executed on Packet Tracer, GNS3, IOS or Wireshark in the build environment. Validate and record the version you use.
* Routing labs model the algorithms (Dijkstra, distance vector); they do not run RIP/OSPF packets or timers. RIP/OSPF/STP projects are teaching models.
* The textbook's AI-generated activity pictures, 27 diagrams and 75 implementation images are **not** included in this package; the notes cite the exercises, not the pictures.
* The user interface was tested headlessly against a stub of Streamlit; run it once in a browser before class.
* Historical technologies (Token Bus/Ring, FDDI, NetWare, OS/2, Windows NT) are taught as history; do not deploy them.

## 16. Troubleshooting

| Symptom | Fix |
|---|---|
| `unable to open database file` | The app folder is read-only: the new version falls back automatically; or set `NETLAB_DB` to a writable path |
| `ModuleNotFoundError` | Activate the virtual environment and run `pip install -r requirements.txt` |
| Page shows old data after code change | Press `R` in the browser or restart `streamlit run app.py` |
| Cannot log in as admin | Use the password you set; after five failures wait 15 minutes; delete `netlab_users.db` only if you accept losing all accounts |
| Port 8501 busy | `streamlit run app.py --server.port 8502` |
| Topology image looks crowded | Fewer than 30 devices show individually; larger designs aggregate per switch |
| *Run my code* is slow | Administrators only; code is limited to 20 s - reduce the problem size |
| "downloads are restricted to administrators" | By design: ask the administrator for the file |
| The page blurs when I click another window | Deterrent against screen capture; the administrator may set `CPE451_BLUR_ON_BLUR=0` |
| I cannot select or copy text | By design for non-administrators; text typed in your own answer boxes can be edited and pasted into |
| Logged out after a pause | Idle timeout (default 30 minutes) - sign in again |

## 17. Security and data protection (restricted sections)

* **Who can do what:** administrators have everything. Everyone else can read, practise and save their own progress and parameter sets, but cannot download or export, run code on the server, copy or print, or open admin pages.
* **Open sections:** in the LAN Design Studio, Lab 0 & Real Tools and Hands-on Projects every signed-in user has full access - downloads and exports work, the watermark and blur are off, copying is allowed.
* **Visible signs for non-administrators (restricted sections only):** the sidebar shows *Read-only access*, a faint watermark with your username and date covers the screen, the page blurs when the window loses focus, and download buttons are replaced by a lock notice.
  These browser measures are **deterrents and make leaks traceable**; a web application cannot technically prevent a screenshot or a photograph of a screen. Server-side limits (no downloads, no code execution, encrypted storage) are the enforced protections.
* **Administrators:** open **Security & Audit** to see the protections in force, verify the tamper-evident audit log, verify package integrity and read the sealing instructions.
  Seal the package with `python tools/seal_package.py seal ../cpe451_sealed [--bind-machine]` and start it with `python launcher.py`; keep the 12+ character passphrase safe - there is no recovery.
* Full details, the permission matrix, the deployment checklist and the settings are in `docs/SECURITY.md`.

## 18. Lab 0: connecting to Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker and Packet Tracer

Open **Lab 0 & Real Tools -> Live connections**. These tools run on the computer that hosts the app, so the page is most useful when you run the app on **your own PC** (`CPE451_TOOL_MODE=local`, the default). On a shared server the administrator sets `server` mode and only administrators can use the actions.

1. **Readiness (CPU / RAM / disk).** Press *Re-scan*. You see CPU model and logical processors, **CPU virtualization** (Windows: firmware flag or a running hypervisor such as Hyper-V/WSL2; macOS: `kern.hv_support`; Linux: vmx/svm flags and `/dev/kvm`), **RAM** total and available, **free disk** per volume, and a verdict against the recommended 8 GB RAM / 20 GB disk. *Download readiness report* saves a JSON you can attach to a lab report.
   If virtualization shows *disabled*, enable Intel VT-x / AMD-V (SVM) in the BIOS/UEFI.
2. **Inventory.** One row for each of: Wireshark, GNS3, Dynamips (IOS emulator), VPCS, ubridge, Docker, Packet Tracer, CPU virtualization, RAM, Free disk - with state, version, path and a fix. GNS3 on Windows normally bundles Dynamips, VPCS and ubridge in `C:\Program Files\GNS3`. The Docker row also tells you if the *daemon* is not running; Packet Tracer's version cannot be read from outside the program.
3. **Wireshark.** *List capture interfaces*, pick one, choose seconds (1-30), maximum packets and an optional capture filter (for example `tcp port 80`), press **Capture**. The file is saved in your private sandbox; press **Summarise** to see a packet table (needs `tshark`) and **Download this capture** to open it in Wireshark. On Windows you need Npcap and sufficient privileges.
4. **GNS3.** Start GNS3, then *Connect* to `http://127.0.0.1:3080` (API v2; v3 with user/password). You can list projects, **create** one, **open / close / start / stop** it, see its nodes, and open a **node console**: pick a node (for example a VPCS PC), type `show ip` or `ip 10.0.0.2/24 10.0.0.1` and press *Send*. **Build lab L44** creates the WAN-failover topology on your server. Only the local machine can be reached unless the administrator allow-lists hosts.
5. **Dynamips / VPCS / ubridge.** *Self-test* starts the tool's own hypervisor on a free loopback port, sends `hypervisor version` and stops it - proof that the executable runs. *Query a running hypervisor* talks to one started by GNS3 (default Dynamips port 7200). The **VPCS quick session** pipes a few commands (`ip`, `show`, `ping`, `trace`, `arp`, `dhcp`, ...) into a private VPCS process - a simulator, so no real network traffic.
6. **Docker.** *Daemon info*, *Containers*, *Images*, and **Run hello-world** (the official end-to-end test; the first run pulls the tiny image and needs Internet once).
7. **Packet Tracer.** Shows whether it is installed and running. You can upload a `.pkt` / `.pka` / `.pkz` file to your sandbox and **launch** Packet Tracer with it. Packet Tracer has no public API, so the app cannot control its window: export your work and use the *Packet Tracer grader* tab to check it.

*Every action is logged* (who, what, when) and is limited: no shell, fixed commands, validated inputs, time and size limits, loopback-only connections. See `docs/SECURITY.md`.

**Troubleshooting the tools**

| Symptom | Fix |
|---|---|
| Wireshark: no interfaces | Windows: install Npcap (it is offered by the Wireshark installer) and capture as a user allowed to do so; Linux: `sudo dpkg-reconfigure wireshark-common` and add yourself to the `wireshark` group |
| GNS3: "cannot reach" | Start the GNS3 GUI (it starts the server) or run `gns3server`; check the port (default 3080) |
| Docker: daemon not running | Start Docker Desktop (Windows/macOS) or `sudo systemctl start docker` (Linux) |
| Virtualization "disabled" | Enable VT-x / AMD-V in BIOS/UEFI; on Windows with Hyper-V/WSL2 running it is reported as available |
| "tool actions are restricted to administrators" | The app is in `server` mode; run your own copy locally or ask the administrator |
| Dynamips self-test "exited immediately" | Missing libraries or privileges - run the executable once from a terminal to read its message |
