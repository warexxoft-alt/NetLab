# CPE 451 Practical Lab Manual (generated from the platform)

Device tracks (Packet Tracer / GNS3 / Wireshark / shell) are templates and were not executed in a native simulator by the authoring tool; validate before use.

## L01: Link performance analysis: capacity and saturation
*Chapter 1 - Foundations of Data Communication | Python + CSV dataset | UG core | 10 marks*

**Objectives**
- Load a synthetic throughput dataset and compute per-site capacity
- Identify the saturation 'knee' where throughput falls below offered load
- State assumptions and units

**Background**

Throughput follows offered load until the link saturates. The first offered load at which measured throughput is below 95 % of the offered load is a practical 'knee'. The dataset is synthetic (not real campus data).

**Procedure**
1. Read link_performance.csv with the csv module and convert numeric fields.
2. Group rows by site and sort by offered load.
3. For each site compute capacity = max measured throughput and the knee load.
4. Print a table and comment on which site saturates first.

**Starter code**
```python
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
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return out

rows = load(os.path.join(DATA, "link_performance.csv"))
res = saturation(rows)
print(f"{'site':14s} {'capacity Mbit/s':>16s} {'knee (offered Mbit/s)':>22s}")
for s, (c, k) in sorted(res.items()):
    print(f"{s:14s} {c:16.2f} {str(k):>22s}")
assert all(c > 0 for c, _ in res.values())

```
**Reference solution**
```python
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
        cap = max(r["measured_throughput_mbps"] for r in rs)
        knee = next((r["offered_load_mbps"] for r in rs if r["measured_throughput_mbps"] < 0.95 * r["offered_load_mbps"]), None)
        out[site] = (cap, knee)
    return out

rows = load(os.path.join(DATA, "link_performance.csv"))
res = saturation(rows)
print(f"{'site':14s} {'capacity Mbit/s':>16s} {'knee (offered Mbit/s)':>22s}")
for s, (c, k) in sorted(res.items()):
    print(f"{s:14s} {c:16.2f} {str(k):>22s}")
assert all(c > 0 for c, _ in res.values())

```
**Verified output**
```
site            capacity Mbit/s  knee (offered Mbit/s)
Administration            43.55                    5.0
Engineering               78.69                    5.0
Library                   59.08                   10.0
```
**Exercises and solutions**
- *Which site has the highest mean RTT, and what is it?*
```python
import statistics
mean_rtt = {}
for r in rows:
    mean_rtt.setdefault(r["site"], []).append(r["rtt_ms"])
worst = max(mean_rtt, key=lambda s: statistics.mean(mean_rtt[s]))
print(worst, round(statistics.mean(mean_rtt[worst]), 2), "ms")
```
```
Administration 19.38 ms
```
- *Report the highest packet-loss percentage in the dataset and where it occurs.*
```python
m = max(rows, key=lambda r: r["packet_loss_pct"])
print(m["site"], "at offered load", m["offered_load_mbps"], "Mbit/s ->", m["packet_loss_pct"], "% loss")
```
```
Administration at offered load 100.0 Mbit/s -> 6.752 % loss
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L02: Store-and-forward packet switching timeline
*Chapter 1 - Foundations of Data Communication | Python + Packet Tracer (device track) | UG core | 10 marks*

**Objectives**
- Simulate packets crossing k store-and-forward links
- Verify the (n + k - 1) x t pipeline formula
- Quantify the benefit of packetisation

**Background**

With equal packets of transmission time t over k links, the last packet finishes at (n + k - 1) t. Sending the message as one big packet takes k x n t.

**Procedure**
1. Create a matrix finish[i][j] = time packet i leaves link j.
2. A packet may start on link j only when it has arrived and the link is free.
3. Compare the result with the closed form and with a single large packet.

**Starter code**
```python
def timeline(n, k, t):
    finish = [[0.0] * k for _ in range(n)]
    for i in range(n):
        for j in range(k):
            # TODO: write your solution here (see the procedure and the hints)
            raise NotImplementedError('complete this block')
    return finish[-1][-1]

for n, k, t in [(1, 3, 1.0), (5, 3, 1.0), (10, 4, 0.5), (20, 5, 0.1)]:
    sim = timeline(n, k, t)
    formula = (n + k - 1) * t
    single = k * n * t
    print(f"n={n:2d} k={k} t={t}: simulated {sim:.2f}  formula {formula:.2f}  one big packet {single:.2f}")
    assert abs(sim - formula) < 1e-9

```
**Reference solution**
```python
def timeline(n, k, t):
    finish = [[0.0] * k for _ in range(n)]
    for i in range(n):
        for j in range(k):
            arrived = finish[i][j - 1] if j else 0.0
            link_free = finish[i - 1][j] if i else 0.0
            finish[i][j] = max(arrived, link_free) + t
    return finish[-1][-1]

for n, k, t in [(1, 3, 1.0), (5, 3, 1.0), (10, 4, 0.5), (20, 5, 0.1)]:
    sim = timeline(n, k, t)
    formula = (n + k - 1) * t
    single = k * n * t
    print(f"n={n:2d} k={k} t={t}: simulated {sim:.2f}  formula {formula:.2f}  one big packet {single:.2f}")
    assert abs(sim - formula) < 1e-9

```
**Verified output**
```
n= 1 k=3 t=1.0: simulated 3.00  formula 3.00  one big packet 3.00
n= 5 k=3 t=1.0: simulated 7.00  formula 7.00  one big packet 15.00
n=10 k=4 t=0.5: simulated 6.50  formula 6.50  one big packet 20.00
n=20 k=5 t=0.1: simulated 2.40  formula 2.40  one big packet 10.00
```
**Exercises and solutions**
- *How many times faster is 20-packet pipelining than sending one big packet over 5 links?*
```python
print(round(5 * 20 * 0.1 / timeline(20, 5, 0.1), 2), "x")
```
```
4.17 x
```
**Device track (template)**
```
Packet Tracer (template - not executed in the authoring environment)
1. Place 2 PCs, 2 switches, 1 router in a line; use copper straight-through cables.
2. PC0 192.168.1.10/24 gw 192.168.1.1 ; PC1 192.168.2.10/24 gw 192.168.2.1
3. Router:   interface g0/0 -> ip address 192.168.1.1 255.255.255.0 -> no shutdown
             interface g0/1 -> ip address 192.168.2.1 255.255.255.0 -> no shutdown
4. Simulation mode: send ICMP PC0 -> PC1 and note each device that stores and forwards the PDU.
5. Evidence: screenshot of the event list; ping statistics.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L03: Nyquist and Shannon capacity explorer
*Chapter 2 - Signals, Transmission Media and Communication Modes | Python | UG core | 10 marks*

**Objectives**
- Compute Nyquist and Shannon limits
- Observe that more levels cannot beat the Shannon limit
- Convert between dB and linear SNR

**Background**

Nyquist: C = 2B log2(L) for a noiseless channel. Shannon: C = B log2(1 + SNR). A real system is bounded by the smaller of the two.

**Procedure**
1. Implement nyquist(B, L) and shannon(B, snr_db).
2. For B = 3.1 kHz sweep SNR 10..40 dB and L = 2..64.
3. Find the number of levels at which Nyquist exceeds Shannon.

**Starter code**
```python
import math
def nyquist(B, L):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
def shannon(B, snr_db):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
B = 3100
print("SNR dB  Shannon bit/s  levels where Nyquist first exceeds it")
for snr in (10, 20, 30, 40):
    C = shannon(B, snr)
    L = next(l for l in (2 ** k for k in range(1, 20)) if nyquist(B, l) > C)
    print(f"{snr:5d} {C:14.0f} {L:8d}")
assert abs(shannon(3000, 30) - 29901.7) < 1 and nyquist(3000, 2) == 6000

```
**Reference solution**
```python
import math
def nyquist(B, L):
    return 2 * B * math.log2(L)
def shannon(B, snr_db):
    return B * math.log2(1 + 10 ** (snr_db / 10))
B = 3100
print("SNR dB  Shannon bit/s  levels where Nyquist first exceeds it")
for snr in (10, 20, 30, 40):
    C = shannon(B, snr)
    L = next(l for l in (2 ** k for k in range(1, 20)) if nyquist(B, l) > C)
    print(f"{snr:5d} {C:14.0f} {L:8d}")
assert abs(shannon(3000, 30) - 29901.7) < 1 and nyquist(3000, 2) == 6000

```
**Verified output**
```
SNR dB  Shannon bit/s  levels where Nyquist first exceeds it
   10          10724        4
   20          20640       16
   30          30898       32
   40          41192      128
```
**Exercises and solutions**
- *What SNR (dB) is required to reach 56 kbit/s on 3100 Hz?*
```python
need = 2 ** (56000 / 3100) - 1
print(round(10 * math.log10(need), 2), "dB")
```
```
54.38 dB
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L04: Line-coding generator: NRZ, Manchester and AMI
*Chapter 2 - Signals, Transmission Media and Communication Modes | Python + matplotlib | UG core | 10 marks*

**Objectives**
- Encode bit strings with NRZ-L, NRZ-I, Manchester and AMI
- Count signal transitions and relate them to clock recovery
- Plot waveforms

**Background**

Manchester (convention used here: 1 = low-to-high mid-bit, 0 = high-to-low) guarantees a transition in every bit. NRZ-L can stay flat for long runs. AMI alternates the polarity of 1s.

**Procedure**
1. Return each code as a list of half-bit levels (+1/-1/0).
2. Count transitions between successive half-bits.
3. Test with 0000000011111111 and 1011001110.

**Starter code**
```python
def nrz_l(bits):  return [1 if b == "1" else -1 for b in bits for _ in (0, 1)]
def nrz_i(bits):
    lvl, out = -1, []
    for b in bits:
        if b == "1": lvl = -lvl
        out += [lvl, lvl]
    return out
def manchester(bits):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
def ami(bits):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
def transitions(sig): return sum(a != b for a, b in zip(sig, sig[1:]))
for s in ("0000000011111111", "1011001110"):
    print(s)
    for f in (nrz_l, nrz_i, manchester, ami):
        print(f"  {f.__name__:11s} transitions={transitions(f(s)):3d}")
m = manchester("00000000")
assert transitions(m) >= 15 and transitions(nrz_l("00000000")) == 0
assert "".join("+" if x > 0 else "-" if x < 0 else "0" for x in ami("1011001110")[::2]) == "+0-+00-+-0"

```
**Reference solution**
```python
def nrz_l(bits):  return [1 if b == "1" else -1 for b in bits for _ in (0, 1)]
def nrz_i(bits):
    lvl, out = -1, []
    for b in bits:
        if b == "1": lvl = -lvl
        out += [lvl, lvl]
    return out
def manchester(bits):
    return [x for b in bits for x in ((-1, 1) if b == "1" else (1, -1))]
def ami(bits):
    pol, out = 1, []
    for b in bits:
        if b == "1":
            out += [pol, pol]; pol = -pol
        else:
            out += [0, 0]
    return out
def transitions(sig): return sum(a != b for a, b in zip(sig, sig[1:]))
for s in ("0000000011111111", "1011001110"):
    print(s)
    for f in (nrz_l, nrz_i, manchester, ami):
        print(f"  {f.__name__:11s} transitions={transitions(f(s)):3d}")
m = manchester("00000000")
assert transitions(m) >= 15 and transitions(nrz_l("00000000")) == 0
assert "".join("+" if x > 0 else "-" if x < 0 else "0" for x in ami("1011001110")[::2]) == "+0-+00-+-0"

```
**Verified output**
```
0000000011111111
  nrz_l       transitions=  1
  nrz_i       transitions=  8
  manchester  transitions= 30
  ami         transitions=  8
1011001110
  nrz_l       transitions=  5
  nrz_i       transitions=  5
  manchester  transitions= 14
  ami         transitions=  8
```
**Exercises and solutions**
- *Write the AMI symbol string for 1011001110.*
```python
print("".join("+" if x > 0 else "-" if x < 0 else "0" for x in ami("1011001110")[::2]))
```
```
+0-+00-+-0
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L05: Frame efficiency from a parameter file
*Chapter 3 - Serial Transmission, Synchronisation and Efficiency | Python + CSV dataset | UG core | 10 marks*

**Objectives**
- Separate useful payload from header, ACK and idle time
- Compute goodput
- State accounting assumptions

**Background**

Per exchange the link carries payload+header bytes, an ACK frame, and an inter-frame gap after each frame (counted in bit-times). Useful fraction = payload bits / total bit-times. Options, tunnels and offloads change real accounting.

**Procedure**
1. Read frame_efficiency.csv.
2. bits_total = 8(payload+header+ack) + 2 x gap.
3. fraction = 8 payload / bits_total; goodput = fraction x link rate.
4. Report the best and worst parameter rows.

**Starter code**
```python
import csv, os
rows = list(csv.DictReader(open(os.path.join(DATA, "frame_efficiency.csv"))))
def efficiency(r):
    p, h, a, g = (float(r[k]) for k in ("payload_bytes", "header_bytes", "ack_bytes", "interframe_gap_bit_times"))
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
res = [(efficiency(r), r) for r in rows]
for e, r in res[:5]:
    print(f"payload {r['payload_bytes']:>5s} B header {r['header_bytes']:>3s} B -> {e*100:5.1f} % -> goodput {e*float(r['link_rate_mbps']):.1f} Mbit/s")
best, worst = max(res, key=lambda t: t[0]), min(res, key=lambda t: t[0])
print("best :", round(best[0] * 100, 1), "%", best[1]); print("worst:", round(worst[0] * 100, 1), "%", worst[1])
assert 0 < worst[0] < best[0] < 1

```
**Reference solution**
```python
import csv, os
rows = list(csv.DictReader(open(os.path.join(DATA, "frame_efficiency.csv"))))
def efficiency(r):
    p, h, a, g = (float(r[k]) for k in ("payload_bytes", "header_bytes", "ack_bytes", "interframe_gap_bit_times"))
    total = 8 * (p + h + a) + 2 * g
    return 8 * p / total
res = [(efficiency(r), r) for r in rows]
for e, r in res[:5]:
    print(f"payload {r['payload_bytes']:>5s} B header {r['header_bytes']:>3s} B -> {e*100:5.1f} % -> goodput {e*float(r['link_rate_mbps']):.1f} Mbit/s")
best, worst = max(res, key=lambda t: t[0]), min(res, key=lambda t: t[0])
print("best :", round(best[0] * 100, 1), "%", best[1]); print("worst:", round(worst[0] * 100, 1), "%", worst[1])
assert 0 < worst[0] < best[0] < 1

```
**Verified output**
```
payload   256 B header  20 B ->  80.0 % -> goodput 80.0 Mbit/s
payload   256 B header  40 B ->  75.3 % -> goodput 75.3 Mbit/s
payload   256 B header  60 B ->  71.1 % -> goodput 71.1 Mbit/s
payload   512 B header  20 B ->  88.9 % -> goodput 88.9 Mbit/s
payload   512 B header  40 B ->  85.9 % -> goodput 85.9 Mbit/s
best : 95.6 % {'payload_bytes': '1400', 'header_bytes': '20', 'ack_bytes': '20', 'interframe_gap_bit_times': '96', 'link_rate_mbps': '100'}
worst: 71.1 % {'payload_bytes': '256', 'header_bytes': '60', 'ack_bytes': '20', 'interframe_gap_bit_times': '96', 'link_rate_mbps': '100'}
```
**Exercises and solutions**
- *How much better is the best row than the worst row (percentage points)?*
```python
print(round((best[0]-worst[0])*100, 1), "points")
```
```
24.5 points
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L06: Bit and byte stuffing round-trip
*Chapter 3 - Serial Transmission, Synchronisation and Efficiency | Python | UG core | 10 marks*

**Objectives**
- Implement HDLC bit stuffing and PPP-style byte stuffing
- Prove stuffing is reversible on random data
- Measure average overhead

**Background**

HDLC inserts 0 after five consecutive 1s so the flag 01111110 never appears inside data. PPP-style byte stuffing escapes 0x7E and 0x7D with 0x7D followed by (byte XOR 0x20).

**Procedure**
1. Write bit_stuff/bit_unstuff and byte_stuff/byte_unstuff.
2. Run 2000 random messages through both and assert recovery.
3. Report mean overhead.

**Starter code**
```python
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
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
def byte_unstuff(data):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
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
    out = bytearray()
    for b in data:
        if b in (0x7E, 0x7D): out += bytes([0x7D, b ^ 0x20])
        else: out.append(b)
    return bytes(out)
def byte_unstuff(data):
    out, i = bytearray(), 0
    while i < len(data):
        if data[i] == 0x7D: out.append(data[i + 1] ^ 0x20); i += 2
        else: out.append(data[i]); i += 1
    return bytes(out)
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

```
**Verified output**
```
bit stuffing overhead  1.58 % (theory ~1.6 % for random bits)
byte stuffing overhead 0.80 % (theory 2/256 = 0.78 %)
```
**Exercises and solutions**
- *Stuff the bit string 0111110111111 by hand and with code.*
```python
print(bit_stuff("0111110111111"))
```
```
011111001111101
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L07: Error-detection coverage experiment: parity vs checksum vs CRC
*Chapter 6 - Error Detection, Forward Correction and Feedback Control | Python | UG core | 10 marks*

**Objectives**
- Measure which injected errors escape each detector
- Explain why parity misses even numbers of errors
- Connect results to the theory

**Background**

A single parity bit misses every even-weight error pattern. The 16-bit Internet checksum can miss some multi-bit patterns. CRC-32 detects all 1-3 bit errors in short frames.

**Procedure**
1. Build 64-byte random messages with parity, checksum16 and CRC-32 appended.
2. Flip k = 1, 2, 3 random distinct bits in the protected block.
3. Count undetected corruptions over 20000 trials per k.

**Starter code**
```python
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
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    print(f"{k}  {miss['p']:6d}  {miss['c']:10d}  {miss['r']:5d}")
    if k == 2: assert miss["p"] == N          # even errors always escape parity
    assert miss["r"] == 0                      # CRC-32 catches 1-3 bit errors in 64 bytes

```
**Reference solution**
```python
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
        miss["p"] += parity(bad) == parity(msg)
        miss["c"] += csum16(bad) == csum16(msg)
        miss["r"] += crc(bad) == crc(msg)
    print(f"{k}  {miss['p']:6d}  {miss['c']:10d}  {miss['r']:5d}")
    if k == 2: assert miss["p"] == N          # even errors always escape parity
    assert miss["r"] == 0                      # CRC-32 catches 1-3 bit errors in 64 bytes

```
**Verified output**
```
k  parity  checksum16  crc32   (undetected out of 20000 )
1       0           0      0
2   20000         653      0
3       0          53      0
```
**Exercises and solutions**
- *Why does the checksum miss some 2-bit errors?*
```python
# flip the same bit position in two different 16-bit words, one 0->1 and one 1->0: the sum is unchanged
m = bytearray(bytes(64)); m[1] = 1; m[3] = 0          # bit set in word 0 ...
m2 = bytearray(m); m2[1] = 0; m2[3] = 1               # ... moves to word 1
print("same checksum:", csum16(bytes(m)) == csum16(bytes(m2)), "- addition is commutative across words")
```
```
same checksum: True - addition is commutative across words
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L08: Run-length coding and entropy
*Chapter 7 - Lossless Compression: Huffman and Adaptive Coding | Python | UG core | 10 marks*

**Objectives**
- Implement RLE
- Compute entropy as a lower bound
- Show when RLE expands data

**Background**

RLE helps only when long runs exist; for data without runs it can double the size. Shannon entropy bounds lossless coding of a memoryless source.

**Procedure**
1. Write rle() and entropy().
2. Compare AAAAABBBCC..., random letters and a repeated pattern.
3. Report ratio and bound.

**Starter code**
```python
import math, random, collections
def rle(s):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
def entropy(s):
    c = collections.Counter(s); n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values())
rnd = random.Random(5)
samples = {"runs": "A" * 40 + "B" * 30 + "C" * 20 + "D" * 10, "random": "".join(rnd.choice("ABCD") for _ in range(100)), "alternating": "AB" * 50}
for name, s in samples.items():
    e = rle(s)
    print(f"{name:12s} len {len(s):3d} -> RLE {len(e):3d} (x{len(s)/len(e):.2f})   entropy bound {entropy(s)*len(s)/8:6.1f} bytes vs raw {len(s)} bytes")
assert rle("AAAABBBCCD") == "4A3B2C1D" and len(rle(samples["alternating"])) > len(samples["alternating"])

```
**Reference solution**
```python
import math, random, collections
def rle(s):
    out, i = [], 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]: j += 1
        out.append(f"{j - i}{s[i]}"); i = j
    return "".join(out)
def entropy(s):
    c = collections.Counter(s); n = len(s)
    return -sum(v / n * math.log2(v / n) for v in c.values())
rnd = random.Random(5)
samples = {"runs": "A" * 40 + "B" * 30 + "C" * 20 + "D" * 10, "random": "".join(rnd.choice("ABCD") for _ in range(100)), "alternating": "AB" * 50}
for name, s in samples.items():
    e = rle(s)
    print(f"{name:12s} len {len(s):3d} -> RLE {len(e):3d} (x{len(s)/len(e):.2f})   entropy bound {entropy(s)*len(s)/8:6.1f} bytes vs raw {len(s)} bytes")
assert rle("AAAABBBCCD") == "4A3B2C1D" and len(rle(samples["alternating"])) > len(samples["alternating"])

```
**Verified output**
```
runs         len 100 -> RLE  12 (x8.33)   entropy bound   23.1 bytes vs raw 100 bytes
random       len 100 -> RLE 154 (x0.65)   entropy bound   24.6 bytes vs raw 100 bytes
alternating  len 100 -> RLE 200 (x0.50)   entropy bound   12.5 bytes vs raw 100 bytes
```
**Exercises and solutions**
- *What is the entropy (bits/symbol) of the 'runs' sample?*
```python
print(round(entropy(samples["runs"]), 4))
```
```
1.8464
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L09: Build an Ethernet/IPv4/UDP frame by hand
*Chapter 4 - Protocols, OSI and TCP/IP Architecture | Python + Wireshark (device track) | UG core | 10 marks*

**Objectives**
- Assemble headers byte by byte
- Compute and verify the IPv4 header checksum
- Account for overhead at each layer

**Background**

Encapsulation wraps the application payload in UDP (8 B), IPv4 (20 B) and Ethernet (14 B + 4 B FCS). Addresses use documentation ranges (192.0.2.0/24, 198.51.100.0/24) and locally administered MACs.

**Procedure**
1. Pack the UDP header (ports, length, checksum 0 = not used in IPv4).
2. Pack the IPv4 header with checksum zero, compute the Internet checksum, insert it.
3. Prepend the Ethernet header and compute the FCS with CRC-32.
4. Print each layer's length and the overhead percentage.

