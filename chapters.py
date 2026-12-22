"""
chapters.py - canonical course structure for the integrated platform.

Source of truth: CPE451 Complete Teaching Package (revised 31 Oct 2026) - the 15-chapter expanded textbook,
its course-learning-outcome (CLO) table and its 15-week teaching plan.

The platform previously followed an EARLIER 15-chapter layout (practical textbook v5 / lecturer package v2).
Every problem template and lab keeps a `legacy_chapter` so material can be traced back to that layout;
LEGACY_CHAPTERS documents it and TEMPLATE_CHAPTER / LAB_CHAPTER give the re-keying.
"""
from typing import Dict, List

CHAPTERS: Dict[int, str] = {
    1: "Foundations of Data Communication",
    2: "Signals, Transmission Media and Communication Modes",
    3: "Serial Transmission, Synchronisation and Efficiency",
    4: "Protocols, OSI and TCP/IP Architecture",
    5: "Transport Protocols, Session Services and Reliable Delivery",
    6: "Error Detection, Forward Correction and Feedback Control",
    7: "Lossless Compression: Huffman and Adaptive Coding",
    8: "Local Area Networks, Medium Access and Metropolitan Networks",
    9: "IPv4, IPv6 and Subnet Design",
    10: "Routing, Name Services and Automatic Configuration",
    11: "Peer Systems, Client-Server Design and Transactions",
    12: "Network Operating Systems and Shared Services",
    13: "Internet, Intranet Services and Network Programming",
    14: "System Administration, Security, Backup and Recovery",
    15: "Performance, Troubleshooting, Emerging Trends and Design Project",
}

# --- CLO table (textbook "Course learning outcomes"): outcome -> capability, main chapters
CLO_TABLE: Dict[str, dict] = {
    "CLO1": dict(capability="Explain fundamentals and modes", chapters=[1, 2]),
    "CLO2": dict(capability="Apply transmission and synchronisation distinctions", chapters=[2, 3]),
    "CLO3": dict(capability="Describe OSI and Internet protocol functions", chapters=[4, 5, 10, 13]),
    "CLO4": dict(capability="Analyse error control and compression", chapters=[6, 7]),
    "CLO5": dict(capability="Design a LAN and implement basic protocols", chapters=[4, 8]),
    "CLO6": dict(capability="Evaluate topologies and communication methods", chapters=[1, 2, 3, 5, 7, 8, 15]),
    "CLO7": dict(capability="Apply client-server OS and transaction knowledge", chapters=[11, 12, 13]),
    "CLO8": dict(capability="Configure addressing and routing", chapters=[9, 10]),
    "CLO9": dict(capability="Assess performance, reliability and security", chapters=[5, 6, 12, 14, 15]),
    "CLO10": dict(capability="Create, troubleshoot and secure practical networks", chapters=[9, 11, 13, 14, 15]),
}


def clos_for(ch: int) -> List[str]:
    return [c for c, d in CLO_TABLE.items() if ch in d["chapters"]]


# --- 15-week teaching plan (textbook table): weeks -> chapters
WEEK_PLAN = [
    ("1-2", [1], "Development, source data, simple networks and topology design"),
    ("3", [2], "Signals, directional modes, codes and media choice"),
    ("4-5", [3], "Serial and parallel transfer, synchronisation and efficiency"),
    ("6", [6, 7], "Detection, checksum and compression principles (introduction)"),
    ("7-8", [4], "OSI, Internet stack, addressing and encapsulation"),
    ("9", [5, 10], "Transport, sessions, standards and routing concepts (introduction)"),
    ("10-11", [6, 7], "FEC, ARQ, CRC, block codes and Huffman methods"),
    ("12", [8], "Ethernet, token access, FDDI, WLANs and MANs"),
    ("13", [11], "Client-server design, interfaces and transactions"),
    ("14", [12], "Network OS functions and historical comparisons"),
    ("15", [9, 10, 13, 14, 15], "IPv4/IPv6, Internet services, security and project presentation (synthesis)"),
]


def weeks_for(ch: int) -> str:
    w = [wk for wk, chs, _ in WEEK_PLAN if ch in chs]
    return "Weeks " + ", ".join(w)


# --- the EARLIER layout the platform followed (practical textbook v5 / lecturer package v2)
LEGACY_CHAPTERS: Dict[int, str] = {
    1: "Foundations of Data Communication", 2: "Transmission Fundamentals, Codes and Modulation",
    3: "Parallel and Serial Transmission, Synchronization and Efficiency", 4: "Introduction to Error Detection and Data Compression",
    5: "Protocols and Layered Architecture", 6: "Transport, Session and Network Layer Services; IEEE 802 Standards",
    7: "Error Control Coding", 8: "Data Compression: Huffman and Dynamic Huffman Coding", 9: "LAN Access Methods, Standards and MANs",
    10: "Peer-to-Peer and Client-Server Computing", 11: "Network Operating Systems and Information Network Software",
    12: "The Internet, IP Addressing, IPv4 and IPv6", 13: "Internet Services, Programming, Intranets, Administration and Security",
    14: "Emerging Trends, Performance Measurement and Troubleshooting", 15: "Course Project, Laboratory Plan and Examination Practice",
}

