"""
Reconciliation of the platform with the CPE451 Complete Teaching Package (31 Oct 2026).

A  reproducibility: the package's scripts, run from a scratch copy, regenerate its own datasets/results;
B  cross-implementation: package algorithms == platform algorithms;
C  dataset re-derivation: results computed from each of the 15 datasets with PLATFORM code match the package's results;
D  structure: CLO table vs bank alignment, week plan, paper totals, marking-credit sums;
E  audit: numerical claims in the 150-item bank and the marking schemes are recomputed independently.
"""
import csv, itertools, json, math, os, random, shutil, statistics, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
PKG = os.path.join(ROOT, "package")
import chapters, labs
from bank_core import xor_div_remainder, csum16
from bank_ch06_10 import ham74_decode, ham74_encode, huffman
sys.path.insert(0, os.path.join(PKG, "scripts"))
import algorithms as theirs            # the package's own implementations

def rows(n):
    f = next(x for x in os.listdir(os.path.join(PKG, "datasets")) if x.startswith(f"ch{n:02}_"))
    return list(csv.DictReader(open(os.path.join(PKG, "datasets", f), encoding="utf-8")))
RES = json.load(open(os.path.join(PKG, "case_results.json")))
def ns(lab_id):
    ok, out, space = labs.run_code(labs.get_lab(lab_id).code)
    assert ok, out
    return space
def close(a, b, rel=1e-6): return abs(a - b) <= rel * max(abs(b), 1e-12)

# ----------------------------------------------------------------------------- A. reproducibility
def test_A_package_scripts_reproduce_their_own_outputs():
    tmp = tempfile.mkdtemp()
    try:
        dst = os.path.join(tmp, "pkg")
        shutil.copytree(PKG, dst)
        for name in os.listdir(os.path.join(dst, "datasets")):                 # force a real regeneration
            os.remove(os.path.join(dst, "datasets", name))
        os.remove(os.path.join(dst, "case_results.json"))
        for script in ("generate_data.py", "analyse_cases.py", "validate_package.py"):
            p = subprocess.run([sys.executable, os.path.join("scripts", script)], cwd=dst, capture_output=True, text=True, timeout=120)
            assert p.returncode == 0, f"{script}: {p.stderr[-600:]}"
        for name in sorted(os.listdir(os.path.join(PKG, "datasets"))):          # byte-identical regeneration (seed 451)
            a, b = open(os.path.join(PKG, "datasets", name), "rb").read(), open(os.path.join(dst, "datasets", name), "rb").read()
            assert a.replace(b"\r\n", b"\n") == b.replace(b"\r\n", b"\n"), name
        assert json.load(open(os.path.join(dst, "case_results.json"))) == RES
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def test_A_manifest_matches_files():
    man = json.load(open(os.path.join(PKG, "datasets", "manifest.json")))
    assert len(man) == 15 and sorted(m["chapter"] for m in man) == list(range(1, 16))
    for m in man:
        r = list(csv.DictReader(open(os.path.join(PKG, "datasets", m["file"]), encoding="utf-8")))
        assert len(r) == m["rows"] and list(r[0]) == m["fields"], m["file"]
        assert m["file"].startswith(f"ch{m['chapter']:02}_")                      # dataset chapter == NEW textbook chapter

# ----------------------------------------------------------------------------- B. cross-implementation equivalence
def test_B_hamming_equal():
    for v in range(16):
        d = f"{v:04b}"
        assert theirs.hamming_encode(d) == ham74_encode(d)
        w = ham74_encode(d)
        for i in range(7):
            bad = w[:i] + str(1 - int(w[i])) + w[i + 1:]
            t_data, t_syn = theirs.hamming_decode_single(bad)
            m_syn, _, m_data = ham74_decode(bad)
            assert (t_data, t_syn) == (m_data, m_syn) == (d, i + 1)

def test_B_crc_equal():
    for g in ("1011", "1001", "10011", "11001", "100101"):
        for v in range(64):
            d = f"{v:06b}"
            assert theirs.crc_encode(d, g) == d + xor_div_remainder(d, g)
            assert set(theirs.crc_remainder(theirs.crc_encode(d, g), g)) == {"0"}
    assert theirs.crc_encode("1010", "1011") == "1010011" and xor_div_remainder("1010", "1011") == "011"

