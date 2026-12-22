"""Practical labs L01-L15 (chapters 1-8)."""
from labs_core import lab

RUB = [("Correct, working implementation", 4), ("Verification evidence (tests, screenshots or printed checks)", 3), ("Analysis, units and assumptions", 2), ("Report clarity", 1)]

# ------------------------------------------------------------------------------------------ Chapter 1
lab(id="L01", chapter=1, title="Link performance analysis: capacity and saturation", tool="Python + CSV dataset", level="UG core", dataset="link_performance.csv",
    objectives=["Load a synthetic throughput dataset and compute per-site capacity", "Identify the saturation 'knee' where throughput falls below offered load", "State assumptions and units"],
    background="Throughput follows offered load until the link saturates. The first offered load at which measured throughput is below 95 % of the offered load is a practical 'knee'. The dataset is synthetic (not real campus data).",
    procedure=["Read link_performance.csv with the csv module and convert numeric fields.", "Group rows by site and sort by offered load.", "For each site compute capacity = max measured throughput and the knee load.", "Print a table and comment on which site saturates first."],
    code=r'''
import csv, collections, os
def load(path):
    rows = list(csv.DictReader(open(path)))
    for r in rows:
        for k in r:
            if k != "site":
                r[k] = float(r[k])
    return rows

def saturation(rows):
    by = collections.defaultdict(list)
    for r in rows:
        by[r["site"]].append(r)
    out = {}
    for site, rs in by.items():
        rs.sort(key=lambda r: r["offered_load_mbps"])
        #<<
        cap = max(r["measured_throughput_mbps"] for r in rs)
        knee = next((r["offered_load_mbps"] for r in rs if r["measured_throughput_mbps"] < 0.95 * r["offered_load_mbps"]), None)
        out[site] = (cap, knee)
        #>>
    return out

rows = load(os.path.join(DATA, "link_performance.csv"))
res = saturation(rows)
print(f"{'site':14s} {'capacity Mbit/s':>16s} {'knee (offered Mbit/s)':>22s}")
for s, (c, k) in sorted(res.items()):
    print(f"{s:14s} {c:16.2f} {str(k):>22s}")
assert all(c > 0 for c, _ in res.values())
''',
    exercises=[("Which site has the highest mean RTT, and what is it?", '''
import statistics
mean_rtt = {}
for r in rows:
    mean_rtt.setdefault(r["site"], []).append(r["rtt_ms"])
worst = max(mean_rtt, key=lambda s: statistics.mean(mean_rtt[s]))
print(worst, round(statistics.mean(mean_rtt[worst]), 2), "ms")
'''), ("Report the highest packet-loss percentage in the dataset and where it occurs.", '''
m = max(rows, key=lambda r: r["packet_loss_pct"])
print(m["site"], "at offered load", m["offered_load_mbps"], "Mbit/s ->", m["packet_loss_pct"], "% loss")
''')], rubric=RUB)

lab(id="L02", chapter=1, title="Store-and-forward packet switching timeline", tool="Python + Packet Tracer (device track)", level="UG core",
    objectives=["Simulate packets crossing k store-and-forward links", "Verify the (n + k - 1) x t pipeline formula", "Quantify the benefit of packetisation"],
    background="With equal packets of transmission time t over k links, the last packet finishes at (n + k - 1) t. Sending the message as one big packet takes k x n t.",
    procedure=["Create a matrix finish[i][j] = time packet i leaves link j.", "A packet may start on link j only when it has arrived and the link is free.", "Compare the result with the closed form and with a single large packet."],
    code=r'''
def timeline(n, k, t):
    finish = [[0.0] * k for _ in range(n)]
    for i in range(n):
        for j in range(k):
            #<<
            arrived = finish[i][j - 1] if j else 0.0
            link_free = finish[i - 1][j] if i else 0.0
            finish[i][j] = max(arrived, link_free) + t
            #>>
    return finish[-1][-1]

for n, k, t in [(1, 3, 1.0), (5, 3, 1.0), (10, 4, 0.5), (20, 5, 0.1)]:
    sim = timeline(n, k, t)
    formula = (n + k - 1) * t
    single = k * n * t
    print(f"n={n:2d} k={k} t={t}: simulated {sim:.2f}  formula {formula:.2f}  one big packet {single:.2f}")
    assert abs(sim - formula) < 1e-9
''',
    exercises=[("How many times faster is 20-packet pipelining than sending one big packet over 5 links?", '''
print(round(5 * 20 * 0.1 / timeline(20, 5, 0.1), 2), "x")
''')], rubric=RUB,
    device_track="""Packet Tracer (template - not executed in the authoring environment)
1. Place 2 PCs, 2 switches, 1 router in a line; use copper straight-through cables.
2. PC0 192.168.1.10/24 gw 192.168.1.1 ; PC1 192.168.2.10/24 gw 192.168.2.1
3. Router:   interface g0/0 -> ip address 192.168.1.1 255.255.255.0 -> no shutdown
             interface g0/1 -> ip address 192.168.2.1 255.255.255.0 -> no shutdown
4. Simulation mode: send ICMP PC0 -> PC1 and note each device that stores and forwards the PDU.
5. Evidence: screenshot of the event list; ping statistics.""")

