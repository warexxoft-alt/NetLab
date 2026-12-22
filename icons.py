"""Device images for the topology diagram (built-in drawings, optional user-uploaded overrides)."""
import io

import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from matplotlib.offsetbox import AnnotationBbox, OffsetImage
from matplotlib.patches import Arc, Circle, Ellipse, FancyBboxPatch, Polygon, Rectangle
from PIL import Image


ICON_KINDS = {"cloud": "Internet / WAN cloud", "firewall": "Firewall", "router": "Router", "switch": "Switch",
              "PC": "Client PC", "Server": "Server", "Printer": "Printer", "AP": "Wi-Fi access point"}
_ICON_CACHE = {}


def _canvas():
    fig = plt.figure(figsize=(1.6, 1.6), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    fig.patch.set_alpha(0); ax.patch.set_alpha(0)
    ax.add_patch(Ellipse((50, 9), 66, 8, fc="black", alpha=.18, ec="none"))  # ground shadow
    return fig, ax


def _rbox(ax, x, y, w, h, fc, ec="#263238", r=3, lw=1.4):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=lw))


def _draw_icon(kind, ax):
    if kind == "cloud":
        blobs = [(28, 46, 16), (46, 58, 21), (68, 50, 18), (50, 40, 19), (34, 38, 14)]
        for x, y, r in blobs: ax.add_patch(Circle((x, y), r, fc="#e3f2fd", ec="#1e88e5", lw=2))
        for x, y, r in blobs: ax.add_patch(Circle((x, y), r - 1, fc="#e3f2fd", ec="none"))
        ax.add_patch(Circle((50, 48), 15, fc="#1e88e5", ec="#0d47a1", lw=1.5))
        for rx in (6, 14): ax.add_patch(Ellipse((50, 48), rx * 2, 30, fc="none", ec="white", lw=1))
        ax.plot([35, 65], [48, 48], color="white", lw=1); ax.plot([50, 50], [33, 63], color="white", lw=1)
    elif kind == "router":
        ax.add_patch(Rectangle((15, 32), 70, 26, fc="#1976d2", ec="#0d47a1", lw=1.5))
        ax.add_patch(Ellipse((50, 32), 70, 16, fc="#1976d2", ec="#0d47a1", lw=1.5))
        ax.add_patch(Rectangle((16, 32), 68, 2, fc="#1976d2", ec="none"))
        ax.add_patch(Ellipse((50, 58), 70, 16, fc="#64b5f6", ec="#0d47a1", lw=1.5))
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            ax.annotate("", xy=(50 + dx * 24, 58 + dy * 5.5), xytext=(50 + dx * 6, 58 + dy * 1.2),
                        arrowprops=dict(arrowstyle="-|>", color="white", lw=2, mutation_scale=9))
        for i in range(3): ax.add_patch(Circle((28 + i * 6, 40), 1.6, fc="#76ff03"))
    elif kind == "switch":
        _rbox(ax, 7, 34, 86, 30, "#546e7a", r=4)
        ax.add_patch(Rectangle((9, 58), 82, 2.5, fc="#78909c", ec="none"))
        for i in range(8):
            ax.add_patch(Rectangle((13 + i * 9.7, 46), 7, 8, fc="#cfd8dc", ec="#102027", lw=.8))
            ax.add_patch(Rectangle((15 + i * 9.7, 47.5), 3, 3, fc="#102027", ec="none"))
            ax.add_patch(Circle((16.5 + i * 9.7, 40), 1.6, fc="#76ff03" if i % 3 else "#ffb300"))
        ax.add_patch(Circle((86, 59.5), 1.5, fc="#ff5252"))
    elif kind == "firewall":
        ax.add_patch(Rectangle((10, 20), 80, 58, fc="#bcaaa4", ec="none"))
        for r in range(4):
            y = 22 + r * 14
            if r % 2 == 0: xs = [(12 + i * 19, 18) for i in range(4)]
            else: xs = [(12, 9)] + [(22.5 + i * 19, 18) for i in range(3)] + [(79.5, 9)]
            for x, w in xs: ax.add_patch(Rectangle((x, y), w, 12, fc="#e64a19", ec="#bf360c", lw=1))
        ax.add_patch(Polygon([[50, 92], [40, 76], [60, 76]], fc="#ffab00", ec="#ff6f00", lw=1.2))
        ax.add_patch(Polygon([[50, 86], [45, 77], [55, 77]], fc="#ffee58", ec="none"))
    elif kind == "Server":
        for i in range(3):
            y = 16 + i * 25
            _rbox(ax, 20, y, 60, 21, "#37474f", "#102027", r=2)
            for j in range(4): ax.add_patch(Rectangle((26, y + 4 + j * 3.6), 30, 2, fc="#90a4ae", ec="none"))
            ax.add_patch(Circle((70, y + 14), 2, fc="#76ff03")); ax.add_patch(Circle((70, y + 7), 2, fc="#ff9100"))
            ax.add_patch(Rectangle((60, y + 4), 6, 3, fc="#cfd8dc", ec="none"))
    elif kind == "PC":
        _rbox(ax, 16, 42, 68, 46, "#263238", "#000", r=3)
        ax.add_patch(Rectangle((21, 47), 58, 36, fc="#29b6f6", ec="none"))
        ax.add_patch(Polygon([[21, 83], [21, 62], [48, 83]], fc="#b3e5fc", ec="none"))
        ax.add_patch(Rectangle((44, 34), 12, 8, fc="#78909c", ec="#455a64", lw=.8))
        ax.add_patch(Rectangle((32, 30), 36, 4.5, fc="#607d8b", ec="#37474f", lw=.8))
        _rbox(ax, 16, 13, 68, 14, "#cfd8dc", "#546e7a", r=2)
        for r_ in range(2):
            for k in range(11): ax.add_patch(Rectangle((19 + k * 5.6, 15.5 + r_ * 5.5), 4, 3, fc="#78909c", ec="none"))
    elif kind == "Printer":
        ax.add_patch(Rectangle((28, 60), 44, 28, fc="white", ec="#90a4ae", lw=1))
        for k in range(3): ax.plot([34, 66], [66 + k * 6] * 2, color="#cfd8dc", lw=1)
        ax.add_patch(Rectangle((26, 16), 48, 28, fc="white", ec="#90a4ae", lw=1))
        for k in range(2): ax.plot([32, 68], [22 + k * 6] * 2, color="#b0bec5", lw=1)
        _rbox(ax, 10, 36, 80, 30, "#eceff1", "#455a64", r=4)
        ax.add_patch(Rectangle((16, 52), 24, 8, fc="#37474f", ec="none"))
        ax.add_patch(Circle((74, 56), 2.2, fc="#76ff03")); ax.add_patch(Circle((82, 56), 2.2, fc="#ffb300"))
        ax.add_patch(Rectangle((14, 40), 72, 3, fc="#90a4ae", ec="none"))
    elif kind == "AP":
        for r in (13, 23, 33): ax.add_patch(Arc((50, 36), 2 * r, 2 * r, theta1=50, theta2=130, color="#039be5", lw=4))
        ax.add_patch(Circle((50, 38), 3.5, fc="#039be5", ec="none"))
        _rbox(ax, 16, 16, 68, 16, "#fafafa", "#455a64", r=6)
        ax.add_patch(Circle((50, 24), 2.4, fc="#76ff03"))
        for x in (28, 72): ax.add_patch(Circle((x, 24), 1.6, fc="#b0bec5"))


