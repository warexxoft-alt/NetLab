"""Generate RECONCILIATION.md from live data (counts, crosswalks) plus the fixed findings text."""
import collections, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import assessment as AS, labs, problem_bank as pb
from chapters import CHAPTERS, CLO_TABLE, CROSSWALK_NOTES, LAB_CROSSWALK, LEGACY_CHAPTERS, clos_for, weeks_for

bank = pb.BANK
gb = AS.graded_bank()
audited_ids = sorted(set(re.findall(r'has\("((?:UG|PG)\d+\.\d+)"', open(os.path.join(ROOT, "tests", "test_package_reconciliation.py"), encoding="utf-8").read())))
n_marking = len(set(re.findall(r"bm\[(A|B|PG), (\d), \"(\w)\"\]", open(os.path.join(ROOT, "tests", "test_package_reconciliation.py"), encoding="utf-8").read())))
new_probs = [p for p in bank if p.legacy_chapter == 0]
L = []
a = L.append
a("# Reconciliation report - CPE 451 Integrated Lab Sections Platform")
a("")
a("Reconciles the platform built in the previous step (500 generated problems, 30 labs, keyed to the *earlier* 15-chapter layout) with the newly supplied "
  "**CPE451 Complete Teaching Package** (31 Oct 2026), and with the earlier uploads (CEN 451 manual, lab manual v7, practical textbook v5, lecturer package v2, review reports, 50-project simulator).")
a("")
a("## 1. Decision")
a("")
a("The Complete Teaching Package is the newest and most complete master set (restructured textbook with a CLO table and 15-week plan, 150 graded items, 4 papers with marking schemes, 15 chapter datasets, 17 device templates, executed teaching models). "
  "Its chapter structure is therefore the **canonical layout** (`chapters.py`). Everything written against the earlier layout was re-keyed and keeps a `legacy_chapter`.")
a("")
a("## 2. What changed in the platform")
a("")
a("| Item | Before | After |")
a("|---|---|---|")
a(f"| Chapter structure | earlier 15-chapter layout | Complete Package layout (titles, CLOs, weeks) |")
a(f"| Generated problems | 500 (146 templates) | {len(bank)} ({len({p.template for p in bank})} templates); {len(new_probs)} problems from {len({p.template for p in new_probs})} new templates; IDs re-issued (C06-xx = chapter 6) |")
a(f"| Official graded items | - | {len(gb)} imported (75 UG x 5 marks, 75 PG x 10 marks), CLO-tagged, guidance lecturer-only |")
a(f"| Papers and marking | - | 4 papers (70/70/100/20) and 4 marking schemes imported and arithmetic-checked; lecturer-only |")
a(f"| Labs | 30 | {len(labs.LABS)}: 30 re-keyed + 6 package labs (L31-L36, device track + runnable static verification) + 4 dataset-driven labs (L37-L40) so every chapter has >= 2 + 5 real-tool labs (L00 environment, L41-L42 Wireshark, L43 Packet Tracer, L44 GNS3) |")
a("| Datasets | 4 (lecturer package v2) | 4 + 15 chapter datasets from the package, with dictionary |")
a("| Device templates | - | 17 .cfg files, parsed and linted; every lab-guide fault exercise reproduced statically |")
a("| Access control | answer keys open to everyone | lecturer / student editions; `tools/build_student_edition.py` removes keys, papers, guidance and speaker notes |")
n_tests = sum(len(re.findall(r"^def test_", open(os.path.join(ROOT, "tests", f), encoding="utf-8").read(), re.M)) for f in os.listdir(os.path.join(ROOT, "tests")) if f.startswith("test_"))
a(f"| Verification | 23 groups | {n_tests} groups in 7 suites (`python run_all_tests.py`) |")
a("")
a("## 3. Chapter crosswalk (earlier layout -> canonical)")
a("")
a("| Earlier ch | Earlier title | Problems now in canonical chapters | Labs |")
a("|---|---|---|---|")
for old, title in LEGACY_CHAPTERS.items():
    ps = [p for p in bank if p.legacy_chapter == old]
    dist = collections.Counter(p.chapter for p in ps)
    labs_ = ", ".join(f"{l.id}->{l.chapter}" for l in labs.LABS if l.legacy_chapter == old)
    a(f"| {old} | {title} | " + ", ".join(f"ch{c}: {n}" for c, n in sorted(dist.items())) + f" | {labs_} |")
