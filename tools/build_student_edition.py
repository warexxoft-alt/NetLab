"""
Build a student-facing copy of the platform with lecturer-only material REMOVED.

    python tools/build_student_edition.py ../cpe451_student

Removes: tests/, tools/, assessment/marking.json, assessment/papers.json, solution guidance in the graded bank,
speaker notes in the slide index, and the package's case-analysis answer scripts are kept (they are datasets/models).
Writes edition.txt = student.  The student edition still contains the generated-problem solutions and lab reference
solutions by design (self-study); delete `exports/` and use the in-app switches if you want to withhold those too.
"""
import json, os, shutil, sys

src = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dst = sys.argv[1] if len(sys.argv) > 1 else src + "_student"
if os.path.exists(dst):
    shutil.rmtree(dst)
shutil.copytree(src, dst, ignore=shutil.ignore_patterns("tests", "tools", "legacy", "run_all_tests.py", "__pycache__", "*.db", "*.zip", "RECONCILIATION_EVIDENCE*"))
for f in ("marking.json", "papers.json"):
    p = os.path.join(dst, "assessment", f)
    if os.path.exists(p):
        os.remove(p)
p = os.path.join(dst, "assessment", "graded_bank.json")
bank = json.load(open(p, encoding="utf-8"))
for x in bank:
    x.pop("guidance", None)
json.dump(bank, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
p = os.path.join(dst, "assessment", "slides.json")
sl = json.load(open(p, encoding="utf-8"))
for x in sl:
    x["notes"] = ""
json.dump(sl, open(p, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
ak = os.path.join(dst, "realtools", "captures", "answer_keys.json")
if os.path.exists(ak):
    os.remove(ak)                        # casebook ground truth (the capture files themselves stay)
open(os.path.join(dst, "edition.txt"), "w").write("student\n")
print("student edition written to", dst)
