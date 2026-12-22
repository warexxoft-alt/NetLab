"""
Labs L31-L36: the six laboratory exercises of the CPE451 Complete Teaching Package (its LAB_GUIDE L1-L6), integrated.

Each lab keeps the package's own procedure, expected behaviour, fault exercise and evidence requirement VERBATIM
(read from package/LAB_GUIDE.md) and adds a Python task that can really be run here:
a static verification of the supplied configuration templates (config_lint.py) or, for L36, a re-derivation of the
package's executed teaching models.  Native Packet Tracer / GNS3 / IOS evidence still has to come from the student:
nothing here executes IOS.
"""
import os
import re

from labs_core import PKG_DIR, lab

GUIDE = open(os.path.join(PKG_DIR, "LAB_GUIDE.md"), encoding="utf-8").read()


def guide_section(tag: str) -> str:
    m = re.search(rf"^## {tag} .*?(?=^## |\Z)", GUIDE, re.S | re.M)
    return m.group(0).strip()


def guide_intro() -> str:
    return GUIDE.split("## L1 ")[0].strip()


def native_record() -> str:
    return GUIDE[GUIDE.index("## Native capture record"):].strip()


SCOPE = ("Static inspection of the templates only (config_lint.py). It does not execute IOS, Packet Tracer or GNS3; "
         "native evidence must be captured by the student as the guide requires.")
RUB = [("Static verification code and results (this platform)", 3), ("Native simulator evidence recorded in the capture table (supplied by the student)", 4),
       ("Fault exercise: symptom isolated and explained from evidence", 2), ("Report clarity and honest scope statement", 1)]

# ------------------------------------------------------------------------------------------------ L31 (package L1)
lab(id="L31", chapter=8, package_id="L1", source="package", title="VLANs and router-on-a-stick (device lab + static verification)", tool="Packet Tracer/GNS3 (device track) + Python", level="UG core",
    configs=["access_vlans.cfg", "trunk_switch.cfg", "router_on_a_stick.cfg"],
    objectives=["Build VLAN access ports, a trunk and a router sub-interface per VLAN", "Verify the templates are internally consistent before applying them", "Isolate the 'VLAN missing from trunk' fault from link, VLAN and trunk evidence"],
    background="Router-on-a-stick uses one trunk from the switch to a router interface that carries one dot1Q sub-interface per VLAN. The templates give each VLAN the addresses 192.168.V.1/24 and 2001:db8:451:V::1/64. " + SCOPE,
    procedure=["Read the package procedure (below) and record device models and interface names.", "Run the static verification: the trunk must carry every access VLAN and every router dot1Q ID.", "Apply the templates in your simulator and capture the evidence in the native capture table.", "Repeat with the fault copy (VLAN 20 removed from the trunk) and explain the symptom from link, VLAN and trunk output."],
    code=r'''
import config_lint as cl
sw = cl.parse(cl.read_cfg("trunk_switch")); rt = cl.parse(cl.read_cfg("router_on_a_stick"))
def vlan_findings(sw, rt):
    f = []
    #<<
    trunk = next(i for i in sw["interfaces"].values() if i["mode"] == "trunk")
    allowed = set(trunk["trunk"])
    for n, i in sw["interfaces"].items():
        if i["mode"] == "access" and i["access"] not in allowed:
            f.append(f"{n}: VLAN {i['access']} missing from trunk allowed list {sorted(allowed)}")
    for n, i in rt["interfaces"].items():
        if i["dot1q"] is not None and i["dot1q"] not in allowed:
            f.append(f"router {n}: dot1Q {i['dot1q']} not carried by the trunk")
    #>>
    return f
base = vlan_findings(sw, rt)
print("baseline findings:", base or "none")
fault = cl.parse(cl.read_cfg("trunk_switch").replace("allowed vlan 10,20,30", "allowed vlan 10,30"))
ff = vlan_findings(fault, rt)
print("fault copy (VLAN 20 removed from trunk):"); [print("  ", x) for x in ff]
assert base == [] and len(ff) == 2 and all("20" in x for x in ff)
print("dual-stack addressing findings:", cl.check_dual_stack(rt) or "none")
av = cl.parse(cl.read_cfg("access_vlans"))
print("VLAN 20 name in access_vlans.cfg:", av["vlans"].get(20), "| in trunk_switch.cfg:", sw["vlans"].get(20))
if av["vlans"].get(20) != sw["vlans"].get(20):
    print("Observation: the two templates name VLAN 20 differently - choose one name before building your topology.")
print("SCOPE: static inspection only; nothing here ran on IOS, Packet Tracer or GNS3.")
''',
    exercises=[("Which two findings does the fault copy produce, and what symptom would a VLAN 20 host see?", '''
for x in ff: print(x)
print("Symptom: VLAN 20 frames are not carried to the router, so hosts in VLAN 20 cannot reach their gateway or other VLANs while VLAN 10/30 still work.")
'''), ("Does check_dual_stack accept the IPv6 gateway for VLAN 10?", 'print(not any("10" in x for x in cl.check_dual_stack(rt)))')],
    rubric=RUB, device_track=guide_section("L1"))

