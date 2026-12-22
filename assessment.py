"""
assessment.py - access to the imported assessment material (graded bank, papers, marking schemes, slide index)
with a LECTURER / STUDENT edition split.

The package README says marking schemes and the answer bank must stay out of candidate distributions.
  * 'lecturer' edition (default): everything is available; the app additionally asks for a passcode if CPE451_PASSCODE is set.
  * 'student' edition (built by tools/build_student_edition.py): marking.json and papers.json are absent, the graded bank has
    no solution guidance and the slide index has no speaker notes.  Absent data is reported, never faked.
This is access control by CONTENT REMOVAL in the student build; the in-app passcode alone is not a security boundary.
"""
import json
import os
from typing import List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ADIR = os.path.join(HERE, "assessment")


def edition() -> str:
    env = os.environ.get("CPE451_EDITION")
    if env:
        return env.strip().lower()
    f = os.path.join(HERE, "edition.txt")
    return open(f).read().strip().lower() if os.path.exists(f) else "lecturer"


def _load(name: str):
    p = os.path.join(ADIR, name)
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else None


def graded_bank() -> List[dict]:
    return _load("graded_bank.json") or []


def papers() -> Optional[List[dict]]:
    return _load("papers.json")


def marking() -> Optional[List[dict]]:
    return _load("marking.json")


def slides() -> List[dict]:
    return _load("slides.json") or []


def lecturer_unlocked(entered: str = "") -> bool:
    """Lecturer features need the lecturer edition and, if CPE451_PASSCODE is set, the matching passcode."""
    if edition() != "lecturer":
        return False
    code = os.environ.get("CPE451_PASSCODE", "")
    return (entered == code) if code else True


def grade(ca: float, practical: float, final: float) -> dict:
    """Course total from the package's scheme: continuous assessment 10 + practical 20 + final examination 70 = 100."""
    for name, v, mx in (("ca", ca, 10), ("practical", practical, 20), ("final", final, 70)):
        if not 0 <= v <= mx:
            raise ValueError(f"{name} must be between 0 and {mx}")
    total = ca + practical + final
    return {"total": round(total, 2), "ca": ca, "practical": practical, "final": final}
