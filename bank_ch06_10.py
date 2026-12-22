"""Problem templates - Chapters 6 to 10."""
import heapq
import ipaddress
import math
from fractions import Fraction

from bank_core import PROP_SPEED, bits_to_str, fmt, out, tpl, xor_div_remainder

# =========================================================================== shared helpers
def ham74_encode(d: str) -> str:
    c = [0] * 8
    c[3], c[5], c[6], c[7] = map(int, d)
    c[1] = c[3] ^ c[5] ^ c[7]
    c[2] = c[3] ^ c[6] ^ c[7]
    c[4] = c[5] ^ c[6] ^ c[7]
    return "".join(map(str, c[1:]))


def ham74_syndrome(w: str) -> int:
    c = [0] + list(map(int, w))
    return (c[4] ^ c[5] ^ c[6] ^ c[7]) * 4 + (c[2] ^ c[3] ^ c[6] ^ c[7]) * 2 + (c[1] ^ c[3] ^ c[5] ^ c[7])


def ham74_decode(w: str):
    s = ham74_syndrome(w)
    c = list(w)
    if s:
        c[s - 1] = "1" if c[s - 1] == "0" else "0"
    return s, "".join(c), c[2] + c[4] + c[5] + c[6]


def huffman(freqs: dict):
    """Return (code table, total encoded bits, merge weights). Deterministic tie-breaking."""
    heap = [(f, i, sym) for i, (sym, f) in enumerate(sorted(freqs.items()))]
    heapq.heapify(heap)
    cnt, merges = len(heap), []
    tree = {}
    while len(heap) > 1:
        f1, _, a = heapq.heappop(heap)
        f2, _, b = heapq.heappop(heap)
        node = ("N", cnt)
        tree[node] = (a, b)
        merges.append(f1 + f2)
        heapq.heappush(heap, (f1 + f2, cnt, node))
        cnt += 1
    codes = {}
    def walk(n, pre):
        if n in tree:
            walk(tree[n][0], pre + "0")
            walk(tree[n][1], pre + "1")
        else:
            codes[n] = pre or "0"
    walk(heap[0][2], "")
    total = sum(freqs[s] * len(c) for s, c in codes.items())
    return codes, total, merges


# =========================================================================== CHAPTER 6
@tpl(6, "TCP handshake and acknowledgement numbers", "Basic")
def c6_seq(r):
    x, y, n = r.randint(1000, 2 ** 30), r.randint(1000, 2 ** 30), r.choice([100, 536, 1000, 1460])
    ack = x + 1 + n
    q = (f"In a TCP three-way handshake the client picks initial sequence number {x} and the server picks {y}. After the handshake the client sends one segment with {n} bytes of data. "
         f"What acknowledgement number does the server return for that data?")
    steps = [f"SYN: seq = {x} (SYN consumes one sequence number)", f"SYN-ACK: seq = {y}, ack = {x + 1}", f"ACK: seq = {x + 1}, ack = {y + 1}",
             f"Data segment: seq = {x + 1}, length {n}", f"Server ack = {x + 1} + {n} = {ack} (next byte expected)"]
    return out(q, steps, str(ack), ack, "", 0)


@tpl(6, "TCP window-limited throughput", "Intermediate")
def c6_win(r):
    W, rtt, C = r.choice([16384, 65535, 131072, 262144]), r.choice([10, 20, 50, 100, 200]), r.choice([10, 100, 1000])
    wlim = W * 8 / (rtt * 1e-3) / 1e6
    thr = min(wlim, C)
    bdp = C * 1e6 * rtt * 1e-3 / 8
    q = (f"A TCP sender has a fixed window of {W} bytes. RTT is {rtt} ms and the bottleneck link is {C} Mbit/s. Ignoring loss and overhead, what is the maximum steady-state throughput in Mbit/s?")
    steps = [f"Window-limited rate = W/RTT = {W}x8 / {rtt} ms = {fmt(wlim)} Mbit/s", f"Link limit = {C} Mbit/s", f"Throughput = min = {fmt(thr)} Mbit/s",
             f"(Bandwidth-delay product = {fmt(bdp)} bytes; a window {'smaller' if W < bdp else 'at least as large'} than this {'cannot' if W < bdp else 'can'} fill the pipe)"]
    return out(q, steps, f"{fmt(thr)} Mbit/s", thr, "Mbit/s")


@tpl(6, "TCP retransmission timer (RFC 6298)", "Advanced")
def c6_rto(r):
    srtt, var, R = r.choice([100, 150, 200, 300, 400]), r.choice([10, 20, 40, 80]), r.choice([80, 120, 180, 250, 500, 900])
    G = 1
    var2 = 0.75 * var + 0.25 * abs(srtt - R)      # uses the OLD SRTT
    srtt2 = 0.875 * srtt + 0.125 * R
    rto = srtt2 + max(G, 4 * var2)
    q = (f"RFC 6298 estimator with alpha = 1/8, beta = 1/4, K = 4 and clock granularity G = {G} ms. Current SRTT = {srtt} ms and RTTVAR = {var} ms. A new RTT sample R = {R} ms arrives. "
         f"Compute the new RAW RTO in ms (before applying the RFC's recommended 1-second lower bound).")
    steps = [f"RTTVAR' = (1-1/4)x{var} + (1/4)|{srtt} - {R}| = {fmt(var2)} ms   (uses the OLD SRTT, so update RTTVAR first)",
             f"SRTT' = (1-1/8)x{srtt} + (1/8)x{R} = {fmt(srtt2)} ms", f"RTO = SRTT' + max(G, 4 RTTVAR') = {fmt(srtt2)} + {fmt(max(G, 4 * var2))} = {fmt(rto)} ms",
             "A real stack would then apply its minimum RTO policy (RFC 6298 recommends 1 s), which is a separate step from the raw calculation."]
    return out(q, steps, f"{fmt(rto)} ms", rto, "ms")


