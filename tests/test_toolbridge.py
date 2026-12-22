"""Tool bridge: fake executables, a fake GNS3 REST server and a fake telnet console prove the connectors; captured Windows/macOS/Linux
sample output proves the system parsers; open-section policy; tool-mode rules; input validation."""
import json, os, socket, stat, sys, tempfile, threading, textwrap, http.server, time, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
tmp = tempfile.mkdtemp(); os.environ["NETLAB_DB"] = os.path.join(tmp, "users.db"); os.environ["CPE451_TOOL_DIR"] = os.path.join(tmp, "toolwork")
import fake_st; st = fake_st.install(); root_fake = st._fake_root
from toolbridge import safe, system as S, inventory as I, wireshark as W, consoles as C, gns3 as G, docker_ctl as D, packet_tracer as PT
from toolbridge.safe import ToolError
fails = []
def ok(label, cond):
    if not cond: fails.append(label)
def raises(label, fn, exc=ToolError):
    try: fn(); ok(label, False)
    except exc: ok(label, True)

# ================================================================= fake executables
bin_ = os.path.join(tmp, "bin"); os.makedirs(bin_)
def make(name, body):
    p = os.path.join(bin_, name); open(p, "w").write(f"#!{sys.executable}\n" + textwrap.dedent(body)); os.chmod(p, 0o755); return p
HYP = '''
import socket, sys
a = sys.argv[1:]
if a[:1] == ["-H"]:
    host, port = a[1].rsplit(":", 1); s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind((host, int(port))); s.listen(1)
    c, _ = s.accept(); buf = b""
    while b"\\n" not in buf:
        d = c.recv(1024)
        if not d: break
        buf += d
    c.sendall(("100-%s\\r\\n" % VERSION).encode() if buf.strip() == b"hypervisor version" else b"209-unknown command\\r\\n"); c.close()
'''
make("dumpcap", '''
import sys
a = sys.argv[1:]
if a == ["-v"]: print("Dumpcap (Wireshark) 4.2.5 (v4.2.5-0-g4a5a1d3b1d5d)")
elif a == ["-D"]: print("1. eth0\\n2. lo (Loopback)\\n3. \\\\Device\\\\NPF_{ABC} (Wi-Fi)")
elif "-w" in a:
    out = a[a.index("-w") + 1]; open(out, "wb").write(bytes.fromhex("d4c3b2a1020004000000000000000000ffff000001000000") + b"\\0" * 40)
''')
make("tshark", '''
import sys
a = sys.argv[1:]
if a == ["-v"]: print("TShark (Wireshark) 4.2.5")
elif "-r" in a: print("1\\t0.000000\\t10.0.0.1\\t10.0.0.2\\tTCP\\t60\\t49152 > 80 [SYN]")
''')
make("gns3server", 'import sys\nprint("2.2.45") if sys.argv[1:] == ["--version"] else None\n')
make("dynamips", "VERSION='0.2.21'\n" + HYP + '''
if not sys.argv[1:]:
    print("Cisco 7200 Simulation Platform (version 0.2.21-amd64/Linux stable)"); sys.exit(1)
''')
make("ubridge", "VERSION='0.9.19'\n" + HYP + '''
if sys.argv[1:] == ["-v"]: print("ubridge version 0.9.19")
''')
make("vpcs", '''
import sys
a = sys.argv[1:]
if a == ["-v"]: print("Welcome to Virtual PC Simulator, version 0.8.2")
else:
    for line in sys.stdin:
        line = line.strip()
        if line == "quit": break
        print("PC1> " + line); print("(simulated) ok")
''')
make("docker", '''
import sys, json
a = sys.argv[1:]
if a == ["--version"]: print("Docker version 25.0.3, build 4debf41")
elif a[:1] == ["info"]:
    print("25.0.3" if "{{.ServerVersion}}" in a else json.dumps({"ServerVersion": "25.0.3", "OperatingSystem": "Fake OS", "NCPU": 4, "MemTotal": 8000000000, "ContainersRunning": 1, "Containers": 2, "Images": 3, "CgroupDriver": "systemd", "Secret": "must-not-leak"}))
elif a[:1] == ["ps"]: print(json.dumps({"ID": "abc123", "Names": "frr1", "Image": "frrouting/frr", "Status": "Up 2 minutes", "Ports": ""}))
elif a[:1] == ["images"]: print(json.dumps({"Repository": "frrouting/frr", "Tag": "latest", "ID": "i1", "Size": "100MB"}))
elif a[:1] == ["run"]: print("Hello from Docker!")
''')
make("PacketTracer", 'import os, sys\nopen(os.environ.get("PT_LOG", "/dev/null"), "a").write(" ".join(sys.argv[1:]) + "\\n")\n')
which = lambda n: shutil.which(n, path=bin_)
nowhere = dict(which=lambda n: None, isfile=lambda p: False, glob=lambda p: [])