**Starter code**
```python
import struct, zlib, socket
def csum16(b):
    s = sum((b[i] << 8) | b[i + 1] for i in range(0, len(b), 2))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF
payload = b"hello CPE451"
udp = struct.pack("!HHHH", 40000, 5000, 8 + len(payload), 0) + payload
def ipv4(src, dst, proto, data):
    hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(data), 0x1234, 0x4000, 64, proto, 0, socket.inet_aton(src), socket.inet_aton(dst))
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
    return hdr + data
ip = ipv4("192.0.2.10", "198.51.100.20", 17, udp)
eth_body = bytes.fromhex("02aabbccdd01") + bytes.fromhex("02aabbccdd02") + b"\x08\x00" + ip
frame = eth_body + struct.pack("<I", zlib.crc32(eth_body))
assert csum16(ip[:20]) == 0                      # a correct header checksums to zero
print("payload", len(payload), "B | UDP", len(udp), "B | IPv4", len(ip), "B | Ethernet frame", len(frame), "B")
print(f"overhead = {(len(frame)-len(payload))/len(frame)*100:.1f} % of the frame")
print("IPv4 header:", ip[:20].hex(" "))

```
**Reference solution**
```python
import struct, zlib, socket
def csum16(b):
    s = sum((b[i] << 8) | b[i + 1] for i in range(0, len(b), 2))
    while s >> 16: s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF
payload = b"hello CPE451"
udp = struct.pack("!HHHH", 40000, 5000, 8 + len(payload), 0) + payload
def ipv4(src, dst, proto, data):
    hdr = struct.pack("!BBHHHBBH4s4s", 0x45, 0, 20 + len(data), 0x1234, 0x4000, 64, proto, 0, socket.inet_aton(src), socket.inet_aton(dst))
    c = csum16(hdr)
    hdr = hdr[:10] + struct.pack("!H", c) + hdr[12:]
    return hdr + data
ip = ipv4("192.0.2.10", "198.51.100.20", 17, udp)
eth_body = bytes.fromhex("02aabbccdd01") + bytes.fromhex("02aabbccdd02") + b"\x08\x00" + ip
frame = eth_body + struct.pack("<I", zlib.crc32(eth_body))
assert csum16(ip[:20]) == 0                      # a correct header checksums to zero
print("payload", len(payload), "B | UDP", len(udp), "B | IPv4", len(ip), "B | Ethernet frame", len(frame), "B")
print(f"overhead = {(len(frame)-len(payload))/len(frame)*100:.1f} % of the frame")
print("IPv4 header:", ip[:20].hex(" "))

```
**Verified output**
```
payload 12 B | UDP 20 B | IPv4 40 B | Ethernet frame 58 B
overhead = 79.3 % of the frame
IPv4 header: 45 00 00 28 12 34 40 00 40 11 3c 3f c0 00 02 0a c6 33 64 14
```
**Exercises and solutions**
- *What would the efficiency be with a 1000-byte payload?*
```python
print(round(1000/(1000+8+20+18)*100, 2), "%")
```
```
95.6 %
```
**Device track (template)**
```
Wireshark track (template - not executed in the authoring environment)
1. Capture on loopback or a lab NIC; send a UDP datagram, e.g.  echo hello | nc -u 192.0.2.10 5000
2. Apply display filter:  udp.port == 5000
3. Expand Ethernet II, Internet Protocol and User Datagram Protocol; compare every field with this lab's byte dump.
4. Check 'Header checksum: ... [correct]' (enable Validate the IPv4 checksum if possible).
5. Evidence: screenshot with the three headers expanded.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L10: Packet dissector: decode raw bytes layer by layer
*Chapter 4 - Protocols, OSI and TCP/IP Architecture | Python + Wireshark (device track) | UG core | 10 marks*

**Objectives**
- Parse Ethernet, IPv4 and UDP/TCP headers from bytes
- Check lengths and checksums
- Relate output to Wireshark's tree view

**Background**

A dissector walks the layers: EtherType 0x0800 -> IPv4 -> protocol 17 (UDP) or 6 (TCP). IHL gives the IPv4 header length in 32-bit words.

**Procedure**
1. Write parse_eth, parse_ip, parse_udp.
2. Dissect the supplied frame.
3. Assert parsed fields equal what was sent.

**Starter code**
```python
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
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
r = dissect(frame)
for k, v in r.items(): print(f"{k:5s}", v)
assert r["ip"][:2] == ("192.0.2.1", "192.0.2.2") and r["ip"][4] and r["udp"][1] == 53 and r["data"] == b"ping"

```
**Reference solution**
```python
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
    dst, src, et = f[:6].hex(":"), f[6:12].hex(":"), struct.unpack("!H", f[12:14])[0]
    ip = f[14:]; ihl = (ip[0] & 15) * 4
    proto, s, d = ip[9], socket.inet_ntoa(ip[12:16]), socket.inet_ntoa(ip[16:20])
    ok = csum16(ip[:ihl]) == 0
    sp, dp, ln, _ = struct.unpack("!HHHH", ip[ihl:ihl + 8])
    return dict(eth=(src, dst, hex(et)), ip=(s, d, proto, ihl, ok), udp=(sp, dp, ln), data=ip[ihl + 8:])
r = dissect(frame)
for k, v in r.items(): print(f"{k:5s}", v)
assert r["ip"][:2] == ("192.0.2.1", "192.0.2.2") and r["ip"][4] and r["udp"][1] == 53 and r["data"] == b"ping"

```
**Verified output**
```
eth   ('02:00:00:00:00:0b', '02:00:00:00:00:0a', '0x800')
ip    ('192.0.2.1', '192.0.2.2', 17, 20, True)
udp   (40000, 53, 12)
data  b'ping'
```
**Exercises and solutions**
- *Which well-known service does destination port 53 indicate?*
```python
print("DNS")
```
```
DNS
```
**Device track (template)**
```
Wireshark track (template)
1. Open any capture; select a UDP packet and compare 'Frame', 'Ethernet II', 'IPv4', 'UDP' with this dissector's output.
2. Use  Statistics > Protocol Hierarchy  and  Statistics > Conversations  to summarise traffic.
3. Display filters to practise:  dns | arp | tcp.flags.syn==1 | ip.addr==10.0.0.5
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L11: TCP congestion window and RTO estimator
*Chapter 5 - Transport Protocols, Session Services and Reliable Delivery | Python | PG extension | 10 marks*

**Objectives**
- Trace cwnd through slow start, congestion avoidance and loss
- Implement the RFC 6298 estimator in the correct update order
- Separate raw RTO from the 1-second lower bound

**Background**

RFC 6298: RTTVAR' = (1-beta)RTTVAR + beta|SRTT - R| (using the OLD SRTT), then SRTT' = (1-alpha)SRTT + alpha R, RTO = SRTT' + max(G, 4 RTTVAR'). The first sample sets SRTT = R, RTTVAR = R/2. A stack then applies its minimum-RTO policy (RFC recommends 1 s). Operational stacks may implement other permitted policies.

**Procedure**
1. Implement rto_trace(samples, G).
2. Simulate cwnd per RTT with loss at given rounds (Reno-style halving).
3. Print traces and discuss the effect of the lower bound.

**Starter code**
```python
def rto_trace(samples, G=1.0):
    srtt = rttvar = None; out = []
    for R in samples:
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
def rto_trace(samples, G=1.0):
    srtt = rttvar = None; out = []
    for R in samples:
        if srtt is None:
            srtt, rttvar = R, R / 2
        else:
            rttvar = 0.75 * rttvar + 0.25 * abs(srtt - R)     # OLD srtt used here
            srtt = 0.875 * srtt + 0.125 * R
        raw = srtt + max(G, 4 * rttvar)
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

```
**Verified output**
```
R(ms)  SRTT  RTTVAR  rawRTO  RTO with 1 s floor
100  100  50.0  300.0  1000.0
120  102.5  42.5  272.5  1000.0
90  100.94  35.0  240.94  1000.0
300  125.82  76.02  429.88  1000.0
110  123.84  60.97  367.71  1000.0
105  121.49  50.44  323.23  1000.0
cwnd per RTT: [2, 4, 8, 16, 32, 33, 34, 35, 36, 37, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27]
```
**Exercises and solutions**
- *After the loss at round 9, what is ssthresh?*
```python
print(max(tr[9] // 2, 2))
```
```
18
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L12: Subnet calculator and VLSM planner
*Chapter 9 - IPv4, IPv6 and Subnet Design | Python + CSV dataset + Packet Tracer (device track) | UG core | 10 marks*

**Objectives**
- Validate proposed prefixes against growth
- Allocate non-overlapping VLSM blocks
- Produce an addressing table

**Background**

Hosts needed = ceil(current x (1 + growth)). A subnet of prefix /p offers 2^(32-p) - 2 usable hosts. Allocate largest first from the parent block so every block is aligned.

**Procedure**
1. Read campus_subnets.csv.
2. Check each proposed prefix; compute the minimal prefix.
3. Allocate from 10.20.0.0/20 largest-first; assert no overlaps.

**Starter code**
```python
import csv, math, ipaddress, os
rows = list(csv.DictReader(open(os.path.join(DATA, "campus_subnets.csv"))))
def need(r): return math.ceil(int(r["required_hosts_now"]) * (1 + float(r["growth_fraction"])))
def min_prefix(n):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import csv, math, ipaddress, os
rows = list(csv.DictReader(open(os.path.join(DATA, "campus_subnets.csv"))))
def need(r): return math.ceil(int(r["required_hosts_now"]) * (1 + float(r["growth_fraction"])))
def min_prefix(n):
    return next(p for p in range(30, 0, -1) if 2 ** (32 - p) - 2 >= n)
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

```
**Verified output**
```
dept        need  proposed  minimal  verdict
Students     500       /23  /23      OK
Staff        144       /24  /24      OK
Laboratories   244       /24  /24      OK
IoT          330       /23  /23      OK
Guest        420       /23  /23      OK
Students   10.20.0.0/23     gateway 10.20.0.1  usable 510
Guest      10.20.2.0/23     gateway 10.20.2.1  usable 510
IoT        10.20.4.0/23     gateway 10.20.4.1  usable 510
Laboratories 10.20.6.0/24     gateway 10.20.6.1  usable 254
Staff      10.20.7.0/24     gateway 10.20.7.1  usable 254
```
**Exercises and solutions**
- *How many addresses of the /20 parent remain unallocated?*
```python
print(parent.num_addresses - sum(n.num_addresses for _, n in plan))
```
```
2048
```
**Device track (template)**
```
Packet Tracer / IOS template (not executed in the authoring environment)
Router(config)# interface g0/0.10
Router(config-subif)# encapsulation dot1Q 10
Router(config-subif)# ip address <gateway-of-dept-1> <mask>
! repeat one sub-interface per VLAN, then verify:  show ip interface brief ; ping between VLAN hosts
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L13: Hamming and CRC library with exhaustive verification
*Chapter 6 - Error Detection, Forward Correction and Feedback Control | Python | UG core | 10 marks*

**Objectives**
- Implement Hamming(7,4) encode/decode
- Implement CRC by modulo-2 division
- Verify properties exhaustively rather than by example

**Background**

Hamming(7,4) (d_min = 3) corrects any single-bit error under the single-error assumption; two errors are mis-corrected. A CRC with r check bits detects every burst of length <= r.

**Procedure**
1. Implement encode/decode with positions p1 p2 d1 p3 d2 d3 d4.
2. Flip every bit of every codeword and verify correction.
3. For g = 10011 test every burst error of length <= 4 on a 15-bit frame.

**Starter code**
```python
def enc(d):
    c = [0] * 8; c[3], c[5], c[6], c[7] = map(int, d)
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
def enc(d):
    c = [0] * 8; c[3], c[5], c[6], c[7] = map(int, d)
    c[1] = c[3] ^ c[5] ^ c[7]; c[2] = c[3] ^ c[6] ^ c[7]; c[4] = c[5] ^ c[6] ^ c[7]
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

```
**Verified output**
```
Hamming(7,4): all 16 words x 7 single-bit errors corrected
bursts of length <= 4 missed by CRC (g=10011): 0
```
**Exercises and solutions**
- *What does Hamming(7,4) do with a 2-bit error? Demonstrate.*
```python
w = list(enc("1011")); w[0] = "1" if w[0] == "0" else "0"; w[4] = "1" if w[4] == "0" else "0"
print("sent data 1011, decoded", dec("".join(w)), "- wrong: 2 errors exceed the single-error assumption")
```
```
sent data 1011, decoded 1111 - wrong: 2 errors exceed the single-error assumption
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L14: ARQ simulator: stop-and-wait, Go-Back-N and Selective Repeat
*Chapter 6 - Error Detection, Forward Correction and Feedback Control | Python + CSV dataset | UG core | 10 marks*

**Objectives**
- Simulate three ARQ schemes with random frame loss
- Compare simulated efficiency with theory
- Analyse the synthetic error-control trial data

**Background**

With a = t_p/t_f and frame-loss probability p: stop-and-wait (1-p)/(1+2a); Go-Back-N with a full window (1-p)/(1+2ap); Selective Repeat 1-p. Each failed GBN attempt wastes 1+2a frame-times.

**Procedure**
1. Simulate N delivered frames per scheme, accumulating elapsed frame-times.
2. Compare with the formulas (3 % tolerance).
3. Summarise error_control_trials.csv: recovery rate and delay per scheme.

**Starter code**
```python
import random, csv, os, collections
def sim(scheme, p, a, N=60000, seed=3):
    rnd = random.Random(seed); t = 0.0
    for _ in range(N):
        while True:
            # TODO: write your solution here (see the procedure and the hints)
            raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import random, csv, os, collections
def sim(scheme, p, a, N=60000, seed=3):
    rnd = random.Random(seed); t = 0.0
    for _ in range(N):
        while True:
            ok = rnd.random() > p
            if scheme == "SW":   t += 1 + 2 * a                       # every attempt occupies a full round trip
            elif scheme == "GBN": t += 1 if ok else 1 + 2 * a            # failed attempt wastes the window
            else:                 t += 1                                 # SR retransmits only the bad frame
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

```
**Verified output**
```
SW  simulated 0.1801  theory 0.1800
GBN simulated 0.6442  theory 0.6429
SR  simulated 0.9005  theory 0.9000
scheme       recovery   mean delay (ms)   [synthetic data]
Parity          88.4 %         2.00
CRC-16          87.1 %         3.28
ARQ             80.0 %        17.73
FEC             80.5 %         7.37
```
**Exercises and solutions**
- *At p = 0.3, which scheme loses the most efficiency relative to p = 0.1 (theory)?*
```python
for s, f in (("SW", lambda p: (1-p)/(1+2*a)), ("GBN", lambda p: (1-p)/(1+2*a*p)), ("SR", lambda p: 1-p)):
    print(s, round(f(0.1) - f(0.3), 4))
```
```
SW 0.04
GBN 0.3247
SR 0.2
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L15: Build a Huffman coder
*Chapter 7 - Lossless Compression: Huffman and Adaptive Coding | Python | UG core | 10 marks*

**Objectives**
- Construct a Huffman tree with a priority queue
- Encode and decode
- Compare with entropy and fixed-length coding

**Background**

Huffman coding is optimal among symbol-by-symbol prefix codes: H <= L_avg < H + 1. The total bit count does not depend on tie-breaking.

**Procedure**
1. Count symbols; merge the two smallest weights repeatedly.
2. Read codes from the tree; encode the text; decode it back.
3. Print the table, L_avg, H and the saving vs 8-bit ASCII.

**Starter code**
```python
import heapq, math, collections
text = "this is an example of a huffman tree for the cpe451 lab"
def build(freq):
    heap = [(f, i, s) for i, (s, f) in enumerate(sorted(freq.items()))]; heapq.heapify(heap); n = len(heap)
    while len(heap) > 1:
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import heapq, math, collections
text = "this is an example of a huffman tree for the cpe451 lab"
def build(freq):
    heap = [(f, i, s) for i, (s, f) in enumerate(sorted(freq.items()))]; heapq.heapify(heap); n = len(heap)
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap); f2, _, b = heapq.heappop(heap)
        heapq.heappush(heap, (f1 + f2, n, (a, b))); n += 1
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

```
**Verified output**
```
symbols 21  text 55 chars  encoded 221 bits  (ASCII 440)  saving 49.8 %
entropy H = 3.9871  average length L = 4.0182  efficiency 99.2 %
' ' 00
'e' 010
'a' 1111
'f' 1001
'h' 0110
't' 0111
'i' 10001
'l' 10100
'm' 10101
'n' 10110
'o' 10111
'p' 11000
'r' 11001
's' 11010
'x' 10000
'1' 110110
'4' 110111
'5' 111000
'b' 111001
'c' 111010
'u' 111011
```
**Exercises and solutions**
- *What is the length of the longest code word?*
```python
print(max(len(c) for c in codes.values()))
```
```
6
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L16: Static vs adaptive Huffman vs DEFLATE: size accounting
*Chapter 7 - Lossless Compression: Huffman and Adaptive Coding | Python | PG extension | 10 marks*

**Objectives**
- Compare static coding (with table cost) and a per-symbol adaptive model
- Include metadata in break-even analysis
- Distinguish DEFLATE dynamic blocks from per-symbol adaptive Huffman

**Background**

Static Huffman needs two passes and a transmitted table. The adaptive model here rebuilds the code from counts-so-far before each symbol (educational, simple but slow); full incremental FGK/Vitter is an advanced extension. DEFLATE 'dynamic Huffman' blocks are built per BLOCK and send code lengths in a header - a different mechanism.

**Procedure**
1. Compute static size = payload bits + table estimate (8 bits symbol + 8 bits length per distinct symbol).
2. Compute adaptive size: for each symbol use its code length under counts-so-far (all symbols start at count 1).
3. Compare with zlib level 9 as a real-world reference.

**Starter code**
```python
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
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return total
samples = {"english-like": "the quick brown fox jumps over the lazy dog " * 20, "skewed": "a" * 900 + "bcdefghij" * 10, "short": "hello world"}
print(f"{'sample':13s} {'raw bits':>9s} {'static+table':>13s} {'adaptive':>9s} {'zlib-9':>8s}")
for n, t in samples.items():
    p, tab = static_bits(t)
    print(f"{n:13s} {8*len(t):9d} {p+tab:13d} {adaptive_bits(t):9d} {8*len(zlib.compress(t.encode(), 9)):8d}")
p, tab = static_bits(samples["short"]); assert p + tab > 8 * len(samples["short"]) - 40      # table cost makes tiny files a poor fit

```
**Reference solution**
```python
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
        total += lengths(cnt)[ch]
        cnt[ch] += 1
    return total
samples = {"english-like": "the quick brown fox jumps over the lazy dog " * 20, "skewed": "a" * 900 + "bcdefghij" * 10, "short": "hello world"}
print(f"{'sample':13s} {'raw bits':>9s} {'static+table':>13s} {'adaptive':>9s} {'zlib-9':>8s}")
for n, t in samples.items():
    p, tab = static_bits(t)
    print(f"{n:13s} {8*len(t):9d} {p+tab:13d} {adaptive_bits(t):9d} {8*len(zlib.compress(t.encode(), 9)):8d}")
p, tab = static_bits(samples["short"]); assert p + tab > 8 * len(samples["short"]) - 40      # table cost makes tiny files a poor fit

```
**Verified output**
```
sample         raw bits  static+table  adaptive   zlib-9
english-like       7040          4312      4059      480
skewed             7920          1440      1358      224
short                88           160        36      152
```
**Exercises and solutions**
- *For the 'skewed' sample, how many bits does the table cost relative to the payload?*
```python
p, tab = static_bits(samples["skewed"]); print(tab, "bits table vs", p, "bits payload =", round(tab/p*100, 1), "%")
```
```
160 bits table vs 1280 bits payload = 12.5 %
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L17: Slotted ALOHA and p-persistent contention simulation
*Chapter 8 - Local Area Networks, Medium Access and Metropolitan Networks | Python | UG core | 10 marks*

**Objectives**
- Simulate random access
- Compare simulated throughput with G e^-G and n p (1-p)^(n-1)
- Find the load that maximises throughput

**Background**

In slotted ALOHA with Poisson offered load G per slot, S = G e^-G, peaking at 1/e = 0.368 for G = 1. With n stations each transmitting with probability p, success probability per slot is n p (1-p)^(n-1).

**Procedure**
1. Simulate slots: count the slots with exactly one transmission.
2. Sweep p for n = 10 and compare with theory.
3. Report the best p (theory: 1/n).

**Starter code**
```python
import random, math
def throughput(n, p, slots=200000, seed=2):
    rnd = random.Random(seed); ok = 0
    for _ in range(slots):
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return ok / slots
n = 10
print("  p     simulated   theory")
best = (0, 0)
for p in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
    s = throughput(n, p, slots=40000); th = n * p * (1 - p) ** (n - 1)
    print(f"{p:5.2f}  {s:9.4f}  {th:8.4f}"); assert abs(s - th) < 0.015
    best = max(best, (s, p))
print("best p ~", best[1], "(theory 1/n =", 1 / n, ") -> max success", round((1 - 1 / n) ** (n - 1), 4), "vs 1/e =", round(1 / math.e, 4))

```
**Reference solution**
```python
import random, math
def throughput(n, p, slots=200000, seed=2):
    rnd = random.Random(seed); ok = 0
    for _ in range(slots):
        tx = sum(rnd.random() < p for _ in range(n))
        ok += tx == 1
    return ok / slots
n = 10
print("  p     simulated   theory")
best = (0, 0)
for p in (0.02, 0.05, 0.1, 0.2, 0.3, 0.5):
    s = throughput(n, p, slots=40000); th = n * p * (1 - p) ** (n - 1)
    print(f"{p:5.2f}  {s:9.4f}  {th:8.4f}"); assert abs(s - th) < 0.015
    best = max(best, (s, p))
print("best p ~", best[1], "(theory 1/n =", 1 / n, ") -> max success", round((1 - 1 / n) ** (n - 1), 4), "vs 1/e =", round(1 / math.e, 4))

```
**Verified output**
```
p     simulated   theory
 0.02     0.1668    0.1667
 0.05     0.3124    0.3151
 0.10     0.3886    0.3874
 0.20     0.2691    0.2684
 0.30     0.1227    0.1211
 0.50     0.0093    0.0098
best p ~ 0.1 (theory 1/n = 0.1 ) -> max success 0.3874 vs 1/e = 0.3679
```
**Exercises and solutions**
- *What is pure-ALOHA throughput at G = 0.5?*
```python
print(round(0.5*math.exp(-1), 4))
```
```
0.1839
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L18: CSMA/CD versus token passing efficiency sweep
*Chapter 8 - Local Area Networks, Medium Access and Metropolitan Networks | Python + matplotlib | PG extension | 10 marks*

**Objectives**
- Compute efficiency as a function of a = t_p/t_f
- Show why token passing scales better when a is large
- Discuss the limits of the approximations

**Background**

CSMA/CD (large population approximation): S = 1/(1 + 6.44a). Token passing with N stations: S = 1/(1 + a/N) for a < 1, 1/[a(1 + 1/N)] for a > 1. These are textbook approximations, not simulator results.

**Procedure**
1. Implement both formulas.
2. Sweep a from 0.01 to 10 for N = 20.
3. Find the smallest a at which token passing is at least 20 percentage points better.

**Starter code**
```python
def csma_cd(a):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
def token(a, N=20):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
print("   a    CSMA/CD   token(N=20)")
grid = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10]
for a in grid: print(f"{a:6.2f}  {csma_cd(a):7.3f}  {token(a):9.3f}")
assert all(token(a) > csma_cd(a) for a in grid)
gap = next((a for a in grid if token(a) - csma_cd(a) >= 0.20), None)
print("token passing is >= 20 points better from a =", gap)

```
**Reference solution**
```python
def csma_cd(a):
    return 1 / (1 + 6.44 * a)
def token(a, N=20):
    return 1 / (1 + a / N) if a < 1 else 1 / (a * (1 + 1 / N))
print("   a    CSMA/CD   token(N=20)")
grid = [0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10]
for a in grid: print(f"{a:6.2f}  {csma_cd(a):7.3f}  {token(a):9.3f}")
assert all(token(a) > csma_cd(a) for a in grid)
gap = next((a for a in grid if token(a) - csma_cd(a) >= 0.20), None)
print("token passing is >= 20 points better from a =", gap)

```
**Verified output**
```
a    CSMA/CD   token(N=20)
  0.01    0.939      1.000
  0.02    0.886      0.999
  0.05    0.756      0.998
  0.10    0.608      0.995
  0.20    0.437      0.990
  0.50    0.237      0.976
  1.00    0.134      0.952
  2.00    0.072      0.476
  5.00    0.030      0.190
 10.00    0.015      0.095
token passing is >= 20 points better from a = 0.05
```
**Exercises and solutions**
- *Ring: 100 Mbit/s, 1500-byte frames, 10 km (v = 2x10^8 m/s). What is a?*
```python
a = (10e3/2e8)/(1500*8/100e6); print(round(a, 4), "-> CSMA/CD", round(csma_cd(a), 3), "token", round(token(a), 3))
```
```
0.4167 -> CSMA/CD 0.271 token 0.98
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L19: TCP and UDP echo client-server over localhost
*Chapter 13 - Internet, Intranet Services and Network Programming | Python sockets | UG core | 10 marks*

**Objectives**
- Write a threaded TCP echo server and a client
- Use the socket call sequence correctly
- Contrast with a UDP echo

**Background**

TCP server: socket, bind, listen, accept, recv/send, close. Client: socket, connect, send/recv, close. UDP uses sendto/recvfrom without connection set-up. Everything runs on 127.0.0.1 with an OS-chosen port.

**Procedure**
1. Start the TCP server in a thread on port 0 and read the chosen port.
2. Send three messages and assert the echoes.
3. Repeat with UDP and compare behaviour (no connection, datagram boundaries).