a("")
a("## 4. Canonical chapters: coverage")
a("")
a("| Ch | Title | Weeks | CLOs | Generated | New-from-package | Official | Labs |")
a("|---|---|---|---|---|---|---|---|")
for ch, t in CHAPTERS.items():
    ps = [p for p in bank if p.chapter == ch]
    a(f"| {ch} | {t} | {weeks_for(ch)} | {' '.join(clos_for(ch))} | {len(ps)} | {sum(p.legacy_chapter == 0 for p in ps)} | {sum(x['chapter'] == ch for x in gb)} | {', '.join(l.id for l in labs.labs_for_chapter(ch))} |")
a("")
a("## 5. Lab numbering used by each source -> platform labs")
a("")
a("| Source | Their lab | Title | Platform labs | Note |")
a("|---|---|---|---|---|")
for s, n, t, ls in LAB_CROSSWALK:
    a(f"| {s} | {n} | {t} | {', '.join(ls) or '**gap**'} | {CROSSWALK_NOTES.get((s, n), '')} |")
a("")
a("## 6. Findings")
a("")
a("| # | Finding | Where | Severity | Resolution |")
a("|---|---|---|---|---|")
F = [
 ("CEN 451 Lab 0 (environment setup) had no platform lab.", "platform", "Medium (gap)", "L00 added: installation guide for Packet Tracer / Wireshark / GNS3, environment checker (`env_check.py`), simulated-machine tests. Guide follows vendor documentation checked 2026-11-13; the tools could NOT be installed in the authoring environment."),
 ("Packet Tracer `.pkt` files are proprietary and cannot be generated or validated here; Packet Tracer's version cannot be read from outside the program.", "tool limitation", "Design constraint", "Configs rendered from one model + a grader for pasted `show running-config`/command output; Packet Tracer is reported as 'info', never as verified."),
 ("A Catalyst 2960 running-config does not list VLAN names (they live in vlan.dat), so a running-config-only grader would be wrong.", "platform design", "Medium (would mis-grade)", "Grader checks trunk/access/SVI in the running-config and VLAN names from `show vlan brief` output."),
 ("GNS3 has two API lines (2.2.x /v2 without login; 3.0.x /v3 with token login).", "tool limitation", "Medium", "`gns3_build.py` supports both and is tested against a mock server of each; it has NOT run against a live GNS3 (stated in the script and lab)."),
 ("VPCS prints the final trace hop with a leading '*' (destination unreachable on the probe port).", "platform", "Low", "Trace parser fixed after the lab test caught it; covered by tests."),
 ("Two incompatible chapter layouts (e.g. error control = ch7 vs ch6; VLAN/LAN = ch9 vs ch8; IPv4/IPv6 = ch12 vs ch9; DNS/DHCP = ch13 vs ch10).", "platform vs package", "High (breaks every cross-reference)", "Canonical layout adopted; re-keyed with `legacy_chapter`; crosswalk page and table above."),
 ("The platform exposed official-style answer keys to every user, contradicting the package's rule that marking schemes and the answer bank stay out of candidate distributions.", "platform", "High (policy)", "Lecturer/student editions; student build deletes keys, papers, guidance and speaker notes (tested). Generated-problem and lab solutions remain open by design for self-study."),
 ("Troubleshooting lab L30 did not flag a host configured with its subnet's network/broadcast address; the package's chapter-9 dataset has such hosts ('reserved host address').", "platform", "Medium (gap)", "L30 extended and tested against the package dataset."),
 ("Marking key PG Q4b prints half-width 1.520721; 2.776445 x 0.5477226 = 1.5207216 rounds to 1.520722 (truncated, not rounded). The stated interval [.47928, 3.52072] is correct.", "package: marking scheme", "Cosmetic", "Recorded and asserted in the audit; recommend editing the key to 1.520722."),
 ("`case_results.json` stores ch14 event ids as strings ('2') while other chapters store numbers.", "package: results file", "Cosmetic", "Tests compare as text; no change to package data."),
 ("VLAN 20 is named SERVERS in access_vlans.cfg but STAFF in trunk_switch.cfg.", "package: configs", "Low (naming)", "Surfaced by lab L31 and the Config Checker; choose one name before building the topology."),
 ("192.168.10.0/24 and 192.168.30.0/24 are reused with different meanings in L1/L5 (VLAN 10/30) and L2-L4 (three-router LANs).", "package: lab guide", "Low (learner confusion)", "Noted in labs; do not mix topologies."),
 ("Guide labels L5 'textbook chapter 9' while DHCP is taught in chapter 10 (IPv6/ACL parts are chapter 9).", "package: lab guide", "Low", "Kept as stated in the guide; L35 text explains the split."),
 ("DHCP pool has no DNS option; a working lease does not prove name resolution.", "package: configs", "Info (documented design choice)", "Linter reports it as information; L35 exercise states the point."),
 ("CLO table vs the bank's per-chapter CLO alignment.", "package: textbook vs bank", "none", "Identical for all 15 chapters (tested); platform now tags every problem with CLOs and weeks."),
 ("Package scripts regenerate their own datasets and results.", "package: scripts", "none", "Run in a scratch copy: all 15 CSVs byte-identical (seed 451), case_results.json identical, validate_package passes."),
 ("Package algorithms (Hamming, CRC, Huffman, framing) vs platform implementations.", "package vs platform", "none", "Exhaustive equivalence (all 16 Hamming words x 7 errors; 5 generators x 64 CRC inputs; 200 random Huffman texts); framing bytes identical (UG13.3: 258 -> 00 00 01 02)."),
 ("Numerical answers in the package's graded bank and marking schemes.", "package", "none (1 cosmetic, above)", f"{len(audited_ids)} bank items and {n_marking} marking-scheme parts' stated numbers (of 32 parts in the schemes) checked against independent recomputation."),
 ("Earlier echo-server lab relied on one recv() per message (fine for an echo, wrong for records).", "platform", "Low", "L38 added with exact-read framing, size validation and a two-records-one-send demonstration."),
]
for i, (f, w, s, r) in enumerate(F, 1):
    a(f"| {i} | {f} | {w} | {s} | {r} |")
