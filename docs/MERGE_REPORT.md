# Merge and reconciliation report - CPE 451 + NetLab unified platform (v3)

## 1. Inputs analysed
| Input | What it contained | How it was used |
|---|---|---|
| `cpe451_lab_platform.rar` (155 files) | The CPE 451 Integrated Lab Sections Platform: `app.py` (620-line monolith), 25 engine modules, 45 labs, 500 generated problems, 150 graded items, real-tool kit, config linter, 17 templates, 15 datasets, 7 test suites, tools, the package scripts, and the user's original *Network Lab Simulator - 50 Projects* (1,201 lines) | Kept as the base (flat engine modules and data unchanged so its 7 suites and tools keep working); `app.py` split into page modules; original simulator moved to `legacy/` |
| `netlab.rar` (33 files) | The NetLab v2 package (auth, 500-project design studio, device-image icons, 3 simulation labs). It was archived **twice** (a flat copy and a nested `netlab/netlab/` copy; the 7 shared modules are byte-identical), with bytecode caches and an **accounts database** | Used as the `netlab/` package. The duplicate copy, caches and the accounts database were **not** carried over (the database holds account data; it was not opened) |
| CPE 451 teaching textbook (text supplied in the request) | 15 chapters, 105 worked examples, 75 exercises (+ Appendix A solutions), Appendix B programs, Appendix C configurations, Appendix D formulas/glossary/rubric, Appendix E 42 verification checks, case datasets | Source of the lecture notes and of the numeric verification (section 5) |

## 2. Decisions on overlaps
| Topic | Platform / original | NetLab | Decision |
|---|---|---|---|
| Identity | optional free-text *Student ID* | username + password accounts | **One account system.** The username is the student identity for attempts; the Student ID box was removed |
| Lecturer access | environment passcode | roles, administrator | Lecturer features need the lecturer *edition* **and** administrator / *Lecturer / Instructor* role (passcode kept as an optional legacy path). The student edition never unlocks them |
| 50-project simulator | catalogue map in app + original simulator (separate app, own login, own SQLite, e-mail and WhatsApp sending) | 50 sector templates -> 500 designs | **Both kept, different jobs.** The 50 hands-on *protocol* projects are rebuilt as working simulations (`netlab/handson.py`); the 500 *design* projects live in the Design Studio. Each hands-on project is mapped to its platform lab and chapter using the platform's own map (50/50 identical) |
| e-mail / WhatsApp / PDF / pyvis of the original | `smtplib` with a typed SMTP password, `pywhatkit` (drives a desktop browser), `fpdf`, `pyvis` | downloads (Markdown, CSV, ZIP) | **Not carried over:** SMTP credential entry and desktop-browser automation do not belong in a hosted classroom app, and they add three heavy dependencies. Reports are downloadable instead. The original stays in `legacy/` |
| Topology drawing | none (platform) / pyvis (original) | matplotlib with device images | NetLab renderer, with optional user-uploaded device pictures |
| Chapter numbering | canonical textbook numbering (re-keyed legacy chapters) | n/a | unchanged; lecture notes use the same numbers, titles, CLOs and weeks (enforced by a test) |
| Design planner | L29 quick planner | full designer | both: *LAN Design Studio* has a tab for each |
| Project numbering | 3-digit ids (`project_042.zip`) | | unchanged |

## 3. What was built or changed
* **`app.py`** - new unified entry: login gate, 16 sections (+ *Admin* for administrators), per-session lecturer logic.
* **`ui/`** - the old monolith refactored into one function per page (`platform_pages.py`), shared helpers (`common.py`), plus new pages: Lecture Notes, Tutorial, LAN Design Studio, Simulation Labs, Hands-on Projects.
* **`netlab/handson.py`** - 50 projects, all implemented (see section 4, finding 1).
* **`lecture_notes/`** - 15 chapters + appendix (~11,000 words) with a Streamlit-free loader and search.
* **`docs/TUTORIAL.md`** - 16-section tutorial; the weekly table is generated from the course plan, lab list and project map.
* **Accounts** - default administrator with forced password change; databases created in the app folder with automatic fallback; role changes verified against the database.
* **Tests** - 3 new suites (lecture notes, NetLab + hands-on + accounts, unified app) and a headless Streamlit stand-in (`tests/fake_st.py`). Student-edition builder now also drops accounts, the legacy app and the runner.

