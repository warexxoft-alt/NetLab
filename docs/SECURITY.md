# Security and data protection

**Principle.** Only **administrators** have full access *everywhere*. Three sections are **fully open to every signed-in user**: **LAN Design Studio (500)**, **Lab 0 & Real Tools** and **Hands-on Projects (50)**. In every other section, non-administrators get read-only use.

**(Original principle for the restricted sections.)** Only administrators have full access. Every other account (Student, Lecturer / Instructor, Researcher, Network Engineer, IT Administrator, Other) gets
**read-only use** of the teaching content: no downloads or exports, no code execution on the server, no copying or printing from the browser (deterrents), no admin pages.

## 1. What is enforced, what is only deterred
Be clear about the difference - a web application cannot control a user's computer.

| Goal | How | Strength |
|---|---|---|
| **Downloading / exporting** (notes, tutorial, ZIPs, CSV/JSON, reports, configs, source) | Every `st.download_button` on every page (main area, sidebar, columns, tabs) is replaced for non-administrators by a locked notice. Denials are audited. | **Enforced on the server** - the data never leaves the server |
| **Moving / cloning / imaging the package** | Sealed package: the whole app in one encrypted file (AES-128-CBC + HMAC-SHA256, scrypt key). Optional **machine binding**: the key also depends on the computer's stable OS/hardware identifier (Linux machine-id, Windows MachineGuid, macOS platform UUID), so copying the files to another computer does not work even with the passphrase. A byte-for-byte clone of the *whole* disk or virtual machine keeps that identifier and can still run - the passphrase and disk encryption remain the main protection. Tampering with the file is detected. | **Enforced cryptographically** while the package is at rest |
| **Copying the package through the app itself** | "Run my code" (which could read the package folders and the accounts database) is **administrators only**; non-administrators see the verified reference output instead. | **Enforced on the server** |
| **Admin access** | Admin pages check the role in the database on every run (not a value the browser can set); disabled/deleted accounts are logged out at their next click. | **Enforced on the server** |
| **Tamper evidence** | Hash-chained audit log (login, failures, lockouts, role changes, admin actions, allowed/denied downloads and code runs, idle logout); package integrity manifest (SHA-256 per file) with `warn` / `enforce` modes. | Detects, does not prevent |
| **Sessions** | Idle timeout (default 30 min), account lockout after 5 failures, PBKDF2-SHA256 salted password hashes, forced change of the default password. | Enforced |
| **Copying text / right-click / printing / view-source / dev-tool shortcuts / saving** | Browser script and CSS: no selection, context menu blocked, Ctrl/Cmd+C X S P U A, Ctrl+Shift+I/J/C and F12 blocked, print output blank, toolbars and code-copy buttons hidden. | **Deterrent only** - a user with developer tools, a modified browser or a script can bypass it |
| **Screenshots, screen recording, phone photos** | Page **blurs when the window loses focus** (snipping tools, recorders), PrintScreen clears the clipboard, and a **watermark with the username and date** is drawn over every page. | **Deterrent and traceability only** - **no web application can prevent a screenshot or a photograph of a screen** |
| Reading and retyping what is on screen | Cannot be prevented. | - |

Administrators are exempt from all browser deterrents and can use every feature.

