"""Chart styling shared by every figure on the site.

Colours are written as Streamlit's Plotly placeholder codes.  When a chart is
drawn with ``theme="streamlit"`` the browser swaps each code for the matching
entry of the active theme (``chartCategoricalColors`` in
``.streamlit/config.toml``), so the same figure is correct in light and dark
mode without the server having to know which one the visitor uses.

Colour follows the *role* of a series, and the roles are the same everywhere:

    SIG  blue    the clean / true / reference signal
    OUT  orange  the processed result or the estimate
    AUX  aqua    a third series (a template, a model, an alternative)
    RAW  grey    raw, noisy measurements (context, kept quiet)
    REF  ink     reference lines: thresholds, true values, targets
"""

from __future__ import annotations

from typing import Callable

import numpy as np
import plotly.graph_objects as go
import streamlit as st

SIG = "#000001"  # chartCategoricalColors[0]
OUT = "#000002"  # chartCategoricalColors[1]
AUX = "#000003"  # chartCategoricalColors[2]
RAW = "#000009"  # chartCategoricalColors[8]
REF = "#000010"  # chartCategoricalColors[9]
SURFACE = "#000038"  # the chart background (for rings around markers)

# Sequential ramp (one hue, light -> dark in light mode; reversed in dark mode).
SEQUENTIAL = [[i / 9, f"#0000{11 + i}"] for i in range(10)]
# Images are shown in plain greys in both themes: 0 = black, 1 = white.
GREYS = [[0.0, "#050505"], [1.0, "#fafafa"]]

PLOT_CONFIG = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "showAxisDragHandles": False,
    "showTips": False,
}


def alpha(color: str, opacity: float) -> str:
    """Append an alpha byte to a placeholder (or any #rrggbb) colour."""
    return f"{color}{int(round(255 * opacity)):02x}"


def figure(
    *,
    height: int = 340,
    xtitle: str | None = None,
    ytitle: str | None = None,
    legend: bool = True,
    hover: str | bool = "x unified",
    rows: int = 1,
    row_heights: list[float] | None = None,
    row_titles: list[str] | None = None,
    vertical_spacing: float = 0.09,
) -> go.Figure:
    """A styled figure; with rows > 1 the panels share the x axis (small multiples)."""
    if rows > 1:
        from plotly.subplots import make_subplots

        fig = make_subplots(
            rows=rows,
            cols=1,
            shared_xaxes=True,
            vertical_spacing=vertical_spacing,
            row_heights=row_heights,
        )
    else:
        fig = go.Figure()
    fig.update_layout(
        height=height,
        margin=dict(l=8, r=12, t=34 if legend else 14, b=8),
        hovermode=hover,
        showlegend=legend,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0, title_text=""),
        dragmode=False,
        hoverlabel=dict(namelength=-1),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, ticks="outside", ticklen=4, title_standoff=6)
    fig.update_yaxes(zeroline=True, zerolinewidth=1, zerolinecolor=alpha(REF, 0.35), title_standoff=6)
    if rows > 1:
        fig.update_xaxes(title_text=xtitle, row=rows, col=1)
        if row_titles:
            for i, title in enumerate(row_titles, start=1):
                fig.update_yaxes(title_text=title, row=i, col=1)
    else:
        fig.update_xaxes(title_text=xtitle)
        fig.update_yaxes(title_text=ytitle)
    return fig


def _hover(unit: str, fmt: str, hover: bool) -> dict:
    if not hover:
        return dict(hoverinfo="skip")
    return dict(hovertemplate=f"%{{y:{fmt}}}{(' ' + unit) if unit else ''}")


def line(fig, x, y, name, color, *, width=2.0, dash=None, unit="", fmt=".3f", row=None, fill=None, hover=True, **kw):
    """Add a line trace.  ``unit`` and ``fmt`` shape the hover read-out; ``hover=False`` mutes it."""
    trace = go.Scatter(
        x=x,
        y=y,
        name=name,
        mode="lines",
        line=dict(color=color, width=width, dash=dash, shape=kw.pop("shape", "linear")),
        **_hover(unit, fmt, hover),
        **kw,
    )
    if fill:
        trace.update(fill=fill, fillcolor=alpha(color, 0.10))
    _add(fig, trace, row)
    return fig


