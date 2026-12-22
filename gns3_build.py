"""
gns3_build.py - build the scenario-B WAN (3 FRR routers + 3 VPCS PCs, OSPF triangle) in a running GNS3 server through its REST API.

    python gns3_build.py --dry-run                         # print the exact API calls, send nothing
    python gns3_build.py --server http://127.0.0.1:3080 --frr-template "FRR"          # GNS3 2.2.x  (/v2, no login by default)
    python gns3_build.py --server http://127.0.0.1:3080 --api v3 --user admin --password ... # GNS3 3.0.x (/v3, token login)

You need: a running GNS3 server, a Docker FRR template (import the 'FRR' appliance from the GNS3 marketplace/registry), and the built-in
VPCS template. Routers need three Docker adapters; this script sets `adapters = 3` after creating each router (nodes must be stopped).

STATUS: written from the GNS3 REST documentation and exercised ONLY against the mock server in tests/ (request shape, node/adapter/link
consistency). It has NOT been run against a live GNS3 server in the build environment. If your GNS3 version rejects a call, the error
text from the server is printed unchanged: fix the call here or build the topology by hand using lab L44's table.
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from typing import Dict, List, Optional

import netmodel as N


class Gns3Error(RuntimeError):
    pass


class Gns3Client:
    def __init__(self, server: str = "http://127.0.0.1:3080", api: str = "v2", user: Optional[str] = None, password: Optional[str] = None, dry_run: bool = False):
        self.base, self.api, self.dry, self.token = server.rstrip("/") + f"/{api}", api, dry_run, None
        self.calls: List[dict] = []
        if api == "v3" and user and not dry_run:
            self._login(user, password or "")

    def _login(self, user: str, password: str) -> None:
        data = f"username={user}&password={password}".encode()
        req = urllib.request.Request(self.base + "/access/users/login", data=data, headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
        self.token = json.loads(self._open(req))["access_token"]

    def _open(self, req) -> bytes:
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            raise Gns3Error(f"{req.get_method()} {req.full_url} -> HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from None
        except urllib.error.URLError as e:
            raise Gns3Error(f"cannot reach the GNS3 server at {self.base}: {e.reason}") from None

    def call(self, method: str, path: str, body: Optional[dict] = None):
        self.calls.append(dict(method=method, path=path, body=body))
        if self.dry:
            return {"project_id": "DRY-PROJECT", "node_id": f"DRY-NODE-{len(self.calls)}", "template_id": f"DRY-TEMPLATE-{len(self.calls)}", "link_id": f"DRY-LINK-{len(self.calls)}"}
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        req = urllib.request.Request(self.base + path, data=json.dumps(body).encode() if body is not None else None, headers=headers, method=method)
        raw = self._open(req)
        return json.loads(raw) if raw else {}

    def find_template(self, pattern: str, kind: Optional[str] = None) -> str:
        if self.dry:
            return f"TEMPLATE<{pattern}>"
        for t in self.call("GET", "/templates"):
            if re.search(pattern, t.get("name", ""), re.I) and (kind is None or t.get("template_type") == kind):
                return t["template_id"]
        have = ", ".join(sorted(t.get("name", "?") for t in self.call("GET", "/templates")))
        raise Gns3Error(f"no template matching /{pattern}/ (kind={kind}). Installed templates: {have}. Import the FRR appliance first.")


def build_wan(c: Gns3Client, project: str = "CPE451-WAN-Failover", frr: str = r"^frr", vpcs: str = r"^vpcs$", start: bool = False) -> Dict[str, dict]:
    """Create nodes, set adapters, wire links exactly as in netmodel.WAN, optionally start everything."""
    c.call("GET", "/version")
    pid = c.call("POST", "/projects", {"name": project})["project_id"]
    t_frr, t_vpcs = c.find_template(frr, "docker"), c.find_template(vpcs, "vpcs")
    pos = {"R1": (0, -120), "R2": (-220, 80), "R3": (220, 80), "PC1": (0, -280), "PC2": (-380, 200), "PC3": (380, 200)}
    nodes: Dict[str, dict] = {}
    for r in N.WAN["routers"]:
        n = c.call("POST", f"/projects/{pid}/templates/{t_frr}", {"x": pos[r][0], "y": pos[r][1]})
        c.call("PUT", f"/projects/{pid}/nodes/{n['node_id']}", {"name": r, "properties": {"adapters": 3}})
        nodes[r] = dict(id=n["node_id"], kind="docker", adapters=3)
    for p in N.WAN["pcs"]:
        n = c.call("POST", f"/projects/{pid}/templates/{t_vpcs}", {"x": pos[p][0], "y": pos[p][1]})
        c.call("PUT", f"/projects/{pid}/nodes/{n['node_id']}", {"name": p})
        nodes[p] = dict(id=n["node_id"], kind="vpcs", adapters=1)
    adapter = lambda ifn: int(ifn.replace("eth", ""))
    wires = [(p, 0, r, 0) for p, (r, _a, _g) in N.WAN["pcs"].items()]
    wires += [(a, adapter(ia), b, adapter(ib)) for a, ia, _aa, b, ib, _ab, _cost in N.WAN["links"]]
    for a, pa, b, pb in wires:
        c.call("POST", f"/projects/{pid}/links", {"nodes": [dict(node_id=nodes[a]["id"], adapter_number=pa, port_number=0), dict(node_id=nodes[b]["id"], adapter_number=pb, port_number=0)]})
    if start:
        c.call("POST", f"/projects/{pid}/nodes/start", {})
    return dict(project_id=pid, nodes=nodes, wires=[f"{a}.{'e' if a.startswith('PC') else 'eth'}{pa} <-> {b}.eth{pb}" for a, pa, b, pb in wires])


def console_table(c: Gns3Client, project_id: str) -> List[dict]:
    """Console host/port of every node (telnet here to paste the rendered configs)."""
    return [dict(name=n["name"], host=n.get("console_host"), port=n.get("console"), status=n.get("status")) for n in c.call("GET", f"/projects/{project_id}/nodes")]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[1])
    ap.add_argument("--server", default="http://127.0.0.1:3080")
    ap.add_argument("--api", default="v2", choices=["v2", "v3"])
    ap.add_argument("--user"); ap.add_argument("--password")
    ap.add_argument("--project", default="CPE451-WAN-Failover")
    ap.add_argument("--frr-template", default=r"^frr"); ap.add_argument("--vpcs-template", default=r"^vpcs$")
    ap.add_argument("--start", action="store_true"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    c = Gns3Client(a.server, a.api, a.user, a.password, a.dry_run)
    try:
        res = build_wan(c, a.project, a.frr_template, a.vpcs_template, a.start)
    except Gns3Error as e:
        print("ERROR:", e, file=sys.stderr)
        return 1
    if a.dry_run:
        for x in c.calls:
            print(x["method"], x["path"], json.dumps(x["body"]) if x["body"] is not None else "")
    print("wires:", *res["wires"], sep="\n  ")
    return 0


if __name__ == "__main__":
    sys.exit(main())