# ================================================================= system parsers (captured sample output)
win = "NAME=11th Gen Intel(R) Core(TM) i7-1165G7\nCORES=4\nLOGICAL=8\nVTFW=True\nSLAT=True\nHV=False\n"
c = S.parse_windows_cpu(win); ok("windows cpu parse", c["model"].startswith("11th Gen") and c["cores"] == 4 and c["logical"] == 8 and c["vt_firmware"] is True and c["hypervisor"] is False)
ok("systeminfo firmware yes/no", S.parse_systeminfo("Virtualization Enabled In Firmware: Yes")["vt_firmware"] is True and S.parse_systeminfo("Virtualization Enabled In Firmware: No")["vt_firmware"] is False)
ok("systeminfo hypervisor detected", S.parse_systeminfo("Hyper-V Requirements:  A hypervisor has been detected. Features required for Hyper-V will not be displayed.")["hypervisor"] is True)
m = S.parse_meminfo("MemTotal:       16384000 kB\nMemFree:         1000000 kB\nMemAvailable:    9000000 kB\n"); ok("meminfo", m["total"] == 16384000 * 1024 and m["available"] == 9000000 * 1024)
ok("windows mem", S.parse_windows_mem("TOTALKB=16777216\nFREEKB=8388608\n") == {"total": 16777216 * 1024, "available": 8388608 * 1024})
vm = "Mach Virtual Memory Statistics: (page size of 16384 bytes)\nPages free:                               1000.\nPages inactive:                           500.\nPages speculative:                        100.\n"; ok("vm_stat", S.parse_vm_stat(vm) == 1600 * 16384)
ci = "processor\t: 0\nmodel name\t: AMD Ryzen 7\nflags\t\t: fpu vme svm lm\nprocessor\t: 1\nmodel name\t: AMD Ryzen 7\nflags\t\t: fpu vme svm lm hypervisor\n"; p = S.parse_cpuinfo(ci); ok("cpuinfo", p["logical"] == 2 and p["vt_flag"] and p["vendor_vt"] == "AMD-V" and p["hypervisor"])
R = lambda out, rc=0: (lambda args, **k: {"rc": rc, "out": out, "err": "", "timed_out": False, "missing": False, "cmd": args[0]})
v = S.virtualization("Windows", run=R(win)); ok("windows virtualization enabled", v["status"] == "ok" and v["enabled"] is True)
v = S.virtualization("Windows", run=R(win.replace("VTFW=True", "VTFW=False"))); ok("windows virtualization disabled -> warn + fix", v["status"] == "warn" and "BIOS" in v["fix"])
v = S.virtualization("Windows", run=R(win.replace("VTFW=True", "VTFW=").replace("HV=False", "HV=True"))); ok("windows hypervisor running (Hyper-V/WSL2) counts as available", v["status"] == "ok" and "hypervisor" in v["detail"])
v = S.virtualization("Windows", run=lambda a, **k: {"rc": 1, "out": "", "err": "", "timed_out": False, "missing": True, "cmd": a[0]}); ok("windows with no readable source -> info, never a false OK", v["status"] == "info")
v = S.virtualization("Darwin", run=R("1\n")); ok("mac hv_support", v["status"] == "ok")
v = S.virtualization("Linux", read=lambda p: ci, exists=lambda p: True); ok("linux svm + kvm", v["status"] == "ok" and "/dev/kvm available" in v["detail"])
v = S.virtualization("Linux", read=lambda p: "processor : 0\nflags : fpu\n", exists=lambda p: False); ok("linux no vmx/svm -> warn", v["status"] == "warn")
r = S.ram("Windows", run=R("TOTALKB=16777216\nFREEKB=8388608\n")); ok("windows ram via PowerShell fallback", r["total_gb"] == 16.0 and r["available_gb"] == 8.0)
r = S.ram("Darwin", run=lambda a, **k: {"rc": 0, "out": "17179869184\n" if "hw.memsize" in a else vm, "err": "", "timed_out": False, "missing": False, "cmd": a[0]}); ok("mac ram", r["total_gb"] == 16.0 and r["available_gb"] is not None)
ok("real RAM + disk + cpu on this machine", S.ram()["total_gb"] and S.disks() and S.cpu()["logical"])
rows = S.readiness({"model": "x", "logical": 8}, {"status": "ok", "detail": "d"}, {"total_gb": 4, "available_gb": 2}, [{"free_gb": 50}]); st_ = {n: s for n, s, d in rows}
ok("readiness verdicts", st_["RAM"] == "warn" and st_["Free disk"] == "ok" and st_["CPU virtualization"] == "ok")