# ------------------------------------------------------------------------------------------ Chapter 2
lab(id="L03", chapter=2, title="Nyquist and Shannon capacity explorer", tool="Python", level="UG core",
    objectives=["Compute Nyquist and Shannon limits", "Observe that more levels cannot beat the Shannon limit", "Convert between dB and linear SNR"],
    background="Nyquist: C = 2B log2(L) for a noiseless channel. Shannon: C = B log2(1 + SNR). A real system is bounded by the smaller of the two.",
    procedure=["Implement nyquist(B, L) and shannon(B, snr_db).", "For B = 3.1 kHz sweep SNR 10..40 dB and L = 2..64.", "Find the number of levels at which Nyquist exceeds Shannon."],
    code=r'''
import math
def nyquist(B, L):
    #<<
    return 2 * B * math.log2(L)
    #>>
def shannon(B, snr_db):
    #<<
    return B * math.log2(1 + 10 ** (snr_db / 10))
    #>>
B = 3100
print("SNR dB  Shannon bit/s  levels where Nyquist first exceeds it")
for snr in (10, 20, 30, 40):
    C = shannon(B, snr)
    L = next(l for l in (2 ** k for k in range(1, 20)) if nyquist(B, l) > C)
    print(f"{snr:5d} {C:14.0f} {L:8d}")
assert abs(shannon(3000, 30) - 29901.7) < 1 and nyquist(3000, 2) == 6000
''',
    exercises=[("What SNR (dB) is required to reach 56 kbit/s on 3100 Hz?", '''
need = 2 ** (56000 / 3100) - 1
print(round(10 * math.log10(need), 2), "dB")
''')], rubric=RUB)