## 1b. Open sections and the tool bridge
* **Open sections** (LAN Design Studio, Lab 0 & Real Tools, Hands-on Projects): every signed-in user may download and export, use the tool connectors (Lab 0) and works without the browser deterrents (no blur, no watermark, copy allowed). The role check still applies to everything else; "Run my code" and the admin pages stay administrator-only.
* **Tool bridge** (Lab 0): connects to Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker and Packet Tracer and reads CPU virtualization, RAM and disk. These run **on the machine hosting the app**, so:
  * `CPE451_TOOL_MODE=local` (default): the app runs on the user's own PC - every signed-in user may use the actions in Lab 0.
  * `CPE451_TOOL_MODE=server`: the app is a shared hosted server - **actions are administrator-only** (a student must not capture the server's network traffic or start programs on it); read-only detection stays open; non-administrators may capture loopback only.
* **Safety rules built into every connector:** no shell (fixed argument lists only); allow-listed commands (hypervisor `version / module_list / cpuinfo / uuid`, VPCS verbs, four fixed Docker queries + hello-world); strict validation (interface, seconds <= 30, packets <= 1000, capture-filter characters, project ids, names); timeouts and output caps; files only in a per-user 0700 sandbox (`toolwork/<user>/`); GNS3, consoles and hypervisors on **loopback only** unless the administrator lists hosts in `CPE451_TOOL_HOSTS`; GNS3 console ports are taken from the server's own node list, never from user input; every action is written to the audit log.
* **Honest scope:** Packet Tracer has no public API - the app can find, start it and open a file from the sandbox, not control it.

## 2. Permission matrix
| Capability | Administrator | Everyone else |
|---|---|---|
| Read lecture notes, problems, labs, simulations, designs | yes | yes (read-only) |
| Save own progress and parameter sets, change own password | yes | yes |
| Download / export (notes, tutorial, CSV, JSON, ZIP, reports) | yes | **only inside the three open sections** |
| Tool connections: Wireshark, GNS3, Dynamips, VPCS, ubridge, Docker, Packet Tracer launch | yes | **Lab 0 only, local mode only** (administrators-only in server mode) |
| Read-only detection of installed tools, CPU virtualization, RAM, free disk | yes | yes (Lab 0) |
| Run code on the server ("Run my code") | yes | **no** |
| User accounts: approve, disable, delete, roles, password reset | yes | **no** |
| Security & Audit page, integrity check | yes | **no** |
| Lecturer content (answer keys, papers) | yes | only in the lecturer edition for a *Lecturer / Instructor* account (view only) |

## 3. Sealing the package (protects the files at rest)
```
python tools/seal_package.py manifest                        # integrity hashes (also done by `seal`)
python tools/seal_package.py seal ../cpe451_sealed           # add --bind-machine to bind to this computer
cd ../cpe451_sealed
pip install -r requirements.txt
python launcher.py                                           # asks for the passphrase (or CPE451_VAULT_PASSPHRASE)
```
* Choose a passphrase of **12+ characters** and keep it in a password manager. **There is no recovery**: without it the sealed file cannot be opened.
* The launcher decrypts into a private runtime folder (RAM-backed `/dev/shm` where available, otherwise a 0700 temp folder), starts Streamlit and deletes the folder on exit. It removes the passphrase from the environment of the app.
* Accounts and progress are stored in `./data/` next to the launcher (outside the sealed file). Protect that folder with operating-system permissions and **full-disk encryption** (BitLocker / LUKS / FileVault); SQLite itself is not encrypted.
* Machine binding needs a stable identifier; where none exists (some minimal containers) `seal --bind-machine` refuses instead of producing an unopenable package.
* Re-seal after every legitimate change. `--bind-machine` packages must be re-sealed on the new computer by an administrator who has the passphrase and the plain package.
* `python tools/seal_package.py unseal FILE DEST` recovers the plain package (administrator only).

## 4. Deployment checklist (the app cannot protect what the server does not)
1. Serve over **HTTPS** (reverse proxy such as nginx/Caddy with a valid certificate); do not expose plain HTTP on the Internet.
2. Run the app as a **dedicated low-privilege OS account**; give non-administrators no shell, remote desktop or file-share access to the server or the package folder.
3. Enable **full-disk encryption** and restrict `./data/` and the package folder to that account (and administrators).
4. Change the default administrator password at first login; keep `NETLAB_REQUIRE_APPROVAL=1` for closed classes.
5. Keep `CPE451_INTEGRITY=enforce` for sealed/production use; review **Security & Audit** regularly (verify the audit chain).
6. Back up `./data/` and the passphrase separately from the sealed file.
7. Treat anyone with administrator rights or operating-system access to the running server as fully trusted: they can read memory and the runtime folder.

## 5. Settings
| Variable | Default | Meaning |
|---|---|---|
| `CPE451_IDLE_MINUTES` | 30 | idle-session timeout (0 = off) |
| `CPE451_INTEGRITY` | warn | `off` / `warn` (administrators see a banner) / `enforce` (non-administrators are blocked when files differ from MANIFEST.json); the launcher sets `enforce` |
| `CPE451_BLUR_ON_BLUR` | 1 | blur the page while the browser window is not focused (set 0 if students must switch windows to Packet Tracer / Wireshark and the blur is too disruptive - this weakens the screenshot deterrent) |
| `CPE451_ALLOW_INPUT_COPY` | 0 | 1 lets users copy/cut text they typed inside text boxes (their own code and answers) |
| `CPE451_VAULT_PASSPHRASE` | - | passphrase for the launcher (otherwise prompted) |
| `CPE451_DATA_DIR` | app folder | where accounts and progress are stored (the launcher uses `./data`) |

`.streamlit/config.toml` also turns on XSRF protection and CORS, switches off static file serving and usage statistics, and uses the minimal "viewer" toolbar.

| `CPE451_TOOL_MODE` | local | `local` (the app runs on the user's own computer) or `server` (shared hosted server: tool actions administrator-only) |
| `CPE451_TOOL_HOSTS` | - | comma-separated extra hosts GNS3 / consoles / hypervisors may connect to (default: loopback only) |
| `CPE451_TOOL_DIR` | `./toolwork` | where per-user captures and uploaded Packet Tracer files are kept |

## 6. Verification and its limits
`tests/test_security.py` (and the unified-app test) prove, headlessly: administrator-only policy for student, lecturer, disabled and anonymous users; every call style of `download_button` is blocked for non-administrators and
allowed for administrators (across all 16 pages a student or lecturer reaches a real download widget only inside the three open sections, 0 elsewhere; the administrator reaches them everywhere); "Run my code" never reaches the runner for a non-administrator; the audit chain detects an edited and a deleted row;
the injected JavaScript parses under Node and cannot be closed by a hostile username; idle timeout; manifest detects modified, added and missing files; the sealed file contains no plaintext, refuses a wrong or empty passphrase, a modified file and a non-package,
refuses a clone on a different machine when machine-bound, and the launcher decrypts the **real** package, which then passes its own suites.
**Not tested here:** behaviour inside a real browser and real Streamlit (the browser script, the iframe access to the parent page, and the patched `DeltaGenerator` were exercised against a stand-in), and the Streamlit start-up step of the launcher. Test them once on the target machine with a student account.

`tests/test_toolbridge.py` adds: fake executables for Wireshark/GNS3/Dynamips/VPCS/ubridge/Docker/Packet Tracer, a fake GNS3 REST server and a fake telnet console (negotiation answered and stripped); captured Windows / macOS / Linux sample output for the CPU, virtualization, RAM parsers; validation refusals (shell characters, out-of-range values, remote hosts, path traversal, other users' files); server-mode rules; and the open-section policy. **Not tested here:** the connectors against the real tools (nothing real is installed in the build environment), the Windows-only code paths themselves (PowerShell, registry, `GlobalMemoryStatusEx`), and real Streamlit/browser behaviour.
