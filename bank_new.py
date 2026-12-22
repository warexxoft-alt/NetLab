"""
Problem templates added by the reconciliation with the CPE451 Complete Teaching Package (31 Oct 2026).
Written directly against the NEW chapter numbering. Each follows a topic, dataset or stated item of that package
(e.g. 'ch08_frames.csv' switch learning, 'ch10_edges.csv' routing graph, UG13.3 length prefix, PG7.5 time break-even).
"""
import heapq
import ipaddress
import math
import statistics

from bank_core import fmt, out, tpl

# =========================================================================== Chapter 1
@tpl(1, "Heterogeneous sensor aggregation with margin", "Intermediate")
def n1_sensor(r):
    K, pay, per = r.choice([20, 25, 30, 40]), r.choice([90, 100, 120, 240]), r.choice([0.5, 1, 2])
    oh = 48
    p_rate, o_rate = K * pay * 8 / per, K * (pay + oh) * 8 / per
    m = 1.25 * o_rate
    q = (f"{K} sensors each send {pay} payload bytes plus {oh} overhead bytes every {per} s. Find the average offered rate including overhead, then add a 25 % capacity margin. "
         f"Give the margined rate in kbit/s.")
    steps = [f"Payload rate = {K} x {pay} x 8 / {per} = {fmt(p_rate)} bit/s", f"Offered rate = {K} x ({pay}+{oh}) x 8 / {per} = {fmt(o_rate)} bit/s", f"With 25 % margin = {fmt(m)} bit/s = {fmt(m / 1e3)} kbit/s",
             "These are average rates; simultaneous bursts and physical-layer overhead need separate treatment."]
    return out(q, steps, f"{fmt(m / 1e3)} kbit/s", m / 1e3, "kbit/s")


@tpl(1, "Burst buffering (fluid model)", "Advanced")
def n1_burst(r):
    rin, rs, d, ra = r.choice([12, 15, 20]), r.choice([6, 9, 10]), r.choice([40, 80, 100]), r.choice([2, 3, 4])
    back = (rin - rs) * 1e6 * d / 1e3
    drain = back / ((rs - ra) * 1e6) * 1e3
    q = (f"A {rin} Mbit/s burst meets a {rs} Mbit/s service rate for {d} ms (queue initially empty, fluid approximation). Afterwards the arrival rate falls to {ra} Mbit/s while the service stays at {rs} Mbit/s. "
         f"How many ms does the backlog take to drain?")
    steps = [f"Backlog = ({rin} - {rs}) Mbit/s x {d} ms = {fmt(back)} bits = {fmt(back / 8)} bytes", f"Net drain rate = {rs} - {ra} = {rs - ra} Mbit/s", f"Drain time = {fmt(back)} / {(rs - ra) * 1e6:.0f} = {fmt(drain)} ms"]
    return out(q, steps, f"{fmt(drain)} ms", drain, "ms")


# =========================================================================== Chapter 2
@tpl(2, "Which bound is binding: Nyquist or Shannon", "Intermediate")
def n2_binding(r):
    B, db, M = r.choice([3000, 3100, 1000000, 5000000]), r.choice([3, 10, 20, 30]), r.choice([4, 16, 64, 256])
    ny, sh = 2 * B * math.log2(M), B * math.log2(1 + 10 ** (db / 10))
    use = min(ny, sh)
    q = (f"A channel of {B} Hz has SNR {db} dB. A modem proposal uses {M} signal states. The usable rate bound is the smaller of the noiseless (Nyquist) rate for {M} states and the AWGN Shannon capacity. "
         f"What is that bound in kbit/s?")
    steps = [f"Nyquist = 2 B log2(M) = 2 x {B} x {fmt(math.log2(M))} = {fmt(ny)} bit/s", f"Shannon = B log2(1+SNR) = {B} x log2({fmt(1 + 10 ** (db / 10))}) = {fmt(sh)} bit/s",
             f"Smaller = {fmt(use)} bit/s -> the {'Nyquist (state-count)' if ny < sh else 'Shannon (noise)'} limit is binding"]
    return out(q, steps, f"{fmt(use / 1e3)} kbit/s", use / 1e3, "kbit/s")


# =========================================================================== Chapter 3
_UART = [("8N1", 8, 1, 0, 1), ("8E1", 8, 1, 1, 1), ("7E1", 7, 1, 1, 1), ("8N2", 8, 1, 0, 2), ("8E2", 8, 1, 1, 2)]