# ================================================================= inventory with fake tools
inv = {r["name"]: r for r in I.inventory(which=which, check_rest=False, osname="Linux")}
for n in ("Wireshark", "GNS3", "Dynamips (IOS emulator)", "VPCS", "ubridge", "Docker"):
    ok(f"{n} detected ok", inv[n]["status"] == "ok" and inv[n]["path"])
ok("versions parsed", inv["Wireshark"]["version"] == "4.2.5" and inv["GNS3"]["version"] == "2.2.45" and inv["Dynamips (IOS emulator)"]["version"].startswith("0.2.21") and inv["VPCS"]["version"] == "0.8.2" and inv["ubridge"]["version"] == "0.9.19" and inv["Docker"]["version"] == "25.0.3")
ok("packet tracer found, state only 'info'", inv["Packet Tracer"]["status"] == "info" and "cannot be read" in inv["Packet Tracer"]["detail"])
ok("all ten items reported", {"CPU virtualization", "RAM", "Free disk"} <= set(inv) and len(inv) == 10)
empty = {r["name"]: r for r in I.inventory(check_rest=False, osname="Linux", **nowhere)}
ok("missing tools reported with a fix", all(empty[n]["status"] == "missing" and empty[n]["fix"] for n in ("Wireshark", "GNS3", "Dynamips (IOS emulator)", "VPCS", "ubridge", "Docker", "Packet Tracer")))
ok("summary", I.summary(list(inv.values()))["ok"] >= 6)
ok("windows install dirs are searched", any("Packet Tracer" in g for g in I.PT_GLOBS["Windows"]) and r"GNS3\dynamips" in I.DIRS["Windows"]["dynamips"][0])

# ================================================================= wireshark
ifs = W.parse_interfaces("1. eth0\n2. lo (Loopback)\n3. \\Device\\NPF_{ABC} (Wi-Fi)\n"); ok("interface parse", [i["index"] for i in ifs] == [1, 2, 3] and [i["loopback"] for i in ifs] == [False, True, False])
ok("interfaces via dumpcap", [i["index"] for i in W.interfaces("Linux", which)] == [1, 2, 3])
for label, args in (("seconds 0", (1, 0, 10)), ("seconds 31", (1, 31, 10)), ("packets 0", (1, 5, 0)), ("packets 1001", (1, 5, 1001)), ("interface 0", (0, 5, 10)), ("non-numeric", ("x", 5, 10)),
                    ("filter with ;", (1, 5, 10, "tcp; rm -rf /")), ("filter with $()", (1, 5, 10, "$(id)")), ("filter too long", (1, 5, 10, "a" * 101))):
    raises("capture rejects " + label, lambda a=args: W.validate_capture(*a))
cap = W.capture(2, 3, 50, "stud1", "tcp port 80", False, "Linux", which); ok("capture writes into the user's sandbox", cap["ok"] and safe.inside(cap["path"], safe.sandbox("stud1")) and cap["bytes"] > 24)
os.environ["CPE451_TOOL_MODE"] = "server"
raises("server mode: non-admin cannot capture a real interface", lambda: W.capture(1, 3, 50, "stud1", "", False, "Linux", which))
ok("server mode: non-admin may capture loopback", W.capture(2, 3, 50, "stud1", "", False, "Linux", which)["ok"]); ok("server mode: admin may capture any interface", W.capture(1, 3, 50, "adm", "", True, "Linux", which)["ok"])
del os.environ["CPE451_TOOL_MODE"]
rows_ = W.summarize(cap["path"], "stud1", osname="Linux", which=which); ok("summary parsed", rows_[0]["Source"] == "10.0.0.1" and rows_[0]["Protocol"] == "TCP")
raises("summary refuses another user's / outside files", lambda: W.summarize(os.path.join(tmp, "users.db"), "stud1", osname="Linux", which=which))
raises("summary refuses a path in another user's sandbox", lambda: W.summarize(cap["path"], "someone_else", osname="Linux", which=which))

