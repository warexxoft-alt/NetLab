## Lab 0 - Environment setup: Packet Tracer, Wireshark and GNS3

**Outcome:** a machine on which the Wireshark, Packet Tracer and GNS3 labs (L41-L44) can run, with evidence that each tool works.
**Time:** 60-120 minutes (downloads dominate). **Check first:** `python env_check.py` (or the *Lab 0* page of this platform).

> Versions and download rules below were checked on 2026-11-13 from vendor pages and third-party summaries (`realtools/tools_matrix.json`).
> **Verify each item on the vendor site before you start.** Use only the vendor's own download pages.

### 0. Prerequisites
| Need | Why | Check |
|---|---|---|
| 64-bit Windows 10/11, macOS or Ubuntu LTS | all three tools | `env_check.py` prints your platform |
| 8 GB RAM recommended (4 GB workable for Packet Tracer + Wireshark only) | GNS3 + Docker nodes are the heavy part | RAM line |
| 20 GB free disk | GNS3 images, Docker layers, captures | Free disk line |
| CPU virtualization (VT-x / AMD-V) for the GNS3 VM or QEMU | only if you use the GNS3 VM | CPU virtualization line |
| Free accounts: Cisco Networking Academy (Packet Tracer), GNS3 (download page) | download gates | - |
| Administrator rights for the installers | Npcap / ubridge need them | - |

### 1. Wireshark (stable branch 4.6.x in Nov 2026)
* **Windows:** download the installer from wireshark.org/download.html. Keep **Npcap** ticked (bundled; WinPcap is no longer supported). Reboot if asked.
* **macOS:** the universal `.dmg` (Intel and Apple Silicon). Install the *ChmodBPF* package it offers, then log out and in.
* **Ubuntu/Debian:** `sudo apt install wireshark`, answer **Yes** to "Should non-superusers be able to capture packets?", then `sudo usermod -aG wireshark $USER` and log out/in. (Repository versions can lag the vendor release.)
* **Verify:** Help > About shows the version. Capture > Options lists interfaces. File > Open `realtools/captures/04_http_session.pcapng` - it must open and show 15 packets.
* **Evidence E1:** screenshot of Help > About + the opened file.

### 2. Cisco Packet Tracer (current major release 9.0; 8.2.2 still common in CCNA courses)
* Create a free **Cisco Networking Academy / SkillsForAll** account and enrol in the free *Getting Started with Cisco Packet Tracer* course, then download from the **Resource Hub**. Do not use third-party mirrors.
* **Windows:** run the installer. **macOS:** open the `.dmg`. **Ubuntu:** install the supplied `.deb` (`sudo apt install ./CiscoPacketTracer_*.deb`); if a dependency complains, install it as the error asks.
* **First run:** log in with your Networking Academy account. Help > About shows the version.
* **Verify:** place one 2911 router and one PC, connect them with an automatic cable, open the router CLI and run `show ip interface brief`.
* **Evidence E2:** screenshot of Help > About and the CLI output.

### 3. GNS3 (stable line 2.2.x; new 3.0.x line with a login-protected API)
* **Windows:** the all-in-one installer from gns3.com (free account to download). Tick **Dynamips, VPCS, ubridge** and (if offered) **Wireshark/Npcap**. Allow the **GNS3 VM** option only if you have VirtualBox/VMware/Hyper-V.
* **macOS:** the `.dmg`; use a **GNS3 VM** (VMware Fusion or VirtualBox) for Docker nodes.
* **Ubuntu:** `sudo add-apt-repository ppa:gns3/ppa && sudo apt update && sudo apt install gns3-server gns3-gui dynamips vpcs ubridge`. When asked, allow non-root use of ubridge. Add yourself to the groups `ubridge`, `libvirt`, `kvm`, `wireshark`, `docker`, then log out/in.
* **Docker (needed for FRR router nodes):** Ubuntu `sudo apt install docker.io && sudo usermod -aG docker $USER`; on Windows/macOS use the GNS3 VM, which includes Docker.
* **First run wizard:** choose *Run appliances on my local computer* (Linux/Windows) or the GNS3 VM. Import the **FRR** appliance (File > Import appliance, or the Appliance Marketplace) and let it pull the Docker image.
* **Verify:** new project, drag a **VPCS** and an **Ethernet switch**, link them, start, open the VPCS console, run `ip 10.9.9.2/24 10.9.9.1` then `show ip`.
* **Evidence E3:** screenshot of the project with green (started) links and the VPCS console.

### 4. Run the platform check
`python env_check.py` should show Wireshark = ok, GNS3 = ok, Docker = ok, VPCS = ok. Packet Tracer is reported as *info* only (its version cannot be read from outside the program). Paste the output as evidence **E4**.

### 5. Common problems
| Symptom | Likely cause | Fix |
|---|---|---|
| Wireshark lists no interfaces | no capture permission / no Npcap | Linux: join `wireshark` group, re-login; Windows: repair Npcap; macOS: install ChmodBPF |
| GNS3 nodes will not start | ubridge/permissions, or no VM | add groups (Linux) or use the GNS3 VM; check `ubridge` on PATH |
| FRR/Docker node missing | Docker not running or image not pulled | start Docker; re-import the FRR appliance |
| Packet Tracer asks to log in every time | Networking Academy account not linked | log in once; check the system clock |
| Everything is slow | RAM or virtualization | close other apps; use fewer nodes; enable VT-x/AMD-V |
| `env_check.py` says Packet Tracer "not found" | it is not on PATH by default | this is normal; launch it from its icon |

### 6. What to submit
E1-E4, the output of `env_check.py --json`, and two sentences stating anything that differed from this guide (versions, menus). **Honest scope:** this guide was written from vendor documentation, not from installing the tools in the authoring environment.
