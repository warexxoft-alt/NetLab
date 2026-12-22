"""
Independent verification of the 500-problem bank.

Run:  python tests/test_problem_bank.py      (or: python -m pytest tests)

Strategy
  1. structural invariants for all 500 problems;
  2. every stored answer must be accepted by its own answer checker;
  3. known-answer tests against textbook values;
  4. independent re-derivations: the numbers are parsed back out of each question text and the answer
     is recomputed with a DIFFERENT implementation than the one used by the generator.
"""
import itertools
import math
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from problem_bank import BANK, CHAPTERS, summary  # noqa: E402
from bank_core import check_answer, csum16, xor_div_remainder  # noqa: E402
from bank_ch06_10 import ham74_decode, ham74_encode, huffman  # noqa: E402


def of(name):
    ps = [p for p in BANK if p.template == name]
    assert ps, f"no problems from template {name}"
    return ps


def nums(text):
    return [float(x) for x in re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?:e[-+]?\d+)?", text)]


def close(a, b, rel=0.005):
    return abs(a - b) <= rel * max(abs(b), 1e-12)


# --------------------------------------------------------------------------- 1. structure
def test_counts():
    s = summary()
    assert s["total"] == 500
    assert set(s["by_chapter"]) == set(CHAPTERS)
    from bank_core import QUOTA
    assert s["by_chapter"] == QUOTA and min(s["by_chapter"].values()) >= 28
    assert s["templates"] >= 175


def test_ids_and_uniqueness():
    assert len({p.id for p in BANK}) == 500
    assert len({p.gid for p in BANK}) == 500
    assert len({p.question for p in BANK}) == 500


def test_every_problem_complete():
    for p in BANK:
        assert p.question.strip() and p.answer.strip(), p.id
        assert len(p.steps) >= 1, p.id
        assert p.difficulty in ("Basic", "Intermediate", "Advanced"), p.id
        assert p.level in ("UG core", "PG extension"), p.id
        if p.answer_num is not None:
            assert math.isfinite(p.answer_num), p.id


def test_self_consistency_of_answers():
    """The reference answer must be accepted by the checker; an obviously wrong answer must not."""
    for p in BANK:
        ok, _ = check_answer(p, p.answer)
        assert ok, f"{p.id} rejects its own answer {p.answer!r} (num={p.answer_num}, tol={p.tol})"
        if p.answer_num is not None and abs(p.answer_num) > 1e-9:
            bad, _ = check_answer(p, str(p.answer_num * 1.5 + 7))
            assert not bad, p.id


# --------------------------------------------------------------------------- 2. known-answer tests
def test_known_values():
    # Shannon: 3000 Hz, 30 dB ~ 29.9 kbit/s ; Nyquist: 3000 Hz, 2 levels = 6000 bit/s
    assert close(3000 * math.log2(1 + 10 ** 3), 29901.7, 0.001)
    assert 2 * 3000 * math.log2(2) == 6000
    # ALOHA maxima
    assert close(0.5 * math.exp(-1), 1 / (2 * math.e))
    assert close(1.0 * math.exp(-1), 0.3679, 0.001)
    # Hamming(7,4): known codeword for data 1011 with even parity, layout p1 p2 d1 p3 d2 d3 d4 -> 0110011
    assert ham74_encode("1011") == "0110011"
    # CRC textbook example: data 1101011011, g = 10011 -> remainder 1110
    assert xor_div_remainder("1101011011", "10011") == "1110"
    # Internet checksum RFC 1071 example words 0001 f203 f4f5 f6f7 -> sum ddf2 -> checksum 220d
    assert csum16([0x0001, 0xF203, 0xF4F5, 0xF6F7]) == 0x220D
    # Ethernet minimum frame: 10 Mbit/s, 2500 m -> 2*12.5us*10e6 = 250 bits (design uses 512 for margin)
    assert close(2 * 2500 / 2e8 * 10e6, 250)
    # Huffman textbook: counts 5,9,12,13,16,45 -> total 224 bits
    assert huffman({"a": 5, "b": 9, "c": 12, "d": 13, "e": 16, "f": 45})[1] == 224


# --------------------------------------------------------------------------- 3. independent algorithm checks
def test_hamming_exhaustive():
    words = [ham74_encode(format(d, "04b")) for d in range(16)]
    dmin = min(sum(a != b for a, b in zip(x, y)) for x, y in itertools.combinations(words, 2))
    assert dmin == 3
    for d in range(16):
        data = format(d, "04b")
        w = ham74_encode(data)
        for pos in range(7):
            bad = list(w)
            bad[pos] = "1" if bad[pos] == "0" else "0"
            assert ham74_decode("".join(bad))[2] == data


