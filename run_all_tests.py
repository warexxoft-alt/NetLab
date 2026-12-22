"""Run every verification suite:  python run_all_tests.py   (exit code 1 if anything fails)"""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
suites = ["tests/test_problem_bank.py", "tests/test_new_templates.py", "tests/test_labs.py", "tests/test_config_lint.py",
          "tests/test_package_reconciliation.py", "tests/test_realtools.py", "tests/test_editions.py",
          "tests/test_lecture_notes.py", "tests/test_netlab.py", "tests/test_unified_app.py", "tests/test_security.py", "tests/test_toolbridge.py"]
bad = 0
for s in suites:
    p = subprocess.run([sys.executable, os.path.join(ROOT, s)], capture_output=True, text=True, cwd=ROOT, timeout=600)
    passed = sum(l.startswith("PASS") for l in p.stdout.splitlines()); failed = [l for l in p.stdout.splitlines() if l.startswith("FAIL")]
    print(f"{'OK  ' if p.returncode == 0 and not failed else 'FAIL'} {s:42s} {passed} group(s) passed" + (f", {len(failed)} FAILED" if failed else ""))
    for l in failed: print("     ", l[:200])
    bad += bool(failed) or p.returncode != 0
sys.exit(1 if bad else 0)
