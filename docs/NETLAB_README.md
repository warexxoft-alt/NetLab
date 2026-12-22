> **Note.** This is the README of the standalone NetLab package (v2) that was merged into the unified platform. Its code now lives in `netlab/` and the app entry is `app.py` (see the top-level README and `docs/MERGE_REPORT.md`).

# NetLab - Practical Networking Labs + 500 LAN / Client-Server Design Projects

## Run
```
pip install -r requirements.txt
streamlit run netlab_app.py
```
Smoke test (no Streamlit needed): `python tests/smoke_test.py`

## Layout
| File | Purpose |
|---|---|
| `netlab_app.py` | Entry point: page config, login gate, navigation |
| `netlab/auth.py` | Pre-registration, login, lockout, default admin, forced password change, admin-only roles |
| `netlab/pages.py` | Streamlit pages: Design Studio, Labs 1-3, reference tables |
| `netlab/projects.py` | 50 sector templates x 10 variants = 500 projects (with sector / variant filters) |
| `netlab/design.py` | VLSM IP plan, topology graph, capacity checks, device configs, documentation |
| `netlab/icons.py` | Device images for the topology (built-in drawings, optional uploads) |
| `netlab/simulations.py` | Line coding, modulation + noise, parity/checksum/CRC/Hamming, TCP/UDP socket demos |
| `netlab/knowledge.py` | Protocol, service, security-profile and exercise tables |
| `tests/smoke_test.py` | Runs all 500 projects and the lab engines headlessly |

## Accounts
* Database: `netlab_users.db` in this folder (override with `NETLAB_DB`).
* First run creates administrator `admin` / `Admin@12345` (override password with `NETLAB_ADMIN_PASSWORD`); it must be changed at first login.
* Sign-up roles: Student or Other. Only the administrator can change roles. `NETLAB_REQUIRE_APPROVAL=1` holds new sign-ups until approved.

## The 500 projects
50 sector templates (home office, school, hospital, bank, data centre, factory, ...) x 10 variants:
Starter, Standard, Expanded, Large, High-Availability, Secure (Hardened), Wi-Fi First, Remote & VPN, Server-Centric, Budget.
Every parameter stays editable in the Design Studio after a project is loaded.