**Starter code**
```python
import socket, threading, time
def tcp_server(ready):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import socket, threading, time
def tcp_server(ready):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.bind(("127.0.0.1", 0)); srv.listen(1)
    ready.append(srv.getsockname()[1])
    conn, _ = srv.accept()
    with conn:
        while (d := conn.recv(1024)):
            conn.sendall(d.upper())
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

```
**Verified output**
```
TCP sent b'hello'   got b'HELLO'   in 0.062 ms
TCP sent b'cpe451'  got b'CPE451'  in 0.012 ms
TCP sent b'sockets' got b'SOCKETS' in 0.008 ms
UDP reply: b'margatad'
```
**Exercises and solutions**
- *Which call blocks until a client connects?*
```python
print("accept()")
```
```
accept()
```
**Device track (template)**
```
Optional Wireshark track (template): capture on the loopback interface with filter  tcp.port == <port>  and identify SYN, SYN-ACK, ACK, then PSH/ACK data segments and FIN/ACK.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L20: Idempotent transactions with SQLite unique keys
*Chapter 11 - Peer Systems, Client-Server Design and Transactions | Python + SQLite | PG extension | 10 marks*

**Objectives**
- Make a retry-safe payment function
- Reject a reused key with different content
- State what the test does NOT prove (concurrency, crash recovery)

**Background**

A unique request key with a stored hash of the request lets a server replay the first result for exact retries and reject mismatched reuse. SQLite gives atomic commit and durability on disk; an in-memory dict does not. Distributed workers and crash/restart behaviour still need separate tests.

**Procedure**
1. Create tables accounts and requests(key PRIMARY KEY, req_hash, result).
2. apply() runs in one transaction: check key, update balance, store result.
3. Test: new, exact retry, mismatched reuse, then confirm the final balance.

**Starter code**
```python
import sqlite3, hashlib, json
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE accounts(id TEXT PRIMARY KEY, balance INTEGER)")
db.execute("CREATE TABLE requests(key TEXT PRIMARY KEY, req_hash TEXT, result TEXT)")
db.execute("INSERT INTO accounts VALUES('A', 1000)"); db.commit()
def apply(key, kind, amount):
    h = hashlib.sha256(json.dumps([kind, amount]).encode()).hexdigest()
    with db:                                           # one atomic transaction
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
log = [apply("k1", "withdraw", 100), apply("k1", "withdraw", 100), apply("k1", "deposit", 100), apply("k2", "deposit", 40), apply("k2", "deposit", 40)]
for l in log: print(l)
bal = db.execute("SELECT balance FROM accounts").fetchone()[0]
print("final balance", bal); assert bal == 940 and [x[0] for x in log] == ["applied", "replayed", "rejected", "applied", "replayed"]

```
**Reference solution**
```python
import sqlite3, hashlib, json
db = sqlite3.connect(":memory:")
db.execute("CREATE TABLE accounts(id TEXT PRIMARY KEY, balance INTEGER)")
db.execute("CREATE TABLE requests(key TEXT PRIMARY KEY, req_hash TEXT, result TEXT)")
db.execute("INSERT INTO accounts VALUES('A', 1000)"); db.commit()
def apply(key, kind, amount):
    h = hashlib.sha256(json.dumps([kind, amount]).encode()).hexdigest()
    with db:                                           # one atomic transaction
        row = db.execute("SELECT req_hash, result FROM requests WHERE key=?", (key,)).fetchone()
        if row:
            return ("replayed", row[1]) if row[0] == h else ("rejected", "key reused with different content")
        delta = amount if kind == "deposit" else -amount
        db.execute("UPDATE accounts SET balance = balance + ? WHERE id='A'", (delta,))
        bal = db.execute("SELECT balance FROM accounts WHERE id='A'").fetchone()[0]
        db.execute("INSERT INTO requests VALUES(?,?,?)", (key, h, str(bal)))
        return ("applied", str(bal))
log = [apply("k1", "withdraw", 100), apply("k1", "withdraw", 100), apply("k1", "deposit", 100), apply("k2", "deposit", 40), apply("k2", "deposit", 40)]
for l in log: print(l)
bal = db.execute("SELECT balance FROM accounts").fetchone()[0]
print("final balance", bal); assert bal == 940 and [x[0] for x in log] == ["applied", "replayed", "rejected", "applied", "replayed"]

```
**Verified output**
```
('applied', '900')
('replayed', '900')
('rejected', 'key reused with different content')
('applied', '940')
('replayed', '940')
final balance 940
```
**Exercises and solutions**
- *What would happen to the balance without the unique key check, if a client retried k1 three times?*
```python
print(1000 - 3*100)
```
```
700
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L21: Permission and ACL evaluator
*Chapter 12 - Network Operating Systems and Shared Services | Python + Linux shell (device track) | UG core | 10 marks*

**Objectives**
- Evaluate Unix owner/group/other access
- Apply umask
- Implement first-match ACL evaluation with implicit deny

**Background**

Unix applies only the FIRST matching class: owner, else group, else others - an owner with no write bit is denied even if group has it. ACLs on routers/firewalls are evaluated top to bottom with an implicit deny.

**Procedure**
1. Implement can(user, groups, file, op).
2. Check the table of synthetic cases.
3. Implement acl_eval and test on the packet list.

**Starter code**
```python
import ipaddress
def can(user, groups, f, op):
    bit = {"r": 4, "w": 2, "x": 1}[op]
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import ipaddress
def can(user, groups, f, op):
    bit = {"r": 4, "w": 2, "x": 1}[op]
    cls = f["mode"] >> 6 if user == f["owner"] else f["mode"] >> 3 if f["group"] in groups else f["mode"]
    return bool(cls & 7 & bit)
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

```
**Verified output**
```
alice  w: False
alice  r: True
bob    w: True
bob    r: True
carol  r: False
umask 027 file -> 640  dir -> 750
('tcp', '10.1.5.5', 23) -> deny
('tcp', '10.1.5.5', 80) -> permit
('tcp', '8.8.8.8', 443) -> permit
('udp', '8.8.8.8', 53) -> deny
```
**Exercises and solutions**
- *Why can alice not write although group staff can write mode 470?*
```python
print("The owner class matches first and has r-- only; group bits are never consulted for the owner.")
```
```
The owner class matches first and has r-- only; group bits are never consulted for the owner.
```
**Device track (template)**
```
Linux shell track (template - run on a disposable VM)
sudo useradd -m alice; sudo useradd -m bob; sudo groupadd staff; sudo usermod -aG staff bob
touch f.txt; sudo chown alice:staff f.txt; chmod 470 f.txt; ls -l f.txt
sudo -u alice sh -c 'echo x >> f.txt'   # expect: Permission denied
sudo -u bob   sh -c 'echo x >> f.txt'   # expect: success (group has w)
umask 027; touch g.txt; mkdir d; ls -ld g.txt d
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L22: Backup, restore verification, RPO/RTO and outage merging
*Chapter 14 - System Administration, Security, Backup and Recovery | Python | UG core | 10 marks*

**Objectives**
- Back up synthetic files and verify bytes by SHA-256
- Detect silent corruption
- Compute RPO/RTO and merge overlapping outage intervals

**Background**

A matching hash proves the bytes are identical; it does not prove permissions, application consistency, or that RPO/RTO targets are met. Overlapping outage reports must be merged before summing.

**Procedure**
1. Create 20 synthetic files in a temp folder, copy them to a backup folder.
2. Corrupt one backup byte; verify and list mismatches; restore it.
3. Compute RTO and merge outage intervals.

**Starter code**
```python
import os, shutil, tempfile, hashlib, random
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()
root = tempfile.mkdtemp(); src, bak = os.path.join(root, "src"), os.path.join(root, "bak"); os.makedirs(src)
rnd = random.Random(8)
for i in range(20): open(os.path.join(src, f"f{i:02d}.bin"), "wb").write(bytes(rnd.randrange(256) for _ in range(2000)))
shutil.copytree(src, bak)
p = os.path.join(bak, "f07.bin"); b = bytearray(open(p, "rb").read()); b[100] ^= 0x01; open(p, "wb").write(bytes(b))
def verify():
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import os, shutil, tempfile, hashlib, random
def sha(path): return hashlib.sha256(open(path, "rb").read()).hexdigest()
root = tempfile.mkdtemp(); src, bak = os.path.join(root, "src"), os.path.join(root, "bak"); os.makedirs(src)
rnd = random.Random(8)
for i in range(20): open(os.path.join(src, f"f{i:02d}.bin"), "wb").write(bytes(rnd.randrange(256) for _ in range(2000)))
shutil.copytree(src, bak)
p = os.path.join(bak, "f07.bin"); b = bytearray(open(p, "rb").read()); b[100] ^= 0x01; open(p, "wb").write(bytes(b))
def verify():
    return [f for f in sorted(os.listdir(src)) if sha(os.path.join(src, f)) != sha(os.path.join(bak, f))]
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

```
**Verified output**
```
mismatches: ['f07.bin']
RPO (worst case) = 4 h; RTO = 61.7 min
merged: [(100, 210), (400, 500), (900, 920)] downtime 230 min vs raw 245
```
**Exercises and solutions**
- *Availability over that 1440-minute day?*
```python
print(round((1 - down/1440) * 100, 3), "%")
```
```
84.028 %
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L23: Shortest-path and distance-vector models on a topology
*Chapter 10 - Routing, Name Services and Automatic Configuration | Python + Packet Tracer/GNS3 (device track) | PG extension | 10 marks*

**Objectives**
- Compute least-cost paths with Dijkstra
- Run synchronous distance-vector rounds to convergence
- Know the difference between graph models and RIP/OSPF implementations

**Background**

Dijkstra models the computation done by a link-state protocol (OSPF); synchronous Bellman-Ford rounds model distance-vector (RIP uses hop count and a 15-hop limit). These are graph models, not RIP/OSPF protocol implementations - packets, timers and areas are not simulated.

**Procedure**
1. Represent the topology as an adjacency dict.
2. Implement Dijkstra from router A.
3. Implement synchronous distance-vector rounds; count rounds to convergence; assert both give equal final costs.

**Starter code**
```python
import heapq
G = {"A": {"B": 2, "C": 5}, "B": {"A": 2, "C": 1, "D": 4}, "C": {"A": 5, "B": 1, "D": 1, "E": 7}, "D": {"B": 4, "C": 1, "E": 3}, "E": {"C": 7, "D": 3}}
def dijkstra(src):
    dist = {n: float("inf") for n in G}; dist[src] = 0; pq = [(0, src)]
    while pq:
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import heapq
G = {"A": {"B": 2, "C": 5}, "B": {"A": 2, "C": 1, "D": 4}, "C": {"A": 5, "B": 1, "D": 1, "E": 7}, "D": {"B": 4, "C": 1, "E": 3}, "E": {"C": 7, "D": 3}}
def dijkstra(src):
    dist = {n: float("inf") for n in G}; dist[src] = 0; pq = [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]: continue
        for v, w in G[u].items():
            if d + w < dist[v]: dist[v] = d + w; heapq.heappush(pq, (d + w, v))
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

```
**Verified output**
```
Dijkstra from A: {'A': 0, 'B': 2, 'C': 3, 'D': 4, 'E': 7}
distance-vector rounds to converge: 4
```
**Exercises and solutions**
- *Which link failure (B-C) changes A's cost to D, and to what?*
```python
saved = G["B"].pop("C"), G["C"].pop("B"); print("A->D now", dijkstra("A")["D"])
```
```
A->D now 6
```
**Device track (template)**
```
Packet Tracer / IOS template (not executed in the authoring environment)
RIP:   router rip / version 2 / no auto-summary / network <connected-net> ...
OSPF:  router ospf 1 / router-id 1.1.1.1 / network <net> <wildcard> area 0
Verify: show ip route ; show ip protocols ; show ip ospf neighbor ; traceroute <dest>
Task: break one link and record convergence behaviour; compare with the model above.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L24: IPv4 fragmentation/reassembly and IPv6 address tools
*Chapter 9 - IPv4, IPv6 and Subnet Design | Python | UG core | 10 marks*

**Objectives**
- Fragment a datagram with correct 8-byte-aligned offsets
- Reassemble and verify
- Compress and expand IPv6 addresses

**Background**

Fragment payloads (except the last) are multiples of 8 bytes; the offset field counts 8-byte units; MF=1 on all but the last fragment. Options, tunnels and offloads change real-world accounting.

**Procedure**
1. fragment(total_len, mtu) -> list of (offset_units, data_len, MF).
2. Reassemble by sorting offsets and checking contiguity.
3. Use ipaddress for IPv6 compressed/exploded forms.

**Starter code**
```python
import ipaddress
def fragment(total, mtu):
    data = total - 20; per = (mtu - 20) // 8 * 8; out = []; off = 0
    while off < data:
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import ipaddress
def fragment(total, mtu):
    data = total - 20; per = (mtu - 20) // 8 * 8; out = []; off = 0
    while off < data:
        n = min(per, data - off); out.append((off // 8, n, int(off + n < data))); off += n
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

```
**Verified output**
```
4000 1500 -> [(0, 1480, 1), (185, 1480, 1), (370, 1020, 0)]
3000 576 -> [(0, 552, 1), (69, 552, 1), (138, 552, 1), (207, 552, 1), (276, 552, 1), (345, 220, 0)]
1500 1280 -> [(0, 1256, 1), (157, 224, 0)]
8000 1000 -> [(0, 976, 1), (122, 976, 1), (244, 976, 1), (366, 976, 1), (488, 976, 1), (610, 976, 1), (732, 976, 1), (854, 976, 1), (976, 172, 0)]
2001:db8::1 | 2001:0db8:0000:0000:0000:0000:0000:0001
subnets of /48 -> /64: 65536
```
**Exercises and solutions**
- *How many fragments does a 4000-byte datagram need at MTU 1500, and what is the last offset?*
```python
f = fragment(4000, 1500); print(len(f), f[-1][0])
```
```
3 370
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L25: DNS cache and DHCP lease simulators
*Chapter 10 - Routing, Name Services and Automatic Configuration | Python + Packet Tracer (device track) | UG core | 10 marks*

**Objectives**
- Model TTL-based caching
- Model a DHCP pool with leases and renewals
- Link behaviour to the protocol timers

**Background**

A resolver serves cached answers until fetch time + TTL. DHCP assigns addresses from a pool for a lease time; T1 = 50 % (renew) and T2 = 87.5 % (rebind).

**Procedure**
1. Write Resolver.query(name, t) returning ('hit'|'miss').
2. Write Pool.request(mac, t) with lease expiry and reuse of expired addresses.
3. Run both scenarios and assert the counts.

**Starter code**
```python
class Resolver:
    def __init__(self, ttl): self.ttl, self.cache, self.upstream = ttl, {}, 0
    def query(self, name, t):
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
class Resolver:
    def __init__(self, ttl): self.ttl, self.cache, self.upstream = ttl, {}, 0
    def query(self, name, t):
        if name in self.cache and t < self.cache[name]: return "hit"
        self.upstream += 1; self.cache[name] = t + self.ttl; return "miss"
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

```
**Verified output**
```
['miss', 'hit', 'hit', 'miss', 'hit', 'miss'] upstream queries: 3
[10, 11, None, 10]
T1 = 50.0 s, T2 = 87.5 s for a 100 s lease
```
**Exercises and solutions**
- *What happens to a client that cannot renew by T2?*
```python
print("It broadcasts a DHCPREQUEST to any server (rebinding) and, if the lease expires, must stop using the address and restart discovery.")
```
```
It broadcasts a DHCPREQUEST to any server (rebinding) and, if the lease expires, must stop using the address and restart discovery.
```
**Device track (template)**
```
Packet Tracer template (not executed in the authoring environment)
Server-PT > Services > DHCP: pool name LAN1, gateway, DNS server, start IP, mask, max users, ON.
PCs: IP Configuration > DHCP. Services > DNS: add A record www.lab.local -> server IP.
Verify: ipconfig /all ; ping www.lab.local ; Simulation mode: DHCP DORA and DNS packets.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L26: HTTP client-server on localhost with status codes and a conditional GET
*Chapter 13 - Internet, Intranet Services and Network Programming | Python http.server + Wireshark (device track) | UG core | 10 marks*

**Objectives**
- Serve 200, 404 and 304 responses
- Use ETag and If-None-Match
- Observe the effect of caching on bytes transferred

**Background**

A 304 Not Modified response has no body: the client's cached copy is still valid. 404 means the resource does not exist. All traffic stays on 127.0.0.1.

**Procedure**
1. Start a ThreadingHTTPServer on port 0 in a thread.
2. GET /index, GET /missing, GET /index with If-None-Match.
3. Assert the status codes and body sizes.

**Starter code**
```python
import threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
BODY = b"<html>CPE451 lab page</html>"; ETAG = '"v1"'
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
srv = ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def get(path, hdr=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers=hdr or {}), timeout=3); return r.status, len(r.read())
    except urllib.error.HTTPError as e: return e.code, len(e.read())
a, b, c = get("/index"), get("/missing"), get("/index", {"If-None-Match": ETAG})
print("GET /index ->", a, "| GET /missing ->", b, "| conditional GET ->", c)
assert a == (200, len(BODY)) and b[0] == 404 and c == (304, 0); srv.shutdown()

```
**Reference solution**
```python
import threading, urllib.request, urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
BODY = b"<html>CPE451 lab page</html>"; ETAG = '"v1"'
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path != "/index":
            self.send_response(404); self.end_headers(); self.wfile.write(b"not found"); return
        if self.headers.get("If-None-Match") == ETAG:
            self.send_response(304); self.send_header("ETag", ETAG); self.end_headers(); return
        self.send_response(200); self.send_header("ETag", ETAG); self.send_header("Content-Length", str(len(BODY))); self.end_headers(); self.wfile.write(BODY)
srv = ThreadingHTTPServer(("127.0.0.1", 0), H); port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
def get(path, hdr=None):
    try:
        r = urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers=hdr or {}), timeout=3); return r.status, len(r.read())
    except urllib.error.HTTPError as e: return e.code, len(e.read())
a, b, c = get("/index"), get("/missing"), get("/index", {"If-None-Match": ETAG})
print("GET /index ->", a, "| GET /missing ->", b, "| conditional GET ->", c)
assert a == (200, len(BODY)) and b[0] == 404 and c == (304, 0); srv.shutdown()

```
**Verified output**
```
GET /index -> (200, 28) | GET /missing -> (404, 9) | conditional GET -> (304, 0)
```
**Exercises and solutions**
- *How many body bytes did the conditional GET save?*
```python
print(len(BODY))
```
```
28
```
**Device track (template)**
```
Wireshark track (template): capture loopback with filter  tcp.port == <port> ; Follow > HTTP Stream; verify the ETag / If-None-Match headers and that the 304 response has no payload.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L27: M/M/1 queue simulation versus theory
*Chapter 15 - Performance, Troubleshooting, Emerging Trends and Design Project | Python | PG extension | 10 marks*

**Objectives**
- Simulate a single-server queue with the Lindley recursion
- Compare mean waiting and system times with theory
- See delay explode as utilisation approaches 1

**Background**

For M/M/1: W = 1/(mu - lambda), Wq = rho/(mu - lambda), L = rho/(1 - rho). Lindley: W_{n+1} = max(0, W_n + S_n - A_{n+1}) gives the waiting time in queue.

**Procedure**
1. Generate exponential inter-arrival and service times with a seeded RNG.
2. Apply the recursion for 200,000 customers.
3. Compare with theory for rho = 0.5, 0.8, 0.9 (within 10 %; waiting times are strongly autocorrelated near rho = 0.9).

**Starter code**
```python
import random
def mm1(lam, mu, n=200000, seed=4):
    rnd = random.Random(seed); w = 0.0; sw = ss = 0.0
    for _ in range(n):
        s = rnd.expovariate(mu); a = rnd.expovariate(lam)
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return sw / n, ss / n
mu = 100.0
print(" rho   Wq sim (ms)  Wq theory   W sim (ms)  W theory")
for rho in (0.5, 0.8, 0.9):
    lam = rho * mu; wq, s = mm1(lam, mu); thq = rho / (mu - lam); th = 1 / (mu - lam)
    print(f"{rho:4.1f}  {wq*1e3:11.2f}  {thq*1e3:9.2f}  {(wq+s)*1e3:10.2f}  {th*1e3:8.2f}")
    assert abs(wq - thq) / thq < 0.10

```
**Reference solution**
```python
import random
def mm1(lam, mu, n=200000, seed=4):
    rnd = random.Random(seed); w = 0.0; sw = ss = 0.0
    for _ in range(n):
        s = rnd.expovariate(mu); a = rnd.expovariate(lam)
        sw += w; ss += s
        w = max(0.0, w + s - a)
    return sw / n, ss / n
mu = 100.0
print(" rho   Wq sim (ms)  Wq theory   W sim (ms)  W theory")
for rho in (0.5, 0.8, 0.9):
    lam = rho * mu; wq, s = mm1(lam, mu); thq = rho / (mu - lam); th = 1 / (mu - lam)
    print(f"{rho:4.1f}  {wq*1e3:11.2f}  {thq*1e3:9.2f}  {(wq+s)*1e3:10.2f}  {th*1e3:8.2f}")
    assert abs(wq - thq) / thq < 0.10

```
**Verified output**
```
rho   Wq sim (ms)  Wq theory   W sim (ms)  W theory
 0.5        10.02      10.00       20.04     20.00
 0.8        40.45      40.00       50.48     50.00
 0.9        97.00      90.00      107.03    100.00
```
**Exercises and solutions**
- *By what factor does the mean waiting time grow from rho = 0.5 to 0.9?*
```python
print(round((0.9/(100-90)) / (0.5/(100-50)), 1), "x")
```
```
9.0 x
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L28: Measurement statistics: loss, jitter, percentiles and confidence intervals
*Chapter 15 - Performance, Troubleshooting, Emerging Trends and Design Project | Python | UG core | 10 marks*

**Objectives**
- Summarise a synthetic ping series
- Define jitter explicitly
- Report a 95 % confidence interval and its limits

**Background**

Jitter here = mean absolute difference between consecutive successful RTTs. A normal-approximation 95 % interval uses z = 1.96; a t-value is wider for small samples. Synthetic data cannot support claims about a real network.

**Procedure**
1. Generate 200 RTTs (seeded) with 3 % loss.
2. Compute loss, mean, median, 95th percentile, jitter.
3. Compute the CI half-width for the mean.

**Starter code**
```python
import random, statistics, math
rnd = random.Random(21)
rtts = [None if rnd.random() < 0.03 else round(max(1.0, rnd.gauss(30, 4)), 1) for _ in range(200)]
ok = [x for x in rtts if x is not None]
def stats(ok):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
m, med, p95, jit, hw = stats(ok)
print(f"loss {(len(rtts)-len(ok))/len(rtts)*100:.1f} %  mean {m:.2f}  median {med:.2f}  p95 {p95:.1f}  jitter {jit:.2f}  95% CI {m-hw:.2f}..{m+hw:.2f} ms")
assert 20 < m < 40 and jit > 0 and hw < 2

```
**Reference solution**
```python
import random, statistics, math
rnd = random.Random(21)
rtts = [None if rnd.random() < 0.03 else round(max(1.0, rnd.gauss(30, 4)), 1) for _ in range(200)]
ok = [x for x in rtts if x is not None]
def stats(ok):
    s = sorted(ok); p95 = s[int(0.95 * len(s)) - 1]
    jit = sum(abs(a - b) for a, b in zip(ok, ok[1:])) / (len(ok) - 1)
    hw = 1.96 * statistics.stdev(ok) / math.sqrt(len(ok))
    return statistics.mean(ok), statistics.median(ok), p95, jit, hw
m, med, p95, jit, hw = stats(ok)
print(f"loss {(len(rtts)-len(ok))/len(rtts)*100:.1f} %  mean {m:.2f}  median {med:.2f}  p95 {p95:.1f}  jitter {jit:.2f}  95% CI {m-hw:.2f}..{m+hw:.2f} ms")
assert 20 < m < 40 and jit > 0 and hw < 2

```
**Verified output**
```
loss 2.0 %  mean 29.98  median 29.95  p95 37.5  jitter 5.01  95% CI 29.35..30.61 ms
```
**Exercises and solutions**
- *Why is the median often reported beside the mean for RTT data?*
```python
print("RTT distributions are right-skewed; occasional large delays pull the mean up while the median stays robust.")
```
```
RTT distributions are right-skewed; occasional large delays pull the mean up while the median stays robust.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L29: Capstone: parameterised LAN design generator
*Chapter 15 - Performance, Troubleshooting, Emerging Trends and Design Project | Python + Packet Tracer (device track) | UG core | 10 marks*

**Objectives**
- Turn user parameters (clients, switches, servers, printers) into an addressing plan
- Produce a bill of materials, ACL and security notes
- Validate the design automatically

**Background**

The course project is a basic LAN or client-server network with protocol and security documentation. This generator allocates VLSM subnets per VLAN, counts switch ports with 20 % spare, and emits a design record that can be checked for overlaps and gateways.

**Procedure**
1. Define VLANs: users, servers, printers, management with host counts and 20 % growth.
2. Allocate largest-first from 10.30.0.0/22.
3. Compute switches = ceil(ports/24); write ACL lines; run validate().