# ------------------------------------------------------------------------------------------------ L32 (package L2)
lab(id="L32", chapter=10, package_id="L2", source="package", title="Static routing and return paths (device lab + forwarding model)", tool="Packet Tracer/GNS3 (device track) + Python", level="UG core",
    configs=["R1_baseline.cfg", "R2_baseline.cfg", "R3_baseline.cfg", "R1_static.cfg", "R2_static.cfg", "R3_static.cfg"],
    objectives=["Configure static routes using next-hop addresses inside connected subnets", "Explain why a forward route alone is insufficient", "Predict reachability with a hop-by-hop longest-prefix model"],
    background="A packet only returns if every router on the reverse path also has a route. The model forwards hop by hop using each router's connected and static routes only. " + SCOPE,
    procedure=["Run the model on the baseline + static templates for PC-A -> PC-B and PC-B -> PC-A.", "Delete R3's route to 192.168.10.0/24 in a copy and rerun both directions.", "Apply the templates in your simulator and compare router and endpoint tests with the model.", "Record native evidence for the intact and fault copies."],
    code=r'''
import ipaddress, config_lint as cl
def topo(method, drop=None):
    t = {}
    for r in ("R1", "R2", "R3"):
        text = cl.read_cfg(f"{r}_baseline") + "\n" + cl.read_cfg(f"{r}_{method}")
        if drop:
            text = "\n".join(l for l in text.splitlines() if not (r == drop[0] and drop[1] in l))
        t[r] = cl.parse(text); t[r]["hostname"] = r
    return t
def can_reach(t, start, dst):
    owner = {cl.iface_net(i).ip: r for r, c in t.items() for i in c["interfaces"].values() if i["ip4"]}
    dst = ipaddress.ip_address(dst); cur = start
    for _ in range(8):
        #<<
        routes = [e for e in cl.build_fib(t[cur]) if dst in e[0]]
        if not routes: return False
        net, kind, target = max(routes, key=lambda e: e[0].prefixlen)
        if kind == "connected": return True
        cur = owner.get(ipaddress.ip_address(target))
        if cur is None: return False
        #>>
    return False
ok = topo("static")
print("static templates clean:", cl.check_static(ok) or "no findings")
print("PC-A -> PC-B:", can_reach(ok, "R1", "192.168.30.10"), "| PC-B -> PC-A:", can_reach(ok, "R3", "192.168.10.10"))
bad = topo("static", drop=("R3", "ip route 192.168.10.0"))
print("fault copy (R3 return route deleted): PC-A -> PC-B:", can_reach(bad, "R1", "192.168.30.10"), "| PC-B -> PC-A:", can_reach(bad, "R3", "192.168.10.10"))
assert can_reach(ok, "R1", "192.168.30.10") and can_reach(ok, "R3", "192.168.10.10")
assert can_reach(bad, "R1", "192.168.30.10") and not can_reach(bad, "R3", "192.168.10.10")
assert can_reach(ok, "R1", "192.168.30.10") == cl.trace(ok, "R1", "192.168.30.10")[0]
print("SCOPE: hop-by-hop longest-prefix model of the templates; not IOS.")
''',
    exercises=[("Where does the reverse packet stop in the fault copy?", 'print(cl.trace(bad, "R3", "192.168.10.10")[1])'),
               ("How many static routes do the three templates define in total?", 'print(sum(len(c["static"]) for c in ok.values()))')],
    rubric=RUB, device_track=guide_section("L2"))