@tpl(3, "UART goodput with an idle gap", "Intermediate")
def n3_uart(r):
    name, d, st, pa, sp = r.choice(_UART)
    baud, idle = r.choice([9600, 19200, 115200]), r.choice([0, 20, 100, 500])
    bits = d + st + pa + sp
    t = bits / baud + idle * 1e-6
    g = d / t
    q = (f"A UART uses {name} framing at {baud} baud, with an extra idle gap of {idle} us after every character. Find the payload (data-bit) rate in bit/s.")
    steps = [f"Line bits per character = {st}+{d}+{pa}+{sp} = {bits}", f"Character time = {bits}/{baud} + {idle} us = {fmt(t * 1e6)} us", f"Payload rate = {d} bits / {fmt(t * 1e6)} us = {fmt(g)} bit/s"]
    return out(q, steps, f"{fmt(g)} bit/s", g, "bit/s")


@tpl(3, "Stop-and-wait with a slower ACK path", "Advanced")
def n3_swack(r):
    F, R, D, Rack = r.choice([500, 1000, 1500]), r.choice([1, 2, 10]), r.choice([8, 16, 32]), r.choice([0.5, 1, 2])
    T, ack = F * 8 / (R * 1e6) * 1e3, 20 * 8 / (Rack * 1e6) * 1e3        # ms
    cyc = T + ack + D
    U = T / cyc
    W = math.ceil(cyc / T)
    q = (f"{F}-byte frames are sent at {R} Mbit/s; the round-trip delay excluding frame and ACK transmission is D = {D} ms; a 20-byte ACK is sent at {Rack} Mbit/s. "
         f"Find the stop-and-wait utilisation in percent. (The solution also gives the window needed to fill the cycle.)")
    steps = [f"Frame time T = {fmt(T)} ms; ACK time = {fmt(ack)} ms", f"Cycle = T + ACK + D = {fmt(cyc)} ms", f"U = T/cycle = {fmt(U * 100)} %", f"Ideal integer window = ceil({fmt(cyc)}/{fmt(T)}) = {W}"]
    return out(q, steps, f"{fmt(U * 100)} %", U * 100, "%")


# =========================================================================== Chapter 4
_HOP = [("the source MAC address", True), ("the destination MAC address", True), ("the source IPv4 address (no NAT)", False), ("the destination IPv4 address (no NAT)", False),
        ("the IPv4 TTL field", True), ("the IPv4 header checksum", True), ("the TCP source port (no NAT)", False), ("the IPv6 Hop Limit", True), ("the Ethernet FCS", True)]


@tpl(4, "What changes at a routed Ethernet hop", "Basic")
def n4_hop(r):
    d, ch = r.choice(_HOP)
    q = f"A router forwards an ordinary (non-NAT, non-tunnel) packet from one Ethernet segment to the next. Does {d} change at that hop? Answer yes or no."
    why = "the link-layer frame is rebuilt for each hop; TTL/Hop Limit decreases and the IPv4 checksum is recomputed" if ch else "ordinary forwarding keeps endpoint addresses and transport ports"
    return out(q, [f"{'yes' if ch else 'no'}: {why}"], "yes" if ch else "no", None, "", 0, accept=["y"] if ch else ["n"])


_DEMUX = [("EtherType 0x0800", "IPv4"), ("EtherType 0x86DD", "IPv6"), ("EtherType 0x0806", "ARP"), ("IPv4 protocol number 6", "TCP"), ("IPv4 protocol number 17", "UDP"),
          ("IPv4 protocol number 1", "ICMP"), ("IPv6 next header 58", "ICMPv6"), ("IPv6 next header 6", "TCP")]


@tpl(4, "Demultiplexing fields", "Basic")
def n4_demux(r):
    f, a = r.choice(_DEMUX)
    q = f"Which protocol does {f} identify as the next layer's payload?"
    return out(q, [f"{f} -> {a}"], a, None, "", 0)


# =========================================================================== Chapter 5
@tpl(5, "Flight size needed to fill a path", "Intermediate")
def n5_flight(r):
    rate, rtt = r.choice([50, 100, 250, 1000]), r.choice([10, 20, 40, 80, 200])
    W = rate * 1e6 * rtt / 1e3 / 8
    q = f"What flight size (bytes in flight) is needed to sustain {rate} Mbit/s over a path with {rtt} ms RTT, assuming no loss and a full pipe?"
    return out(q, [f"W = rate x RTT / 8 = {rate}x10^6 x {rtt}x10^-3 / 8 = {fmt(W)} bytes", "A configured receive window is not the same as actual congestion-limited flight."], f"{fmt(W)} bytes", W, "bytes")