def test_crc_against_integer_polynomial_arithmetic():
    import random
    rnd = random.Random(7)

    def pmod(a, g):                 # carry-less modulo using Python ints
        gl = g.bit_length()
        while a.bit_length() >= gl:
            a ^= g << (a.bit_length() - gl)
        return a

    for _ in range(300):
        g = rnd.choice(["1011", "1001", "10011", "11001", "100101"])
        data = "".join(rnd.choice("01") for _ in range(rnd.randint(6, 16)))
        r = len(g) - 1
        rem = xor_div_remainder(data, g)
        assert int(rem, 2) == pmod(int(data, 2) << r, int(g, 2))
        assert pmod(int(data + rem, 2), int(g, 2)) == 0
    for p in of("c7_crcgen"):
        m = re.search(r"data ([01]+) using generator g\(x\) = .*? \(([01]+)\)", p.question)
        data, g = m.groups()
        assert p.answer == data + format(pmod(int(data, 2) << (len(g) - 1), int(g, 2)), f"0{len(g) - 1}b")


def test_internet_checksum_independent():
    for p in of("c4_csum"):
        words = [int(w, 16) for w in re.search(r"words ([0-9A-F, ]+) \(hex\)", p.question).group(1).split(", ")]
        s = sum(words)
        while s >> 16:
            s = (s & 0xFFFF) + (s >> 16)
        assert p.answer == f"{(~s) & 0xFFFF:04X}"


def test_huffman_optimal_and_prefix_free():
    import heapq
    for p in of("c8_total"):
        counts = [int(x) for x in re.findall(r"=(\d+)", p.question.split("Build")[0])]
        h = counts[:]
        heapq.heapify(h)
        total = 0
        while len(h) > 1:
            a, b = heapq.heappop(h), heapq.heappop(h)
            total += a + b
            heapq.heappush(h, a + b)
        assert int(p.answer) == total
    import random
    rnd = random.Random(3)
    for _ in range(100):
        f = {c: rnd.randint(1, 50) for c in "ABCDEFG"[:rnd.randint(2, 7)]}
        codes, tot, _ = huffman(f)
        vals = list(codes.values())
        assert not any(a != b and b.startswith(a) for a in vals for b in vals)       # prefix-free
        assert abs(sum(2 ** -len(c) for c in vals) - 1) < 1e-12                       # complete tree
        T = sum(f.values())
        H = -sum(v / T * math.log2(v / T) for v in f.values())
        assert H - 1e-9 <= tot / T < H + 1


# --------------------------------------------------------------------------- 4. independent re-derivations from question text
def test_shannon_nyquist_snr():
    for p in of("c2_shannon"):
        B, db = re.search(r"bandwidth (\d+) Hz and SNR = (\d+) dB", p.question).groups()
        assert close(p.answer_num, float(B) * math.log2(1 + 10 ** (float(db) / 10)) / 1e3, 0.002)
    for p in of("c2_nyq"):
        B, L = re.search(r"bandwidth (\d+) Hz .*? (\d+) levels", p.question).groups()
        assert close(p.answer_num, 2 * float(B) * math.log2(int(L)))
    for p in of("c2_snrreq"):
        C, B = re.search(r"capacity of ([\d.]+) Mbit/s over ([\d.]+) MHz", p.question).groups()
        snr_db = 10 * math.log10(2 ** (float(C) / float(B)) - 1)
        assert close(p.answer_num, snr_db, 0.002)
        # round trip: plugging the SNR back in gives the capacity
        assert close(float(B) * math.log2(1 + 10 ** (snr_db / 10)), float(C), 1e-9)


def test_stop_and_wait_and_window():
    for p in of("c7_sw"):
        L, R, d = re.search(r"sends (\d+)-byte frames over a ([\d.]+) Mbit/s link of ([\d.]+) km", p.question).groups()
        tf, tp = int(L) * 8 / (float(R) * 1e6), float(d) * 1e3 / 2e8
        assert close(p.answer_num, 100 * tf / (tf + 2 * tp), 0.002)
    for p in of("c7_win"):
        L, R, d = re.search(r"Frames are (\d+) bytes on a ([\d.]+) Mbit/s link, ([\d.]+) km", p.question).groups()
        tf, tp = int(L) * 8 / (float(R) * 1e6), float(d) * 1e3 / 2e8
        N = math.ceil(1 + 2 * tp / tf)
        k = int(p.answer)
        assert 2 ** k - 1 >= N and 2 ** (k - 1) - 1 < N          # minimal k


