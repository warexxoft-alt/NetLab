"""Browser-side deterrents for non-administrators: no text selection, no right-click, copy/cut/save/print/view-source/dev-tool
shortcuts blocked, print output blanked, page blurred while the window is not focused (snipping tools / recorders), toolbars and
copy buttons hidden, and a visible watermark (username + time) so any screenshot or photo is traceable.

HONEST LIMIT: this runs in the user's browser, so it DETERS and TRACES; it cannot stop OS screenshots, phone cameras, screen
recorders, or a determined user with developer tools. The enforced protections are server-side (see security/guard.py, vault_core.py)."""
import json
import os
from datetime import datetime, timezone

import streamlit as st

from security import policy

CSS = """<style>
html, body, .stApp, [data-testid="stAppViewContainer"] {-webkit-user-select:none !important; -moz-user-select:none !important; user-select:none !important; -webkit-touch-callout:none !important;}
input, textarea, [contenteditable="true"] {-webkit-user-select:text !important; user-select:text !important;}
[data-testid="stCodeCopyButton"], button[title="Copy to clipboard"], [data-testid="stElementToolbar"], [data-testid="stToolbarActions"],
[data-testid="stDownloadButton"] {display:none !important;}
img, canvas, svg {-webkit-user-drag:none !important; user-drag:none !important;}
.cpe-blur .stApp {filter:blur(16px) !important;}
.cpe-hide, .cpe-hide * {visibility:hidden !important;}
@media print {html, body {display:none !important; visibility:hidden !important;}}
</style>"""

JS_TEMPLATE = r"""
(function () {
  var cfg = __CFG__;
  var P, D;
  try { P = window.parent; D = P.document; } catch (e) { return; }
  if (P.__cpe451Guard) { P.__cpe451Guard.cfg = cfg; P.__cpe451Guard.paint(); return; }
  var g = P.__cpe451Guard = { cfg: cfg };
  function on() { return g.cfg.active !== false; }
  function inField(t) { return !!t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable === true); }
  function stop(e) { e.preventDefault(); e.stopPropagation(); return false; }
  D.addEventListener('contextmenu', function (e) { if (!on()) { return; } return stop(e); }, true);
  ['copy', 'cut'].forEach(function (n) {
    D.addEventListener(n, function (e) {
      if (!on()) { return; }
      if (g.cfg.allowInputCopy && inField(e.target)) { return; }
      try { if (e.clipboardData) { e.clipboardData.setData('text/plain', ''); } } catch (_) {}
      return stop(e);
    }, true);
  });
  ['dragstart', 'selectstart'].forEach(function (n) {
    D.addEventListener(n, function (e) { if (!on() || inField(e.target)) { return; } return stop(e); }, true);
  });
  function wipeClipboard() { try { P.navigator.clipboard.writeText(' '); } catch (_) {} }
  D.addEventListener('keydown', function (e) {
    if (!on()) { return; }
    var k = String(e.key || '').toLowerCase(), c = e.ctrlKey || e.metaKey, block = false;
    if (c && 'cxspu'.indexOf(k) >= 0 && k.length === 1) { block = true; }
    if (c && k === 'a' && !inField(e.target)) { block = true; }
    if (c && e.shiftKey && 'ijcs'.indexOf(k) >= 0 && k.length === 1) { block = true; }
    if (g.cfg.allowInputCopy && inField(e.target) && (k === 'c' || k === 'x')) { block = false; }
    if (k === 'f12' || k === 'printscreen' || k === 'snapshot') { block = true; wipeClipboard(); }
    if (block) { return stop(e); }
  }, true);
  D.addEventListener('keyup', function (e) {
    if (!on()) { return; }
    var k = String(e.key || '').toLowerCase();
    if (k === 'printscreen' || k === 'snapshot') { wipeClipboard(); }
  }, true);
  P.addEventListener('beforeprint', function () { if (on()) { D.body.classList.add('cpe-hide'); } });
  P.addEventListener('afterprint', function () { D.body.classList.remove('cpe-hide'); });
  function setBlur(flag) { D.body.classList.toggle('cpe-blur', !!(flag && g.cfg.blur && on())); }
  P.addEventListener('blur', function () { setBlur(true); });
  P.addEventListener('focus', function () { setBlur(false); });
  D.addEventListener('visibilitychange', function () { setBlur(D.hidden === true); });
  function esc(s) { return String(s).replace(/[&<>"']/g, function (ch) { return {'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]; }); }
  g.paint = function () {
    if (!on()) {
      var old = D.getElementById('cpe451-wm'); if (old) { old.remove(); }
      D.body.classList.remove('cpe-blur', 'cpe-hide'); return;
    }
    var text = g.cfg.label + ' \u00b7 ' + new Date().toISOString().slice(0, 16).replace('T', ' ') + ' UTC';
    var svg = "<svg xmlns='http://www.w3.org/2000/svg' width='420' height='240'><text x='20' y='130' transform='rotate(-24 210 120)' " +
              "font-family='Arial,sans-serif' font-size='15' fill='#808080' fill-opacity='0.24'>" + esc(text) + "</text></svg>";
    var el = D.getElementById('cpe451-wm');
    if (!el) {
      el = D.createElement('div'); el.id = 'cpe451-wm';
      el.setAttribute('style', 'position:fixed;inset:0;z-index:2147483000;pointer-events:none;');
      D.body.appendChild(el);
    }
    el.style.backgroundImage = 'url("data:image/svg+xml;utf8,' + encodeURIComponent(svg) + '")';
  };
  g.paint();
  P.setInterval(g.paint, 30000);
  new P.MutationObserver(function () { if (on() && !D.getElementById('cpe451-wm')) { g.paint(); } }).observe(D.body, { childList: true });
})();
"""


def build_js(label: str, allow_input_copy: bool = False, blur: bool = True, active: bool = True) -> str:
    cfg = json.dumps({"label": label, "allowInputCopy": allow_input_copy, "blur": blur, "active": active}).replace("</", "<\\/")
    return JS_TEMPLATE.replace("__CFG__", cfg)


def inject() -> bool:
    """Apply the deterrents for non-administrators on RESTRICTED sections only. Administrators and the three open sections get the script
    in 'inactive' mode, which also switches off anything an earlier restricted page had armed (watermark, blur, handlers).
    Returns True when the deterrents are active."""
    active = (not policy.is_admin()) and (not policy.section_open())
    u = policy.current_user()
    label = f"{u.get('username', '?')} \u00b7 {datetime.now(timezone.utc):%Y%m%d}"
    if active:
        st.markdown(CSS, unsafe_allow_html=True)
    st.components.v1.html("<script>" + build_js(label, os.environ.get("CPE451_ALLOW_INPUT_COPY") == "1", os.environ.get("CPE451_BLUR_ON_BLUR", "1") != "0", active) + "</script>", height=0)
    return active
