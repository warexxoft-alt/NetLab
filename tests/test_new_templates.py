"""Independent re-derivations for the templates added from the 2026-10-31 package (bank_new.py)."""
import itertools, math, os, re, statistics, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from problem_bank import BANK

def of(name):
    ps = [p for p in BANK if p.template == name]
    assert ps, name
    return ps
def close(a, b, rel=0.005): return abs(a - b) <= rel * max(abs(b), 1e-12)
def ints(t): return [int(x) for x in re.findall(r"\d+", t)]

def test_every_new_template_is_in_the_bank():
    import bank_new, bank_core
    names = [s.name for s in bank_core.TEMPLATES if s.name.startswith("n")]
    assert len(names) >= 35 and all(any(p.template == n for p in BANK) for n in names)
    assert all(p.legacy_chapter == 0 for p in BANK if p.template.startswith("n"))

def test_ch1_ch2_ch3():
    for p in of("n1_sensor"):
        K, pay, per = re.search(r"(\d+) sensors each send (\d+) payload bytes plus 48 overhead bytes every ([\d.]+) s", p.question).groups()
        assert close(p.answer_num, 1.25 * int(K) * (int(pay) + 48) * 8 / float(per) / 1e3)
    for p in of("n1_burst"):
        rin, rs, d, ra = re.search(r"A (\d+) Mbit/s burst .*? (\d+) Mbit/s service rate for (\d+) ms.*?falls to (\d+) Mbit/s", p.question).groups()
        backlog_bits = (int(rin) - int(rs)) * 1e3 * int(d)                     # Mbit/s x ms = kbit
        assert close(p.answer_num, backlog_bits / ((int(rs) - int(ra)) * 1e3))     # kbit / (Mbit/s) -> ms
    for p in of("n2_binding"):
        B, db, M = re.search(r"A channel of (\d+) Hz has SNR (\d+) dB.*?uses (\d+) signal states", p.question).groups()
        v = min(2 * int(B) * math.log2(int(M)), int(B) * math.log2(1 + 10 ** (int(db) / 10))) / 1e3
        assert close(p.answer_num, v)
    for p in of("n3_uart"):
        name, baud, idle = re.search(r"uses (\w+) framing at (\d+) baud, with an extra idle gap of (\d+) us", p.question).groups()
        d, par, stop = int(name[0]), 0 if name[1] == "N" else 1, int(name[2])
        t = (1 + d + par + stop) / int(baud) + int(idle) / 1e6
        assert close(p.answer_num, d / t)
    for p in of("n3_swack"):
        F, R, D, Rack = re.search(r"(\d+)-byte frames are sent at ([\d.]+) Mbit/s.*?D = (\d+) ms; a 20-byte ACK is sent at ([\d.]+) Mbit/s", p.question).groups()
        T = int(F) * 8 / (float(R) * 1e3); ack = 160 / (float(Rack) * 1e3)
        assert close(p.answer_num, 100 * T / (T + ack + int(D)))

def test_ch5_ch6():
    for p in of("n5_flight"):
        rate, rtt = re.search(r"sustain (\d+) Mbit/s over a path with (\d+) ms", p.question).groups()
        assert close(p.answer_num, int(rate) * 1e6 * int(rtt) / 1e3 / 8)
    for p in of("n5_rto2"):
        R1, G, R2 = re.search(r"granularity G = (\d+) ms. The first sample R1 = (\d+) ms.*?R2 = (\d+) ms", p.question).group(2, 1, 3)
        R1, G, R2 = float(R1), float(G), float(R2)
        srtt, var = R1, R1 / 2
        var = 0.75 * var + 0.25 * abs(srtt - R2); srtt = 0.875 * srtt + 0.125 * R2
        assert close(p.answer_num, srtt + max(G, 4 * var))
    for p in of("n6_arqk"):
        s, k = re.search(r"probability ([\d.]+)\. .*? within (\d+) attempts", p.question).groups()
        s, k = float(s), int(k)
        assert close(p.answer_num, sum(s * (1 - s) ** i for i in range(k)))          # geometric series, a different route
    for p in of("n6_swgood"):
        P, s, Ts, Tf = re.search(r"P = (\d+) payload bits.*?s = ([\d.]+)\. .*?T_s = ([\d.]+) s, a failed cycle T_f = ([\d.]+) s", p.question).groups()
        P, s, Ts, Tf = int(P), float(s), float(Ts), float(Tf)
        assert close(p.answer_num, P * s / (s * Ts + (1 - s) * Tf) / 1e3)               # the package's 'renewal form'
    for p in of("n6_block"):
        n, k = re.search(r"n = (\d+), k = (\d+)", p.question).groups()
        assert close(p.answer_num, int(k) / int(n))
    for p in of("n6_seqwin"):
        k, proto = re.search(r"A (\d+)-bit sequence-number field.*?window size for (Go-Back-N|Selective Repeat)", p.question).groups()
        assert int(p.answer) == (2 ** int(k) - 1 if proto == "Go-Back-N" else 2 ** (int(k) - 1))