a("")
a("## 7. What the tests prove (and what they do not)")
a("")
a("Run `python run_all_tests.py`:")
a("")
a("- `test_problem_bank.py` (23): structure of all 500; each answer accepted by its own checker; known textbook values; independent re-derivations parsed back out of the question text; mutation-tested.")
a("- `test_new_templates.py` (7): independent re-derivation of the 35 templates added from the package (brute force, Floyd-Warshall, bounded-edge Bellman-Ford, numerical integration of the Student-t density for every t value used).")
a("- `test_labs.py` (6): all 40 labs run and pass their own assertions; every exercise runs; starters fail until completed; package labs carry the guide text verbatim and reference existing configs.")
a("- `test_config_lint.py` (11): templates consistent; each lab-guide fault exercise is detected by the linter/model.")
a("- `test_package_reconciliation.py` (29): A reproducibility, B cross-implementation, C all 15 datasets re-derived with platform code, D structure (CLOs, weeks, paper totals, credit sums), E numeric audit.")
a("- `test_realtools.py` (35): real-tool material - capture files (independent checksum/reader, determinism, corruption detection), casebook analyzer vs construction truth, model and renderings, Packet Tracer grader vs 16 injected faults, GNS3 builder vs a mock v2/v3 server, environment checker on simulated machines, guide-vs-model consistency. Mutation-tested.")
a("- `test_editions.py` (2): student build contains no keys/guidance/notes and still runs; lecturer gating; mark arithmetic.")
a("")
a("**Real-tool material (Packet Tracer / Wireshark / GNS3):** see `realtools/README.md`. Verified: file formats (independent reader and checksum implementation), agreement between construction ground truth and the analyzer for all six captures, rendered configurations parse back to the model, failover paths computed two independent ways, grader behaviour on 16 injected faults, GNS3 request logic against mock servers. **Not verified: acceptance by the real tools** - none of Wireshark, Packet Tracer, GNS3, FRR or IOS could be installed or run in the build environment.")
a("")
a("**Not verified / out of scope of this reconciliation:** the textbook body and its Appendix A solutions (38k words) were read at structure level only; the slide worked examples were indexed, not individually audited; "
  "figures, rendered report PNGs and `render_reports.py` (needs reportlab/PyMuPDF) were not regenerated; no native Packet Tracer/GNS3/IOS/Wireshark execution (the Config Checker is static inspection); "
  "pedagogical quality and wording of questions were not assessed; Streamlit was not installed in the build sandbox, so the UI was exercised against a stub (all pages, both editions, with and without button presses) but not in a real browser.")
a("")
a("## 8. Decisions left for the lecturer")
a("")
a("1. Confirm the Complete Package layout is the one to teach (this report assumes it; the earlier layout remains traceable).")
a("2. Choose one name for VLAN 20 and decide whether L1/L5 and L2-L4 should use different address blocks.")
a("3. Correct the PG Q4b key to 1.520722 (optional).")
a("4. Decide whether student-facing deployments should also withhold generated-problem and lab solutions (they are open by design).")
a("5. Capture native Packet Tracer/GNS3/Wireshark evidence for L31-L35 using the supplied capture record.")
open(os.path.join(ROOT, "RECONCILIATION.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("RECONCILIATION.md written;", len(audited_ids), "bank items audited;", n_marking, "marking parts")
