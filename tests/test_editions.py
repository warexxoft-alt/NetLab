"""The student edition must not contain answer keys, papers, guidance or speaker notes - and must still work."""
import json, os, shutil, subprocess, sys, tempfile
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

def build(tmp):
    dst = os.path.join(tmp, "student")
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build_student_edition.py"), dst], capture_output=True, text=True)
    assert p.returncode == 0, p.stderr
    return dst

def test_student_edition_strips_lecturer_material_but_runs():
    tmp = tempfile.mkdtemp()
    try:
        dst = build(tmp)
        assert open(os.path.join(dst, "edition.txt")).read().strip() == "student"
        for gone in ("assessment/marking.json", "assessment/papers.json", "tests", "tools", "realtools/captures/answer_keys.json"):
            assert not os.path.exists(os.path.join(dst, gone)), gone
        bank = json.load(open(os.path.join(dst, "assessment", "graded_bank.json"), encoding="utf-8"))
        assert len(bank) == 150 and all("guidance" not in x for x in bank)
        assert all(s["notes"] == "" for s in json.load(open(os.path.join(dst, "assessment", "slides.json"), encoding="utf-8")))
        # no answer-key text survives anywhere in the student tree's JSON
        key_phrase = "Solution guidance"
        for dp, _, fs in os.walk(os.path.join(dst, "assessment")):
            for f in fs:
                assert key_phrase not in open(os.path.join(dp, f), encoding="utf-8").read(), f
        assert os.path.exists(os.path.join(dst, "realtools", "captures", "05_tcp_loss_recovery.pcap"))      # captures stay; only the key goes
        code = ("import assessment as a, problem_bank as pb, labs; "
                "assert a.edition()=='student' and a.marking() is None and a.papers() is None and not a.lecturer_unlocked(); "
                "assert len(pb.BANK)==500 and len(labs.LABS)==45 and all('guidance' not in x for x in a.graded_bank()); print('ok')")
        p = subprocess.run([sys.executable, "-c", code], cwd=dst, capture_output=True, text=True, timeout=120)
        assert p.returncode == 0 and "ok" in p.stdout, p.stderr[-500:]
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

def test_lecturer_edition_default_and_grade_arithmetic():
    sys.path.insert(0, ROOT)
    import assessment as a
    os.environ.pop("CPE451_EDITION", None); os.environ.pop("CPE451_PASSCODE", None)
    assert a.edition() == "lecturer" and a.lecturer_unlocked()
    os.environ["CPE451_PASSCODE"] = "x"
    try:
        assert not a.lecturer_unlocked("") and a.lecturer_unlocked("x")
    finally:
        os.environ.pop("CPE451_PASSCODE", None)
    assert a.grade(10, 20, 70)["total"] == 100 and a.grade(0, 0, 0)["total"] == 0
    for bad in ((11, 0, 0), (0, 21, 0), (0, 0, 71), (-1, 0, 0)):
        try: a.grade(*bad); assert False, bad
        except ValueError: pass

if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS ", n)
            except Exception as e: fails += 1; print("FAIL ", n, type(e).__name__, str(e)[:400])
    sys.exit(1 if fails else 0)