# --- re-keying of problem templates whose topic sits in a DIFFERENT chapter of the new textbook.
# (templates not listed keep a 1:1 chapter: old 1,2,3 -> new 1,2,3 and old 12 -> new 9)
TEMPLATE_CHAPTER: Dict[str, int] = {
    # old 4 (error detection intro & compression)
    "c4_parity": 6, "c4_parity2d": 6, "c4_pardet": 6, "c4_csum": 6, "c4_cverify": 6, "c4_undet": 6, "c4_ferr": 6,
    "c4_rle": 7, "c4_entropy": 7,
    # old 5 (protocols & layering)
    "c5_encap": 4, "c5_seg": 4, "c5_osi": 4, "c5_pdu": 4, "c5_port": 4, "c5_ws": 4, "c5_v6": 4, "c5_http": 13,
    # old 6 (transport/session/network/IEEE 802)
    "c6_seq": 5, "c6_win": 5, "c6_rto": 5, "c6_ss": 5, "c6_tu": 5, "c6_chk": 5, "c6_wrap": 5,
    "c6_hdr": 9, "c6_net": 9, "c6_802": 4,
    # old 7 (error control coding) -> new 6
    "c7_henc": 6, "c7_hdec": 6, "c7_hr": 6, "c7_dmin": 6, "c7_crcgen": 6, "c7_crcchk": 6, "c7_sw": 6, "c7_win": 6, "c7_arq": 6, "c7_gbn": 6,
    # old 8 (Huffman) -> new 7
    "c8_total": 7, "c8_eff": 7, "c8_kraft": 7, "c8_dec": 7, "c8_be": 7, "c8_adapt": 7, "c8_ratio": 7, "c8_min": 7, "c8_nodes": 7,
    # old 9 (LAN access) -> new 8
    "c9_aloha": 8, "c9_minf": 8, "c9_eff": 8, "c9_back": 8, "c9_tr": 8, "c9_teff": 8, "c9_fddi": 8, "c9_man": 8, "c9_hub": 8, "c9_pers": 8,
    # old 10 (P2P / client-server)
    "c10_series": 14, "c10_par": 14, "c10_nines": 14, "c10_mm1": 11, "c10_tier": 11, "c10_cache": 11, "c10_p2p": 11, "c10_idem": 11, "c10_acid": 11, "c10_sock": 13,
    # old 11 (NOS)
    "c11_perm": 12, "c11_eff": 12, "c11_umask": 12, "c11_share": 12, "c11_nos": 12, "c11_grow": 12,
    "c11_raid": 14, "c11_bak": 14, "c11_rto": 14, "c11_out": 14,
    # old 12 (Internet/IP) -> new 9 (all)
    **{n: 9 for n in ("c12_mask", "c12_hosts", "c12_which", "c12_vlsm", "c12_sum", "c12_lpm", "c12_frag", "c12_v6", "c12_v6sub", "c12_priv", "c12_same")},
    # old 13 (Internet services/programming/security)
    "c13_dns": 10, "c13_dnsmsg": 10, "c13_dhcp": 10, "c13_http": 13, "c13_web": 13, "c13_mtu": 13, "c13_b64": 13,
    "c13_brute": 14, "c13_rsa": 14, "c13_hash": 14, "c13_auth": 14, "c13_acl": 14,
    # old 14 (performance / troubleshooting / emerging)
    "c14_bdp": 3, "c14_mtbf": 14, "c14_little": 15, "c14_mm1q": 15, "c14_ping": 15, "c14_loss": 15, "c14_ts": 15, "c14_iot": 15, "c14_trace": 15, "c14_ci": 15, "c14_budget": 15,
    # old 15 (project / exam practice)
    "c15_ports": 8, "c15_cable": 8, "c15_uplink": 8, "c15_prefix": 9, "c15_parent": 9, "c15_gw": 9, "c15_cost": 15, "c15_marks": 15, "c15_e2e": 1, "c15_arq": 6,
}

# --- lab re-keying: old chapter -> new chapter for each of the 30 original labs
LAB_CHAPTER: Dict[str, int] = {
    "L01": 1, "L02": 1, "L03": 2, "L04": 2, "L05": 3, "L06": 3, "L07": 6, "L08": 7, "L09": 4, "L10": 4,
    "L11": 5, "L12": 9, "L13": 6, "L14": 6, "L15": 7, "L16": 7, "L17": 8, "L18": 8, "L19": 13, "L20": 11,
    "L21": 12, "L22": 14, "L23": 10, "L24": 9, "L25": 10, "L26": 13, "L27": 15, "L28": 15, "L29": 15, "L30": 15,
}