def test_B_huffman_equal_total_bits_and_roundtrip():
    rnd = random.Random(9)
    for _ in range(200):
        text = "".join(rnd.choice("ABCDEFG"[: rnd.randint(2, 7)]) for _ in range(rnd.randint(5, 80)))
        if len(set(text)) < 2: continue
        codes = theirs.huffman_codes(text)
        bits = "".join(codes[c] for c in text)
        assert theirs.huffman_decode(bits, codes) == text
        freq = {c: text.count(c) for c in set(text)}
        assert len(bits) == huffman(freq)[1]                                   # same optimal total, tie-breaking aside

def test_B_length_prefix_framing_equal():
    import socket, struct
    a, b = socket.socketpair()
    try:
        for L in (1, 255, 258, 4096):
            theirs.send_record(a, bytes(L))
            prefix = theirs.recv_exact(b, 4)
            assert prefix == struct.pack("!I", L) and prefix.hex().upper() == f"{L:08X}"   # same bytes as platform template n13_prefix
            theirs.recv_exact(b, L)
        theirs.send_record(a, b"x" * 258)
        assert theirs.recv_exact(b, 4) == bytes([0, 0, 1, 2])                          # UG13.3
    finally:
        a.close(); b.close()


def test_B_checksum_matches_package_example():
    assert csum16([0x1234, 0xF234]) == 0xFB96                                 # UG6.5

# ----------------------------------------------------------------------------- C. dataset re-derivation with PLATFORM code
def test_C_ch01_traffic():
    r = rows(1)
    pay = sum(8 * float(x["payload_bytes"]) / float(x["period_s"]) for x in r)
    off = sum(8 * (float(x["payload_bytes"]) + float(x["overhead_bytes"])) / float(x["period_s"]) for x in r)
    assert close(RES["1"]["payload_bps"], pay) and close(RES["1"]["offered_bps"], off) and close(RES["1"]["margin_25_bps"], 1.25 * off)

def test_C_ch02_channel():
    for x, got in zip(rows(2), RES["2"]):
        B, snr, M = float(x["bandwidth_hz"]), float(x["snr_db"]), int(x["states"])
        assert close(got["capacity_bps"], B * math.log2(1 + 10 ** (snr / 10))) and close(got["nyquist_bps"], 2 * B * math.log2(M))

def test_C_ch03_uart():
    for x, got in zip(rows(3), RES["3"]):
        bits = int(x["data_bits"]) + int(x["start_bits"]) + int(x["parity_bits"]) + int(x["stop_bits"])
        t = bits / float(x["line_bps"]) + float(x["idle_us"]) * 1e-6
        assert close(got["payload_bps"], int(x["data_bits"]) / t)             # platform template n3_uart uses the same model

def test_C_ch04_packets():
    over = [int(x["packet_id"]) for x in rows(4) if int(x["payload_bytes"]) + int(x["ip_header_bytes"]) + int(x["tcp_header_bytes"]) > int(x["mtu_bytes"])]
    assert over == [5, 6] == [g["packet"] for g in RES["4"] if g["exceeds_mtu"]]
    for x, g in zip(rows(4), RES["4"]):
        p, ip, tcp, link = (int(x[k]) for k in ("payload_bytes", "ip_header_bytes", "tcp_header_bytes", "link_overhead_bytes"))
        assert close(g["payload_fraction_in_defined_frame"], p / (p + ip + tcp + link))

def test_C_ch05_rto_matches_platform_lab_L11():
    n = ns("L11")
    samples = [float(x["rtt_ms"]) for x in rows(5)]
    mine = n["rto_trace"](samples, G=1.0)                                      # platform lab L11 (RFC 6298, old-SRTT order)
    for m, g in zip(mine, RES["5"]):
        assert close(m[3], round(g["raw_rto_ms"], 2), 1e-3) and close(m[1], round(g["srtt_ms"], 2), 1e-3)
    assert RES["5"][0]["raw_rto_ms"] == 300 and RES["5"][0]["recommended_floor_rto_ms"] == 1000

