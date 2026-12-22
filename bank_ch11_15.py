"""Problem templates - Chapters 11 to 15."""
import ipaddress
import math
import statistics

from bank_core import PROP_SPEED, fmt, out, tpl

# =========================================================================== CHAPTER 11
def _sym(mode: int) -> str:
    return "".join(("r" if d & 4 else "-") + ("w" if d & 2 else "-") + ("x" if d & 1 else "-") for d in ((mode >> 6) & 7, (mode >> 3) & 7, mode & 7))


@tpl(11, "Unix permission notation", "Basic")
def c11_perm(r):
    mode = r.choice([0o755, 0o644, 0o640, 0o600, 0o750, 0o700, 0o664, 0o777, 0o444, 0o555, 0o754, 0o711])
    if r.random() < 0.5:
        q = f"Give the symbolic form (nine characters such as rwxr-xr-x) of the Unix mode {mode:03o}."
        return out(q, [f"{mode:03o}: owner {mode >> 6 & 7} = {_sym(mode)[:3]}, group {mode >> 3 & 7} = {_sym(mode)[3:6]}, others {mode & 7} = {_sym(mode)[6:]}"], _sym(mode), None, "", 0)
    q = f"Give the three-digit octal mode for the permissions {_sym(mode)} (r=4, w=2, x=1)."
    return out(q, [f"Add r=4, w=2, x=1 per class: {_sym(mode)[:3]}={mode >> 6 & 7}, {_sym(mode)[3:6]}={mode >> 3 & 7}, {_sym(mode)[6:]}={mode & 7}"], f"{mode:03o}", None, "", 0)


@tpl(11, "Effective file access", "Intermediate")
def c11_eff(r):
    mode = r.choice([0o640, 0o604, 0o070, 0o700, 0o064, 0o750, 0o460, 0o444, 0o007])
    user, groups = r.choice([("alice", ["staff"]), ("bob", ["staff", "dev"]), ("carol", ["dev"]), ("dave", [])])
    owner, grp = "alice", "staff"
    op, bit = r.choice([("read", 4), ("write", 2), ("execute", 1)])
    cls = "owner" if user == owner else "group" if grp in groups else "others"
    perm = {"owner": mode >> 6, "group": mode >> 3, "others": mode}[cls] & 7
    ok = bool(perm & bit)
    q = (f"A file has owner {owner}, group {grp} and mode {mode:03o}. User {user} belongs to groups {groups or 'none'}. Unix applies only the FIRST matching class (owner, then group, then others). "
         f"Can {user} {op} the file? Answer yes or no.")
    steps = [f"{user} matches class: {cls}", f"Class bits = {perm:03b} -> {'rwx'[0] if perm & 4 else '-'}{'w' if perm & 2 else '-'}{'x' if perm & 1 else '-'}", f"{op} needs bit {bit}: {'granted' if ok else 'denied'}"]
    return out(q, steps, "yes" if ok else "no", None, "", 0, accept=["y"] if ok else ["n"])


@tpl(11, "umask", "Intermediate")
def c11_umask(r):
    um, kind = r.choice([0o022, 0o027, 0o077, 0o002, 0o007, 0o037]), r.choice(["file", "directory"])
    base = 0o666 if kind == "file" else 0o777
    res = base & ~um & 0o777
    q = f"With umask {um:03o}, what mode does a newly created {kind} get? (Default before masking: {base:03o}.) Give three octal digits."
    steps = [f"mode = {base:03o} AND NOT {um:03o}", f"{base:03b} bit-by-bit cleared where umask has 1s -> {res:03o}", f"Symbolic: {_sym(res)}"]
    return out(q, steps, f"{res:03o}", None, "", 0)


