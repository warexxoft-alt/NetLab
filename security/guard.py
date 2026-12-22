"""Server-side guards. These are enforced on the server and cannot be bypassed from the browser:
* every st.download_button (all pages, sidebar and columns included) is replaced for non-administrators by a locked notice;
* arbitrary-code execution is available to administrators only."""
import functools

import streamlit as st

from security import audit, policy


def _wrap(orig):
    @functools.wraps(orig)
    def guarded(self, label, *args, **kwargs):
        if policy.can("download"):
            audit.log("download", f"{str(label)[:80]} [{policy.section()}]")
            return orig(self, label, *args, **kwargs)
        audit.log("download_denied", f"{str(label)[:80]} [{policy.section()}]")
        self.caption(f"🔒 {label} - downloads are restricted to administrators.")
        return False
    guarded._cpe451 = True
    return guarded


def install_guards(module=None, dg_classes=None):
    """Idempotent: patches the DeltaGenerator class (covers st.sidebar.*, columns, containers) and the st.download_button function."""
    module = module or st
    if dg_classes is None:
        dg_classes = (type(module.sidebar),)          # st.sidebar is a DeltaGenerator: patching its class covers sidebar, columns, tabs, containers
    for cls in dg_classes:
        orig = cls.download_button
        if not getattr(orig, "_cpe451", False):
            cls.download_button = _wrap(orig)
    if not getattr(module.download_button, "_cpe451", False):
        patched = dg_classes[0].download_button

        def top_level(label, *args, **kwargs):
            main = getattr(module, "_main", None) or module.container()
            return patched(main, label, *args, **kwargs)
        top_level._cpe451 = True
        module.download_button = top_level


def allow_code_execution(feature: str = "run_code") -> bool:
    """Gate for any feature that executes user-supplied code. Administrators only; denials are audited."""
    if policy.can(feature):
        audit.log("code_run", feature)
        return True
    audit.log("code_run_denied", feature)
    return False