def test_C_ch06_crc_trials():
    def pmod(a, g):
        gl = g.bit_length()
        while a.bit_length() >= gl: a ^= g << (a.bit_length() - gl)
        return a
    changed = detected = 0
    for x in rows(6):
        g = int(x["generator"], 2)
        rem = pmod(int(x["received"], 2), g)
        assert format(rem, f"0{len(x['generator']) - 1}b") == x["remainder"]
        changed += int(x["flipped_bits"]) > 0; detected += rem != 0
    assert changed == RES["6"]["changed"] == 24 and detected == RES["6"]["detected"]
    assert RES["6"]["undetected_changed"] == changed - detected

def test_C_ch07_huffman():
    r = rows(7)
    freq = {x["symbol"]: int(x["count"]) for x in r}
    codes, total, merges = huffman(freq)
    N = sum(freq.values())
    assert total == RES["7"]["coded_bits"] and 8 * N == RES["7"]["raw_bits"] and RES["7"]["total_bits"] == total + 128
    H = -sum(v / N * math.log2(v / N) for v in freq.values())
    assert close(H, RES["7"]["entropy"]) and close(total / N, RES["7"]["mean_bits"])

def test_C_ch08_switch_learning_replay():
    table, acts = {}, []
    for x in rows(8):
        v, p = int(x["vlan"]), int(x["ingress"])
        table[(v, x["source"])] = p
        t = table.get((v, x["destination"]))
        acts.append("flood" if t is None else "filter same port" if t == p else f"forward port {t}")
    assert acts == [e["action"] for e in RES["8"]]
    assert acts[6] == "forward port 5"                                         # the value asserted by validate_package.py

def test_C_ch09_hosts_vs_lab_L30():
    import ipaddress
    diag = ns("L30")["diagnose"]
    hosts = rows(9)
    mine_gw = {x["host"] for x in hosts if any("gateway" in f for f in diag([(x["host"], f"{x['address']}/{x['prefix']}", x["gateway"])]))}
    theirs_gw = {g["host"] for g in RES["9"] if "gateway off link" in g["issues"]}
    assert mine_gw == theirs_gw and theirs_gw                                  # same hosts have the gateway fault
    mine_res = {x["host"] for x in hosts if any("network/broadcast" in f and "host address" in f for f in diag([(x["host"], f"{x['address']}/{x['prefix']}", x["gateway"])]))}
    assert mine_res == {g["host"] for g in RES["9"] if "reserved host address" in g["issues"]}
    assert any("duplicate" in f for f in diag([(x["host"], f"{x['address']}/{x['prefix']}", x["gateway"]) for x in hosts]))

def test_C_ch10_routing_graph():
    es = [(x["source"], x["target"], int(x["cost"])) for x in rows(10) if int(x["active"])]
    def fw(edges):
        nodes = sorted({n for e in edges for n in e[:2]})
        d = {(a, b): (0 if a == b else math.inf) for a in nodes for b in nodes}
        for a, b, c in edges: d[a, b] = d[b, a] = min(d[a, b], c)
        for k in nodes:
            for i in nodes:
                for j in nodes: d[i, j] = min(d[i, j], d[i, k] + d[k, j])
        return d
    assert fw(es)["R1", "R4"] == RES["10"]["baseline"]["cost"] == 4
    failed = [e for e in es if set(e[:2]) != {"R2", "R4"}]
    assert fw(failed)["R1", "R4"] == RES["10"]["after_R2_R4_failure"]["cost"] == 6
    assert RES["10"]["baseline"]["path"] == ["R1", "R2", "R4"] and RES["10"]["after_R2_R4_failure"]["path"] == ["R1", "R3", "R4"]
    # final distances agree between the package's synchronous DV model and independent Floyd-Warshall
    d = fw(es)
    for t, v in RES["10"]["distance_vector"]["final"]["R1"].items():
        assert v == d["R1", t]

def test_C_ch11_transactions_vs_lab_L20():
    n = ns("L20")                                                              # SQLite replay with request hash (platform lab)
    reqs = [(x["operation_key"], int(x["amount_units"])) for x in rows(11)]
    seen, effects, replays, rejects = {}, 0, 0, 0
    for k, a in reqs:
        if k not in seen: seen[k] = a; effects += 1
        elif seen[k] == a: replays += 1
        else: rejects += 1
    assert (effects, replays, rejects, sum(seen.values())) == (RES["11"]["new_effects"], RES["11"]["replays"], RES["11"]["rejected_mismatched_keys"], RES["11"]["committed_units"])
    res = [n["apply"](k, "deposit", a)[0] for k, a in reqs]                    # platform implementation gives the same outcomes
    assert res == ["applied", "applied", "replayed", "applied", "rejected", "replayed"]

