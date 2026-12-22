"""NetLab: 500 design projects, the 50 hands-on simulations (checked against textbook values), and the account system."""
import os, sys, math, struct, zlib, ipaddress, tempfile, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
tmp = tempfile.mkdtemp(); os.environ["NETLAB_DB"] = os.path.join(tmp, "users.db")
import fake_st; st = fake_st.install()
import matplotlib.pyplot as plt, networkx as nx
fails = []
def ok(label, cond):
    if not cond: fails.append(label)

# ------------------------------------------------------------------ 500 projects
from netlab.projects import PROJECTS, SECTORS, VARIANT_LABELS
from netlab.design import ip_plan, build_graph, validate, gen_router, gen_switch, gen_server, build_doc, capacity
from netlab.icons import draw_graph
ok("500 unique projects", len(PROJECTS) == 500 and len({p["name"] for p in PROJECTS}) == 500 and [p["id"] for p in PROJECTS] == list(range(1, 501)))
ok("sectors/variants", len(SECTORS) == 11 and len(VARIANT_LABELS) == 10)
bad = []
for p in PROJECTS:
    d = dict(p); d.update(name=p["name"], ports=24, base="10.10.0.0/16", mbps=5, wan="DHCP (ISP)")
    try:
        df = ip_plan(d); nets = [ipaddress.ip_network(x) for x in df["Subnet"]]
        if any(a.overlaps(b) for i, a in enumerate(nets) for b in nets[i + 1:]): bad.append((p["id"], "overlap"))
        need, have, _, _ = capacity(d)
        if need > have: bad.append((p["id"], "ports"))
        G, _ = build_graph(d); gen_router(d, df); gen_switch(d, df); gen_server(d, df); build_doc(d, df, validate(d, df))
        if p["id"] % 50 == 1: plt.close(draw_graph(G, {}))
    except Exception as e: bad.append((p["id"], repr(e)[:60]))
ok(f"all 500 designs build ({bad[:3]})", not bad)

# ------------------------------------------------------------------ hands-on engines vs textbook values
from netlab import handson as H
ok("fragments E4.7", H.fragments(4000, 1500) == [(0, 1480, 1500, 1), (185, 1480, 1500, 1), (370, 1020, 1040, 0)])
d, pr = H.dijkstra([("A", "B", 2), ("B", "D", 2), ("A", "C", 1), ("C", "D", 5)], "A"); ok("dijkstra E10.6", d["D"] == 4 and H._path(pr, "D") == "A -> B -> D")
ok("checksum 6.5", (~H._fold([0x1234, 0xF234])) & 0xFFFF == 0xFB96)
f = b"abcdef"; ok("FCS residue", zlib.crc32(f + struct.pack("<I", zlib.crc32(f) & 0xFFFFFFFF)) & 0xFFFFFFFF == 0x2144DF1C)
ok("vlsm 9.2", [r[2] for r in H.vlsm([("a", 60), ("b", 30), ("c", 12)], "192.168.60.0/24")] == ["192.168.60.0/26", "192.168.60.64/27", "192.168.60.96/28"])
ok("vlsm E9.7", [r[2] for r in H.vlsm([("a", 90), ("b", 40), ("c", 20)], "192.168.80.0/24")] == ["192.168.80.0/25", "192.168.80.128/26", "192.168.80.192/27"])
ok("udp checksum verifies", H.inet_checksum(ipaddress.IPv4Address("1.1.1.1").packed + ipaddress.IPv4Address("2.2.2.2").packed + struct.pack("!BBH", 0, 17, 13) + struct.pack("!HHHH", 5, 6, 13, H.udp_checksum("1.1.1.1", "2.2.2.2", 5, 6, b"hello")) + b"hello") == 0)
ed = [("A", "B", 1), ("B", "C", 1), ("C", "D", 1)]
dist, nh, h0 = H.rip_rounds(ed, True); ok("rip baseline", dist["A"]["D"] == 3)
_, _, nosh = H.rip_rounds(ed, False, failed=("C", "D"), state=(dist, nh)); _, _, withsh = H.rip_rounds(ed, True, failed=("C", "D"), state=(dist, nh))
ok("rip count-to-infinity slower without split horizon", len(nosh) > len(withsh) and len(nosh) >= 15)
root, cost, blocked, _ = H.stp(nx.Graph([("SW1", "SW2"), ("SW2", "SW3"), ("SW1", "SW3")]), {"SW1": 4096}); ok("stp root + one blocked link", root == "SW1" and len(blocked) == 1)
ok("slow start", [r[1] for r in H.slow_start(12, 16, {8})] == [1, 2, 4, 8, 16, 17, 18, 19, 20, 1, 2, 4])
l1, t1, dup1 = H.stop_and_wait(5, 0, 0, 1); ok("stop-and-wait lossless", t1 == 5 and dup1 == 0)
ok("SR no worse than GBN", H.window_arq(40, 4, .2, "Selective Repeat", 3)[1] <= H.window_arq(40, 4, .2, "Go-Back-N", 3)[1])
code, hdr, body = H.http_demo("GET", "/courses"); ok("live HTTP server", code == 200 and b"CPE451" in body); ok("HTTP 404", H.http_demo("GET", "/nope")[0] == 404)
ok("first-match + implicit deny", H.eval_rules([("permit", "tcp", "10.0.0.0/8", "0.0.0.0/0", "443")], dict(proto="tcp", src="10.1.1.1", dst="8.8.8.8", dport=443)) == ("permit", 1)
   and H.eval_rules([("permit", "tcp", "10.0.0.0/8", "0.0.0.0/0", "443")], dict(proto="udp", src="10.1.1.1", dst="8.8.8.8", dport=53)) == ("deny", 0))
