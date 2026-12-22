"""Practical labs L16-L30 (chapters 8-15)."""
from labs_core import lab
from labs_part1 import RUB

# ------------------------------------------------------------------------------------------ Chapter 8
lab(id="L16", chapter=8, title="Static vs adaptive Huffman vs DEFLATE: size accounting", tool="Python", level="PG extension",
    objectives=["Compare static coding (with table cost) and a per-symbol adaptive model", "Include metadata in break-even analysis", "Distinguish DEFLATE dynamic blocks from per-symbol adaptive Huffman"],
    background="Static Huffman needs two passes and a transmitted table. The adaptive model here rebuilds the code from counts-so-far before each symbol (educational, simple but slow); full incremental FGK/Vitter is an advanced extension. DEFLATE 'dynamic Huffman' blocks are built per BLOCK and send code lengths in a header - a different mechanism.",
    procedure=["Compute static size = payload bits + table estimate (8 bits symbol + 8 bits length per distinct symbol).", "Compute adaptive size: for each symbol use its code length under counts-so-far (all symbols start at count 1).", "Compare with zlib level 9 as a real-world reference."],
    code=r'''
import heapq, collections, zlib
def lengths(freq):
    heap = [(f, i, [s]) for i, (s, f) in enumerate(sorted(freq.items()))]; heapq.heapify(heap); L = dict.fromkeys(freq, 0); n = len(heap)
    if len(heap) == 1: return {next(iter(freq)): 1}
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap); f2, _, b = heapq.heappop(heap)
        for s in a + b: L[s] += 1
        heapq.heappush(heap, (f1 + f2, n, a + b)); n += 1
    return L
def static_bits(text):
    f = collections.Counter(text); L = lengths(f)
    return sum(f[s] * L[s] for s in f), 16 * len(f)
def adaptive_bits(text):
    cnt = collections.Counter({c: 1 for c in set(text)}); total = 0
    for ch in text:
        #<<
        total += lengths(cnt)[ch]
        cnt[ch] += 1
        #>>
    return total
samples = {"english-like": "the quick brown fox jumps over the lazy dog " * 20, "skewed": "a" * 900 + "bcdefghij" * 10, "short": "hello world"}
print(f"{'sample':13s} {'raw bits':>9s} {'static+table':>13s} {'adaptive':>9s} {'zlib-9':>8s}")
for n, t in samples.items():
    p, tab = static_bits(t)
    print(f"{n:13s} {8*len(t):9d} {p+tab:13d} {adaptive_bits(t):9d} {8*len(zlib.compress(t.encode(), 9)):8d}")
p, tab = static_bits(samples["short"]); assert p + tab > 8 * len(samples["short"]) - 40      # table cost makes tiny files a poor fit
''',
    exercises=[("For the 'skewed' sample, how many bits does the table cost relative to the payload?", 'p, tab = static_bits(samples["skewed"]); print(tab, "bits table vs", p, "bits payload =", round(tab/p*100, 1), "%")')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 9
lab(id="L17", chapter=9, title="Slotted ALOHA and p-persistent contention simulation", tool="Python", level="UG core",
    objectives=["Simulate random access", "Compare simulated throughput with G e^-G and n p (1-p)^(n-1)", "Find the load that maximises throughput"],
    background="In slotted ALOHA with Poisson offered load G per slot, S = G e^-G, peaking at 1/e = 0.368 for G = 1. With n stations each transmitting with probability p, success probability per slot is n p (1-p)^(n-1).",
    procedure=["Simulate slots: count the slots with exactly one transmission.", "Sweep p for n = 10 and compare with theory.", "Report the best p (theory: 1/n)."],
    code=r'''
import random, math
def throughput(n, p, slots=200000, seed=2):
    rnd = random.Random(seed); ok = 0
    for _ in range(slots):
        #<<
        tx = sum(rnd.random() < p for _ in range(n))
        ok += tx == 1
        #>>
    return ok / slots
n = 10
print("  p     simulated   theory")
best = (0, 0)
for p in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
    s = throughput(n, p, slots=40000); th = n * p * (1 - p) ** (n - 1)
    print(f"{p:5.2f}  {s:9.4f}  {th:8.4f}"); assert abs(s - th) < 0.015
    best = max(best, (s, p))
print("best p ~", best[1], "(theory 1/n =", 1 / n, ") -> max success", round((1 - 1 / n) ** (n - 1), 4), "vs 1/e =", round(1 / math.e, 4))
''',
    exercises=[("What is pure-ALOHA throughput at G = 0.5?", 'print(round(0.5*math.exp(-1), 4))')], rubric=RUB)

lab(id="L18", chapter=9, title="CSMA/CD versus token passing efficiency sweep", tool="Python + matplotlib", level="PG extension",
    objectives=["Compute efficiency as a function of a = t_p/t_f", "Show why token passing scales better when a is large", "Discuss the limits of the approximations"],
    background="CSMA/CD (large population approximation): S = 1/(1 + 6.44a). Token passing with N stations: S = 1/(1 + a/N) for a < 1, 1/[a(1 + 1/N)] for a > 1. These are textbook approximations, not simulator results.",
    procedure=["Implement both formulas.", "Sweep a from 0.01 to 10 for N = 20.", "Find the smallest a at which token passing is at least 20 percentage points better."],
    code=r'''
def csma_cd(a):
    #<<
    return 1 / (1 + 6.44 * a)
    #>>
def token(a, N=20):
    #<<
    return 1 / (1 + a / N) if a < 1 else 1 / (a * (1 + 1 / N))
    #>>
print("   a    CSMA/CD   token(N=20)")
grid = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10]
for a in grid: print(f"{a:6.2f}  {csma_cd(a):7.3f}  {token(a):9.3f}")
assert all(token(a) > csma_cd(a) for a in grid)
gap = next((a for a in grid if token(a) - csma_cd(a) >= 0.20), None)
print("token passing is >= 20 points better from a =", gap)
''',
    exercises=[("Ring: 100 Mbit/s, 1500-byte frames, 10 km (v = 2x10^8 m/s). What is a?", 'a = (10e3/2e8)/(1500*8/100e6); print(round(a, 4), "-> CSMA/CD", round(csma_cd(a), 3), "token", round(token(a), 3))')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 10
lab(id="L19", chapter=10, title="TCP and UDP echo client-server over localhost", tool="Python sockets", level="UG core",
    objectives=["Write a threaded TCP echo server and a client", "Use the socket call sequence correctly", "Contrast with a UDP echo"],
    background="TCP server: socket, bind, listen, accept, recv/send, close. Client: socket, connect, send/recv, close. UDP uses sendto/recvfrom without connection set-up. Everything runs on 127.0.0.1 with an OS-chosen port.",
    procedure=["Start the TCP server in a thread on port 0 and read the chosen port.", "Send three messages and assert the echoes.", "Repeat with UDP and compare behaviour (no connection, datagram boundaries)."],
    code=r'''
import socket, threading, time
def tcp_server(ready):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    #<<
    srv.bind(("127.0.0.1", 0)); srv.listen(1)
    ready.append(srv.getsockname()[1])
    conn, _ = srv.accept()
    with conn:
        while (d := conn.recv(1024)):
            conn.sendall(d.upper())
    #>>
    srv.close()
ready = []; t = threading.Thread(target=tcp_server, args=(ready,), daemon=True); t.start()
for _ in range(300):
    if ready or not t.is_alive(): break
    time.sleep(0.01)
if not ready: raise RuntimeError('server thread did not start - check your bind/listen/accept code')
c = socket.create_connection(("127.0.0.1", ready[0]))
for m in (b"hello", b"cpe451", b"sockets"):
    t0 = time.perf_counter(); c.sendall(m); r = c.recv(1024); dt = (time.perf_counter() - t0) * 1e3
    print(f"TCP sent {m!r:10} got {r!r:10} in {dt:.3f} ms"); assert r == m.upper()
c.close(); t.join(2)
u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); u.bind(("127.0.0.1", 0)); port = u.getsockname()[1]
def udp_echo():
    d, addr = u.recvfrom(1024); u.sendto(d[::-1], addr)
threading.Thread(target=udp_echo, daemon=True).start()
cl = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); cl.settimeout(2); cl.sendto(b"datagram", ("127.0.0.1", port))
reply = cl.recvfrom(1024)[0]; print("UDP reply:", reply); assert reply == b"margatad"
''',
    exercises=[("Which call blocks until a client connects?", 'print("accept()")')], rubric=RUB,
    device_track="""Optional Wireshark track (template): capture on the loopback interface with filter  tcp.port == <port>  and identify SYN, SYN-ACK, ACK, then PSH/ACK data segments and FIN/ACK.""")

lab(id="L20", chapter=10, title="Idempotent transactions with SQLite unique keys", tool="Python + SQLite", level="PG extension",
    objectives=["Make a retry-safe payment function", "Reject a reused key with different content", "State what the test does NOT prove (concurrency, crash recovery)"],
    background="A unique request key with a stored hash of the request lets a server replay the first result for exact retries and reject mismatched reuse. SQLite gives atomic commit and durability on disk; an in-memory dict does not. Distributed workers and crash/restart behaviour still need separate tests.",
    procedure=["Create tables accounts and requests(key PRIMARY KEY, req_hash, result).", "apply() runs in one transaction: check key, update balance, store result.", "Test: new, exact retry, mismatched reuse, then confirm the final balance."],
    code=r'''
import sqlite3, hashlib, json
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE accounts(id TEXT PRIMARY KEY, balance INTEGER)")
db.execute("CREATE TABLE requests(key TEXT PRIMARY KEY, req_hash TEXT, result TEXT)")
db.execute("INSERT INTO accounts VALUES('A', 1000)"); db.commit()
def apply(key, kind, amount):
    h = hashlib.sha256(json.dumps([kind, amount]).encode()).hexdigest()
    with db:                                           # one atomic transaction
        #<<
        row = db.execute("SELECT req_hash, result FROM requests WHERE key=?", (key,)).fetchone()
        if row:
            return ("replayed", row[1]) if row[0] == h else ("rejected", "key reused with different content")
        delta = amount if kind == "deposit" else -amount
        db.execute("UPDATE accounts SET balance = balance + ? WHERE id='A'", (delta,))
        bal = db.execute("SELECT balance FROM accounts WHERE id='A'").fetchone()[0]
        db.execute("INSERT INTO requests VALUES(?,?,?)", (key, h, str(bal)))
        return ("applied", str(bal))
        #>>
log = [apply("k1", "withdraw", 100), apply("k1", "withdraw", 100), apply("k1", "deposit", 100), apply("k2", "deposit", 40), apply("k2", "deposit", 40)]
for l in log: print(l)
bal = db.execute("SELECT balance FROM accounts").fetchone()[0]
print("final balance", bal); assert bal == 940 and [x[0] for x in log] == ["applied", "replayed", "rejected", "applied", "replayed"]
''',
    exercises=[("What would happen to the balance without the unique key check, if a client retried k1 three times?", 'print(1000 - 3*100)')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 11
lab(id="L21", chapter=11, title="Permission and ACL evaluator", tool="Python + Linux shell (device track)", level="UG core",
    objectives=["Evaluate Unix owner/group/other access", "Apply umask", "Implement first-match ACL evaluation with implicit deny"],
    background="Unix applies only the FIRST matching class: owner, else group, else others - an owner with no write bit is denied even if group has it. ACLs on routers/firewalls are evaluated top to bottom with an implicit deny.",
    procedure=["Implement can(user, groups, file, op).", "Check the table of synthetic cases.", "Implement acl_eval and test on the packet list."],
    code=r'''
import ipaddress
def can(user, groups, f, op):
    bit = {"r": 4, "w": 2, "x": 1}[op]
    #<<
    cls = f["mode"] >> 6 if user == f["owner"] else f["mode"] >> 3 if f["group"] in groups else f["mode"]
    return bool(cls & 7 & bit)
    #>>
f = {"owner": "alice", "group": "staff", "mode": 0o470}
cases = [("alice", [], "w", False), ("alice", [], "r", True), ("bob", ["staff"], "w", True), ("bob", ["staff"], "r", True), ("carol", [], "r", False)]
for u, g, op, exp in cases:
    print(f"{u:6s} {op}: {can(u, g, f, op)}"); assert can(u, g, f, op) == exp
print("umask 027 file ->", format(0o666 & ~0o027 & 0o777, "03o"), " dir ->", format(0o777 & ~0o027 & 0o777, "03o"))
rules = [("deny", "tcp", "10.1.0.0/16", 23), ("permit", "tcp", "10.1.0.0/16", 80), ("permit", "tcp", "any", 443)]
def acl_eval(pkt):
    for act, pr, src, port in rules:
        if pr == pkt[0] and port == pkt[2] and (src == "any" or ipaddress.ip_address(pkt[1]) in ipaddress.ip_network(src)): return act
    return "deny"
for pkt in [("tcp", "10.1.5.5", 23), ("tcp", "10.1.5.5", 80), ("tcp", "8.8.8.8", 443), ("udp", "8.8.8.8", 53)]: print(pkt, "->", acl_eval(pkt))
assert acl_eval(("udp", "8.8.8.8", 53)) == "deny"
''',
    exercises=[("Why can alice not write although group staff can write mode 470?", 'print("The owner class matches first and has r-- only; group bits are never consulted for the owner.")')], rubric=RUB,
    device_track="""Linux shell track (template - run on a disposable VM)
sudo useradd -m alice; sudo useradd -m bob; sudo groupadd staff; sudo usermod -aG staff bob
touch f.txt; sudo chown alice:staff f.txt; chmod 470 f.txt; ls -l f.txt
sudo -u alice sh -c 'echo x >> f.txt'   # expect: Permission denied
sudo -u bob   sh -c 'echo x >> f.txt'   # expect: success (group has w)
umask 027; touch g.txt; mkdir d; ls -ld g.txt d""")

lab(id="L22", chapter=11, title="Backup, restore verification, RPO/RTO and outage merging", tool="Python", level="UG core",
    objectives=["Back up synthetic files and verify bytes by SHA-256", "Detect silent corruption", "Compute RPO/RTO and merge overlapping outage intervals"],
    background="A matching hash proves the bytes are identical; it does not prove permissions, application consistency, or that RPO/RTO targets are met. Overlapping outage reports must be merged before summing.",
    procedure=["Create 20 synthetic files in a temp folder, copy them to a backup folder.", "Corrupt one backup byte; verify and list mismatches; restore it.", "Compute RTO and merge outage intervals."],
    code=r'''
import os, shutil, tempfile, hashlib, random
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()
root = tempfile.mkdtemp(); src, bak = os.path.join(root, "src"), os.path.join(root, "bak"); os.makedirs(src)
rnd = random.Random(8)
for i in range(20): open(os.path.join(src, f"f{i:02d}.bin"), "wb").write(bytes(rnd.randrange(256) for _ in range(2000)))
shutil.copytree(src, bak)
p = os.path.join(bak, "f07.bin"); b = bytearray(open(p, "rb").read()); b[100] ^= 0x01; open(p, "wb").write(bytes(b))
def verify():
    #<<
    return [f for f in sorted(os.listdir(src)) if sha(os.path.join(src, f)) != sha(os.path.join(bak, f))]
    #>>
bad = verify(); print("mismatches:", bad); assert bad == ["f07.bin"]
shutil.copy(os.path.join(src, "f07.bin"), p); assert verify() == []; shutil.rmtree(root)
H, D_gb, rate, setup = 4, 500, 200, 20
rto = setup + D_gb * 1000 / rate / 60
print(f"RPO (worst case) = {H} h; RTO = {rto:.1f} min")
iv = [(100, 160), (150, 210), (400, 430), (425, 500), (900, 920)]
merged = []
for s, e in sorted(iv):
    if merged and s <= merged[-1][1]: merged[-1] = (merged[-1][0], max(merged[-1][1], e))
    else: merged.append((s, e))
down = sum(e - s for s, e in merged); print("merged:", merged, "downtime", down, "min vs raw", sum(e - s for s, e in iv)); assert down == 230
''',
    exercises=[("Availability over that 1440-minute day?", 'print(round((1 - down/1440) * 100, 3), "%")')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 12
lab(id="L23", chapter=12, title="Shortest-path and distance-vector models on a topology", tool="Python + Packet Tracer/GNS3 (device track)", level="PG extension",
    objectives=["Compute least-cost paths with Dijkstra", "Run synchronous distance-vector rounds to convergence", "Know the difference between graph models and RIP/OSPF implementations"],
    background="Dijkstra models the computation done by a link-state protocol (OSPF); synchronous Bellman-Ford rounds model distance-vector (RIP uses hop count and a 15-hop limit). These are graph models, not RIP/OSPF protocol implementations - packets, timers and areas are not simulated.",
    procedure=["Represent the topology as an adjacency dict.", "Implement Dijkstra from router A.", "Implement synchronous distance-vector rounds; count rounds to convergence; assert both give equal final costs."],
    code=r'''
import heapq
G = {"A": {"B": 2, "C": 5}, "B": {"A": 2, "C": 1, "D": 4}, "C": {"A": 5, "B": 1, "D": 1, "E": 7}, "D": {"B": 4, "C": 1, "E": 3}, "E": {"C": 7, "D": 3}}
def dijkstra(src):
    dist = {n: float("inf") for n in G}; dist[src] = 0; pq = [(0, src)]
    while pq:
        #<<
        d, u = heapq.heappop(pq)
        if d > dist[u]: continue
        for v, w in G[u].items():
            if d + w < dist[v]: dist[v] = d + w; heapq.heappush(pq, (d + w, v))
        #>>
    return dist
def distance_vector():
    tbl = {n: {m: (0 if n == m else float("inf")) for m in G} for n in G}; rounds = 0
    while True:
        new = {n: dict(tbl[n]) for n in G}; changed = False
        for n in G:
            for nb, w in G[n].items():
                for dst in G:
                    if tbl[nb][dst] + w < new[n][dst]: new[n][dst] = tbl[nb][dst] + w; changed = True
        tbl = new
        if not changed: return tbl, rounds
        rounds += 1
d = dijkstra("A"); dv, rounds = distance_vector()
print("Dijkstra from A:", d); print("distance-vector rounds to converge:", rounds)
assert all(dv["A"][n] == d[n] for n in G) and d == {"A": 0, "B": 2, "C": 3, "D": 4, "E": 7}
''',
    exercises=[("Which link failure (B-C) changes A's cost to D, and to what?", '''
saved = G["B"].pop("C"), G["C"].pop("B"); print("A->D now", dijkstra("A")["D"])
''')], rubric=RUB,
    device_track="""Packet Tracer / IOS template (not executed in the authoring environment)
RIP:   router rip / version 2 / no auto-summary / network <connected-net> ...
OSPF:  router ospf 1 / router-id 1.1.1.1 / network <net> <wildcard> area 0
Verify: show ip route ; show ip protocols ; show ip ospf neighbor ; traceroute <dest>
Task: break one link and record convergence behaviour; compare with the model above.""")

lab(id="L24", chapter=12, title="IPv4 fragmentation/reassembly and IPv6 address tools", tool="Python", level="UG core",
    objectives=["Fragment a datagram with correct 8-byte-aligned offsets", "Reassemble and verify", "Compress and expand IPv6 addresses"],
    background="Fragment payloads (except the last) are multiples of 8 bytes; the offset field counts 8-byte units; MF=1 on all but the last fragment. Options, tunnels and offloads change real-world accounting.",
    procedure=["fragment(total_len, mtu) -> list of (offset_units, data_len, MF).", "Reassemble by sorting offsets and checking contiguity.", "Use ipaddress for IPv6 compressed/exploded forms."],
    code=r'''
import ipaddress
def fragment(total, mtu):
    data = total - 20; per = (mtu - 20) // 8 * 8; out = []; off = 0
    while off < data:
        #<<
        n = min(per, data - off); out.append((off // 8, n, int(off + n < data))); off += n
        #>>
    return out
def reassemble(frags, total):
    pos = 0
    for off, n, mf in sorted(frags):
        assert off * 8 == pos; pos += n
    return pos == total - 20
for total, mtu in [(4000, 1500), (3000, 576), (1500, 1280), (8000, 1000)]:
    fr = fragment(total, mtu); print(total, mtu, "->", fr); assert reassemble(fr, total) and fr[-1][2] == 0 and all(f[2] == 1 for f in fr[:-1])
a = ipaddress.IPv6Address("2001:0db8:0000:0000:0000:0000:0000:0001")
print(a.compressed, "|", a.exploded); assert a.compressed == "2001:db8::1"
print("subnets of /48 -> /64:", 2 ** (64 - 48))
''',
    exercises=[("How many fragments does a 4000-byte datagram need at MTU 1500, and what is the last offset?", 'f = fragment(4000, 1500); print(len(f), f[-1][0])')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 13
lab(id="L25", chapter=13, title="DNS cache and DHCP lease simulators", tool="Python + Packet Tracer (device track)", level="UG core",
    objectives=["Model TTL-based caching", "Model a DHCP pool with leases and renewals", "Link behaviour to the protocol timers"],
    background="A resolver serves cached answers until fetch time + TTL. DHCP assigns addresses from a pool for a lease time; T1 = 50 % (renew) and T2 = 87.5 % (rebind).",
    procedure=["Write Resolver.query(name, t) returning ('hit'|'miss').", "Write Pool.request(mac, t) with lease expiry and reuse of expired addresses.", "Run both scenarios and assert the counts."],
    code=r'''
class Resolver:
    def __init__(self, ttl): self.ttl, self.cache, self.upstream = ttl, {}, 0
    def query(self, name, t):
        #<<
        if name in self.cache and t < self.cache[name]: return "hit"
        self.upstream += 1; self.cache[name] = t + self.ttl; return "miss"
        #>>
r = Resolver(60)
res = [r.query("www.example.com", t) for t in (0, 10, 59, 60, 61, 130)]
print(res, "upstream queries:", r.upstream); assert res == ["miss", "hit", "hit", "miss", "hit", "miss"]
class Pool:
    def __init__(self, first, n, lease): self.free = [first + i for i in range(n)]; self.lease = lease; self.leases = {}
    def request(self, mac, t):
        if mac in self.leases and self.leases[mac][1] > t: self.leases[mac] = (self.leases[mac][0], t + self.lease); return self.leases[mac][0]   # renewal
        for m, (ip, exp) in list(self.leases.items()):
            if exp <= t: self.free.append(ip); del self.leases[m]
        if not self.free: return None
        ip = self.free.pop(0); self.leases[mac] = (ip, t + self.lease); return ip
p = Pool(10, 2, 100)
out = [p.request("m1", 0), p.request("m2", 5), p.request("m3", 10), p.request("m3", 120)]
print(out); assert out[2] is None and out[3] is not None
print("T1 =", 0.5 * 100, "s, T2 =", 0.875 * 100, "s for a 100 s lease")
''',
    exercises=[("What happens to a client that cannot renew by T2?", 'print("It broadcasts a DHCPREQUEST to any server (rebinding) and, if the lease expires, must stop using the address and restart discovery.")')], rubric=RUB,
    device_track="""Packet Tracer template (not executed in the authoring environment)
Server-PT > Services > DHCP: pool name LAN1, gateway, DNS server, start IP, mask, max users, ON.
PCs: IP Configuration > DHCP. Services > DNS: add A record www.lab.local -> server IP.
Verify: ipconfig /all ; ping www.lab.local ; Simulation mode: DHCP DORA and DNS packets.""")

lab(id="L26", chapter=13, title="HTTP client-server on localhost with status codes and a conditional GET", tool="Python http.server + Wireshark (device track)", level="UG core",
    objectives=["Serve 200, 404 and 304 responses", "Use ETag and If-None-Match", "Observe the effect of caching on bytes transferred"],
    background="A 304 Not Modified response has no body: the client's cached copy is still valid. 404 means the resource does not exist. All traffic stays on 127.0.0.1.",
    procedure=["Start a ThreadingHTTPServer on port 0 in a thread.", "GET /index, GET /missing, GET /index with If-None-Match.", "Assert the status codes and body sizes."],
    code=r'''
import threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
BODY = b"<html>CPE451 lab page</html>"; ETAG = '"v1"'
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        #<<
        if self.path != "/index":
            self.send_response(404); self.end_headers(); self.wfile.write(b"not found"); return
        if self.headers.get("If-None-Match") == ETAG:
            self.send_response(304); self.send_header("ETag", ETAG); self.end_headers(); return
        self.send_response(200); self.send_header("ETag", ETAG); self.send_header("Content-Length", str(len(BODY))); self.end_headers(); self.wfile.write(BODY)
        #>>
srv = ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def get(path, hdr=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers=hdr or {}), timeout=3); return r.status, len(r.read())
    except urllib.error.HTTPError as e: return e.code, len(e.read())
a, b, c = get("/index"), get("/missing"), get("/index", {"If-None-Match": ETAG})
print("GET /index ->", a, "| GET /missing ->", b, "| conditional GET ->", c)
assert a == (200, len(BODY)) and b[0] == 404 and c == (304, 0); srv.shutdown()
''',
    exercises=[("How many body bytes did the conditional GET save?", 'print(len(BODY))')], rubric=RUB,
    device_track="""Wireshark track (template): capture loopback with filter  tcp.port == <port> ; Follow > HTTP Stream; verify the ETag / If-None-Match headers and that the 304 response has no payload.""")

# ------------------------------------------------------------------------------------------ Chapter 14
lab(id="L27", chapter=14, title="M/M/1 queue simulation versus theory", tool="Python", level="PG extension",
    objectives=["Simulate a single-server queue with the Lindley recursion", "Compare mean waiting and system times with theory", "See delay explode as utilisation approaches 1"],
    background="For M/M/1: W = 1/(mu - lambda), Wq = rho/(mu - lambda), L = rho/(1 - rho). Lindley: W_{n+1} = max(0, W_n + S_n - A_{n+1}) gives the waiting time in queue.",
    procedure=["Generate exponential inter-arrival and service times with a seeded RNG.", "Apply the recursion for 200,000 customers.", "Compare with theory for rho = 0.5, 0.8, 0.9 (within 10 %; waiting times are strongly autocorrelated near rho = 0.9)."],
    code=r'''
import random
def mm1(lam, mu, n=200000, seed=4):
    rnd = random.Random(seed); w = 0.0; sw = ss = 0.0
    for _ in range(n):
        s = rnd.expovariate(mu); a = rnd.expovariate(lam)
        #<<
        sw += w; ss += s
        w = max(0.0, w + s - a)
        #>>
    return sw / n, ss / n
mu = 100.0
print(" rho   Wq sim (ms)  Wq theory   W sim (ms)  W theory")
for rho in (0.5, 0.8, 0.9):
    lam = rho * mu; wq, s = mm1(lam, mu); thq = rho / (mu - lam); th = 1 / (mu - lam)
    print(f"{rho:4.1f}  {wq*1e3:11.2f}  {thq*1e3:9.2f}  {(wq+s)*1e3:10.2f}  {th*1e3:8.2f}")
    assert abs(wq - thq) / thq < 0.10
''',
    exercises=[("By what factor does the mean waiting time grow from rho = 0.5 to 0.9?", 'print(round((0.9/(100-90)) / (0.5/(100-50)), 1), "x")')], rubric=RUB)

lab(id="L28", chapter=14, title="Measurement statistics: loss, jitter, percentiles and confidence intervals", tool="Python", level="UG core",
    objectives=["Summarise a synthetic ping series", "Define jitter explicitly", "Report a 95 % confidence interval and its limits"],
    background="Jitter here = mean absolute difference between consecutive successful RTTs. A normal-approximation 95 % interval uses z = 1.96; a t-value is wider for small samples. Synthetic data cannot support claims about a real network.",
    procedure=["Generate 200 RTTs (seeded) with 3 % loss.", "Compute loss, mean, median, 95th percentile, jitter.", "Compute the CI half-width for the mean."],
    code=r'''
import random, statistics, math
rnd = random.Random(21)
rtts = [None if rnd.random() < 0.03 else round(max(1.0, rnd.gauss(30, 4)), 1) for _ in range(200)]
ok = [x for x in rtts if x is not None]
def stats(ok):
    #<<
    s = sorted(ok); p95 = s[int(0.95 * len(s)) - 1]
    jit = sum(abs(a - b) for a, b in zip(ok, ok[1:])) / (len(ok) - 1)
    hw = 1.96 * statistics.stdev(ok) / math.sqrt(len(ok))
    return statistics.mean(ok), statistics.median(ok), p95, jit, hw
    #>>
m, med, p95, jit, hw = stats(ok)
print(f"loss {(len(rtts)-len(ok))/len(rtts)*100:.1f} %  mean {m:.2f}  median {med:.2f}  p95 {p95:.1f}  jitter {jit:.2f}  95% CI {m-hw:.2f}..{m+hw:.2f} ms")
assert 20 < m < 40 and jit > 0 and hw < 2
''',
    exercises=[("Why is the median often reported beside the mean for RTT data?", 'print("RTT distributions are right-skewed; occasional large delays pull the mean up while the median stays robust.")')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 15
lab(id="L29", chapter=15, title="Capstone: parameterised LAN design generator", tool="Python + Packet Tracer (device track)", level="UG core",
    objectives=["Turn user parameters (clients, switches, servers, printers) into an addressing plan", "Produce a bill of materials, ACL and security notes", "Validate the design automatically"],
    background="The course project is a basic LAN or client-server network with protocol and security documentation. This generator allocates VLSM subnets per VLAN, counts switch ports with 20 % spare, and emits a design record that can be checked for overlaps and gateways.",
    procedure=["Define VLANs: users, servers, printers, management with host counts and 20 % growth.", "Allocate largest-first from 10.30.0.0/22.", "Compute switches = ceil(ports/24); write ACL lines; run validate()."],
    code=r'''
import math, ipaddress
def design(clients, servers, printers, parent="10.30.0.0/22", port_size=24):
    vlans = {"USERS": clients, "SERVERS": servers, "PRINTERS": printers, "MGMT": 10}
    par = ipaddress.ip_network(parent); cur = int(par.network_address); plan = {}
    for name, n in sorted(vlans.items(), key=lambda t: -t[1]):
        #<<
        need = math.ceil(n * 1.2) + 1                      # +1 for the gateway
        p = next(p for p in range(30, 0, -1) if 2 ** (32 - p) - 2 >= need)
        net = ipaddress.ip_network((cur, p)); plan[name] = net; cur += net.num_addresses
        #>>
    ports = math.ceil(1.2 * (clients + servers + printers)) + 2
    return {"plan": plan, "switches": math.ceil(ports / port_size), "ports": ports, "parent": par}
def validate(d):
    nets = list(d["plan"].values())
    assert all(n.subnet_of(d["parent"]) for n in nets), "outside parent"
    assert all(not a.overlaps(b) for i, a in enumerate(nets) for b in nets[i + 1:]), "overlap"
    return True
d = design(clients=120, servers=6, printers=4)
for v, n in d["plan"].items(): print(f"VLAN {v:9s} {str(n):16s} gw {n.network_address + 1}  usable {n.num_addresses - 2}")
print(f"ports needed {d['ports']} -> {d['switches']} x 24-port switches"); assert validate(d)
acl = [f"permit tcp {d['plan']['USERS']} {d['plan']['SERVERS']} eq 443", f"deny ip {d['plan']['USERS']} {d['plan']['MGMT']}", "permit ip any any"]
print("\n".join(acl))
''',
    exercises=[("Does the design still fit in the /22 parent with 400 clients?", '''
try:
    d2 = design(400, 10, 8); print("fits:", validate(d2), {k: str(v) for k, v in d2["plan"].items()})
except Exception as e: print("does not fit:", type(e).__name__, e)
''')], rubric=[("Working generator and validation", 4), ("Addressing plan correctness", 3), ("Security/ACL documentation", 2), ("Report quality", 1)],
    device_track="""Packet Tracer template (not executed in the authoring environment)
Build: core switch + access switches per VLAN, 1 router (router-on-a-stick), server rack, printers, AP.
Switch:  vlan 10 / name USERS ... ; interface range f0/1-24 / switchport mode access / switchport access vlan 10
Router:  interface g0/0.10 / encapsulation dot1Q 10 / ip address <gw> <mask>
Verify:  show vlan brief ; show ip route ; ping across VLANs ; test the ACL with a denied and a permitted flow.""")

lab(id="L30", chapter=15, title="Troubleshooting engine: find the misconfiguration", tool="Python", level="UG core",
    objectives=["Automate the layered troubleshooting checks", "Detect gateway-outside-subnet, host-on-reserved-address, duplicate IP and overlapping subnets", "Explain each finding"],
    background="Systematic troubleshooting works up the layers: stack, local link/addressing, routing, name resolution, application. Many faults are visible from configuration alone.",
    procedure=["Represent each host as (name, ip/prefix, gateway).", "Write checks for the four faults.", "Run on seven scenarios and assert the expected finding."],
    code=r'''
import ipaddress
def diagnose(hosts):
    f = []
    ips = {}
    for n, cidr, gw in hosts:
        i = ipaddress.ip_interface(cidr)
        #<<
        if ipaddress.ip_address(gw) not in i.network or ipaddress.ip_address(gw) in (i.network.network_address, i.network.broadcast_address):
            f.append(f"{n}: gateway {gw} is not a usable address in {i.network}")
        if i.ip in (i.network.network_address, i.network.broadcast_address):
            f.append(f"{n}: host address {i.ip} is the network/broadcast address of {i.network}")
        if i.ip in ips: f.append(f"{n}: duplicate IP {i.ip} (also {ips[i.ip]})")
        ips[i.ip] = n
        #>>
    nets = {}
    for n, cidr, gw in hosts:
        net = ipaddress.ip_interface(cidr).network
        for m, other in nets.items():
            if net != other and net.overlaps(other): f.append(f"{n} and {m}: overlapping but different subnets {net} / {other}")
        nets[n] = net
    return f or ["no configuration fault found"]
cases = [
    ([("pc1", "192.168.1.10/24", "192.168.1.1")], "no configuration fault"),
    ([("pc1", "192.168.1.130/26", "192.168.1.1")], "not a usable"),
    ([("pc1", "192.168.1.10/24", "192.168.1.1"), ("pc2", "192.168.1.10/24", "192.168.1.1")], "duplicate IP"),
    ([("pc1", "192.168.1.10/24", "192.168.1.1"), ("pc2", "192.168.1.70/26", "192.168.1.65")], "overlapping"),
    ([("pc1", "10.0.0.5/30", "10.0.0.3")], "not a usable"),
    ([("pc1", "10.0.0.5/30", "10.0.0.6")], "no configuration fault"),
    ([("pc1", "192.168.80.63/26", "192.168.80.1")], "network/broadcast address"),
]
for hosts, expect in cases:
    out = diagnose(hosts); print(out); assert expect in " ".join(out)
''',
    exercises=[("A host pings 127.0.0.1 and its gateway successfully but cannot ping 8.8.8.8. Which layer-3 check is next?", 'print("Check the gateway route/NAT and upstream link: local delivery works, so the fault is beyond the first hop.")')], rubric=RUB)