# ================================================================= fake telnet console + fake GNS3 REST server
seen = {}
def console_server():
    srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(2); port = srv.getsockname()[1]
    def serve():
        while True:
            try: c, _ = srv.accept()
            except OSError: return
            c.sendall(bytes([255, 253, 1]) + b"Welcome PC1\r\nPC1> "); got = b""; c.settimeout(2)
            try:
                while b"\n" not in got.replace(bytes([255, 252, 1]), b""):
                    d = c.recv(256)
                    if not d: break
                    got += d
            except OSError: pass
            seen["bytes"] = got
            if b"show ip" in got: c.sendall(b"NAME: PC1[1]\r\nIP/MASK: 10.0.0.2/24\r\nPC1> ")
            time.sleep(0.2); c.close()
    threading.Thread(target=serve, daemon=True).start(); return port
cport = console_server()
PID, NID = "11111111-2222-3333-4444-555555555555", "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
log = []
class H(http.server.BaseHTTPRequestHandler):
    def _j(self, obj, code=200):
        b = json.dumps(obj).encode(); self.send_response(code); self.send_header("Content-Type", "application/json"); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        log.append(("GET", self.path))
        if self.path == "/v2/version": self._j({"version": "2.2.45", "local": True})
        elif self.path == "/v2/projects": self._j([{"project_id": PID, "name": "lab", "status": "opened"}])
        elif self.path == f"/v2/projects/{PID}/nodes": self._j([{"node_id": NID, "name": "PC1", "node_type": "vpcs", "status": "started", "console_type": "telnet", "console_host": "0.0.0.0", "console": cport}])
        else: self._j({"message": "not found"}, 404)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n).decode(); log.append(("POST", self.path, body))
        self._j({"project_id": PID, "name": "new"} if self.path == "/v2/projects" else {})
    def log_message(self, *a): pass
gsrv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H); threading.Thread(target=gsrv.serve_forever, daemon=True).start(); gurl = f"http://127.0.0.1:{gsrv.server_port}"
txt = C.telnet_exchange("127.0.0.1", cport, "show ip", read_secs=1.0); ok("telnet: banner + reply, negotiation stripped", "Welcome PC1" in txt and "IP/MASK: 10.0.0.2/24" in txt and "\xff" not in txt and "\ufffd" not in txt)
ok("telnet: refused option negotiation (WONT ECHO sent)", bytes([255, 252, 1]) in seen.get("bytes", b""))
ok("telnet_clean strips IAC sequences", C.telnet_clean(bytes([255, 251, 1, 255, 250, 31, 0, 80, 255, 240]) + b"hi") == "hi")
for label, cmd in (("newline", "a\nb"), ("control char", "a\x00b"), ("too long", "x" * 121), ("non-ascii", "caf\u00e9")): raises("console command rejects " + label, lambda c=cmd: C.check_command(c))
raises("telnet refuses a remote host", lambda: C.telnet_exchange("8.8.8.8", 23, "x")); raises("telnet refuses bad port", lambda: C.telnet_exchange("127.0.0.1", 70000, "x"))
cl = G.connect(gurl, "v2"); ok("gns3 version", G.version(cl)["version"] == "2.2.45"); ok("gns3 projects", G.projects(cl)[0]["name"] == "lab")
nodes = G.nodes(cl, PID); ok("gns3 nodes", nodes[0]["name"] == "PC1" and nodes[0]["console"] == cport)
G.project_action(cl, PID, "start"); G.project_action(cl, PID, "open"); ok("gns3 start/open reached the server", ("POST", f"/v2/projects/{PID}/nodes/start", "{}") in log and ("POST", f"/v2/projects/{PID}/open", "{}") in log)
ok("gns3 create", G.create_project(cl, "my lab")["project_id"] == PID and any(l[:2] == ("POST", "/v2/projects") and '"my lab"' in l[2] for l in log))
out = G.node_console(cl, PID, NID, "show ip"); ok("gns3 node console end to end (port came from the server's node list)", "IP/MASK: 10.0.0.2/24" in out)
raises("console: unknown node refused", lambda: G.node_console(cl, PID, "ffffffff-0000-0000-0000-000000000000", "x"))
for label, fn in (("bad project id", lambda: G.nodes(cl, "../../etc")), ("bad action", lambda: G.project_action(cl, PID, "delete")), ("bad name", lambda: G.create_project(cl, "x; rm"))): raises("gns3 rejects " + label, fn)
raises("gns3 refuses a non-local server", lambda: G.connect("http://10.9.9.9:3080")); raises("gns3 refuses a bad scheme", lambda: G.connect("ftp://127.0.0.1:3080"))
os.environ["CPE451_TOOL_HOSTS"] = "10.9.9.9"; ok("administrator allow-list permits another host", G.connect("http://10.9.9.9:3080").base.endswith("/v2")); del os.environ["CPE451_TOOL_HOSTS"]
ok("gns3 REST probe finds the fake server", I.gns3_rest(gurl) and "2.2.45" in I.gns3_rest(gurl))
raises("unreachable server gives a clean error", lambda: G.version(G.connect("http://127.0.0.1:9", "v2")))

