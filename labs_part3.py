"""Labs L37-L40: added in the reconciliation so every chapter of the new textbook has at least two labs.
They are built on the package's chapter datasets (package/datasets/chNN_*.csv)."""
from labs_core import lab
from labs_part1 import RUB

lab(id="L37", chapter=5, title="Window-limited throughput and the RTO estimator on the chapter-5 dataset", tool="Python + CSV dataset", level="UG core", dataset="package/datasets/ch05_rtt.csv",
    objectives=["Apply the RFC 6298 estimator to a measured RTT series", "Keep the raw RTO and the 1-second floor separate", "Bound throughput by window/RTT"],
    background="Raw RTO = SRTT + max(G, 4 RTTVAR) with RTTVAR updated first using the old SRTT; the first sample sets SRTT = R, RTTVAR = R/2. A stack then applies its own minimum (RFC 6298 recommends 1 s). Throughput cannot exceed window/RTT.",
    procedure=["Load ch05_rtt.csv (8 synthetic samples, window 256000 bytes, G = 1 ms).", "Implement rto_series and print raw and floored RTO.", "Compute the window bound for the smallest and mean RTT.", "Compare with the package's case_results.json."],
    code=r'''
import csv, json, os
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch05_rtt.csv"))))
samples = [float(r["rtt_ms"]) for r in rows]; W = int(rows[0]["window_bytes"]); G = float(rows[0]["clock_granularity_ms"])
def rto_series(samples, G):
    srtt = var = None; out = []
    for R in samples:
        #<<
        if srtt is None:
            srtt, var = R, R / 2
        else:
            var = 0.75 * var + 0.25 * abs(srtt - R)          # old SRTT in the deviation
            srtt = 0.875 * srtt + 0.125 * R
        raw = srtt + max(G, 4 * var)
        #>>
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
''',
    exercises=[("What flight size would fill a 100 Mbit/s path at the mean RTT?", 'print(round(100e6 * (sum(samples)/len(samples)) / 1000 / 8), "bytes")')], rubric=RUB)

lab(id="L38", chapter=11, title="Client-server record service with idempotency keys over real sockets", tool="Python sockets + CSV dataset", level="PG extension", dataset="package/datasets/ch11_requests.csv",
    objectives=["Build a length-prefixed request/response protocol on TCP", "Replay safely: same key + same content, reject same key + different content", "See why application framing is needed on a byte stream"],
    background="TCP delivers a byte stream, not messages, so records carry a 4-byte big-endian length; a receiver reads exactly that many bytes. The service keeps a client-scoped key table; the dataset replays 6 requests including a retry and a mismatched reuse. The in-memory table is not durable - SQLite lab L20 shows persistence.",
    procedure=["Implement handle(req) for applied / replayed / rejected.", "Start the server thread on a free port and send the 6 dataset requests as framed records.", "Send two records in a single sendall and show they are still read as two messages.", "Compare the outcomes with the package's model result."],
    code=r'''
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
    #<<
    k = (req["client"], req["key"])
    if k not in store:
        store[k] = req["amount"]; return {"status": "applied"}
    return {"status": "replayed"} if store[k] == req["amount"] else {"status": "rejected"}
    #>>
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
''',
    exercises=[("Why must recv_exact loop instead of calling recv(n) once?", 'print("recv may return fewer bytes than requested because TCP is a stream; the loop accumulates until n bytes arrive.")')], rubric=RUB)

lab(id="L39", chapter=12, title="Permission audit from a dataset and shared-storage sizing", tool="Python + CSV dataset", level="UG core", dataset="package/datasets/ch12_permissions.csv",
    objectives=["Evaluate owner/group/other access for a table of requests", "Compare with the package's results", "Size a shared service by utilisation"],
    background="Unix applies only the first matching class: owner, else group, else others. Octal modes are 3 digits (e.g. 750 = rwxr-x---). Utilisation of a single shared resource is arrival rate x service demand; values at or above 1 mean saturation.",
    procedure=["Implement can(actor, member, owner, mode, op).", "Audit every row of ch12_permissions.csv and print the verdicts.", "Compare with case_results.json.", "Compute utilisation for 60 requests/s at 12.5 ms storage service each."],
    code=r'''
import csv, json, os
rows = list(csv.DictReader(open(os.path.join(PKG, "datasets", "ch12_permissions.csv"))))
def can(actor, member, owner, mode_octal, op):
    bit = {"read": 4, "write": 2, "execute": 1}[op]; m = int(mode_octal, 8)
    #<<
    cls = (m >> 6) if actor == owner else (m >> 3) if int(member) else m
    return bool(cls & 7 & bit)
    #>>
res = json.load(open(os.path.join(PKG, "case_results.json")))["12"]
for r, ref in zip(rows, res):
    ok = can(r["actor"], r["member"], r["owner"], r["mode_octal"], r["operation"])
    print(f"{r['resource']:8s} {r['mode_octal']} {r['actor']:9s} member={r['member']} {r['operation']:7s} -> {'allow' if ok else 'deny '}")
    assert ok == ref["allowed"]
print("all", len(rows), "verdicts match the package")
rho = 60 * 0.0125
print("utilisation at 60 req/s x 12.5 ms =", rho, "(adding network bandwidth does not reduce this demand)")
''',
    exercises=[("Which actor/operation pairs are denied?", 'print([(r["actor"], r["operation"]) for r, ref in zip(rows, res) if not ref["allowed"]])')], rubric=RUB)

lab(id="L40", chapter=14, title="Integrity versus authentication: CRC-32, SHA-256 and HMAC tamper experiment", tool="Python", level="UG core",
    objectives=["Show that a CRC detects accidents but not deliberate edits", "Show that an HMAC needs the secret key", "Quantify brute-force search space for passwords"],
    background="A CRC is a public, linear function: an attacker who changes a message simply recomputes it. A plain hash is also recomputable. An HMAC adds a secret key, so only key holders produce valid tags. MD5 and SHA-1 have known collision attacks. Toy examples only - real systems need key management, nonces and TLS.",
    procedure=["Implement accept(msg, tag, scheme) for 'crc', 'sha256' and 'hmac'.", "Let the attacker forge a message and recompute whatever they can.", "Observe which schemes accept the forgery.", "Compute the average brute-force time for a password space."],
    code=r'''
import zlib, hashlib, hmac
KEY = b"server-secret"
def tag(msg, scheme):
    return {"crc": zlib.crc32(msg).to_bytes(4, "big"), "sha256": hashlib.sha256(msg).digest(), "hmac": hmac.new(KEY, msg, hashlib.sha256).digest()}[scheme]
def accept(msg, t, scheme):
    #<<
    return hmac.compare_digest(tag(msg, scheme), t)
    #>>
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
''',
    exercises=[("A single flipped bit: does CRC-32 notice it?", 'm = bytearray(msg); m[3] ^= 1; print(zlib.crc32(bytes(m)) != zlib.crc32(msg))')], rubric=RUB)