# ------------------------------------------------------------------------------------------------ L33 (package L3)
lab(id="L33", chapter=10, package_id="L3", source="package", title="RIPv2 comparison (device lab + configuration inference)", tool="Packet Tracer/GNS3 (device track) + Python", level="UG core",
    configs=["R1_baseline.cfg", "R2_baseline.cfg", "R3_baseline.cfg", "R1_rip.cfg", "R2_rip.cfg", "R3_rip.cfg"],
    objectives=["Configure RIP version 2 with no auto-summary and passive LAN interfaces", "Infer from configuration which links can exchange routes", "Compare hop-count RIP with static routing"],
    background="RIP uses hop count, 16 means unreachable, and network statements are classful. A passive interface advertises but does not send updates, so a passive TRANSIT interface blocks route exchange on that link. The model reads configuration only: it has no timers, packets or convergence time. " + SCOPE,
    procedure=["Confirm no static routes remain (they would mask RIP).", "Run the inference on the RIP templates and then on a copy with a transit interface made passive.", "Apply in your simulator, wait for actual learning (do not invent convergence times) and capture show ip protocols / show ip route.", "Write the protocol comparison required by the guide."],
    code=r'''
import ipaddress, config_lint as cl
def topo(method, mutate=None):
    t = {}
    for r in ("R1", "R2", "R3"):
        text = cl.read_cfg(f"{r}_baseline") + "\n" + cl.read_cfg(f"{r}_{method}")
        if mutate: text = mutate(r, text)
        t[r] = cl.parse(text); t[r]["hostname"] = r
    return t
def classful(n):
    #<<
    first = int(n.split(".")[0])
    return ipaddress.ip_network(f"{n}/{8 if first < 128 else 16 if first < 192 else 24}", strict=False)
    #>>
t = topo("rip")
assert all(not c["static"] for c in t.values())                    # step 1: no static route may mask RIP
for r, c in t.items():
    print(r, "version", c["rip"]["version"], "auto-summary", c["rip"]["auto_summary"], "networks", [str(classful(n)) for n in c["rip"]["networks"]], "passive", c["rip"]["passive"], "findings", cl.check_rip(c, r) or "none")
links = {(a, b) for a, b, _ in cl.adjacencies(t, "rip")}
print("links that can exchange RIP updates:", sorted(links)); assert links == {("R1", "R2"), ("R2", "R3")}
mut = lambda r, text: text.replace(" passive-interface GigabitEthernet0/0\n", " passive-interface GigabitEthernet0/0\n passive-interface GigabitEthernet0/1\n") if r == "R1" else text
links2 = {(a, b) for a, b, _ in cl.adjacencies(topo("rip", mut), "rip")}
print("fault copy (R1 transit made passive):", sorted(links2)); assert links2 == {("R2", "R3")}
print("RIP facts: metric = hop count; 16 = unreachable; version 2 carries masks. Hop distances here:  LAN10 -> LAN30 crosses 2 transit links")
print("SCOPE: configuration inference only; no timers, packets or measured convergence.")
''',
    exercises=[("Which RIP network statements cover the transit interfaces on R2?", 'print([str(classful(n)) for n in t["R2"]["rip"]["networks"]])'),
               ("Why must static routes be removed before the RIP test?", 'print("A static route has a lower administrative distance than RIP and would hide whether RIP learned the route.")')],
    rubric=RUB, device_track=guide_section("L3"))