def get_icon(kind, custom_bytes=None):
    """RGBA float array for a device. A user-uploaded image overrides the built-in drawing."""
    if custom_bytes:
        try:
            im = Image.open(io.BytesIO(custom_bytes)).convert("RGBA"); im.thumbnail((200, 200))
            return np.asarray(im, dtype=np.float32) / 255.0
        except Exception:
            pass
    if kind not in _ICON_CACHE:
        fig, ax = _canvas(); _draw_icon(kind, ax)
        buf = io.BytesIO(); fig.savefig(buf, format="png", transparent=True, dpi=100); plt.close(fig); buf.seek(0)
        _ICON_CACHE[kind] = plt.imread(buf, format="png")
    return _ICON_CACHE[kind]


def draw_graph(G, custom=None):
    custom = custom or {}
    fig, ax = plt.subplots(figsize=(12, 7.5))
    layers = {}
    for n, a in G.nodes(data=True): layers.setdefault(a["layer"], []).append(n)
    pos = {}
    for L, nodes in layers.items():
        if L == 0: continue
        for k, n in enumerate(nodes): pos[n] = ((k + 1) / (len(nodes) + 1), L * 1.25)
    parents = {}
    for e in layers.get(0, []): parents.setdefault(next(iter(G.neighbors(e))), []).append(e)
    n_sw = max(len(layers.get(1, [1])), 1)
    for p_, kids in parents.items():
        slot = 0.9 / n_sw
        step = min(slot / max(len(kids), 1) * 1.6, 0.11)
        for k, e in enumerate(kids):
            pos[e] = (pos[p_][0] + (k - (len(kids) - 1) / 2) * step, -0.15 - 1.2 * (k % 2))
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color="#78909c", width=1.6)
    zoom = {"cloud": .62, "firewall": .52, "router": .52, "switch": .52, "PC": .36, "Server": .42, "Printer": .38, "AP": .38}
    drop = {"cloud": .5, "firewall": .45, "router": .45, "switch": .38, "PC": .3, "Server": .32, "Printer": .3, "AP": .3}
    for n, a in G.nodes(data=True):
        k = a["kind"]
        ax.add_artist(AnnotationBbox(OffsetImage(get_icon(k, custom.get(k)), zoom=zoom[k]), pos[n], frameon=False, zorder=3))
        ax.text(pos[n][0], pos[n][1] - drop[k], n, ha="center", va="top", fontsize=7.5, zorder=4,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=.85))
    ax.set_xlim(-0.05, 1.05); ax.set_ylim(-3.0, 5.6); ax.axis("off")
    ax.set_title("Network topology (device images - upload your own in the sidebar to replace any icon)", fontsize=9)
    fig.tight_layout()
    return fig
