"""Tiny helpers for block diagrams drawn as inline SVG.

The shapes are styled by classes in ``style.css`` (``.sp-diagram ...``), which
take their colours from the active theme, so one diagram serves light and dark.
"""

from __future__ import annotations

import html
import math

import streamlit as st


def render(body: str, width: int, height: int, label: str, max_width: int | None = None) -> None:
    """Show SVG ``body`` (viewBox ``width`` x ``height``) with an accessible label."""
    # st.html strips <svg>, so the diagram goes through Markdown's raw-HTML path.
    # It must stay on one line: a blank line would end the HTML block.
    limit = max_width or width
    # On narrow screens the drawing keeps most of its size and scrolls sideways,
    # instead of shrinking until the labels are unreadable.  The stylesheet uses
    # --sp-minw to mark the right edge while part of the drawing is out of view.
    min_width = min(int(0.78 * width), limit)
    markup = (
        f'<div class="sp-diagram-wrap" style="--sp-minw:{min_width}px">'
        f'<div class="sp-diagram sp-html" role="img" aria-label="{html.escape(label)}" tabindex="0">'
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'style="width:100%;max-width:{limit}px;min-width:{min_width}px;height:auto">'
        f"{body}</svg></div></div>"
    )
    st.markdown(markup.replace("\n", " "), unsafe_allow_html=True)


def text(x: float, y: float, s: str, cls: str = "", anchor: str = "middle") -> str:
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" class="{cls}">{html.escape(s)}</text>'


def box(x: float, y: float, w: float, h: float, title: str, sub: str | None = None, kind: str = "bx") -> str:
    """Rounded box with a centred title and an optional second line."""
    cy = y + h / 2
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" class="{kind}"/>'
    if sub:
        out += text(x + w / 2, cy - 3, title, "t-strong") + text(x + w / 2, cy + 15, sub, "t-sub")
    else:
        out += text(x + w / 2, cy + 5, title, "t-strong")
    return out


def arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    label: str | None = None,
    dashed: bool = False,
    label_dy: float = -8,
    label_cls: str = "t-sub",
) -> str:
    """Straight arrow from (x1, y1) to (x2, y2) with an optional label at its middle."""
    ang = math.atan2(y2 - y1, x2 - x1)
    size = 8.0
    bx, by = x2 - size * math.cos(ang), y2 - size * math.sin(ang)
    px, py = 0.5 * size * math.sin(ang), -0.5 * size * math.cos(ang)
    cls = "ln ln-dash" if dashed else "ln"
    out = f'<line x1="{x1}" y1="{y1}" x2="{bx:.1f}" y2="{by:.1f}" class="{cls}"/>'
    out += f'<polygon points="{x2},{y2} {bx + px:.1f},{by + py:.1f} {bx - px:.1f},{by - py:.1f}" class="hd"/>'
    if label:
        out += text((x1 + x2) / 2, (y1 + y2) / 2 + label_dy, label, label_cls)
    return out


def plus(x: float, y: float, r: float = 12) -> str:
    """Summing node: a circle with a plus sign."""
    return (
        f'<circle cx="{x}" cy="{y}" r="{r}" class="bx"/>'
        f'<line x1="{x - 6}" y1="{y}" x2="{x + 6}" y2="{y}" class="ln"/>'
        f'<line x1="{x}" y1="{y - 6}" x2="{x}" y2="{y + 6}" class="ln"/>'
    )


def polyline(points, cls: str) -> str:
    """Poly-line through ``points`` [(x, y), ...] with CSS class ``cls``."""
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    return f'<polyline points="{pts}" class="{cls}"/>'