@tpl(11, "RAID capacity", "Basic")
def c11_raid(r):
    lvl = r.choice(["RAID 0", "RAID 1", "RAID 5", "RAID 6", "RAID 10"])
    S = r.choice([1, 2, 4, 8, 12])
    n = {"RAID 0": r.randint(2, 8), "RAID 1": 2, "RAID 5": r.randint(3, 8), "RAID 6": r.randint(4, 10), "RAID 10": r.choice([4, 6, 8, 10])}[lvl]
    cap = {"RAID 0": n * S, "RAID 1": S, "RAID 5": (n - 1) * S, "RAID 6": (n - 2) * S, "RAID 10": n // 2 * S}[lvl]
    tol = {"RAID 0": "none", "RAID 1": "1 disk", "RAID 5": "1 disk", "RAID 6": "any 2 disks", "RAID 10": "1 disk per mirror pair (at least 1 overall)"}[lvl]
    q = f"A {lvl} array uses {n} disks of {S} TB each. What is the usable capacity in TB?"
    steps = [f"{lvl} usable capacity: " + {"RAID 0": "n x S", "RAID 1": "S (mirror)", "RAID 5": "(n-1) x S", "RAID 6": "(n-2) x S", "RAID 10": "(n/2) x S"}[lvl], f"= {cap} TB", f"Failure tolerance: {tol}. RAID is not a backup."]
    return out(q, steps, f"{cap} TB", cap, "TB", 0)


@tpl(11, "Incremental vs differential backup", "Intermediate")
def c11_bak(r):
    D, d = r.choice([200, 500, 1000, 2000]), r.choice([2, 5, 8, 10, 20])
    inc, dif = D + 6 * d, D + 21 * d
    q = (f"A weekly scheme takes a full backup of {D} GB on Sunday and a backup each day Monday to Saturday. Each day {d} GB of NEW data changes (different data each day). "
         f"Incremental backups store only the changes since the previous backup; differential backups store all changes since Sunday's full backup. How many more GB per week do differentials use than incrementals?")
    steps = [f"Incremental week = {D} + 6 x {d} = {inc} GB", f"Differential week = {D} + {d}(1+2+3+4+5+6) = {D} + 21x{d} = {dif} GB", f"Difference = {dif - inc} GB",
             "Trade-off: a Saturday restore needs the full + 6 incrementals (slower, more media) versus the full + 1 differential."]
    return out(q, steps, f"{dif - inc} GB", dif - inc, "GB", 0)


@tpl(11, "RPO and RTO", "Intermediate")
def c11_rto(r):
    H, D, rate, setup = r.choice([1, 4, 12, 24]), r.choice([100, 500, 1000, 2000]), r.choice([50, 100, 200, 400]), r.choice([10, 20, 30, 60])
    t = setup + D * 1000 / rate / 60
    q = (f"Backups run every {H} hours. After a failure, {D} GB must be restored at {rate} MB/s (1 GB = 1000 MB) after {setup} minutes of set-up. "
         f"What is the recovery time (RTO component) in minutes? (The worst-case data-loss window, the RPO, is {H} hours.)")
    steps = [f"Restore time = {D}x1000/{rate} = {fmt(D * 1000 / rate)} s = {fmt(D * 1000 / rate / 60)} min", f"RTO = {setup} + {fmt(D * 1000 / rate / 60)} = {fmt(t)} min", f"RPO (worst case) = {H} h",
             "Matching file hashes after restore prove the bytes are right; they do not prove permissions, application consistency or that RPO/RTO targets were met."]
    return out(q, steps, f"{fmt(t)} min", t, "min")


@tpl(11, "Share + NTFS permissions", "Intermediate")
def c11_share(r):
    lv = {1: "read", 2: "change", 3: "full control"}
    s, n = r.randint(1, 3), r.randint(1, 3)
    e = min(s, n)
    q = (f"A folder is shared with share permission '{lv[s]}' and its NTFS permission for the same user is '{lv[n]}'. When the user connects over the network, the MOST RESTRICTIVE of the two applies. "
         f"What is the effective access: read, change or full control?")
    return out(q, [f"min({lv[s]}, {lv[n]}) = {lv[e]}", "Local (console) access ignores the share and uses NTFS only."], lv[e], None, "", 0, accept=["modify"] if e == 2 else [])


_NOS = [("Which historical network operating system popularised the IPX/SPX protocols and the NetWare Core Protocol (NCP)?", "NetWare", ["novell netware"]),
        ("Which 1990s Microsoft server family introduced domain-based administration with NTFS and SMB file sharing (NT 3.x/4.0)?", "Windows NT", ["nt", "windows nt server"]),
        ("Which operating-system family originated Sun's NFS network file system?", "UNIX", ["unix"]),
        ("Which open-source suite lets Linux servers provide SMB/CIFS file and print services to Windows clients?", "Samba", []),
        ("Which IBM PC operating system was paired with LAN Server in the early 1990s?", "OS/2", ["os2"]),
        ("Which university's Unix distribution contributed the widely copied TCP/IP stack and sockets API?", "BSD", ["berkeley", "uc berkeley", "bsd unix"])]


@tpl(11, "Network operating systems (historical and current)", "Basic")
def c11_nos(r):
    qq, a, acc = r.choice(_NOS)
    return out(qq, [f"Answer: {a} (these platforms are taught as history; current labs use maintained Linux/Windows Server)"], a, None, "", 0, accept=acc)


@tpl(11, "Storage growth planning", "Intermediate")
def c11_grow(r):
    U, Q, g, y = r.choice([50, 200, 500, 1000]), r.choice([5, 10, 20, 50]), r.choice([0.1, 0.2, 0.3, 0.5]), r.randint(2, 5)
    tot = U * Q * (1 + g) ** y / 1000
    q = f"A file server serves {U} users, each allocated {Q} GB. Allocation demand grows {int(g * 100)} % per year (compound). How many TB (1 TB = 1000 GB) are needed after {y} years?"
    steps = [f"Today = {U} x {Q} = {U * Q} GB", f"After {y} years = {U * Q} x (1 + {g})^{y} = {fmt(U * Q * (1 + g) ** y)} GB", f"= {fmt(tot)} TB"]
    return out(q, steps, f"{fmt(tot)} TB", tot, "TB")


@tpl(11, "Merging outage intervals", "Advanced")
def c11_out(r):
    iv = []
    for _ in range(r.randint(4, 6)):
        s = r.randint(0, 1300)
        iv.append((s, s + r.randint(10, 120)))
    merged = []
    for s, e in sorted(iv):
        if merged and s <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], e))
        else:
            merged.append((s, e))
    dt = sum(e - s for s, e in merged)
    q = (f"During one day (1440 minutes) these outage windows (start, end minute) were logged by different monitors: {iv}. Overlapping reports describe the same outage. "
         f"What is the total downtime in minutes?")
    steps = [f"Sorted: {sorted(iv)}", f"Merged union: {merged}", f"Downtime = {dt} min", f"Availability that day = {fmt((1 - dt / 1440) * 100, 5)} %  (adding raw lengths would give {sum(e - s for s, e in iv)} min - double counting)"]
    return out(q, steps, f"{dt} min", dt, "min", 0)


# =========================================================================== CHAPTER 12
@tpl(12, "Prefix length and dotted mask", "Basic")
def c12_mask(r):
    p = r.randint(8, 30)
    m = str(ipaddress.ip_network(f"0.0.0.0/{p}").netmask)
    if r.random() < 0.5:
        return out(f"Write /{p} as a dotted-decimal subnet mask.", [f"{p} ones followed by {32 - p} zeros = {m}"], m, None, "", 0)
    return out(f"What prefix length corresponds to the mask {m}?", [f"Count the 1 bits in {m} = {p}"], str(p), p, "", 0)


@tpl(12, "Hosts per subnet", "Basic")
def c12_hosts(r):
    P = r.choice([16, 20, 22, 24])
    C = r.randint(P + 2, min(P + 6, 30))
    n, h = 2 ** (C - P), 2 ** (32 - C) - 2
    q = f"A /{P} block is divided into equal /{C} subnets. How many usable host addresses does each subnet have? (The solution also gives the number of subnets.)"
    steps = [f"Subnets = 2^({C}-{P}) = {n}", f"Host bits = 32 - {C} = {32 - C}", f"Usable hosts = 2^{32 - C} - 2 = {h}"]
    return out(q, steps, str(h), h, "hosts", 0)


@tpl(12, "Which subnet does a host belong to?", "Intermediate")
def c12_which(r):
    C = r.choice([26, 27, 28, 29])
    block = 2 ** (32 - C)
    last = r.randint(1, 254)
    k = last // block
    net = ipaddress.ip_network(f"192.168.{r.randint(0, 255)}.0/24")
    h = ipaddress.ip_address(int(net.network_address) + last)
    sub = ipaddress.ip_network(f"{net.network_address + k * block}/{C}")
    q = f"The /24 network {net} is split into /{C} subnets, numbered from 0. Which subnet number contains the host {h}?"
    steps = [f"Block size = 2^{32 - C} = {block}", f"Host part = {last}; subnet index = floor({last}/{block}) = {k}", f"That subnet is {sub} (usable {sub.network_address + 1} - {sub.broadcast_address - 1})"]
    return out(q, steps, str(k), k, "", 0)


