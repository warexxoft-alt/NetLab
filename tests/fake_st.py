"""Minimal fake 'streamlit' for headless tests: widgets return their default values; output calls are recorded."""
import types


class SS(dict):
    __getattr__ = dict.get
    def __setattr__(self, k, v): self[k] = v


class Fake:
    def __init__(self, root=None):
        self._root = root or self
        if root is None: self.calls, self.html = [], []
    def __enter__(self): return self
    def __exit__(self, *a): return False
    def __iter__(self): return iter([Fake(self._root) for _ in range(12)])
    def __getitem__(self, i): return Fake(self._root)
    # --- widgets with real defaults
    def number_input(self, label, mn=0, mx=0, value=0, *a, **k): return value
    def slider(self, label, mn=0, mx=0, value=0, *a, **k): return value
    def select_slider(self, label, options=(), value=None, **k): return value if value is not None else list(options)[0]
    def text_input(self, label, value="", *a, **k): return value
    def text_area(self, label, value="", *a, **k): return value
    def checkbox(self, label, value=False, *a, **k): return value
    def selectbox(self, label, options=(), index=0, *a, **k):
        o = list(options); return o[index if isinstance(index, int) and index < len(o) else 0] if o else None
    def radio(self, label, options=(), index=0, *a, **k): return list(options)[index if isinstance(index, int) else 0]
    def multiselect(self, label, options=(), default=None, *a, **k): return list(default) if default is not None else []
    def data_editor(self, df, *a, **k): return df
    def button(self, *a, **k): return self._root.press
    def download_button(self, label, data=None, *a, **k): self._root.calls.append(('download', label)); return False
    def caption(self, text='', *a, **k): self._root.calls.append(('caption', text)); return Fake(self._root)
    def error(self, text='', *a, **k): self._root.calls.append(('error', text)); return Fake(self._root)
    def warning(self, text='', *a, **k): self._root.calls.append(('warning', text)); return Fake(self._root)
    def form_submit_button(self, *a, **k): return False
    def file_uploader(self, *a, **k): return None
    def columns(self, spec, **k): return [Fake(self._root) for _ in range(spec if isinstance(spec, int) else len(spec))]
    def tabs(self, names): return [Fake(self._root) for _ in names]
    def expander(self, *a, **k): return Fake(self._root)
    def container(self, *a, **k): return Fake(self._root)
    def spinner(self, *a, **k): return Fake(self._root)
    def stop(self): raise SystemExit
    def rerun(self): return None
    def __getattr__(self, name):
        if name.startswith("_"): raise AttributeError(name)
        return lambda *a, **k: Fake(self._root)


def install(press=False):
    import sys
    f = Fake(); f.press = press
    st = types.ModuleType("streamlit")
    for n in dir(Fake):
        if not n.startswith("_"): setattr(st, n, getattr(f, n))
    st.session_state = SS(); st.sidebar = Fake(f); st.sidebar.press = press
    st.cache_data = lambda *a, **k: (a[0] if a and callable(a[0]) else (lambda fn: fn))
    st.cache_resource = st.cache_data
    st.components = types.SimpleNamespace(v1=types.SimpleNamespace(html=lambda src, **k: f.html.append(src)))
    st._fake_root = f
    st.__getattr__ = lambda n: getattr(f, n)
    sys.modules["streamlit"] = st
    return st