@tpl(5, "RTO after the first two RTT samples", "Advanced")
def n5_rto2(r):
    R1, R2, G = r.choice([60, 80, 100, 150]), r.choice([40, 90, 120, 200, 400]), r.choice([1, 10])
    s, v = R1, R1 / 2
    v2 = 0.75 * v + 0.25 * abs(s - R2)
    s2 = 0.875 * s + 0.125 * R2
    raw = s2 + max(G, 4 * v2)
    q = (f"RFC 6298 estimator, alpha = 1/8, beta = 1/4, K = 4, granularity G = {G} ms. The first sample R1 = {R1} ms initialises SRTT = R1 and RTTVAR = R1/2. A second sample R2 = {R2} ms arrives. "
         f"What is the RAW RTO (before the 1-second lower bound) after the second sample, in ms?")
    steps = [f"After sample 1: SRTT = {R1}, RTTVAR = {fmt(v)}, raw RTO = {fmt(s + max(G, 4 * v))} ms", f"RTTVAR' = 0.75x{fmt(v)} + 0.25x|{R1}-{R2}| = {fmt(v2)} (old SRTT used)", f"SRTT' = 0.875x{R1} + 0.125x{R2} = {fmt(s2)}", f"Raw RTO = {fmt(s2)} + max({G}, {fmt(4 * v2)}) = {fmt(raw)} ms"]
    return out(q, steps, f"{fmt(raw)} ms", raw, "ms")


# =========================================================================== Chapter 6
@tpl(6, "ARQ delivery within k attempts", "Intermediate")
def n6_arqk(r):
    s, k = r.choice([0.5, 0.7, 0.8, 0.9, 0.95]), r.choice([2, 3, 4, 5])
    P = 1 - (1 - s) ** k
    q = f"Each ARQ attempt succeeds independently with probability {s}. What is the probability that a frame is delivered within {k} attempts?"
    steps = [f"P(all {k} fail) = (1-{s})^{k} = {fmt((1 - s) ** k, 6)}", f"P(delivered) = 1 - {fmt((1 - s) ** k, 6)} = {fmt(P, 6)}", f"Expected attempts without a retry limit = 1/s = {fmt(1 / s)}",
             "Valid only for independent, identical attempts; burst noise breaks the model."]
    return out(q, steps, fmt(P, 6), P, "", 0.005)


@tpl(6, "Stop-and-wait goodput with different success and failure cycles", "Advanced")
def n6_swgood(r):
    P, s, Ts = r.choice([4000, 8000, 12000]), r.choice([0.8, 0.9, 0.95]), r.choice([0.01, 0.02, 0.04])
    Tf = Ts + r.choice([0.02, 0.03, 0.06])
    et = Ts + (1 - s) / s * Tf
    G = P / et
    q = (f"A stop-and-wait sender delivers P = {P} payload bits per success. Each attempt succeeds independently with s = {s}. A successful cycle lasts T_s = {Ts} s, a failed cycle T_f = {Tf:g} s. "
         f"Find the goodput in kbit/s.")
    steps = [f"Expected failures before success = (1-s)/s = {fmt((1 - s) / s, 5)}", f"Expected time = T_s + ((1-s)/s) T_f = {fmt(et, 6)} s", f"G = P / E[time] = {fmt(G)} bit/s = {fmt(G / 1e3)} kbit/s"]
    return out(q, steps, f"{fmt(G / 1e3)} kbit/s", G / 1e3, "kbit/s")


@tpl(6, "Block code parameters", "Basic")
def n6_block(r):
    n, k, d = r.choice([(7, 4, 3), (15, 11, 3), (31, 26, 3), (8, 4, 4), (23, 12, 7), (6, 3, 3), (63, 57, 3)])
    q = f"A linear block code has n = {n}, k = {k} and minimum distance {d}. What is its code rate k/n (decimal)? (The solution also gives its detection/correction guarantees.)"
    steps = [f"Rate = {k}/{n} = {fmt(k / n, 5)}", f"Guaranteed detection of up to d-1 = {d - 1} errors; guaranteed correction of up to floor((d-1)/2) = {(d - 1) // 2} errors (correction and maximum detection are not obtained simultaneously)"]
    return out(q, steps, fmt(k / n, 5), k / n, "", 0.005)