# --- crosswalk of the lab numbering used by every uploaded source to the platform labs (L01-L40)
# (source, lab number, title, platform labs that cover it).  An empty list is a GAP, stated openly.
LAB_CROSSWALK = [
    ("CEN 451 manual", "Lab 0", "Environment Setup", ["L00"]),
    ("CEN 451 manual", "Lab 1", "Data Representation and Transmission Modes", ["L03", "L04"]),
    ("CEN 451 manual", "Lab 2", "Line Coding and Modulation", ["L04", "L03"]),
    ("CEN 451 manual", "Lab 3", "Serial/Parallel Transmission, Synchronisation and Efficiency", ["L05", "L06"]),
    ("CEN 451 manual", "Lab 4", "Error Detection - Parity, Checksum and CRC", ["L07"]),
    ("CEN 451 manual", "Lab 5", "Error Correction (Hamming) and ARQ", ["L13", "L14"]),
    ("CEN 451 manual", "Lab 6", "Huffman and Dynamic Huffman Coding", ["L15", "L16"]),
    ("CEN 451 manual", "Lab 7", "Ethernet LAN and Switching", ["L31", "L43", "L17", "L18"]),
    ("CEN 451 manual", "Lab 8", "IPv4/IPv6 Addressing and Subnetting", ["L12", "L24"]),
    ("CEN 451 manual", "Lab 9", "Routing - Static, RIP and OSPF", ["L32", "L33", "L34", "L44", "L23"]),
    ("CEN 451 manual", "Lab 10", "Protocol Analysis with Wireshark", ["L41", "L42", "L09", "L10"]),
    ("CEN 451 manual", "Lab 11", "Client-Server and Peer-to-Peer Programming", ["L19", "L38", "L20"]),
    ("CEN 451 manual", "Lab 12", "Network Services and NOS Administration", ["L21", "L25", "L39", "L26"]),
    ("CEN 451 manual", "Lab 13", "Performance Evaluation and Troubleshooting", ["L27", "L28", "L30", "L37"]),
    ("CEN 451 manual", "Lab 14", "Network Security", ["L43", "L35", "L40", "L21"]),
    ("CEN 451 manual", "Lab 15", "Capstone - Design a LAN / Client-Server Network", ["L29"]),
    ("Lab manual v7", "Lab 1", "Introduction to Network Simulation Tools and Basic Topology Design", ["L00", "L02", "L43", "L29", "L31"]),
    ("Lab manual v7", "Lab 2", "Modes of Data Transmission, Synchronization and Efficiency", ["L05", "L06", "L03"]),
    ("Lab manual v7", "Lab 3", "Error Detection - Parity, Checksum and CRC (Python)", ["L07"]),
    ("Lab manual v7", "Lab 4", "Data Compression - Huffman and Dynamic Huffman", ["L15", "L16"]),
    ("Lab manual v7", "Lab 5", "Protocol Analysis and OSI/TCP-IP with Wireshark", ["L41", "L42", "L09", "L10"]),
    ("Lab manual v7", "Lab 6", "IP Addressing, Subnetting, VLSM and IPv4 Configuration", ["L12", "L24"]),
    ("Lab manual v7", "Lab 7", "Basic LAN Design, Switching and Static Routing", ["L31", "L43", "L32", "L29"]),
    ("Lab manual v7", "Lab 8", "Dynamic Routing Protocols - RIP and OSPF", ["L33", "L34", "L44", "L23"]),
    ("Lab manual v7", "Lab 9", "Client-Server Architecture, DHCP, DNS and Basic Services", ["L19", "L25", "L35", "L38"]),
    ("Lab manual v7", "Lab 10", "Performance Measurement, Troubleshooting and Security Basics", ["L27", "L28", "L30", "L40"]),
    ("Complete package", "L1", "VLANs and router-on-a-stick", ["L31"]),
    ("Complete package", "L2", "Static routing", ["L32"]),
    ("Complete package", "L3", "RIPv2", ["L33"]),
    ("Complete package", "L4", "Single-area OSPF", ["L34"]),
    ("Complete package", "L5", "DHCP and dual-stack policy", ["L35"]),
    ("Complete package", "L6", "Executed teaching models", ["L36"]),
]
# Honest coverage notes for the gaps / partial coverage above
CROSSWALK_NOTES = {
    ("CEN 451 manual", "Lab 0"): "Covered by L00 (installation guide for all three tools + environment checker). The guide follows vendor documentation checked on 2026-11-13; the authoring tool could not install the tools itself.",
    ("CEN 451 manual", "Lab 2"): "Line coding is practised (L04); analogue modulation (ASK/FSK/PSK waveforms) appears only as bit-rate/baud problems - no dedicated modulation lab.",
    ("CEN 451 manual", "Lab 7"): "Switch learning is covered by problems (n8_learn) and the L31 device lab; there is no executable switch simulator.",
    ("CEN 451 manual", "Lab 11"): "Client-server is practised with real sockets (L19, L38); peer-to-peer appears only as a calculation (distribution time) - no P2P programming lab.",
    ("CEN 451 manual", "Lab 12"): "NOS administration is modelled (permissions, DHCP/DNS behaviour); real Windows/Linux server administration needs a VM.",
}