def test_ch7_ch8():
    for p in of("n7_be"):
        H, b, l = re.search(r"has a (\d+)-bit header, raw symbols of (\d+) bits and encoded symbols averaging ([\d.]+) bits", p.question).groups()
        H, b, l = int(H), int(b), float(l)
        n = next(n for n in itertools.count(1) if l * n + H < b * n)                # brute force
        assert n == int(p.answer)
    for p in of("n7_time"):
        S, f, tc = re.search(r"object of (\d+) Mbit compresses to a fraction f = ([\d.]+).*?coding takes ([\d.]+) s", p.question).groups()
        S, f, tc = float(S), float(f), float(tc)
        thr = p.answer_num
        raw = lambda R: S / R; comp = lambda R: tc + f * S / R
        assert comp(thr * 0.99) < raw(thr * 0.99) and comp(thr * 1.01) > raw(thr * 1.01)   # sign change exactly at the threshold
    for p in of("n8_learn"):
        ports = dict((m[0], int(m[1])) for m in re.findall(r"([A-E]): port (\d+), VLAN \d+", p.question))
        events = [(int(v), a, b) for v, a, b in re.findall(r"\d\) (\d+), ([A-E])->([A-E])", p.question)]
        table, flood = {}, 0
        for v, a, b in events:
            table[(v, a)] = ports[a]
            flood += (v, b) not in table
        assert flood == int(p.answer)
    for p in of("n8_pad"):
        P = int(re.search(r"carries (\d+) bytes of useful payload", p.question).group(1))
        assert close(p.answer_num, 100 * P / (max(46, P) + 38))