@tpl(6, "Maximum ARQ window from sequence bits", "Basic")
def n6_seqwin(r):
    k, proto = r.choice([3, 4, 5, 6, 8]), r.choice(["Go-Back-N", "Selective Repeat (symmetric windows)"])
    w = 2 ** k - 1 if proto == "Go-Back-N" else 2 ** (k - 1)
    q = f"A {k}-bit sequence-number field is used. What is the maximum window size for {proto}?"
    steps = [f"Go-Back-N: 2^{k} - 1 = {2 ** k - 1}; Selective Repeat: 2^({k}-1) = {2 ** (k - 1)}", f"{proto}: {w}"]
    return out(q, steps, str(w), w, "frames", 0)


# =========================================================================== Chapter 7
@tpl(7, "Smallest message that compression shortens (strict integer)", "Intermediate")
def n7_be(r):
    H, b, l = r.choice([200, 300, 400, 600]), 8, r.choice([4, 4.5, 5, 5.5, 6])
    n = int(H / (b - l)) + 1
    q = f"A coder has a {H}-bit header, raw symbols of {b} bits and encoded symbols averaging {l} bits. What is the smallest number of symbols for which the compressed message (header included) is strictly shorter than raw?"
    steps = [f"Need {l}n + {H} < {b}n  ->  n > {H}/({b}-{l}) = {fmt(H / (b - l), 5)}", f"Smallest integer = floor({fmt(H / (b - l), 5)}) + 1 = {n}  (when the quotient is an integer the boundary itself is NOT shorter)"]
    return out(q, steps, str(n), n, "symbols", 0)


@tpl(7, "Compression speed break-even (serial model)", "Advanced")
def n7_time(r):
    S, f, tc = r.choice([20, 40, 100]), r.choice([0.4, 0.5, 0.6, 0.75]), r.choice([0.1, 0.2, 0.5])
    thr = (1 - f) * S / tc
    q = (f"An object of {S} Mbit compresses to a fraction f = {f} of its size, and coding takes {tc} s in total (compress first, then send, serial processing, no other overhead). "
         f"Below what link rate (Mbit/s) is compress-then-send faster than sending the raw object?")
    steps = [f"Raw time = S/R; compressed time = t_c + fS/R", f"Compressing wins when S/R > t_c + fS/R  ->  R < (1-f)S/t_c", f"Threshold = {fmt(1 - f, 3)} x {S} / {tc} = {fmt(thr)} Mbit/s"]
    return out(q, steps, f"{fmt(thr)} Mbit/s", thr, "Mbit/s")


# =========================================================================== Chapter 8
@tpl(8, "VLAN-scoped switch learning replay", "Intermediate")
def n8_learn(r):
    port = dict(zip("ABCDE", r.sample([1, 2, 3, 4, 5, 6], 5)))
    vl = {"A": 10, "B": 10, "C": 10, "D": 20, "E": 20}
    ev = []
    for _ in range(8):
        v = r.choice([10, 20])
        a, b = r.sample([s for s in "ABCDE" if vl[s] == v], 2)
        ev.append((v, a, b))
    tbl, acts = {}, []
    for i, (v, a, b) in enumerate(ev, 1):
        tbl[(v, a)] = port[a]
        t = tbl.get((v, b))
        acts.append("flood" if t is None else "filter" if t == port[a] else f"forward to port {t}")
    nfl = acts.count("flood")
    q = (f"A switch starts with an empty MAC table that is scoped per VLAN. Hosts attach as {', '.join(f'{s}: port {p}, VLAN {vl[s]}' for s, p in port.items())}. Frames (VLAN, source -> destination) arrive in order: "
         + "; ".join(f"{i}) {v}, {a}->{b}" for i, (v, a, b) in enumerate(ev, 1)) + ". The switch learns the source on ingress, then floods unknown destinations. How many frames are flooded?")
    steps = [f"{i}) VLAN {v} {a}->{b}: {x}" for i, ((v, a, b), x) in enumerate(zip(ev, acts), 1)] + [f"Flooded frames = {nfl}"]
    return out(q, steps, str(nfl), nfl, "frames", 0)


@tpl(8, "Ethernet efficiency with minimum-payload padding", "Intermediate")
def n8_pad(r):
    P = r.choice([1, 10, 26, 46, 100, 500, 1500])
    eff = P / (max(P, 46) + 18 + 8 + 12) * 100
    q = (f"Untagged Ethernet carries {P} bytes of useful payload; payloads below 46 bytes are padded to 46. Each frame adds 18 bytes header+FCS, 8 bytes preamble/SFD and a 12 byte-time gap. "
         f"What percentage of wire time carries useful payload?")
    steps = [f"Data field = max({P}, 46) = {max(P, 46)} bytes", f"Wire bytes = {max(P, 46)} + 18 + 8 + 12 = {max(P, 46) + 38}", f"Efficiency = {P}/{max(P, 46) + 38} = {fmt(eff)} %  (padding bytes are not useful payload)"]
    return out(q, steps, f"{fmt(eff)} %", eff, "%")


