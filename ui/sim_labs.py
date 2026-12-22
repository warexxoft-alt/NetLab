"""NetLab simulation labs: data transmission, error detection, protocol configuration."""
import streamlit as st

from netlab import pages as NP


def page_sim_labs():
    t1, t2, t3 = st.tabs(["Sim Lab 1 - Data transmission", "Sim Lab 2 - Error detection", "Sim Lab 3 - Protocol configuration"])
    with t1:
        NP.page_data_transmission()
    with t2:
        NP.page_error_detection()
    with t3:
        NP.page_protocol_lab()