def test_ch10():
    for p in of("n10_dijk"):
        edges = [(a, b, int(c)) for a, b, c in re.findall(r"(R\d)-(R\d)=(\d+)", p.question)]
        nodes = sorted({x for e in edges for x in e[:2]})
        d = {(a, b): (0 if a == b else math.inf) for a in nodes for b in nodes}
        for a, b, c in edges: d[a, b] = d[b, a] = min(d[a, b], c)
        for k in nodes:                                                             # Floyd-Warshall, independent of Dijkstra
            for i in nodes:
                for j in nodes: d[i, j] = min(d[i, j], d[i, k] + d[k, j])
        assert d["R1", nodes[-1]] == int(p.answer)
    for p in of("n10_dv"):
        edges = [(a, b, int(c)) for a, b, c in re.findall(r"(R\d)-(R\d)=(\d+)", p.question)]
        nodes = sorted({x for e in edges for x in e[:2]})
        # best cost using at most r links (Bellman-Ford layers); rounds = first r after which nothing improves
        best = {(a, b): (0 if a == b else math.inf) for a in nodes for b in nodes}
        r = 0
        while True:
            new = dict(best)
            for (a, b), v in best.items():
                for x, y, c in edges:
                    for u, w in ((x, y), (y, x)):
                        if u == a: new[a, b] = min(new[a, b], c + best[w, b])
            if new == best: break
            best, r = new, r + 1
        assert r == int(p.answer)
    import ipaddress
    for p in of("n10_nexthop"):
        own, nh = re.search(r"interface G0/1 is ([\d.]+)/30. Is ([\d.]+) a valid", p.question).groups()
        net = ipaddress.ip_interface(own + "/30").network
        ok = ipaddress.ip_address(nh) in net and ipaddress.ip_address(nh) not in (net.network_address, net.broadcast_address) and nh != own
        assert ok == (p.answer == "yes")
    for p in of("n10_ospf"):
        ref = int(re.search(r"max\(1, (\d+) Mbit/s", p.question).group(1))
        three = eval(re.search(r"links of (\[.*?\]) Mbit/s", p.question).group(1)); direct = int(re.search(r"direct link is (\d+) Mbit/s", p.question).group(1))
        c = lambda b: max(1, ref // b)
        exp = "three-link" if sum(map(c, three)) < c(direct) else "direct" if c(direct) < sum(map(c, three)) else "equal"
        assert p.answer == exp
    for p in of("n10_rip"):
        m = int(re.search(r"metric (\d+)", p.question).group(1))
        assert (p.answer == "yes") == (m < 16)
    for p in of("n10_static"):
        n = int(re.match(r"(\d+) routers", p.question).group(1))
        assert int(p.answer) == sum(1 for r_ in range(n) for l in range(n) if r_ != l)
    for p in of("n10_pool"):
        a, b, fixed = re.search(r"range \.(\d+)-\.(\d+) excluded and (\d+) further", p.question).groups()
        assert int(p.answer) == len([h for h in range(1, 255) if not int(a) <= h <= int(b)]) - int(fixed)

def test_ch11_to_ch15():
    for p in of("n11_pool"):
        lam, w, head = re.search(r"handles (\d+) requests/s .*? for (\d+) ms on average.*?give (\d+) % headroom", p.question).groups()
        assert int(p.answer) == math.ceil(int(lam) * int(w) / 1000 * (1 + int(head) / 100) - 1e-9)
    for p in of("n12_storage"):
        d, lam = re.search(r"needs ([\d.]+) s of storage service per request and receives (\d+) requests/s", p.question).groups()
        assert close(p.answer_num, float(d) * int(lam)) and p.answer_num < 1
    for p in of("n12_writers"):
        mode = int(re.search(r"mode (\d+)\.", p.question).group(1), 8)
        groups = dict(re.findall(r"(\w+) in (\w+)", p.question.split("Users and groups: ")[1].split(". Unix")[0]))
        n = 0
        for u, g in groups.items():
            members = [] if g == "none" else [g]       # only the first group is shown per user in the question text; recompute from the full table below
        table = {"alice": ["staff"], "bob": ["staff", "dev"], "carol": ["dev"], "dave": [], "erin": ["staff"]}
        for u, gs in table.items():
            shift = 6 if u == "alice" else 3 if "staff" in gs else 0
            n += bool((mode >> shift) & 2)
        assert n == int(p.answer)
    for p in of("n13_prefix"):
        if p.answer_num is None:
            L = int(re.search(r"for a (\d+)-byte payload", p.question).group(1))
            assert p.answer.replace(" ", "") == struct.pack("!I", L).hex().upper()
        else:
            hx = re.search(r"reads ([0-9A-F ]+) \(hex\)", p.question).group(1)
            assert int(p.answer) == struct.unpack("!I", bytes.fromhex(hx.replace(" ", "")))[0]
    for p in of("n13_stream"):
        lens = eval(re.search(r"payload lengths (\[.*?\])", p.question).group(1)); X = int(re.search(r"first (\d+) bytes", p.question).group(1))
        stream = b"".join(struct.pack("!I", L) + bytes(L) for L in lens)[:X]
        pos, done = 0, 0
        while len(stream) - pos >= 4:                          # parse the real byte stream
            L = struct.unpack("!I", stream[pos:pos + 4])[0]
            if len(stream) - pos - 4 < L: break
            pos += 4 + L; done += 1
        assert done == int(p.answer)
    for p in of("n14_events"):
        rpo, rto = map(int, re.search(r"RPO (\d+) min, RTO (\d+) min", p.question).groups())
        ev = eval(re.search(r"minutes: (\[.*?\])\.", p.question).group(1))
        assert sum(1 for a, d in ev if not (a <= rpo and d <= rto)) == int(p.answer)
    for p in of("n14_exposure"):
        D = int(re.search(r"every (\d+) h", p.question).group(1))
        import random as _r; rnd = _r.Random(1); est = statistics.mean(rnd.uniform(0, D) for _ in range(200000))
        assert abs(est - p.answer_num) < 0.01 * D
    for p in of("n14_gap"):
        v6 = "also attached" in p.question
        flows = eval(re.search(r"destination VLAN\): (\[.*?\])\.", p.question).group(1))
        assert sum(1 for f in flows if not (f[1] == 10 and f[2] == 30 and (f[0] == 4 or v6))) == int(p.answer)

def _t_cdf(t, df):
    pdf = lambda x: math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2)) * (1 + x * x / df) ** (-(df + 1) / 2)
    n = 40000; h = t / n
    return 0.5 + h / 3 * (pdf(0) + pdf(t) + sum((4 if i % 2 else 2) * pdf(i * h) for i in range(1, n)))

def test_t_table_and_ci():
    from bank_new import _T975
    for df, t in _T975.items():
        assert abs(_t_cdf(t, df) - 0.975) < 2e-4, (df, t)               # numerically integrate the Student-t density
    for p in of("n15_ci"):
        d = eval(re.search(r"trials are (\[.*?\])\.", p.question).group(1)); t = float(re.search(r"t\(0\.975, \d+\) = ([\d.]+)", p.question).group(1))
        assert close(p.answer_num, t * statistics.stdev(d) / math.sqrt(len(d)), 0.01)
    for p in of("n15_goodput"):
        MB, sec = re.search(r"A (\d+) MB \(decimal\) payload transfers in (\d+) s", p.question).groups()
        assert close(p.answer_num, int(MB) * 8 / int(sec))
    for p in of("n15_sd"):
        xs = eval(re.search(r"results are (\[.*?\])\.", p.question).group(1))
        assert close(p.answer_num, statistics.stdev(xs), 0.01)

if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS ", n)
            except Exception as e: fails += 1; print("FAIL ", n, type(e).__name__, str(e)[:300])
    sys.exit(1 if fails else 0)