@tpl(6, "TCP slow start and congestion avoidance", "Advanced")
def c6_ss(r):
    iw, ss, k = r.choice([1, 2, 4, 10]), r.choice([16, 32, 64]), r.randint(4, 9)
    cw, hist = iw, [iw]
    for _ in range(k):
        cw = min(2 * cw, ss) if cw < ss else cw + 1
        hist.append(cw)
    q = (f"A TCP connection starts with cwnd = {iw} MSS and ssthresh = {ss} MSS, with no loss. Model: at the end of each RTT, if cwnd < ssthresh it doubles (capped at ssthresh); "
         f"otherwise it grows by 1 MSS. What is cwnd (in MSS) after {k} RTTs?")
    steps = ["cwnd by RTT: " + ", ".join(f"{i}:{v}" for i, v in enumerate(hist)), f"After {k} RTTs, cwnd = {cw} MSS"]
    return out(q, steps, str(cw), cw, "MSS", 0)


_TU = [("a bank statement file download", "TCP"), ("a live VoIP call media stream", "UDP"), ("a DNS query for a single name", "UDP"), ("delivering an e-mail between servers", "TCP"),
       ("a video-conference media stream", "UDP"), ("loading a web page over HTTP/1.1", "TCP"), ("SNMP polling of a router", "UDP"), ("a remote shell session over SSH", "TCP"),
       ("NTP time synchronisation", "UDP"), ("a database transaction commit", "TCP")]


@tpl(6, "Choosing TCP or UDP", "Basic")
def c6_tu(r):
    d, a = r.choice(_TU)
    q = f"Which transport protocol is the usual choice for {d}: TCP or UDP?"
    why = "needs reliable, ordered delivery" if a == "TCP" else "is small or delay-sensitive, so retransmission delay or connection set-up is unwanted"
    return out(q, [f"{a}: this traffic {why}."], a, None, "", 0)


@tpl(6, "IPv4 header fields", "Basic")
def c6_hdr(r):
    ihl, T = r.randint(5, 8), r.choice([100, 576, 1000, 1500, 1280, 840])
    pay = T - 4 * ihl
    q = f"An IPv4 header has IHL = {ihl} and Total Length = {T}. How many bytes of payload does the datagram carry?"
    steps = [f"Header length = IHL x 4 = {4 * ihl} bytes", f"Payload = {T} - {4 * ihl} = {pay} bytes"]
    return out(q, steps, str(pay), pay, "bytes", 0)


@tpl(6, "Network address from IP and prefix", "Basic")
def c6_net(r):
    ip = f"{r.choice([10, 172, 192])}.{r.randint(0, 255)}.{r.randint(0, 255)}.{r.randint(1, 254)}"
    p = r.randint(16, 29)
    n = ipaddress.ip_interface(f"{ip}/{p}").network
    q = f"Find the network address of the host {ip}/{p}."
    steps = [f"Mask = {n.netmask}", f"Network = IP AND mask = {n.network_address}", f"Broadcast = {n.broadcast_address}; usable hosts = {n.num_addresses - 2}"]
    return out(q, steps, str(n.network_address), None, "", 0)


_802 = [("802.3", "Ethernet", ["csma/cd", "ethernet (csma/cd)"]), ("802.11", "Wireless LAN", ["wlan", "wi-fi", "wifi"]), ("802.5", "Token Ring", ["token-ring"]),
        ("802.4", "Token Bus", ["token-bus"]), ("802.1Q", "VLAN tagging", ["vlan"]), ("802.1D", "Spanning Tree Protocol", ["stp", "spanning tree"]),
        ("802.2", "Logical Link Control", ["llc"]), ("802.15", "Wireless PAN", ["bluetooth", "pan", "wpan"]), ("802.16", "WiMAX", ["wireless man", "broadband wireless access"])]


@tpl(6, "IEEE 802 standards", "Basic")
def c6_802(r):
    s, a, acc = r.choice(_802)
    q = f"Which technology or function does IEEE {s} define?"
    return out(q, [f"IEEE {s} = {a}"], a, None, "", 0, accept=acc)


