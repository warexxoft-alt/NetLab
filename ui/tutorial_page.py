"""In-app tutorial: renders docs/TUTORIAL.md one section at a time."""
import os
import re

import streamlit as st

from ui.common import HERE

TUTORIAL = os.path.join(HERE, "docs", "TUTORIAL.md")


def sections():
    text = open(TUTORIAL, encoding="utf-8").read()
    parts = re.split(r"^## ", text, flags=re.M)
    return parts[0], [(p.split("\n", 1)[0].strip(), p) for p in parts[1:]]


def page_tutorial():
    st.header("Tutorial - how to use this platform")
    intro, secs = sections()
    st.markdown(intro)
    pick = st.selectbox("Section", ["All sections"] + [t for t, _ in secs], key="tut_sec")
    for title, body in secs:
        if pick in ("All sections", title):
            st.markdown("## " + body)
    st.download_button("Download the tutorial (.md)", open(TUTORIAL, encoding="utf-8").read(), "CPE451_NetLab_Tutorial.md", key="tutdl")