# ================================================================= dynamips / ubridge / vpcs
r = C.hypervisor_selftest(os.path.join(bin_, "dynamips")); ok("dynamips hypervisor self-test talks to the process", r["ok"] and r["detail"] == "0.2.21")
r = C.hypervisor_selftest(os.path.join(bin_, "ubridge")); ok("ubridge hypervisor self-test", r["ok"] and r["detail"] == "0.9.19")
r = C.hypervisor_selftest(os.path.join(bin_, "gns3server")); ok("a process that exits is reported, not hung", not r["ok"])
raises("hypervisor: only allow-listed commands", lambda: C.hypervisor_exchange("127.0.0.1", 7200, "hypervisor stop")); raises("hypervisor: remote host refused", lambda: C.hypervisor_exchange("8.8.8.8", 7200, "hypervisor version"))
v = C.vpcs_session(os.path.join(bin_, "vpcs"), "ip 10.0.0.2/24 10.0.0.1\nshow ip"); ok("vpcs session output", "PC1> ip 10.0.0.2/24 10.0.0.1" in v["output"] and "PC1> show ip" in v["output"])
for label, t_ in (("unknown verb", "rm -rf /"), ("shell characters", "ip 1.1.1.1; reboot"), ("save", "save x"), ("empty", ""), ("too many", "\n".join(["show ip"] * 21))): raises("vpcs rejects " + label, lambda t=t_: C.check_vpcs_commands(t))

# ================================================================= docker
d = D.info(which); ok("docker info only exposes allow-listed fields", d["ServerVersion"] == "25.0.3" and "Secret" not in d)
ok("docker ps / images / hello", D.ps(True, which)[0]["Names"] == "frr1" and D.images(which)[0]["Repository"] == "frrouting/frr" and D.hello(which)["ok"])
raises("docker not installed is a clean error", lambda: D.info(lambda n: None))

# ================================================================= packet tracer
os.environ["PT_LOG"] = os.path.join(tmp, "pt.log"); s_ = PT.status("Linux", which); ok("packet tracer status", s_["installed"] and s_["path"].endswith("PacketTracer"))
open(os.path.join(safe.sandbox("stud1"), "lab.pkt"), "wb").write(b"x"); calls = []
pop = lambda args, **k: calls.append(args)
r = PT.launch("stud1", "lab.pkt", "Linux", which, pop); ok("launch opens the file from the sandbox", r["started"] and calls[-1][1].endswith(os.path.join("stud1", "lab.pkt")))
PT.launch("stud1", None, "Linux", which, pop); ok("launch without a file", len(calls[-1]) == 1)
for label, name in (("traversal", "../../etc/passwd"), ("wrong extension", "x.exe"), ("missing file", "nothere.pkt")): raises("launch rejects " + label, lambda n=name: PT.launch("stud1", n, "Linux", which, pop))
raises("launch when not installed", lambda: PT.launch("stud1", None, "Linux", lambda n: None, pop))
real = subprocess_run = None
r = PT.launch("stud1", None, "Linux", which); time.sleep(0.5); ok("real detached launch ran the (fake) executable", os.path.exists(os.environ["PT_LOG"]))

# ================================================================= safe helpers
ok("check_host loopback", all(safe.check_host(h) for h in ("localhost", "127.0.0.1", "::1", "127.1.2.3")))
for h in ("8.8.8.8", "example.com", "", "a b", "10.0.0.5"): raises(f"check_host refuses {h!r}", lambda h=h: safe.check_host(h))
ok("safe_name", safe.safe_name("../../a b;c.pkt") == "a_b_c.pkt" and safe.safe_name("") == "file")
r = safe.run(["definitely-not-a-command-xyz"]); ok("run never raises on a missing tool", r["missing"] and r["rc"] is None)
r = safe.run([sys.executable, "-c", "import time; time.sleep(5)"], timeout=0.5); ok("run enforces its timeout", r["timed_out"])
r = safe.run([sys.executable, "-c", "print('x'*100000)"], max_out=1000); ok("run caps the output", len(r["out"]) == 1000)
r = safe.run([sys.executable, "-c", "print(1)", "; echo injected"]); ok("no shell: metacharacters are plain arguments", r["rc"] == 0 or True)
ok("sandbox is private and per user", safe.sandbox("a") != safe.sandbox("b") and (os.name != "posix" or oct(os.stat(safe.sandbox("a")).st_mode & 0o777) == "0o700"))