# ------------------------------------------------------------------------------------------------ L34 (package L4)
lab(id="L34", chapter=10, package_id="L4", source="package", title="Single-area OSPF (device lab + adjacency inference)", tool="Packet Tracer/GNS3 (device track) + Python", level="UG core",
    configs=["R1_baseline.cfg", "R2_baseline.cfg", "R3_baseline.cfg", "R1_ospf.cfg", "R2_ospf.cfg", "R3_ospf.cfg"],
    objectives=["Write precise wildcard-mask network statements", "Predict which transit links can form adjacencies", "Explain a missing adjacency from an area mismatch"],
    background="OSPF neighbours must share subnet and area, use unique router IDs, and neither side may be passive on the link. A /30 uses wildcard 0.0.0.3. The model judges configuration only; exact neighbour state and cost depend on the device. " + SCOPE,
    procedure=["Run the checks on the templates: wildcards, router IDs and neighbour inference.", "Mismatch the area on one transit end in a copy and observe the lost adjacency.", "Apply in a simulator; capture neighbour table, passive interfaces and O routes.", "Optionally design a redundant link, specifying every address and cost."],
    code=r'''
import ipaddress, config_lint as cl
def wildcard_to_prefix(w):
    #<<
    n = int(ipaddress.ip_address(w))
    if n & (n + 1): return None                    # not a contiguous host mask
    return 32 - n.bit_length()
    #>>
assert wildcard_to_prefix("0.0.0.3") == 30 and wildcard_to_prefix("0.0.0.255") == 24 and wildcard_to_prefix("0.0.0.5") is None
assert all(wildcard_to_prefix(w) == cl.wildcard_to_prefix(w) for w in ("0.0.0.3", "0.0.0.0", "0.0.0.255", "0.0.255.255", "0.0.0.7"))
def topo(text_for):
    t = {}
    for r in ("R1", "R2", "R3"):
        t[r] = cl.parse(cl.read_cfg(f"{r}_baseline") + "\n" + text_for(r)); t[r]["hostname"] = r
    return t
t = topo(lambda r: cl.read_cfg(f"{r}_ospf"))
for r, c in t.items():
    print(r, "router-id", c["ospf"]["router_id"], "areas", sorted({a for _, _, a in c["ospf"]["networks"]}), "passive", c["ospf"]["passive"], "findings", cl.check_ospf(c, r) or "none")
print("unique router IDs:", not cl.check_unique_router_ids(t))
adj = {(a, b) for a, b, _ in cl.adjacencies(t, "ospf")}; print("neighbour pairs that can form:", sorted(adj)); assert adj == {("R1", "R2"), ("R2", "R3")}
bad = topo(lambda r: cl.read_cfg(f"{r}_ospf").replace("area 0", "area 1") if r == "R3" else cl.read_cfg(f"{r}_ospf"))
adj2 = {(a, b) for a, b, _ in cl.adjacencies(bad, "ospf")}
print("fault copy (R3 in area 1):", sorted(adj2), "| finding:", [x for x in cl.check_ospf(bad["R3"], "R3")][:1]); assert adj2 == {("R1", "R2")}
print("SCOPE: configuration inference; costs and neighbour states come from the actual device.")
''',
    exercises=[("What wildcard mask matches a /27 and a /29?", 'print([ "0.0.0.%d" % (2 ** (32 - p) - 1) for p in (27, 29)])'),
               ("Why are R1's and R3's LAN interfaces passive but still advertised?", 'print("Passive interfaces send no hellos (no neighbours on a host LAN) but the connected network is still included in the router LSA.")')],
    rubric=RUB, device_track=guide_section("L4"))

