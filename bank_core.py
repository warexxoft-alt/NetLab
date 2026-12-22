"""
bank_core.py - engine for the CPE 451 problem bank.

Every problem is produced by a *template* (a small Python function that draws
parameters from a seeded random generator, computes the solution with code and
writes out the worked steps).  Because solutions are computed rather than typed,
they are reproducible and can be unit-tested.

Conventions (matching the course review report):
  * networking units are decimal: 1 kbit = 10^3 bit, 1 Mbit = 10^6 bit, 1 MB = 10^6 byte
  * signal propagation speed is 2 x 10^8 m/s unless stated otherwise
  * all data are hypothetical / synthetic teaching values
"""
from __future__ import annotations

import math
import random
import re
import zlib
from dataclasses import dataclass, field, asdict
from typing import Callable, Dict, List, Optional

from chapters import CHAPTERS, TEMPLATE_CHAPTER, clos_for, weeks_for   # canonical structure (see chapters.py)

# chapter quotas sum to exactly 500; sized to template availability and textbook coverage
QUOTA: Dict[int, int] = {1: 32, 2: 32, 3: 34, 4: 28, 5: 33, 6: 40, 7: 32, 8: 38, 9: 44, 10: 34, 11: 31, 12: 28, 13: 30, 14: 36, 15: 28}
assert sum(QUOTA.values()) == 500, sum(QUOTA.values())

DIFF_RANK = {"Basic": 0, "Intermediate": 1, "Advanced": 2}
LEVEL_OF = {"Basic": "UG core", "Intermediate": "UG core", "Advanced": "PG extension"}

PROP_SPEED = 2e8  # m/s


# --------------------------------------------------------------------------- formatting
def fmt(x, n: int = 4) -> str:
    """Format a number to n significant digits without scientific notation when sensible."""
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, int):
        return f"{x:,}" if abs(x) >= 100000 else str(x)
    if x == 0:
        return "0"
    ax = abs(x)
    if ax < 1e-3 or ax >= 1e12:
        return f"{x:.{n}g}"
    digits = max(0, n - 1 - int(math.floor(math.log10(ax))))
    s = f"{x:.{digits}f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return s


def out(q, steps, ans, num=None, unit="", tol=0.01, accept=()):
    return dict(q=q, steps=list(steps), ans=ans, num=num, unit=unit, tol=tol, accept=list(accept))


# --------------------------------------------------------------------------- dataclass
@dataclass
class Problem:
    id: str
    gid: str
    chapter: int
    chapter_title: str
    weeks: str
    clos: List[str]
    legacy_chapter: int      # chapter in the earlier layout; 0 = topic added by the 2026-10-31 package
    topic: str
    difficulty: str
    level: str
    question: str
    steps: List[str]
    answer: str
    answer_num: Optional[float]
    unit: str
    tol: float
    accept: List[str]
    template: str
    seed: int

    def as_dict(self):
        return asdict(self)


@dataclass
class Spec:
    name: str
    chapter: int
    topic: str
    difficulty: str
    fn: Callable
    legacy: int = 0


TEMPLATES: List[Spec] = []


def tpl(chapter: int, topic: str, difficulty: str):
    """Register a template. Old-style names (cN_*) are re-keyed to the new chapter via TEMPLATE_CHAPTER and keep
    their original chapter as `legacy`; new-style names (nN_*) are written directly against the new chapters."""
    def deco(fn):
        new_style = fn.__name__.startswith("n")
        ch = chapter if new_style else TEMPLATE_CHAPTER.get(fn.__name__, chapter)
        TEMPLATES.append(Spec(fn.__name__, ch, topic, difficulty, fn, 0 if new_style else chapter))
        return fn
    return deco


def _rng(name: str, k: int) -> random.Random:
    return random.Random(zlib.crc32(f"{name}:{k}".encode()))


def _make(spec: Spec, seed_key: int, pid="", gid="") -> Problem:
    r = _rng(spec.name, seed_key)
    d = spec.fn(r)
    return Problem(
        id=pid, gid=gid, chapter=spec.chapter, chapter_title=CHAPTERS[spec.chapter],
        weeks=weeks_for(spec.chapter), clos=clos_for(spec.chapter), legacy_chapter=spec.legacy, topic=spec.topic, difficulty=spec.difficulty,
        level=LEVEL_OF[spec.difficulty], question=d["q"], steps=d["steps"], answer=d["ans"],
        answer_num=d["num"], unit=d["unit"], tol=d["tol"], accept=d["accept"],
        template=spec.name, seed=seed_key,
    )