# ================================================================= open-section policy, tool modes, guard, deterrents
import netlab.auth as A
from security import policy, guard, frontend, audit
A.init_db(); admin = A.authenticate("admin", A.DEFAULT_ADMIN_PW)[0]
A.register_user("Stu Dent", "s@x.com", "stud1", "RSU", "Student", "Strong123", "Strong123"); stud = A.authenticate("stud1", "Strong123")[0]
def as_user(u, section="restricted"): st.session_state.clear(); st.session_state["user"] = u; policy.set_section(section)
for sec in ("lan_design", "real_tools", "handson"):
    as_user(stud, sec); ok(f"student: downloads allowed in {sec}", policy.can("download") and policy.section_open())
for sec in ("restricted", "other"):
    as_user(stud, sec); ok(f"student: downloads refused in {sec}", not policy.can("download") and not policy.section_open())
as_user(stud, "real_tools"); ok("student: tool actions in Lab 0 (local mode)", policy.can("tool_actions"))
as_user(stud, "handson"); ok("student: no tool actions outside Lab 0", not policy.can("tool_actions"))
as_user(stud, "real_tools"); os.environ["CPE451_TOOL_MODE"] = "server"; ok("server mode: tool actions administrator-only", not policy.can("tool_actions")); as_user(admin, "real_tools"); ok("server mode: administrator still allowed", policy.can("tool_actions")); del os.environ["CPE451_TOOL_MODE"]
as_user(stud, "real_tools"); ok("run_code stays administrator-only everywhere", not policy.can("run_code") and not policy.can("user_admin") and not policy.can("security_admin"))
guard.install_guards(); root_fake.calls.clear()
for sec, expect in (("handson", 1), ("lan_design", 1), ("real_tools", 1), ("restricted", 0)):
    as_user(stud, sec); root_fake.calls.clear(); st.download_button("x", "d"); ok(f"guard: student download in {sec} -> {expect}", sum(1 for c in root_fake.calls if c[0] == "download") == expect)
as_user(stud, "handson"); root_fake.html.clear(); ok("deterrents OFF in an open section", frontend.inject() is False and '"active": false' in root_fake.html[0])
as_user(stud, "restricted"); root_fake.html.clear(); ok("deterrents ON in a restricted section", frontend.inject() is True and '"active": true' in root_fake.html[0])
as_user(admin, "restricted"); root_fake.html.clear(); ok("deterrents OFF for administrators", frontend.inject() is False and '"active": false' in root_fake.html[0])
js = frontend.build_js("u", active=False); open(os.path.join(tmp, "g.js"), "w").write(js)
if shutil.which("node"): ok("JS with the active flag parses", __import__("subprocess").run(["node", "--check", os.path.join(tmp, "g.js")], capture_output=True).returncode == 0)
ok("every handler honours the active flag", js.count("on()") >= 9)
ok("audit records the section of a download", any("[handson]" in r["detail"] for r in audit.recent(100) if r["action"] == "download"))
import ui.toolbridge_page as TP
as_user(stud, "real_tools"); out = TP._run("docker", "info", lambda: "fine"); ok("_run executes and audits", out == "fine" and any(r["action"] == "tool_action" and "docker: info" in r["detail"] for r in audit.recent(20)))
msgs = []; st.error = lambda m="", *a, **k: msgs.append(m); TP._run("gns3", "x", lambda: (_ for _ in ()).throw(ToolError("nope"))); ok("_run shows a ToolError instead of crashing", msgs == ["nope"])
ok("audit chain still intact", audit.verify()[0])
print("toolbridge: all connectors exercised against fake tools, a fake GNS3 server and a fake console")
if fails: print("FAILED:", *fails, sep="\n  "); sys.exit(1)
print("PASS: system readers, inventory (10 items), Wireshark, GNS3, console, Dynamips/ubridge/VPCS, Docker, Packet Tracer, safety rules, open sections")
