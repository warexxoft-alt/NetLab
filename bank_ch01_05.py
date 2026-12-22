"""Problem templates - Chapters 1 to 5."""
import math

from bank_core import (PROP_SPEED, binom_tail, csum16, fmt, out, tpl)

# =========================================================================== CHAPTER 1
@tpl(1, "Transmission and propagation delay", "Basic")
def c1_delay(r):
    size, rate, dist = r.choice([2, 5, 10, 25, 50, 100]), r.choice([10, 20, 50, 100, 200, 500]), r.choice([100, 500, 1000, 2000, 5000])
    bits = size * 8e6
    tx = bits / (rate * 1e6)
    prop = dist * 1e3 / PROP_SPEED
    tot = tx + prop
    q = (f"A {size} MB file (1 MB = 10^6 bytes) is sent over a single {rate} Mbit/s link that is {dist} km long. "
         f"Signal speed is 2x10^8 m/s. Ignore processing, queueing and protocol overhead. "
         f"Find the total delay (transmission + propagation) in milliseconds.")
    steps = [f"L = {size} MB x 8 = {fmt(bits)} bits",
             f"Transmission delay = L/R = {fmt(bits)} / {fmt(rate * 1e6)} = {fmt(tx * 1e3)} ms",
             f"Propagation delay = d/v = {fmt(dist * 1e3)} m / 2x10^8 m/s = {fmt(prop * 1e3)} ms",
             f"Total = {fmt(tx * 1e3)} + {fmt(prop * 1e3)} = {fmt(tot * 1e3)} ms"]
    return out(q, steps, f"{fmt(tot * 1e3)} ms", tot * 1e3, "ms")


@tpl(1, "Packet switching, store-and-forward", "Intermediate")
def c1_pkt(r):
    n, pay, hdr = r.choice([4, 5, 8, 10, 20]), r.choice([500, 1000, 1460]), r.choice([20, 40, 58])
    k, rate = r.choice([2, 3, 4, 5]), r.choice([10, 50, 100, 1000])
    M = n * pay
    ptx = (pay + hdr) * 8 / (rate * 1e6)
    t_pkt = (n + k - 1) * ptx
    t_one = k * (M + hdr) * 8 / (rate * 1e6)
    q = (f"A {M}-byte message is split into {n} packets of {pay} bytes payload, each with a {hdr}-byte header. The path has {k} identical "
         f"{rate} Mbit/s links (so {k - 1} store-and-forward switches). Ignore propagation, processing and queueing. "
         f"How long (in ms) until the last packet is fully received? (For comparison, the solution also gives the time if the whole message were sent as one packet.)")
    steps = [f"Packet time per link = ({pay}+{hdr})x8 / {rate}x10^6 = {fmt(ptx * 1e3)} ms",
             f"Pipeline: first packet needs {k} link-times, each of the remaining {n - 1} adds one more: (n + k - 1) = {n + k - 1} link-times",
             f"Total = {n + k - 1} x {fmt(ptx * 1e3)} = {fmt(t_pkt * 1e3)} ms",
             f"Single {M + hdr}-byte packet: {k} x {fmt((M + hdr) * 8 / (rate * 1e6) * 1e3)} = {fmt(t_one * 1e3)} ms  -> pipelining saves {fmt((t_one - t_pkt) * 1e3)} ms"]
    return out(q, steps, f"{fmt(t_pkt * 1e3)} ms", t_pkt * 1e3, "ms")


@tpl(1, "Topologies and link counts", "Basic")
def c1_topo(r):
    n = r.randint(6, 30)
    mesh, ring = n * (n - 1) // 2, n
    q = (f"A network has {n} nodes. (a) How many point-to-point links does a full mesh need, and how many ports per node? "
         f"(b) How many links does a ring need? (c) How many additional links does the full mesh need compared with the ring? "
         f"Give (c) as your answer.")
    steps = [f"Full mesh links = n(n-1)/2 = {n}x{n - 1}/2 = {mesh}; ports per node = n-1 = {n - 1}",
             f"Ring links = n = {ring}", f"Difference = {mesh} - {ring} = {mesh - ring}"]
    return out(q, steps, str(mesh - ring), mesh - ring, "links", 0)