def build_bank() -> List[Problem]:
    """Deterministically build exactly 500 problems.

    Within each chapter the quota is shared round-robin across the chapter's templates, never asking a template for
    more distinct instances than it can produce (capacity found by probing 200 seeds)."""
    bank: List[Problem] = []
    for ch in sorted(CHAPTERS):
        specs = [s for s in TEMPLATES if s.chapter == ch]
        if not specs:
            raise RuntimeError(f"no templates for chapter {ch}")
        pools = []                                    # per template: list of distinct (seed, problem)
        for spec in specs:
            seen, items = set(), []
            for k in range(200):
                p = _make(spec, k)
                if p.question not in seen:
                    seen.add(p.question)
                    items.append(p)
            pools.append(items)
        n = QUOTA[ch]
        if sum(len(x) for x in pools) < n:
            raise RuntimeError(f"chapter {ch}: templates can supply only {sum(len(x) for x in pools)} of {n}")
        taken = [0] * len(specs)
        total = 0
        while total < n:
            for i in range(len(specs)):
                if total < n and taken[i] < len(pools[i]):
                    taken[i] += 1
                    total += 1
        chapter_items = []
        for i, spec in enumerate(specs):
            for p in pools[i][:taken[i]]:
                chapter_items.append((DIFF_RANK[spec.difficulty], i, p))
        chapter_items.sort(key=lambda t: (t[0], t[1], t[2].seed))
        for j, (_, _, p) in enumerate(chapter_items, 1):
            p.id = f"C{ch:02d}-{j:02d}"
            bank.append(p)
    for g, p in enumerate(bank, 1):
        p.gid = f"P{g:03d}"
    return bank


_BANK: Optional[List[Problem]] = None


def get_bank() -> List[Problem]:
    global _BANK
    if _BANK is None:
        _BANK = build_bank()
    return _BANK


def regenerate(p: Problem, bump: int) -> Problem:
    """A fresh numerical variant of the same template (for extra practice)."""
    spec = next(s for s in TEMPLATES if s.name == p.template)
    q = _make(spec, 10_000 + p.seed * 17 + bump, pid=p.id, gid=p.gid)
    return q


# --------------------------------------------------------------------------- answer checking
def norm_text(s: str) -> str:
    s = s.strip().lower().rstrip(".")
    return re.sub(r"[\s\"']+", "", s)


_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?")


def parse_num(s: str) -> Optional[float]:
    s = s.lower().replace(",", "").replace("x10^", "e").replace("×10^", "e").replace(" ", "")
    m = _NUM.search(s)
    return float(m.group()) if m else None


def check_answer(p: Problem, given: str):
    """Return (is_correct, feedback)."""
    if given is None or not given.strip():
        return False, "Enter an answer first."
    if p.answer_num is not None:
        v = parse_num(given)
        if v is None:
            return False, "Please enter a number (units optional)."
        tol = max(p.tol * abs(p.answer_num), 1e-12) if p.tol > 0 else 1e-9
        ok = abs(v - p.answer_num) <= tol
        return ok, ("Correct." if ok else "Not quite - check your units and rounding, then compare with the worked solution.")
    ok = norm_text(given) in {norm_text(p.answer)} | {norm_text(a) for a in p.accept}
    return ok, ("Correct." if ok else "Not quite - compare with the worked solution.")


# --------------------------------------------------------------------------- shared maths helpers
def binom_tail(n: int, p: float, k: int) -> float:
    """P(X > k) for X ~ Binomial(n, p)."""
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k + 1, n + 1))


def csum16(words):
    s = 0
    for w in words:
        s += w
        s = (s & 0xFFFF) + (s >> 16)
    return (~s) & 0xFFFF


def xor_div_remainder(data_bits: str, gen_bits: str) -> str:
    """Remainder of data(x)*x^r divided by generator g(x) over GF(2); r = len(gen)-1."""
    r = len(gen_bits) - 1
    work = [int(b) for b in data_bits + "0" * r]
    g = [int(b) for b in gen_bits]
    for i in range(len(data_bits)):
        if work[i]:
            for j in range(len(g)):
                work[i + j] ^= g[j]
    return "".join(map(str, work[-r:]))


def bits_to_str(v: int, w: int) -> str:
    return format(v, f"0{w}b")
