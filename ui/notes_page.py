"""Lecture Notes page: chapter notes, worked examples, exercises with solutions, glossary and formula sheet."""
import streamlit as st

import labs as L
import lecture_notes as N
from problem_bank import BANK


def _items(items, key, solution_label="Solution"):
    for it in items:
        with st.expander(it["title"]):
            if it["problem"]:
                st.markdown(f"**Problem.** {it['problem']}")
            show = st.checkbox("Show solution", key=f"{key}_{it['title'][:12]}")
            if show:
                st.markdown(f"**{solution_label}.** {it['solution']}")


def page_notes():
    st.header("Lecture Notes")
    st.caption("Condensed from the CPE 451 teaching textbook (15 chapters, 105 worked examples, 75 exercises). "
               "Worked examples and exercise answers are checked by an automated test that recomputes their numbers.")
    q = st.text_input("Search all notes (e.g. 'syndrome', 'VLSM', 'RTO')", key="notes_q")
    if q:
        hits = N.search(q)
        st.write(f"{len(hits)} match(es)")
        for n, sec, snip in hits:
            st.markdown(f"**{'Appendix' if n == 0 else 'Ch ' + str(n)} - {sec}**  \n{snip}")
        st.divider()
    opts = list(range(1, 16)) + [0]
    n = st.selectbox("Chapter", opts, format_func=lambda c: "Appendix - formula sheet, glossary, report structure" if c == 0 else f"{c}. {N.load_chapter(c)['title']}", key="notes_ch")
    ch = N.load_chapter(n)
    if n == 0:
        for name, body in ch["sections"].items():
            with st.expander(name, expanded=name in ("Formula sheet", "Glossary")):
                st.markdown(body)
    else:
        st.caption(f"Learning outcomes: {' '.join(ch['clos'])}   |   Teaching weeks: {ch['weeks']}")
        names = [s for s in N.SECTION_ORDER if s in ch["sections"]] + [s for s in ch["sections"] if s not in N.SECTION_ORDER] + ["Practice in this app"]
        for tab, name in zip(st.tabs(names), names):
            with tab:
                if name == "Worked examples":
                    _items(ch["examples"], f"ex{n}")
                elif name == "Exercises":
                    st.caption("Attempt each exercise before opening the solution.")
                    _items(ch["exercises"], f"xs{n}")
                elif name == "Practice in this app":
                    labs = L.labs_for_chapter(n)
                    st.markdown(f"**Labs for this chapter:** " + (", ".join(f"{l.id} ({l.title})" for l in labs) or "none"))
                    st.markdown(f"**Generated problems:** {sum(1 for p in BANK if p.chapter == n)}  |  use *Problem Bank*, *Graded Bank* and *Lab Practice* in the sidebar.")
                    st.markdown(f"**Case dataset:** `ch{n:02d}_*.csv` - open it in *Datasets*.")
                else:
                    st.markdown(ch["sections"][name])
        st.download_button("Download this chapter (.md)", ch["text"], f"cpe451_notes_ch{n:02d}.md", key=f"dlch{n}")
    st.download_button("Download all lecture notes (.md)", N.all_markdown(), "cpe451_lecture_notes.md", key="dlall")