# =========================================================================== Chapter 10
def _graph(r, n=5):
    nodes = [f"R{i}" for i in range(1, n + 1)]
    edges = {}
    for a, b in zip(nodes, nodes[1:]):
        edges[(a, b)] = r.randint(1, 9)
    for _ in range(r.randint(2, 3)):
        a, b = sorted(r.sample(nodes, 2))
        edges.setdefault((a, b), r.randint(1, 9))
    return nodes, edges


def _adj(nodes, edges):
    adj = {x: {} for x in nodes}
    for (a, b), c in edges.items():
        adj[a][b] = c
        adj[b][a] = c
    return adj


@tpl(10, "Least-cost path (Dijkstra model)", "Intermediate")
def n10_dijk(r):
    nodes, edges = _graph(r)
    adj = _adj(nodes, edges)
    dist = {x: math.inf for x in nodes}
    dist["R1"] = 0
    pq, order = [(0, "R1")], []
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        order.append((u, d))
        for v, c in adj[u].items():
            if d + c < dist[v]:
                dist[v] = d + c
                heapq.heappush(pq, (d + c, v))
    tgt = nodes[-1]
    q = (f"Undirected link costs: {', '.join(f'{a}-{b}={c}' for (a, b), c in sorted(edges.items()))}. What is the least cost from R1 to {tgt}? (Graph model of a link-state computation, not an OSPF validation.)")
    steps = ["Settle order (node, cost): " + ", ".join(f"{u}:{d}" for u, d in order), f"Least cost R1 -> {tgt} = {dist[tgt]}"]
    return out(q, steps, str(dist[tgt]), dist[tgt], "", 0)


@tpl(10, "Synchronous distance-vector rounds to converge", "Advanced")
def n10_dv(r):
    nodes, edges = _graph(r, r.choice([4, 5, 6]))
    adj = _adj(nodes, edges)
    ds = {n: {t: (0 if n == t else math.inf) for t in nodes} for n in nodes}
    rounds = 0
    while True:
        new = {n: {t: min([ds[n][t]] + [c + ds[v][t] for v, c in adj[n].items()]) for t in nodes} for n in nodes}
        if new == ds:
            break
        ds, rounds = new, rounds + 1
    q = (f"Link costs: {', '.join(f'{a}-{b}={c}' for (a, b), c in sorted(edges.items()))}. Each router starts knowing only itself (cost 0) and in every synchronous round recomputes each distance as "
         f"min over neighbours of (link cost + neighbour's previous distance). How many rounds change at least one table entry before the tables stop changing? (A graph model, not measured RIP time.)")
    steps = [f"After r rounds every entry equals the cheapest path using at most r links", f"The last round that changes any entry is the largest number of links on the preferred paths: {rounds}", f"Round {rounds + 1} changes nothing -> converged"]
    return out(q, steps, str(rounds), rounds, "rounds", 0)


@tpl(10, "Valid static-route next hop", "Basic")
def n10_nexthop(r):
    third = r.randint(1, 200)
    own, peer = f"10.0.{third}.1", f"10.0.{third}.2"
    kind, nh = r.choice([("peer", peer), ("own", own), ("outside", f"10.0.{third + 1}.2"), ("network", f"10.0.{third}.0"), ("broadcast", f"10.0.{third}.3")])
    ok = kind == "peer"
    q = (f"Router interface G0/1 is {own}/30. Is {nh} a valid next hop for a static route out of that interface? (It must be a usable host address inside the connected subnet and not the router's own address.) Answer yes or no.")
    steps = [f"Connected subnet = {ipaddress.ip_interface(own + '/30').network}; usable hosts .1 and .2", f"{nh}: {kind} -> {'valid' if ok else 'invalid'}"]
    return out(q, steps, "yes" if ok else "no", None, "", 0, accept=["y"] if ok else ["n"])