**Starter code**
```python
import math, ipaddress
def design(clients, servers, printers, parent="10.30.0.0/22", port_size=24):
    vlans = {"USERS": clients, "SERVERS": servers, "PRINTERS": printers, "MGMT": 10}
    par = ipaddress.ip_network(parent); cur = int(par.network_address); plan = {}
    for name, n in sorted(vlans.items(), key=lambda t: -t[1]):
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import math, ipaddress
def design(clients, servers, printers, parent="10.30.0.0/22", port_size=24):
    vlans = {"USERS": clients, "SERVERS": servers, "PRINTERS": printers, "MGMT": 10}
    par = ipaddress.ip_network(parent); cur = int(par.network_address); plan = {}
    for name, n in sorted(vlans.items(), key=lambda t: -t[1]):
        need = math.ceil(n * 1.2) + 1                      # +1 for the gateway
        p = next(p for p in range(30, 0, -1) if 2 ** (32 - p) - 2 >= need)
        net = ipaddress.ip_network((cur, p)); plan[name] = net; cur += net.num_addresses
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

```
**Verified output**
```
VLAN USERS     10.30.0.0/24     gw 10.30.0.1  usable 254
VLAN MGMT      10.30.1.0/28     gw 10.30.1.1  usable 14
VLAN SERVERS   10.30.1.16/28    gw 10.30.1.17  usable 14
VLAN PRINTERS  10.30.1.32/29    gw 10.30.1.33  usable 6
ports needed 158 -> 7 x 24-port switches
permit tcp 10.30.0.0/24 10.30.1.16/28 eq 443
deny ip 10.30.0.0/24 10.30.1.0/28
permit ip any any
```
**Exercises and solutions**
- *Does the design still fit in the /22 parent with 400 clients?*
```python
try:
    d2 = design(400, 10, 8); print("fits:", validate(d2), {k: str(v) for k, v in d2["plan"].items()})
except Exception as e: print("does not fit:", type(e).__name__, e)
```
```
fits: True {'USERS': '10.30.0.0/23', 'SERVERS': '10.30.2.0/28', 'MGMT': '10.30.2.16/28', 'PRINTERS': '10.30.2.32/28'}
```
**Device track (template)**
```
Packet Tracer template (not executed in the authoring environment)
Build: core switch + access switches per VLAN, 1 router (router-on-a-stick), server rack, printers, AP.
Switch:  vlan 10 / name USERS ... ; interface range f0/1-24 / switchport mode access / switchport access vlan 10
Router:  interface g0/0.10 / encapsulation dot1Q 10 / ip address <gw> <mask>
Verify:  show vlan brief ; show ip route ; ping across VLANs ; test the ACL with a denied and a permitted flow.
```
**Rubric**
- Working generator and validation: 4
- Addressing plan correctness: 3
- Security/ACL documentation: 2
- Report quality: 1

## L30: Troubleshooting engine: find the misconfiguration
*Chapter 15 - Performance, Troubleshooting, Emerging Trends and Design Project | Python | UG core | 10 marks*

**Objectives**
- Automate the layered troubleshooting checks
- Detect gateway-outside-subnet, host-on-reserved-address, duplicate IP and overlapping subnets
- Explain each finding

**Background**

Systematic troubleshooting works up the layers: stack, local link/addressing, routing, name resolution, application. Many faults are visible from configuration alone.

**Procedure**
1. Represent each host as (name, ip/prefix, gateway).
2. Write checks for the four faults.
3. Run on seven scenarios and assert the expected finding.

**Starter code**
```python
import ipaddress
def diagnose(hosts):
    f = []
    ips = {}
    for n, cidr, gw in hosts:
        i = ipaddress.ip_interface(cidr)
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import ipaddress
def diagnose(hosts):
    f = []
    ips = {}
    for n, cidr, gw in hosts:
        i = ipaddress.ip_interface(cidr)
        if ipaddress.ip_address(gw) not in i.network or ipaddress.ip_address(gw) in (i.network.network_address, i.network.broadcast_address):
            f.append(f"{n}: gateway {gw} is not a usable address in {i.network}")
        if i.ip in (i.network.network_address, i.network.broadcast_address):
            f.append(f"{n}: host address {i.ip} is the network/broadcast address of {i.network}")
        if i.ip in ips: f.append(f"{n}: duplicate IP {i.ip} (also {ips[i.ip]})")
        ips[i.ip] = n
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

```
**Verified output**
```
['no configuration fault found']
['pc1: gateway 192.168.1.1 is not a usable address in 192.168.1.128/26']
['pc2: duplicate IP 192.168.1.10 (also pc1)']
['pc2 and pc1: overlapping but different subnets 192.168.1.64/26 / 192.168.1.0/24']
['pc1: gateway 10.0.0.3 is not a usable address in 10.0.0.4/30']
['no configuration fault found']
['pc1: host address 192.168.80.63 is the network/broadcast address of 192.168.80.0/26']
```
**Exercises and solutions**
- *A host pings 127.0.0.1 and its gateway successfully but cannot ping 8.8.8.8. Which layer-3 check is next?*
```python
print("Check the gateway route/NAT and upstream link: local delivery works, so the fault is beyond the first hop.")
```
```
Check the gateway route/NAT and upstream link: local delivery works, so the fault is beyond the first hop.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L37: Window-limited throughput and the RTO estimator on the chapter-5 dataset
*Chapter 5 - Transport Protocols, Session Services and Reliable Delivery | Python + CSV dataset | UG core | 10 marks*

**Objectives**
- Apply the RFC 6298 estimator to a measured RTT series
- Keep the raw RTO and the 1-second floor separate
- Bound throughput by window/RTT

**Background**

Raw RTO = SRTT + max(G, 4 RTTVAR) with RTTVAR updated first using the old SRTT; the first sample sets SRTT = R, RTTVAR = R/2. A stack then applies its own minimum (RFC 6298 recommends 1 s). Throughput cannot exceed window/RTT.

**Procedure**
1. Load ch05_rtt.csv (8 synthetic samples, window 256000 bytes, G = 1 ms).
2. Implement rto_series and print raw and floored RTO.
3. Compute the window bound for the smallest and mean RTT.
4. Compare with the package's case_results.json.

**Starter code**
```python
import csv, json, os
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch05_rtt.csv"))))
samples = [float(r["rtt_ms"]) for r in rows]; W = int(rows[0]["window_bytes"]); G = float(rows[0]["clock_granularity_ms"])
def rto_series(samples, G):
    srtt = var = None; out = []
    for R in samples:
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
        out.append((R, srtt, var, raw, max(raw, 1000.0)))
    return out
series = rto_series(samples, G)
print("R(ms)  SRTT    RTTVAR   rawRTO   RTO(1 s floor)")
for R, s, v, raw, fl in series: print(f"{R:5.0f}  {s:6.2f}  {v:7.3f}  {raw:7.2f}  {fl:8.1f}")
res = json.load(open(os.path.join(PKG, "case_results.json")))["5"]
assert all(abs(a[3] - b["raw_rto_ms"]) < 1e-6 and a[4] == b["recommended_floor_rto_ms"] for a, b in zip(series, res))
print("matches the package's case_results.json for all", len(res), "samples")
for label, rtt in (("min RTT", min(samples)), ("mean RTT", sum(samples) / len(samples))):
    print(f"window bound at {label} {rtt:.1f} ms: {8 * W / (rtt / 1000) / 1e6:.2f} Mbit/s")

```
**Reference solution**
```python
import csv, json, os
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch05_rtt.csv"))))
samples = [float(r["rtt_ms"]) for r in rows]; W = int(rows[0]["window_bytes"]); G = float(rows[0]["clock_granularity_ms"])
def rto_series(samples, G):
    srtt = var = None; out = []
    for R in samples:
        if srtt is None:
            srtt, var = R, R / 2
        else:
            var = 0.75 * var + 0.25 * abs(srtt - R)          # old SRTT in the deviation
            srtt = 0.875 * srtt + 0.125 * R
        raw = srtt + max(G, 4 * var)
        out.append((R, srtt, var, raw, max(raw, 1000.0)))
    return out
series = rto_series(samples, G)
print("R(ms)  SRTT    RTTVAR   rawRTO   RTO(1 s floor)")
for R, s, v, raw, fl in series: print(f"{R:5.0f}  {s:6.2f}  {v:7.3f}  {raw:7.2f}  {fl:8.1f}")
res = json.load(open(os.path.join(PKG, "case_results.json")))["5"]
assert all(abs(a[3] - b["raw_rto_ms"]) < 1e-6 and a[4] == b["recommended_floor_rto_ms"] for a, b in zip(series, res))
print("matches the package's case_results.json for all", len(res), "samples")
for label, rtt in (("min RTT", min(samples)), ("mean RTT", sum(samples) / len(samples))):
    print(f"window bound at {label} {rtt:.1f} ms: {8 * W / (rtt / 1000) / 1e6:.2f} Mbit/s")

```
**Verified output**
```
R(ms)  SRTT    RTTVAR   rawRTO   RTO(1 s floor)
  100  100.00   50.000   300.00    1000.0
  120  102.50   42.500   272.50    1000.0
   90  100.94   35.000   240.94    1000.0
  160  108.32   41.016   272.38    1000.0
  110  108.53   31.182   233.26    1000.0
  105  108.09   24.269   205.16    1000.0
  140  112.08   26.179   216.80    1000.0
  100  110.57   22.654   201.18    1000.0
matches the package's case_results.json for all 8 samples
window bound at min RTT 90.0 ms: 22.76 Mbit/s
window bound at mean RTT 115.6 ms: 17.71 Mbit/s
```
**Exercises and solutions**
- *What flight size would fill a 100 Mbit/s path at the mean RTT?*
```python
print(round(100e6 * (sum(samples)/len(samples)) / 1000 / 8), "bytes")
```
```
1445312 bytes
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L38: Client-server record service with idempotency keys over real sockets
*Chapter 11 - Peer Systems, Client-Server Design and Transactions | Python sockets + CSV dataset | PG extension | 10 marks*

**Objectives**
- Build a length-prefixed request/response protocol on TCP
- Replay safely: same key + same content, reject same key + different content
- See why application framing is needed on a byte stream

**Background**

TCP delivers a byte stream, not messages, so records carry a 4-byte big-endian length; a receiver reads exactly that many bytes. The service keeps a client-scoped key table; the dataset replays 6 requests including a retry and a mismatched reuse. The in-memory table is not durable - SQLite lab L20 shows persistence.

**Procedure**
1. Implement handle(req) for applied / replayed / rejected.
2. Start the server thread on a free port and send the 6 dataset requests as framed records.
3. Send two records in a single sendall and show they are still read as two messages.
4. Compare the outcomes with the package's model result.

**Starter code**
```python
import csv, json, os, socket, struct, threading
def send_rec(s, obj):
    b = json.dumps(obj).encode(); s.sendall(struct.pack("!I", len(b)) + b)
def recv_exact(s, n):
    buf = b""
    while len(buf) < n:
        chunk = s.recv(n - len(buf))
        if not chunk: raise ConnectionError("closed mid-record")
        buf += chunk
    return buf
def recv_rec(s):
    (n,) = struct.unpack("!I", recv_exact(s, 4))
    if n > 4096: raise ValueError("record too large")            # validate before allocating
    return json.loads(recv_exact(s, n))
store = {}
def handle(req):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1); port = srv.getsockname()[1]
def serve():
    c, _ = srv.accept()
    with c:
        try:
            while True: send_rec(c, handle(recv_rec(c)))
        except (ConnectionError, OSError): pass
threading.Thread(target=serve, daemon=True).start()
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch11_requests.csv"))))
cli = socket.create_connection(("127.0.0.1", port), timeout=5); out = []        # timeout: a bug can never hang the lab
for r in rows:
    send_rec(cli, {"client": r["client"], "key": r["operation_key"], "amount": int(r["amount_units"])}); out.append(recv_rec(cli)["status"])
print("statuses:", out); assert out == ["applied", "applied", "replayed", "applied", "rejected", "replayed"]
ref = json.load(open(os.path.join(PKG, "case_results.json")))["11"]
print("committed units", sum(store.values()), "| package model:", ref["committed_units"], ref["new_effects"], ref["replays"], ref["rejected_mismatched_keys"])
assert (sum(store.values()), out.count("applied"), out.count("replayed"), out.count("rejected")) == (ref["committed_units"], ref["new_effects"], ref["replays"], ref["rejected_mismatched_keys"])
a = json.dumps({"client": "demo", "key": "K8", "amount": 5}).encode(); b = json.dumps({"client": "demo", "key": "K9", "amount": 7}).encode()
cli.sendall(struct.pack("!I", len(a)) + a + struct.pack("!I", len(b)) + b)   # two records, ONE send
print("two records in one send -> replies:", recv_rec(cli)["status"], recv_rec(cli)["status"])   # still two separate messages

```
**Reference solution**
```python
import csv, json, os, socket, struct, threading
def send_rec(s, obj):
    b = json.dumps(obj).encode(); s.sendall(struct.pack("!I", len(b)) + b)
def recv_exact(s, n):
    buf = b""
    while len(buf) < n:
        chunk = s.recv(n - len(buf))
        if not chunk: raise ConnectionError("closed mid-record")
        buf += chunk
    return buf
def recv_rec(s):
    (n,) = struct.unpack("!I", recv_exact(s, 4))
    if n > 4096: raise ValueError("record too large")            # validate before allocating
    return json.loads(recv_exact(s, n))
store = {}
def handle(req):
    k = (req["client"], req["key"])
    if k not in store:
        store[k] = req["amount"]; return {"status": "applied"}
    return {"status": "replayed"} if store[k] == req["amount"] else {"status": "rejected"}
srv = socket.socket(); srv.bind(("127.0.0.1", 0)); srv.listen(1); port = srv.getsockname()[1]
def serve():
    c, _ = srv.accept()
    with c:
        try:
            while True: send_rec(c, handle(recv_rec(c)))
        except (ConnectionError, OSError): pass
threading.Thread(target=serve, daemon=True).start()
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch11_requests.csv"))))
cli = socket.create_connection(("127.0.0.1", port), timeout=5); out = []        # timeout: a bug can never hang the lab
for r in rows:
    send_rec(cli, {"client": r["client"], "key": r["operation_key"], "amount": int(r["amount_units"])}); out.append(recv_rec(cli)["status"])
print("statuses:", out); assert out == ["applied", "applied", "replayed", "applied", "rejected", "replayed"]
ref = json.load(open(os.path.join(PKG, "case_results.json")))["11"]
print("committed units", sum(store.values()), "| package model:", ref["committed_units"], ref["new_effects"], ref["replays"], ref["rejected_mismatched_keys"])
assert (sum(store.values()), out.count("applied"), out.count("replayed"), out.count("rejected")) == (ref["committed_units"], ref["new_effects"], ref["replays"], ref["rejected_mismatched_keys"])
a = json.dumps({"client": "demo", "key": "K8", "amount": 5}).encode(); b = json.dumps({"client": "demo", "key": "K9", "amount": 7}).encode()
cli.sendall(struct.pack("!I", len(a)) + a + struct.pack("!I", len(b)) + b)   # two records, ONE send
print("two records in one send -> replies:", recv_rec(cli)["status"], recv_rec(cli)["status"])   # still two separate messages

```
**Verified output**
```
statuses: ['applied', 'applied', 'replayed', 'applied', 'rejected', 'replayed']
committed units 1000 | package model: 1000 3 2 1
two records in one send -> replies: applied applied
```
**Exercises and solutions**
- *Why must recv_exact loop instead of calling recv(n) once?*
```python
print("recv may return fewer bytes than requested because TCP is a stream; the loop accumulates until n bytes arrive.")
```
```
recv may return fewer bytes than requested because TCP is a stream; the loop accumulates until n bytes arrive.
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L39: Permission audit from a dataset and shared-storage sizing
*Chapter 12 - Network Operating Systems and Shared Services | Python + CSV dataset | UG core | 10 marks*

**Objectives**
- Evaluate owner/group/other access for a table of requests
- Compare with the package's results
- Size a shared service by utilisation

**Background**

Unix applies only the first matching class: owner, else group, else others. Octal modes are 3 digits (e.g. 750 = rwxr-x---). Utilisation of a single shared resource is arrival rate x service demand; values at or above 1 mean saturation.

**Procedure**
1. Implement can(actor, member, owner, mode, op).
2. Audit every row of ch12_permissions.csv and print the verdicts.
3. Compare with case_results.json.
4. Compute utilisation for 60 requests/s at 12.5 ms storage service each.

**Starter code**
```python
import csv, json, os
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch12_permissions.csv"))))
def can(actor, member, owner, mode_octal, op):
    bit = {"read": 4, "write": 2, "execute": 1}[op]; m = int(mode_octal, 8)
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
res = json.load(open(os.path.join(PKG, "case_results.json")))["12"]
for r, ref in zip(rows, res):
    ok = can(r["actor"], r["member"], r["owner"], r["mode_octal"], r["operation"])
    print(f"{r['resource']:8s} {r['mode_octal']} {r['actor']:9s} member={r['member']} {r['operation']:7s} -> {'allow' if ok else 'deny '}")
    assert ok == ref["allowed"]
print("all", len(rows), "verdicts match the package")
rho = 60 * 0.0125
print("utilisation at 60 req/s x 12.5 ms =", rho, "(adding network bandwidth does not reduce this demand)")

```
**Reference solution**
```python
import csv, json, os
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch12_permissions.csv"))))
def can(actor, member, owner, mode_octal, op):
    bit = {"read": 4, "write": 2, "execute": 1}[op]; m = int(mode_octal, 8)
    cls = (m >> 6) if actor == owner else (m >> 3) if int(member) else m
    return bool(cls & 7 & bit)
res = json.load(open(os.path.join(PKG, "case_results.json")))["12"]
for r, ref in zip(rows, res):
    ok = can(r["actor"], r["member"], r["owner"], r["mode_octal"], r["operation"])
    print(f"{r['resource']:8s} {r['mode_octal']} {r['actor']:9s} member={r['member']} {r['operation']:7s} -> {'allow' if ok else 'deny '}")
    assert ok == ref["allowed"]
print("all", len(rows), "verdicts match the package")
rho = 60 * 0.0125
print("utilisation at 60 req/s x 12.5 ms =", rho, "(adding network bandwidth does not reduce this demand)")

```
**Verified output**
```
notes    750 lecturer  member=1 write   -> allow
notes    750 student1  member=1 read    -> allow
notes    750 student1  member=1 write   -> deny 
notes    750 visitor   member=0 execute -> deny 
data     640 student1  member=1 read    -> allow
data     640 visitor   member=0 read    -> deny 
all 6 verdicts match the package
utilisation at 60 req/s x 12.5 ms = 0.75 (adding network bandwidth does not reduce this demand)
```
**Exercises and solutions**
- *Which actor/operation pairs are denied?*
```python
print([(r["actor"], r["operation"]) for r, ref in zip(rows, res) if not ref["allowed"]])
```
```
[('student1', 'write'), ('visitor', 'execute'), ('visitor', 'read')]
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L40: Integrity versus authentication: CRC-32, SHA-256 and HMAC tamper experiment
*Chapter 14 - System Administration, Security, Backup and Recovery | Python | UG core | 10 marks*

**Objectives**
- Show that a CRC detects accidents but not deliberate edits
- Show that an HMAC needs the secret key
- Quantify brute-force search space for passwords

**Background**

A CRC is a public, linear function: an attacker who changes a message simply recomputes it. A plain hash is also recomputable. An HMAC adds a secret key, so only key holders produce valid tags. MD5 and SHA-1 have known collision attacks. Toy examples only - real systems need key management, nonces and TLS.

**Procedure**
1. Implement accept(msg, tag, scheme) for 'crc', 'sha256' and 'hmac'.
2. Let the attacker forge a message and recompute whatever they can.
3. Observe which schemes accept the forgery.
4. Compute the average brute-force time for a password space.

**Starter code**
```python
import zlib, hashlib, hmac
KEY = b"server-secret"
def tag(msg, scheme):
    return {"crc": zlib.crc32(msg).to_bytes(4, "big"), "sha256": hashlib.sha256(msg).digest(), "hmac": hmac.new(KEY, msg, hashlib.sha256).digest()}[scheme]
def accept(msg, t, scheme):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
msg = b"transfer 100 to alice"; forged = b"transfer 900 to mallory"
print("scheme   honest accepted   forgery accepted (attacker recomputes without the key)")
for scheme in ("crc", "sha256", "hmac"):
    honest = accept(msg, tag(msg, scheme), scheme)
    attacker_tag = {"crc": zlib.crc32(forged).to_bytes(4, "big"), "sha256": hashlib.sha256(forged).digest(), "hmac": hashlib.sha256(forged).digest()}[scheme]   # no key for HMAC
    print(f"{scheme:8s} {honest!s:16s} {accept(forged, attacker_tag, scheme)}")
    assert honest
assert accept(forged, zlib.crc32(forged).to_bytes(4, "big"), "crc") and accept(forged, hashlib.sha256(forged).digest(), "sha256") and not accept(forged, hashlib.sha256(forged).digest(), "hmac")
print("digest sizes (hex chars): MD5", 128 // 4, "SHA-1", 160 // 4, "SHA-256", 256 // 4, "SHA-512", 512 // 4)
space = 62 ** 8; print(f"8 chars over 62 symbols: {space:.3e} guesses; average at 1e9/s = {space / 2 / 1e9 / 3600:.1f} hours")

```
**Reference solution**
```python
import zlib, hashlib, hmac
KEY = b"server-secret"
def tag(msg, scheme):
    return {"crc": zlib.crc32(msg).to_bytes(4, "big"), "sha256": hashlib.sha256(msg).digest(), "hmac": hmac.new(KEY, msg, hashlib.sha256).digest()}[scheme]
def accept(msg, t, scheme):
    return hmac.compare_digest(tag(msg, scheme), t)
msg = b"transfer 100 to alice"; forged = b"transfer 900 to mallory"
print("scheme   honest accepted   forgery accepted (attacker recomputes without the key)")
for scheme in ("crc", "sha256", "hmac"):
    honest = accept(msg, tag(msg, scheme), scheme)
    attacker_tag = {"crc": zlib.crc32(forged).to_bytes(4, "big"), "sha256": hashlib.sha256(forged).digest(), "hmac": hashlib.sha256(forged).digest()}[scheme]   # no key for HMAC
    print(f"{scheme:8s} {honest!s:16s} {accept(forged, attacker_tag, scheme)}")
    assert honest
assert accept(forged, zlib.crc32(forged).to_bytes(4, "big"), "crc") and accept(forged, hashlib.sha256(forged).digest(), "sha256") and not accept(forged, hashlib.sha256(forged).digest(), "hmac")
print("digest sizes (hex chars): MD5", 128 // 4, "SHA-1", 160 // 4, "SHA-256", 256 // 4, "SHA-512", 512 // 4)
space = 62 ** 8; print(f"8 chars over 62 symbols: {space:.3e} guesses; average at 1e9/s = {space / 2 / 1e9 / 3600:.1f} hours")

```
**Verified output**
```
scheme   honest accepted   forgery accepted (attacker recomputes without the key)
crc      True             True
sha256   True             True
hmac     True             False
digest sizes (hex chars): MD5 32 SHA-1 40 SHA-256 64 SHA-512 128
8 chars over 62 symbols: 2.183e+14 guesses; average at 1e9/s = 30.3 hours
```
**Exercises and solutions**
- *A single flipped bit: does CRC-32 notice it?*
```python
m = bytearray(msg); m[3] ^= 1; print(zlib.crc32(bytes(m)) != zlib.crc32(msg))
```
```
True
```
**Rubric**
- Correct, working implementation: 4
- Verification evidence (tests, screenshots or printed checks): 3
- Analysis, units and assumptions: 2
- Report clarity: 1

## L00: Lab 0 - Environment: install and verify Packet Tracer, Wireshark and GNS3
*Chapter 1 - Foundations of Data Communication | Packet Tracer + Wireshark + GNS3 + Python | UG core | 10 marks*

**Objectives**
- Install the three tools from their vendor sources and verify each with evidence
- Read tool versions programmatically and judge them against minimums
- Diagnose a missing component from the environment report

**Background**

Every later practical depends on a working environment. The platform's checker reads versions and capture permissions where it can; Packet Tracer's version cannot be read from outside the program, so it is only located. The guide was written from vendor documentation checked on 2026-11-13, not from installing the tools in the authoring environment.

**Procedure**
1. Run `python env_check.py` and keep the output.
2. Follow the installation guide below for your OS; collect evidence E1-E4.
3. Implement parse_version (task) and confirm the checker logic on a simulated machine.
4. Re-run env_check on your own machine and fix every 'missing' item.