def test_fragmentation_reassembles():
    for p in of("c12_frag"):
        L, M = map(int, re.search(r"total length (\d+) bytes .*? MTU (\d+)", p.question).groups())
        data, per = L - 20, (M - 20) // 8 * 8
        offs, tot = [], 0
        while tot < data:
            n = min(per, data - tot)
            assert n + 20 <= M
            offs.append(tot // 8)
            tot += n
        assert tot == data and int(p.answer) == offs[-1]


def test_subnetting_family():
    import ipaddress
    for p in of("c6_net"):
        ip, pre = re.search(r"host ([\d.]+)/(\d+)", p.question).groups()
        mask = (0xFFFFFFFF << (32 - int(pre))) & 0xFFFFFFFF
        net = int(ipaddress.ip_address(ip)) & mask
        assert p.answer == str(ipaddress.ip_address(net))
    for p in of("c12_hosts"):
        P, C = map(int, re.search(r"A /(\d+) block .*? equal /(\d+) subnets", p.question).groups())
        assert int(p.answer) == 2 ** (32 - C) - 2
    for p in of("c12_vlsm"):
        hosts = eval(re.search(r"needing (\[.*?\]) hosts", p.question).group(1))
        base = int(ipaddress.ip_address(re.search(r"from ([\d.]+)/24", p.question).group(1)))
        cur = base
        for h in sorted(hosts, reverse=True):
            size = 1 << max(2, math.ceil(math.log2(h + 2)))
            assert cur % size == 0                              # aligned
            last_net = cur
            cur += size
        assert cur - base <= 256
        assert p.answer == str(ipaddress.ip_address(last_net))
    for p in of("c15_parent"):
        hs = eval(re.search(r"subnets for (\[.*?\]) hosts", p.question).group(1))
        sizes = sorted((1 << max(2, math.ceil(math.log2(h + 2))) for h in hs), reverse=True)
        cur = 0
        for s in sizes:
            assert cur % s == 0
            cur += s
        need_bits = (cur - 1).bit_length()
        assert int(p.answer) == 32 - need_bits
    for p in of("c15_prefix"):
        h, g = re.search(r"has (\d+) hosts now and expects (\d+) % growth", p.question).groups()
        need = math.ceil(int(h) * (1 + int(g) / 100) - 1e-9)
        pre = int(p.answer)
        assert 2 ** (32 - pre) - 2 >= need and 2 ** (31 - pre) - 2 < need


def test_aloha_csma_token():
    for p in of("c9_aloha"):
        G, kind = re.search(r"In (\w+) ALOHA .*? G = ([\d.]+)", p.question).groups()[::-1]
        G = float(G)
        S = G * math.exp(-2 * G) if kind == "pure" else G * math.exp(-G)
        assert close(p.answer_num, S, 0.002)
    for p in of("c9_minf"):
        d, R = re.search(r"On a (\d+) m segment .*? at ([\d.]+) Mbit/s", p.question).groups()
        assert close(p.answer_num, 2 * float(d) / 2e8 * float(R) * 1e6, 0.002)
    for p in of("c9_eff"):
        Lb, R, d = re.search(r"carries (\d+)-byte frames at ([\d.]+) Mbit/s over (\d+) m", p.question).groups()
        a = (float(d) / 2e8) / (int(Lb) * 8 / (float(R) * 1e6))
        assert close(p.answer_num, 100 / (1 + 6.44 * a), 0.002)
    for p in of("c9_fddi"):
        R = int(re.search(r"carries (\d+) Mbit/s", p.question).group(1))
        ratio = {"4B/5B": 1.25, "8B/10B": 1.25, "64B/66B": 66 / 64}[re.search(r"using (\w+/\w+)", p.question).group(1)]
        assert close(p.answer_num, R * ratio, 0.002)


def test_rto_rfc6298_order_of_update():
    for p in of("c6_rto"):
        s, v, R = map(float, re.search(r"SRTT = (\d+) ms and RTTVAR = (\d+) ms. A new RTT sample R = (\d+)", p.question).groups())
        v_new = 0.75 * v + 0.25 * abs(s - R)       # old SRTT in the deviation
        s_new = 0.875 * s + 0.125 * R
        assert close(p.answer_num, s_new + max(1, 4 * v_new), 0.002)
        # the WRONG order (new SRTT inside the deviation) would normally differ
    p = of("c6_rto")[0]
    assert "OLD SRTT" in " ".join(p.steps)


def test_queueing_and_reliability():
    for p in of("c10_mm1"):
        mu, lam = re.search(r"handles (\d+) requests/s .*? at ([\d.]+) requests/s", p.question).groups()
        assert close(p.answer_num, 1000 / (float(mu) - float(lam)), 0.002)
    for p in of("c14_mm1q"):
        rho = float(re.search(r"rho = ([\d.]+)", p.question).group(1))
        assert close(p.answer_num, rho ** 2 / (1 - rho), 0.002)
    for p in of("c10_nines"):
        a = float(re.search(r"promises ([\d.]+)%", p.question).group(1))
        assert close(p.answer_num, (1 - a / 100) * 525600, 0.002)
    for p in of("c1_statmux"):
        N, pr, k = re.search(r"serves (\d+) users; .*? probability ([\d.]+)\. .*? only (\d+) users", p.question).groups()
        N, pr, k = int(N), float(pr), int(k)
        cdf = sum(math.comb(N, i) * pr ** i * (1 - pr) ** (N - i) for i in range(k + 1))
        assert close(p.answer_num, 1 - cdf, 0.02) or abs(p.answer_num - (1 - cdf)) < 1e-9


def test_idempotent_transactions_replay():
    for p in of("c10_idem"):
        bal = int(re.search(r"Opening balance (\d+)", p.question).group(1))
        reqs = re.findall(r"\((K\d), (deposit|withdraw), (\d+)\)", p.question)
        store = {}
        for k, t, a in reqs:
            if k not in store:
                store[k] = (t, a)
                bal += int(a) if t == "deposit" else -int(a)
        assert bal == int(p.answer)


def test_outage_union_by_sampling():
    for p in of("c11_out"):
        iv = eval(re.search(r"(\[\(.*?\)\])", p.question).group(1))
        covered = sum(1 for m in range(1500) if any(s <= m < e for s, e in iv))
        assert covered == int(p.answer_num)


def test_acl_first_match():
    import ipaddress
    for p in of("c13_acl"):
        rules = re.findall(r"\d\) (permit|deny) (tcp|udp) ([\d./a-z]+) -> port (\d+)", p.question)
        pkts = re.findall(r"\((tcp|udp), ([\d.]+), (\d+)\)", p.question.split("Packets")[1])
        n = 0
        for pr, src, port in pkts:
            verdict = "deny"
            for a, rp, rs, rport in rules:
                if rp == pr and int(rport) == int(port) and (rs == "any" or ipaddress.ip_address(src) in ipaddress.ip_network(rs)):
                    verdict = a
                    break
            n += verdict == "permit"
        assert n == int(p.answer)


def test_dns_ttl_cache():
    for p in of("c13_dns"):
        T = int(re.search(r"TTL = (\d+) s", p.question).group(1))
        times = eval(re.search(r"times \(s\): (\[.*?\])", p.question).group(1))
        misses, exp = 0, None
        for t in times:
            if exp is None or t >= exp:
                misses += 1
                exp = t + T
        assert misses == int(p.answer)


def test_rsa_roundtrip():
    for p in of("c13_rsa"):
        pp, qq, e, m = map(int, re.search(r"p = (\d+), q = (\d+), public exponent e = (\d+)\. Encrypt the message m = (\d+)", p.question).groups())
        n, phi = pp * qq, (pp - 1) * (qq - 1)
        c = int(p.answer)
        d = next(x for x in range(2, phi) if x * e % phi == 1)
        assert pow(c, d, n) == m


def test_unix_permission_logic():
    for p in of("c11_umask"):
        um, kind = re.search(r"umask (\d+), what mode .*? created (\w+)", p.question).groups()
        base = 0o666 if kind == "file" else 0o777
        assert p.answer == f"{base & ~int(um, 8) & 0o777:03o}"
    for p in of("c11_raid"):
        lvl, n, S = re.search(r"A (RAID \d+) array uses (\d+) disks of (\d+) TB", p.question).groups()
        n, S = int(n), int(S)
        exp = {"RAID 0": n * S, "RAID 1": S, "RAID 5": (n - 1) * S, "RAID 6": (n - 2) * S, "RAID 10": n // 2 * S}[lvl]
        assert int(p.answer_num) == exp


def test_ipv6_compression_roundtrip():
    import ipaddress
    for p in of("c12_v6"):
        full = re.search(r"address ([0-9a-f:]+) \(", p.question).group(1)
        assert ipaddress.IPv6Address(p.answer) == ipaddress.IPv6Address(full)
        assert p.answer == ipaddress.IPv6Address(full).compressed


# --------------------------------------------------------------------------- runner
if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for n, f in tests:
        try:
            f()
            print(f"PASS  {n}")
        except Exception as e:                      # noqa: BLE001
            failed += 1
            print(f"FAIL  {n}: {type(e).__name__}: {e}")
    print(f"\n{len(tests) - failed}/{len(tests)} test groups passed")
    sys.exit(1 if failed else 0)
