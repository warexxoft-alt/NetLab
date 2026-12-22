"""
tools/import_assessment.py - one-off importer: converts the lecturer package's Word documents into JSON.

    python tools/import_assessment.py <path-to>/deliverables  [--out assessment]

Reads CPE451_UG_PG_Question_Bank.docx, CPE451_Examination_Papers.docx, CPE451_Marking_Schemes.docx
(needs pandoc on PATH) and writes graded_bank.json, papers.json, marking.json.  The JSON files are committed
with the platform, so pandoc is only needed if you re-import.
"""
import json, re, subprocess, sys, os

def text(path):
    return subprocess.run(["pandoc", path, "-t", "plain", "--wrap=none"], capture_output=True, text=True, check=True).stdout

def blocks(t):
    return [b.strip() for b in re.split(r"\n\s*\n", t) if b.strip()]

def parse_bank(path):
    items, ch, ch_title, clos, level = [], None, None, [], None
    cur = None
    for b in blocks(text(path)):
        m = re.match(r"Chapter (\d+) (.+)$", b)
        if m: ch, ch_title = int(m.group(1)), m.group(2); continue
        m = re.match(r"Learning alignment\.\s*(.+)$", b)
        if m: clos = re.findall(r"CLO\d+", m.group(1)); continue
        if b.startswith("Undergraduate core"): level = "UG core"; continue
        if b.startswith("Postgraduate analysis"): level = "PG extension"; continue
        m = re.match(r"(UG|PG)(\d+)\.(\d+)$", b)
        if m: cur = dict(id=b, chapter=ch, chapter_title=ch_title, clos=clos, level=level, number=int(m.group(3))); items.append(cur); continue
        m = re.match(r"Question \[(\d+) marks?\]\.\s*(.+)$", b, re.S)
        if m and cur is not None: cur["marks"], cur["question"] = int(m.group(1)), m.group(2).replace("\n", " "); continue
        m = re.match(r"Solution guidance\.\s*(.+)$", b, re.S)
        if m and cur is not None: cur["guidance"] = m.group(1).replace("\n", " "); continue
    return items

def parse_papers(path):
    papers, cur, q = [], None, None
    for b in blocks(text(path)):
        if re.match(r"(Undergraduate Examination Paper [AB]|Postgraduate Analytical Examination|Practical Examination)$", b):
            cur = dict(title=b, level=None, minutes=None, total=None, instructions="", questions=[]); papers.append(cur); q = None; continue
        if cur is None: continue
        m = re.match(r"Level: (.+?)\. Time: (\d+) minutes\. Total: (\d+) marks\.(.*)$", b, re.S)
        if m: cur.update(level=m.group(1), minutes=int(m.group(2)), total=int(m.group(3)), instructions=m.group(4).strip()); continue
        m = re.match(r"Question (\d+)$", b)
        if m: q = dict(number=int(m.group(1)), parts=[]); cur["questions"].append(q); continue
        m = re.match(r"\(([a-z])\) (.+) \[(\d+) marks?\]$", b, re.S)
        if m and q is not None: q["parts"].append(dict(part=m.group(1), text=m.group(2).replace("\n", " "), marks=int(m.group(3)))); continue
        if cur and not cur["questions"]: cur["instructions"] += " " + b.replace("\n", " ")
    return papers

def parse_marking(path):
    docs, cur, q, part = [], None, None, None
    for b in blocks(text(path)):
        if re.match(r"(Undergraduate Examination Paper [AB]|Postgraduate Analytical Examination|Practical Examination)$", b):
            cur = dict(title=b, total=None, questions=[]); docs.append(cur); q = part = None; continue
        if cur is None: continue
        m = re.match(r"Total (\d+) marks", b)
        if m: cur["total"] = int(m.group(1)); continue
        m = re.match(r"Question (\d+)$", b)
        if m: q = dict(number=int(m.group(1)), parts=[]); cur["questions"].append(q); continue
        m = re.match(r"Part ([a-z]) (\d+) marks?$", b)
        if m: part = dict(part=m.group(1), marks=int(m.group(2)), task="", answer="", credits=[]); q["parts"].append(part); continue
        if part is None: continue
        m = re.match(r"Task\.\s*(.+)$", b, re.S)
        if m: part["task"] = m.group(1).replace("\n", " "); continue
        m = re.match(r"Model answer\.\s*(.+)$", b, re.S)
        if m: part["answer"] = m.group(1).replace("\n", " "); continue
        m = re.match(r"Credit\.\s*(.+?)\s+(\d+)$", b, re.S)
        if m: part["credits"].append(dict(criterion=m.group(1).replace("\n", " "), marks=int(m.group(2)))); continue
    return docs

if __name__ == "__main__":
    src = sys.argv[1]; out = "assessment"
    if "--out" in sys.argv: out = sys.argv[sys.argv.index("--out") + 1]
    os.makedirs(out, exist_ok=True)
    for name, fn, f in (("graded_bank.json", parse_bank, "CPE451_UG_PG_Question_Bank.docx"), ("papers.json", parse_papers, "CPE451_Examination_Papers.docx"), ("marking.json", parse_marking, "CPE451_Marking_Schemes.docx")):
        data = fn(os.path.join(src, f)); json.dump(data, open(os.path.join(out, name), "w", encoding="utf-8"), indent=1, ensure_ascii=False); print(name, len(data))


def import_slides(pptx_path, out_dir):
    """Extract slide titles/text/speaker notes (needs python-pptx). Chapter slides are labelled 'CHAPTER NN'."""
    from pptx import Presentation
    pr, items, chapter = Presentation(pptx_path), [], None
    for i, s in enumerate(pr.slides, 1):
        texts = [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
        m = next((re.match(r"CHAPTER (\d+)", t) for t in texts if re.match(r"CHAPTER (\d+)", t)), None)
        chapter = int(m.group(1)) if m else None
        rest = [t for t in texts if not re.match(r"CHAPTER \d+", t)]
        notes = s.notes_slide.notes_text_frame.text.strip() if s.has_notes_slide else ""
        items.append(dict(number=i, chapter=chapter, title=(rest[0] if rest else "")[:120].replace("\n", " "), text=" | ".join(rest)[:600].replace("\n", " "), notes=notes))
    json.dump(items, open(os.path.join(out_dir, "slides.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return items
