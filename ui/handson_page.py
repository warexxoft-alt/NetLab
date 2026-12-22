"""Hands-on projects page (50 simulations) with the project-to-lab map."""
import pandas as pd
import streamlit as st

import labs as L
from netlab import handson as H
from problem_bank import BANK


def page_handson():
    t1, t2 = st.tabs(["Run a project", "Project map (chapter / lab / problems)"])
    with t1:
        H.page_handson()
    with t2:
        rows = []
        for cat, projs in H.CATEGORIES.items():
            for p in projs:
                code = p.split()[0]; lab = L.get_lab(H.PROJECT_LAB[code])
                rows.append({"Project": p, "Category": cat, "Lab": lab.id, "Lab title": lab.title, "Chapter": lab.chapter,
                             "Problems in bank for that chapter": sum(1 for x in BANK if x.chapter == lab.chapter)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
        st.caption("Reconciliation: the original simulator implemented about 15 of its 50 projects; all 50 are now working models, "
                   "each tied to the platform lab and chapter that teach the same concept.")
