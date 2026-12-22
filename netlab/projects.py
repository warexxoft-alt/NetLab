"""500 design projects = 50 sector templates x 10 deployment variants (generated, not hand-typed)."""
import copy
import math

from .knowledge import SERVICES

# Template tuple: (name, clients, switches, routers, servers, printers, APs, vlans,
#                  services, security, topology, firewall, dmz)
BASE = "DHCP,DNS,NAT,NTP"
STD = BASE + ",SSH,Syslog"
ENT = STD + ",SNMP,OSPF"
_RAW = [
 ("Home Office LAN", 4, 1, 1, 0, 1, 1, 1, BASE, "Basic", "Star / Tree", 0, 0),
 ("Small Office LAN", 10, 1, 1, 1, 1, 1, 2, STD + ",SMB File Share", "Standard", "Star / Tree", 0, 0),
 ("Internet Cafe", 30, 2, 1, 1, 1, 1, 2, STD + ",HTTP/HTTPS", "Standard", "Star / Tree", 1, 0),
 ("University Computer Lab", 40, 2, 1, 2, 1, 1, 2, STD + ",HTTP/HTTPS,SMB File Share", "Standard", "Star / Tree", 1, 0),
 ("Secondary School Network", 60, 3, 1, 2, 2, 2, 3, STD + ",HTTP/HTTPS,WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Primary School ICT Room", 25, 1, 1, 1, 1, 1, 1, BASE + ",HTTP/HTTPS", "Basic", "Star / Tree", 0, 0),
 ("Library Network", 35, 2, 1, 2, 2, 3, 3, STD + ",SQL Database,WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Medical Clinic", 15, 2, 1, 2, 2, 2, 3, STD + ",SQL Database,WPA3 Wi-Fi", "Hardened", "Star / Tree", 1, 0),
 ("Hospital Ward Network", 80, 4, 2, 4, 4, 6, 4, ENT + ",SQL Database,802.1X/RADIUS,WPA3 Wi-Fi", "Hardened", "Dual-homed (redundant)", 1, 1),
 ("Pharmacy Branch", 8, 1, 1, 1, 2, 1, 2, STD + ",SQL Database", "Standard", "Star / Tree", 1, 0),
 ("Law Firm Office", 25, 2, 1, 2, 3, 2, 2, STD + ",SMB File Share,IPsec VPN", "Hardened", "Star / Tree", 1, 0),
 ("Accounting Firm", 20, 2, 1, 2, 2, 2, 2, STD + ",SQL Database,IPsec VPN", "Hardened", "Star / Tree", 1, 0),
 ("Bank Branch", 40, 3, 2, 4, 3, 2, 4, ENT + ",SQL Database,IPsec VPN,802.1X/RADIUS", "Hardened", "Dual-homed (redundant)", 1, 1),
 ("Microfinance Office", 15, 1, 1, 1, 2, 1, 2, STD + ",SQL Database,IPsec VPN", "Standard", "Star / Tree", 1, 0),
 ("Retail Shop POS Network", 6, 1, 1, 1, 2, 1, 2, STD + ",SQL Database", "Standard", "Star / Tree", 1, 0),
 ("Supermarket", 30, 3, 1, 2, 3, 3, 3, STD + ",SQL Database,RTSP CCTV,WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Restaurant & POS", 10, 1, 1, 1, 3, 2, 2, STD + ",WPA3 Wi-Fi", "Standard", "Star / Tree", 0, 0),
 ("Hotel with Guest Wi-Fi", 50, 4, 1, 3, 3, 12, 4, STD + ",SIP VoIP,WPA3 Wi-Fi,SQL Database", "Standard", "Star / Tree", 1, 0),
 ("Church / Community Hall", 8, 1, 1, 1, 1, 2, 1, BASE + ",WPA3 Wi-Fi", "Basic", "Star / Tree", 0, 0),
 ("Call Centre", 100, 5, 2, 3, 2, 4, 4, ENT + ",SIP VoIP,SQL Database", "Standard", "Dual-homed (redundant)", 1, 0),
 ("Software Development Studio", 30, 2, 1, 4, 1, 3, 3, STD + ",HTTP/HTTPS,SQL Database,SFTP", "Standard", "Star / Tree", 1, 1),
 ("Media Production House", 25, 2, 1, 3, 2, 2, 2, STD + ",SMB File Share,SFTP", "Standard", "Star / Tree", 1, 0),
 ("Print Shop", 12, 1, 1, 1, 6, 1, 2, STD + ",IPP Printing,SMB File Share", "Standard", "Star / Tree", 0, 0),
 ("Engineering CAD Lab", 35, 2, 1, 2, 2, 1, 2, STD + ",SMB File Share,SFTP", "Standard", "Star / Tree", 1, 0),
 ("Research Laboratory", 30, 3, 1, 4, 2, 3, 3, ENT + ",SFTP,SQL Database", "Hardened", "Ring", 1, 0),
 ("Mini Data Centre", 10, 4, 2, 20, 0, 0, 2, ENT + ",HTTP/HTTPS,SQL Database,SFTP", "Hardened", "Dual-homed (redundant)", 1, 1),
 ("Web Hosting Server Room", 6, 3, 2, 15, 0, 0, 2, ENT + ",HTTP/HTTPS,SQL Database,SMTP/IMAP", "Hardened", "Dual-homed (redundant)", 1, 1),
 ("Campus Hostel Network", 120, 6, 1, 2, 1, 10, 4, STD + ",WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Government Local Office", 45, 3, 1, 3, 4, 3, 3, ENT + ",SQL Database,IPsec VPN", "Hardened", "Star / Tree", 1, 0),
 ("Police Station Network", 40, 3, 2, 4, 3, 3, 4, ENT + ",SQL Database,RTSP CCTV,IPsec VPN", "Hardened", "Dual-homed (redundant)", 1, 0),
 ("Airport Check-in Counters", 40, 3, 2, 3, 6, 4, 3, ENT + ",SQL Database,802.1X/RADIUS", "Hardened", "Dual-homed (redundant)", 1, 0),
 ("Port Terminal Office", 55, 4, 2, 4, 3, 4, 3, ENT + ",SQL Database,IPsec VPN", "Hardened", "Ring", 1, 0),
 ("Oil & Gas Field Office", 35, 3, 2, 3, 2, 3, 3, ENT + ",IPsec VPN,SQL Database", "Hardened", "Ring", 1, 0),
 ("Factory Floor Network", 40, 4, 1, 3, 2, 4, 3, ENT + ",SQL Database", "Hardened", "Ring", 1, 0),
 ("Warehouse & Inventory", 25, 3, 1, 2, 4, 5, 2, STD + ",SQL Database,WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Smart Home LAN", 12, 1, 1, 1, 1, 2, 2, BASE + ",WPA3 Wi-Fi,RTSP CCTV", "Standard", "Star / Tree", 1, 0),
 ("Smart Building (IoT)", 60, 4, 1, 3, 2, 8, 4, ENT + ",WPA3 Wi-Fi,RTSP CCTV", "Hardened", "Star / Tree", 1, 0),
 ("CCTV Surveillance Network", 8, 3, 1, 2, 0, 0, 2, STD + ",RTSP CCTV", "Hardened", "Star / Tree", 1, 0),
 ("Telecom Customer Care Centre", 70, 4, 2, 3, 2, 3, 3, ENT + ",SIP VoIP,SQL Database", "Standard", "Dual-homed (redundant)", 1, 0),
 ("E-Learning Centre", 50, 3, 1, 3, 2, 4, 3, STD + ",HTTP/HTTPS,SQL Database,WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 1),
 ("Training Institute", 45, 3, 1, 2, 2, 3, 3, STD + ",HTTP/HTTPS,WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Co-working Space", 40, 3, 1, 2, 3, 6, 3, STD + ",WPA3 Wi-Fi,802.1X/RADIUS", "Standard", "Star / Tree", 1, 0),
 ("Startup Office", 15, 1, 1, 2, 1, 2, 2, STD + ",HTTP/HTTPS,SFTP", "Standard", "Star / Tree", 1, 0),
 ("Radio / TV Studio", 30, 3, 1, 3, 2, 2, 3, STD + ",SMB File Share,SIP VoIP", "Standard", "Star / Tree", 1, 0),
 ("Courier & Logistics Hub", 28, 2, 1, 2, 4, 3, 2, STD + ",SQL Database,IPsec VPN", "Standard", "Star / Tree", 1, 0),
 ("Multi-Branch Enterprise HQ", 200, 8, 3, 8, 8, 10, 6, ENT + ",SQL Database,IPsec VPN,802.1X/RADIUS,WPA3 Wi-Fi", "Hardened", "Dual-homed (redundant)", 1, 1),
 ("Branch Office with VPN", 20, 2, 1, 1, 2, 2, 2, STD + ",IPsec VPN,SMB File Share", "Standard", "Star / Tree", 1, 0),
 ("Disaster Recovery Site", 10, 3, 2, 10, 1, 1, 2, ENT + ",SQL Database,IPsec VPN,SFTP", "Hardened", "Dual-homed (redundant)", 1, 1),
 ("Exhibition / Conference Centre", 30, 3, 1, 2, 3, 15, 3, STD + ",WPA3 Wi-Fi", "Standard", "Star / Tree", 1, 0),
 ("Capstone: Campus LAN with DMZ", 80, 5, 2, 6, 3, 6, 4, ENT + ",HTTP/HTTPS,SQL Database,SMTP/IMAP,SFTP,WPA3 Wi-Fi", "Hardened", "Dual-homed (redundant)", 1, 1),
]


# ---------------------------------------------------------------------------
# Sector of each template (same order as _RAW)
# ---------------------------------------------------------------------------
SECTOR_OF = [
    "Home & Small Business", "Home & Small Business", "Retail & Hospitality", "Education", "Education",
    "Education", "Education", "Healthcare", "Healthcare", "Healthcare",
    "Finance & Professional", "Finance & Professional", "Finance & Professional", "Finance & Professional", "Retail & Hospitality",
    "Retail & Hospitality", "Retail & Hospitality", "Retail & Hospitality", "Home & Small Business", "Enterprise & IT",
    "Enterprise & IT", "Media & Creative", "Media & Creative", "Industry & Energy", "Data Centre & Hosting",
    "Data Centre & Hosting", "Data Centre & Hosting", "Education", "Public Sector & Transport", "Public Sector & Transport",
    "Public Sector & Transport", "Public Sector & Transport", "Industry & Energy", "Industry & Energy", "Industry & Energy",
    "IoT & Smart Spaces", "IoT & Smart Spaces", "IoT & Smart Spaces", "Enterprise & IT", "Education",
    "Education", "Enterprise & IT", "Enterprise & IT", "Media & Creative", "Public Sector & Transport",
    "Enterprise & IT", "Enterprise & IT", "Data Centre & Hosting", "Retail & Hospitality", "Education",
]
assert len(SECTOR_OF) == len(_RAW) == 50
SECTORS = sorted(set(SECTOR_OF))

LIMITS = dict(clients=1000, switches=40, routers=8, servers=100, printers=50, aps=50, vlans=10)  # = UI widget maxima
_SEC = ["Basic", "Standard", "Hardened"]
_BUDGET_KEEP = {"DHCP", "DNS", "NAT", "NTP", "SSH", "WPA3 Wi-Fi", "SMB File Share", "IPP Printing", "HTTP/HTTPS", "SQL Database"}


# ---------------------------------------------------------------------------
# Helpers + the 10 deployment variants
# ---------------------------------------------------------------------------
def _add(p, *names):
    p["services"] = list(dict.fromkeys(p["services"] + list(names)))


def _min_sec(p, level):
    if _SEC.index(p["security"]) < _SEC.index(level): p["security"] = level


def _scale(p, key, k, lo=1):
    if p[key]: p[key] = max(lo, round(p[key] * k))


def v_starter(p):
    _scale(p, "clients", 0.5, 2); _scale(p, "servers", 0.5); _scale(p, "printers", 0.5); _scale(p, "aps", 0.5)
    p.update(routers=1, vlans=max(1, p["vlans"] - 1), topology="Star / Tree", dmz=False)


def v_standard(p):
    pass


def v_expanded(p):
    _scale(p, "clients", 1.5); p["printers"] += 1; p["aps"] += 1
    if p["servers"]: p["servers"] += 1


def v_large(p):
    _scale(p, "clients", 3); p["clients"] = max(p["clients"], 40); p["servers"] = max(2, p["servers"] * 2); p["printers"] = p["printers"] * 2 + 1
    p["aps"] = p["aps"] * 2 + 2; p.update(vlans=p["vlans"] + 2, routers=max(2, p["routers"]), topology="Dual-homed (redundant)", firewall=True)
    _add(p, "OSPF", "SNMP", "Syslog", "SSH"); _min_sec(p, "Standard")


def v_ha(p):
    p.update(routers=max(2, p["routers"]), topology="Dual-homed (redundant)", firewall=True)
    _add(p, "OSPF", "SNMP", "Syslog"); _min_sec(p, "Standard")


def v_secure(p):
    p.update(security="Hardened", firewall=True, vlans=p["vlans"] + 1)
    p["dmz"] = p["dmz"] or p["servers"] >= 2
    _add(p, "802.1X/RADIUS", "Syslog", "SNMP", "SSH", "NTP")


def v_wifi(p):
    _scale(p, "clients", 1.2); p["aps"] = max(4, p["aps"] * 3)
    _add(p, "WPA3 Wi-Fi", "802.1X/RADIUS"); _min_sec(p, "Standard")


def v_vpn(p):
    p.update(firewall=True, routers=max(2, p["routers"]))
    _add(p, "IPsec VPN", "SSH", "NTP", "Syslog"); _min_sec(p, "Standard")


def v_server(p):
    p["servers"] = max(3, p["servers"] * 3)
    _add(p, "SQL Database", "SMB File Share", "SFTP", "SSH")
    p["dmz"] = p["dmz"] or "HTTP/HTTPS" in p["services"]
    p["vlans"] = max(p["vlans"], 2); _min_sec(p, "Standard")


def v_budget(p):
    p.update(routers=1, topology="Star / Tree", firewall=False, dmz=False, vlans=max(1, p["vlans"] - 1))
    p["aps"] = math.ceil(p["aps"] / 2)
    p["services"] = [s for s in p["services"] if s in _BUDGET_KEEP]
    if p["security"] == "Hardened": p["security"] = "Standard"


VARIANTS = [("Starter", v_starter), ("Standard", v_standard), ("Expanded", v_expanded), ("Large", v_large),
            ("High-Availability", v_ha), ("Secure (Hardened)", v_secure), ("Wi-Fi First", v_wifi),
            ("Remote & VPN", v_vpn), ("Server-Centric", v_server), ("Budget", v_budget)]
VARIANT_LABELS = [v[0] for v in VARIANTS]


def _fit_switches(p, ports=24):
    devices = p["clients"] + p["servers"] + p["printers"] + p["aps"] + p["routers"]
    sw = 1
    while sw * ports < devices + 2 * (sw - 1) and sw < LIMITS["switches"]: sw += 1
    return sw


def _finalize(p, keep_switches):
    for k, hi in LIMITS.items():
        p[k] = max(1 if k in ("clients", "switches", "routers", "vlans") else 0, min(int(p[k]), hi))
    p["firewall"], p["dmz"] = bool(p["firewall"]), bool(p["dmz"])
    p["services"] = [s for s in dict.fromkeys(p["services"]) if s in SERVICES and not (s == "OSPF" and p["routers"] < 2)]
    if keep_switches:                                  # hand-tuned template: never fewer switches than ports require
        p["switches"] = max(p["switches"], _fit_switches(p))
    else:
        p["switches"] = _fit_switches(p)
        if p["topology"] != "Star / Tree": p["switches"] = max(p["switches"], 3)
        p["switches"] = min(p["switches"], LIMITS["switches"])
    demand = p["clients"] * 5                       # Mbps at the default 5 Mbps per client
    p["uplink"] = 1 if demand <= 800 else 10 if demand <= 8000 else 40
    return p


def _build():
    out = []
    for bi, t in enumerate(_RAW):
        base = dict(clients=t[1], switches=t[2], routers=t[3], servers=t[4], printers=t[5], aps=t[6], vlans=t[7],
                    services=t[8].split(","), security=t[9], topology=t[10], firewall=bool(t[11]), dmz=bool(t[12]))
        for label, fn in VARIANTS:
            p = copy.deepcopy(base); fn(p); _finalize(p, keep_switches=(label == "Standard"))
            p.update(id=len(out) + 1, name=f"{t[0]} - {label}", base=t[0], sector=SECTOR_OF[bi], variant=label)
            out.append(p)
    return out


PROJECTS = _build()
assert len(PROJECTS) == 500 and len({p["name"] for p in PROJECTS}) == 500
