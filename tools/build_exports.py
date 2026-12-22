"""Regenerate exports/ (problems CSV/JSON/Markdown, lab manual, crosswalk CSV) from the live code."""
import csv, io, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import labs, problem_bank as pb
from chapters import CROSSWALK_NOTES, LAB_CROSSWALK
out = os.path.join(ROOT, "exports"); os.makedirs(out, exist_ok=True)
open(os.path.join(out, "cpe451_problems_500.csv"), "w", encoding="utf-8", newline="").write(pb.to_csv())
open(os.path.join(out, "cpe451_problems_500.json"), "w", encoding="utf-8").write(pb.to_json())
open(os.path.join(out, "cpe451_problems_500.md"), "w", encoding="utf-8").write(pb.to_markdown())
open(os.path.join(out, "cpe451_lab_manual.md"), "w", encoding="utf-8").write(labs.manual_markdown())
buf = io.StringIO(); w = csv.writer(buf); w.writerow(["source", "their_lab", "title", "platform_labs", "note"])
for s, n, t, ls in LAB_CROSSWALK: w.writerow([s, n, t, " ".join(ls) or "(gap)", CROSSWALK_NOTES.get((s, n), "")])
open(os.path.join(out, "lab_crosswalk.csv"), "w", encoding="utf-8", newline="").write(buf.getvalue())
print({f: os.path.getsize(os.path.join(out, f)) // 1024 for f in sorted(os.listdir(out))})