ok("50 projects mapped to real labs", sum(len(v) for v in H.CATEGORIES.values()) == 50 and len(H.RUN) == 50 and set(H.PROJECT_LAB) == {p.split()[0] for v in H.CATEGORIES.values() for p in v})
import labs as L
ok("every project lab exists", all(L.get_lab(v) for v in H.PROJECT_LAB.values()))
errs = []
for cat, projs in H.CATEGORIES.items():
    for p in projs:
        for press in (False, True):
            st.sidebar.press = press; st.press = press
            try: H.run_project(p.split()[0], dict(H.DEFAULT_PARAMS), 451)
            except Exception as e: errs.append((p, repr(e)[:70]))
ok(f"all 50 hands-on projects run ({errs[:2]})", not errs)

# ------------------------------------------------------------------ accounts
import netlab.auth as A
A.init_db()
ok("db path honours NETLAB_DB", A.DB_PATH == os.environ["NETLAB_DB"])
adm, msg = A.authenticate("admin", A.DEFAULT_ADMIN_PW); ok("default admin exists, must change password", bool(adm) and adm["is_admin"] == 1 and adm["must_change"] == 1)
ok("weak password rejected", not A.register_user("Ann Lee", "a@x.com", "annl", "RSU", "Student", "weak", "weak")[0])
ok("role limited to Student/Other at sign-up", not A.register_user("Ann Lee", "a@x.com", "annl", "RSU", "Lecturer / Instructor", "Strong123", "Strong123")[0])
ok("student sign-up", A.register_user("Ann Lee", "a@x.com", "annl", "RSU", "Student", "Strong123", "Strong123")[0]); ok("duplicate refused", not A.register_user("Ann Lee", "a@x.com", "annl", "RSU", "Student", "Strong123", "Strong123")[0])
ann = A.authenticate("annl", "Strong123")[0]; ok("login by username and email", bool(ann) and bool(A.authenticate("A@X.com", "Strong123")[0]))
ok("non-admin cannot change roles", not A.set_user_role(ann["id"], "annl", "Researcher")[0]); ok("admin can change roles", A.set_user_role(adm["id"], "annl", "Lecturer / Instructor")[0] and A._q("SELECT role FROM users WHERE username='annl'", fetch="one")["role"] == "Lecturer / Instructor")
ok("unknown role refused", not A.set_user_role(adm["id"], "annl", "Superuser")[0])
for _ in range(5): A.authenticate("annl", "wrong")
ok("lockout after 5 failures", "locked" in A.authenticate("annl", "Strong123")[1].lower() or "too many" in A.authenticate("annl", "Strong123")[1].lower())
ok("pbkdf2 hash, no plaintext", "Strong123" not in str(A._q("SELECT * FROM users", fetch="all")[0].keys()) and len(A._q("SELECT pw_hash FROM users WHERE username='annl'", fetch="one")["pw_hash"]) == 64)
print("NetLab: %d projects, %d hands-on projects, account system" % (len(PROJECTS), len(H.RUN)))
if fails: print("FAILED:", *fails, sep="\n  "); sys.exit(1)
print("PASS: 500 designs, 50 hands-on simulations (textbook-checked), accounts and roles")