@tpl(12, "VLSM allocation", "Advanced")
def c12_vlsm(r):
    while True:
        hosts = sorted([r.choice([100, 60, 50, 30, 25, 14, 12, 10, 6, 2]) for _ in range(4)], reverse=True)
        blocks = [1 << max(2, math.ceil(math.log2(h + 2))) for h in hosts]
        if sum(blocks) <= 256:
            break
    base = int(ipaddress.ip_address(f"192.168.{r.randint(1, 200)}.0"))
    cur, rows = base, []
    for i, (h, b) in enumerate(zip(hosts, blocks)):
        pre = 32 - int(math.log2(b))
        rows.append((f"Dept{i + 1}", h, ipaddress.ip_network((cur, pre))))
        cur += b
    q = (f"Allocate VLSM subnets from {ipaddress.ip_address(base)}/24 for four departments needing {hosts} hosts (largest first, no gaps). "
         f"Give the NETWORK address (without prefix) of the smallest/last subnet allocated.")
    steps = [f"{a}: {b} hosts -> {c} (usable {c.num_addresses - 2})" for a, b, c in rows] + [f"Last subnet network address = {rows[-1][2].network_address}"]
    return out(q, steps, str(rows[-1][2].network_address), None, "", 0)


@tpl(12, "Route summarisation", "Intermediate")
def c12_sum(r):
    k = r.choice([2, 4, 8])
    start = r.randrange(0, 256, k)
    o2 = r.randint(0, 200)
    nets = [ipaddress.ip_network(f"10.{o2}.{start + i}.0/24") for i in range(k)]
    summ = list(ipaddress.collapse_addresses(nets))
    assert len(summ) == 1
    q = f"Summarise these contiguous networks into ONE route: {', '.join(map(str, nets))}. Give the summary in CIDR notation."
    steps = [f"{k} contiguous /24s starting on a multiple of {k} aggregate by borrowing log2({k}) = {int(math.log2(k))} bits", f"Summary = {summ[0]}"]
    return out(q, steps, str(summ[0]), None, "", 0)


@tpl(12, "Longest-prefix-match forwarding", "Intermediate")
def c12_lpm(r):
    a, b = r.randint(1, 200), r.randint(1, 200)
    hops = ["R1", "R2", "R3", "R4", "R0"]
    r.shuffle(hops)
    table = [(f"10.0.0.0/8", hops[0]), (f"10.{a}.0.0/16", hops[1]), (f"10.{a}.{b}.0/24", hops[2]), (f"10.{a}.{b}.128/25", hops[3]), ("0.0.0.0/0", hops[4])]
    dest = r.choice([f"10.{a}.{b}.{r.randint(130, 250)}", f"10.{a}.{b}.{r.randint(1, 120)}", f"10.{a}.{(b + 7) % 256}.{r.randint(1, 250)}", f"10.{(a + 9) % 256}.{r.randint(0, 250)}.9", "8.8.8.8"])
    d = ipaddress.ip_address(dest)
    best = max((ipaddress.ip_network(n) for n, _ in table if d in ipaddress.ip_network(n)), key=lambda n: n.prefixlen)
    nh = dict(table)[str(best)]
    q = f"A router has routes: {'; '.join(f'{n} via {h}' for n, h in table)}. Which next hop is used for a packet to {dest}?"
    steps = [f"Matching routes: {', '.join(n for n, _ in table if d in ipaddress.ip_network(n))}", f"Longest prefix wins: {best} -> {nh}"]
    return out(q, steps, nh, None, "", 0)