**Starter code**
```python
import re, env_check as E
def parse_version(text):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
samples = {"TShark (Wireshark) 4.6.0 (v4.6.0-0-g1234abcd).": "4.6.0", "2.2.59": "2.2.59", "Welcome to Virtual PC Simulator, version 0.8.2": "0.8.2",
           "Docker version 27.3.1, build ce12230": "27.3.1", "ubridge version 0.9.19": "0.9.19", "no version here": None}
for text, want in samples.items():
    assert parse_version(text) == want == E.parse_version(text), text
print("version parsing: OK for", len(samples), "tool outputs")
class R:
    def __init__(self, out, rc=0): self.stdout, self.stderr, self.returncode = out, "", rc
FAKE = {n: f"/usr/bin/{n}" for n in ("tshark", "dumpcap", "gns3server", "gns3", "docker", "vpcs", "ubridge", "dynamips")}
OUT = {"tshark": "TShark (Wireshark) 4.6.0 (v4.6.0-0-g1)\n", "dumpcap": "1. eth0\n2. any\n3. lo (Loopback)\n", "gns3server": "2.2.59\n", "docker": "27.3.1\n",
       "vpcs": "Welcome to Virtual PC Simulator, version 0.8.2\n", "ubridge": "ubridge version 0.9.19\n", "dynamips": "Cisco 7200 Simulation Platform (version 0.2.23-amd64/Linux stable)\n"}
fake_run = lambda cmd, timeout=10: R(OUT.get(cmd[0].split("/")[-1], ""))
good = E.check_environment("Linux", run=fake_run, which=lambda n: FAKE.get(n), read=lambda p: "flags : fpu vmx" if "cpuinfo" in p else "MemTotal: 16777216 kB")
st = {c["name"]: c["status"] for c in good}
assert all(st[k] == "ok" for k in ("Wireshark", "Capture permission", "GNS3", "Docker", "VPCS")) and E.summary(good)["ready_for_gns3"] and E.summary(good)["ready_for_wireshark"]
print("simulated fully-equipped machine:", E.summary(good))
bad = E.check_environment("Windows", run=fake_run, which=lambda n: None, read=lambda p: "")
sb = {c["name"]: c for c in bad}
assert sb["Wireshark"]["status"] == "missing" and "Npcap" in sb["Wireshark"]["fix"] and sb["GNS3"]["status"] == "missing" and sb["Docker"]["status"] == "missing"
assert sb["Packet Tracer"]["status"] == "info"              # never claimed as verified
print("simulated empty Windows machine -> fixes offered:", [c["name"] for c in bad if c["status"] == "missing"])
real = E.check_environment()
print("THIS machine:"); [print(f"  [{c['status']:7s}] {c['name']:22s} {c['detail'][:90]}") for c in real]
print("summary:", E.summary(real))

```
**Reference solution**
```python
import re, env_check as E
def parse_version(text):
    m = re.search(r"(\d+\.\d+(?:\.\d+)+)", text) or re.search(r"(\d+\.\d+)", text)
    return m.group(1) if m else None
samples = {"TShark (Wireshark) 4.6.0 (v4.6.0-0-g1234abcd).": "4.6.0", "2.2.59": "2.2.59", "Welcome to Virtual PC Simulator, version 0.8.2": "0.8.2",
           "Docker version 27.3.1, build ce12230": "27.3.1", "ubridge version 0.9.19": "0.9.19", "no version here": None}
for text, want in samples.items():
    assert parse_version(text) == want == E.parse_version(text), text
print("version parsing: OK for", len(samples), "tool outputs")
class R:
    def __init__(self, out, rc=0): self.stdout, self.stderr, self.returncode = out, "", rc
FAKE = {n: f"/usr/bin/{n}" for n in ("tshark", "dumpcap", "gns3server", "gns3", "docker", "vpcs", "ubridge", "dynamips")}
OUT = {"tshark": "TShark (Wireshark) 4.6.0 (v4.6.0-0-g1)\n", "dumpcap": "1. eth0\n2. any\n3. lo (Loopback)\n", "gns3server": "2.2.59\n", "docker": "27.3.1\n",
       "vpcs": "Welcome to Virtual PC Simulator, version 0.8.2\n", "ubridge": "ubridge version 0.9.19\n", "dynamips": "Cisco 7200 Simulation Platform (version 0.2.23-amd64/Linux stable)\n"}
fake_run = lambda cmd, timeout=10: R(OUT.get(cmd[0].split("/")[-1], ""))
good = E.check_environment("Linux", run=fake_run, which=lambda n: FAKE.get(n), read=lambda p: "flags : fpu vmx" if "cpuinfo" in p else "MemTotal: 16777216 kB")
st = {c["name"]: c["status"] for c in good}
assert all(st[k] == "ok" for k in ("Wireshark", "Capture permission", "GNS3", "Docker", "VPCS")) and E.summary(good)["ready_for_gns3"] and E.summary(good)["ready_for_wireshark"]
print("simulated fully-equipped machine:", E.summary(good))
bad = E.check_environment("Windows", run=fake_run, which=lambda n: None, read=lambda p: "")
sb = {c["name"]: c for c in bad}
assert sb["Wireshark"]["status"] == "missing" and "Npcap" in sb["Wireshark"]["fix"] and sb["GNS3"]["status"] == "missing" and sb["Docker"]["status"] == "missing"
assert sb["Packet Tracer"]["status"] == "info"              # never claimed as verified
print("simulated empty Windows machine -> fixes offered:", [c["name"] for c in bad if c["status"] == "missing"])
real = E.check_environment()
print("THIS machine:"); [print(f"  [{c['status']:7s}] {c['name']:22s} {c['detail'][:90]}") for c in real]
print("summary:", E.summary(real))

```
**Verified output**
```
version parsing: OK for 6 tool outputs
simulated fully-equipped machine: {'ok': 11, 'warn': 1, 'missing': 1, 'info': 1, 'ready_for_wireshark': True, 'ready_for_gns3': True}
simulated empty Windows machine -> fixes offered: ['python:streamlit', 'Wireshark', 'GNS3', 'Docker']
THIS machine:
  [ok     ] Python                 3.12.3
  [missing] python:streamlit       not installed
  [ok     ] python:pandas          importable
  [missing] Wireshark              dumpcap/tshark not found
  [missing] GNS3                   gns3 / gns3server not found
  [info   ] Dynamips (IOS emulator) not on PATH
  [warn   ] VPCS                   not on PATH
  [warn   ] ubridge                not on PATH
  [missing] Docker                 not installed (needed for the FRR container nodes in lab L44)
  [info   ] Packet Tracer          not found automatically (it is not on PATH by default)
  [warn   ] CPU virtualization     no vmx/svm flag (disabled in BIOS/UEFI, or you are inside a VM without nested virtualizati
  [warn   ] RAM                    3.9 GB (recommended >= 8 GB for GNS3 + Docker + Packet Tracer)
  [warn   ] Free disk              11 GB free (recommended >= 20 GB)
summary: {'ok': 2, 'warn': 5, 'missing': 4, 'info': 2, 'ready_for_wireshark': False, 'ready_for_gns3': False}
```
**Exercises and solutions**
- *Which checks would you fix first on a laptop with Wireshark but no capture permission?*
```python
print([c["name"] for c in good][:6], "-> start with Capture permission: on Linux add the user to the wireshark group and log in again")
```
```
['Python', 'python:streamlit', 'python:pandas', 'Wireshark', 'Capture permission', 'GNS3'] -> start with Capture permission: on Linux add the user to the wireshark group and log in again
```
**Device track (template)**
```
## Lab 0 - Environment setup: Packet Tracer, Wireshark and GNS3

**Outcome:** a machine on which the Wireshark, Packet Tracer and GNS3 labs (L41-L44) can run, with evidence that each tool works.
**Time:** 60-120 minutes (downloads dominate). **Check first:** `python env_check.py` (or the *Lab 0* page of this platform).

> Versions and download rules below were checked on 2026-11-13 from vendor pages and third-party summaries (`realtools/tools_matrix.json`).
> **Verify each item on the vendor site before you start.** Use only the vendor's own download pages.

### 0. Prerequisites
| Need | Why | Check |
|---|---|---|
| 64-bit Windows 10/11, macOS or Ubuntu LTS | all three tools | `env_check.py` prints your platform |
| 8 GB RAM recommended (4 GB workable for Packet Tracer + Wireshark only) | GNS3 + Docker nodes are the heavy part | RAM line |
| 20 GB free disk | GNS3 images, Docker layers, captures | Free disk line |
| CPU virtualization (VT-x / AMD-V) for the GNS3 VM or QEMU | only if you use the GNS3 VM | CPU virtualization line |
| Free accounts: Cisco Networking Academy (Packet Tracer), GNS3 (download page) | download gates | - |
| Administrator rights for the installers | Npcap / ubridge need them | - |

### 1. Wireshark (stable branch 4.6.x in Nov 2026)
* **Windows:** download the installer from wireshark.org/download.html. Keep **Npcap** ticked (bundled; WinPcap is no longer supported). Reboot if asked.
* **macOS:** the universal `.dmg` (Intel and Apple Silicon). Install the *ChmodBPF* package it offers, then log out and in.
* **Ubuntu/Debian:** `sudo apt install wireshark`, answer **Yes** to "Should non-superusers be able to capture packets?", then `sudo usermod -aG wireshark $USER` and log out/in. (Repository versions can lag the vendor release.)
* **Verify:** Help > About shows the version. Capture > Options lists interfaces. File > Open `realtools/captures/04_http_session.pcapng` - it must open and show 15 packets.
* **Evidence E1:** screenshot of Help > About + the opened file.

### 2. Cisco Packet Tracer (current major release 9.0; 8.2.2 still common in CCNA courses)
* Create a free **Cisco Networking Academy / SkillsForAll** account and enrol in the free *Getting Started with Cisco Packet Tracer* course, then download from the **Resource Hub**. Do not use third-party mirrors.
* **Windows:** run the installer. **macOS:** open the `.dmg`. **Ubuntu:** install the supplied `.deb` (`sudo apt install ./CiscoPacketTracer_*.deb`); if a dependency complains, install it as the error asks.
* **First run:** log in with your Networking Academy account. Help > About shows the version.
* **Verify:** place one 2911 router and one PC, connect them with an automatic cable, open the router CLI and run `show ip interface brief`.
* **Evidence E2:** screenshot of Help > About and the CLI output.

### 3. GNS3 (stable line 2.2.x; new 3.0.x line with a login-protected API)
* **Windows:** the all-in-one installer from gns3.com (free account to download). Tick **Dynamips, VPCS, ubridge** and (if offered) **Wireshark/Npcap**. Allow the **GNS3 VM** option only if you have VirtualBox/VMware/Hyper-V.
* **macOS:** the `.dmg`; use a **GNS3 VM** (VMware Fusion or VirtualBox) for Docker nodes.
* **Ubuntu:** `sudo add-apt-repository ppa:gns3/ppa && sudo apt update && sudo apt install gns3-server gns3-gui dynamips vpcs ubridge`. When asked, allow non-root use of ubridge. Add yourself to the groups `ubridge`, `libvirt`, `kvm`, `wireshark`, `docker`, then log out/in.
* **Docker (needed for FRR router nodes):** Ubuntu `sudo apt install docker.io && sudo usermod -aG docker $USER`; on Windows/macOS use the GNS3 VM, which includes Docker.
* **First run wizard:** choose *Run appliances on my local computer* (Linux/Windows) or the GNS3 VM. Import the **FRR** appliance (File > Import appliance, or the Appliance Marketplace) and let it pull the Docker image.
* **Verify:** new project, drag a **VPCS** and an **Ethernet switch**, link them, start, open the VPCS console, run `ip 10.9.9.2/24 10.9.9.1` then `show ip`.
* **Evidence E3:** screenshot of the project with green (started) links and the VPCS console.

### 4. Run the platform check
`python env_check.py` should show Wireshark = ok, GNS3 = ok, Docker = ok, VPCS = ok. Packet Tracer is reported as *info* only (its version cannot be read from outside the program). Paste the output as evidence **E4**.

### 5. Common problems
| Symptom | Likely cause | Fix |
|---|---|---|
| Wireshark lists no interfaces | no capture permission / no Npcap | Linux: join `wireshark` group, re-login; Windows: repair Npcap; macOS: install ChmodBPF |
| GNS3 nodes will not start | ubridge/permissions, or no VM | add groups (Linux) or use the GNS3 VM; check `ubridge` on PATH |
| FRR/Docker node missing | Docker not running or image not pulled | start Docker; re-import the FRR appliance |
| Packet Tracer asks to log in every time | Networking Academy account not linked | log in once; check the system clock |
| Everything is slow | RAM or virtualization | close other apps; use fewer nodes; enable VT-x/AMD-V |
| `env_check.py` says Packet Tracer "not found" | it is not on PATH by default | this is normal; launch it from its icon |

### 6. What to submit
E1-E4, the output of `env_check.py --json`, and two sentences stating anything that differed from this guide (versions, menus). **Honest scope:** this guide was written from vendor documentation, not from installing the tools in the authoring environment.
```
**Rubric**
- Python task passes its checks on this platform: 3
- Native tool evidence recorded in the capture table (screenshots / pasted output from the REAL tool): 4
- Analysis: faults or findings explained from evidence: 2
- Report clarity and an honest scope statement: 1

## L41: Wireshark I: read real capture files - handshakes, ARP, DNS, DHCP (casebook C1-C4)
*Chapter 4 - Protocols, OSI and TCP/IP Architecture | Wireshark + Python | UG core | 10 marks*

**Objectives**
- Open pcap and pcapng files, apply display filters, use Statistics windows
- Measure a TCP handshake RTT and match it to the analyzer
- Identify a rogue DHCP server and a DNS typo from packets

**Background**

The casebook files are synthetic captures with known construction. Work in Wireshark first, then use the platform's analyzer (a separate parser) to check your numbers; any disagreement is a finding to explain. TCP/DNS analysis flags here approximate Wireshark's.

**Procedure**
1. Open each capture in Wireshark and answer the case questions (guide below).
2. Implement handshake_rtt_ms with pcap_tools.dissect and test it on the pcap and pcapng versions of case C4.
3. Compare analyzer facts with your Wireshark readings.
4. Record screenshots with the filter visible.