@tpl(10, "OSPF-style cost from bandwidth", "Intermediate")
def n10_ospf(r):
    ref = r.choice([100, 1000])
    bws = [r.choice([10, 20, 50, 100, 1000]) for _ in range(3)]
    direct = r.choice([10, 20, 50, 100])
    cost = lambda bw: max(1, ref // bw)
    c3, cd = sum(cost(b) for b in bws), cost(direct)
    ans = "three-link" if c3 < cd else "direct" if cd < c3 else "equal"
    q = (f"Link cost = max(1, {ref} Mbit/s reference bandwidth // link bandwidth) (integer division). A three-link path has links of {bws} Mbit/s; a direct link is {direct} Mbit/s. "
         f"Which path is preferred: 'three-link', 'direct' or 'equal' (tie)?")
    steps = [f"Three-link costs = {[cost(b) for b in bws]} -> total {c3}", f"Direct cost = {cd}", f"Preferred: {ans}. (Real devices may differ in rounding and reference-bandwidth configuration.)"]
    return out(q, steps, ans, None, "", 0, accept=["tie"] if ans == "equal" else [])


@tpl(10, "RIP metric reachability", "Basic")
def n10_rip(r):
    m = r.randint(1, 20)
    ok = m <= 15
    q = f"A RIP router receives a route advertised with metric {m}. Is the destination usable (reachable) under RIP? Answer yes or no."
    return out(q, [f"RIP counts hops; 16 means unreachable. {m} {'<=' if ok else '>='} {15 if ok else 16} -> {'yes' if ok else 'no'}"], "yes" if ok else "no", None, "", 0, accept=["y"] if ok else ["n"])


@tpl(10, "Static routes needed for a router chain", "Basic")
def n10_static(r):
    n = r.randint(3, 9)
    q = (f"{n} routers R1..R{n} are chained by point-to-point links; each router has one directly connected LAN. Using only static routes to every LAN that is not directly connected, "
         f"how many static routes are needed in total across all routers?")
    return out(q, [f"Each router needs a route to the other {n - 1} LANs: {n} x {n - 1} = {n * (n - 1)}", "A default route at the end routers or route summarisation can reduce this."], str(n * (n - 1)), n * (n - 1), "routes", 0)


@tpl(10, "DHCP pool size after exclusions", "Basic")
def n10_pool(r):
    a, b = r.choice([(1, 20), (1, 10), (1, 30), (1, 50)])
    fixed, c = r.choice([2, 4, 6]), r.choice([100, 200, 250])
    pool = 254 - (b - a + 1) - fixed
    q = (f"A DHCPv4 pool covers 192.168.10.0/24 with the range .{a}-.{b} excluded and {fixed} further addresses statically assigned. How many addresses can the DHCP server hand out? "
         f"(If {c} clients ask at once, the solution also says how many go unserved.)")
    return out(q, [f"/24 has 254 usable hosts", f"Pool = 254 - {b - a + 1} excluded - {fixed} static = {pool}", f"With {c} clients: unserved = {max(0, c - pool)}"], str(pool), pool, "addresses", 0)


# =========================================================================== Chapter 11
@tpl(11, "Connection pool sizing", "Intermediate")
def n11_pool(r):
    lam, w, head = r.choice([50, 100, 200, 400]), r.choice([20, 50, 120, 250]), r.choice([0.2, 0.25, 0.5])
    n = math.ceil(lam * w / 1000 * (1 + head))
    q = (f"A server handles {lam} requests/s and each request holds a database connection for {w} ms on average. By Little's law, how many pooled connections give {int(head * 100)} % headroom? (Round up.)")
    return out(q, [f"Mean busy connections = {lam} x {w}/1000 = {fmt(lam * w / 1000)}", f"With headroom x{1 + head} = {fmt(lam * w / 1000 * (1 + head))} -> {n}"], str(n), n, "connections", 0)


# =========================================================================== Chapter 12
@tpl(12, "Shared-storage utilisation", "Intermediate")
def n12_storage(r):
    while True:
        d, lam = r.choice([0.004, 0.008, 0.0125, 0.02]), r.choice([20, 50, 60, 100])
        if lam * d < 1:
            break
    rho = lam * d
    q = f"A shared file store needs {d} s of storage service per request and receives {lam} requests/s. What is the utilisation of that single resource? (Give a decimal; 1.0 means saturated.)"
    return out(q, [f"Service rate mu = 1/{d} = {fmt(1 / d)} /s", f"rho = lambda/mu = {lam} x {d} = {fmt(rho)}", "Adding network bandwidth alone does not remove the storage demand."], fmt(rho), rho, "", 0.005)


@tpl(12, "Users who can write a shared file", "Intermediate")
def n12_writers(r):
    mode = r.choice([0o640, 0o660, 0o620, 0o664, 0o600, 0o060, 0o606])
    users = {"alice": ["staff"], "bob": ["staff", "dev"], "carol": ["dev"], "dave": [], "erin": ["staff"]}
    owner, grp = "alice", "staff"
    can, lines = [], []
    for u, g in users.items():
        cls = "owner" if u == owner else "group" if grp in g else "others"
        bits = {"owner": mode >> 6, "group": mode >> 3, "others": mode}[cls] & 7
        ok = bool(bits & 2)
        lines.append(f"{u}: {cls} -> {'write' if ok else 'no write'}")
        if ok:
            can.append(u)
    q = (f"A file has owner alice, group staff and mode {mode:03o}. Users and groups: " + "; ".join(f"{u} in {g or 'none'}" for u, g in users.items()) +
         ". Unix applies only the first matching class (owner, then group, then others). How many users can write the file?")
    return out(q, lines + [f"Writers = {len(can)}"], str(len(can)), len(can), "users", 0)


# =========================================================================== Chapter 13
@tpl(13, "Length-prefix framing (big-endian)", "Basic")
def n13_prefix(r):
    L = r.choice([1, 255, 258, 1000, 4096, 65535, 70000, 1048576])
    h = f"{L:08X}"
    sp = " ".join(h[i:i + 2] for i in range(0, 8, 2))
    if r.random() < 0.5:
        q = f"Write the four-byte big-endian length prefix for a {L}-byte payload as hexadecimal bytes separated by spaces."
        steps = [f"{L} = 0x{h.lstrip('0') or '0'}", f"Pad to four bytes: {sp}", "Validate the received length against the application limit before allocating memory."]
        return out(q, steps, sp, None, "", 0, accept=[h, "0x" + h])
    q = f"A four-byte big-endian length prefix reads {sp} (hex). What payload length does it announce?"
    return out(q, [f"Weighted sum = {' + '.join(f'{int(sp.split()[i], 16)}x256^{3 - i}' for i in range(4))} = {L}"], str(L), L, "bytes", 0)


@tpl(13, "Records completed in a byte stream", "Intermediate")
def n13_stream(r):
    lens = [r.choice([5, 10, 12, 20, 30, 40]) for _ in range(r.randint(4, 6))]
    total = sum(4 + x for x in lens)
    X = r.randint(total // 3, total - 3)
    pos, done = 0, 0
    for x in lens:
        if pos + 4 + x <= X:
            pos += 4 + x
            done += 1
        else:
            break
    q = (f"A TCP byte stream carries length-prefixed records (4-byte prefix + payload) with payload lengths {lens}. A receiver has read exactly the first {X} bytes of the stream. "
         f"How many records are completely available?")
    steps = [f"Record sizes on the wire = {[4 + x for x in lens]} (total {total})", f"Cumulative ends: {[sum(4 + x for x in lens[:i + 1]) for i in range(len(lens))]}", f"Records ending at or before byte {X}: {done}"]
    return out(q, steps, str(done), done, "records", 0)


# =========================================================================== Chapter 14
@tpl(14, "RPO / RTO event check", "Intermediate")
def n14_events(r):
    rpo, rto = r.choice([30, 60]), r.choice([90, 120])
    ev = [(r.choice([15, 30, 60, 90, 120]), r.choice([40, 60, 100, 110, 150])) for _ in range(4)]
    bad = [i + 1 for i, (a, d) in enumerate(ev) if a > rpo or d > rto]
    q = (f"Targets: RPO {rpo} min, RTO {rto} min. Four recovery events give (backup age, restore duration) in minutes: {ev}. A target is met when the value is not greater than it. "
         f"How many events miss at least one target?")
    steps = [f"Event {i + 1}: age {a} {'> RPO' if a > rpo else 'ok'}, restore {d} {'> RTO' if d > rto else 'ok'}" for i, (a, d) in enumerate(ev)] + [f"Events failing at least one target: {len(bad)}"]
    return out(q, steps, str(len(bad)), len(bad), "events", 0)


@tpl(14, "Mean data-loss exposure of periodic backups", "Basic")
def n14_exposure(r):
    D = r.choice([1, 4, 6, 12, 24])
    q = f"Backups run every {D} h and a failure strikes at a uniformly random time. What is the mean data-loss exposure (age of the newest backup) in hours? (The worst case approaches {D} h.)"
    return out(q, [f"E[age] = (1/{D}) integral_0^{D} u du = {D}/2 = {fmt(D / 2)} h", "Excludes failed backups and any recoverable logs."], f"{fmt(D / 2)} h", D / 2, "h")


@tpl(14, "Dual-stack policy gap", "Intermediate")
def n14_gap(r):
    v6 = r.random() < 0.5
    flows = r.sample([(4, 10, 30), (6, 10, 30), (4, 10, 20), (6, 10, 20), (4, 20, 30), (6, 20, 30)], 4)
    deny = lambda f: f[1] == 10 and f[2] == 30 and (f[0] == 4 or v6)
    ok = [f for f in flows if not deny(f)]
    q = (f"A policy intends to block students (VLAN 10) from management (VLAN 30). An IPv4 access list does this. {'An equivalent IPv6 list is also attached' if v6 else 'No IPv6 list is attached'}. "
         f"Flows (IP version, source VLAN, destination VLAN): {flows}. How many flows are permitted?")
    steps = [f"IPv{f[0]} VLAN {f[1]}->{f[2]}: {'denied' if deny(f) else 'permitted'}" for f in flows] + [f"Permitted = {len(ok)}", "An IPv4-only filter does not constrain IPv6 (and ND must still be allowed)."]
    return out(q, steps, str(len(ok)), len(ok), "flows", 0)


# =========================================================================== Chapter 15
_T975 = {1: 12.7062, 2: 4.3027, 3: 3.1824, 4: 2.776445, 5: 2.5706, 6: 2.4469, 7: 2.3646}


@tpl(15, "Paired-difference confidence interval", "Advanced")
def n15_ci(r):
    n = r.randint(4, 6)
    d = [r.choice([1, 2, 3, 4, -1, 0, 5]) for _ in range(n)]
    while len(set(d)) < 2:
        d = [r.choice([1, 2, 3, 4, -1, 0, 5]) for _ in range(n)]
    m, s = statistics.mean(d), statistics.stdev(d)
    se = s / math.sqrt(n)
    t = _T975[n - 1]
    hw = t * se
    q = (f"Paired improvements (Mbit/s) from {n} trials are {d}. Using t(0.975, {n - 1}) = {t}, what is the half-width of the 95 % confidence interval for the mean improvement?")
    steps = [f"mean = {fmt(m)}, sample SD = {fmt(s, 5)}", f"SE = s/sqrt(n) = {fmt(se, 5)}", f"half-width = {t} x {fmt(se, 5)} = {fmt(hw, 5)}", f"Interval = [{fmt(m - hw, 5)}, {fmt(m + hw, 5)}]; assumes independent, roughly normal differences (synthetic data)"]
    return out(q, steps, fmt(hw, 5), hw, "Mbit/s", 0.01)


@tpl(15, "Goodput and missing fraction", "Basic")
def n15_goodput(r):
    MB, sec, sent = r.choice([10, 25, 50, 100]), r.choice([2, 4, 5, 10]), r.choice([1000, 2000, 5000])
    got = sent - r.choice([10, 20, 60, 100])
    g = MB * 8 / sec
    q = (f"A {MB} MB (decimal) payload transfers in {sec} s; separately a probe test sends {sent} datagrams and receives {got} unique ones. What is the payload goodput in Mbit/s? "
         f"(The solution also gives the missing fraction.)")
    return out(q, [f"Goodput = {MB}x8/{sec} = {fmt(g)} Mbit/s", f"Missing = ({sent}-{got})/{sent} = {fmt((sent - got) / sent * 100)} % (a separate denominator; not automatically application data loss)"], f"{fmt(g)} Mbit/s", g, "Mbit/s")


@tpl(15, "Sample standard deviation of trials", "Basic")
def n15_sd(r):
    xs = [r.choice([8, 10, 12, 14, 18, 19, 20, 21, 22, 30]) for _ in range(r.randint(3, 6))]
    while len(set(xs)) < 2:
        xs = [r.choice([8, 10, 12, 14, 18, 19, 20, 21, 22, 30]) for _ in range(r.randint(3, 6))]
    m, s = statistics.mean(xs), statistics.stdev(xs)
    q = f"Trial results are {xs}. Find the mean and the sample standard deviation (n-1 denominator); give the standard deviation."
    return out(q, [f"mean = {fmt(m)}", f"sum of squared deviations = {fmt(sum((x - m) ** 2 for x in xs))}", f"s = sqrt(SS/(n-1)) = {fmt(s, 5)}"], fmt(s, 5), s, "", 0.01)