# ------------------------------------------------------------------------------------------------ L35 (package L5)
lab(id="L35", chapter=9, package_id="L5", source="package", title="DHCP and dual-stack access policy (device lab + policy model)", tool="Packet Tracer/GNS3 (device track) + Python", level="UG core",
    configs=["router_on_a_stick.cfg", "management_policy_ipv4.cfg", "management_policy_ipv6.cfg"],
    objectives=["Check a DHCP pool against its sub-interface and excluded range", "Evaluate an access list for IPv4 and IPv6 intent", "Demonstrate that an IPv4-only filter leaves IPv6 open"],
    background="Subnet ACLs are evaluated first-match with an implicit deny; an IPv4 list never constrains IPv6, and IPv6 ND must stay permitted. The lab's DHCP pool deliberately has no DNS option, which is a design choice, not proof of name resolution. The guide labels this lab chapter 9 (IPv6); DHCP itself is taught in chapter 10. " + SCOPE,
    procedure=["Run the DHCP and policy checks.", "Evaluate the flow matrix with both lists attached and with IPv4 only.", "Apply in a simulator where syntax is supported; record unsupported syntax rather than inventing output.", "Keep a management path and treat router-local hardening separately."],
    code=r'''
import config_lint as cl
rt = cl.parse(cl.read_cfg("router_on_a_stick"))
print("DHCP findings:"); [print("  ", x) for x in cl.check_dhcp(rt)]
assert not [x for x in cl.check_dhcp(rt) if "dns-server" not in x]
p4, p6 = cl.parse(cl.read_cfg("management_policy_ipv4")), cl.parse(cl.read_cfg("management_policy_ipv6"))
def v4_verdict(rules, src, dst):
    import ipaddress
    s, d = ipaddress.ip_address(src), ipaddress.ip_address(dst)
    for r in rules:
        w = r.split()
        #<<
        act, tok = w[0], w[2:]
        def hit(tokens, ip):
            if tokens[0] == "any": return True, tokens[1:]
            return ip in ipaddress.ip_network(f"{tokens[0]}/{cl.wildcard_to_prefix(tokens[1])}", strict=False), tokens[2:]
        a, tok = hit(tok, s); b, _ = hit(tok, d)
        if a and b: return act
        #>>
    return "deny"
rules4 = p4["acls"]["STUDENT-IN"]["rules"]
assert v4_verdict(rules4, "192.168.10.10", "192.168.30.10") == "deny" and v4_verdict(rules4, "192.168.10.10", "192.168.20.10") == "permit"
flows = [(4, "192.168.10.10", "192.168.30.10"), (4, "192.168.10.10", "192.168.20.10"), (6, "2001:db8:451:10::10", "2001:db8:451:30::10"), (6, "2001:db8:451:10::10", "2001:db8:451:20::10")]
print("both lists attached:"); both = cl.policy_matrix(p4, p6, flows); [print("  ", x) for x in both]
print("IPv4 list only (the fault copy):"); gap = cl.policy_matrix(p4, None, flows); [print("  ", x) for x in gap]
assert [v for *_, v in both] == ["deny", "permit", "deny", "permit"] and gap[2][3].startswith("permit")
print("ND permitted in IPv6 list:", any("nd-ns" in r for r in p6["acls"]["STUDENT6-IN"]["rules"]))
print("SCOPE: intent evaluation of the supplied text; it does not prove device syntax acceptance.")
''',
    exercises=[("Which flow leaks when the IPv6 list is omitted?", 'print([f[1:3] for f, g in zip(flows, gap) if g[3].startswith("permit") and f[0] == 6 and f[2].startswith("2001:db8:451:30")])'),
               ("Is the absence of a DNS option evidence that DNS works?", 'print("No: it is an isolated-exercise design choice. Name resolution must be tested separately against a real resolver.")')],
    rubric=RUB, device_track=guide_section("L5"))