@tpl(12, "IPv4 fragmentation", "Advanced")
def c12_frag(r):
    L, M = r.choice([1500, 2400, 3000, 4000, 5000, 8000]), r.choice([576, 1000, 1280, 1500])
    if L <= M:
        L = M + 1200
    data = L - 20
    per = (M - 20) // 8 * 8
    n = math.ceil(data / per)
    rows = [(i, min(per, data - i * per), i * per // 8) for i in range(n)]
    q = (f"An IPv4 datagram of total length {L} bytes (20-byte header, no options) crosses a link with MTU {M}. Fragment payloads must be multiples of 8 bytes except the last. "
         f"What is the Fragment Offset field (in 8-byte units) of the LAST fragment?")
    steps = [f"Data = {L} - 20 = {data} bytes", f"Max data per fragment = floor(({M}-20)/8) x 8 = {per}", f"Fragments = ceil({data}/{per}) = {n}"] + [f"  fragment {i + 1}: data {d} bytes, offset {o}, MF={0 if i == n - 1 else 1}" for i, d, o in rows]
    return out(q, steps, str(rows[-1][2]), rows[-1][2], "", 0)


@tpl(12, "IPv6 address compression", "Intermediate")
def c12_v6(r):
    g = ["2001", "0db8", f"{r.randint(0, 0xffff):04x}", f"{r.randint(0, 0xffff):04x}", "0000", "0000", "0000", f"{r.randint(1, 0xffff):04x}"]
    if r.random() < 0.5:
        g[3], g[4] = "0000", "0000"
    full = ":".join(g)
    comp = str(ipaddress.IPv6Address(full))
    q = f"Write the shortest valid compressed form of the IPv6 address {full} (lower-case hex)."
    steps = ["Drop leading zeros in each group", "Replace the longest run of all-zero groups with :: (only once)", f"Result: {comp}"]
    return out(q, steps, comp, None, "", 0)


@tpl(12, "IPv6 subnet counts", "Basic")
def c12_v6sub(r):
    p1, p2 = r.choice([32, 48, 56]), r.choice([56, 64])
    if p2 <= p1:
        p2 = 64
    n = 2 ** (p2 - p1)
    q = f"An organisation receives an IPv6 /{p1} prefix. How many /{p2} subnets can it create?"
    return out(q, [f"2^({p2} - {p1}) = 2^{p2 - p1} = {n}"], str(n), n, "subnets", 0)


@tpl(12, "Private (RFC 1918) addresses", "Basic")
def c12_priv(r):
    ip = r.choice(["10.20.30.40", "172.16.5.9", "172.31.255.1", "172.32.0.1", "192.168.100.2", "192.169.0.1", "11.0.0.1", "100.64.1.1", "169.254.10.10", "172.15.0.1", "8.8.4.4"])
    a = ipaddress.ip_address(ip)
    ok = any(a in ipaddress.ip_network(n) for n in ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
    q = f"Is {ip} inside the RFC 1918 private IPv4 ranges (10/8, 172.16/12, 192.168/16)? Answer yes or no."
    steps = ["RFC 1918 ranges: 10.0.0.0-10.255.255.255, 172.16.0.0-172.31.255.255, 192.168.0.0-192.168.255.255", f"Answer: {'yes' if ok else 'no'}" + ("" if ok or ip not in ("100.64.1.1", "169.254.10.10") else " (this address is special-use, but not RFC 1918)")]
    return out(q, steps, "yes" if ok else "no", None, "", 0, accept=["y"] if ok else ["n"])


@tpl(12, "Same subnet or not", "Intermediate")
def c12_same(r):
    p = r.choice([24, 25, 26, 27, 28])
    h1 = ipaddress.ip_address(f"192.168.{r.randint(0, 255)}.{r.randint(1, 254)}")
    h2 = h1 + r.choice([-70, -33, -9, -1, 1, 5, 17, 31, 60])
    n1, n2 = ipaddress.ip_interface(f"{h1}/{p}").network, ipaddress.ip_interface(f"{h2}/{p}").network
    same = n1 == n2
    q = f"With mask /{p}, are hosts {h1} and {h2} on the same subnet (can talk directly without a router)? Answer yes or no."
    steps = [f"{h1}/{p} -> network {n1.network_address}", f"{h2}/{p} -> network {n2.network_address}", "Same network -> yes" if same else "Different networks -> no; a router is needed"]
    return out(q, steps, "yes" if same else "no", None, "", 0, accept=["y"] if same else ["n"])


# =========================================================================== CHAPTER 13
@tpl(13, "DNS caching and TTL", "Intermediate")
def c13_dns(r):
    T = r.choice([30, 60, 120, 300])
    times = sorted(r.sample(range(0, 600), r.randint(6, 9)))
    miss, exp, log = 0, -1, []
    for t in times:
        if t >= exp:
            miss += 1
            exp = t + T
            log.append(f"t={t}: MISS -> cache until {exp}")
        else:
            log.append(f"t={t}: hit")
    q = (f"A resolver caches an answer for TTL = {T} s (an entry is valid while t < fetch time + TTL). Clients ask for the same name at these times (s): {times}. "
         f"How many times does the resolver have to query the authoritative server?")
    return out(q, log + [f"Authoritative queries = {miss}"], str(miss), miss, "queries", 0)


@tpl(13, "DNS resolution message count", "Intermediate")
def c13_dnsmsg(r):
    state, ext = r.choice([("nothing is cached (cold cache)", 3), ("the TLD name servers are already cached", 2), ("the authoritative name servers are already cached", 1), ("the final answer is cached", 0)])
    tot = 2 + 2 * ext
    q = (f"A client asks its recursive resolver for www.example.com. The resolver works iteratively (root -> TLD -> authoritative), and {state}. "
         f"Count every DNS message, including the client's query and the resolver's reply to the client and each query/response with other servers.")
    steps = [f"Client <-> resolver: 2 messages", f"Resolver <-> other servers: {ext} query/response pairs = {2 * ext} messages", f"Total = {tot}"]
    return out(q, steps, str(tot), tot, "messages", 0)


@tpl(13, "DHCP timers", "Basic")
def c13_dhcp(r):
    L, w = r.choice([1, 2, 8, 12, 24, 72]), r.choice(["T1", "T2"])
    v = 0.5 * L if w == "T1" else 0.875 * L
    q = f"A DHCP lease is {L} hours. By default the client starts renewing at T1 = 50 % of the lease and rebinding at T2 = 87.5 %. At what time, in hours after the lease began, is {w}?"
    return out(q, [f"{w} = {0.5 if w == 'T1' else 0.875} x {L} = {fmt(v)} h"], f"{fmt(v)} h", v, "h")


_HTTP = [(200, "the request succeeded"), (301, "the resource has moved permanently"), (304, "the cached copy is still valid (Not Modified)"), (401, "authentication is required or has failed"),
         (403, "the server refuses to allow this client (Forbidden)"), (404, "the resource was not found"), (500, "the server hit an internal error"), (503, "the service is temporarily unavailable")]


@tpl(13, "HTTP status codes", "Basic")
def c13_http(r):
    c, d = r.choice(_HTTP)
    q = f"Which HTTP status code means {d}?"
    return out(q, [f"{c}: {d}"], str(c), c, "", 0)


@tpl(13, "Web server bandwidth sizing", "Intermediate")
def c13_web(r):
    lam, kb, ov = r.choice([50, 100, 250, 500, 1000]), r.choice([20, 50, 100, 300]), r.choice([0.05, 0.1, 0.15])
    mbps = lam * kb * 1000 * 8 * (1 + ov) / 1e6
    q = f"A site serves {lam} requests/s with an average response of {kb} kB (1 kB = 1000 bytes). Protocol overhead adds {int(ov * 100)} %. What outgoing bandwidth in Mbit/s is needed?"
    steps = [f"Payload rate = {lam} x {kb}x1000 x 8 = {fmt(lam * kb * 8000 / 1e6)} Mbit/s", f"With overhead x {1 + ov} = {fmt(mbps)} Mbit/s"]
    return out(q, steps, f"{fmt(mbps)} Mbit/s", mbps, "Mbit/s")


@tpl(13, "Brute-force search time", "Intermediate")
def c13_brute(r):
    c, L, g = r.choice([10, 26, 36, 62, 94]), r.randint(6, 10), r.choice([10 ** 6, 10 ** 9, 10 ** 10])
    space = c ** L
    sec = space / 2 / g
    unit, div = "seconds", 1
    for u, d in (("years", 31557600), ("days", 86400), ("hours", 3600), ("minutes", 60)):   # largest unit that gives a value >= 1
        if sec / d >= 1:
            unit, div = u, d
            break
    v = sec / div
    q = (f"Passwords are {L} characters drawn uniformly from an alphabet of {c} symbols. An attacker tests {g:,} guesses per second. "
         f"What is the AVERAGE time to find the password (half the key space), in {unit}? (1 year = 365.25 days.)")
    steps = [f"Key space = {c}^{L} = {space:,}", f"Average guesses = half = {space // 2:,}", f"Time = {space // 2:,} / {g:,} = {fmt(sec)} s = {fmt(v)} {unit}"]
    return out(q, steps, f"{fmt(v)} {unit}", v, unit)


@tpl(13, "Toy RSA", "Advanced")
def c13_rsa(r):
    p, q_ = r.sample([11, 13, 17, 19, 23, 29, 31], 2)
    n, phi = p * q_, (p - 1) * (q_ - 1)
    e = next(x for x in (3, 5, 7, 11, 13, 17) if math.gcd(x, phi) == 1)
    d = pow(e, -1, phi)
    m = r.randint(2, n - 2)
    c = pow(m, e, n)
    assert pow(c, d, n) == m
    q = (f"Toy RSA: p = {p}, q = {q_}, public exponent e = {e}. Encrypt the message m = {m}; give the ciphertext c = m^e mod n. (Educational only: real RSA uses 2048+ bit moduli with padding.)")
    steps = [f"n = {p}x{q_} = {n}; phi = ({p}-1)({q_}-1) = {phi}", f"Private d = e^-1 mod phi = {d} (check: {e}x{d} mod {phi} = {e * d % phi})", f"c = {m}^{e} mod {n} = {c}", f"Decrypt check: {c}^{d} mod {n} = {pow(c, d, n)} = m"]
    return out(q, steps, str(c), c, "", 0)


_HASH = [("MD5", 128), ("SHA-1", 160), ("SHA-256", 256), ("SHA-384", 384), ("SHA-512", 512), ("SHA3-256", 256)]


@tpl(13, "Hash digest length", "Basic")
def c13_hash(r):
    a, b = r.choice(_HASH)
    q = f"How many hexadecimal characters are in a {a} digest?"
    steps = [f"{a} output = {b} bits", f"1 hex character = 4 bits -> {b}/4 = {b // 4}"] + (["Note: MD5 and SHA-1 have known collision attacks and should not be used for security."] if a in ("MD5", "SHA-1") else [])
    return out(q, steps, str(b // 4), b // 4, "characters", 0)


_AUTH = [("Which can reveal DELIBERATE tampering by an attacker who does not know the secret key: CRC-32 or HMAC-SHA-256?", "HMAC-SHA-256", ["hmac"]),
         ("A CRC is designed to detect ___ errors, not malicious modification. Fill in: random/accidental or deliberate?", "accidental", ["random", "random/accidental"]),
         ("Which property says only the intended receiver can read a message: confidentiality, integrity or availability?", "confidentiality", []),
         ("Which security property does a digital signature provide in addition to integrity: authenticity or availability?", "authenticity", ["authentication", "non-repudiation"]),
         ("Which tool does a stateful firewall track that a simple packet filter does not: connection state or MAC addresses?", "connection state", ["state"])]


@tpl(13, "Integrity vs authentication", "Basic")
def c13_auth(r):
    qq, a, acc = r.choice(_AUTH)
    return out(qq, [f"Answer: {a}. CRCs are linear and can be recomputed by anyone, so they do not authenticate a sender."], a, None, "", 0, accept=acc)


@tpl(13, "Firewall ACL evaluation", "Intermediate")
def c13_acl(r):
    pool = [("deny", "tcp", "10.1.0.0/16", 23), ("permit", "tcp", "10.1.0.0/16", 80), ("permit", "tcp", "any", 443), ("deny", "tcp", "any", 80), ("permit", "udp", "10.2.0.0/16", 53),
            ("deny", "udp", "any", 53), ("permit", "tcp", "10.2.0.0/16", 22), ("deny", "tcp", "10.2.0.0/16", 22)]
    rules = r.sample(pool, 5)
    ppool = [("tcp", "10.1.4.4", 23), ("tcp", "10.1.4.4", 80), ("tcp", "10.9.0.1", 80), ("tcp", "10.9.0.1", 443), ("udp", "10.2.7.7", 53), ("udp", "10.9.9.9", 53),
             ("tcp", "10.2.3.3", 22), ("tcp", "10.1.1.1", 22), ("tcp", "10.2.5.5", 80)]
    pk = r.sample(ppool, 6)

    def match(rule, p):
        act, pr, src, port = rule
        return pr == p[0] and (src == "any" or ipaddress.ip_address(p[1]) in ipaddress.ip_network(src)) and port == p[2]
    n_ok, lines = 0, []
    for p in pk:
        verdict, why = "deny", "implicit deny (no rule matched)"
        for i, rule in enumerate(rules, 1):
            if match(rule, p):
                verdict, why = rule[0], f"rule {i}"
                break
        n_ok += verdict == "permit"
        lines.append(f"{p[0]} from {p[1]} to port {p[2]}: {verdict} ({why})")
    q = ("An ACL is evaluated top to bottom, first match wins, with an implicit 'deny' at the end. Rules: " + "; ".join(f"{i}) {a} {pr} {s} -> port {po}" for i, (a, pr, s, po) in enumerate(rules, 1)) +
         ". Packets (protocol, source, destination port): " + "; ".join(f"({p[0]}, {p[1]}, {p[2]})" for p in pk) + ". How many packets are permitted?")
    return out(q, lines + [f"Permitted = {n_ok}"], str(n_ok), n_ok, "packets", 0)


@tpl(13, "Tunnel overhead and MSS", "Intermediate")
def c13_mtu(r):
    name, ov = r.choice([("GRE over IPv4", 24), ("PPPoE", 8), ("VXLAN (outer IPv4/UDP/VXLAN)", 50), ("an IPsec ESP tunnel (assumed overhead for this exercise)", 58), ("IPv6-in-IPv4 (6in4)", 20)])
    mss = 1500 - ov - 40
    q = f"A path carries traffic through {name}, which adds {ov} bytes inside a 1500-byte link MTU. Inner packets are IPv4 with a 20-byte IP header and 20-byte TCP header (no options). What is the largest TCP MSS that avoids fragmentation?"
    steps = [f"Inner MTU = 1500 - {ov} = {1500 - ov}", f"MSS = {1500 - ov} - 20 - 20 = {mss} bytes"]
    return out(q, steps, str(mss), mss, "bytes", 0)


@tpl(13, "E-mail attachment encoding", "Basic")
def c13_b64(r):
    lim = r.choice([10, 20, 25, 35, 50])
    mx = lim * 3 / 4
    q = f"A mail server rejects messages larger than {lim} MB. Attachments are Base64-encoded (4 output bytes for every 3 input bytes; ignore line breaks and headers). What is the largest raw attachment in MB that fits?"
    return out(q, [f"Encoded size = raw x 4/3 <= {lim}", f"raw <= {lim} x 3/4 = {fmt(mx)} MB"], f"{fmt(mx)} MB", mx, "MB", 0.005)


# =========================================================================== CHAPTER 14
@tpl(14, "Bandwidth-delay product and window", "Basic")
def c14_bdp(r):
    R, rtt, W = r.choice([10, 100, 1000, 10000]), r.choice([5, 20, 80, 200]), r.choice([16384, 65535, 262144])
    bdp = R * 1e6 * rtt * 1e-3 / 8
    if r.random() < 0.5:
        q = f"A path has {R} Mbit/s capacity and {rtt} ms RTT. What is the bandwidth-delay product in bytes?"
        return out(q, [f"BDP = R x RTT = {R}x10^6 x {rtt}x10^-3 = {fmt(bdp * 8)} bits = {fmt(bdp)} bytes"], f"{fmt(bdp)} bytes", bdp, "bytes")
    U = min(1, W / bdp) * 100
    q = f"A TCP sender uses a window of {W} bytes on a {R} Mbit/s path with {rtt} ms RTT. What percentage of the link can it use?"
    return out(q, [f"BDP = {fmt(bdp)} bytes", f"Utilisation = min(1, W/BDP) = min(1, {W}/{fmt(bdp)}) = {fmt(U)} %"], f"{fmt(U)} %", U, "%")


@tpl(14, "Little's law", "Basic")
def c14_little(r):
    lam, W = r.choice([100, 250, 500, 1000, 4000]), r.choice([2, 5, 10, 40, 100])
    L = lam * W / 1000
    q = f"A router receives {lam} packets/s and each packet spends on average {W} ms in the router. By Little's law, what is the average number of packets in the router?"
    return out(q, [f"L = lambda W = {lam} x {W}/1000 = {fmt(L)} packets"], f"{fmt(L)} packets", L, "packets")


@tpl(14, "Queue length (M/M/1)", "Advanced")
def c14_mm1q(r):
    rho, mu = r.choice([0.5, 0.6, 0.7, 0.8, 0.9, 0.95]), r.choice([1000, 5000, 10000])
    Lq = rho ** 2 / (1 - rho)
    q = f"An M/M/1 router queue has utilisation rho = {rho} and service rate {mu} packets/s. What is the mean number of packets WAITING (not counting the one in service)?"
    steps = [f"Lq = rho^2/(1 - rho) = {rho}^2/{fmt(1 - rho)} = {fmt(Lq)}", f"Mean in system L = rho/(1-rho) = {fmt(rho / (1 - rho))}", f"Mean waiting time Wq = Lq/lambda = {fmt(Lq / (rho * mu) * 1000)} ms"]
    return out(q, steps, f"{fmt(Lq)} packets", Lq, "packets")


@tpl(14, "Ping statistics and jitter", "Intermediate")
def c14_ping(r):
    n = 10
    rt = [round(r.uniform(18, 45), 1) for _ in range(n)]
    lost = r.sample(range(n), r.randint(0, 2))
    got = [x for i, x in enumerate(rt) if i not in lost]
    jit = sum(abs(a - b) for a, b in zip(got, got[1:])) / (len(got) - 1)
    q = (f"Ten pings returned RTTs (ms): {['timeout' if i in lost else x for i, x in enumerate(rt)]}. Define jitter as the mean absolute difference between consecutive SUCCESSFUL replies. What is the jitter in ms?")
    steps = [f"Successful replies ({len(got)}): {got}", "Differences: " + ", ".join(f"{abs(a - b):.1f}" for a, b in zip(got, got[1:])), f"Jitter = {fmt(jit)} ms", f"Loss = {len(lost)}/10 = {len(lost) * 10} %; mean RTT = {fmt(sum(got) / len(got))} ms"]
    return out(q, steps, f"{fmt(jit)} ms", jit, "ms", 0.01)


@tpl(14, "Probability of loss-free delivery", "Intermediate")
def c14_loss(r):
    p, N = r.choice([0.001, 0.005, 0.01, 0.02, 0.05]), r.choice([10, 50, 100, 500, 1000])
    ok = (1 - p) ** N
    q = f"Each packet is lost independently with probability {p}. What is the probability that ALL {N} packets of a transfer arrive on the first attempt? Give a decimal."
    return out(q, [f"P = (1-p)^N = {1 - p}^{N} = {fmt(ok, 5)}", f"Expected packets lost = {fmt(N * p)}"], fmt(ok, 5), ok, "", 0.01)


@tpl(14, "MTBF/MTTR availability", "Intermediate")
def c14_mtbf(r):
    devs = [(r.choice([20000, 50000, 100000]), r.choice([2, 4, 8, 24])) for _ in range(r.randint(2, 4))]
    A = [m / (m + t) for m, t in devs]
    tot = math.prod(A)
    dt = (1 - tot) * 8760
    q = f"A path crosses devices in series with (MTBF h, MTTR h) = {devs}. Using A = MTBF/(MTBF+MTTR), what is the expected path downtime in hours per year (8760 h)?"
    steps = [f"A_i = {', '.join(fmt(a, 7) for a in A)}", f"A_path = product = {fmt(tot, 8)}", f"Downtime = (1 - {fmt(tot, 8)}) x 8760 = {fmt(dt)} h/year"]
    return out(q, steps, f"{fmt(dt)} h/year", dt, "h/year")


_TS = [("ping 127.0.0.1 fails", "local TCP/IP stack", ["tcp/ip stack", "nic driver", "protocol stack", "stack"], "The loopback test never leaves the host: fault is in the local TCP/IP stack or NIC driver."),
       ("loopback works but the default gateway does not answer pings", "local link or addressing", ["cable", "layer 1", "layer 2", "ip configuration", "local network", "link"], "Traffic is failing on the local segment: check cable/port/VLAN and the host's IP/mask/gateway."),
       ("the gateway answers, but a remote IP address does not", "routing", ["layer 3", "routing or isp", "router", "wan"], "Local delivery works, so the problem is beyond the gateway: routes, NAT or the upstream link."),
       ("remote IP addresses answer pings, but names such as www.example.com do not resolve", "dns", ["name resolution", "dns server"], "IP connectivity is fine; name resolution (DNS server settings or DNS service) is failing."),
       ("names resolve and pings work, but the web page will not load while other sites do", "application or firewall", ["firewall", "web server", "application", "port blocked", "layer 7"], "Lower layers are fine; check the server application, TCP port reachability or a firewall rule.")]


@tpl(14, "Systematic troubleshooting", "Basic")
def c14_ts(r):
    s, a, acc, why = r.choice(_TS)
    q = f"A technician observes that {s}. Which fault domain is the most likely first suspect? (Answer in a few words, e.g. DNS, routing, local link or addressing, local TCP/IP stack, application or firewall.)"
    return out(q, [why, f"Most likely: {a}"], a, None, "", 0, accept=acc)


@tpl(14, "IoT duty-cycle battery life", "Intermediate")
def c14_iot(r):
    cap, ia, isl, duty = r.choice([1000, 2000, 2600]), r.choice([20, 40, 120]), r.choice([0.005, 0.01, 0.05]), r.choice([0.001, 0.005, 0.01, 0.02])
    avg = ia * duty + isl * (1 - duty)
    days = cap / avg / 24
    q = f"An IoT node has a {cap} mAh battery, draws {ia} mA when transmitting/active and {isl} mA asleep, and is active {duty * 100:g} % of the time. Ignoring battery self-discharge, how many days will it run?"
    steps = [f"Average current = {ia}x{duty} + {isl}x{fmt(1 - duty, 5)} = {fmt(avg, 5)} mA", f"Life = {cap}/{fmt(avg, 5)} = {fmt(cap / avg)} h = {fmt(days)} days"]
    return out(q, steps, f"{fmt(days)} days", days, "days")


@tpl(14, "Reading traceroute", "Basic")
def c14_trace(r):
    n, jump = r.randint(6, 9), r.randint(3, 6)
    cum, v = [], 0.0
    for h in range(1, n + 1):
        v += r.uniform(0.5, 4) + (r.uniform(70, 110) if h == jump else 0)
        cum.append(round(v, 1))
    inc = [cum[0]] + [round(cum[i] - cum[i - 1], 1) for i in range(1, n)]
    hop = inc.index(max(inc)) + 1
    q = f"A traceroute shows these round-trip times (ms) per hop, hops 1..{n}: {cum}. Which hop adds the largest increase in RTT over the previous hop? Give the hop number."
    return out(q, [f"Increments: {inc}", f"Largest at hop {hop} - suspect the link between hop {hop - 1 if hop > 1 else 'the source'} and hop {hop} (a long-haul or congested link)"], str(hop), hop, "", 0)


@tpl(14, "Confidence interval for measured throughput", "Advanced")
def c14_ci(r):
    base = r.choice([80, 90, 940])
    xs = [round(base + r.uniform(-0.06, 0.06) * base, 1) for _ in range(r.randint(8, 12))]
    n = len(xs)
    m, s = statistics.mean(xs), statistics.stdev(xs)
    hw = 1.96 * s / math.sqrt(n)
    q = f"Repeated throughput tests (Mbit/s) gave {xs}. Using the normal approximation (z = 1.96) and the sample standard deviation, what is the half-width of the 95 % confidence interval for the mean, in Mbit/s?"
    steps = [f"n = {n}, mean = {fmt(m, 5)}, sample s = {fmt(s, 5)}", f"half-width = 1.96 s/sqrt(n) = {fmt(hw, 4)} Mbit/s", f"Interval = {fmt(m - hw, 5)} to {fmt(m + hw, 5)} Mbit/s (a t-value would be slightly wider for small n)"]
    return out(q, steps, f"{fmt(hw, 4)} Mbit/s", hw, "Mbit/s", 0.01)


@tpl(14, "End-to-end latency budget", "Basic")
def c14_budget(r):
    comps = {"codec": r.choice([10, 20, 30]), "access network": r.choice([5, 10, 20]), "core network": r.choice([20, 40, 60, 80]), "jitter buffer": r.choice([20, 40, 60]), "propagation": r.choice([10, 30, 60, 90])}
    tot = sum(comps.values())
    q = f"A voice call has one-way delay components (ms): {comps}. A commonly used one-way target for interactive voice is 150 ms (ITU-T G.114 guidance). How many ms of margin remain (negative if over budget)?"
    return out(q, [f"Total = {tot} ms", f"Margin = 150 - {tot} = {150 - tot} ms"], f"{150 - tot} ms", 150 - tot, "ms", 0)


# =========================================================================== CHAPTER 15
@tpl(15, "Switch port planning", "Basic")
def c15_ports(r):
    c, p, s, ap, up, size = r.choice([40, 80, 120, 200]), r.choice([1, 2, 4]), r.choice([2, 3, 6]), r.choice([2, 4, 8]), r.choice([2, 4]), r.choice([24, 48])
    need = math.ceil(1.2 * (c + p + s + ap)) + up
    n = math.ceil(need / size)
    q = (f"A design has {c} client PCs, {p} printers, {s} servers and {ap} wireless access points, each on its own switch port. Provision 20 % spare ports on the device ports, plus {up} uplink ports. "
         f"How many {size}-port switches are needed?")
    steps = [f"Device ports = {c + p + s + ap}; with 20 % spare = ceil({fmt(1.2 * (c + p + s + ap))}) = {math.ceil(1.2 * (c + p + s + ap))}", f"Add {up} uplinks -> {need} ports", f"Switches = ceil({need}/{size}) = {n}"]
    return out(q, steps, str(n), n, "switches", 0)


@tpl(15, "Cable bill of materials", "Basic")
def c15_cable(r):
    n, avg, box = r.choice([30, 60, 120, 200]), r.choice([25, 35, 50, 70]), 305
    need = n * avg * 1.1
    boxes = math.ceil(need / box)
    q = f"{n} twisted-pair runs average {avg} m each. Add 10 % for slack and waste. Cable is sold in {box} m boxes. How many boxes?"
    return out(q, [f"Cable = {n} x {avg} x 1.1 = {fmt(need)} m", f"Boxes = ceil({fmt(need)}/{box}) = {boxes}", "Check that every run is <= 100 m for twisted-pair Ethernet."], str(boxes), boxes, "boxes", 0)


@tpl(15, "Uplink capacity planning", "Intermediate")
def c15_uplink(r):
    U, m, c = r.choice([100, 300, 800, 2000]), r.choice([0.5, 1, 2, 5]), r.choice([0.1, 0.2, 0.3])
    req = U * m * c * 1.25
    std = next(x for x in (100, 1000, 10000, 40000, 100000) if x >= req)
    q = (f"{U} users each need {m} Mbit/s when active; {int(c * 100)} % are active at once. Add 25 % headroom. What is the smallest standard Ethernet rate (100, 1000, 10000, 40000 or 100000 Mbit/s) that carries the aggregate?")
    steps = [f"Aggregate = {U} x {m} x {c} = {fmt(U * m * c)} Mbit/s", f"With headroom x1.25 = {fmt(req)} Mbit/s", f"Smallest standard rate >= {fmt(req)}: {std} Mbit/s"]
    return out(q, steps, str(std), std, "Mbit/s", 0)


@tpl(15, "Department prefix sizing", "Intermediate")
def c15_prefix(r):
    h, g = r.choice([30, 60, 120, 250, 400, 900]), r.choice([0.1, 0.2, 0.25, 0.5])
    need = math.ceil(h * (1 + g))
    p = next(x for x in range(30, 0, -1) if 2 ** (32 - x) - 2 >= need)
    q = f"A department has {h} hosts now and expects {int(g * 100)} % growth. What is the longest prefix length (smallest subnet) that holds the grown population plus the network and broadcast addresses? Give the number after the slash."
    steps = [f"Hosts needed = ceil({h} x {1 + g}) = {need}", f"/{p} gives 2^{32 - p} - 2 = {2 ** (32 - p) - 2} usable >= {need}", f"/{p + 1} would give only {2 ** (31 - p) - 2}"]
    return out(q, steps, str(p), p, "", 0)


@tpl(15, "Parent block for a VLSM plan", "Advanced")
def c15_parent(r):
    hs = [r.choice([2, 6, 12, 25, 50, 100, 200, 400]) for _ in range(r.randint(3, 6))]
    blocks = [1 << max(2, math.ceil(math.log2(h + 2))) for h in hs]
    tot = sum(blocks)
    pre = 32 - math.ceil(math.log2(tot))
    q = f"A plan needs subnets for {hs} hosts. Each subnet is the smallest power-of-two block holding hosts + 2. Assuming aligned, largest-first allocation with no wasted gaps beyond block rounding, what is the longest prefix length of the parent block that can contain them all?"
    steps = [f"Blocks = {blocks} (sum = {tot} addresses)", f"Next power of two >= {tot} is {2 ** math.ceil(math.log2(tot))} -> parent /{pre}"]
    return out(q, steps, str(pre), pre, "", 0)


@tpl(15, "Project cost estimate", "Basic")
def c15_cost(r):
    items = [("48-port switch", r.choice([450, 600, 900]), r.randint(1, 4)), ("router", r.choice([500, 800, 1200]), r.randint(1, 3)), ("access point", r.choice([90, 150, 220]), r.randint(3, 10)), ("rack server", r.choice([1500, 2500]), r.randint(1, 3))]
    sub = sum(p * n for _, p, n in items)
    tot = sub * 1.10
    q = f"Hypothetical equipment list (unit price in USD x quantity): " + "; ".join(f"{a} {p} x {n}" for a, p, n in items) + ". Add 10 % contingency. What is the total in USD?"
    steps = [f"{a}: {p} x {n} = {p * n}" for a, p, n in items] + [f"Subtotal = {sub}", f"Total with 10 % contingency = {fmt(tot)} USD"]
    return out(q, steps, f"{fmt(tot)} USD", tot, "USD")


@tpl(15, "Exam practice: multi-hop latency", "Intermediate")
def c15_e2e(r):
    L, h, R, D = r.choice([500, 1000, 1500]), r.choice([2, 3, 4, 5]), r.choice([10, 100, 1000]), r.choice([100, 500, 1000, 3000])
    tx = h * L * 8 / (R * 1e6)
    prop = D * 1e3 / PROP_SPEED
    q = (f"A {L}-byte packet crosses {h} store-and-forward links, each {R} Mbit/s, with {D} km of cable in total (v = 2x10^8 m/s). Ignore processing and queueing. What is the one-way delay in ms?")
    steps = [f"Transmission = {h} x {L}x8/{R}x10^6 = {fmt(tx * 1e3)} ms", f"Propagation = {D}x10^3/2x10^8 = {fmt(prop * 1e3)} ms", f"Total = {fmt((tx + prop) * 1e3)} ms"]
    return out(q, steps, f"{fmt((tx + prop) * 1e3)} ms", (tx + prop) * 1e3, "ms")


@tpl(15, "Exam practice: ARQ on a noisy link", "Advanced")
def c15_arq(r):
    L, p, R, d = r.choice([1000, 1500, 4000]), r.choice([1e-5, 5e-5, 1e-4]), r.choice([1, 10, 100]), r.choice([50, 500, 2000])
    Pf = 1 - (1 - p) ** (L * 8)
    tf, tp = L * 8 / (R * 1e6), d * 1e3 / PROP_SPEED
    U = tf / (tf + 2 * tp) * (1 - Pf)
    thr = U * R
    q = (f"Stop-and-wait ARQ on a {R} Mbit/s, {d} km link (v = 2x10^8 m/s) uses {L}-byte frames; the bit-error rate is {p} (independent errors); ACKs are negligible and errors cause retransmission. "
         f"What is the effective throughput in Mbit/s?")
    steps = [f"P(frame error) = 1 - (1-{p})^{L * 8} = {fmt(Pf, 5)}", f"t_f = {fmt(tf * 1e3)} ms, t_p = {fmt(tp * 1e3)} ms; U0 = t_f/(t_f+2t_p) = {fmt(tf / (tf + 2 * tp), 5)}", f"U = U0 (1 - P) = {fmt(U, 5)}", f"Throughput = {fmt(U, 5)} x {R} = {fmt(thr)} Mbit/s"]
    return out(q, steps, f"{fmt(thr)} Mbit/s", thr, "Mbit/s", 0.01)


@tpl(15, "Exam practice: default gateway check", "Intermediate")
def c15_gw(r):
    p = r.choice([25, 26, 27, 28])
    host = ipaddress.ip_address(f"192.168.{r.randint(0, 255)}.{r.randint(2, 254)}")
    gw = ipaddress.ip_address(int(host) + r.choice([-100, -40, -3, 1, 2, 5, 40]))
    net = ipaddress.ip_interface(f"{host}/{p}").network
    ok = gw in net and gw not in (net.network_address, net.broadcast_address)
    q = f"A host is configured {host}/{p} with default gateway {gw}. Can the host reach its default gateway directly on its own subnet? Answer yes or no."
    steps = [f"Host subnet = {net} (usable {net.network_address + 1} - {net.broadcast_address - 1})", f"Gateway {gw} is {'inside' if ok else 'outside (or a network/broadcast address of)'} that range", "yes" if ok else "no - fix the gateway or the mask"]
    return out(q, steps, "yes" if ok else "no", None, "", 0, accept=["y"] if ok else ["n"])


@tpl(15, "Practical assessment arithmetic", "Basic")
def c15_marks(r):
    n = r.choice([4, 5, 6])
    sc = [(r.randint(50, 98), r.randint(40, 100)) for _ in range(n)]
    pct = [0.7 * a + 0.3 * b for a, b in sc]
    mark = 20 * sum(pct) / n / 100
    q = (f"The practical component is worth 20 marks and is the average of {n} lab scores. Each lab is scored 70 % report + 30 % demonstration. (report %, demo %) for the labs: {sc}. What is the practical mark out of 20?")
    steps = [f"Lab {i + 1}: 0.7x{a} + 0.3x{b} = {fmt(x)} %" for i, ((a, b), x) in enumerate(zip(sc, pct))] + [f"Average = {fmt(sum(pct) / n)} %", f"Mark = 20 x {fmt(sum(pct) / n)}/100 = {fmt(mark)}"]
    return out(q, steps, fmt(mark), mark, "/20", 0.01)