**Starter code**
```python
import os, pcap_tools as P, pcap_cases as C
cap = lambda name: os.path.join(RT, "captures", name)
def handshake_rtt_ms(packets):
    """ms from the first SYN to the final ACK of the first TCP connection (None if no handshake)."""
    syn = synack = None
    for p in packets:
        d = P.dissect(p)
        if "tcp" not in d: continue
        f, pay = d["tcp"]["flags"], d["tcp"]["payload"]
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return None
pcap, ng = P.read_capture(cap("04_http_session.pcap")), P.read_capture(cap("04_http_session.pcapng"))
assert [p.data for p in pcap] == [p.data for p in ng]                      # same frames in both file formats
rtt = handshake_rtt_ms(pcap); print("C4 handshake RTT (SYN -> final ACK):", rtt, "ms")
assert rtt == handshake_rtt_ms(ng) == 40.1
A = {c["id"]: P.analyze(P.read_capture(cap(c["file"]))) for c in C.CASES if c["id"] in ("C1", "C2", "C3", "C4")}
assert A["C4"]["tcp"][0]["initial_rtt_ms"] == rtt
for cid, a in A.items(): print(cid, "packets", a["packets"], "protocols", a["protocols"])
print("C1 ARP:", A["C1"]["arp"], "| echo RTTs (ms):", A["C1"]["icmp"]["echo_rtts_ms"], "| unreachable:", A["C1"]["icmp"]["unreachable"])
nx = [t for t in A["C2"]["dns"] if t["rcode"] == 3]; print("C2 NXDOMAIN:", [t["qname"] for t in nx], "| retried name:", [(t["qname"], t["queries"], t["servers"]) for t in A["C2"]["dns"] if t["queries"] > 1])
print("C3 sequence:", A["C3"]["dhcp"]["sequence"], "| offers:", [(o["server"], o["yiaddr"]) for o in A["C3"]["dhcp"]["offers"]])
print("C4 server bytes:", A["C4"]["tcp"][0]["bytes_server"], "| refused:", [t["server"] for t in A["C4"]["tcp"] if t["reset"]])
for cid in ("C1", "C2", "C3", "C4"): print(cid, "expert:", A[cid]["expert"])
assert len(A["C3"]["dhcp"]["offers"]) == 2 and nx[0]["qname"] == "wwww.example.org"

```
**Reference solution**
```python
import os, pcap_tools as P, pcap_cases as C
cap = lambda name: os.path.join(RT, "captures", name)
def handshake_rtt_ms(packets):
    """ms from the first SYN to the final ACK of the first TCP connection (None if no handshake)."""
    syn = synack = None
    for p in packets:
        d = P.dissect(p)
        if "tcp" not in d: continue
        f, pay = d["tcp"]["flags"], d["tcp"]["payload"]
        if f & P.SYN and not f & P.ACK and syn is None: syn = p.ts
        elif f & P.SYN and f & P.ACK and synack is None: synack = p.ts
        elif synack is not None and f & P.ACK and not pay: return round((p.ts - syn) * 1000, 3)
    return None
pcap, ng = P.read_capture(cap("04_http_session.pcap")), P.read_capture(cap("04_http_session.pcapng"))
assert [p.data for p in pcap] == [p.data for p in ng]                      # same frames in both file formats
rtt = handshake_rtt_ms(pcap); print("C4 handshake RTT (SYN -> final ACK):", rtt, "ms")
assert rtt == handshake_rtt_ms(ng) == 40.1
A = {c["id"]: P.analyze(P.read_capture(cap(c["file"]))) for c in C.CASES if c["id"] in ("C1", "C2", "C3", "C4")}
assert A["C4"]["tcp"][0]["initial_rtt_ms"] == rtt
for cid, a in A.items(): print(cid, "packets", a["packets"], "protocols", a["protocols"])
print("C1 ARP:", A["C1"]["arp"], "| echo RTTs (ms):", A["C1"]["icmp"]["echo_rtts_ms"], "| unreachable:", A["C1"]["icmp"]["unreachable"])
nx = [t for t in A["C2"]["dns"] if t["rcode"] == 3]; print("C2 NXDOMAIN:", [t["qname"] for t in nx], "| retried name:", [(t["qname"], t["queries"], t["servers"]) for t in A["C2"]["dns"] if t["queries"] > 1])
print("C3 sequence:", A["C3"]["dhcp"]["sequence"], "| offers:", [(o["server"], o["yiaddr"]) for o in A["C3"]["dhcp"]["offers"]])
print("C4 server bytes:", A["C4"]["tcp"][0]["bytes_server"], "| refused:", [t["server"] for t in A["C4"]["tcp"] if t["reset"]])
for cid in ("C1", "C2", "C3", "C4"): print(cid, "expert:", A[cid]["expert"])
assert len(A["C3"]["dhcp"]["offers"]) == 2 and nx[0]["qname"] == "wwww.example.org"

```
**Verified output**
```
C4 handshake RTT (SYN -> final ACK): 40.1 ms
C1 packets 12 protocols {'ARP': 2, 'ICMP': 10}
C2 packets 8 protocols {'DNS': 8}
C3 packets 5 protocols {'DHCP': 5}
C4 packets 15 protocols {'TCP': 13, 'HTTP': 2}
C1 ARP: {'requests': 1, 'replies': 1, 'conflicts': {}} | echo RTTs (ms): [1.2, 0.9, 1.1, 1.0] | unreachable: [{'n': 12, 'code': 1, 'from_': '192.168.10.1'}]
C2 NXDOMAIN: ['wwww.example.org'] | retried name: [('intranet.campus.example', 3, ['192.168.10.53', '192.168.10.54'])]
C3 sequence: ['Discover', 'Offer', 'Offer', 'Request', 'Ack'] | offers: [('192.168.10.1', '192.168.10.101'), ('192.168.10.250', '192.168.10.150')]
C4 server bytes: 2966 | refused: ['203.0.113.80:8080']
C1 expert: ['#12: ICMP destination unreachable (code 1) from 192.168.10.1']
C2 expert: ['DNS NXDOMAIN for wwww.example.org', 'DNS query for intranet.campus.example sent 3 times']
C3 expert: ['DHCP: offers from more than one server (192.168.10.1, 192.168.10.250) - possible rogue DHCP server']
C4 expert: ['TCP connection 192.168.10.10:51001 -> 203.0.113.80:8080 refused (RST)']
```
**Exercises and solutions**
- *Which display filter isolates only the refused connection in C4?*
```python
print("tcp.flags.reset == 1   (or tcp.port == 8080)")
```
```
tcp.flags.reset == 1   (or tcp.port == 8080)
```
- *How long did the DNS resolver take for the first successful name in C2 (ms)?*
```python
print(A["C2"]["dns"][0]["delay_ms"])
```
```
12.5
```
**Device track (template)**
```
## Wireshark casebook (labs L41 and L42)

**Files:** `realtools/captures/*.pcap` (and `04_http_session.pcapng`). They are **synthetic, byte-accurate captures** built for teaching - not recordings of a live network - so addresses are documentation/private ranges and timings are exact round numbers.

### Workflow for every case
1. File > Open the capture. Note packet count and duration (Statistics > Capture File Properties).
2. Statistics > **Protocol Hierarchy** and **Conversations** (IPv4 / TCP / UDP tabs). Record the top talkers.
3. Apply the display filters listed for the case. Colour rules and the *Info* column tell the story; add a column for `frame.time_delta_displayed` (View > Time Display Format > *Seconds Since Previous Displayed Packet*).
4. **Analyze > Expert Information** - list every warning and note.
5. Answer the case questions, **then** run `python -c "import pcap_tools as P; import json; print(json.dumps(P.analyze(P.read_capture('realtools/captures/FILE')), indent=1))"` (or the platform page) and compare with what you found. A difference is a finding: investigate it.
6. To see the checksums verified: Edit > Preferences > Protocols > TCP / UDP / IPv4 > tick *Validate the checksum if possible*; correct frames show `[correct]`.

### Cases
| Case | File | Skills | Useful filters |
|---|---|---|---|
| C1 ARP, ping, unreachable | `01_arp_icmp_unreachable.pcap` | ARP resolution, ICMP echo RTT, ICMP type 3 | `arp`, `icmp.type == 8`, `icmp.type == 3` |
| C2 DNS failures | `02_dns_failures.pcap` | transaction IDs, NXDOMAIN, retransmitted queries, second resolver | `dns`, `dns.flags.rcode == 3`, `dns.flags.response == 0` |
| C3 DHCP and a rogue server | `03_dhcp_rogue_server.pcap` | DORA, option 53/54/51/3/6, two offers | `dhcp` (older builds: `bootp`), `dhcp.option.dhcp == 2` |
| C4 One web page | `04_http_session.pcap(ng)` | handshake RTT, Follow TCP Stream, segmentation, FIN vs RST | `tcp.stream eq 0`, `http`, `tcp.flags.reset == 1` |
| C5 TCP loss recovery | `05_tcp_loss_recovery.pcap` | duplicate ACKs, fast retransmit, RTO, sequence graph | `tcp.analysis.retransmission`, `tcp.analysis.duplicate_ack`, `tcp.analysis.fast_retransmission` |
| C6 Trunk, OSPF, IPv6 ND | `06_trunk_ospf_nd.pcap` | 802.1Q tags, OSPF Hello timers, ICMPv6 NS/NA | `vlan.id == 10`, `ospf.msg.hello`, `icmpv6.type == 135 \|\| icmpv6.type == 136` |

### Extra tools to practise (all in Wireshark)
* **Statistics > I/O Graphs** (C5: spot the 250 ms stall), **TCP Stream Graphs > Time Sequence (tcptrace)** (C5), **Statistics > Flow Graph** (C2, C4), **Analyze > Follow > TCP Stream** (C4), **File > Export Objects > HTTP** (C4).
* **Capture filters (BPF)** are typed *before* capturing and use a different syntax from display filters: `host 192.168.10.10`, `port 53`, `tcp port 80`, `icmp`, `vlan 10`. Display filters use field names: `ip.addr == 192.168.10.10`.
* **Export:** File > Save As to pcapng (default) or pcap; both open in `pcap_tools.read_capture`.

### Capture your own (real) traffic
Start a capture on your Wi-Fi/Ethernet interface with the capture filter `port 53 or icmp`, run `ping 8.8.8.8` and `nslookup example.org`, stop, save, then run the platform analyzer on **your** file. Do this only on networks you are allowed to monitor.
```
**Rubric**
- Python task passes its checks on this platform: 3
- Native tool evidence recorded in the capture table (screenshots / pasted output from the REAL tool): 4
- Analysis: faults or findings explained from evidence: 2
- Report clarity and an honest scope statement: 1

## L42: Wireshark II: troubleshooting casebook - TCP loss recovery, OSPF timers, VLAN trunk (C5, C6)
*Chapter 15 - Performance, Troubleshooting, Emerging Trends and Design Project | Wireshark + Python | PG extension | 10 marks*

**Objectives**
- Read duplicate ACKs, fast retransmit and a retransmission timeout from a capture
- Detect an OSPF Hello-timer mismatch and 802.1Q tagging
- Write a retransmission detector and validate it against the analyzer

**Background**

C5 is captured at the sender, so original and retransmitted segments both appear: three duplicate ACKs trigger a fast retransmission, a tail loss needs the timeout. In C6 one router's Hello/Dead timers differ, so it can never become a neighbour. Both files are synthetic.

**Procedure**
1. Open C5; filter `tcp.analysis.flags`; open Statistics > TCP Stream Graphs > Time Sequence (tcptrace).
2. Open C6; filter `ospf.msg.hello` and add columns for hello and dead intervals.
3. Implement `retransmissions` with dissect() and compare with the analyzer.
4. Write a one-paragraph diagnosis for each case.

**Starter code**
```python
import os, pcap_tools as P, pcap_cases as C
cap = lambda name: os.path.join(RT, "captures", name)
c5 = P.read_capture(cap("05_tcp_loss_recovery.pcap"))
def retransmissions(packets):
    """frame numbers of data segments whose bytes were already sent in the same direction"""
    maxend, out = {}, []
    for p in packets:
        d = P.dissect(p)
        if "tcp" not in d or not d["tcp"]["payload"]: continue
        key = (d["ip"]["src"], d["tcp"]["sport"], d["ip"]["dst"], d["tcp"]["dport"])
        end = d["tcp"]["seq"] + len(d["tcp"]["payload"])
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return out
mine = retransmissions(c5); a5 = P.analyze(c5)["tcp"][0]
print("retransmitted frames:", mine, "| analyzer:", a5["retransmissions"], "(fast", a5["fast_retransmissions"], "timeout", a5["timeout_retransmissions"], ") duplicate ACKs:", a5["dup_acks"])
assert len(mine) == a5["retransmissions"] == 2 and a5["dup_acks"] == 3 and a5["fast_retransmissions"] == 1
D = {p.number: P.dissect(p) for p in c5}
orig10 = next(p for p in c5 if P.dissect(p)["tcp"]["payload"] and P.dissect(p)["tcp"]["seq"] == D[mine[1]]["tcp"]["seq"])
gap = round((c5[mine[1] - 1].ts - orig10.ts) * 1000, 1); print("timeout retransmission gap:", gap, "ms (retransmission timer)"); assert gap == 250.0
fast_gap = round((c5[mine[0] - 1].ts - c5[mine[0] - 2].ts) * 1000, 2); print("fast retransmit left", fast_gap, "ms after the third duplicate ACK")
a6 = P.analyze(P.read_capture(cap("06_trunk_ospf_nd.pcap")))
print("C6 VLANs on the trunk:", a6["vlans"]); print("C6 OSPF parameters by router:", a6["ospf"]["params"]); print("C6 mismatch:", a6["ospf"]["mismatch"], "| ND:", a6["nd"])
odd = [r for r, p in a6["ospf"]["params"].items() if (p["hello"], p["dead"]) != (10, 40)]
print("router that cannot form an adjacency:", odd); assert odd == ["3.3.3.3"] and a6["vlans"] == [10, 20]
for cid in ("C5", "C6"):
    print(cid, "expert findings:")
    for e in P.analyze(P.read_capture(cap(next(c["file"] for c in C.CASES if c["id"] == cid))))["expert"]: print("  -", e)

```
**Reference solution**
```python
import os, pcap_tools as P, pcap_cases as C
cap = lambda name: os.path.join(RT, "captures", name)
c5 = P.read_capture(cap("05_tcp_loss_recovery.pcap"))
def retransmissions(packets):
    """frame numbers of data segments whose bytes were already sent in the same direction"""
    maxend, out = {}, []
    for p in packets:
        d = P.dissect(p)
        if "tcp" not in d or not d["tcp"]["payload"]: continue
        key = (d["ip"]["src"], d["tcp"]["sport"], d["ip"]["dst"], d["tcp"]["dport"])
        end = d["tcp"]["seq"] + len(d["tcp"]["payload"])
        if end <= maxend.get(key, 0): out.append(p.number)
        maxend[key] = max(maxend.get(key, 0), end)
    return out
mine = retransmissions(c5); a5 = P.analyze(c5)["tcp"][0]
print("retransmitted frames:", mine, "| analyzer:", a5["retransmissions"], "(fast", a5["fast_retransmissions"], "timeout", a5["timeout_retransmissions"], ") duplicate ACKs:", a5["dup_acks"])
assert len(mine) == a5["retransmissions"] == 2 and a5["dup_acks"] == 3 and a5["fast_retransmissions"] == 1
D = {p.number: P.dissect(p) for p in c5}
orig10 = next(p for p in c5 if P.dissect(p)["tcp"]["payload"] and P.dissect(p)["tcp"]["seq"] == D[mine[1]]["tcp"]["seq"])
gap = round((c5[mine[1] - 1].ts - orig10.ts) * 1000, 1); print("timeout retransmission gap:", gap, "ms (retransmission timer)"); assert gap == 250.0
fast_gap = round((c5[mine[0] - 1].ts - c5[mine[0] - 2].ts) * 1000, 2); print("fast retransmit left", fast_gap, "ms after the third duplicate ACK")
a6 = P.analyze(P.read_capture(cap("06_trunk_ospf_nd.pcap")))
print("C6 VLANs on the trunk:", a6["vlans"]); print("C6 OSPF parameters by router:", a6["ospf"]["params"]); print("C6 mismatch:", a6["ospf"]["mismatch"], "| ND:", a6["nd"])
odd = [r for r, p in a6["ospf"]["params"].items() if (p["hello"], p["dead"]) != (10, 40)]
print("router that cannot form an adjacency:", odd); assert odd == ["3.3.3.3"] and a6["vlans"] == [10, 20]
for cid in ("C5", "C6"):
    print(cid, "expert findings:")
    for e in P.analyze(P.read_capture(cap(next(c["file"] for c in C.CASES if c["id"] == cid))))["expert"]: print("  -", e)

```
**Verified output**
```
retransmitted frames: [16, 22] | analyzer: 2 (fast 1 timeout 1 ) duplicate ACKs: 3
timeout retransmission gap: 250.0 ms (retransmission timer)
fast retransmit left 0.05 ms after the third duplicate ACK
C6 VLANs on the trunk: [10, 20]
C6 OSPF parameters by router: {'1.1.1.1': {'hello': 10, 'dead': 40, 'area': '0.0.0.0', 'mask': '255.255.255.248'}, '2.2.2.2': {'hello': 10, 'dead': 40, 'area': '0.0.0.0', 'mask': '255.255.255.248'}, '3.3.3.3': {'hello': 5, 'dead': 20, 'area': '0.0.0.0', 'mask': '255.255.255.248'}}
C6 mismatch: True | ND: {'solicitations': 1, 'advertisements': 1}
router that cannot form an adjacency: ['3.3.3.3']
C5 expert findings:
  - #16: TCP fast retransmission seq=13381
  - #22: TCP retransmission seq=22141
  - TCP 3 duplicate ACK(s) on 192.168.10.10:52000 <-> 203.0.113.80:80
C6 expert findings:
  - OSPF hello/dead/area parameters differ between routers: no adjacency can form with the odd one out
```
**Exercises and solutions**
- *Why must the capture point be the sender for `tcp.analysis.retransmission` to fire?*
```python
print("Wireshark flags a retransmission when it has already seen the bytes; at the receiver the lost original never appears, so the retransmission looks like out-of-order data.")
```
```
Wireshark flags a retransmission when it has already seen the bytes; at the receiver the lost original never appears, so the retransmission looks like out-of-order data.
```
- *What would a Hello interval of 10 s but a Dead interval of 20 s on one router do?*
```python
print("The dead timers must match as well: the adjacency would not form (or flap), just as with the 5 s / 20 s router in C6.")
```
```
The dead timers must match as well: the adjacency would not form (or flap), just as with the 5 s / 20 s router in C6.
```
**Device track (template)**
```
## Wireshark casebook (labs L41 and L42)

**Files:** `realtools/captures/*.pcap` (and `04_http_session.pcapng`). They are **synthetic, byte-accurate captures** built for teaching - not recordings of a live network - so addresses are documentation/private ranges and timings are exact round numbers.

### Workflow for every case
1. File > Open the capture. Note packet count and duration (Statistics > Capture File Properties).
2. Statistics > **Protocol Hierarchy** and **Conversations** (IPv4 / TCP / UDP tabs). Record the top talkers.
3. Apply the display filters listed for the case. Colour rules and the *Info* column tell the story; add a column for `frame.time_delta_displayed` (View > Time Display Format > *Seconds Since Previous Displayed Packet*).
4. **Analyze > Expert Information** - list every warning and note.
5. Answer the case questions, **then** run `python -c "import pcap_tools as P; import json; print(json.dumps(P.analyze(P.read_capture('realtools/captures/FILE')), indent=1))"` (or the platform page) and compare with what you found. A difference is a finding: investigate it.
6. To see the checksums verified: Edit > Preferences > Protocols > TCP / UDP / IPv4 > tick *Validate the checksum if possible*; correct frames show `[correct]`.

### Cases
| Case | File | Skills | Useful filters |
|---|---|---|---|
| C1 ARP, ping, unreachable | `01_arp_icmp_unreachable.pcap` | ARP resolution, ICMP echo RTT, ICMP type 3 | `arp`, `icmp.type == 8`, `icmp.type == 3` |
| C2 DNS failures | `02_dns_failures.pcap` | transaction IDs, NXDOMAIN, retransmitted queries, second resolver | `dns`, `dns.flags.rcode == 3`, `dns.flags.response == 0` |
| C3 DHCP and a rogue server | `03_dhcp_rogue_server.pcap` | DORA, option 53/54/51/3/6, two offers | `dhcp` (older builds: `bootp`), `dhcp.option.dhcp == 2` |
| C4 One web page | `04_http_session.pcap(ng)` | handshake RTT, Follow TCP Stream, segmentation, FIN vs RST | `tcp.stream eq 0`, `http`, `tcp.flags.reset == 1` |
| C5 TCP loss recovery | `05_tcp_loss_recovery.pcap` | duplicate ACKs, fast retransmit, RTO, sequence graph | `tcp.analysis.retransmission`, `tcp.analysis.duplicate_ack`, `tcp.analysis.fast_retransmission` |
| C6 Trunk, OSPF, IPv6 ND | `06_trunk_ospf_nd.pcap` | 802.1Q tags, OSPF Hello timers, ICMPv6 NS/NA | `vlan.id == 10`, `ospf.msg.hello`, `icmpv6.type == 135 \|\| icmpv6.type == 136` |

### Extra tools to practise (all in Wireshark)
* **Statistics > I/O Graphs** (C5: spot the 250 ms stall), **TCP Stream Graphs > Time Sequence (tcptrace)** (C5), **Statistics > Flow Graph** (C2, C4), **Analyze > Follow > TCP Stream** (C4), **File > Export Objects > HTTP** (C4).
* **Capture filters (BPF)** are typed *before* capturing and use a different syntax from display filters: `host 192.168.10.10`, `port 53`, `tcp port 80`, `icmp`, `vlan 10`. Display filters use field names: `ip.addr == 192.168.10.10`.
* **Export:** File > Save As to pcapng (default) or pcap; both open in `pcap_tools.read_capture`.

### Capture your own (real) traffic
Start a capture on your Wi-Fi/Ethernet interface with the capture filter `port 53 or icmp`, run `ping 8.8.8.8` and `nslookup example.org`, stop, save, then run the platform analyzer on **your** file. Do this only on networks you are allowed to monitor.
```
**Rubric**
- Python task passes its checks on this platform: 3
- Native tool evidence recorded in the capture table (screenshots / pasted output from the REAL tool): 4
- Analysis: faults or findings explained from evidence: 2
- Report clarity and an honest scope statement: 1

## L43: Packet Tracer: faculty branch office - VLANs, DHCP, student ACL and NAT (real tool + grader)
*Chapter 9 - IPv4, IPv6 and Subnet Design | Cisco Packet Tracer + Python grader | UG core | 10 marks*

**Objectives**
- Build a router-on-a-stick branch network in Packet Tracer with DHCP, an ACL and NAT overload
- Prove each requirement with command output
- Diagnose four injected faults from their symptoms

**Background**

A realistic small-office design: the rendered configurations come from one model (netmodel.py). The platform grader checks the pasted `show running-config` and command output against that model; it cannot prove you used Packet Tracer. Configurations were not executed in Packet Tracer by the authoring tool: the first real run is the real test.

**Procedure**
1. Read the guide below, build and configure the topology in Packet Tracer 8.2.x/9.0.x.
2. Collect V1-V8 evidence and the three running-configs.
3. Paste them into the Real Tools Grader page (or run this lab) and fix failures.
4. Inject faults F1-F4 one at a time and explain each symptom.

**Starter code**
```python
import config_lint as cl, netmodel as N, labgrade as G
ref = {d: N.render_branch(d) for d in N.BRANCH_DEVICES}
def grade_nat(cfg_text):
    """True when BR-R1 has inside/outside NAT, an overload rule and an ACL covering all three VLANs."""
    c = cl.parse(cfg_text)
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
assert grade_nat(ref["BR-R1"])
checks = G.grade_branch(ref); s = G.score(checks)
print(f"reference configuration: {s['passed']}/{s['total']} checks pass ({s['percent']} %)"); assert s["percent"] == 100.0
faults = {
    "F1 VLAN 20 missing from trunk": ("BR-SW1", lambda t: t.replace("allowed vlan 10,20,30", "allowed vlan 10,30"), {"sw-trunk"}),
    "F2 ACL applied out instead of in": ("BR-R1", lambda t: t.replace("ip access-group STUDENT-IN in", "ip access-group STUDENT-IN out"), {"r1-acl-attached"}),
    "F3 ip nat inside missing on G0/0.20": ("BR-R1", lambda t: t.replace(" description STAFF\n encapsulation dot1Q 20\n ip address 192.168.20.1 255.255.255.0\n ip nat inside\n", " description STAFF\n encapsulation dot1Q 20\n ip address 192.168.20.1 255.255.255.0\n"), {"r1-nat-inside"}),
    "F4 default route missing": ("BR-R1", lambda t: t.replace("ip route 0.0.0.0 0.0.0.0 203.0.113.1\n", ""), {"r1-default-route"}),
}
for name, (dev, mut, expect) in faults.items():
    cfg = dict(ref); cfg[dev] = mut(ref[dev]); failed = {c["id"] for c in G.grade_branch(cfg) if not c["ok"]}
    print(f"{name:40s} -> failing checks: {sorted(failed)}"); assert failed == expect, (name, failed)
assert not grade_nat(faults["F3 ip nat inside missing on G0/0.20"][1](ref["BR-R1"]))
sample = {
 "ping": "Type escape sequence to abort.\nSending 5, 100-byte ICMP Echos to 198.51.100.10, timeout is 2 seconds:\n!!!!!\nSuccess rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms\n",
 "vlan": "VLAN Name                             Status    Ports\n---- -------------------------------- --------- -------------------------------\n1    default                          active    Fa0/1\n10   STUDENTS                         active    Fa0/2\n20   STAFF                            active    Fa0/3\n30   MGMT                             active    Fa0/4\n",
 "route": "Gateway of last resort is 203.0.113.1 to network 0.0.0.0\nS*    0.0.0.0/0 [1/0] via 203.0.113.1\n",
 "nat": "Pro Inside global      Inside local       Outside local      Outside global\nicmp 203.0.113.2:1     192.168.20.10:1    198.51.100.10:1    198.51.100.10:1\n",
 "acl": "Extended IP access list STUDENT-IN\n    10 deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255 (4 match(es))\n    20 permit ip any any\n"}
res = [G.check_ping_ios(sample["ping"]), G.check_vlan_brief(sample["vlan"]), G.check_ip_route(sample["route"]), G.check_nat_translations(sample["nat"]), G.check_acl_hits(sample["acl"])]
for r in res: print(("PASS " if r["ok"] else "FAIL "), r["desc"])
assert all(r["ok"] for r in res) and not G.check_ping_ios(sample["ping"].replace("100 percent (5/5)", "0 percent (0/5)"))["ok"]
print("SCOPE: textual checks of pasted evidence from your Packet Tracer build; sample outputs above are typical IOS layouts.")

```
**Reference solution**
```python
import config_lint as cl, netmodel as N, labgrade as G
ref = {d: N.render_branch(d) for d in N.BRANCH_DEVICES}
def grade_nat(cfg_text):
    """True when BR-R1 has inside/outside NAT, an overload rule and an ACL covering all three VLANs."""
    c = cl.parse(cfg_text)
    inside = all(c["interfaces"].get(f"GigabitEthernet0/0.{v}", {}).get("nat") == "inside" for v in (10, 20, 30))
    outside = c["interfaces"].get("GigabitEthernet0/1", {}).get("nat") == "outside"
    rule = any(n["acl"] == "1" and n["overload"] for n in c["nat_rules"])
    covered = all(any(G._wild_covers(x, f"192.168.{v}.0/24") for x in c["acls_num"].get("1", [])) for v in (10, 20, 30))
    return inside and outside and rule and covered
assert grade_nat(ref["BR-R1"])
checks = G.grade_branch(ref); s = G.score(checks)
print(f"reference configuration: {s['passed']}/{s['total']} checks pass ({s['percent']} %)"); assert s["percent"] == 100.0
faults = {
    "F1 VLAN 20 missing from trunk": ("BR-SW1", lambda t: t.replace("allowed vlan 10,20,30", "allowed vlan 10,30"), {"sw-trunk"}),
    "F2 ACL applied out instead of in": ("BR-R1", lambda t: t.replace("ip access-group STUDENT-IN in", "ip access-group STUDENT-IN out"), {"r1-acl-attached"}),
    "F3 ip nat inside missing on G0/0.20": ("BR-R1", lambda t: t.replace(" description STAFF\n encapsulation dot1Q 20\n ip address 192.168.20.1 255.255.255.0\n ip nat inside\n", " description STAFF\n encapsulation dot1Q 20\n ip address 192.168.20.1 255.255.255.0\n"), {"r1-nat-inside"}),
    "F4 default route missing": ("BR-R1", lambda t: t.replace("ip route 0.0.0.0 0.0.0.0 203.0.113.1\n", ""), {"r1-default-route"}),
}
for name, (dev, mut, expect) in faults.items():
    cfg = dict(ref); cfg[dev] = mut(ref[dev]); failed = {c["id"] for c in G.grade_branch(cfg) if not c["ok"]}
    print(f"{name:40s} -> failing checks: {sorted(failed)}"); assert failed == expect, (name, failed)
assert not grade_nat(faults["F3 ip nat inside missing on G0/0.20"][1](ref["BR-R1"]))
sample = {
 "ping": "Type escape sequence to abort.\nSending 5, 100-byte ICMP Echos to 198.51.100.10, timeout is 2 seconds:\n!!!!!\nSuccess rate is 100 percent (5/5), round-trip min/avg/max = 1/2/4 ms\n",
 "vlan": "VLAN Name                             Status    Ports\n---- -------------------------------- --------- -------------------------------\n1    default                          active    Fa0/1\n10   STUDENTS                         active    Fa0/2\n20   STAFF                            active    Fa0/3\n30   MGMT                             active    Fa0/4\n",
 "route": "Gateway of last resort is 203.0.113.1 to network 0.0.0.0\nS*    0.0.0.0/0 [1/0] via 203.0.113.1\n",
 "nat": "Pro Inside global      Inside local       Outside local      Outside global\nicmp 203.0.113.2:1     192.168.20.10:1    198.51.100.10:1    198.51.100.10:1\n",
 "acl": "Extended IP access list STUDENT-IN\n    10 deny ip 192.168.10.0 0.0.0.255 192.168.30.0 0.0.0.255 (4 match(es))\n    20 permit ip any any\n"}
res = [G.check_ping_ios(sample["ping"]), G.check_vlan_brief(sample["vlan"]), G.check_ip_route(sample["route"]), G.check_nat_translations(sample["nat"]), G.check_acl_hits(sample["acl"])]
for r in res: print(("PASS " if r["ok"] else "FAIL "), r["desc"])
assert all(r["ok"] for r in res) and not G.check_ping_ios(sample["ping"].replace("100 percent (5/5)", "0 percent (0/5)"))["ok"]
print("SCOPE: textual checks of pasted evidence from your Packet Tracer build; sample outputs above are typical IOS layouts.")

```
**Verified output**
```
reference configuration: 26/26 checks pass (100.0 %)
F1 VLAN 20 missing from trunk            -> failing checks: ['sw-trunk']
F2 ACL applied out instead of in         -> failing checks: ['r1-acl-attached']
F3 ip nat inside missing on G0/0.20      -> failing checks: ['r1-nat-inside']
F4 default route missing                 -> failing checks: ['r1-default-route']
PASS  ping success >= 100 % (got 100 %, 5/5)
PASS  show vlan brief lists VLANs 10 STUDENTS, 20 STAFF, 30 MGMT active
PASS  static default route via 203.0.113.1 (S*) is in the routing table
PASS  show ip nat translations has entries with inside global 203.0.113.2
PASS  the student->management deny line shows a non-zero match count
SCOPE: textual checks of pasted evidence from your Packet Tracer build; sample outputs above are typical IOS layouts.
```
**Exercises and solutions**
- *Which single check fails if you forget `no shutdown` on ISP-R G0/0?*
```python
bad = dict(ref); bad["ISP-R"] = ref["ISP-R"].replace(" ip address 203.0.113.1 255.255.255.252\n no shutdown", " ip address 203.0.113.1 255.255.255.252\n shutdown"); print([c["id"] for c in G.grade_branch(bad) if not c["ok"]])
```
```
['isp-wan']
```
**Device track (template)**
```
## Packet Tracer lab (L43): Faculty branch office with VLANs, DHCP, ACL and NAT

**Scenario.** The faculty's branch office has students (VLAN 10), staff (VLAN 20) and management (VLAN 30) on one switch and one router (router-on-a-stick). Students must not reach management. All three VLANs use DHCP (management host is static), and everyone reaches a web/DNS server on the "Internet" side through NAT. Tool: **Cisco Packet Tracer 8.2.x or 9.0.x**. Config files: `realtools/configs/packet_tracer/branch/*.cfg` (rendered from `netmodel.py`).

### Devices and cabling (use *Automatically Choose Connection Type*)
| Device (PT model) | Port | Connects to |
|---|---|---|
| BR-R1 (2911) | G0/0 | BR-SW1 G0/1 (trunk) |
| BR-R1 (2911) | G0/1 | ISP-R G0/0 |
| ISP-R (2911) | G0/1 | Server-PT FastEthernet0 |
| BR-SW1 (2960-24TT) | Fa0/2 / Fa0/3 / Fa0/4 | PC-S1 (VLAN 10) / PC-T1 (VLAN 20) / PC-M1 (VLAN 30) |

Name the devices exactly as in the table - the grader checks hostnames. Router port names differ on other PT models; stay with the 2911 and 2960.

### Addressing
| Network | Address plan |
|---|---|
| VLAN 10 STUDENTS | 192.168.10.0/24, gateway .1, DHCP (.1-.20 excluded) |
| VLAN 20 STAFF | 192.168.20.0/24, gateway .1, DHCP (.1-.10 excluded) |
| VLAN 30 MGMT | 192.168.30.0/24, gateway .1, switch SVI .2, PC-M1 static .10 |
| BR-R1 - ISP-R | 203.0.113.0/30 (BR-R1 .2, ISP-R .1) - documentation range, standing in for a public link |
| ISP LAN | 198.51.100.0/24, ISP-R .1, **Server-PT 198.51.100.10** (HTTP + DNS) |

### Build procedure
1. Place and cable the devices; open each device's **CLI** tab.
2. Paste the matching file: `enable`, `configure terminal`, paste the whole `.cfg`, `end`, then `write memory`. Do ISP-R and BR-SW1 first, then BR-R1.
3. **Server-PT:** Desktop > IP Configuration: 198.51.100.10 / 255.255.255.0 / gateway 198.51.100.1. Services > **HTTP** On; Services > **DNS** On, add record `www.example.test` type A -> 198.51.100.10.
4. **PC-M1:** static 192.168.30.10 / 255.255.255.0 / gateway 192.168.30.1. **PC-S1, PC-T1:** Desktop > IP Configuration > **DHCP**.
5. Wait for link lights to turn green (Realtime/Simulation toggle at bottom right can fast-forward).

### Verification (record the output as evidence)
| Test | Command / action | Expected |
|---|---|---|
| V1 VLANs | BR-SW1: `show vlan brief` | 10 STUDENTS, 20 STAFF, 30 MGMT active with Fa0/2-4 in the right VLAN |
| V2 trunk | BR-SW1: `show interfaces trunk` | G0/1 trunking, allowed 10,20,30 |
| V3 DHCP | PC-S1 `ipconfig` | 192.168.10.2x address, gateway .1, DNS 198.51.100.10 |
| V4 inter-VLAN | PC-T1 `ping 192.168.30.10` | succeeds (staff may reach management) |
| V5 ACL | PC-S1 `ping 192.168.30.10` | **fails** (administratively prohibited); BR-R1 `show access-lists` shows a non-zero match count on the deny line |
| V6 routing | BR-R1 `show ip route` | `S*  0.0.0.0/0 [1/0] via 203.0.113.1` plus connected networks |
| V7 NAT | PC-T1 `ping 198.51.100.10`; BR-R1 `show ip nat translations` | translations with inside global **203.0.113.2** |
| V8 name + web | PC-T1 Desktop > Web Browser `http://www.example.test` | the server page loads |

The first ping of a series often loses one packet while ARP completes; judge by the success rate of a second run.

### Simulation mode (what the packets do)
Switch to **Simulation**, add a simple PDU PC-T1 -> Server, and step with *Capture / Forward*. Click a PDU in the event list to see the layered details: 802.1Q tag on the trunk, the source address rewritten at BR-R1 (NAT), TTL decreasing. Packet Tracer shows PDU layers, not raw bytes; for byte-accurate analysis use Wireshark (L41/L42) or GNS3 (L44).

### Fault exercises (one at a time, on a saved copy)
| # | Fault | Expected symptom | Evidence to explain it |
|---|---|---|---|
| F1 | remove VLAN 20 from the trunk: `switchport trunk allowed vlan 10,30` on BR-SW1 | staff PCs lose DHCP and their gateway | `show interfaces trunk`, PC `ipconfig` |
| F2 | apply STUDENT-IN with `out` instead of `in` | students can reach management; ACL counters stay at zero | `show ip interface g0/0.10`, `show access-lists` |
| F3 | delete `ip nat inside` on `g0/0.20` | staff cannot reach the server; students can | `show ip nat translations`, `show running-config` |
| F4 | delete the default route | nobody reaches 198.51.100.10; local VLAN tests still pass | `show ip route` |

### Grade your build on the platform
Paste `show running-config` from BR-R1, BR-SW1 and ISP-R, and the outputs of V1, V5-V7, on the **Real Tools Grader** page. It reports each requirement as pass/fail with a hint. It checks pasted text only and cannot prove you ran the tool. (A 2960 does not list VLAN names in its running-config, which is why V1 uses `show vlan brief`.)

### Evidence table (template)
`Capture | Tool+version | Device | Command/test | Expected | Actual | Image file` for topology, V1-V8 and each fault.
```
**Rubric**
- Python task passes its checks on this platform: 3
- Native tool evidence recorded in the capture table (screenshots / pasted output from the REAL tool): 4
- Analysis: faults or findings explained from evidence: 2
- Report clarity and an honest scope statement: 1

## L44: GNS3 + Wireshark: three-site WAN with OSPF failover (FRR containers, VPCS, live capture)
*Chapter 10 - Routing, Name Services and Automatic Configuration | GNS3 + FRR + VPCS + Wireshark + Python | PG extension | 10 marks*

**Objectives**
- Build an OSPF triangle in GNS3 with free FRR/VPCS nodes
- Predict paths, TTLs and trace hops before and after a link failure
- Capture OSPF Hello/LSU on a GNS3 link in Wireshark and measure the outage

**Background**

One model renders the FRR routers, VPCS PCs and an IOS alternative. The Python task rebuilds each router's OSPF view from its parsed configuration and predicts the evidence you should see. The GNS3 REST script was tested only against a mock server, and the configurations were not executed on FRR or GNS3 in the authoring environment.

**Procedure**
1. Build the topology (script or by hand), paste configurations, verify neighbours and pings.
2. Predict (task) and then observe path/TTL/trace before and after suspending the R1-R2 link.
3. Capture the R1-R2 link in Wireshark; identify Hello and LSU; time the outage.
4. Write the evidence table with real tool output.

**Starter code**
```python
import json, heapq, netmodel as N, labgrade as G, gns3_build as B
frr = {r: N.parse_frr(N.render_wan_frr(r)) for r in N.WAN["routers"]}
def path_from_configs(configs, src, dst, down=None):
    """Least-cost router path using ONLY interface addresses and ospf costs found in the parsed FRR configs."""
    addr = {r: {i: v for i, v in c["interfaces"].items() if i != "eth0" and v["ip"]} for r, c in configs.items()}
    import ipaddress
    graph = {r: {} for r in configs}
    for r1, m1 in addr.items():
        for r2, m2 in addr.items():
            if r1 == r2 or (down and {r1, r2} == set(down)): continue
            for a in m1.values():
                for b in m2.values():
                    if ipaddress.ip_interface(a["ip"]).network == ipaddress.ip_interface(b["ip"]).network: graph[r1][r2] = a["cost"] or 1
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
for down in (None, ("R1", "R2")):
    for a, b in (("PC1", "PC2"), ("PC1", "PC3"), ("PC2", "PC3")):
        ra, rb = N.WAN["pcs"][a][0], N.WAN["pcs"][b][0]
        cost, path = path_from_configs(frr, ra, rb, down)
        assert (cost, path) == N.shortest(ra, rb, down)                       # parsed-config view == model view
        print(f"{'down ' + '-'.join(down) if down else 'baseline':11s} {a}->{b}: {' > '.join(path):12s} cost {cost:2d}  reply TTL {G.expected_ttl(a, b, down)}  trace {G.expected_trace(a, b, down)}")
assert N.shortest("R1", "R3")[1] == ["R1", "R2", "R3"] and N.shortest("R1", "R3", ("R1", "R2"))[1] == ["R1", "R3"]
assert G.expected_ttl("PC1", "PC3") == 61 and G.expected_ttl("PC1", "PC3", ("R1", "R2")) == 62
sample_neighbors = "Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL\n2.2.2.2           1 Full/DR         2m10s             37.5s 10.0.12.2       eth1:10.0.12.1                       0     0     0\n3.3.3.3           1 Full/DR         2m05s             33.1s 10.0.13.2       eth2:10.0.13.1                       0     0     0\n"
print(G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["desc"], "->", G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["ok"])
assert G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["ok"] and not G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "9.9.9.9"])["ok"]
vp = "84 bytes from 192.168.30.10 icmp_seq=1 ttl=61 time=5.1 ms\n84 bytes from 192.168.30.10 icmp_seq=2 ttl=61 time=3.9 ms\n84 bytes from 192.168.30.10 icmp_seq=3 ttl=61 time=4.2 ms\n"
assert G.check_vpcs_ping(vp, 61)["ok"] and not G.check_vpcs_ping(vp, 62)["ok"]
tr = "trace to 192.168.30.10, 8 hops max, press Ctrl+C to stop\n 1   192.168.10.1   0.4 ms  0.3 ms  0.3 ms\n 2   10.0.12.2   1.0 ms  0.9 ms  0.8 ms\n 3   10.0.23.2   1.5 ms  1.2 ms  1.1 ms\n 4   *192.168.30.10   2.0 ms (ICMP type:3, code:3, Destination port unreachable)\n"
assert G.parse_vpcs_trace(tr) == G.expected_trace("PC1", "PC3")
c = B.Gns3Client(dry_run=True); res = B.build_wan(c)
print("GNS3 dry run:", sum(1 for x in c.calls if x["method"] == "POST" and x["path"] == "/projects"), "project,", len(res["nodes"]), "nodes,", len(res["wires"]), "links;", len(c.calls), "API calls")
assert len(res["nodes"]) == 6 and len(res["wires"]) == 6
print("SCOPE: model + parsed-configuration predictions; the live GNS3/FRR behaviour is what your capture table must show.")

```
**Reference solution**
```python
import json, heapq, netmodel as N, labgrade as G, gns3_build as B
frr = {r: N.parse_frr(N.render_wan_frr(r)) for r in N.WAN["routers"]}
def path_from_configs(configs, src, dst, down=None):
    """Least-cost router path using ONLY interface addresses and ospf costs found in the parsed FRR configs."""
    addr = {r: {i: v for i, v in c["interfaces"].items() if i != "eth0" and v["ip"]} for r, c in configs.items()}
    import ipaddress
    graph = {r: {} for r in configs}
    for r1, m1 in addr.items():
        for r2, m2 in addr.items():
            if r1 == r2 or (down and {r1, r2} == set(down)): continue
            for a in m1.values():
                for b in m2.values():
                    if ipaddress.ip_interface(a["ip"]).network == ipaddress.ip_interface(b["ip"]).network: graph[r1][r2] = a["cost"] or 1
    dist, prev, pq = {src: 0}, {}, [(0, src)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist.get(u, 1e9): continue
        for v, c in graph[u].items():
            if d + c < dist.get(v, 1e9): dist[v], prev[v] = d + c, u; heapq.heappush(pq, (d + c, v))
    path, n = [dst], dst
    while n != src: n = prev[n]; path.append(n)
    return dist[dst], path[::-1]
for down in (None, ("R1", "R2")):
    for a, b in (("PC1", "PC2"), ("PC1", "PC3"), ("PC2", "PC3")):
        ra, rb = N.WAN["pcs"][a][0], N.WAN["pcs"][b][0]
        cost, path = path_from_configs(frr, ra, rb, down)
        assert (cost, path) == N.shortest(ra, rb, down)                       # parsed-config view == model view
        print(f"{'down ' + '-'.join(down) if down else 'baseline':11s} {a}->{b}: {' > '.join(path):12s} cost {cost:2d}  reply TTL {G.expected_ttl(a, b, down)}  trace {G.expected_trace(a, b, down)}")
assert N.shortest("R1", "R3")[1] == ["R1", "R2", "R3"] and N.shortest("R1", "R3", ("R1", "R2"))[1] == ["R1", "R3"]
assert G.expected_ttl("PC1", "PC3") == 61 and G.expected_ttl("PC1", "PC3", ("R1", "R2")) == 62
sample_neighbors = "Neighbor ID     Pri State           Up Time         Dead Time Address         Interface                        RXmtL RqstL DBsmL\n2.2.2.2           1 Full/DR         2m10s             37.5s 10.0.12.2       eth1:10.0.12.1                       0     0     0\n3.3.3.3           1 Full/DR         2m05s             33.1s 10.0.13.2       eth2:10.0.13.1                       0     0     0\n"
print(G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["desc"], "->", G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["ok"])
assert G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "3.3.3.3"])["ok"] and not G.check_frr_ospf_neighbors(sample_neighbors, ["2.2.2.2", "9.9.9.9"])["ok"]
vp = "84 bytes from 192.168.30.10 icmp_seq=1 ttl=61 time=5.1 ms\n84 bytes from 192.168.30.10 icmp_seq=2 ttl=61 time=3.9 ms\n84 bytes from 192.168.30.10 icmp_seq=3 ttl=61 time=4.2 ms\n"
assert G.check_vpcs_ping(vp, 61)["ok"] and not G.check_vpcs_ping(vp, 62)["ok"]
tr = "trace to 192.168.30.10, 8 hops max, press Ctrl+C to stop\n 1   192.168.10.1   0.4 ms  0.3 ms  0.3 ms\n 2   10.0.12.2   1.0 ms  0.9 ms  0.8 ms\n 3   10.0.23.2   1.5 ms  1.2 ms  1.1 ms\n 4   *192.168.30.10   2.0 ms (ICMP type:3, code:3, Destination port unreachable)\n"
assert G.parse_vpcs_trace(tr) == G.expected_trace("PC1", "PC3")
c = B.Gns3Client(dry_run=True); res = B.build_wan(c)
print("GNS3 dry run:", sum(1 for x in c.calls if x["method"] == "POST" and x["path"] == "/projects"), "project,", len(res["nodes"]), "nodes,", len(res["wires"]), "links;", len(c.calls), "API calls")
assert len(res["nodes"]) == 6 and len(res["wires"]) == 6
print("SCOPE: model + parsed-configuration predictions; the live GNS3/FRR behaviour is what your capture table must show.")

```
**Verified output**
```
baseline    PC1->PC2: R1 > R2      cost 10  reply TTL 62  trace ['192.168.10.1', '10.0.12.2', '192.168.20.10']
baseline    PC1->PC3: R1 > R2 > R3 cost 20  reply TTL 61  trace ['192.168.10.1', '10.0.12.2', '10.0.23.2', '192.168.30.10']
baseline    PC2->PC3: R2 > R3      cost 10  reply TTL 62  trace ['192.168.20.1', '10.0.23.2', '192.168.30.10']
down R1-R2  PC1->PC2: R1 > R3 > R2 cost 40  reply TTL 61  trace ['192.168.10.1', '10.0.13.2', '10.0.23.1', '192.168.20.10']
down R1-R2  PC1->PC3: R1 > R3      cost 30  reply TTL 62  trace ['192.168.10.1', '10.0.13.2', '192.168.30.10']
down R1-R2  PC2->PC3: R2 > R3      cost 10  reply TTL 62  trace ['192.168.20.1', '10.0.23.2', '192.168.30.10']
Full adjacency with 2.2.2.2, 3.3.3.3 -> True
GNS3 dry run: 1 project, 6 nodes, 6 links; 20 API calls
SCOPE: model + parsed-configuration predictions; the live GNS3/FRR behaviour is what your capture table must show.
```
**Exercises and solutions**
- *Raise the R1-R3 cost to 5 (both ends). Which path does PC1->PC3 take at baseline?*
```python
import copy; f2 = copy.deepcopy(frr); f2["R1"]["interfaces"]["eth2"]["cost"] = 5; f2["R3"]["interfaces"]["eth2"]["cost"] = 5; print(path_from_configs(f2, "R1", "R3"))
```
```
(5, ['R1', 'R3'])
```
**Device track (template)**
```
## GNS3 + Wireshark lab (L44): Three-site WAN with OSPF failover

**Scenario.** HQ (R1), Branch 1 (R2) and Branch 2 (R3) are joined in a triangle. OSPF should send traffic along the cheapest path; when the R1-R2 link fails, traffic must reroute through R3 without anyone touching a router. You will build it, prove it with ping/trace, and watch OSPF on the wire with Wireshark. Tool: **GNS3 (2.2.x or 3.0.x) with Docker FRR routers and VPCS PCs** - all free, no Cisco images needed. The same model also renders as Cisco IOS (`realtools/configs/packet_tracer/wan_ios/`) if you prefer Packet Tracer or hold IOSv images.

### Topology and addressing
| Link | A side | B side | OSPF cost |
|---|---|---|---|
| R1-R2 | R1 eth1 10.0.12.1/30 | R2 eth1 10.0.12.2/30 | 10 |
| R2-R3 | R2 eth2 10.0.23.1/30 | R3 eth1 10.0.23.2/30 | 10 |
| R1-R3 | R1 eth2 10.0.13.1/30 | R3 eth2 10.0.13.2/30 | 30 |
| LAN1 | R1 eth0 192.168.10.1/24 | PC1 e0 192.168.10.10 | - |
| LAN2 | R2 eth0 192.168.20.1/24 | PC2 e0 192.168.20.10 | - |
| LAN3 | R3 eth0 192.168.30.1/24 | PC3 e0 192.168.30.10 | - |

Router IDs 1.1.1.1 / 2.2.2.2 / 3.3.3.3, single area 0, LAN interfaces passive.

### Build (choose one)
* **Script:** `python gns3_build.py --dry-run` shows the API calls; then `python gns3_build.py --server http://127.0.0.1:3080 --frr-template "FRR"` (GNS3 3.0: add `--api v3 --user ... --password ...`). It creates the 6 nodes, sets 3 adapters on each router and wires the 6 links. *The script was tested only against a mock server; if your GNS3 rejects a call it prints the server's message - then build by hand.*
* **By hand:** new project; drag 3 **FRR** and 3 **VPCS** nodes; give each FRR node 3 adapters (Configure > Network); wire per the table above (PCx e0 to Rx eth0; the router-router links on eth1/eth2 as listed).

### Configure
1. Start all nodes. FRR routers: open the console (double-click), type `vtysh`, then `configure terminal` and paste the router's file from `realtools/configs/gns3/frr/Rn.conf` (skip the first line `frr defaults traditional` if vtysh complains), `end`, `write memory`.
2. IP forwarding: in the container shell `sysctl net.ipv4.ip_forward` must be 1; if 0, `sysctl -w net.ipv4.ip_forward=1`. If OSPF commands are rejected, the `ospfd` daemon may be disabled in `/etc/frr/daemons`; set `ospfd=yes` and restart the node.
3. VPCS: paste `realtools/configs/gns3/vpcs/PCn.vpc` (`ip 192.168.10.10/24 192.168.10.1` then `save`).

### Verify (baseline)
* FRR: `show ip ospf neighbor` (two neighbours in **Full** after about 40 s), `show ip route ospf`, `show ip ospf interface brief`.
* VPCS: `ping 192.168.30.10`, `trace 192.168.30.10`.

### Expected evidence (generated from the model, not typed by hand)

| Test | Path (routers) | OSPF cost | Reply TTL seen by VPCS | `trace` hops |
|---|---|---|---|---|
| PC1->PC2 (baseline) | R1 > R2 | 10 | 62 | 192.168.10.1, 10.0.12.2, 192.168.20.10 |
| PC1->PC3 (baseline) | R1 > R2 > R3 | 20 | 61 | 192.168.10.1, 10.0.12.2, 10.0.23.2, 192.168.30.10 |
| PC2->PC3 (baseline) | R2 > R3 | 10 | 62 | 192.168.20.1, 10.0.23.2, 192.168.30.10 |
| PC1->PC2 (R1-R2 link down) | R1 > R3 > R2 | 40 | 61 | 192.168.10.1, 10.0.13.2, 10.0.23.1, 192.168.20.10 |
| PC1->PC3 (R1-R2 link down) | R1 > R3 | 30 | 62 | 192.168.10.1, 10.0.13.2, 192.168.30.10 |
| PC2->PC3 (R1-R2 link down) | R2 > R3 | 10 | 62 | 192.168.20.1, 10.0.23.2, 192.168.30.10 |

VPCS echo replies carry TTL 64 minus the routers crossed on the way back, so a path with *more* routers shows a *smaller* TTL. Note that after the failure PC1->PC3 has fewer router hops (TTL up) but a higher OSPF cost (30 vs 20).

### Capture OSPF with Wireshark inside GNS3
Right-click the **R1-R2 link > Start capture**; GNS3 opens Wireshark on that link. Filter `ospf`. Identify Hello (224.0.0.5, IP protocol 89, hello interval 10 s, dead 40 s), then Database Description, LS Request, LS Update and LS Ack as adjacency forms. Compare with `06_trunk_ospf_nd.pcap` (L42, case C6) where one router uses different timers.

### Failover experiment
1. Keep a ping running from PC1 (`ping 192.168.30.10 -t` repeats on VPCS) and the R1-R2 capture open.
2. Right-click the **R1-R2 link > Suspend** (or stop it). Note the time.
3. Watch: hellos stop; after the **dead interval (40 s)** R1 and R2 drop the adjacency; LSAs flood; ping resumes. Count lost replies (the outage ~ the dead interval).
4. `trace` and the reply **TTL** change (see the table above). `show ip route ospf` on R1 now shows the route via 10.0.13.2.
5. Resume the link; the original path returns after the adjacency re-forms.

### Extensions
* `ip ospf network point-to-point` on the /30 links (no DR election, faster adjacency); `ip ospf hello-interval 2` / `dead-interval 8` to shorten the outage - change both ends or the adjacency will not form (compare case C6).
* Raise the R1-R3 cost to 5 and predict the new paths before testing.

### Evidence table (template)
`Capture | Tool+version | Node | Command | Expected | Actual | Image file` for: topology screenshot, `show ip ospf neighbor`, ping/trace before, capture of Hello and LSU, outage time, ping/trace after, restored state.
```
**Rubric**
- Python task passes its checks on this platform: 3
- Native tool evidence recorded in the capture table (screenshots / pasted output from the REAL tool): 4
- Analysis: faults or findings explained from evidence: 2
- Report clarity and an honest scope statement: 1

## L31: VLANs and router-on-a-stick (device lab + static verification)
*Chapter 8 - Local Area Networks, Medium Access and Metropolitan Networks | Packet Tracer/GNS3 (device track) + Python | UG core | 10 marks*

**Objectives**
- Build VLAN access ports, a trunk and a router sub-interface per VLAN
- Verify the templates are internally consistent before applying them
- Isolate the 'VLAN missing from trunk' fault from link, VLAN and trunk evidence

**Background**

Router-on-a-stick uses one trunk from the switch to a router interface that carries one dot1Q sub-interface per VLAN. The templates give each VLAN the addresses 192.168.V.1/24 and 2001:db8:451:V::1/64. Static inspection of the templates only (config_lint.py). It does not execute IOS, Packet Tracer or GNS3; native evidence must be captured by the student as the guide requires.

**Procedure**
1. Read the package procedure (below) and record device models and interface names.
2. Run the static verification: the trunk must carry every access VLAN and every router dot1Q ID.
3. Apply the templates in your simulator and capture the evidence in the native capture table.
4. Repeat with the fault copy (VLAN 20 removed from the trunk) and explain the symptom from link, VLAN and trunk output.

**Starter code**
```python
import config_lint as cl
sw = cl.parse(cl.read_cfg("trunk_switch")); rt = cl.parse(cl.read_cfg("router_on_a_stick"))
def vlan_findings(sw, rt):
    f = []
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import config_lint as cl
sw = cl.parse(cl.read_cfg("trunk_switch")); rt = cl.parse(cl.read_cfg("router_on_a_stick"))
def vlan_findings(sw, rt):
    f = []
    trunk = next(i for i in sw["interfaces"].values() if i["mode"] == "trunk")
    allowed = set(trunk["trunk"])
    for n, i in sw["interfaces"].items():
        if i["mode"] == "access" and i["access"] not in allowed:
            f.append(f"{n}: VLAN {i['access']} missing from trunk allowed list {sorted(allowed)}")
    for n, i in rt["interfaces"].items():
        if i["dot1q"] is not None and i["dot1q"] not in allowed:
            f.append(f"router {n}: dot1Q {i['dot1q']} not carried by the trunk")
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

```
**Verified output**
```
baseline findings: none
fault copy (VLAN 20 removed from trunk):
   FastEthernet0/2: VLAN 20 missing from trunk allowed list [10, 30]
   router GigabitEthernet0/0.20: dot1Q 20 not carried by the trunk
dual-stack addressing findings: none
VLAN 20 name in access_vlans.cfg: SERVERS | in trunk_switch.cfg: STAFF
Observation: the two templates name VLAN 20 differently - choose one name before building your topology.
SCOPE: static inspection only; nothing here ran on IOS, Packet Tracer or GNS3.
```
**Exercises and solutions**
- *Which two findings does the fault copy produce, and what symptom would a VLAN 20 host see?*
```python
for x in ff: print(x)
print("Symptom: VLAN 20 frames are not carried to the router, so hosts in VLAN 20 cannot reach their gateway or other VLANs while VLAN 10/30 still work.")
```
```
FastEthernet0/2: VLAN 20 missing from trunk allowed list [10, 30]
router GigabitEthernet0/0.20: dot1Q 20 not carried by the trunk
Symptom: VLAN 20 frames are not carried to the router, so hosts in VLAN 20 cannot reach their gateway or other VLANs while VLAN 10/30 still work.
```
- *Does check_dual_stack accept the IPv6 gateway for VLAN 10?*
```python
print(not any("10" in x for x in cl.check_dual_stack(rt)))
```
```
True
```
**Device track (template)**
```
## L1 VLANs and router on a stick

Textbook chapter 8. Templates: access_vlans.cfg, trunk_switch.cfg, router_on_a_stick.cfg.

Use one switch uplink G0/1 to router G0/0. Switch F0/1 hosts students VLAN10, F0/2 staff VLAN20 and F0/3 management VLAN30. Use static PC addresses .10 in each 192.168.VLAN.0/24 and gateway .1. Add corresponding 2001:db8:451:VLAN::10/64 addresses and ::1 gateways where supported.

1. Save an empty topology and record device models and actual interface names.
2. Create VLANs and access membership. Confirm show vlan brief before adding routing.
3. Configure the trunk allowed list 10,20,30 on the switch uplink. Do not configure a switchport access VLAN on that uplink.
4. On router G0/0 use no IP address and enable the link. Create subinterfaces with matching dot1Q VLAN IDs and the stated IPv4/IPv6 addresses.
5. Assign host settings. Test local gateway, then remote authorised hosts, first IPv4 and then IPv6.
6. Inspect show interfaces trunk, show ip route, show ipv6 route and show ipv6 neighbors. Save actual outputs and project file.

**Expected behaviour:** All three connected subnets should exist on the router. Correctly attached hosts reach their local gateway and remote authorised hosts. The initial L1 design permits inter-VLAN forwarding and is not yet a security policy.

**Fault exercise:** Remove VLAN20 from the trunk allowed list in a saved fault copy. Isolate the resulting symptom by comparing link state, VLAN membership and trunk output, then restore and retest.

**Actual screenshot evidence required:** Capture S1 VLAN table, trunk output, router connected routes and one IPv4/IPv6 endpoint success. These screenshots must come from the actual selected simulator.
```
**Rubric**
- Static verification code and results (this platform): 3
- Native simulator evidence recorded in the capture table (supplied by the student): 4
- Fault exercise: symptom isolated and explained from evidence: 2
- Report clarity and honest scope statement: 1

## L32: Static routing and return paths (device lab + forwarding model)
*Chapter 10 - Routing, Name Services and Automatic Configuration | Packet Tracer/GNS3 (device track) + Python | UG core | 10 marks*

**Objectives**
- Configure static routes using next-hop addresses inside connected subnets
- Explain why a forward route alone is insufficient
- Predict reachability with a hop-by-hop longest-prefix model

**Background**

A packet only returns if every router on the reverse path also has a route. The model forwards hop by hop using each router's connected and static routes only. Static inspection of the templates only (config_lint.py). It does not execute IOS, Packet Tracer or GNS3; native evidence must be captured by the student as the guide requires.

**Procedure**
1. Run the model on the baseline + static templates for PC-A -> PC-B and PC-B -> PC-A.
2. Delete R3's route to 192.168.10.0/24 in a copy and rerun both directions.
3. Apply the templates in your simulator and compare router and endpoint tests with the model.
4. Record native evidence for the intact and fault copies.

**Starter code**
```python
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
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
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
        routes = [e for e in cl.build_fib(t[cur]) if dst in e[0]]
        if not routes: return False
        net, kind, target = max(routes, key=lambda e: e[0].prefixlen)
        if kind == "connected": return True
        cur = owner.get(ipaddress.ip_address(target))
        if cur is None: return False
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

```
**Verified output**
```
static templates clean: no findings
PC-A -> PC-B: True | PC-B -> PC-A: True
fault copy (R3 return route deleted): PC-A -> PC-B: True | PC-B -> PC-A: False
SCOPE: hop-by-hop longest-prefix model of the templates; not IOS.
```
**Exercises and solutions**
- *Where does the reverse packet stop in the fault copy?*
```python
print(cl.trace(bad, "R3", "192.168.10.10")[1])
```
```
['R3', 'no route to 192.168.10.10 at R3']
```
- *How many static routes do the three templates define in total?*
```python
print(sum(len(c["static"]) for c in ok.values()))
```
```
4
```
**Device track (template)**
```
## L2 Static routing and return paths

Textbook chapter 10. Templates: R1_baseline.cfg, R2_baseline.cfg, R3_baseline.cfg and matching static files.

Use the Appendix C three-router topology. R1 G0/0 LAN10, G0/1 transit12; R2 G0/0 transit12 and G0/1 transit23; R3 G0/0 transit23 and G0/1 LAN30. PC-A is 192.168.10.10/24 gateway .1; PC-B is 192.168.30.10/24 gateway .1.

1. Apply only the baseline interface blocks first and inspect connected routes.
2. Test R1 to its directly connected R2 transit neighbour and R2 to R3.
3. Enter each routers corresponding static route file. Check next-hop membership rather than guessing an exit interface.
4. From PC-A test PC-B and reverse the direction.
5. Inspect remote LAN route entries on R1 and R3 plus both LAN routes on R2.
6. Remove one return-path route in a saved copy and compare endpoint and router-sourced tests.

**Expected behaviour:** Both endpoint directions should work if hosts and policy allow them. Static templates intentionally cover remote LAN reachability; they do not assert full reachability to every transit address from every router source.

**Fault exercise:** Delete R3 remote LAN10 route and demonstrate why the forward route on R1 alone is insufficient. Restore the exact route and repeat both endpoint tests.

**Actual screenshot evidence required:** Capture interface state, endpoint gateways, relevant route entries and the fault/repaired tests.
```
**Rubric**
- Static verification code and results (this platform): 3
- Native simulator evidence recorded in the capture table (supplied by the student): 4
- Fault exercise: symptom isolated and explained from evidence: 2
- Report clarity and honest scope statement: 1

## L33: RIPv2 comparison (device lab + configuration inference)
*Chapter 10 - Routing, Name Services and Automatic Configuration | Packet Tracer/GNS3 (device track) + Python | UG core | 10 marks*

**Objectives**
- Configure RIP version 2 with no auto-summary and passive LAN interfaces
- Infer from configuration which links can exchange routes
- Compare hop-count RIP with static routing

**Background**

RIP uses hop count, 16 means unreachable, and network statements are classful. A passive interface advertises but does not send updates, so a passive TRANSIT interface blocks route exchange on that link. The model reads configuration only: it has no timers, packets or convergence time. Static inspection of the templates only (config_lint.py). It does not execute IOS, Packet Tracer or GNS3; native evidence must be captured by the student as the guide requires.

**Procedure**
1. Confirm no static routes remain (they would mask RIP).
2. Run the inference on the RIP templates and then on a copy with a transit interface made passive.
3. Apply in your simulator, wait for actual learning (do not invent convergence times) and capture show ip protocols / show ip route.
4. Write the protocol comparison required by the guide.

**Starter code**
```python
import ipaddress, config_lint as cl
def topo(method, mutate=None):
    t = {}
    for r in ("R1", "R2", "R3"):
        text = cl.read_cfg(f"{r}_baseline") + "\n" + cl.read_cfg(f"{r}_{method}")
        if mutate: text = mutate(r, text)
        t[r] = cl.parse(text); t[r]["hostname"] = r
    return t
def classful(n):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import ipaddress, config_lint as cl
def topo(method, mutate=None):
    t = {}
    for r in ("R1", "R2", "R3"):
        text = cl.read_cfg(f"{r}_baseline") + "\n" + cl.read_cfg(f"{r}_{method}")
        if mutate: text = mutate(r, text)
        t[r] = cl.parse(text); t[r]["hostname"] = r
    return t
def classful(n):
    first = int(n.split(".")[0])
    return ipaddress.ip_network(f"{n}/{8 if first < 128 else 16 if first < 192 else 24}", strict=False)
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

```
**Verified output**
```
R1 version 2 auto-summary False networks ['10.0.0.0/8', '192.168.10.0/24'] passive ['GigabitEthernet0/0'] findings none
R2 version 2 auto-summary False networks ['10.0.0.0/8'] passive [] findings none
R3 version 2 auto-summary False networks ['10.0.0.0/8', '192.168.30.0/24'] passive ['GigabitEthernet0/1'] findings none
links that can exchange RIP updates: [('R1', 'R2'), ('R2', 'R3')]
fault copy (R1 transit made passive): [('R2', 'R3')]
RIP facts: metric = hop count; 16 = unreachable; version 2 carries masks. Hop distances here:  LAN10 -> LAN30 crosses 2 transit links
SCOPE: configuration inference only; no timers, packets or measured convergence.
```
**Exercises and solutions**
- *Which RIP network statements cover the transit interfaces on R2?*
```python
print([str(classful(n)) for n in t["R2"]["rip"]["networks"]])
```
```
['10.0.0.0/8']
```
- *Why must static routes be removed before the RIP test?*
```python
print("A static route has a lower administrative distance than RIP and would hide whether RIP learned the route.")
```
```
A static route has a lower administrative distance than RIP and would hide whether RIP learned the route.
```
**Device track (template)**
```
## L3 RIPv2 comparison

Textbook chapter 10. Templates: Baseline files plus R1_rip.cfg, R2_rip.cfg, R3_rip.cfg.

Use a fresh copy of L2 baseline with static remote routes removed. Keep the same link and host addressing.

1. Verify that no static route from L2 remains, because its preference could mask RIP results.
2. Apply version2, no auto-summary and intended network statements.
3. Keep access LAN interfaces passive and transit interfaces active.
4. Inspect show ip protocols and show ip route. Wait for actual route learning rather than assigning a fabricated convergence time.
5. Test both endpoint directions and identify R-coded remote routes.
6. Record a protocol comparison: hop metric, masks carried and the stated reachable-hop limitation.

**Expected behaviour:** Remote LANs appear as RIP-learned routes and support the intended traffic. The supplied custom distance-vector model illustrates a recurrence but is not execution of these IOS commands.

**Fault exercise:** Make one transit interface passive in a fault copy. Inspect neighbour communication and route learning, then repair.

**Actual screenshot evidence required:** Capture RIP version/network/passive settings, remote route entries and endpoint evidence.
```
**Rubric**
- Static verification code and results (this platform): 3
- Native simulator evidence recorded in the capture table (supplied by the student): 4
- Fault exercise: symptom isolated and explained from evidence: 2
- Report clarity and honest scope statement: 1

## L34: Single-area OSPF (device lab + adjacency inference)
*Chapter 10 - Routing, Name Services and Automatic Configuration | Packet Tracer/GNS3 (device track) + Python | UG core | 10 marks*

**Objectives**
- Write precise wildcard-mask network statements
- Predict which transit links can form adjacencies
- Explain a missing adjacency from an area mismatch

**Background**

OSPF neighbours must share subnet and area, use unique router IDs, and neither side may be passive on the link. A /30 uses wildcard 0.0.0.3. The model judges configuration only; exact neighbour state and cost depend on the device. Static inspection of the templates only (config_lint.py). It does not execute IOS, Packet Tracer or GNS3; native evidence must be captured by the student as the guide requires.

**Procedure**
1. Run the checks on the templates: wildcards, router IDs and neighbour inference.
2. Mismatch the area on one transit end in a copy and observe the lost adjacency.
3. Apply in a simulator; capture neighbour table, passive interfaces and O routes.
4. Optionally design a redundant link, specifying every address and cost.

**Starter code**
```python
import ipaddress, config_lint as cl
def wildcard_to_prefix(w):
    # TODO: write your solution here (see the procedure and the hints)
    raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
import ipaddress, config_lint as cl
def wildcard_to_prefix(w):
    n = int(ipaddress.ip_address(w))
    if n & (n + 1): return None                    # not a contiguous host mask
    return 32 - n.bit_length()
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

```
**Verified output**
```
R1 router-id 1.1.1.1 areas ['0'] passive ['GigabitEthernet0/0'] findings none
R2 router-id 2.2.2.2 areas ['0'] passive [] findings none
R3 router-id 3.3.3.3 areas ['0'] passive ['GigabitEthernet0/1'] findings none
unique router IDs: True
neighbour pairs that can form: [('R1', 'R2'), ('R2', 'R3')]
fault copy (R3 in area 1): [('R1', 'R2')] | finding: ['R3: area 1 (lab is single-area, area 0)']
SCOPE: configuration inference; costs and neighbour states come from the actual device.
```
**Exercises and solutions**
- *What wildcard mask matches a /27 and a /29?*
```python
print([ "0.0.0.%d" % (2 ** (32 - p) - 1) for p in (27, 29)])
```
```
['0.0.0.31', '0.0.0.7']
```
- *Why are R1's and R3's LAN interfaces passive but still advertised?*
```python
print("Passive interfaces send no hellos (no neighbours on a host LAN) but the connected network is still included in the router LSA.")
```
```
Passive interfaces send no hellos (no neighbours on a host LAN) but the connected network is still included in the router LSA.
```
**Device track (template)**
```
## L4 Single area OSPF

Textbook chapter 10. Templates: Baseline files plus R1_ospf.cfg, R2_ospf.cfg, R3_ospf.cfg.

Use a fresh baseline with no static or RIP alternatives. All transit adjacencies are in area0 with unique router IDs.

1. Configure OSPF process1 with unique router IDs and precise wildcard matches.
2. Keep R1 LAN and R3 LAN passive. Keep both sides of each router transit link active.
3. Inspect show ip ospf neighbor and confirm the neighbours appropriate for each link.
4. Inspect route table O entries and the advertised access networks.
5. Test endpoint paths and compare the costs reported by the actual devices.
6. For an optional redundant-link exercise, specify every new address and cost, test before failure, remove one link and record probe-based recovery.

**Expected behaviour:** R2 should discover R1 and R3 on the two transit links. Passive access LANs remain advertised but do not form endpoint adjacencies. Exact neighbour state and cost depend on the selected device/network type and configuration.

**Fault exercise:** Create a mismatched area on one transit end in a saved copy. Explain absent adjacency using the configuration evidence. Restore matching area0 and retest.

**Actual screenshot evidence required:** Capture neighbour table, configured passive interfaces, relevant O routes and actual failure/recovery observations if measured.
```
**Rubric**
- Static verification code and results (this platform): 3
- Native simulator evidence recorded in the capture table (supplied by the student): 4
- Fault exercise: symptom isolated and explained from evidence: 2
- Report clarity and honest scope statement: 1

## L35: DHCP and dual-stack access policy (device lab + policy model)
*Chapter 9 - IPv4, IPv6 and Subnet Design | Packet Tracer/GNS3 (device track) + Python | UG core | 10 marks*

**Objectives**
- Check a DHCP pool against its sub-interface and excluded range
- Evaluate an access list for IPv4 and IPv6 intent
- Demonstrate that an IPv4-only filter leaves IPv6 open

**Background**

Subnet ACLs are evaluated first-match with an implicit deny; an IPv4 list never constrains IPv6, and IPv6 ND must stay permitted. The lab's DHCP pool deliberately has no DNS option, which is a design choice, not proof of name resolution. The guide labels this lab chapter 9 (IPv6); DHCP itself is taught in chapter 10. Static inspection of the templates only (config_lint.py). It does not execute IOS, Packet Tracer or GNS3; native evidence must be captured by the student as the guide requires.

**Procedure**
1. Run the DHCP and policy checks.
2. Evaluate the flow matrix with both lists attached and with IPv4 only.
3. Apply in a simulator where syntax is supported; record unsupported syntax rather than inventing output.
4. Keep a management path and treat router-local hardening separately.

**Starter code**
```python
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
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
    return "deny"
rules4 = p4["acls"]["STUDENT-IN"]["rules"]
assert v4_verdict(rules4, "192.168.10.10", "192.168.30.10") == "deny" and v4_verdict(rules4, "192.168.10.10", "192.168.20.10") == "permit"
flows = [(4, "192.168.10.10", "192.168.30.10"), (4, "192.168.10.10", "192.168.20.10"), (6, "2001:db8:451:10::10", "2001:db8:451:30::10"), (6, "2001:db8:451:10::10", "2001:db8:451:20::10")]
print("both lists attached:"); both = cl.policy_matrix(p4, p6, flows); [print("  ", x) for x in both]
print("IPv4 list only (the fault copy):"); gap = cl.policy_matrix(p4, None, flows); [print("  ", x) for x in gap]
assert [v for *_, v in both] == ["deny", "permit", "deny", "permit"] and gap[2][3].startswith("permit")
print("ND permitted in IPv6 list:", any("nd-ns" in r for r in p6["acls"]["STUDENT6-IN"]["rules"]))
print("SCOPE: intent evaluation of the supplied text; it does not prove device syntax acceptance.")

```
**Reference solution**
```python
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
        act, tok = w[0], w[2:]
        def hit(tokens, ip):
            if tokens[0] == "any": return True, tokens[1:]
            return ip in ipaddress.ip_network(f"{tokens[0]}/{cl.wildcard_to_prefix(tokens[1])}", strict=False), tokens[2:]
        a, tok = hit(tok, s); b, _ = hit(tok, d)
        if a and b: return act
    return "deny"
rules4 = p4["acls"]["STUDENT-IN"]["rules"]
assert v4_verdict(rules4, "192.168.10.10", "192.168.30.10") == "deny" and v4_verdict(rules4, "192.168.10.10", "192.168.20.10") == "permit"
flows = [(4, "192.168.10.10", "192.168.30.10"), (4, "192.168.10.10", "192.168.20.10"), (6, "2001:db8:451:10::10", "2001:db8:451:30::10"), (6, "2001:db8:451:10::10", "2001:db8:451:20::10")]
print("both lists attached:"); both = cl.policy_matrix(p4, p6, flows); [print("  ", x) for x in both]
print("IPv4 list only (the fault copy):"); gap = cl.policy_matrix(p4, None, flows); [print("  ", x) for x in gap]
assert [v for *_, v in both] == ["deny", "permit", "deny", "permit"] and gap[2][3].startswith("permit")
print("ND permitted in IPv6 list:", any("nd-ns" in r for r in p6["acls"]["STUDENT6-IN"]["rules"]))
print("SCOPE: intent evaluation of the supplied text; it does not prove device syntax acceptance.")

```
**Verified output**
```
DHCP findings:
   pool STUDENTS: no dns-server option (design choice in the lab; NOT proof of working name resolution)
both lists attached:
   (4, '192.168.10.10', '192.168.30.10', 'deny')
   (4, '192.168.10.10', '192.168.20.10', 'permit')
   (6, '2001:db8:451:10::10', '2001:db8:451:30::10', 'deny')
   (6, '2001:db8:451:10::10', '2001:db8:451:20::10', 'permit')
IPv4 list only (the fault copy):
   (4, '192.168.10.10', '192.168.30.10', 'deny')
   (4, '192.168.10.10', '192.168.20.10', 'permit')
   (6, '2001:db8:451:10::10', '2001:db8:451:30::10', 'permit (no filter attached)')
   (6, '2001:db8:451:10::10', '2001:db8:451:20::10', 'permit (no filter attached)')
ND permitted in IPv6 list: True
SCOPE: intent evaluation of the supplied text; it does not prove device syntax acceptance.
```
**Exercises and solutions**
- *Which flow leaks when the IPv6 list is omitted?*
```python
print([f[1:3] for f, g in zip(flows, gap) if g[3].startswith("permit") and f[0] == 6 and f[2].startswith("2001:db8:451:30")])
```
```
[('2001:db8:451:10::10', '2001:db8:451:30::10')]
```
- *Is the absence of a DNS option evidence that DNS works?*
```python
print("No: it is an isolated-exercise design choice. Name resolution must be tested separately against a real resolver.")
```
```
No: it is an isolated-exercise design choice. Name resolution must be tested separately against a real resolver.
```
**Device track (template)**
```
## L5 DHCP and dual stack access policy

Textbook chapter 9. Templates: router_on_a_stick.cfg, management_policy_ipv4.cfg, management_policy_ipv6.cfg.

Extend L1 with the supplied student DHCPv4 pool and optional IPv6 access-list support. DNS is deliberately not supplied by this pool because no resolver server is assumed.

1. Set one student host to DHCPv4 and record the actual lease, prefix and gateway.
2. Confirm that lack of a DNS option is a design choice in this isolated exercise, not proof of working name resolution.
3. Read both policy files before attachment. Apply the IPv4 student inbound ACL only to the stated router subinterface.
4. Test student-to-management denial and an allowed student flow to a non-management teaching endpoint.
5. If the simulator supports the supplied IPv6 syntax, attach the IPv6 policy and test corresponding IPv6 flows plus necessary local ND functions.
6. Retain a management access path and assess router-local control separately. These subnet ACLs do not constitute complete device management hardening.

**Expected behaviour:** Permits and denies should match the matrix for the tested address family and interface. IPv4 enforcement alone does not constrain IPv6. ND permissions and platform syntax require local validation.

**Fault exercise:** In a fault copy omit the IPv6 filter while leaving IPv4 restricted. Demonstrate the policy gap using an approved test, then restore equivalent intended controls.

**Actual screenshot evidence required:** Capture lease details, ACL definitions and counters, one permit and one deny in each tested family. Record unsupported syntax rather than inventing output.
```
**Rubric**
- Static verification code and results (this platform): 3
- Native simulator evidence recorded in the capture table (supplied by the student): 4
- Fault exercise: symptom isolated and explained from evidence: 2
- Report clarity and honest scope statement: 1

## L36: Executed teaching models: reproduce the package's case analyses
*Chapter 15 - Performance, Troubleshooting, Emerging Trends and Design Project | Python (package scripts) | PG extension | 10 marks*

**Objectives**
- Regenerate the 15 datasets and case results with the package's scripts
- Re-derive the shortest path and the failed-edge path independently
- State the model scope explicitly (graph costs are not measured time)

**Background**

The package's scripts use static undirected non-negative costs and synchronous distance-vector rounds. They are teaching models, not RIP/OSPF execution; the rendered report PNGs are output records, not simulator screenshots. The scripts are run here in a scratch copy so the originals are never modified.

**Procedure**
1. Run generate_data.py, analyse_cases.py and validate_package.py from a copy of the package root.
2. Implement your own shortest path over ch10_edges.csv and compare with case_results.json.
3. Remove the R2-R4 edge and explain the new path (R1-R3-R4, cost 6).
4. Change one edge cost in a copy and explain the new path; keep the original dataset.

**Starter code**
```python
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
        # TODO: write your solution here (see the procedure and the hints)
        raise NotImplementedError('complete this block')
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

```
**Reference solution**
```python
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
        d, u = heapq.heappop(pq)
        if d > dist.get(u, float("inf")): continue
        for v, c in adj.get(u, []):
            if d + c < dist.get(v, float("inf")): dist[v], prev[v] = d + c, u; heapq.heappush(pq, (d + c, v))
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

```
**Verified output**
```
generate_data.py       exit 0  Generated 15 chapter datasets
analyse_cases.py       exit 0  Analysed 15 datasets; results saved
validate_package.py    exit 0  PASS: 15 dataset schemas/results; 112 Hamming single-error cases; 256 CRC single-bit cases; Huffman round trips; policy intent checks. No device execution asserted.
baseline: ['R1', 'R2', 'R4'] 4 | after R2-R4 failure: ['R1', 'R3', 'R4'] 6
distance-vector estimates R1->R4 by round: [None, None, 4]
CRC trials changed/detected: 24 22 | transactions new/replay/rejected: 3 2 1 | union downtime (min): 55.0
MODEL SCOPE: static undirected non-negative costs; synchronous rounds are model steps, not measured seconds; not RIP/OSPF execution.
```
**Exercises and solutions**
- *Which edge change makes R1-R3-R4 the baseline path?*
```python
print("Lower R3-R4 below 3 (e.g. 2): R1-R3-R4 = 1+2 = 3 < 4, or raise R2-R4 above 4.")
```
```
Lower R3-R4 below 3 (e.g. 2): R1-R3-R4 = 1+2 = 3 < 4, or raise R2-R4 above 4.
```
- *How many CRC trials changed a codeword and how many were still undetected?*
```python
print(res["6"]["changed"], res["6"]["undetected_changed"])
```
```
24 2
```
**Device track (template)**
```
## L6 Executed teaching models and report evidence

Textbook chapter 15. Templates: scripts/simulator.py, analyse_cases.py, case_results.json.

Python3.10 or later and the supplied CSV files. The model uses static undirected nonnegative costs and synchronous distance-vector rounds.

1. Run python scripts/generate_data.py, then python scripts/analyse_cases.py and python scripts/validate_package.py from the package root.
2. Inspect the baseline shortest path and remove the R2–R4 edge as specified in code.
3. Compare the resulting graph path with the synchronous distance-vector history.
4. Replay VLAN learning events and inspect each VLAN-scoped action.
5. Review CRC trial outcomes, transaction replays and merged outages.
6. Compare the bundled rendered report captures with case_results.json. They are output records, not Packet Tracer/GNS3 GUI screenshots.

**Expected behaviour:** Baseline path is R1–R2–R4 cost4 and the stated failed-edge path is R1–R3–R4 cost6. Independent algorithms should agree on final costs for the small connected baseline graph.

**Fault exercise:** Change one edge cost in a copy of the CSV, rerun and explain the new path. Preserve the original dataset and avoid interpreting graph iterations as measured seconds.

**Actual screenshot evidence required:** Submit command log, changed input, regenerated results and the explicit model-scope statement.
```
**Rubric**
- Scripts run and results reproduced: 3
- Independent shortest-path implementation agrees: 3
- Fault/changed-input explanation: 3
- Explicit model-scope statement: 1