@tpl(6, "Session layer checkpoints", "Intermediate")
def c6_chk(r):
    M, k = r.choice([100, 200, 500, 1000]), r.choice([10, 20, 50, 100])
    c = r.randint(int(M * 0.3), int(M * 0.9))
    resent = c - (c // k) * k
    q = (f"A {M} MB transfer inserts a session-layer checkpoint every {k} MB. The connection fails after {c} MB has been sent. "
         f"How many MB must be re-sent after recovery (restarting from the last checkpoint)?")
    steps = [f"Last checkpoint = floor({c}/{k}) x {k} = {(c // k) * k} MB", f"Re-send = {c} - {(c // k) * k} = {resent} MB (without checkpoints it would be all {c} MB)"]
    return out(q, steps, f"{resent} MB", resent, "MB", 0)


@tpl(6, "Window and sequence arithmetic", "Intermediate")
def c6_wrap(r):
    bits, W = r.choice([8, 16, 32]), r.choice([4, 8, 16, 64])
    ack = r.randint(2 ** bits - 20, 2 ** bits - 1)
    seq = (ack + r.randint(30, 200)) % 2 ** bits
    q = (f"A protocol numbers segments modulo 2^{bits}. The receiver has acknowledged up to {ack}; the sender then sends the segment numbered {seq}. "
         f"How many segments ahead of {ack} is {seq} (circular distance)?")
    d = (seq - ack) % 2 ** bits
    steps = [f"Distance = ({seq} - {ack}) mod 2^{bits} = {d}", "Sequence-number space wraps, so subtraction must be done modulo 2^n"]
    return out(q, steps, str(d), d, "segments", 0)


# =========================================================================== CHAPTER 7
@tpl(7, "Hamming(7,4) encoding", "Intermediate")
def c7_henc(r):
    d = "".join(r.choice("01") for _ in range(4))
    w = ham74_encode(d)
    q = (f"Encode data bits d1d2d3d4 = {d} with Hamming(7,4), even parity. Bit positions 1..7 are p1 p2 d1 p3 d2 d3 d4 (parity at positions 1, 2, 4). Give the 7-bit codeword.")
    c = [0] + list(map(int, w))
    steps = [f"Place data: positions 3,5,6,7 = {d[0]},{d[1]},{d[2]},{d[3]}", f"p1 = bits(3,5,7) = {c[3]}^{c[5]}^{c[7]} = {c[1]}", f"p2 = bits(3,6,7) = {c[3]}^{c[6]}^{c[7]} = {c[2]}",
             f"p3 = bits(5,6,7) = {c[5]}^{c[6]}^{c[7]} = {c[4]}", f"Codeword = {w}"]
    return out(q, steps, w, None, "", 0)


@tpl(7, "Hamming(7,4) decoding", "Intermediate")
def c7_hdec(r):
    d = "".join(r.choice("01") for _ in range(4))
    w = list(ham74_encode(d))
    pos = r.randint(1, 7)
    w[pos - 1] = "1" if w[pos - 1] == "0" else "0"
    w = "".join(w)
    s, fixed, data = ham74_decode(w)
    q = f"A Hamming(7,4) receiver (even parity, layout p1 p2 d1 p3 d2 d3 d4) gets {w}. Assuming at most one bit error, what are the 4 data bits after correction?"
    steps = [f"Syndrome s4 s2 s1 = {s >> 2 & 1}{s >> 1 & 1}{s & 1} = {s}", f"Syndrome {s} -> bit {s} is in error", f"Corrected word = {fixed}", f"Data bits (positions 3,5,6,7) = {data}"]
    return out(q, steps, data, None, "", 0)


@tpl(7, "Number of Hamming check bits", "Basic")
def c7_hr(r):
    m = r.choice([4, 8, 11, 16, 26, 32, 57, 64, 120])
    rr = 1
    while 2 ** rr < m + rr + 1:
        rr += 1
    q = f"How many check bits does a single-error-correcting Hamming code need for {m} data bits?"
    steps = [f"Need 2^r >= m + r + 1 with m = {m}", f"r = {rr - 1}: 2^{rr - 1} = {2 ** (rr - 1)} < {m + rr}", f"r = {rr}: 2^{rr} = {2 ** rr} >= {m + rr + 1} OK", f"Code length n = {m + rr}"]
    return out(q, steps, str(rr), rr, "bits", 0)


@tpl(7, "Minimum distance", "Intermediate")
def c7_dmin(r):
    n = r.choice([6, 7, 8])
    words = []
    while len(words) < r.choice([4, 4, 5]):
        w = bits_to_str(r.getrandbits(n), n)
        if w not in words:
            words.append(w)
    ds = {(a, b): sum(x != y for x, y in zip(a, b)) for i, a in enumerate(words) for b in words[i + 1:]}
    dm = min(ds.values())
    q = f"A code has codewords {', '.join(words)}. What is its minimum Hamming distance?"
    steps = [f"d({a},{b}) = {v}" for (a, b), v in ds.items()] + [f"d_min = {dm}", f"Detects up to {dm - 1} errors, corrects up to {(dm - 1) // 2}"]
    return out(q, steps, str(dm), dm, "", 0)


_GENS = [("x^3 + x + 1", "1011"), ("x^3 + 1", "1001"), ("x^4 + x + 1", "10011"), ("x^4 + x^3 + 1", "11001"), ("x^5 + x^2 + 1", "100101")]


@tpl(7, "CRC generation", "Intermediate")
def c7_crcgen(r):
    name, g = r.choice(_GENS)
    data = "".join(r.choice("01") for _ in range(r.randint(8, 12)))
    rem = xor_div_remainder(data, g)
    q = f"Compute the CRC for data {data} using generator g(x) = {name} ({g}). Give the transmitted frame (data followed by CRC)."
    steps = [f"Append {len(g) - 1} zeros: {data}{'0' * (len(g) - 1)}", "Divide by the generator using modulo-2 (XOR) long division", f"Remainder (CRC) = {rem}", f"Transmitted frame = {data}{rem}"]
    return out(q, steps, data + rem, None, "", 0)


@tpl(7, "CRC checking", "Intermediate")
def c7_crcchk(r):
    name, g = r.choice(_GENS)
    data = "".join(r.choice("01") for _ in range(r.randint(8, 12)))
    frame = list(data + xor_div_remainder(data, g))
    if r.random() < 0.6:
        for i in r.sample(range(len(frame)), r.choice([1, 1, 2])):
            frame[i] = "1" if frame[i] == "0" else "0"
    frame = "".join(frame)
    # remainder of the whole received frame: divide the frame itself (no appended zeros)
    work = [int(b) for b in frame]
    gg = [int(b) for b in g]
    for i in range(len(frame) - len(g) + 1):
        if work[i]:
            for j in range(len(gg)):
                work[i + j] ^= gg[j]
    rr = "".join(map(str, work[-(len(g) - 1):]))
    accept = set(rr) == {"0"}
    q = f"A receiver gets the frame {frame} protected by CRC with g(x) = {name} ({g}). Divide the whole frame by g(x). Does the receiver 'accept' or 'reject' it?"
    steps = [f"Remainder of frame / g = {rr}", "Zero remainder -> accept; non-zero -> reject", f"Decision: {'accept' if accept else 'reject'}",
             "Note: 'accept' means no error was detected - an error pattern that is itself a multiple of g(x) would also give remainder 0."]
    return out(q, steps, "accept" if accept else "reject", None, "", 0)


@tpl(7, "Stop-and-wait utilisation", "Intermediate")
def c7_sw(r):
    L, R, d = r.choice([500, 1000, 1500]) * 8, r.choice([1, 10, 100]) * 1e6, r.choice([10, 100, 1000, 5000]) * 1e3
    tf, tp = L / R, d / PROP_SPEED
    U = tf / (tf + 2 * tp)
    q = (f"Stop-and-wait ARQ sends {L // 8}-byte frames over a {R / 1e6:g} Mbit/s link of {d / 1e3:g} km (v = 2x10^8 m/s). Acknowledgements are negligibly short and processing time is zero. "
         f"Find the link utilisation in percent.")
    steps = [f"t_f = L/R = {fmt(tf * 1e3)} ms", f"t_p = d/v = {fmt(tp * 1e3)} ms", f"U = t_f / (t_f + 2 t_p) = {fmt(tf * 1e3)} / ({fmt(tf * 1e3)} + {fmt(2 * tp * 1e3)}) = {fmt(U * 100)} %"]
    return out(q, steps, f"{fmt(U * 100)} %", U * 100, "%")


@tpl(7, "Sliding window sizing", "Advanced")
def c7_win(r):
    L, R, d = r.choice([1000, 1500]) * 8, r.choice([10, 100, 1000]) * 1e6, r.choice([100, 500, 2000, 5000]) * 1e3
    tf, tp = L / R, d / PROP_SPEED
    a = tp / tf
    N = math.ceil(1 + 2 * a)
    k = math.ceil(math.log2(N + 1))
    q = (f"Frames are {L // 8} bytes on a {R / 1e6:g} Mbit/s link, {d / 1e3:g} km long (v = 2x10^8 m/s); ACKs are negligible. Using Go-Back-N, what is the minimum number of sequence-number bits "
         f"needed to keep the link fully utilised? (GBN needs window <= 2^k - 1.)")
    steps = [f"a = t_p/t_f = {fmt(tp * 1e3)} ms / {fmt(tf * 1e3)} ms = {fmt(a)}", f"Window for 100% utilisation N = ceil(1 + 2a) = {N} frames", f"Need 2^k - 1 >= {N} -> k = {k} bits (2^{k} - 1 = {2 ** k - 1})"]
    return out(q, steps, str(k), k, "bits", 0)


@tpl(7, "ARQ efficiency with errors", "Intermediate")
def c7_arq(r):
    P, a = r.choice([0.01, 0.05, 0.1, 0.2]), r.choice([0.1, 0.5, 1, 2, 5, 10])
    U = 1 / (1 + 2 * a) * (1 - P)
    q = (f"Stop-and-wait ARQ has a = t_p/t_f = {a} and each frame is lost/corrupted independently with probability {P}. With negligible ACK time, what is the efficiency in percent? "
         f"(Efficiency = error-free utilisation x (1 - P).)")
    steps = [f"Error-free utilisation = 1/(1+2a) = {fmt(1 / (1 + 2 * a), 5)}", f"x (1 - P) = x {1 - P} = {fmt(U, 5)}", f"= {fmt(U * 100)} %",
             f"Expected transmissions per frame = 1/(1-P) = {fmt(1 / (1 - P), 4)}"]
    return out(q, steps, f"{fmt(U * 100)} %", U * 100, "%")


@tpl(7, "Go-Back-N vs Selective Repeat transmissions", "Intermediate")
def c7_gbn(r):
    F, N = r.choice([10, 12, 15, 20]), r.choice([3, 4, 5, 6, 8])
    k = r.randint(0, F - 3)
    extra = min(N, F - k)
    q = (f"A sender transmits frames 0..{F - 1} using Go-Back-N with window {N}. Frame {k} is lost on its first transmission only; everything else arrives. Assume the sender had already sent a full window "
         f"before the timeout, and the receiver discards out-of-order frames. How many frame transmissions in total does GBN make? (Selective Repeat would need {F + 1}.)")
    steps = [f"Frames {k + 1}..{min(k + N - 1, F - 1)} are sent but discarded (out of order)", f"After timeout the sender resends frame {k} and the following {extra - 1} frame(s) in the window = {extra} extra transmissions",
             f"Total = {F} + {extra} = {F + extra}", f"Selective Repeat: {F} + 1 = {F + 1}"]
    return out(q, steps, str(F + extra), F + extra, "frames", 0)


# =========================================================================== CHAPTER 8
@tpl(8, "Huffman coding: total encoded size", "Intermediate")
def c8_total(r):
    syms = r.sample("ABCDEFGH", r.randint(5, 6))
    f = {s: r.randint(2, 30) for s in syms}
    codes, tot, merges = huffman(f)
    fixed = math.ceil(math.log2(len(f))) * sum(f.values())
    q = (f"Symbol counts in a message: {', '.join(f'{s}={v}' for s, v in sorted(f.items()))}. Build a Huffman code. How many bits does the whole message take when encoded? "
         f"(The total is the same whichever way ties are broken.)")
    steps = ["Repeatedly merge the two smallest weights: " + " , ".join(map(str, merges)),
             f"Total bits = sum of all merge weights = {sum(merges)}", "One valid code: " + ", ".join(f"{s}={c}" for s, c in sorted(codes.items())),
             f"Fixed-length code would need {fixed} bits -> saving {fmt((1 - tot / fixed) * 100)} %"]
    assert tot == sum(merges)
    return out(q, steps, str(tot), tot, "bits", 0)


@tpl(8, "Huffman efficiency vs entropy", "Advanced")
def c8_eff(r):
    n = r.randint(4, 6)
    f = {s: r.randint(1, 20) for s in "ABCDEF"[:n]}
    T = sum(f.values())
    codes, tot, _ = huffman(f)
    Lavg = tot / T
    H = -sum(v / T * math.log2(v / T) for v in f.values())
    q = (f"A source's symbol counts are {', '.join(f'{s}={v}' for s, v in f.items())}. Find the efficiency H / L_avg (as a percent) of its Huffman code, where H is the entropy and L_avg the average code length.")
    steps = [f"Total = {T}; Huffman total bits = {tot}; L_avg = {tot}/{T} = {fmt(Lavg, 5)} bits/symbol", f"H = {fmt(H, 5)} bits/symbol (lower bound)", f"Efficiency = {fmt(H, 5)}/{fmt(Lavg, 5)} = {fmt(H / Lavg * 100)} %",
             f"Check: H <= L_avg < H + 1 -> {fmt(H, 4)} <= {fmt(Lavg, 4)} < {fmt(H + 1, 4)}"]
    assert H - 1e-9 <= Lavg < H + 1
    return out(q, steps, f"{fmt(H / Lavg * 100)} %", H / Lavg * 100, "%")


@tpl(8, "Kraft inequality", "Intermediate")
def c8_kraft(r):
    ls = sorted(r.choice([1, 2, 2, 3, 3, 3, 4]) for _ in range(r.randint(4, 7)))
    k = sum(Fraction(1, 2 ** l) for l in ls)
    q = f"A binary prefix code is proposed with codeword lengths {ls}. Compute the Kraft sum (sum of 2^-l). Give a decimal; recall a prefix code with these lengths exists only if the sum is <= 1."
    steps = [" + ".join(f"1/{2 ** l}" for l in ls) + f" = {k} = {fmt(float(k), 5)}", f"{'<= 1: a prefix code with these lengths exists' if k <= 1 else '> 1: no prefix code with these lengths can exist'}"]
    return out(q, steps, fmt(float(k), 5), float(k), "", 0.005)


@tpl(8, "Decoding a Huffman stream", "Intermediate")
def c8_dec(r):
    syms = r.sample("ABCDEFG", 5)
    f = {s: r.randint(1, 15) for s in syms}
    codes, _, _ = huffman(f)
    msg = "".join(r.choice(syms) for _ in range(r.randint(6, 9)))
    bits = "".join(codes[c] for c in msg)
    inv = {v: k for k, v in codes.items()}
    q = f"A Huffman code table is {', '.join(f'{s}={c}' for s, c in sorted(codes.items()))}. Decode the bit stream {bits}."
    steps, cur, o = [], "", ""
    for b in bits:
        cur += b
        if cur in inv:
            steps.append(f"{cur} -> {inv[cur]}")
            o += inv[cur]
            cur = ""
    steps.append(f"Message = {o}")
    assert o == msg
    return out(q, steps, msg, None, "", 0)


@tpl(8, "Table overhead and break-even", "Advanced")
def c8_be(r):
    M, L = r.choice([32, 64, 128, 256, 300]), r.choice([4.0, 4.5, 5.0, 5.5, 6.0, 6.5])
    N = 8 * M / (8 - L)
    q = (f"A static Huffman coder averages {L} bits/character on a text, versus 8 bits/character raw, but must send a {M}-byte code table. How many characters must the file contain before compression "
         f"(including the table) breaks even?")
    steps = [f"Saving per character = (8 - {L}) / 8 = {fmt((8 - L) / 8)} bytes", f"Break-even: N x {fmt((8 - L) / 8)} = {M}", f"N = {fmt(N)} characters; below this the table costs more than it saves"]
    return out(q, steps, fmt(N), N, "characters", 0.01)


_ADAPT = [("Which Huffman variant makes two passes over the data (count, then encode) and must transmit its code table: static or adaptive?", "static", ["static huffman"]),
          ("Which variant updates its code tree after each symbol so that no code table needs to be sent: static or adaptive?", "adaptive", ["adaptive huffman", "dynamic"]),
          ("What property means no codeword is a prefix of any other codeword?", "prefix-free", ["prefix code", "prefix free", "prefix property"]),
          ("In DEFLATE, a 'dynamic Huffman block' builds its code from that block's symbol counts and sends code lengths in the block header. Is that the same as per-symbol adaptive (FGK/Vitter) Huffman? Answer yes or no.", "no", []),
          ("Is Huffman coding lossless or lossy?", "lossless", [])]


@tpl(8, "Static vs adaptive vs DEFLATE dynamic", "Basic")
def c8_adapt(r):
    qq, a, acc = r.choice(_ADAPT)
    return out(qq, [f"Answer: {a}"], a, None, "", 0, accept=acc)


@tpl(8, "Compression ratio and channel capacity", "Basic")
def c8_ratio(r):
    Rr, rho, C = r.choice([64, 128, 256, 1500, 2000]), r.choice([2, 4, 5, 8, 10]), r.choice([2000, 10000, 45000, 100000])
    comp = Rr / rho
    ch = int(C // comp)
    q = f"A raw stream of {Rr} kbit/s is compressed {rho}:1. How many such compressed streams fit on a {C} kbit/s link?"
    steps = [f"Compressed rate = {Rr}/{rho} = {fmt(comp)} kbit/s", f"Streams = floor({C}/{fmt(comp)}) = {ch}"]
    return out(q, steps, str(ch), ch, "streams", 0)


@tpl(8, "Entropy bound on compression", "Intermediate")
def c8_min(r):
    N, p = r.choice([1000, 5000, 20000, 100000]), r.choice([[0.5, 0.25, 0.125, 0.125], [0.4, 0.3, 0.2, 0.1], [0.7, 0.1, 0.1, 0.1], [0.6, 0.2, 0.1, 0.05, 0.05]])
    H = -sum(x * math.log2(x) for x in p)
    mb = N * H / 8
    q = f"A memoryless source with symbol probabilities {p} produces {N} symbols. What is the theoretical minimum size in bytes for lossless coding (N x H / 8)?"
    steps = [f"H = {fmt(H, 5)} bits/symbol", f"Minimum bits = {N} x {fmt(H, 5)} = {fmt(N * H)}", f"Minimum bytes = {fmt(mb)}"]
    return out(q, steps, f"{fmt(mb)} bytes", mb, "bytes")


@tpl(8, "Huffman tree structure", "Basic")
def c8_nodes(r):
    n = r.randint(5, 60)
    q = f"A Huffman tree is built for {n} distinct symbols. How many nodes (leaves plus internal nodes) does the finished tree contain?"
    steps = [f"Leaves = {n}", f"Each merge removes 2 nodes and adds 1, so there are {n - 1} merges = {n - 1} internal nodes", f"Total = {n} + {n - 1} = {2 * n - 1}"]
    return out(q, steps, str(2 * n - 1), 2 * n - 1, "nodes", 0)


# =========================================================================== CHAPTER 9
@tpl(9, "ALOHA throughput", "Intermediate")
def c9_aloha(r):
    G, kind = r.choice([0.1, 0.25, 0.5, 1.0, 1.5, 2.0]), r.choice(["pure", "slotted"])
    S = G * math.exp(-2 * G) if kind == "pure" else G * math.exp(-G)
    q = f"In {kind} ALOHA the offered load is G = {G} frames per frame-time. What is the throughput S (successful frames per frame-time)? Give a decimal."
    formula = "S = G e^(-2G)" if kind == "pure" else "S = G e^(-G)"
    mx = 1 / (2 * math.e) if kind == "pure" else 1 / math.e
    steps = [formula, f"S = {G} x e^(-{2 * G if kind == 'pure' else G}) = {fmt(S, 5)}", f"(Maximum for {kind} ALOHA is {fmt(mx, 4)} at G = {0.5 if kind == 'pure' else 1})"]
    return out(q, steps, fmt(S, 5), S, "", 0.01)


@tpl(9, "CSMA/CD minimum frame size", "Intermediate")
def c9_minf(r):
    R, d = r.choice([10, 100, 1000]) * 1e6, r.choice([200, 500, 1000, 2500])
    tp = d / PROP_SPEED
    L = 2 * tp * R
    q = (f"For collision detection a station must still be transmitting when a collision signal returns from the far end. On a {d} m segment (v = 2x10^8 m/s) at {R / 1e6:g} Mbit/s, "
         f"what is the minimum frame size in bits (ignore repeater/electronics delay)?")
    steps = [f"One-way delay = {d}/2x10^8 = {fmt(tp * 1e6)} us", f"Round trip = {fmt(2 * tp * 1e6)} us", f"L_min = 2 t_p R = {fmt(L)} bits ({fmt(L / 8)} bytes)",
             "(IEEE 802.3 fixes the slot time at 512 bit-times for 10/100 Mbit/s so that the worst-case 2500 m budget with repeaters is covered.)"]
    return out(q, steps, f"{fmt(L)} bits", L, "bits")


@tpl(9, "CSMA/CD efficiency", "Advanced")
def c9_eff(r):
    Lb, R, d = r.choice([512, 1024, 1500]), r.choice([10, 100]) * 1e6, r.choice([200, 500, 1000, 2000])
    tf, tp = Lb * 8 / R, d / PROP_SPEED
    a = tp / tf
    S = 1 / (1 + 6.44 * a)
    q = (f"A shared Ethernet segment carries {Lb}-byte frames at {R / 1e6:g} Mbit/s over {d} m (v = 2x10^8 m/s). Using the classical large-population CSMA/CD approximation S = 1/(1 + 6.44a), "
         f"with a = t_p/t_f, what is the maximum efficiency in percent?")
    steps = [f"t_f = {fmt(tf * 1e6)} us, t_p = {fmt(tp * 1e6)} us, a = {fmt(a, 4)}", f"S = 1/(1 + 6.44 x {fmt(a, 4)}) = {fmt(S, 5)} = {fmt(S * 100)} %"]
    return out(q, steps, f"{fmt(S * 100)} %", S * 100, "%")


@tpl(9, "Binary exponential backoff", "Intermediate")
def c9_back(r):
    k, R = r.choice([1, 2, 3, 4, 5, 8, 10, 12]), r.choice([10, 100])
    n = min(k, 10)
    slots = 2 ** n - 1
    t = slots * 512 / R
    q = (f"After {k} successive collisions an Ethernet station picks a random wait of 0..2^n - 1 slot-times, with n = min(k, 10); one slot-time is 512 bit-times. At {R} Mbit/s, what is the MAXIMUM possible wait in microseconds?")
    steps = [f"n = min({k}, 10) = {n}", f"Max slots = 2^{n} - 1 = {slots}", f"Slot time = 512/{R} = {fmt(512 / R)} us", f"Max wait = {slots} x {fmt(512 / R)} = {fmt(t)} us",
             f"Probability two stations pick the same slot after a first collision = 1/2"]
    return out(q, steps, f"{fmt(t)} us", t, "us")


@tpl(9, "Token ring rotation time", "Intermediate")
def c9_tr(r):
    n, d, b, R, THT = r.choice([8, 16, 32, 50]), r.choice([1, 2, 5, 10]), r.choice([1, 2, 4]), r.choice([4, 16, 100]), r.choice([0.5, 1, 2])
    lat = d * 1e3 / PROP_SPEED + n * b / (R * 1e6)
    trt = lat + n * THT * 1e-3
    q = (f"A ring has {n} stations, {d} km of cable (v = 2x10^8 m/s), {b} bit-times of delay per station and a {R} Mbit/s rate. Each station may hold the token for at most {THT} ms. "
         f"What is the worst-case token rotation time in milliseconds (all stations use their full holding time)?")
    steps = [f"Ring latency = propagation {fmt(d * 1e3 / PROP_SPEED * 1e3, 4)} ms + station delay {fmt(n * b / (R * 1e6) * 1e3, 4)} ms = {fmt(lat * 1e3, 5)} ms",
             f"Holding time total = {n} x {THT} = {fmt(n * THT)} ms", f"Rotation time = {fmt(trt * 1e3, 5)} ms"]
    return out(q, steps, f"{fmt(trt * 1e3, 5)} ms", trt * 1e3, "ms")


@tpl(9, "Token passing efficiency", "Advanced")
def c9_teff(r):
    N, R, d, Lb = r.choice([10, 20, 50]), r.choice([4, 16, 100]) * 1e6, r.choice([1, 5, 20, 100]) * 1e3, r.choice([500, 1000, 4000])
    tf, tp = Lb * 8 / R, d / PROP_SPEED
    a = tp / tf
    S = 1 / (1 + a / N) if a < 1 else 1 / (a * (1 + 1 / N))
    q = (f"A token ring with N = {N} active stations, each sending one {Lb}-byte frame per token capture, runs at {R / 1e6:g} Mbit/s over {d / 1e3:g} km (v = 2x10^8 m/s). "
         f"Use S = 1/(1 + a/N) for a < 1 and S = 1/[a(1 + 1/N)] for a > 1, with a = t_p/t_f. Find the efficiency in percent.")
    steps = [f"t_f = {fmt(tf * 1e6)} us, t_p = {fmt(tp * 1e6)} us, a = {fmt(a, 4)}", f"a {'<' if a < 1 else '>'} 1 -> S = {fmt(S, 5)} = {fmt(S * 100)} %"]
    return out(q, steps, f"{fmt(S * 100)} %", S * 100, "%")


@tpl(9, "Line coding rate (FDDI, Gigabit)", "Intermediate")
def c9_fddi(r):
    name, num, den, R = r.choice([("4B/5B (FDDI, 100BASE-X)", 5, 4, 100), ("8B/10B (1000BASE-X)", 10, 8, 1000), ("64B/66B (10GBASE-R)", 66, 64, 10000), ("4B/5B at 16 Mbit/s data", 5, 4, 16)])
    baud = R * num / den
    q = f"A link using {name} carries {R} Mbit/s of data. What is the signalling rate on the line in Mbaud?"
    steps = [f"Every {den} data bits become {num} line bits", f"Line rate = {R} x {num}/{den} = {fmt(baud)} Mbaud", f"Coding efficiency = {fmt(den / num * 100)} %"]
    return out(q, steps, f"{fmt(baud)} Mbaud", baud, "Mbaud")


@tpl(9, "Metropolitan ring delay", "Intermediate")
def c9_man(r):
    C, n, lat = r.choice([20, 50, 100, 200]), r.choice([4, 6, 8, 12]), r.choice([5, 10, 50])
    t = C * 1e3 / PROP_SPEED * 1e6 + (n - 1) * lat
    q = (f"A single-direction metropolitan fibre ring has a {C} km circumference and {n} nodes, each adding {lat} us of delay. In the worst case a frame travels almost the whole ring, passing "
         f"{n - 1} nodes. What is the one-way delay in microseconds? (Fibre speed 2x10^8 m/s.)")
    steps = [f"Propagation = {C}x10^3 / 2x10^8 = {fmt(C * 1e3 / PROP_SPEED * 1e6)} us (5 us per km)", f"Node delays = {n - 1} x {lat} = {(n - 1) * lat} us", f"Total = {fmt(t)} us"]
    return out(q, steps, f"{fmt(t)} us", t, "us")


@tpl(9, "Hub vs switch capacity", "Basic")
def c9_hub(r):
    n, R = r.choice([8, 16, 24, 48]), r.choice([10, 100, 1000])
    agg = n * R
    q = (f"{n} stations connect to a {R} Mbit/s hub (one shared collision domain) or to a non-blocking full-duplex switch. With {n // 2} simultaneous disjoint conversations, each at full duplex, "
         f"what total traffic (Mbit/s, both directions counted) can the switch carry? (The hub can never exceed {R} Mbit/s in total.)")
    steps = [f"Each conversation = 2 x {R} = {2 * R} Mbit/s (one rate per direction)", f"{n // 2} conversations x {2 * R} = {agg} Mbit/s", f"Hub total = {R} Mbit/s -> switch is {n}x better"]
    return out(q, steps, f"{agg} Mbit/s", agg, "Mbit/s", 0)


@tpl(9, "Slotted contention success probability", "Intermediate")
def c9_pers(r):
    n, p = r.choice([2, 3, 5, 8, 10, 20]), r.choice([0.02, 0.05, 0.1, 0.2, 0.3, 0.5])
    S = n * p * (1 - p) ** (n - 1)
    q = f"In a slotted contention system, each of {n} stations transmits in a slot with probability {p}, independently. What is the probability that exactly one station transmits (a successful slot)?"
    steps = [f"P = n p (1-p)^(n-1) = {n} x {p} x {1 - p}^{n - 1} = {fmt(S, 5)}", f"The success probability is maximised at p = 1/n = {fmt(1 / n, 3)}, giving {fmt((1 - 1 / n) ** (n - 1), 4)}"]
    return out(q, steps, fmt(S, 5), S, "", 0.01)


# =========================================================================== CHAPTER 10
@tpl(10, "Series availability", "Basic")
def c10_series(r):
    A = [r.choice([0.99, 0.995, 0.999, 0.9995]) for _ in range(r.randint(2, 4))]
    tot = math.prod(A)
    dt = (1 - tot) * 8760
    q = f"A service needs ALL of these components in series, with availabilities {A}. Find the expected downtime in hours per year (8760 h)."
    steps = [f"A_total = {' x '.join(map(str, A))} = {fmt(tot, 6)}", f"Unavailability = {fmt(1 - tot, 5)}", f"Downtime = {fmt(1 - tot, 5)} x 8760 = {fmt(dt)} h/year"]
    return out(q, steps, f"{fmt(dt)} h/year", dt, "h/year")


@tpl(10, "Parallel (redundant) availability", "Intermediate")
def c10_par(r):
    A = [r.choice([0.9, 0.95, 0.98, 0.99]) for _ in range(r.randint(2, 3))]
    tot = 1 - math.prod(1 - a for a in A)
    dt = (1 - tot) * 525600
    q = f"Redundant servers with availabilities {A} are in parallel; the service works if at least one is up. Find the expected downtime in minutes per year (525,600 min)."
    steps = [f"Unavailability = {' x '.join(f'{1 - a:.4g}' for a in A)} = {fmt(1 - tot, 6)}", f"A_total = {fmt(tot, 8)}", f"Downtime = {fmt(1 - tot, 6)} x 525600 = {fmt(dt)} min/year"]
    return out(q, steps, f"{fmt(dt)} min/year", dt, "min/year")


@tpl(10, "Availability 'nines'", "Basic")
def c10_nines(r):
    a = r.choice(["99%", "99.5%", "99.9%", "99.95%", "99.99%", "99.999%"])
    u = 1 - float(a[:-1]) / 100
    dt = u * 525600
    q = f"A service promises {a} availability. How many minutes of downtime per (365-day) year does that allow?"
    steps = [f"Unavailability = {fmt(u, 6)}", f"{fmt(u, 6)} x 525,600 min = {fmt(dt)} min = {fmt(dt / 60)} h"]
    return out(q, steps, f"{fmt(dt)} min", dt, "min")


@tpl(10, "Server response time (M/M/1)", "Advanced")
def c10_mm1(r):
    mu = r.choice([50, 100, 200, 500])
    rho = r.choice([0.5, 0.6, 0.7, 0.8, 0.9])
    lam = mu * rho
    W = 1 / (mu - lam) * 1000
    q = f"A server handles {mu} requests/s and receives Poisson arrivals at {fmt(lam)} requests/s (M/M/1 queue). What is the mean time in the system (queue + service) in milliseconds?"
    steps = [f"Utilisation rho = lambda/mu = {fmt(rho)}", f"W = 1/(mu - lambda) = 1/({mu} - {fmt(lam)}) = {fmt(W / 1000, 5)} s = {fmt(W)} ms", f"Mean number in system L = rho/(1-rho) = {fmt(rho / (1 - rho))}  (Little: L = lambda W)"]
    return out(q, steps, f"{fmt(W)} ms", W, "ms")


@tpl(10, "Multi-tier bottleneck", "Basic")
def c10_tier(r):
    caps = {"web": r.choice([800, 1000, 1500]), "application": r.choice([300, 500, 700, 900]), "database": r.choice([200, 400, 600, 800])}
    b = min(caps, key=caps.get)
    q = f"A 3-tier system can process: web {caps['web']}, application {caps['application']}, database {caps['database']} requests/s (each request touches every tier once). What is the maximum sustainable request rate?"
    steps = [f"System rate = min of tier capacities = {caps[b]} req/s", f"Bottleneck tier: {b}; the web tier would then run at {fmt(caps[b] / caps['web'] * 100)} % utilisation"]
    return out(q, steps, f"{caps[b]} req/s", caps[b], "req/s", 0)


@tpl(10, "Caching and effective access time", "Basic")
def c10_cache(r):
    h, tc, ts = r.choice([0.5, 0.7, 0.8, 0.9, 0.95]), r.choice([1, 2, 5]), r.choice([50, 100, 200, 500])
    eat = h * tc + (1 - h) * ts
    q = f"A proxy cache answers hits in {tc} ms; misses go to the server and take {ts} ms. With hit ratio {h}, what is the mean access time in ms?"
    steps = [f"EAT = h x t_cache + (1-h) x t_server = {h}x{tc} + {fmt(1 - h)}x{ts} = {fmt(eat)} ms", f"Speed-up vs no cache = {ts}/{fmt(eat)} = {fmt(ts / eat)}x"]
    return out(q, steps, f"{fmt(eat)} ms", eat, "ms")


@tpl(10, "Client-server vs peer-to-peer distribution", "Advanced")
def c10_p2p(r):
    N, F, us, u, dm = r.choice([10, 30, 100, 300]), r.choice([1, 4, 8, 15]), r.choice([30, 50, 100]), r.choice([1, 2, 5]), r.choice([2, 5, 10, 20])
    Fm = F * 1000   # Gbit -> Mbit
    dcs = max(N * Fm / us, Fm / dm)
    dp = max(Fm / us, Fm / dm, N * Fm / (us + N * u))
    q = (f"A server with {us} Mbit/s upload sends a {F} Gbit file to {N} peers. Each peer uploads at {u} Mbit/s and downloads at {dm} Mbit/s. Using D_P2P = max(F/u_s, F/d_min, N F/(u_s + N u)), "
         f"how many MINUTES does peer-to-peer distribution take? (The solution also gives the client-server time.)")
    steps = [f"F = {Fm} Mbit", f"Client-server: max(N F/u_s, F/d_min) = max({fmt(N * Fm / us)}, {fmt(Fm / dm)}) = {fmt(dcs)} s = {fmt(dcs / 60)} min",
             f"P2P: max({fmt(Fm / us)}, {fmt(Fm / dm)}, {fmt(N * Fm / (us + N * u))}) = {fmt(dp)} s = {fmt(dp / 60)} min"]
    return out(q, steps, f"{fmt(dp / 60)} min", dp / 60, "min")


@tpl(10, "Idempotent transactions with unique keys", "Intermediate")
def c10_idem(r):
    bal0 = r.choice([500, 1000, 2000])
    keys = r.sample(["K1", "K2", "K3", "K4"], 3)
    seen, first, reqs, bal, log = {}, {}, [], bal0, []
    for _ in range(r.randint(6, 8)):
        k = r.choice(keys)
        typ = r.choice(["deposit", "withdraw"])
        amt = r.choice([10, 20, 25, 40, 50, 75])
        if k in first and r.random() < 0.65:
            typ, amt = first[k]                      # genuine retry of the same request
        first.setdefault(k, (typ, amt))
        reqs.append((k, typ, amt))
    for k, typ, amt in reqs:
        if k not in seen:
            seen[k] = (typ, amt)
            bal += amt if typ == "deposit" else -amt
            log.append(f"{k} {typ} {amt}: new key -> APPLIED, balance {bal}")
        elif seen[k] == (typ, amt):
            log.append(f"{k} {typ} {amt}: repeat of the same request -> replayed result, NOT applied again, balance {bal}")
        else:
            log.append(f"{k} {typ} {amt}: same key, different content -> REJECTED, balance {bal}")
    q = (f"A server stores each request's unique key with its first result. A repeated key with identical content returns the stored result without re-applying it; a repeated key with different content is rejected. "
         f"Opening balance {bal0}. Requests in order (key, type, amount): " + "; ".join(f"({k}, {t}, {a})" for k, t, a in reqs) + ". What is the final balance?")
    return out(q, log + [f"Final balance = {bal}"], str(bal), bal, "", 0)


@tpl(10, "ACID properties", "Basic")
def c10_acid(r):
    items = [("Either all operations of a transaction take effect or none do (a transfer cannot debit without crediting).", "Atomicity"),
             ("A transaction takes the database from one valid state to another, preserving constraints such as non-negative balances.", "Consistency"),
             ("Concurrent transactions behave as if they ran one after another; partial results are not visible to others.", "Isolation"),
             ("Once a commit is acknowledged, the result survives a crash or power failure (it is on stable storage).", "Durability")]
    d, a = r.choice(items)
    q = f"Which ACID property is described? '{d}'"
    return out(q, [f"{a}. (Note: an in-memory dictionary does not give durability by itself; a write-ahead log or database such as SQLite does.)"], a, None, "", 0)


_SOCK = [("Which call blocks until a client connects and returns a NEW connected socket (TCP server)?", "accept", []), ("Which call assigns a local IP address and port to a socket?", "bind", []),
         ("Which call marks a TCP socket as passive so it can queue incoming connections?", "listen", []), ("Which call does a TCP client use to start the three-way handshake?", "connect", []),
         ("Which call receives a UDP datagram and also reports the sender's address?", "recvfrom", ["recvfrom()", "recv_from"]), ("Which call creates a socket and selects SOCK_STREAM or SOCK_DGRAM?", "socket", [])]


@tpl(10, "Socket API calls", "Basic")
def c10_sock(r):
    qq, a, acc = r.choice(_SOCK)
    return out(qq, [f"Answer: {a}() - TCP server order: socket, bind, listen, accept, recv/send, close; client: socket, connect, send/recv, close"], a, None, "", 0, accept=acc + [a + "()"])
