"""
problem_bank.py - public API of the 500-problem bank.

    from problem_bank import BANK, by_chapter, regenerate, check_answer, summary
"""
from __future__ import annotations

import csv
import io
import json
from collections import Counter
from typing import List

import bank_ch01_05  # noqa: F401  (registers templates)
import bank_ch06_10  # noqa: F401
import bank_ch11_15  # noqa: F401
import bank_new  # noqa: F401  (templates added from the 2026-10-31 package)
from bank_core import (CHAPTERS, Problem, check_answer, get_bank, regenerate)  # noqa: F401

BANK: List[Problem] = get_bank()


def by_chapter(ch: int) -> List[Problem]:
    return [p for p in BANK if p.chapter == ch]


def summary() -> dict:
    return {
        "total": len(BANK),
        "by_chapter": dict(sorted(Counter(p.chapter for p in BANK).items())),
        "by_difficulty": dict(Counter(p.difficulty for p in BANK)),
        "by_level": dict(Counter(p.level for p in BANK)),
        "templates": len({p.template for p in BANK}),
    }


def to_json(problems=None) -> str:
    return json.dumps([p.as_dict() for p in (problems or BANK)], indent=1, ensure_ascii=False)


def to_csv(problems=None) -> str:
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["gid", "id", "chapter", "chapter_title", "weeks", "clos", "legacy_chapter", "topic", "difficulty", "level", "question", "worked_solution", "final_answer", "unit"])
    for p in (problems or BANK):
        w.writerow([p.gid, p.id, p.chapter, p.chapter_title, p.weeks, " ".join(p.clos), p.legacy_chapter, p.topic, p.difficulty, p.level, p.question, " | ".join(p.steps), p.answer, p.unit])
    return buf.getvalue()


def to_markdown(problems=None, with_solutions=True) -> str:
    lines, cur = ["# CPE 451 Problem Bank", ""], None
    for p in (problems or BANK):
        if p.chapter != cur:
            cur = p.chapter
            lines += [f"## Chapter {cur}: {p.chapter_title}", ""]
        lines += [f"**{p.id} ({p.gid}) - {p.topic} [{p.difficulty}, {p.level}]**", "", p.question, ""]
        if with_solutions:
            lines += ["*Solution*", ""] + [f"{i}. {s}" for i, s in enumerate(p.steps, 1)] + ["", f"**Answer: {p.answer}**", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    print(json.dumps(summary(), indent=1))
