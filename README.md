# CPE 451 + NetLab - Unified Teaching Platform (v3)

One Streamlit application that joins the **CPE 451 Integrated Lab Sections Platform** (problem bank, 45 labs, graded bank, real-tool kit, config checker),
**NetLab** (accounts, 500 LAN design projects, simulation labs), the **50 hands-on projects** (all now working) and **lecture notes + tutorial** built from the CPE 451 teaching textbook.

| Component | Count | Where |
|---|---|---|
| Lecture-note chapters (condensed from the textbook): key ideas, formulas, **105 worked examples**, case studies, **75 exercises with solutions**, glossary, formula sheet | 15 + appendix | `lecture_notes/` |
| Generated problems with worked solutions | 500 | `problem_bank.py`, `bank_*.py` |
| Official graded items (75 UG x 5, 75 PG x 10) | 150 | `assessment/` |
| Practical labs (starter code, reference solution, rubric; real Packet Tracer / Wireshark / GNS3 labs) | 45 | `labs*.py`, `realtools/` |
| Hands-on projects (5 categories x 10, each a working simulation) | 50 | `netlab/handson.py` |
| LAN / client-server design projects (50 sector templates x 10 variants) with device-image topology | 500 | `netlab/projects.py`, `netlab/design.py`, `netlab/icons.py` |
| Accounts: pre-registration, login, lockout, default admin, admin-only roles | - | `netlab/auth.py` |
| **Tool bridge** (Lab 0, open to all): live connections to Wireshark, GNS3 (REST + node consoles), Dynamips, VPCS, ubridge, Docker, Packet Tracer; CPU virtualization, RAM, free disk on Windows / macOS / Linux | 10 items | `toolbridge/`, `ui/toolbridge_page.py` |
| Tutorial (in-app and Markdown) | 18 sections | `docs/TUTORIAL.md` |
| **Data protection**: admin-only downloads and code execution, browser deterrents + watermark, hash-chained audit log, idle timeout, integrity manifest, sealed (encrypted, optionally machine-bound) package | - | `security/`, `vault_core.py`, `launcher.py`, `docs/SECURITY.md` |
| Verification suites | 12 suites, 119 test groups | `tests/`, `run_all_tests.py` |

## Run
```
pip install -r requirements.txt
streamlit run app.py
python run_all_tests.py         # every verification suite
```
First run: sign in as `admin` / `Admin@12345` (or `NETLAB_ADMIN_PASSWORD`) - you must change it at once. Students pre-register (role Student or Other); only the administrator changes roles.
**Access model: administrators have full access everywhere; LAN Design Studio, Lab 0 & Real Tools and Hands-on Projects are fully open to every signed-in user; in all other sections non-administrators are read-only (no downloads, exports, server-side code execution; copying/printing/screen capture deterred and watermarked).** See `docs/SECURITY.md`.
**Read `docs/TUTORIAL.md`** (also in the app: *Tutorial*) and `docs/MERGE_REPORT.md` (what was merged, decisions, findings, limits).

## Layout
```
launcher.py, vault_core.py   start / seal the encrypted package (sealed distribution)
toolbridge/             detect + talk to Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker, Packet Tracer; CPU/virtualization/RAM/disk
security/               role policy, download + code guards, audit chain, browser deterrents, session timeout, integrity
app.py                  unified entry: login gate -> 16 sections (+ Admin)
ui/                     page modules (refactored from the old monolithic app.py) + notes, tutorial, design, hands-on pages
netlab/                 auth, projects (500), design engine, icons, simulations, hands-on (50), knowledge base
lecture_notes/          ch01.md ... ch15.md, appendix.md + loader (Streamlit-free)
assessment.py, labs*.py, bank*.py, config_lint.py, ...   the CPE 451 platform engine (flat modules, unchanged API)
assessment/ datasets/ package/ realtools/ exports/        data of the CPE 451 platform
docs/                   TUTORIAL.md, MERGE_REPORT.md, NETLAB_README.md (v2 standalone README)
legacy/                 the original 50-project simulator, kept unmodified for reference (not part of the app)
tools/                  build_student_edition.py, build_exports.py, build_reconciliation.py, verify_exercise_models.py (textbook Appendix E)
tests/                  10 suites; fake_st.py = headless stand-in for Streamlit
```

## Environment variables
| Variable | Effect |
|---|---|
| `NETLAB_DB` | path of the accounts database (default `netlab_users.db` in this folder, with automatic fallback) |
| `NETLAB_ADMIN_PASSWORD` | initial password of the default administrator |
| `NETLAB_REQUIRE_APPROVAL=1` | new sign-ups stay *pending* until the administrator approves them |
| `CPE451_PASSCODE` | optional lecturer passcode (convenience, not a security boundary) |
| `CPE451_TOOL_MODE` | `local` (default; the app runs on the user's PC, tool actions open to all in Lab 0) or `server` (shared host; tool actions administrator-only) |
| `CPE451_TOOL_HOSTS`, `CPE451_TOOL_DIR` | extra hosts the tool bridge may reach (default loopback only); folder for per-user captures |
| `CPE451_IDLE_MINUTES`, `CPE451_INTEGRITY`, `CPE451_BLUR_ON_BLUR`, `CPE451_ALLOW_INPUT_COPY`, `CPE451_VAULT_PASSPHRASE`, `CPE451_DATA_DIR` | security settings - see `docs/SECURITY.md` |

## Editions
`python tools/build_student_edition.py ../cpe451_student` builds a student copy without marking schemes, papers, answer guidance, tests, tools, legacy code or any database.
Lecturer features need the lecturer edition **and** an administrator / *Lecturer / Instructor* account.

## Limits (see docs/MERGE_REPORT.md section 6)
UI exercised against a stub Streamlit, not in a real browser; device templates statically checked, not executed in Packet Tracer / GNS3 / IOS; routing and STP are algorithm models; all data synthetic;
textbook figures and pictures not included; *Run my code* executes code on the host - use locally.
