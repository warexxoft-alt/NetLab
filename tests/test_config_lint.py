"""Static checks of the device-lab templates and of the lab guide's fault exercises (NOT execution on IOS)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config_lint as cl

def topo(method, mutate=None):
    t = {}
    for r in ("R1", "R2", "R3"):
        base, extra = cl.read_cfg(f"{r}_baseline"), (cl.read_cfg(f"{r}_{method}") if method != "baseline" else "")
        if mutate: base, extra = mutate(r, base), mutate(r, extra)
        t[r] = cl.merge(cl.parse(base), cl.parse(extra)); t[r]["hostname"] = r
    return t

def test_baseline_addressing_matches_lab_guide_table():
    t = topo("baseline")
    assert cl.check_addressing(t) == []
    want = {("R1", "GigabitEthernet0/0"): "192.168.10.1/24", ("R1", "GigabitEthernet0/1"): "10.0.12.1/30", ("R2", "GigabitEthernet0/0"): "10.0.12.2/30",
            ("R2", "GigabitEthernet0/1"): "10.0.23.1/30", ("R3", "GigabitEthernet0/0"): "10.0.23.2/30", ("R3", "GigabitEthernet0/1"): "192.168.30.1/24"}
    for (r, ifn), cidr in want.items():                                   # LAB_GUIDE.md 'Three-router addressing reference'
        assert str(cl.iface_net(t[r]["interfaces"][ifn])) == cidr, (r, ifn)

def test_static_templates_clean_and_both_directions_work():
    t = topo("static")
    assert cl.check_static(t) == []
    ok, path = cl.trace(t, "R1", "192.168.30.10"); assert ok and path[:3] == ["R1", "R2", "R3"]
    ok, path = cl.trace(t, "R3", "192.168.10.10"); assert ok and path[:3] == ["R3", "R2", "R1"]

def test_fault_L2_missing_return_route():
    def drop(r, text):
        return "\n".join(l for l in text.splitlines() if not (r == "R3" and "ip route 192.168.10.0" in l))
    t = topo("static", drop)
    assert cl.trace(t, "R1", "192.168.30.10")[0] is True                 # forward path alone still works
    ok, path = cl.trace(t, "R3", "192.168.10.10")
    assert ok is False and "no route" in path[-1]                          # but the return direction fails

def test_static_nexthop_faults_detected():
    bad = lambda r, text: text.replace("10.0.12.2", "10.0.99.2") if r == "R1" else text
    assert any("not inside any connected subnet" in x for x in cl.check_static(topo("static", bad)))
    own = lambda r, text: text.replace("ip route 192.168.30.0 255.255.255.0 10.0.12.2", "ip route 192.168.30.0 255.255.255.0 10.0.12.1") if r == "R1" else text
    assert any("own address" in x for x in cl.check_static(topo("static", own)))

def test_rip_templates_clean_and_fault_L3_passive_transit():
    t = topo("rip")
    assert all(cl.check_rip(c, r) == [] for r, c in t.items())
    assert {(a, b) for a, b, _ in cl.adjacencies(t, "rip")} == {("R1", "R2"), ("R2", "R3")}
    def passive(r, text):
        return text.replace(" passive-interface GigabitEthernet0/0\n", " passive-interface GigabitEthernet0/0\n passive-interface GigabitEthernet0/1\n") if r == "R1" else text
    t2 = topo("rip", passive)
    assert {(a, b) for a, b, _ in cl.adjacencies(t2, "rip")} == {("R2", "R3")}      # R1-R2 can no longer exchange routes

def test_rip_misconfiguration_flagged():
    v1 = lambda r, text: text.replace("version 2", "version 1") if r == "R2" else text
    assert any("version 1" in x for x in cl.check_rip(topo("rip", v1)["R2"], "R2"))
    asum = lambda r, text: text.replace(" no auto-summary\n", "") if r == "R1" else text
    assert any("auto-summary" in x for x in cl.check_rip(topo("rip", asum)["R1"], "R1"))

def test_ospf_templates_clean_unique_ids_and_neighbours():
    t = topo("ospf")
    assert all(cl.check_ospf(c, r) == [] for r, c in t.items()) and cl.check_unique_router_ids(t) == []
    assert {(a, b) for a, b, _ in cl.adjacencies(t, "ospf")} == {("R1", "R2"), ("R2", "R3")}

def test_fault_L4_area_mismatch_and_duplicate_id_and_wildcard():
    def area(r, text): return text.replace("10.0.23.0 0.0.0.3 area 0", "10.0.23.0 0.0.0.3 area 1") if r == "R3" else text
    t = topo("ospf", lambda r, x: x)
    t["R3"] = cl.merge(cl.parse(cl.read_cfg("R3_baseline")), cl.parse(cl.read_cfg("R3_ospf").replace("area 0", "area 1")))
    assert {(a, b) for a, b, _ in cl.adjacencies(t, "ospf")} == {("R1", "R2")}              # R2-R3 cannot form
    assert any("area 1" in x for x in cl.check_ospf(t["R3"], "R3"))
    dup = lambda r, text: text.replace("router-id 2.2.2.2", "router-id 1.1.1.1") if r == "R2" else text
    td = topo("ospf", dup)
    assert cl.check_unique_router_ids(td) and {(a, b) for a, b, _ in cl.adjacencies(td, "ospf")} == {("R2", "R3")}   # equal IDs (R1,R2) block only that link in this model
    wc = lambda r, text: text.replace("10.0.12.0 0.0.0.3", "10.0.12.0 0.0.0.255") if r == "R1" else text
    assert any("wildcard" in x for x in cl.check_ospf(topo("ospf", wc)["R1"], "R1"))

def test_vlan_trunk_clean_and_fault_L1():
    sw, rt = cl.parse(cl.read_cfg("trunk_switch")), cl.parse(cl.read_cfg("router_on_a_stick"))
    assert cl.check_vlan_trunk(sw, rt) == [] and cl.check_dual_stack(rt) == []
    bad = cl.parse(cl.read_cfg("trunk_switch").replace("allowed vlan 10,20,30", "allowed vlan 10,30"))
    f = cl.check_vlan_trunk(bad, rt)
    assert any("VLAN 20" in x for x in f) and any("dot1Q 20" in x for x in f)

def test_dual_stack_and_dhcp_faults():
    bad6 = cl.parse(cl.read_cfg("router_on_a_stick").replace("2001:DB8:451:20::1/64", "2001:DB8:451:21::1/64"))
    assert any("no IPv6 address" in x for x in cl.check_dual_stack(bad6))
    nodhcp = cl.parse(cl.read_cfg("router_on_a_stick").replace("ip dhcp excluded-address 192.168.10.1 192.168.10.20", "ip dhcp excluded-address 192.168.10.2 192.168.10.20"))
    assert any("could be leased" in x for x in cl.check_dhcp(nodhcp))
    rt = cl.parse(cl.read_cfg("router_on_a_stick"))
    assert [x for x in cl.check_dhcp(rt) if "dns-server" not in x] == []                   # only the documented design choice remains
    assert any("dns-server" in x for x in cl.check_dhcp(rt))

def test_policy_matches_package_truth_table_and_ipv6_gap():
    p4, p6 = cl.parse(cl.read_cfg("management_policy_ipv4")), cl.parse(cl.read_cfg("management_policy_ipv6"))
    assert p4["interfaces"]["GigabitEthernet0/0.10"]["acl4"] == ("STUDENT-IN", "in")
    assert p6["interfaces"]["GigabitEthernet0/0.10"]["acl6"] == ("STUDENT6-IN", "in")
    flows = [(4, "192.168.10.10", "192.168.30.10"), (4, "192.168.10.10", "192.168.20.10"), (6, "2001:db8:451:10::10", "2001:db8:451:30::10"), (6, "2001:db8:451:10::10", "2001:db8:451:20::10")]
    both = [v for *_, v in cl.policy_matrix(p4, p6, flows)]
    assert both == ["deny", "permit", "deny", "permit"]                    # identical to validate_package.py's expected intent
    gap = [v.split()[0] for *_, v in cl.policy_matrix(p4, None, flows)]
    assert gap == ["deny", "permit", "permit", "permit"]                  # IPv6 student->management leaks when only IPv4 is filtered
    assert any("nd-ns" in r and "permit" in r for r in p6["acls"]["STUDENT6-IN"]["rules"])  # ND kept, per the review report

if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS ", n)
            except Exception as e: fails += 1; print("FAIL ", n, type(e).__name__, str(e)[:300])
    sys.exit(1 if fails else 0)
