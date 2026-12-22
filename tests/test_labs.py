"""Every lab must run, pass its own assertions, run its exercises, and yield a parseable starter file."""
import ast, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import labs
from bank_core import CHAPTERS

def test_lab_inventory():
    assert len(labs.LABS) == 45
    assert {l.chapter for l in labs.LABS} == set(CHAPTERS)
    assert all(len([l for l in labs.LABS if l.chapter == c]) >= 2 for c in CHAPTERS), "every chapter needs at least two labs"
    assert len({l.id for l in labs.LABS}) == 45
    assert [l.id for l in labs.LABS if l.source == "package"] == ["L31", "L32", "L33", "L34", "L35", "L36"]
    assert [l.package_id for l in labs.LABS if l.source == "package"] == ["L1", "L2", "L3", "L4", "L5", "L6"]
    from chapters import LAB_CHAPTER
    assert all(l.chapter == LAB_CHAPTER[l.id] and l.legacy_chapter > 0 for l in labs.LABS if l.id in LAB_CHAPTER) and len(LAB_CHAPTER) == 30

def test_real_tool_labs_registered_and_chapters():
    ids = {l.id: l for l in labs.LABS}
    assert [i for i in ("L00", "L41", "L42", "L43", "L44") if i not in ids] == []
    assert (ids["L00"].chapter, ids["L41"].chapter, ids["L42"].chapter, ids["L43"].chapter, ids["L44"].chapter) == (1, 4, 15, 9, 10)
    assert all(ids[i].legacy_chapter == 0 and ids[i].source == "platform" for i in ("L00", "L41", "L42", "L43", "L44"))
    assert "Packet Tracer" in ids["L43"].tool and "GNS3" in ids["L44"].tool and "Wireshark" in ids["L41"].tool and "Wireshark" in ids["L42"].tool


def test_package_labs_carry_the_guide_verbatim_and_configs_exist():
    import os
    guide = open(os.path.join(os.path.dirname(__file__), "..", "package", "LAB_GUIDE.md"), encoding="utf-8").read()
    for l in [x for x in labs.LABS if x.source == "package"]:
        assert l.device_track.startswith(f"## {l.package_id} ") and l.device_track in guide, l.id
        assert "Fault exercise" in l.device_track and "screenshot evidence" in l.device_track.lower(), l.id
        for c in l.configs:
            assert os.path.exists(os.path.join(os.path.dirname(__file__), "..", "package", "configs", c)), (l.id, c)

def test_labs_run_and_assert():
    for l in labs.LABS:
        r = labs.run_lab(l)
        assert r["ok"], f"{l.id}\n{r['output'][-800:]}"
        assert r["output"].strip(), l.id
        assert len(r["exercises"]) == len(l.exercises) and all(e["ok"] and e["output"].strip() for e in r["exercises"]), l.id

def test_starters_parse_and_have_todos():
    for l in labs.LABS:
        st = labs.make_starter(l.code)
        ast.parse(st)
        assert "#<<" not in st and "NotImplementedError" in st, l.id          # every lab has a student task
        assert l.rubric and l.marks > 0 and l.objectives and l.procedure, l.id

def test_starters_fail_until_completed():
    """Starter code must NOT silently pass: it should hit a NotImplementedError."""
    for l in labs.LABS:
        ok, out = labs.run_isolated(labs.make_starter(l.code), timeout=15)
        assert not ok and ("NotImplementedError" in out or "did not start" in out), (l.id, out[-300:])

def test_manual_export():
    md = labs.manual_markdown()
    import re
    assert len(re.findall(r"^## L\d+:", md, re.M)) == 45 and "Verified output" in md

if __name__ == "__main__":
    fails = 0
    for n, f in sorted(globals().items()):
        if n.startswith("test_"):
            try: f(); print("PASS ", n)
            except Exception as e: fails += 1; print("FAIL ", n, type(e).__name__, str(e)[:500])
    sys.exit(1 if fails else 0)
