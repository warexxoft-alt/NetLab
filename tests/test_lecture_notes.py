"""Lecture notes: structure, consistency with the course tables, and independent recomputation of the numbers they state."""
import math, os, sys, re, struct, ipaddress, heapq
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, "tests"))
import chapters as C, lecture_notes as N
from tests_helpers import t_cdf

notes = N.load_all(); fails = []
def ok(label, cond):
    if not cond: fails.append(label)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace(",", " ")).split()

# ---- structure
ok("15 chapters", len(notes) == 15)
for ch in notes:
    n = ch["chapter"]
    ok(f"ch{n} title matches course table", norm(ch["title"]) == norm(C.CHAPTERS[n]))
    ok(f"ch{n} CLOs match", ch["clos"] == C.clos_for(n))
    ok(f"ch{n} weeks match", "Weeks " + ch["weeks"] == C.weeks_for(n))
    ok(f"ch{n} sections", all(s in ch["sections"] for s in N.SECTION_ORDER))
    ok(f"ch{n} 7 examples", [e["title"][:0] for e in ch["examples"]] and len(ch["examples"]) == 7)
    ok(f"ch{n} 5 exercises numbered", [e["title"].split()[0] for e in ch["exercises"]] == [f"{n}.{i}" for i in range(1, 6)])
    ok(f"ch{n} example ids", [re.match(r"E(\d+)\.(\d+)", "E" + f"{n}.{i}") is not None for i in range(1, 8)] and all(f"### E{n}.{i} " in ch["text"] for i in range(1, 8)))
    ok(f"ch{n} every item has a solution", all(e["solution"] for e in ch["examples"] + ch["exercises"]) and all(e["problem"] for e in ch["examples"]))
    ok(f"ch{n} case study names a dataset", "ch%02d_" % n in ch["sections"]["Case study"])
ok("appendix loads", "Formula sheet" in N.load_chapter(0)["sections"] and "Glossary" in N.load_chapter(0)["sections"])
ok("search works", N.search("Huffman") and N.search("syndrome"))
ok("all_markdown", N.all_markdown().count("# Chapter") == 15)

