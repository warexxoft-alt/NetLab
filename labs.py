"""labs.py - public API for the lab exercises."""
import labs_part1  # noqa: F401
import labs_part2  # noqa: F401
import labs_part3  # noqa: F401  (L37-L40: dataset-driven labs for thin chapters)
import labs_realtools  # noqa: F401  (L00, L41-L44: real Packet Tracer / Wireshark / GNS3 labs)
import labs_package  # noqa: F401  (L31-L36: device and executed-model labs from the 2026-10-31 package)
from bank_core import CHAPTERS
from labs_core import DATA_DIR, LABS, Lab, clean_solution, make_starter, run_code, run_isolated, run_lab  # noqa: F401


def labs_for_chapter(ch):
    return [l for l in LABS if l.chapter == ch]


def get_lab(lab_id):
    return next(l for l in LABS if l.id == lab_id)


def manual_markdown(run=run_lab):
    """Full lab manual as Markdown, with verified outputs. `run` may be a cached wrapper taking a lab id."""
    out = ["# CPE 451 Practical Lab Manual (generated from the platform)", "",
           "Device tracks (Packet Tracer / GNS3 / Wireshark / shell) are templates and were not executed in a native simulator by the authoring tool; validate before use.", ""]
    for lab in LABS:
        res = run(lab) if run is run_lab else run(lab.id)
        out += [f"## {lab.id}: {lab.title}", f"*Chapter {lab.chapter} - {CHAPTERS[lab.chapter]} | {lab.tool} | {lab.level} | {lab.marks} marks*", "", "**Objectives**"]
        out += [f"- {o}" for o in lab.objectives] + ["", "**Background**", "", lab.background, "", "**Procedure**"]
        out += [f"{i}. {s}" for i, s in enumerate(lab.procedure, 1)]
        out += ["", "**Starter code**", "```python", make_starter(lab.code), "```", "**Reference solution**", "```python", clean_solution(lab.code), "```",
                "**Verified output**", "```", res["output"].strip(), "```", "**Exercises and solutions**"]
        for ex_in, ex_out in zip(lab.exercises, res["exercises"]):
            out += [f"- *{ex_in[0]}*", "```python", ex_in[1].strip(), "```", "```", ex_out["output"].strip(), "```"]
        if lab.device_track:
            out += ["**Device track (template)**", "```", lab.device_track, "```"]
        out += ["**Rubric**"] + [f"- {c}: {m}" for c, m in lab.rubric] + [""]
    return "\n".join(out)