@tpl(1, "Types and sources of data: bit rates", "Basic")
def c1_rates(r):
    kind = r.choice(["voice", "cd", "video", "sensor"])
    if kind == "voice":
        fs, b = r.choice([8000, 16000]), r.choice([8, 12, 16])
        rate = fs * b
        q = f"Digital voice is sampled {fs} times per second with {b} bits per sample (mono). Find the bit rate in kbit/s."
        steps = [f"Rate = fs x bits = {fs} x {b} = {rate} bit/s = {fmt(rate / 1e3)} kbit/s"]
        return out(q, steps, f"{fmt(rate / 1e3)} kbit/s", rate / 1e3, "kbit/s")
    if kind == "cd":
        fs, b, ch = r.choice([44100, 48000]), r.choice([16, 24]), r.choice([1, 2])
        rate = fs * b * ch
        q = f"Uncompressed audio uses {fs} samples/s, {b} bits per sample and {ch} channel(s). Find the bit rate in kbit/s."
        steps = [f"Rate = {fs} x {b} x {ch} = {rate} bit/s = {fmt(rate / 1e3)} kbit/s"]
        return out(q, steps, f"{fmt(rate / 1e3)} kbit/s", rate / 1e3, "kbit/s")
    if kind == "video":
        w, h, bpp, fps = r.choice([(640, 480), (1280, 720), (1920, 1080)]) + (r.choice([8, 16, 24]), r.choice([15, 25, 30]))
        rate = w * h * bpp * fps
        q = f"Raw (uncompressed) video is {w}x{h} pixels, {bpp} bits per pixel, {fps} frames/s. Find the bit rate in Mbit/s."
        steps = [f"Bits per frame = {w}x{h}x{bpp} = {w * h * bpp}", f"Rate = {w * h * bpp} x {fps} = {rate} bit/s = {fmt(rate / 1e6)} Mbit/s"]
        return out(q, steps, f"{fmt(rate / 1e6)} Mbit/s", rate / 1e6, "Mbit/s")
    n, b, per = r.choice([50, 100, 500, 1000]), r.choice([16, 32, 64]), r.choice([1, 2, 5, 10])
    rate = n * b / per
    q = f"{n} sensors each send a {b}-bit reading every {per} s. What is the aggregate offered load in bit/s?"
    steps = [f"Each sensor: {b}/{per} = {fmt(b / per)} bit/s", f"Aggregate = {n} x {fmt(b / per)} = {fmt(rate)} bit/s"]
    return out(q, steps, f"{fmt(rate)} bit/s", rate, "bit/s")


@tpl(1, "Nodal delay over several hops", "Intermediate")
def c1_nodal(r):
    N, L, R = r.choice([3, 4, 5, 6]), r.choice([500, 1000, 1500]), r.choice([10, 100, 1000])
    dist, proc, queue = r.choice([10, 50, 200]), r.choice([10, 20, 50]), r.choice([0.1, 0.5, 2])
    tx, prop = L * 8 / (R * 1e6), dist * 1e3 / PROP_SPEED
    tot = N * (tx + prop) + (N - 1) * (proc * 1e-6 + queue * 1e-3)
    q = (f"A {L}-byte packet crosses {N} identical links ({R} Mbit/s, {dist} km each, v = 2x10^8 m/s) through {N - 1} routers. "
         f"Each router adds {proc} us processing and {queue} ms queueing delay. Find the end-to-end delay in ms.")
    steps = [f"Per link: transmission = {fmt(tx * 1e3)} ms, propagation = {fmt(prop * 1e3)} ms",
             f"{N} links: {fmt(N * (tx + prop) * 1e3)} ms",
             f"{N - 1} routers x ({proc} us + {queue} ms) = {fmt((N - 1) * (proc * 1e-6 + queue * 1e-3) * 1e3)} ms",
             f"Total = {fmt(tot * 1e3)} ms"]
    return out(q, steps, f"{fmt(tot * 1e3)} ms", tot * 1e3, "ms")


@tpl(1, "Bottleneck link and transfer time", "Basic")
def c1_bottle(r):
    rates = [r.choice([2, 5, 10, 20, 45, 100, 155, 1000]) for _ in range(r.randint(3, 5))]
    size = r.choice([10, 50, 100, 500])
    b = min(rates)
    t = size * 8 / b
    q = (f"A path has links of {', '.join(map(str, rates))} Mbit/s. A {size} MB file (10^6 bytes per MB) is sent along it. "
         f"Ignoring delays and overhead, how many seconds does the transfer take in steady state?")
    steps = [f"Bottleneck = min({', '.join(map(str, rates))}) = {b} Mbit/s", f"Time = {size}x8 Mbit / {b} Mbit/s = {fmt(t)} s"]
    return out(q, steps, f"{fmt(t)} s", t, "s")


@tpl(1, "Statistical multiplexing vs circuit switching", "Advanced")
def c1_statmux(r):
    N, p = r.choice([20, 25, 30, 35, 40]), r.choice([0.1, 0.15, 0.2])
    k = int(round(N * p)) + r.randint(2, 5)
    prob = binom_tail(N, p, k)
    q = (f"A {k} Mbit/s link serves {N} users; each user needs 1 Mbit/s when active and is active independently with probability {p}. "
         f"Circuit switching could support only {k} users. With packet switching, what is the probability that MORE than {k} users are active at once? "
         f"(Give a decimal.)")
    steps = [f"Number active X ~ Binomial(n={N}, p={p}); mean = {fmt(N * p)}",
             f"P(X > {k}) = sum_(i={k + 1})^({N}) C({N},i) {p}^i (1-{p})^({N}-i)", f"= {fmt(prob, 5)}",
             f"Packet switching serves {N} users (vs {k}) with overload probability {fmt(prob, 3)}"]
    return out(q, steps, fmt(prob, 5), prob, "", 0.02)