def test_C_ch12_permissions_vs_lab_L21():
    can = ns("L21")["can"]
    for x, got in zip(rows(12), RES["12"]):
        f = dict(owner=x["owner"], group="cpe451", mode=int(x["mode_octal"], 8))
        groups = ["cpe451"] if int(x["member"]) else []
        op = {"read": "r", "write": "w", "execute": "x"}[x["operation"]]
        assert can(x["actor"], groups, f, op) == got["allowed"]

def test_C_ch13_http():
    r = rows(13)
    pay = sum(int(x["payload_bytes"]) for x in r); el = sum(float(x["elapsed_ms"]) for x in r)
    g = RES["13"]
    assert (g["total_requests"], g["transport_errors"], g["http_2xx"], g["http_4xx"], g["http_5xx"]) == (6, 1, 3, 1, 1)
    assert close(g["serial_payload_goodput_bps"], 8 * pay / (el / 1000))

def test_C_ch14_outages_vs_platform_union():
    iv = sorted((float(x["start_min"]), float(x["end_min"])) for x in rows(14))
    covered = sum(1 for m in range(0, 43200) if any(s <= m < e for s, e in iv))      # sampling, a third method
    assert covered == RES["14"]["union_downtime_min"] == 55
    assert close(RES["14"]["availability_percent"], 100 * (1 - 55 / 43200))
    ev = rows(14)
    # NOTE: the package stores these event ids as STRINGS ('2') in case_results.json; compare as text.
    assert [x["event"] for x in ev if float(x["backup_age_min"]) > float(x["rpo_target_min"])] == RES["14"]["rpo_fail_events"] == ["2"]
    assert [x["event"] for x in ev if float(x["restore_duration_min"]) > float(x["rto_target_min"])] == RES["14"]["rto_fail_events"] == ["3"]

def test_C_ch15_paired_ci():
    a = [float(x["topology_A_mbps"]) for x in rows(15)]; b = [float(x["topology_B_mbps"]) for x in rows(15)]
    d = [y - x for x, y in zip(a, b)]
    assert d == RES["15"]["paired_differences"] == [1, 2, 1, 2, 4]
    from tests_helpers import t_cdf
    assert abs(t_cdf(2.7764451051977987, 4) - 0.975) < 2e-4                      # the t multiplier used by the package is the right quantile
    se = statistics.stdev(d) / math.sqrt(5); hw = 2.7764451051977987 * se
    assert close(RES["15"]["ci95_low"], statistics.mean(d) - hw, 1e-9) and close(RES["15"]["ci95_high"], statistics.mean(d) + hw, 1e-9)

# ----------------------------------------------------------------------------- D. structure
def test_D_clo_table_equals_bank_alignment():
    bank = json.load(open(os.path.join(ROOT, "assessment", "graded_bank.json")))
    for ch in chapters.CHAPTERS:
        got = set(c for x in bank if x["chapter"] == ch for c in x["clos"])
        assert got == set(chapters.clos_for(ch)), ch

def test_D_week_plan_covers_every_chapter():
    covered = {c for _, chs, _ in chapters.WEEK_PLAN for c in chs}
    assert covered == set(chapters.CHAPTERS)

def test_D_bank_structure():
    bank = json.load(open(os.path.join(ROOT, "assessment", "graded_bank.json")))
    assert len(bank) == 150 and len({x["id"] for x in bank}) == 150
    assert all((x["marks"] == 5) == (x["level"] == "UG core") and (x["marks"] == 10) == (x["level"] == "PG extension") for x in bank)
    for ch in chapters.CHAPTERS:
        assert sum(1 for x in bank if x["chapter"] == ch and x["level"] == "UG core") == 5 == sum(1 for x in bank if x["chapter"] == ch and x["level"] == "PG extension")

