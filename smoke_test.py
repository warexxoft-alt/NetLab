"""Headless smoke test (no Streamlit needed): python tests/smoke_test.py"""
import os, sys, random, ipaddress
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import matplotlib.pyplot as plt
from netlab.projects import PROJECTS, SECTORS, VARIANT_LABELS
from netlab.design import ip_plan, build_graph, validate, gen_router, gen_switch, gen_server, build_doc
from netlab.icons import draw_graph
from netlab.simulations import encode, check, modulate, demodulate, add_noise, tcp_demo, udp_demo, CRCS


def design_params(p):
    d = dict(p); d.update(ports=24, base="10.10.0.0/16", uplink=p["uplink"], mbps=5, wan="DHCP (ISP)")
    return d


def test_projects():
    assert len(PROJECTS) == 500 and [p["id"] for p in PROJECTS] == list(range(1, 501))
    assert len(SECTORS) >= 8 and len(VARIANT_LABELS) == 10
    failures, warn_counts = [], 0
    for p in PROJECTS:
        d = design_params(p)
        try:
            df = ip_plan(d)
            nets = [ipaddress.ip_network(x) for x in df["Subnet"]]
            assert not any(a.overlaps(b) for i, a in enumerate(nets) for b in nets[i + 1:]), "overlapping subnets"
            G, _ = build_graph(d)
            gen_router(d, df); gen_switch(d, df); gen_server(d, df); build_doc(d, df, validate(d, df))
            if p["id"] % 25 == 1: plt.close(draw_graph(G, {}))
            warn_counts += bool(validate(d, df))
        except Exception as e:
            failures.append((p["id"], p["name"], repr(e)))
    assert not failures, failures[:5]
    print(f"500 projects OK ({warn_counts} carry design warnings, as intended for stress variants)")


def test_labs():
    for m, poly in [("Even parity", None), ("Internet checksum", None), ("CRC", CRCS["CRC-16-CCITT"]), ("Hamming(7,4)", None)]:
        data = [random.randint(0, 1) for _ in range(32)]
        cw = encode(m, data, poly); assert check(m, cw, poly)[0]
        bad = list(cw); bad[3] ^= 1; assert not check(m, bad, poly)[0]
    bits = [1, 0, 1, 1, 0, 0, 1]
    for s in ("ASK", "FSK", "PSK"): assert demodulate(add_noise(modulate(bits, s), 25), s) == bits
    assert "ACK:HI" in tcp_demo(["hi"])[1]
    assert any("delivered" in x for x in udp_demo(["hi"], 0.0, 1))
    print("labs OK")


if __name__ == "__main__":
    test_projects(); test_labs()