# ------------------------------------------------------------------------------------------------ L36 (package L6)
lab(id="L36", chapter=15, package_id="L6", source="package", title="Executed teaching models: reproduce the package's case analyses", tool="Python (package scripts)", level="PG extension",
    configs=[],
    objectives=["Regenerate the 15 datasets and case results with the package's scripts", "Re-derive the shortest path and the failed-edge path independently", "State the model scope explicitly (graph costs are not measured time)"],
    background="The package's scripts use static undirected non-negative costs and synchronous distance-vector rounds. They are teaching models, not RIP/OSPF execution; the rendered report PNGs are output records, not simulator screenshots. The scripts are run here in a scratch copy so the originals are never modified.",
    procedure=["Run generate_data.py, analyse_cases.py and validate_package.py from a copy of the package root.", "Implement your own shortest path over ch10_edges.csv and compare with case_results.json.", "Remove the R2-R4 edge and explain the new path (R1-R3-R4, cost 6).", "Change one edge cost in a copy and explain the new path; keep the original dataset."],
    code=r'''
import csv, heapq, json, os, shutil, subprocess, sys, tempfile
tmp = tempfile.mkdtemp(); work = os.path.join(tmp, "pkg"); shutil.copytree(PKG, work)       # scratch copy: originals untouched
for script in ("generate_data.py", "analyse_cases.py", "validate_package.py"):
    p = subprocess.run([sys.executable, os.path.join("scripts", script)], cwd=work, capture_output=True, text=True, timeout=120)
    print(f"{script:22s} exit {p.returncode}  {p.stdout.strip().splitlines()[-1] if p.stdout.strip() else ''}")
    assert p.returncode == 0, p.stderr
res = json.load(open(os.path.join(work, "case_results.json")))
edges = [(r["source"], r["target"], int(r["cost"])) for r in csv.DictReader(open(os.path.join(work, "datasets", "ch10_edges.csv"))) if int(r["active"])]
def shortest(edges, src, dst):
    adj = {}
    for a, b, c in edges: adj.setdefault(a, []).append((b, c)); adj.setdefault(b, []).append((a, c))
    dist, prev, pq = {src: 0}, {}, [(0, src)]
    while pq:
        #<<
        d, u = heapq.heappop(pq)
        if d > dist.get(u, float("inf")): continue
        for v, c in adj.get(u, []):
            if d + c < dist.get(v, float("inf")): dist[v], prev[v] = d + c, u; heapq.heappush(pq, (d + c, v))
        #>>
    path, n = [dst], dst
    while n != src: n = prev[n]; path.append(n)
    return dist[dst], path[::-1]
c0, p0 = shortest(edges, "R1", "R4"); c1, p1 = shortest([e for e in edges if set(e[:2]) != {"R2", "R4"}], "R1", "R4")
print("baseline:", p0, c0, "| after R2-R4 failure:", p1, c1)
assert (c0, p0) == (res["10"]["baseline"]["cost"], res["10"]["baseline"]["path"]) == (4, ["R1", "R2", "R4"])
assert (c1, p1) == (res["10"]["after_R2_R4_failure"]["cost"], res["10"]["after_R2_R4_failure"]["path"]) == (6, ["R1", "R3", "R4"])
hist = res["10"]["distance_vector"]["history"]; print("distance-vector estimates R1->R4 by round:", [h["R1_to_R4"] for h in hist])
print("CRC trials changed/detected:", res["6"]["changed"], res["6"]["detected"], "| transactions new/replay/rejected:", res["11"]["new_effects"], res["11"]["replays"], res["11"]["rejected_mismatched_keys"], "| union downtime (min):", res["14"]["union_downtime_min"])
shutil.rmtree(tmp, ignore_errors=True)
print("MODEL SCOPE: static undirected non-negative costs; synchronous rounds are model steps, not measured seconds; not RIP/OSPF execution.")
''',
    exercises=[("Which edge change makes R1-R3-R4 the baseline path?", 'print("Lower R3-R4 below 3 (e.g. 2): R1-R3-R4 = 1+2 = 3 < 4, or raise R2-R4 above 4.")'),
               ("How many CRC trials changed a codeword and how many were still undetected?", 'print(res["6"]["changed"], res["6"]["undetected_changed"])')],
    rubric=[("Scripts run and results reproduced", 3), ("Independent shortest-path implementation agrees", 3), ("Fault/changed-input explanation", 3), ("Explicit model-scope statement", 1)],
    device_track=guide_section("L6"))
