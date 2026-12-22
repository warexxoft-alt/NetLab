"""Lecture notes loader (Streamlit-free): chapter Markdown files -> structured data, plus search.

File format (lecture_notes/chNN.md): front matter (chapter, title, clos, weeks) then '## ' sections.
'Worked examples' and 'Exercises' contain '### ' items with **Problem.** / **Solution.** parts.
"""
import glob
import os
import re

DIR = os.path.dirname(os.path.abspath(__file__))
SECTION_ORDER = ["Key ideas", "Formulas", "Worked examples", "Case study", "Exercises"]


def _split_front(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError("missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    return meta, m.group(2)


def _sections(body):
    parts = re.split(r"^## (.+)$", body, flags=re.M)
    return {parts[i].strip(): parts[i + 1].strip() for i in range(1, len(parts), 2)}


def _items(body):
    out = []
    for chunk in re.split(r"^### ", body, flags=re.M)[1:]:
        title, _, rest = chunk.partition("\n")
        prob = re.search(r"\*\*Problem\.\*\*\s*(.*?)(?=\n\*\*Solution\.\*\*|\Z)", rest, re.S)
        sol = re.search(r"\*\*Solution\.\*\*\s*(.*)", rest, re.S)
        out.append({"title": title.strip(), "problem": prob.group(1).strip() if prob else "", "solution": sol.group(1).strip() if sol else rest.strip()})
    return out


def chapter_files():
    return sorted(glob.glob(os.path.join(DIR, "ch[0-9][0-9].md")))


def load_chapter(n):
    path = os.path.join(DIR, "appendix.md" if n == 0 else f"ch{n:02d}.md")
    text = open(path, encoding="utf-8").read()
    meta, body = _split_front(text)
    sec = _sections(body)
    return {"chapter": int(meta["chapter"]), "title": meta["title"], "clos": meta["clos"].split(), "weeks": meta["weeks"], "sections": sec,
            "examples": _items(sec.get("Worked examples", "")), "exercises": _items(sec.get("Exercises", "")), "text": text}


def load_all():
    return [load_chapter(n) for n in range(1, 16)]


def search(query, limit=40):
    """Case-insensitive substring search over all notes; returns (chapter, section, snippet)."""
    q, hits = query.strip().lower(), []
    if len(q) < 2:
        return hits
    for n in range(0, 16):
        ch = load_chapter(n)
        for name, body in ch["sections"].items():
            for para in re.split(r"\n\s*\n|\n(?=- |### |\| )", body):
                if q in para.lower():
                    hits.append((n, name, para.strip()[:300]))
                    if len(hits) >= limit:
                        return hits
    return hits


def all_markdown():
    """The whole notes set as one Markdown document (for download)."""
    out = ["# CPE 451 Data Communication and Networks - Lecture Notes (condensed from the teaching textbook)\n"]
    for n in range(1, 16):
        ch = load_chapter(n)
        out.append(f"\n# Chapter {n}. {ch['title']}\n*{' '.join(ch['clos'])} - weeks {ch['weeks']}*\n")
        out += [f"\n## {name}\n{ch['sections'][name]}" for name in SECTION_ORDER if name in ch["sections"]]
        out += [f"\n## {k}\n{v}" for k, v in ch["sections"].items() if k not in SECTION_ORDER]
    out.append("\n# Appendix\n" + load_chapter(0)["text"].split("---\n", 2)[2])
    return "\n".join(out)