## 4. Findings
1. **Original simulator completeness.** Of the 50 listed projects only **15** had a dedicated branch (1.1-1.4, 2.1, 2.2, 2.6, 3.1-3.4, 4.1, 4.3, 5.1, 5.2); the other 35 fell through to a generic message such as "Protocol configuration lab - details appear here". Several of the 15 displayed fixed text or numbers (1.4 showed hard-coded 85.0 / 95.0 Mb/s; 2.1, 2.2, 2.6 and 4.3 were static). All 50 now compute their output.
2. **Original ARQ model.** The earlier stop-and-wait simulation had no ACK loss or duplicate detection; the new model uses an alternating sequence bit, counts discarded duplicates and compares with the analytic expectation 1/((1-p_d)(1-p_a)).
3. **Account store in the archive.** The uploaded NetLab archive contained a live accounts database. Distributions must not ship one: the release zip and the student-edition builder now exclude `*.db`.
4. **Entry-point drift.** The uploaded `netlab_app.py` had a duplicated import block and its own `sys.path` patch; the unified `app.py` has a single clean import section and the same path fix.
5. **Account deleted or disabled while logged in:** the gate already cleared the session and re-ran; an explicit `st.stop()` was added so the behaviour is also correct outside a real Streamlit run (hardening, not a user-visible defect).
6. **Counts in the old app header** said 40 labs while the navigation said 45; the platform has 45.
7. **The platform README listed the textbook body and Appendix A as "not audited".** Their *numbers* are now audited (section 5). Wording, figures and the 75 implementation images remain unaudited.
8. **Textbook <-> platform consistency (no discrepancy found):** chapter titles, CLO lists and week plan agree for all 15 chapters; the textbook's Appendix B algorithms behave identically to `package/scripts/algorithms.py` (the textbook's 42 checks pass against it).

## 5. Verification (all run here, all passing)
| Suite | Groups | What it proves |
|---|---|---|
| test_problem_bank, test_new_templates | 30 | 500 generated problems, solutions recomputed |
| test_labs | 7 | 45 labs run and match recorded outputs |
| test_config_lint, test_realtools | 46 | linter, forwarding/adjacency models, Wireshark casebook, graders |
| test_package_reconciliation | 29 | package dataset / result agreement |
| test_editions | 2 | student edition removes lecturer material |
| **test_lecture_notes** (new) | 1 | 15 chapters x (7 examples + 5 exercises + case study), title/CLO/week agreement, 79 groups of stated numbers recomputed independently (incl. Student-t critical value check) |
| **test_netlab** (new) | 1 | 500 projects unique, non-overlapping subnets, no port shortage; 50 simulations run (both button states); engines equal textbook values (fragments 1480/1480/1020, Dijkstra 4 then 6, checksum FB96, FCS residue 2144DF1C, both VLSM examples); RIP count-to-infinity; STP; live HTTP server; accounts, lockout, roles |
| **test_unified_app** (new) | 1 | every section renders for a student, a lecturer and an administrator |
| `tools/verify_exercise_models.py` | 42 checks | textbook Appendix E |
A student edition built from this package renders all 16 sections, contains no database, legacy code or marking schemes, and a *Lecturer / Instructor* account does not unlock lecturer features in it.

## 6. Limits - what was NOT verified or included
* **Streamlit itself** could not be installed in the build environment: pages were exercised against a headless stand-in that returns widget defaults. Layout, widget interaction and the file-upload / download buttons have not been seen in a browser. Run the app once before class.
* **Device configurations** are statically checked templates; nothing was executed in Packet Tracer, GNS3, IOS or FRR. RIP, OSPF and STP projects are **teaching models** of the algorithms, not protocol implementations.
* **Textbook figures** (27 diagrams), the **8 AI-generated activity pictures** and the **75 implementation images** are not part of the supplied text and are not included. The notes keep the exercises and solutions, not the pictures.
* **Lecture notes are condensed**, not a reproduction of the textbook: each chapter keeps the key ideas, formulas, all seven worked examples, the case study and the five exercises with solutions. Derivations, laboratory procedures and the Appendix B-C listings stay in the textbook (the programs are in `package/scripts/` and the configurations in `package/configs/`).
* **Hands-on 2.9** starts a short-lived HTTP server on `127.0.0.1`; **Lab Practice "Run my code"** runs student code on the host. Use both locally.
* Compliance (5.10) and risk (5.8) checklists are simplified teaching aids, not legal advice or certification.
* Passwords are PBKDF2-SHA256 hashed with per-user salts and accounts lock after 5 failures, but the app has no e-mail password reset (the administrator resets passwords) and sessions do not survive a browser refresh.