@tpl(1, "Reading throughput measurements", "Intermediate")
def c1_sat(r):
    cap = r.choice([40, 50, 60, 80, 100])
    loads = list(range(10, 10 * (cap // 10 + 4), 10))[:9]
    meas = [round(min(l, cap) * 0.97, 2) for l in loads]
    mx = max(meas)
    first = next(l for l, m in zip(loads, meas) if m == mx)
    q = ("Synthetic link test (offered load -> measured throughput, Mbit/s): " +
         ", ".join(f"{l}->{m}" for l, m in zip(loads, meas)) +
         ". Estimate the usable capacity as the maximum measured throughput (Mbit/s).")
    steps = [f"Throughput rises with load until it flattens at {mx} Mbit/s",
             f"The plateau starts at offered load {first} Mbit/s - the link is saturated beyond this point",
             f"Estimated usable capacity = {mx} Mbit/s (about 3% below nominal {cap} Mbit/s because of overhead)"]
    return out(q, steps, f"{fmt(mx)} Mbit/s", mx, "Mbit/s")


# =========================================================================== CHAPTER 2
@tpl(2, "Nyquist maximum bit rate", "Basic")
def c2_nyq(r):
    B, L = r.choice([1000, 3000, 3100, 4000, 10000, 1e6]), r.choice([2, 4, 8, 16, 32])
    C = 2 * B * math.log2(L)
    q = f"A noiseless channel has bandwidth {fmt(B)} Hz and the signal uses {L} levels. Find the Nyquist maximum bit rate in bit/s."
    steps = [f"C = 2 B log2(L) = 2 x {fmt(B)} x log2({L}) = 2 x {fmt(B)} x {fmt(math.log2(L))}", f"= {fmt(C)} bit/s"]
    return out(q, steps, f"{fmt(C)} bit/s", C, "bit/s")


@tpl(2, "Shannon capacity", "Intermediate")
def c2_shannon(r):
    B, snr_db = r.choice([1e3, 3e3, 3.1e3, 1e6, 5e6, 20e6]), r.choice([10, 20, 30, 40])
    snr = 10 ** (snr_db / 10)
    C = B * math.log2(1 + snr)
    q = f"A channel has bandwidth {fmt(B)} Hz and SNR = {snr_db} dB. Find the Shannon capacity in kbit/s."
    steps = [f"SNR (linear) = 10^({snr_db}/10) = {fmt(snr)}", f"C = B log2(1+SNR) = {fmt(B)} x log2({fmt(1 + snr)}) = {fmt(B)} x {fmt(math.log2(1 + snr))}",
             f"= {fmt(C)} bit/s = {fmt(C / 1e3)} kbit/s"]
    return out(q, steps, f"{fmt(C / 1e3)} kbit/s", C / 1e3, "kbit/s")


@tpl(2, "Required SNR for a target rate", "Advanced")
def c2_snrreq(r):
    B, C = r.choice([1e6, 2e6, 5e6, 10e6, 20e6]), r.choice([2e6, 5e6, 10e6, 30e6, 50e6])
    snr = 2 ** (C / B) - 1
    db = 10 * math.log10(snr)
    q = f"What is the minimum SNR, in dB, needed to reach a Shannon capacity of {fmt(C / 1e6)} Mbit/s over {fmt(B / 1e6)} MHz of bandwidth?"
    steps = [f"C/B = {fmt(C / B)} bit/s/Hz", f"SNR = 2^(C/B) - 1 = {fmt(snr)}", f"SNR(dB) = 10 log10({fmt(snr)}) = {fmt(db)} dB"]
    return out(q, steps, f"{fmt(db)} dB", db, "dB")


@tpl(2, "Baud rate vs bit rate", "Basic")
def c2_baud(r):
    name, M = r.choice([("QPSK", 4), ("16-QAM", 16), ("64-QAM", 64), ("8-PSK", 8), ("BPSK", 2), ("256-QAM", 256)])
    baud = r.choice([1200, 2400, 4800, 9600, 1e6, 5e6])
    bits = math.log2(M)
    rate = baud * bits
    q = f"A {name} modem signals at {fmt(baud)} baud. How many bit/s does it carry?"
    steps = [f"Bits per symbol = log2({M}) = {fmt(bits)}", f"Bit rate = baud x bits/symbol = {fmt(baud)} x {fmt(bits)} = {fmt(rate)} bit/s"]
    return out(q, steps, f"{fmt(rate)} bit/s", rate, "bit/s")


@tpl(2, "Line coding: AMI", "Intermediate")
def c2_ami(r):
    while True:
        bits = "".join(r.choice("01") for _ in range(r.randint(8, 12)))
        if bits.count("1") >= 3:
            break
    pol, res = 1, []
    for b in bits:
        if b == "0":
            res.append("0")
        else:
            res.append("+" if pol == 1 else "-")
            pol = -pol
    s = "".join(res)
    q = (f"Encode the bit string {bits} using bipolar AMI (alternate mark inversion): 0 is zero level, 1s alternate between + and -, "
         f"starting with +. Give the symbol string using the characters +, 0 and -.")
    steps = ["Rule: every 0 -> 0; first 1 -> +, next 1 -> -, and so on",
             "  ".join(f"{b}->{c}" for b, c in zip(bits, s)), f"Result: {s}"]
    return out(q, steps, s, None, "", 0)


@tpl(2, "PCM digitisation", "Intermediate")
def c2_pcm(r):
    f, n = r.choice([3400, 4000, 8000, 15000, 20000]), r.choice([8, 10, 12, 16])
    fs = 2 * f
    rate = fs * n
    q = (f"An analogue signal with highest frequency {fmt(f)} Hz is digitised by PCM at the minimum Nyquist sampling rate using {n} bits per sample. "
         f"Find the bit rate in kbit/s.")
    steps = [f"Minimum sampling rate = 2 f_max = {fmt(fs)} samples/s", f"Bit rate = {fmt(fs)} x {n} = {fmt(rate)} bit/s = {fmt(rate / 1e3)} kbit/s",
             f"Quantisation levels = 2^{n} = {2 ** n}; ideal quantisation SNR ~ 6.02n + 1.76 = {fmt(6.02 * n + 1.76)} dB"]
    return out(q, steps, f"{fmt(rate / 1e3)} kbit/s", rate / 1e3, "kbit/s")


_DUPLEX = [("a television broadcast to home receivers", "simplex"), ("a walkie-talkie where users press to talk", "half-duplex"),
           ("a telephone conversation", "full-duplex"), ("a keyboard sending to a computer", "simplex"),
           ("a classic CB radio channel", "half-duplex"), ("a switched Ethernet link between a PC and a switch", "full-duplex"),
           ("an FM radio station and a car radio", "simplex"), ("old hub-based 10BASE-T Ethernet on a shared segment", "half-duplex"),
           ("a video call between two laptops", "full-duplex"), ("a one-way temperature sensor pushing readings only", "simplex")]


@tpl(2, "Transmission modes", "Basic")
def c2_duplex(r):
    d, a = r.choice(_DUPLEX)
    q = f"Classify the transmission mode of {d} as simplex, half-duplex or full-duplex."
    steps = ["Simplex = one direction only; half-duplex = both directions but not at the same time; full-duplex = both directions simultaneously", f"Answer: {a}"]
    return out(q, steps, a, None, "", 0, accept=[a.replace("-", ""), a.replace("-", " ")])


@tpl(2, "Transmission codes (ASCII)", "Basic")
def c2_ascii(r):
    s = "".join(r.choice("ABCDEFGHKMNPRSTWXYZ0123456789") for _ in range(3))
    codes = [format(ord(c), "07b") for c in s]
    hexes = " ".join(format(ord(c), "02X") for c in s)
    q = f"Write the 7-bit ASCII codes for the string '{s}' as binary groups separated by single spaces."
    steps = [f"'{c}' = decimal {ord(c)} = {b}" for c, b in zip(s, codes)] + [f"(Hex: {hexes})"]
    return out(q, steps, " ".join(codes), None, "", 0)


@tpl(2, "Attenuation and link budget", "Intermediate")
def c2_atten(r):
    pin, a, d = r.choice([0, 3, 10, 13, 20]), r.choice([0.2, 0.35, 0.5, 2, 3]), r.choice([5, 10, 20, 40, 80])
    pout = pin - a * d
    q = f"A cable has attenuation {a} dB/km. A transmitter sends {pin} dBm into {d} km of this cable. What is the received power in dBm?"
    steps = [f"Loss = {a} x {d} = {fmt(a * d)} dB", f"P_out = {pin} - {fmt(a * d)} = {fmt(pout)} dBm",
             f"Linear: {fmt(10 ** (pout / 10), 3)} mW"]
    return out(q, steps, f"{fmt(pout)} dBm", pout, "dBm")


# =========================================================================== CHAPTER 3
@tpl(3, "Asynchronous frame efficiency", "Basic")
def c3_async(r):
    d, par, stop = r.choice([5, 7, 8]), r.choice([0, 1]), r.choice([1, 2])
    tot = 1 + d + par + stop
    eff = d / tot * 100
    q = f"An asynchronous frame has 1 start bit, {d} data bits, {'1 parity bit' if par else 'no parity bit'} and {stop} stop bit(s). What is the efficiency (data bits / total bits) in percent?"
    steps = [f"Frame length = 1 + {d} + {par} + {stop} = {tot} bits", f"Efficiency = {d}/{tot} = {fmt(eff)} %"]
    return out(q, steps, f"{fmt(eff)} %", eff, "%")


@tpl(3, "Synchronous frame efficiency", "Basic")
def c3_sync(r):
    F, ov = r.choice([64, 128, 256, 512, 1024, 1500]), r.choice([6, 8, 18, 26, 38])
    eff = F / (F + ov) * 100
    q = f"A synchronous frame carries {F} bytes of user data and {ov} bytes of framing overhead (flags, header, trailer). Find the efficiency in percent."
    steps = [f"Efficiency = {F}/({F}+{ov}) = {fmt(F / (F + ov), 5)}", f"= {fmt(eff)} %"]
    return out(q, steps, f"{fmt(eff)} %", eff, "%")


@tpl(3, "Serial vs parallel transfer time", "Intermediate")
def c3_serpar(r):
    N, w, f = r.choice([1000, 4096, 10000, 65536]), r.choice([8, 16, 32]), r.choice([1, 2, 5, 10])
    k = r.choice([4, 8, 16])
    t_par = math.ceil(N * 8 / w) / (f * 1e6)
    t_ser = N * 8 / (f * 1e6 * k)
    q = (f"Transfer {N} bytes. A {w}-bit parallel bus is clocked at {f} MHz (one word per clock). A serial link on one wire is clocked {k} times faster "
         f"({f * k} MHz, one bit per clock). Compute the parallel time in microseconds, then say which is faster; give the parallel time as your numeric answer.")
    steps = [f"Parallel: words = ceil({N}x8/{w}) = {math.ceil(N * 8 / w)}; time = words / {f} MHz = {fmt(t_par * 1e6)} us",
             f"Serial: bits = {N * 8}; time = {N * 8} / {f * k} MHz = {fmt(t_ser * 1e6)} us",
             f"Faster: {'serial' if t_ser < t_par else 'parallel' if t_par < t_ser else 'equal'}"]
    return out(q, steps, f"{fmt(t_par * 1e6)} us", t_par * 1e6, "us")


@tpl(3, "Asynchronous transfer time", "Basic")
def c3_asynctime(r):
    fmts = [("8N1", 10), ("8E1", 11), ("8N2", 11), ("7E1", 10), ("8E2", 12)]
    name, bits = r.choice(fmts)
    baud, N = r.choice([1200, 2400, 9600, 19200, 115200]), r.choice([100, 512, 1000, 4096])
    t = N * bits / baud
    q = f"A serial port uses {name} framing at {baud} baud. How many seconds does it take to send {N} characters back to back?"
    steps = [f"{name} = {bits} bits per character (start + data + parity + stop)", f"Time = {N} x {bits} / {baud} = {fmt(t)} s"]
    return out(q, steps, f"{fmt(t)} s", t, "s")


@tpl(3, "Clock tolerance in asynchronous links", "Advanced")
def c3_clock(r):
    n = r.choice([9, 10, 11, 12])
    tol = 0.5 / (n - 0.5) * 100
    q = (f"An asynchronous receiver starts its bit clock at the centre of the start bit and then samples at the centre of every later bit. A frame has {n} bits in total "
         f"(start + data + parity/stop). Treat the sender/receiver clock-rate mismatch as constant. The last sample must stay within half a bit-time of its ideal point. "
         f"What is the maximum tolerable clock mismatch, in percent?")
    steps = [f"The last bit's centre is {n - 0.5} bit-times after the start edge", f"Allowed accumulated drift < 0.5 bit-time",
             f"Mismatch < 0.5/{n - 0.5} = {fmt(tol, 4)} %  (practical designs use much less)"]
    return out(q, steps, f"{fmt(tol)} %", tol, "%")


@tpl(3, "Bit stuffing (HDLC)", "Intermediate")
def c3_bitstuff(r):
    while True:
        s = "".join(r.choice("0111") for _ in range(r.randint(14, 20)))
        if "11111" in s:
            break
    res, run = [], 0
    for b in s:
        res.append(b)
        run = run + 1 if b == "1" else 0
        if run == 5:
            res.append("0")
            run = 0
    o = "".join(res)
    q = f"HDLC inserts a 0 after every five consecutive 1s in the data. Give the stuffed bit string for the data {s}."
    steps = [f"Scan left to right counting consecutive 1s; after the 5th insert 0 and restart the count", f"Original ({len(s)} bits): {s}",
             f"Stuffed ({len(o)} bits, +{len(o) - len(s)}): {o}"]
    return out(q, steps, o, None, "", 0)


@tpl(3, "Byte stuffing (PPP style)", "Intermediate")
def c3_bytestuff(r):
    pool = [0x41, 0x42, 0x10, 0x7E, 0x7D, 0x55, 0x00, 0x7E]
    data = [r.choice(pool) for _ in range(r.randint(6, 10))]
    stuffed = []
    for b in data:
        if b in (0x7E, 0x7D):
            stuffed += [0x7D, b ^ 0x20]
        else:
            stuffed.append(b)
    q = (f"A byte-oriented protocol uses FLAG = 0x7E and ESC = 0x7D. Any FLAG or ESC byte in the data is replaced by ESC followed by (byte XOR 0x20). "
         f"The payload is {' '.join(f'{b:02X}' for b in data)} (hex). How many bytes are sent after stuffing (excluding the two delimiting flags)?")
    steps = [f"Bytes needing escape: {sum(b in (0x7E, 0x7D) for b in data)}", "Stuffed payload: " + " ".join(f"{b:02X}" for b in stuffed),
             f"Length = {len(data)} + {len(stuffed) - len(data)} = {len(stuffed)} bytes"]
    return out(q, steps, str(len(stuffed)), len(stuffed), "bytes", 0)


@tpl(3, "Ethernet framing efficiency", "Intermediate")
def c3_eth(r):
    P, R = r.choice([46, 100, 512, 1000, 1500]), r.choice([10, 100, 1000])
    overhead = 8 + 14 + 4 + 12   # preamble+SFD, header, FCS, inter-frame gap (byte-times)
    eff = P / (P + overhead)
    good = eff * R
    q = (f"Ethernet carries {P} bytes of payload per frame at {R} Mbit/s. Each frame also costs 8 bytes preamble/SFD, 14 bytes header, 4 bytes FCS and a 12 byte-time "
         f"inter-frame gap. What is the best-case payload throughput (goodput) in Mbit/s? (Assume payload >= 46 bytes, so no padding is needed.)")
    steps = [f"Bytes on the wire per frame = {P} + {overhead} = {P + overhead}", f"Efficiency = {P}/{P + overhead} = {fmt(eff, 5)}",
             f"Goodput = {fmt(eff, 5)} x {R} = {fmt(good)} Mbit/s"]
    return out(q, steps, f"{fmt(good)} Mbit/s", good, "Mbit/s")


@tpl(3, "Asynchronous vs synchronous overhead", "Intermediate")
def c3_vs(r):
    N, H = r.choice([500, 1000, 2000, 5000]), r.choice([6, 10, 18])
    a_bits = N * 10
    s_bits = (N + H) * 8
    q = (f"Send {N} characters (8 data bits each). Asynchronous 8N1 framing uses 10 bits per character. A synchronous frame sends all {N} characters back to back with "
         f"{H} bytes of overhead in total. How many MORE bits does the asynchronous method use?")
    steps = [f"Async = {N} x 10 = {a_bits} bits", f"Sync = ({N} + {H}) x 8 = {s_bits} bits", f"Difference = {a_bits - s_bits} bits"]
    return out(q, steps, str(a_bits - s_bits), a_bits - s_bits, "bits", 0)


# =========================================================================== CHAPTER 4
@tpl(4, "Parity bit", "Basic")
def c4_parity(r):
    d = "".join(r.choice("01") for _ in range(7))
    kind = r.choice(["even", "odd"])
    ones = d.count("1")
    p = ones % 2 if kind == "even" else 1 - ones % 2
    q = f"Append a {kind}-parity bit to the 7-bit data {d}. Give the 8-bit codeword (parity bit last)."
    steps = [f"Number of 1s = {ones}", f"{kind.capitalize()} parity makes the total number of 1s {'even' if kind == 'even' else 'odd'} -> parity bit = {p}", f"Codeword = {d}{p}"]
    return out(q, steps, d + str(p), None, "", 0)


@tpl(4, "Two-dimensional parity", "Intermediate")
def c4_parity2d(r):
    rows, cols = r.choice([3, 4]), r.choice([4, 5])
    M = [[r.randint(0, 1) for _ in range(cols)] for _ in range(rows)]
    rp = [sum(row) % 2 for row in M]
    cp = [sum(M[i][j] for i in range(rows)) % 2 for j in range(cols)]
    corner = sum(cp) % 2
    q = (f"Even 2-D parity is used on this {rows}x{cols} block (rows listed top to bottom): " + "; ".join("".join(map(str, row)) for row in M) +
         ". Give the column-parity row (including the corner bit), as a bit string.")
    steps = [f"Row parities: {''.join(map(str, rp))}", f"Column parities: {''.join(map(str, cp))}", f"Corner = parity of the column-parity bits = {corner}",
             f"Parity row = {''.join(map(str, cp))}{corner}"]
    return out(q, steps, "".join(map(str, cp)) + str(corner), None, "", 0)


@tpl(4, "Parity detection capability", "Basic")
def c4_pardet(r):
    n = r.randint(1, 8)
    ans = "detected" if n % 2 else "undetected"
    q = f"A single parity bit protects a codeword. During transmission exactly {n} bit(s) (data or parity) are flipped. Will the receiver detect the error? Answer 'detected' or 'undetected'."
    steps = [f"Parity only notices a change in the number of 1s' parity; {n} flip(s) change it {'an odd' if n % 2 else 'an even'} number of times", f"Answer: {ans}"]
    return out(q, steps, ans, None, "", 0)


@tpl(4, "Internet checksum", "Intermediate")
def c4_csum(r):
    words = [r.randint(0x1000, 0xFFFF) for _ in range(r.randint(3, 4))]
    c = csum16(words)
    s = 0
    trace = []
    for w in words:
        s += w
        carried = s > 0xFFFF
        s = (s & 0xFFFF) + (s >> 16)
        trace.append(f"+ {w:04X}{' (carry wrapped)' if carried else ''} = {s:04X}")
    q = f"Compute the 16-bit Internet (one's-complement) checksum of the 16-bit words {', '.join(f'{w:04X}' for w in words)} (hex). Give 4 hex digits."
    steps = ["Add words with end-around carry:"] + trace + [f"One's complement of {s:04X} = {c:04X}"]
    return out(q, steps, f"{c:04X}", None, "", 0, accept=[f"0x{c:04X}"])


@tpl(4, "Verifying a checksum", "Intermediate")
def c4_cverify(r):
    words = [r.randint(0x1000, 0xFFFF) for _ in range(3)]
    c = csum16(words)
    frame = words + [c]
    corrupt = r.random() < 0.5
    if corrupt:
        i = r.randrange(len(frame))
        frame[i] ^= 1 << r.randrange(16)
    tot = 0
    for w in frame:
        tot += w
        tot = (tot & 0xFFFF) + (tot >> 16)
    ok = tot == 0xFFFF
    q = (f"A receiver gets the words {', '.join(f'{w:04X}' for w in frame)} (hex), the last being the Internet checksum. "
         f"Is the block 'valid' or 'invalid'?")
    steps = [f"Sum with end-around carry = {tot:04X}", "A correct block sums to FFFF (all ones)", f"{tot:04X} {'==' if ok else '!='} FFFF -> {'valid' if ok else 'invalid'}"]
    return out(q, steps, "valid" if ok else "invalid", None, "", 0)


@tpl(4, "Run-length encoding", "Basic")
def c4_rle(r):
    s = "".join(ch * r.randint(1, 6) for ch in r.sample("ABCDEFGH", r.randint(3, 5)))
    enc, i = "", 0
    while i < len(s):
        j = i
        while j < len(s) and s[j] == s[i]:
            j += 1
        enc += f"{j - i}{s[i]}"
        i = j
    q = f"Apply run-length encoding (count followed by symbol) to {s}. What is the encoded string?"
    steps = [f"Original: {len(s)} characters", f"Encoded: {enc} ({len(enc)} characters)", f"Compression ratio = {len(s)}/{len(enc)} = {fmt(len(s) / len(enc))}"]
    return out(q, steps, enc, None, "", 0)


_PROBS = [[0.5, 0.25, 0.125, 0.125], [0.4, 0.3, 0.2, 0.1], [0.7, 0.1, 0.1, 0.1], [0.25, 0.25, 0.25, 0.25], [0.5, 0.2, 0.2, 0.1],
          [0.35, 0.25, 0.2, 0.15, 0.05], [0.6, 0.2, 0.1, 0.05, 0.05], [0.9, 0.05, 0.05], [0.45, 0.35, 0.2]]


@tpl(4, "Source entropy", "Intermediate")
def c4_entropy(r):
    p = r.choice(_PROBS)
    H = -sum(x * math.log2(x) for x in p)
    fl = math.ceil(math.log2(len(p)))
    q = f"A source emits {len(p)} symbols with probabilities {p}. Find the entropy in bits per symbol."
    steps = ["H = -sum p log2 p"] + [f"  p={x}: {fmt(-x * math.log2(x), 4)}" for x in p] + [f"H = {fmt(H)} bits/symbol (a fixed-length code needs {fl} bits/symbol)"]
    return out(q, steps, f"{fmt(H)} bits/symbol", H, "bits/symbol")


@tpl(4, "Undetected-error probability of parity", "Advanced")
def c4_undet(r):
    n, p = r.choice([8, 9, 12, 16]), r.choice([1e-2, 1e-3, 1e-4])
    even = (1 + (1 - 2 * p) ** n) / 2
    zero = (1 - p) ** n
    und = even - zero
    q = (f"A {n}-bit codeword with one parity bit passes through a channel with independent bit-error probability {p}. "
         f"What is the probability that errors occur but parity fails to detect them?")
    steps = ["Parity misses any non-zero EVEN number of bit errors", f"P(even number of errors) = (1 + (1-2p)^n)/2 = {fmt(even, 8)}",
             f"P(no errors) = (1-p)^n = {fmt(zero, 8)}", f"P(undetected) = {fmt(even, 8)} - {fmt(zero, 8)} = {fmt(und, 4)}",
             f"Dominant term: C({n},2) p^2 = {fmt(math.comb(n, 2) * p * p, 4)}"]
    return out(q, steps, fmt(und, 4), und, "", 0.01)


@tpl(4, "Frame error probability", "Intermediate")
def c4_ferr(r):
    L, p = r.choice([512, 1000, 4000, 12000]), r.choice([1e-3, 1e-4, 1e-5, 1e-6])
    pf = 1 - (1 - p) ** L
    q = f"Frames are {L} bits long and each bit is in error independently with probability {p}. What is the probability that a frame contains at least one error?"
    steps = [f"P(frame OK) = (1-p)^L = {fmt((1 - p) ** L, 6)}", f"P(frame error) = 1 - {fmt((1 - p) ** L, 6)} = {fmt(pf, 5)}",
             f"Expected transmissions per frame with retry-until-good = 1/(1-P) = {fmt(1 / (1 - pf), 5)}"]
    return out(q, steps, fmt(pf, 5), pf, "", 0.01)


# =========================================================================== CHAPTER 5
@tpl(5, "Encapsulation overhead", "Basic")
def c5_encap(r):
    D, tcp, ip = r.choice([100, 512, 1000, 1400]), r.choice([20, 32]), 20
    eth = 18
    tot = D + tcp + ip + eth
    ov = (tot - D) / tot * 100
    q = (f"An application sends {D} bytes in a TCP segment ({tcp}-byte header) inside an IPv4 packet (20-byte header) inside an Ethernet frame "
         f"(14-byte header + 4-byte FCS). What percentage of the frame is overhead?")
    steps = [f"Frame length = {D} + {tcp} + {ip} + {eth} = {tot} bytes", f"Overhead = {tot - D} bytes", f"{tot - D}/{tot} = {fmt(ov)} %"]
    return out(q, steps, f"{fmt(ov)} %", ov, "%")


@tpl(5, "Segmentation by MSS", "Intermediate")
def c5_seg(r):
    M, mss = r.choice([5000, 20000, 100000, 1000000]), r.choice([536, 1220, 1460])
    n = math.ceil(M / mss)
    lastp = M - (n - 1) * mss
    wire = M + n * (20 + 20 + 18)
    q = (f"A {M}-byte message is sent over TCP with MSS {mss} bytes. Each segment gets a 20-byte TCP header, a 20-byte IPv4 header and 18 bytes of Ethernet header+FCS. "
         f"How many segments are needed? (The solution also gives the total bytes on the wire.)")
    steps = [f"Segments = ceil({M}/{mss}) = {n} (last carries {lastp} bytes)", f"Bytes on wire = {M} + {n} x 58 = {wire}"]
    return out(q, steps, str(n), n, "segments", 0)


_OSI = [("Defines voltage levels, pin layouts and bit encoding on the medium", "Physical", ["layer 1", "1"]),
        ("Frames data and uses MAC addresses for hop-to-hop delivery", "Data link", ["datalink", "layer 2", "2"]),
        ("Routes packets between networks using logical (IP) addresses", "Network", ["layer 3", "3"]),
        ("Provides end-to-end reliable delivery with sequence numbers and retransmission (e.g. TCP)", "Transport", ["layer 4", "4"]),
        ("Establishes, manages and terminates dialogues and can insert checkpoints", "Session", ["layer 5", "5"]),
        ("Handles data syntax, character encoding, encryption and compression formats", "Presentation", ["layer 6", "6"]),
        ("Gives user programs access to network services such as HTTP or SMTP", "Application", ["layer 7", "7"]),
        ("Detects transmission errors in a frame with a CRC trailer", "Data link", ["datalink", "layer 2", "2"]),
        ("Port numbers identify the sending and receiving application", "Transport", ["layer 4", "4"]),
        ("Adds source and destination MAC addresses to the PDU", "Data link", ["datalink", "layer 2", "2"]),
        ("Forwarding decisions are made from the IP destination address", "Network", ["layer 3", "3"]),
        ("Manchester or NRZ signal encoding", "Physical", ["layer 1", "1"])]


@tpl(5, "OSI layer identification", "Basic")
def c5_osi(r):
    d, a, acc = r.choice(_OSI)
    q = f"Which OSI layer is described? '{d}'"
    return out(q, [f"Answer: {a} layer"], a, None, "", 0, accept=acc + [a + " layer"])


_PDU = [("Physical", "bits", ["bit", "bitstream"]), ("Data link", "frame", ["frames"]), ("Network", "packet", ["datagram", "packets"]),
        ("Transport (TCP)", "segment", ["segments"]), ("Transport (UDP)", "datagram", ["udp datagram"])]


@tpl(5, "PDU names", "Basic")
def c5_pdu(r):
    layer, a, acc = r.choice(_PDU)
    q = f"What is the usual name of the protocol data unit (PDU) at the {layer} layer?"
    return out(q, [f"{layer} layer PDU = {a}"], a, None, "", 0, accept=acc)


_PORTS = [(20, "FTP data", ["ftp-data", "ftp"]), (21, "FTP control", ["ftp", "ftp control"]), (22, "SSH", ["secure shell"]), (23, "Telnet", []),
          (25, "SMTP", []), (53, "DNS", []), (67, "DHCP server", ["dhcp", "bootps"]), (80, "HTTP", []), (110, "POP3", ["pop"]),
          (123, "NTP", []), (143, "IMAP", []), (161, "SNMP", []), (443, "HTTPS", ["http over tls"]), (3389, "RDP", ["remote desktop"]), (69, "TFTP", [])]


@tpl(5, "Well-known ports", "Basic")
def c5_port(r):
    p, a, acc = r.choice(_PORTS)
    q = f"Which service normally listens on well-known port {p}?"
    return out(q, [f"Port {p} is registered to {a}"], a, None, "", 0, accept=acc)


_WS = [("show only DNS traffic", "dns", []), ("show only ARP packets", "arp", []), ("show only HTTP traffic on TCP port 80", "tcp.port == 80", ["http", "tcp.port==80"]),
       ("show packets whose source IPv4 address is 192.168.1.10", "ip.src == 192.168.1.10", []), ("show traffic to or from host 10.0.0.5", "ip.addr == 10.0.0.5", []),
       ("show only ICMP echo requests", "icmp.type == 8", []), ("show only TCP SYN segments (SYN flag set)", "tcp.flags.syn == 1", []),
       ("show TCP retransmissions flagged by the analysis engine", "tcp.analysis.retransmission", []), ("show only UDP traffic", "udp", []),
       ("show only DHCP traffic", "dhcp", ["bootp"])]


@tpl(5, "Wireshark display filters", "Basic")
def c5_ws(r):
    d, a, acc = r.choice(_WS)
    q = f"Write the Wireshark display filter that will {d}."
    return out(q, [f"Display filter: {a}  (display filters are case-sensitive for field names and use ==, &&, ||)"], a, None, "", 0, accept=acc)


@tpl(5, "Header overhead with VLAN/IPv6", "Intermediate")
def c5_v6(r):
    D = r.choice([200, 512, 1000, 1200])
    tag = r.choice([0, 4])
    tot = D + 8 + 40 + 14 + tag + 4
    eff = D / tot * 100
    q = (f"A UDP datagram carries {D} bytes of data in an IPv6 packet (40-byte header) inside an Ethernet frame (14-byte header, 4-byte FCS"
         f"{', plus a 4-byte 802.1Q VLAN tag' if tag else ''}). UDP header = 8 bytes. What percentage of the frame is application data?")
    steps = [f"Frame = {D} + 8 + 40 + 14 + {tag} + 4 = {tot} bytes", f"Efficiency = {D}/{tot} = {fmt(eff)} %"]
    return out(q, steps, f"{fmt(eff)} %", eff, "%")


@tpl(5, "HTTP fetch time: persistent vs non-persistent", "Intermediate")
def c5_http(r):
    n, rtt, L, R = r.choice([2, 3, 5, 8, 10]), r.choice([20, 50, 100, 200]), r.choice([10, 50, 100, 500]), r.choice([1, 2, 10, 100])
    T = (L * 1e3 * 8) / (R * 1e6) * 1e3   # ms per object
    nonp = 2 * n * rtt + n * T
    pers = (n + 1) * rtt + n * T
    q = (f"A page has {n} objects of {L} kB each (1 kB = 1000 bytes) fetched over a {R} Mbit/s link with RTT {rtt} ms. Opening a TCP connection costs 1 RTT and each request/response costs 1 RTT "
         f"plus transmission time. Ignoring all other delays, how long (ms) does a NON-persistent HTTP/1.0 client (one new connection per object, no parallelism) take?")
    steps = [f"Per-object transmission time T = {L}x8000 / {R}x10^6 = {fmt(T)} ms", f"Non-persistent: n x (2 RTT + T) = {n} x (2x{rtt} + {fmt(T)}) = {fmt(nonp)} ms",
             f"Persistent (no pipelining): 2 RTT + nT + (n-1) RTT = {fmt(pers)} ms -> saves {fmt(nonp - pers)} ms"]
    return out(q, steps, f"{fmt(nonp)} ms", nonp, "ms")