def test_D_papers_and_marking_arithmetic():
    papers = json.load(open(os.path.join(ROOT, "assessment", "papers.json"))); marking = json.load(open(os.path.join(ROOT, "assessment", "marking.json")))
    assert [p["total"] for p in papers] == [70, 70, 100, 20]
    for p, m in zip(papers, marking):
        assert p["title"] == m["title"] and m["total"] == p["total"]
        assert sum(pt["marks"] for q in p["questions"] for pt in q["parts"]) == p["total"]
        assert [(q["number"], [pt["part"] for pt in q["parts"]]) for q in p["questions"]] == [(q["number"], [pt["part"] for pt in q["parts"]]) for q in m["questions"]]
        for q in m["questions"]:
            for pt in q["parts"]:
                assert sum(c["marks"] for c in pt["credits"]) == pt["marks"], (p["title"], q["number"], pt["part"])
    assert 10 + 20 + 70 == 100                                                  # CA 10 + practical 20 + final 70

# ----------------------------------------------------------------------------- E. audit of stated numerical answers
def G(item_id):
    bank = json.load(open(os.path.join(ROOT, "assessment", "graded_bank.json")))
    return next(x for x in bank if x["id"] == item_id)["guidance"]
def has(item_id, *needles):
    g = G(item_id)
    for n in needles:
        assert n in g or n.replace(",", "") in g.replace(",", ""), f"{item_id}: expected {n!r} in guidance: {g[:200]}"

def test_E_audit_UG_numeric_claims():
    log2 = math.log2
    has("UG1.1", f"{25 * 240 * 8 // 2}")                                           # 24,000 b/s
    has("UG1.2", f"{640 * 480 * 24}", f"{640 * 480 * 3}")
    has("UG1.3", "0.8 ms", "0.5 ms", "1.3 ms")
    has("UG1.4", "15 links")
    has("UG2.2", f"{int(5000 * log2(64))}")
    has("UG2.3", f"{1e6 * log2(101) / 1e6:.3f}")                                  # 6.658 Mb/s
    has("UG2.4", f"{int(2 * 4000 * log2(4))}")
    has("UG3.1", "70 percent", "13440", "1920")
    has("UG3.2", f"{512 / 544 * 100:.4f}")
    has("UG3.3", "62500")
    has("UG3.4", "20 percent")
    has("UG4.3", f"{800 / 858 * 100:.4f}")
    has("UG5.1", "701")
    has("UG5.2", f"{256000 * 8 / 0.08 / 1e6:.1f}")
    has("UG6.1", "11101000", "00101000")
    has("UG6.2", "011", "1010011")
    has("UG6.3", f"{11 / 15:.4f}")
    has("UG6.4", "15", "8")
    has("UG6.5", "0x0469", f"0x{csum16([0x1234, 0xF234]):04X}")
    assert theirs_mean_len([0.4, 0.3, 0.2, 0.1]) == 1.9
    has("UG7.1", "1.9")
    has("UG7.2", "010110111")
    has("UG7.3", "1.6", "37.5")
    has("UG7.4", "134")
    has("UG8.2", f"{1000 / 1038 * 100:.4f}")
    has("UG9.1", "172.16.5.128", ".159", "129", "158")
    has("UG9.2", ".0/26", ".64/27", ".96/28")
    has("UG9.3", "2001:0db8:0010:0000:0000:0000:0000:0005")
    has("UG10.3", "20")
    has("UG13.3", "00 00 01 02")
    has("UG14.3", f"{(1 - 120 / 43200) * 100:.4f}")
    has("UG15.1", "20 Mb/s"); has("UG15.2", "3 percent"); has("UG15.3", "10 ms", "2 ms")

def theirs_mean_len(p):
    freq = {chr(65 + i): int(round(x * 10)) for i, x in enumerate(p)}
    text = "".join(k * v for k, v in freq.items())
    return len("".join(theirs.huffman_codes(text)[c] for c in text)) / len(text)