## 7. Data-protection layer (added after the merge)
Requested: restrict everyone except administrators from copying, printing, downloading, screenshots, moving, cloning and imaging the package. Delivered and tested:
* **Enforced on the server:** administrator-only downloads (all pages, via one guard), administrator-only code execution (the "Run my code" box could read the whole package and the accounts database - the largest leak found), role checks against the database on every run, admin pages re-checking the role, account lockout, idle timeout.
* **Enforced cryptographically at rest:** sealed package (`tools/seal_package.py`, `launcher.py`) - AES + HMAC, scrypt key, optional machine binding, tamper detection; accounts and progress kept outside the sealed content.
* **Detected:** hash-chained audit log, SHA-256 integrity manifest (`warn` / `enforce`).
* **Deterred only:** copy/print/right-click/shortcuts/screen capture in the browser, blur on focus loss, watermark. These are bypassable by a determined user, and **screenshots or phone photographs cannot be prevented by any web application** - this is stated in the app and in `docs/SECURITY.md`.
* Untested here: real Streamlit/browser behaviour of the guards and scripts, and the launcher's Streamlit start-up step. Test with a student account on the target machine.
* **Defect found and fixed during the release check:** the first machine-binding fingerprint used `uuid.getnode()`, which returns a *random* value per process on computers with no detectable network adapter, so a machine-bound package sealed in one run could not be opened in the next. The fingerprint now uses a stable OS identifier (Linux machine-id, Windows MachineGuid, macOS platform UUID, or a real MAC), sealing refuses where none exists, and a cross-process regression test was added.

## 8. Tool bridge and open sections (added after the security layer)
Requested: connect and communicate with Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker, Packet Tracer, CPU virtualization, RAM and free disk; and give every user full access to LAN Design Studio, Lab 0 & Real Tools and Hands-on Projects.
* **Reconciled with what existed:** `env_check.py` already detected Wireshark, GNS3, VPCS, Docker, Packet Tracer and (Linux only) virtualization/RAM/disk, and `gns3_build.py` already had a GNS3 REST client that builds the L44 lab. These were **reused, not duplicated**: the new connectors sit on `Gns3Client`, and `env_check` now calls the new cross-platform readers so Windows and macOS no longer report "cannot be read from Python".
* **New:** Dynamips and ubridge detection and hypervisor-protocol self-test; GNS3 node console I/O (telnet, option negotiation answered and stripped); Wireshark bounded capture and summary; VPCS quick session; allow-listed Docker queries and hello-world; Packet Tracer locate / status / launch; Windows PowerShell and registry readers, macOS sysctl / vm_stat readers.
* **Security consequence handled:** these actions execute programs on the app host, which would be dangerous on a shared server. Hence `CPE451_TOOL_MODE` (local = every user in Lab 0, server = administrators only), loopback-only connections, allow-listed commands, validated inputs, per-user sandbox, audit of every action. "Run my code" remains administrator-only.
* **Open sections:** a section-aware policy (`policy.set_section`); downloads and exports work for everyone in the three open sections, the browser deterrents (blur, watermark, copy blocking) are switched off there, and they stay on everywhere else for non-administrators. Tested per page: across all 16 pages a student reaches a real download widget only in the open sections.
* **Defects found while testing:** the `/proc/cpuinfo` flag parser read only the first CPU's flags (now the union over all CPUs).
* **Not verified:** nothing real (Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker, Packet Tracer) is installed in the build environment, so the connectors were proven against fake executables, a fake GNS3 REST server and a fake telnet console that implement the documented protocols; the Windows-only code paths (PowerShell, registry, `GlobalMemoryStatusEx`) were not run on Windows (their text parsers were tested on sample output); version flags (`vpcs -v`, `ubridge -v`, Dynamips banner) and the `-H` hypervisor option are taken from the tools' public documentation. Run **Lab 0 -> Live connections** once on the target PC and report anything that differs.
