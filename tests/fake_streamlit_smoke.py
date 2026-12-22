"""Smoke-test app.py on every page with a minimal fake 'streamlit' module (real Streamlit is not installed here).
This checks that the script executes and every code path it reaches runs without exceptions; it does not test the browser UI."""
import contextlib, os, runpy, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
PAGE = os.environ.get("PAGE", ""); PRESS = os.environ.get("PRESS") == "1"

ST = None
class Ctx:
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __getattr__(self, n):
        f = getattr(ST, n, None) if ST is not None and n not in ("sidebar",) else None
        return f if f else (lambda *a, **k: None)
class SS(dict):
    __getattr__ = dict.get
    def __setattr__(self, k, v): self[k] = v
def first(opts): return list(opts)[0]
def mk():
    st = types.ModuleType("streamlit"); st.session_state = SS()
    st.cache_data = lambda *a, **k: (a[0] if a and callable(a[0]) else (lambda f: f))
    def radio(label, options, **k):
        return next((o for o in options if PAGE and PAGE in o), first(options))
    def columns(spec, **k): return [Ctx() for _ in range(spec if isinstance(spec, int) else len(spec))]
    def tabs(names): return [Ctx() for _ in names]
    st.radio = radio; st.columns = columns; st.tabs = tabs
    st.selectbox = lambda l, options, **k: first(options) if len(list(options)) else None
    st.multiselect = lambda l, options, default=None, **k: default or []
    st.text_input = lambda l, value="", **k: value if "answer" not in l.lower() else ("42" if PRESS else "")
    st.text_area = lambda l, value="", **k: value
    st.number_input = lambda l, mn=0, mx=0, value=0, **k: value
    st.slider = lambda l, mn=0, mx=0, value=0, **k: value
    st.checkbox = lambda l, **k: PRESS
    st.button = lambda l, **k: PRESS
    st.download_button = lambda *a, **k: None
    st.sidebar = Ctx(); st.sidebar.radio = radio; st.sidebar.text_input = lambda l, **k: "stu1" if PRESS else ""
    st.expander = lambda *a, **k: Ctx()
    st.rerun = lambda: None
    st.file_uploader = lambda *a, **k: None
    for n in "title header subheader markdown caption write code info warning success error metric dataframe bar_chart line_chart set_page_config text".split():
        setattr(st, n, lambda *a, **k: None)
    st.sidebar.title = lambda *a, **k: None; st.sidebar.caption = lambda *a, **k: None
    global ST; ST = st
    return st
if __name__ == "__main__":
    sys.modules["streamlit"] = mk()
    runpy.run_path(os.path.join(os.path.dirname(__file__), "..", "app.py"), run_name="__main__")
    print("OK", PAGE or "Dashboard", "press" if PRESS else "")