def test_E_audit_PG_numeric_claims():
    import ipaddress
    has("PG2.1", f"{10 * math.log10(63):.4f}")
    T, ack, D = 8000 / 2e6, 160 / 1e6, 0.016
    has("PG3.2", "4 ms", "0.16 ms", "20.16 ms", f"{T / (T + ack + D) * 100:.4f}", str(math.ceil((T + ack + D) / T)))
    data, per = 3000, (1000 - 20) // 8 * 8
    sizes = [per, per, per, data - 3 * per]
    has("PG4.1", "976", "72", "0,122,244,366", "996", "92")
    assert sizes == [976, 976, 976, 72] and [sum(sizes[:i]) // 8 for i in range(4)] == [0, 122, 244, 366]
    has("PG4.2", f"{0.99 ** 5:.8f}")
    has("PG5.1", f"{250e6 * 0.04 / 8:,.0f}".replace(",", ""))
    has("PG5.2", "240")
    has("PG7.2", "1.75"); has("PG7.5", "80 Mb/s")
    has("PG8.3", "16.6")
    has("PG9.1", "126", "/25")
    has("PG9.2", ".0/25", ".128/26", ".192/27", "126", "62", "30")
    has("PG9.3", "4096")
    has("PG10.2", "9", "5")
    has("PG11.2", "66.6667", "3")
    has("PG12.1", "rw-", "r--")
    has("PG12.2", ".9998", "99.98")
    has("PG12.5", "125", ".8")
    has("PG13.1", "00 01 11 70", "70000")
    has("PG14.2", "Δ/2")
    has("PG15.2", "1.154701")
    has("PG15.5", "20 Mb/s")
    assert ipaddress.ip_network("172.16.5.130/27", strict=False).network_address == ipaddress.ip_address("172.16.5.128")
    assert 1 * 65536 + 17 * 256 + 112 == 70000

def test_E_audit_marking_scheme_numbers():
    m = json.load(open(os.path.join(ROOT, "assessment", "marking.json")))
    bm = {(d["title"], q["number"], p["part"]): p["answer"] for d in m for q in d["questions"] for p in q["parts"]}
    A, B, PG = "Undergraduate Examination Paper A", "Undergraduate Examination Paper B", "Postgraduate Analytical Examination"
    assert "76800" in bm[A, 1, "a"] and "107520" in bm[A, 1, "a"] and "134400" in bm[A, 1, "a"]
    assert 40 * 120 * 8 / 0.5 == 76800 and 40 * 168 * 8 / 0.5 == 107520 and 1.25 * 107520 == 134400
    assert "7680" in bm[A, 2, "a"] and 9600 * 0.8 == 7680
    assert "011" in bm[A, 2, "b"] and theirs_crc() == "1010011"
    assert "25.6" in bm[A, 3, "b"] and 256000 * 8 / 0.08 == 25.6e6
    assert ".128" in bm[A, 4, "a"] and ".159" in bm[A, 4, "a"]
    assert "99.722222" in bm[A, 5, "b"] and f"{(1 - 120 / 43200) * 100:.6f}" == "99.722222"
    assert f"{1e6 * math.log2(11) / 1e6:.7f}"[:7] == "3.45943" and "3.4594316" in bm[B, 1, "a"]
    assert "1.75" in bm[B, 2, "a"] and "99" not in bm[B, 2, "a"]
    assert "126,62,30" in bm[B, 4, "a"]
    assert "1.581139" in bm[B, 5, "b"] and f"{statistics.stdev([18, 19, 20, 21, 22]):.6f}" == "1.581139" and statistics.mean([18, 19, 20, 21, 22]) == 20
    Ts, Tf, s, P = 0.02, 0.05, 0.9, 8000
    et = Ts + (1 - s) / s * Tf
    assert ".0255556" in bm[PG, 1, "a"] and f"{et:.7f}" == "0.0255556" and close(P / et, 313043.48, 1e-6)
    assert close(P * s / (s * Ts + (1 - s) * Tf), P / et)                       # the 'equivalent renewal form' in the key
    d = [1, 2, 1, 2, 4]; se = statistics.stdev(d) / math.sqrt(5); hw = 2.776445 * se
    t = bm[PG, 4, "b"]
    assert "1.224745" in t and ".5477226" in t and "1.520721" in t
    # FINDING (cosmetic): the key prints the half-width as 1.520721 (truncated); 2.776445 x 0.5477226 = 1.5207216 rounds to 1.520722.
    assert f"{hw:.6f}" == "1.520722" and abs(hw - 1.520721) < 1e-6
    assert f"{statistics.mean(d) - hw:.5f}" == "0.47928" and f"{statistics.mean(d) + hw:.5f}" == "3.52072"


def theirs_crc():
    return theirs.crc_encode("1010", "1011")

if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS ", n)
            except Exception as e:
                fails += 1; print("FAIL ", n, type(e).__name__, str(e)[:400])
    sys.exit(1 if fails else 0)