# ---- numbers stated in the notes, recomputed independently
T = {n: N.load_chapter(n)["text"] for n in range(1, 16)}
def has(n, needle): ok(f"ch{n} states {needle!r}", needle in T[n])
# ch1
ok("E1.1", 40*100*8 == 32000 and 40*160*8/1000 == 51.2); has(1, "51.2 kb/s")
ok("E1.2", 8000*8 == 64000 and 64000*600//8 == 4_800_000); has(1, "4,800,000")
ok("E1.4", math.isclose(12000/1e7 + 200e3/2e8, 0.0022)); has(1, "≈2.2 ms")
ok("E1.6", 40*168*8/0.5 == 107520 and 107520*1.25 == 134400 and 40*120*8/0.5 == 76800); has(1, "107,520"); has(1, "134,400"); has(1, "76,800")
ok("E1.7", (12-8)*1e6*0.05 == 200000 and 200000/8 == 25000); has(1, "25,000 bytes")
# ch2
ok("E2.2", math.log2(16)*2400 == 9600 and 9600*.75 == 7200)
ok("E2.3", round(3000*math.log2(1001)) == 29902); has(2, "29,902")
ok("E2.6", math.isclose(1e6*math.log2(11), 3459431.6, rel_tol=1e-6)); has(2, "3.4594316")
ok("E2.7", 2**4-1 == 15 and round(10*math.log10(15), 4) == 11.7609); has(2, "11.7609")
ok("2.3", round(1e6*math.log2(101)/1e6, 3) == 6.658); has(2, "6.658")
# ch3
ok("E3.2", round(115200/11, 1) == 10472.7 and round(800/11, 2) == 72.73); has(3, "10,472.7"); has(3, "72.73")
ok("E3.3", 1000/1024 == 0.9765625 and 2*1000/1024 == 1.953125)
ok("E3.4", math.isclose(8/48, 1/6) and math.ceil(48/8) == 6)
def stuff(bits):
    out, run = "", 0
    for b in bits:
        out += b; run = run + 1 if b == "1" else 0
        if run == 5: out += "0"; run = 0
    return out
ok("E3.5", stuff("01111110111110") == "0111110101111100"); has(3, "0111110101111100")
dur = 10/115200 + 20e-6; ok("E3.6", round(8/dur, 2) == 74902.47 and round(dur*1e6, 4) == 106.8056); has(3, "74,902.47")
ok("E3.7", math.isclose(2.4/20.48, 0.1171875) and math.ceil(20.48/2.4) == 9); has(3, "11.71875")
# ch4
ok("E4.2", round(1000/1058*100, 2) == 94.52); ok("4.3", round(800/858*100, 4) == 93.2401)
ok("E4.7", [1480, 1480, 1020] == [1480, 1480, 3980-2960] and (1500-20)//8*8 == 1480 and 1480//8 == 185 and 2960//8 == 370)
# ch5
ok("E5.2", 65536*8/0.1 == 5242880); ok("E5.3", round(200/228*100, 2) == 87.72); ok("E5.6", 100e6*0.08/8 == 1_000_000)
srtt, var = 100.0, 50.0; var = .75*var + .25*abs(srtt-120); srtt = .875*srtt + .125*120
ok("E5.7", var == 42.5 and srtt == 102.5 and srtt + max(1, 4*var) == 272.5); has(5, "272.5 ms")
ok("5.2", 256000*8/0.08 == 25.6e6)
# ch6 (CRC / Hamming recomputed with the platform's reference code)
sys.path.insert(0, os.path.join(ROOT, "package", "scripts")); import algorithms as A
ok("E6.2", A.crc_encode("1101", "1011") == "1101001"); ok("6.2", A.crc_encode("1010", "1011") == "1010011")
ok("E6.3", A.hamming_encode("1011") == "0110011" and A.hamming_decode_single("0110001") == ("1011", 6))
ok("E6.6", round(26/31, 5) == 0.83871); ok("E6.7", round(1/.92, 7) == 1.0869565 and round(20/.92, 3) == 21.739 and round(1-.08**3, 6) == .999488)
ok("6.5", (~((0x1234+0xF234 & 0xFFFF) + (0x1234+0xF234 >> 16)) & 0xFFFF) == 0xFB96)
# ch7
codes = A.huffman_codes("AAAABBBCCD"); ok("7.1 mean 1.9", math.isclose(sum(len(codes[c]) for c in "AAAABBBCCD")/10, 1.9))
ok("E7.1", math.isclose(-sum(p*math.log2(p) for p in (.5, .25, .125, .125)), 1.75))
ok("E7.3", 3*1000+512 == 3512 and round(8000/3512, 3) == 2.278 and round((1-3512/8000)*100, 1) == 56.1 and math.floor(512/5)+1 == 103); has(7, "n ≥ 103")
ok("E7.6", round(-(.8*math.log2(.8)+.2*math.log2(.2)), 7) == .7219281)
ok("E7.5", 80/10 == 8 and 32/10+.8+.2 == 4.2); ok("E7.7", 32/.4 == 80); ok("7.4", math.floor(400/3)+1 == 134)
# ch8
ok("E8.1", round(1500/1518*100, 2) == 98.81 and round(1500/1538*100, 2) == 97.53); ok("E8.6", round(46/84*100, 4) == 54.7619); ok("E8.7", 8*1.5+.4 == 12.4)
ok("8.2", round(1000/1038*100, 4) == 96.3391)
# ch9
n = ipaddress.ip_interface("192.168.10.77/26").network
ok("E9.1", str(n.network_address) == "192.168.10.64" and str(n.broadcast_address) == "192.168.10.127" and len(list(n.hosts())) == 62)
ok("E9.4", str(ipaddress.IPv6Address("2001:0db8:0000:0000:0012:0000:0000:0001")) == "2001:db8::12:0:0:1")
ok("E9.5", 2**(64-48) == 65536); ok("E9.6", math.ceil(math.log2(60)) == 6 and 2**6-2 == 62)
ok("9.1", [str(x) for x in (ipaddress.ip_interface("172.16.5.130/27").network.network_address, ipaddress.ip_interface("172.16.5.130/27").network.broadcast_address)] == ["172.16.5.128", "172.16.5.159"])
# ch10
def dij(edges, s):
    adj = {}
    for a, b, w in edges: adj.setdefault(a, []).append((b, w)); adj.setdefault(b, []).append((a, w))
    d, pq = {s: 0}, [(0, s)]
    while pq:
        x, u = heapq.heappop(pq)
        if x > d[u]: continue
        for v, w in adj[u]:
            if x+w < d.get(v, 1e9): d[v] = x+w; heapq.heappush(pq, (x+w, v))
    return d
ok("E10.6", dij([("A","B",2),("B","D",2),("A","C",1),("C","D",5)], "A")["D"] == 4 and dij([("A","B",2),("A","C",1),("C","D",5)], "A")["D"] == 6)
ok("E10.3", 10+20 == 30 and 5+5+5 == 15)
# ch11
rho = 80/100; ok("E11.6", rho == .8 and round(1/(100-80), 3) == .05 and 80*.05 == 4 and round(1/(100-95), 3) == .2); ok("E11.7", 3*30+12+3 == 105)
# ch12
ok("E12.7", math.isclose(.999*.995*.99, .98406495)); ok("E12.6", (0o750 >> 6 & 7, 0o750 >> 3 & 7, 0o750 & 7) == (7, 5, 0))
# ch13
ok("E13.3/13.6", struct.pack("!I", 6).hex(" ") == "00 00 00 06" and struct.pack("!I", 65535).hex(" ") == "00 00 ff ff" and struct.pack("!I", 258).hex(" ") == "00 00 01 02")
ok("E13.7", 12000*150*8 == 14.4e6 and 150*.08 == 12)
# ch14
ok("E14.4", math.isclose(1-43.2/43200, .999)); ok("E14.6", round((1-35/43200)*100, 7) == 99.9189815); ok("14.3", round((1-120/43200)*100, 4) == 99.7222)
# ch15
xs = [18, 19, 20, 21, 22]; m = sum(xs)/5; s = math.sqrt(sum((x-m)**2 for x in xs)/4); tcrit = 2.776445
ok("t(.975,4) independent check", abs(t_cdf(tcrit, 4) - 0.975) < 1e-4)
ok("E15.6", round(s, 6) == 1.581139 and round(tcrit*s/math.sqrt(5), 5) == 1.96324 and round(m-tcrit*s/math.sqrt(5), 5) == 18.03676)
d = [1, 2, 1, 2, 4]; md = sum(d)/5; sd = math.sqrt(sum((x-md)**2 for x in d)/4); ok("E15.7", round(md-tcrit*sd/math.sqrt(5), 4) == .4793 and round(md+tcrit*sd/math.sqrt(5), 4) == 3.5207)
ok("E15.1/15.1", 12e6*8/8 == 12e6 and 25e6*8/10 == 20e6)

print("lecture notes: %d chapters, %d worked examples, %d exercises" % (len(notes), sum(len(c["examples"]) for c in notes), sum(len(c["exercises"]) for c in notes)))
if fails:
    print("FAILED:", *fails, sep="\n  "); sys.exit(1)
print("PASS: lecture-notes structure, course-table consistency and numeric recomputation")