def dots(fig, x, y, name, color, *, size=8, unit="", fmt=".3f", row=None, symbol="circle", **kw):
    """Add markers with a surface-coloured ring so they stay legible on lines."""
    trace = go.Scatter(
        x=x,
        y=y,
        name=name,
        mode="markers",
        marker=dict(color=color, size=size, symbol=symbol, line=dict(color=SURFACE, width=1.5)),
        hovertemplate=f"%{{y:{fmt}}}{(' ' + unit) if unit else ''}",
        **kw,
    )
    _add(fig, trace, row)
    return fig


def stems(fig, x, y, name, color, *, size=7, unit="", fmt=".3f", row=None, base=0.0, opacity=1.0, **kw):
    """Lollipop plot for discrete-time samples: a stem from the baseline plus a dot."""
    x = np.asarray(x)
    y = np.asarray(y, dtype=float)
    xs = np.empty(3 * len(x), dtype=object)
    ys = np.empty(3 * len(x), dtype=object)
    xs[0::3], xs[1::3], xs[2::3] = x, x, None
    ys[0::3], ys[1::3], ys[2::3] = base, y, None
    group = kw.pop("legendgroup", name)
    _add(
        fig,
        go.Scatter(
            x=xs,
            y=ys,
            mode="lines",
            line=dict(color=color, width=1.4),
            opacity=opacity,
            hoverinfo="skip",
            showlegend=False,
            legendgroup=group,
        ),
        row,
    )
    _add(
        fig,
        go.Scatter(
            x=x,
            y=y,
            name=name,
            mode="markers",
            opacity=opacity,
            legendgroup=group,
            marker=dict(color=color, size=size, line=dict(color=SURFACE, width=1.2)),
            hovertemplate=f"%{{y:{fmt}}}{(' ' + unit) if unit else ''}",
            **kw,
        ),
        row,
    )
    return fig


def ref_vline(fig, x, label: str, *, row=None, position="top right"):
    """Dashed reference line with its name and number, in the secondary ink."""
    kw = dict(row=row, col=1) if row else {}
    fig.add_vline(
        x=x,
        line=dict(color=REF, width=1.5, dash="6px,4px"),
        annotation_text=label,
        annotation_position=position,
        annotation_font_size=12,
        **kw,
    )
    return fig


def ref_hline(fig, y, label: str, *, row=None, position="top right"):
    kw = dict(row=row, col=1) if row else {}
    fig.add_hline(
        y=y,
        line=dict(color=REF, width=1.5, dash="6px,4px"),
        annotation_text=label,
        annotation_position=position,
        annotation_font_size=12,
        **kw,
    )
    return fig


def band(fig, x0, x1, *, row=None, color=REF, opacity=0.10):
    """Shade an x-interval (for example the window of a moving average)."""
    kw = dict(row=row, col=1) if row else {}
    fig.add_vrect(x0=x0, x1=x1, fillcolor=alpha(color, opacity), line_width=0, layer="below", **kw)
    return fig


def show(fig: go.Figure, key: str, *, table: Callable[[], object] | None = None, caption: str | None = None):
    """Render a figure, an optional caption, and an optional table view of its data."""
    st.plotly_chart(fig, key=key, config=PLOT_CONFIG, theme="streamlit")
    if caption:
        st.caption(caption)
    if table is not None:
        box = st.expander("표로 보기", key=f"{key}__table", on_change="rerun", icon=":material/table_rows:")
        if box.open:
            with box:
                st.dataframe(table(), hide_index=True, height=280)


def _add(fig, trace, row):
    if row:
        fig.add_trace(trace, row=row, col=1)
    else:
        fig.add_trace(trace)