lab(id="L04", chapter=2, title="Line-coding generator: NRZ, Manchester and AMI", tool="Python + matplotlib", level="UG core",
    objectives=["Encode bit strings with NRZ-L, NRZ-I, Manchester and AMI", "Count signal transitions and relate them to clock recovery", "Plot waveforms"],
    background="Manchester (convention used here: 1 = low-to-high mid-bit, 0 = high-to-low) guarantees a transition in every bit. NRZ-L can stay flat for long runs. AMI alternates the polarity of 1s.",
    procedure=["Return each code as a list of half-bit levels (+1/-1/0).", "Count transitions between successive half-bits.", "Test with 0000000011111111 and 1011001110."],
    code=r'''
def nrz_l(bits):  return [1 if b == "1" else -1 for b in bits for _ in (0, 1)]
def nrz_i(bits):
    lvl, out = -1, []
    for b in bits:
        if b == "1": lvl = -lvl
        out += [lvl, lvl]
    return out
def manchester(bits):
    #<<
    return [x for b in bits for x in ((-1, 1) if b == "1" else (1, -1))]
    #>>
def ami(bits):
    #<<
    pol, out = 1, []
    for b in bits:
        if b == "1":
            out += [pol, pol]; pol = -pol
        else:
            out += [0, 0]
    return out
    #>>
def transitions(sig): return sum(a != b for a, b in zip(sig, sig[1:]))
for s in ("0000000011111111", "1011001110"):
    print(s)
    for f in (nrz_l, nrz_i, manchester, ami):
        print(f"  {f.__name__:11s} transitions={transitions(f(s)):3d}")
m = manchester("00000000")
assert transitions(m) >= 15 and transitions(nrz_l("00000000")) == 0
assert "".join("+" if x > 0 else "-" if x < 0 else "0" for x in ami("1011001110")[::2]) == "+0-+00-+-0"
''',
    exercises=[("Write the AMI symbol string for 1011001110.", '''
print("".join("+" if x > 0 else "-" if x < 0 else "0" for x in ami("1011001110")[::2]))
''')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 3
lab(id="L05", chapter=3, title="Frame efficiency from a parameter file", tool="Python + CSV dataset", level="UG core", dataset="frame_efficiency.csv",
    objectives=["Separate useful payload from header, ACK and idle time", "Compute goodput", "State accounting assumptions"],
    background="Per exchange the link carries payload+header bytes, an ACK frame, and an inter-frame gap after each frame (counted in bit-times). Useful fraction = payload bits / total bit-times. Options, tunnels and offloads change real accounting.",
    procedure=["Read frame_efficiency.csv.", "bits_total = 8(payload+header+ack) + 2 x gap.", "fraction = 8 payload / bits_total; goodput = fraction x link rate.", "Report the best and worst parameter rows."],
    code=r'''
import csv, os
rows = list(csv.DictReader(open(os.path.join(DATA, "frame_efficiency.csv"))))
def efficiency(r):
    p, h, a, g = (float(r[k]) for k in ("payload_bytes", "header_bytes", "ack_bytes", "interframe_gap_bit_times"))
    #<<
    total = 8 * (p + h + a) + 2 * g
    return 8 * p / total
    #>>
res = [(efficiency(r), r) for r in rows]
for e, r in res[:5]:
    print(f"payload {r['payload_bytes']:>5s} B header {r['header_bytes']:>3s} B -> {e*100:5.1f} % -> goodput {e*float(r['link_rate_mbps']):.1f} Mbit/s")
best, worst = max(res, key=lambda t: t[0]), min(res, key=lambda t: t[0])
print("best :", round(best[0] * 100, 1), "%", best[1]); print("worst:", round(worst[0] * 100, 1), "%", worst[1])
assert 0 < worst[0] < best[0] < 1
''',
    exercises=[("How much better is the best row than the worst row (percentage points)?", 'print(round((best[0]-worst[0])*100, 1), "points")')], rubric=RUB)

lab(id="L06", chapter=3, title="Bit and byte stuffing round-trip", tool="Python", level="UG core",
    objectives=["Implement HDLC bit stuffing and PPP-style byte stuffing", "Prove stuffing is reversible on random data", "Measure average overhead"],
    background="HDLC inserts 0 after five consecutive 1s so the flag 01111110 never appears inside data. PPP-style byte stuffing escapes 0x7E and 0x7D with 0x7D followed by (byte XOR 0x20).",
    procedure=["Write bit_stuff/bit_unstuff and byte_stuff/byte_unstuff.", "Run 2000 random messages through both and assert recovery.", "Report mean overhead."],
    code=r'''
import random
def bit_stuff(s):
    out, run = [], 0
    for b in s:
        out.append(b); run = run + 1 if b == "1" else 0
        if run == 5: out.append("0"); run = 0
    return "".join(out)
def bit_unstuff(s):
    out, run, i = [], 0, 0
    while i < len(s):
        b = s[i]; out.append(b); run = run + 1 if b == "1" else 0
        if run == 5: i += 1; run = 0          # skip the stuffed 0
        i += 1
    return "".join(out)
def byte_stuff(data):
    #<<
    out = bytearray()
    for b in data:
        if b in (0x7E, 0x7D): out += bytes([0x7D, b ^ 0x20])
        else: out.append(b)
    return bytes(out)
    #>>
def byte_unstuff(data):
    #<<
    out, i = bytearray(), 0
    while i < len(data):
        if data[i] == 0x7D: out.append(data[i + 1] ^ 0x20); i += 2
        else: out.append(data[i]); i += 1
    return bytes(out)
    #>>
rnd = random.Random(1)
ob = oB = nb = nB = 0
for _ in range(2000):
    s = "".join(rnd.choice("01") for _ in range(200))
    assert bit_unstuff(bit_stuff(s)) == s
    ob += len(bit_stuff(s)) - len(s); nb += len(s)
    d = bytes(rnd.randrange(256) for _ in range(100))
    assert byte_unstuff(byte_stuff(d)) == d and 0x7E not in byte_stuff(d)
    oB += len(byte_stuff(d)) - len(d); nB += len(d)
print(f"bit stuffing overhead  {ob/nb*100:.2f} % (theory ~1.6 % for random bits)")
print(f"byte stuffing overhead {oB/nB*100:.2f} % (theory 2/256 = 0.78 %)")
''',
    exercises=[("Stuff the bit string 0111110111111 by hand and with code.", 'print(bit_stuff("0111110111111"))')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 4
lab(id="L07", chapter=4, title="Error-detection coverage experiment: parity vs checksum vs CRC", tool="Python", level="UG core",
    objectives=["Measure which injected errors escape each detector", "Explain why parity misses even numbers of errors", "Connect results to the theory"],
    background="A single parity bit misses every even-weight error pattern. The 16-bit Internet checksum can miss some multi-bit patterns. CRC-32 detects all 1-3 bit errors in short frames.",
    procedure=["Build 64-byte random messages with parity, checksum16 and CRC-32 appended.", "Flip k = 1, 2, 3 random distinct bits in the protected block.", "Count undetected corruptions over 20000 trials per k."],
    code=r'''
import random, zlib
def parity(b):   return bin(int.from_bytes(b, "big")).count("1") & 1
def csum16(b):
    if len(b) % 2: b += b"\0"
    s = sum((b[i] << 8) | b[i + 1] for i in range(0, len(b), 2))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF
def crc(b): return zlib.crc32(b)
rnd = random.Random(11)
def flip(msg, k):
    bits = rnd.sample(range(len(msg) * 8), k)
    m = bytearray(msg)
    for i in bits: m[i // 8] ^= 1 << (i % 8)
    return bytes(m)
N = 20000
print("k  parity  checksum16  crc32   (undetected out of", N, ")")
for k in (1, 2, 3):
    miss = {"p": 0, "c": 0, "r": 0}
    for _ in range(N):
        msg = bytes(rnd.randrange(256) for _ in range(64)); bad = flip(msg, k)
        #<<
        miss["p"] += parity(bad) == parity(msg)
        miss["c"] += csum16(bad) == csum16(msg)
        miss["r"] += crc(bad) == crc(msg)
        #>>
    print(f"{k}  {miss['p']:6d}  {miss['c']:10d}  {miss['r']:5d}")
    if k == 2: assert miss["p"] == N          # even errors always escape parity
    assert miss["r"] == 0                      # CRC-32 catches 1-3 bit errors in 64 bytes
''',
    exercises=[("Why does the checksum miss some 2-bit errors?", '''
# flip the same bit position in two different 16-bit words, one 0->1 and one 1->0: the sum is unchanged
m = bytearray(bytes(64)); m[1] = 1; m[3] = 0          # bit set in word 0 ...
m2 = bytearray(m); m2[1] = 0; m2[3] = 1               # ... moves to word 1
print("same checksum:", csum16(bytes(m)) == csum16(bytes(m2)), "- addition is commutative across words")
''')], rubric=RUB)

lab(id="L08", chapter=4, title="Run-length coding and entropy", tool="Python", level="UG core",
    objectives=["Implement RLE", "Compute entropy as a lower bound", "Show when RLE expands data"],
    background="RLE helps only when long runs exist; for data without runs it can double the size. Shannon entropy bounds lossless coding of a memoryless source.",
    procedure=["Write rle() and entropy().", "Compare AAAAABBBCC..., random letters and a repeated pattern.", "Report ratio and bound."],
    code=r'''
import math, random, collections
def rle(s):
    #<<
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        out.append(f"{j - i}{s[i]}"); i = j
    return "".join(out)
    #>>
def entropy(s):
    c = collections.Counter(s); n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values())
rnd = random.Random(5)
samples = {"runs": "A" * 40 + "B" * 30 + "C" * 20 + "D" * 10, "random": "".join(rnd.choice("ABCD") for _ in range(100)), "alternating": "AB" * 50}
for name, s in samples.items():
    e = rle(s)
    print(f"{name:12s} len {len(s):3d} -> RLE {len(e):3d} (x{len(s)/len(e):.2f})   entropy bound {entropy(s)*len(s)/8:6.1f} bytes vs raw {len(s)} bytes")
assert rle("AAAABBBCCD") == "4A3B2C1D" and len(rle(samples["alternating"])) > len(samples["alternating"])
''',
    exercises=[("What is the entropy (bits/symbol) of the 'runs' sample?", 'print(round(entropy(samples["runs"]), 4))')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 5
lab(id="L09", chapter=5, title="Build an Ethernet/IPv4/UDP frame by hand", tool="Python + Wireshark (device track)", level="UG core",
    objectives=["Assemble headers byte by byte", "Compute and verify the IPv4 header checksum", "Account for overhead at each layer"],
    background="Encapsulation wraps the application payload in UDP (8 B), IPv4 (20 B) and Ethernet (14 B + 4 B FCS). Addresses use documentation ranges (192.0.2.0/24, 198.51.100.0/24) and locally administered MACs.",
    procedure=["Pack the UDP header (ports, length, checksum 0 = not used in IPv4).", "Pack the IPv4 header with checksum zero, compute the Internet checksum, insert it.", "Prepend the Ethernet header and compute the FCS with CRC-32.", "Print each layer's length and the overhead percentage."],
    code=r'''
import struct, zlib, socket
def csum16(b):
    s = sum((b[i] << 8) | b[i + 1] for i in range(0, len(b), 2))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF
payload = b"hello CPE451"
udp = struct.pack("!HHHH", 40000, 5000, 8 + len(payload), 0) + payload
def ipv4(src, dst, proto, data):
    hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(data), 0x1234, 0x4000, 64, proto, 0, socket.inet_aton(src), socket.inet_aton(dst))
    #<<
    c = csum16(hdr)
    hdr = hdr[:10] + struct.pack("!H", c) + hdr[12:]
    #>>
    return hdr + data
ip = ipv4("192.0.2.10", "198.51.100.20", 17, udp)
eth_body = bytes.fromhex("02aabbccdd01") + bytes.fromhex("02aabbccdd02") + b"\x08\x00" + ip
frame = eth_body + struct.pack("<I", zlib.crc32(eth_body))
assert csum16(ip[:20]) == 0                      # a correct header checksums to zero
print("payload", len(payload), "B | UDP", len(udp), "B | IPv4", len(ip), "B | Ethernet frame", len(frame), "B")
print(f"overhead = {(len(frame)-len(payload))/len(frame)*100:.1f} % of the frame")
print("IPv4 header:", ip[:20].hex(" "))
''',
    exercises=[("What would the efficiency be with a 1000-byte payload?", 'print(round(1000/(1000+8+20+18)*100, 2), "%")')], rubric=RUB,
    device_track="""Wireshark track (template - not executed in the authoring environment)
1. Capture on loopback or a lab NIC; send a UDP datagram, e.g.  echo hello | nc -u 192.0.2.10 5000
2. Apply display filter:  udp.port == 5000
3. Expand Ethernet II, Internet Protocol and User Datagram Protocol; compare every field with this lab's byte dump.
4. Check 'Header checksum: ... [correct]' (enable Validate the IPv4 checksum if possible).
5. Evidence: screenshot with the three headers expanded.""")

lab(id="L10", chapter=5, title="Packet dissector: decode raw bytes layer by layer", tool="Python + Wireshark (device track)", level="UG core",
    objectives=["Parse Ethernet, IPv4 and UDP/TCP headers from bytes", "Check lengths and checksums", "Relate output to Wireshark's tree view"],
    background="A dissector walks the layers: EtherType 0x0800 -> IPv4 -> protocol 17 (UDP) or 6 (TCP). IHL gives the IPv4 header length in 32-bit words.",
    procedure=["Write parse_eth, parse_ip, parse_udp.", "Dissect the supplied frame.", "Assert parsed fields equal what was sent."],
    code=r'''
import struct, socket
def csum16(b):
    s = sum((b[i] << 8) | b[i + 1] for i in range(0, len(b), 2))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF
udp = struct.pack("!HHHH", 40000, 53, 8 + 4, 0) + b"ping"
h = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(udp), 7, 0, 64, 17, 0, socket.inet_aton("192.0.2.1"), socket.inet_aton("192.0.2.2"))
h = h[:10] + struct.pack("!H", csum16(h)) + h[12:]
frame = bytes.fromhex("02000000000a") + bytes.fromhex("02000000000b") + b"\x08\x00" + h + udp
def dissect(f):
    #<<
    dst, src, et = f[:6].hex(":"), f[6:12].hex(":"), struct.unpack("!H", f[12:14])[0]
    ip = f[14:]; ihl = (ip[0] & 15) * 4
    proto, s, d = ip[9], socket.inet_ntoa(ip[12:16]), socket.inet_ntoa(ip[16:20])
    ok = csum16(ip[:ihl]) == 0
    sp, dp, ln, _ = struct.unpack("!HHHH", ip[ihl:ihl + 8])
    return dict(eth=(src, dst, hex(et)), ip=(s, d, proto, ihl, ok), udp=(sp, dp, ln), data=ip[ihl + 8:])
    #>>
r = dissect(frame)
for k, v in r.items(): print(f"{k:5s}", v)
assert r["ip"][:2] == ("192.0.2.1", "192.0.2.2") and r["ip"][4] and r["udp"][1] == 53 and r["data"] == b"ping"
''',
    exercises=[("Which well-known service does destination port 53 indicate?", 'print("DNS")')], rubric=RUB,
    device_track="""Wireshark track (template)
1. Open any capture; select a UDP packet and compare 'Frame', 'Ethernet II', 'IPv4', 'UDP' with this dissector's output.
2. Use  Statistics > Protocol Hierarchy  and  Statistics > Conversations  to summarise traffic.
3. Display filters to practise:  dns | arp | tcp.flags.syn==1 | ip.addr==10.0.0.5""")

# ------------------------------------------------------------------------------------------ Chapter 6
lab(id="L11", chapter=6, title="TCP congestion window and RTO estimator", tool="Python", level="PG extension",
    objectives=["Trace cwnd through slow start, congestion avoidance and loss", "Implement the RFC 6298 estimator in the correct update order", "Separate raw RTO from the 1-second lower bound"],
    background="RFC 6298: RTTVAR' = (1-beta)RTTVAR + beta|SRTT - R| (using the OLD SRTT), then SRTT' = (1-alpha)SRTT + alpha R, RTO = SRTT' + max(G, 4 RTTVAR'). The first sample sets SRTT = R, RTTVAR = R/2. A stack then applies its minimum-RTO policy (RFC recommends 1 s). Operational stacks may implement other permitted policies.",
    procedure=["Implement rto_trace(samples, G).", "Simulate cwnd per RTT with loss at given rounds (Reno-style halving).", "Print traces and discuss the effect of the lower bound."],
    code=r'''
def rto_trace(samples, G=1.0):
    srtt = rttvar = None; out = []
    for R in samples:
        #<<
        if srtt is None:
            srtt, rttvar = R, R / 2
        else:
            rttvar = 0.75 * rttvar + 0.25 * abs(srtt - R)     # OLD srtt used here
            srtt = 0.875 * srtt + 0.125 * R
        raw = srtt + max(G, 4 * rttvar)
        #>>
        out.append((R, round(srtt, 2), round(rttvar, 2), round(raw, 2), max(raw, 1000.0)))
    return out
print("R(ms)  SRTT  RTTVAR  rawRTO  RTO with 1 s floor")
for row in rto_trace([100, 120, 90, 300, 110, 105]): print(*row, sep="  ")
def cwnd_trace(rounds, loss_at, ssthresh=32, iw=2):
    cw, ss, tr = iw, ssthresh, []
    for r in range(rounds):
        tr.append(cw)
        if r in loss_at: ss = max(cw // 2, 2); cw = ss
        elif cw < ss: cw = min(2 * cw, ss)
        else: cw += 1
    return tr
tr = cwnd_trace(20, {9})
print("cwnd per RTT:", tr)
assert tr[:6] == [2, 4, 8, 16, 32, 33] and tr[9] == 37 and tr[10] == 18
first = rto_trace([100])[0]; assert first[1] == 100 and first[2] == 50 and first[3] == 300
''',
    exercises=[("After the loss at round 9, what is ssthresh?", 'print(max(tr[9] // 2, 2))')], rubric=RUB)

lab(id="L12", chapter=6, title="Subnet calculator and VLSM planner", tool="Python + CSV dataset + Packet Tracer (device track)", level="UG core", dataset="campus_subnets.csv",
    objectives=["Validate proposed prefixes against growth", "Allocate non-overlapping VLSM blocks", "Produce an addressing table"],
    background="Hosts needed = ceil(current x (1 + growth)). A subnet of prefix /p offers 2^(32-p) - 2 usable hosts. Allocate largest first from the parent block so every block is aligned.",
    procedure=["Read campus_subnets.csv.", "Check each proposed prefix; compute the minimal prefix.", "Allocate from 10.20.0.0/20 largest-first; assert no overlaps."],
    code=r'''
import csv, math, ipaddress, os
rows = list(csv.DictReader(open(os.path.join(DATA, "campus_subnets.csv"))))
def need(r): return math.ceil(int(r["required_hosts_now"]) * (1 + float(r["growth_fraction"])))
def min_prefix(n):
    #<<
    return next(p for p in range(30, 0, -1) if 2 ** (32 - p) - 2 >= n)
    #>>
print("dept        need  proposed  minimal  verdict")
for r in rows:
    n, p = need(r), int(r["proposed_prefix"].strip("/"))
    print(f"{r['department']:10s} {n:5d}  {r['proposed_prefix']:>8s}  /{min_prefix(n):<6d}  {'OK' if p <= min_prefix(n) else 'TOO SMALL'}")
parent = ipaddress.ip_network("10.20.0.0/20"); cur = int(parent.network_address); plan = []
for r in sorted(rows, key=need, reverse=True):
    p = min_prefix(need(r)); net = ipaddress.ip_network((cur, p)); plan.append((r["department"], net)); cur += net.num_addresses
for i, (_, a) in enumerate(plan):
    assert a.subnet_of(parent) and all(not a.overlaps(b) for _, b in plan[i + 1:])
for d, n in plan: print(f"{d:10s} {str(n):16s} gateway {n.network_address + 1}  usable {n.num_addresses - 2}")
''',
    exercises=[("How many addresses of the /20 parent remain unallocated?", 'print(parent.num_addresses - sum(n.num_addresses for _, n in plan))')], rubric=RUB,
    device_track="""Packet Tracer / IOS template (not executed in the authoring environment)
Router(config)# interface g0/0.10
Router(config-subif)# encapsulation dot1Q 10
Router(config-subif)# ip address <gateway-of-dept-1> <mask>
! repeat one sub-interface per VLAN, then verify:  show ip interface brief ; ping between VLAN hosts""")

# ------------------------------------------------------------------------------------------ Chapter 7
lab(id="L13", chapter=7, title="Hamming and CRC library with exhaustive verification", tool="Python", level="UG core",
    objectives=["Implement Hamming(7,4) encode/decode", "Implement CRC by modulo-2 division", "Verify properties exhaustively rather than by example"],
    background="Hamming(7,4) (d_min = 3) corrects any single-bit error under the single-error assumption; two errors are mis-corrected. A CRC with r check bits detects every burst of length <= r.",
    procedure=["Implement encode/decode with positions p1 p2 d1 p3 d2 d3 d4.", "Flip every bit of every codeword and verify correction.", "For g = 10011 test every burst error of length <= 4 on a 15-bit frame."],
    code=r'''
def enc(d):
    c = [0] * 8; c[3], c[5], c[6], c[7] = map(int, d)
    #<<
    c[1] = c[3] ^ c[5] ^ c[7]; c[2] = c[3] ^ c[6] ^ c[7]; c[4] = c[5] ^ c[6] ^ c[7]
    #>>
    return "".join(map(str, c[1:]))
def dec(w):
    c = [0] + list(map(int, w))
    s = (c[4] ^ c[5] ^ c[6] ^ c[7]) * 4 + (c[2] ^ c[3] ^ c[6] ^ c[7]) * 2 + (c[1] ^ c[3] ^ c[5] ^ c[7])
    if s: c[s] ^= 1
    return f"{c[3]}{c[5]}{c[6]}{c[7]}"
for v in range(16):
    d = format(v, "04b"); w = enc(d)
    assert dec(w) == d
    for i in range(7):
        bad = list(w); bad[i] = "1" if bad[i] == "0" else "0"; assert dec("".join(bad)) == d
print("Hamming(7,4): all 16 words x 7 single-bit errors corrected")
def crc_rem(frame_int, g, glen):
    while frame_int.bit_length() >= glen: frame_int ^= g << (frame_int.bit_length() - glen)
    return frame_int
g, glen = 0b10011, 5
frame = (0b11010110111 << 4); frame |= crc_rem(frame, g, glen)
n = frame.bit_length()                      # 15-bit frame
assert crc_rem(frame, g, glen) == 0
missed = 0
for L in range(2, 5):
    for pos in range(n - L + 1):
        for mid in range(2 ** (L - 2)):
            burst = ((1 << (L - 1)) | (mid << 1) | 1) << pos
            missed += crc_rem(frame ^ burst, g, glen) == 0
print("bursts of length <= 4 missed by CRC (g=10011):", missed); assert missed == 0
''',
    exercises=[("What does Hamming(7,4) do with a 2-bit error? Demonstrate.", '''
w = list(enc("1011")); w[0] = "1" if w[0] == "0" else "0"; w[4] = "1" if w[4] == "0" else "0"
print("sent data 1011, decoded", dec("".join(w)), "- wrong: 2 errors exceed the single-error assumption")
''')], rubric=RUB)

lab(id="L14", chapter=7, title="ARQ simulator: stop-and-wait, Go-Back-N and Selective Repeat", tool="Python + CSV dataset", level="UG core", dataset="error_control_trials.csv",
    objectives=["Simulate three ARQ schemes with random frame loss", "Compare simulated efficiency with theory", "Analyse the synthetic error-control trial data"],
    background="With a = t_p/t_f and frame-loss probability p: stop-and-wait (1-p)/(1+2a); Go-Back-N with a full window (1-p)/(1+2ap); Selective Repeat 1-p. Each failed GBN attempt wastes 1+2a frame-times.",
    procedure=["Simulate N delivered frames per scheme, accumulating elapsed frame-times.", "Compare with the formulas (3 % tolerance).", "Summarise error_control_trials.csv: recovery rate and delay per scheme."],
    code=r'''
import random, csv, os, collections
def sim(scheme, p, a, N=60000, seed=3):
    rnd = random.Random(seed); t = 0.0
    for _ in range(N):
        while True:
            #<<
            ok = rnd.random() > p
            if scheme == "SW":   t += 1 + 2 * a                       # every attempt occupies a full round trip
            elif scheme == "GBN": t += 1 if ok else 1 + 2 * a            # failed attempt wastes the window
            else:                 t += 1                                 # SR retransmits only the bad frame
            #>>
            if ok: break
    return N / t
p, a = 0.1, 2.0
theory = {"SW": (1 - p) / (1 + 2 * a), "GBN": (1 - p) / (1 + 2 * a * p), "SR": 1 - p}
for s in ("SW", "GBN", "SR"):
    e = sim(s, p, a); print(f"{s:3s} simulated {e:.4f}  theory {theory[s]:.4f}")
    assert abs(e - theory[s]) / theory[s] < 0.03
agg = collections.defaultdict(lambda: [0, 0, []])
for r in csv.DictReader(open(os.path.join(DATA, "error_control_trials.csv"))):
    x = agg[r["scheme"]]; x[0] += int(r["frames_corrupted"]); x[1] += int(r["frames_recovered"]); x[2].append(float(r["mean_delay_ms"]))
print("scheme       recovery   mean delay (ms)   [synthetic data]")
for s, (c, rec, d) in agg.items(): print(f"{s:12s} {rec/c*100:7.1f} %   {sum(d)/len(d):10.2f}")
''',
    exercises=[("At p = 0.3, which scheme loses the most efficiency relative to p = 0.1 (theory)?", '''
for s, f in (("SW", lambda p: (1-p)/(1+2*a)), ("GBN", lambda p: (1-p)/(1+2*a*p)), ("SR", lambda p: 1-p)):
    print(s, round(f(0.1) - f(0.3), 4))
''')], rubric=RUB)

# ------------------------------------------------------------------------------------------ Chapter 8
lab(id="L15", chapter=8, title="Build a Huffman coder", tool="Python", level="UG core",
    objectives=["Construct a Huffman tree with a priority queue", "Encode and decode", "Compare with entropy and fixed-length coding"],
    background="Huffman coding is optimal among symbol-by-symbol prefix codes: H <= L_avg < H + 1. The total bit count does not depend on tie-breaking.",
    procedure=["Count symbols; merge the two smallest weights repeatedly.", "Read codes from the tree; encode the text; decode it back.", "Print the table, L_avg, H and the saving vs 8-bit ASCII."],
    code=r'''
import heapq, math, collections
text = "this is an example of a huffman tree for the cpe451 lab"
def build(freq):
    heap = [(f, i, s) for i, (s, f) in enumerate(sorted(freq.items()))]; heapq.heapify(heap); n = len(heap)
    while len(heap) > 1:
        #<<
        f1, _, a = heapq.heappop(heap); f2, _, b = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, n, (a, b))); n += 1
        #>>
    codes = {}
    def walk(t, pre):
        if isinstance(t, tuple): walk(t[0], pre + "0"); walk(t[1], pre + "1")
        else: codes[t] = pre or "0"
    walk(heap[0][2], ""); return codes
freq = collections.Counter(text); codes = build(freq)
bits = "".join(codes[c] for c in text)
inv = {v: k for k, v in codes.items()}; cur = out = ""
for b in bits:
    cur += b
    if cur in inv: out += inv[cur]; cur = ""
assert out == text
N = len(text); H = -sum(v / N * math.log2(v / N) for v in freq.values()); L = len(bits) / N
print(f"symbols {len(freq)}  text {N} chars  encoded {len(bits)} bits  (ASCII {8*N})  saving {(1-len(bits)/(8*N))*100:.1f} %")
print(f"entropy H = {H:.4f}  average length L = {L:.4f}  efficiency {H/L*100:.1f} %"); assert H <= L < H + 1
for c, code in sorted(codes.items(), key=lambda t: (len(t[1]), t[0])): print(repr(c), code)
''',
    exercises=[("What is the length of the longest code word?", 'print(max(len(c) for c in codes.values()))')], rubric=RUB)
