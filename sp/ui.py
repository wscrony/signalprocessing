"""Reusable page elements: the lecture header, callouts, simulator panels, tabs.

Every lecture is built from these, so pages stay consistent and a new lecture
only has to supply its content.
"""

from __future__ import annotations

import hashlib
import html
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterable, Sequence

import streamlit as st

_CSS = Path(__file__).with_name("style.css")
_SCROLL_FLAG = "_sp_scroll_top"


# --------------------------------------------------------------------------
# Page frame
# --------------------------------------------------------------------------
def inject_css() -> None:
    """Load the site stylesheet (call once per run from the entry script)."""
    st.html(_CSS)


def lecture_header(kicker: str, title: str, lead: str, facts: Sequence[str] = ()) -> None:
    """Lecture title block.  ``facts`` may contain simple inline HTML links."""
    items = "".join(f"<li>{f}</li>" for f in facts)
    st.html(
        f"""<header class="sp-head sp-html">
  <p class="sp-kicker">{html.escape(kicker)}</p>
  <h1>{html.escape(title)}</h1>
  <p class="sp-lead">{lead}</p>
  {f'<ul class="sp-facts">{items}</ul>' if items else ""}
</header>"""
    )


def footer(text_html: str) -> None:
    st.html(f'<footer class="sp-foot sp-html">{text_html}</footer>')


# --------------------------------------------------------------------------
# Section tabs with lazy rendering, deep links and previous / next buttons
# --------------------------------------------------------------------------
def _goto(state_key: str, label: str) -> None:
    st.session_state[state_key] = label
    st.session_state[_SCROLL_FLAG] = True


def _scroll_to_top_if_requested() -> None:
    if st.session_state.pop(_SCROLL_FLAG, False):
        st.html(
            """<script>
(function () {
  const main = document.querySelector('[data-testid="stMain"]');
  if (main) { main.scrollTo({ top: 0, behavior: "instant" }); }
  window.scrollTo(0, 0);
})();
</script>""",
            unsafe_allow_javascript=True,
        )


def sections(state_key: str, parts: Sequence[tuple[str, Callable[[], None]]]) -> None:
    """Render ``parts`` as tabs.  Only the open tab's function runs.

    The open tab is mirrored in the URL (``?<state_key>=<label>``), so a
    section can be bookmarked or shared.
    """
    labels = [label for label, _ in parts]
    _scroll_to_top_if_requested()
    tabs = st.tabs(labels, key=state_key, on_change="rerun", bind="query-params")
    for i, ((_, render), tab) in enumerate(zip(parts, tabs)):
        if tab.open is False:
            continue
        with tab:
            render()
            _prev_next(state_key, labels, i)


def _prev_next(state_key: str, labels: Sequence[str], i: int) -> None:
    st.space("small")
    left, right = st.columns(2)
    if i > 0:
        left.button(
            f"이전: {labels[i - 1]}",
            key=f"{state_key}_prev_{i}",
            icon=":material/arrow_back:",
            on_click=_goto,
            args=(state_key, labels[i - 1]),
        )
    if i + 1 < len(labels):
        with right.container(horizontal=True, horizontal_alignment="right"):
            st.button(
                f"다음: {labels[i + 1]}",
                key=f"{state_key}_next_{i}",
                icon=":material/arrow_forward:",
                icon_position="right",
                type="primary",
                on_click=_goto,
                args=(state_key, labels[i + 1]),
            )


def jump_button(label: str, state_key: str, target: str, key: str) -> None:
    """A button that opens another section of the same lecture."""
    st.button(
        label,
        key=key,
        on_click=_goto,
        args=(state_key, target),
        type="tertiary",
        icon=":material/arrow_forward:",
        icon_position="right",
    )


# --------------------------------------------------------------------------
# Content blocks
# --------------------------------------------------------------------------
_KIND_COLOR = {"개념": "blue", "수식": "violet", "Simulator": "orange", "예제": "green", "확인": "gray"}


def heading(text: str, kind: str | None = None, level: int = 2) -> None:
    """Section heading, optionally tagged with what kind of block follows."""
    tag = f":{_KIND_COLOR.get(kind, 'gray')}-badge[{kind}] " if kind else ""
    st.markdown(f"{'#' * level} {tag}{text}")


def _label(tag: str | None, title: str | None = None, num: int | None = None) -> None:
    parts = []
    if num is not None:
        parts.append(f'<span class="sp-num">{num}</span>')
    if tag:
        parts.append(f'<span class="sp-tag">{html.escape(tag)}</span>')
    if title:
        parts.append(f'<span class="sp-title">{html.escape(title)}</span>')
    st.html(f'<p class="sp-label sp-html">{"".join(parts)}</p>')


def key_idea(body: str, key: str, label: str = "핵심") -> None:
    """The one or two sentences to remember from a section (Markdown + LaTeX)."""
    with st.container(key=f"keyidea-{key}"):
        _label(label)
        st.markdown(body)


def try_it(items: Iterable[str], key: str, label: str = "이렇게 해 보세요") -> None:
    """Guided experiments for a simulator, in the order worth trying."""
    with st.container(key=f"tryit-{key}"):
        _label(label)
        st.markdown("\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1)))


def formula(latex: str, key: str, symbols: dict[str, str] | None = None, title: str | None = None) -> None:
    """A displayed formula with a legend that says what each symbol means."""
    with st.container(key=f"formula-{key}"):
        if title:
            _label(None, title)
        st.latex(latex)
        if symbols:
            st.markdown("\n".join(f"- ${sym}$ : {meaning}" for sym, meaning in symbols.items()))


@contextmanager
def step(num: int, title: str, key: str):
    """One numbered step of a derivation; put text, LaTeX and a figure inside."""
    _label(None, title, num=num)
    with st.container(key=f"step-{key}"):
        yield


@contextmanager
def sim(title: str, key: str):
    """Framed panel for an interactive simulator."""
    with st.container(border=True, key=f"sim-{key}"):
        _label("Simulator", title)
        yield


def example(title: str, expanded: bool = False, key: str | None = None):
    """Collapsible worked example."""
    return st.expander(title, expanded=expanded, icon=":material/edit_note:", key=key)


def later(text: str) -> None:
    """Note that a topic is only previewed here and returns in a later lecture."""
    st.html(f'<p class="sp-later sp-html">{text}</p>')


def data_note(text: str) -> None:
    """Say where the plotted data comes from (simulated or measured)."""
    st.caption(f":material/info: {text}")


def _slug(*parts: str) -> str:
    """Short stable id for a container key, derived from its content."""
    return hashlib.md5("|".join(parts).encode()).hexdigest()[:8]


def metrics(items: Sequence[tuple], columns: int | None = None, key: str | None = None) -> None:
    """A row of read-outs.  Each item is (label, value) or (label, value, help).

    The row re-flows on narrow screens (5 across becomes 3 + 2, 4 becomes
    2 + 2, ...) instead of squeezing the numbers; the stylesheet does this for
    containers whose key starts with ``metrics-n<count>-``.  The key comes
    from the labels; pass ``key`` when two rows on one page share their labels.
    """
    n = columns or len(items)
    ident = key or _slug(*(str(item[0]) for item in items))
    with st.container(key=f"metrics-n{min(n, 6)}-{ident}"):
        cols = st.columns(n)
        for col, item in zip(cols, items):
            label, value, *rest = item
            col.metric(label, value, help=rest[0] if rest else None)


def split(spec: Sequence[float], key: str, wide: bool = False, **kwargs) -> list:
    """Columns where a text or control block sits beside a figure.

    Same arguments as ``st.columns``.  The text side keeps a readable width
    (15rem, or 20rem with ``wide=True`` for a block that holds its own pair
    of controls); when the row gets too narrow for that, the columns stack.
    """
    with st.container(key=f"{'splitwide' if wide else 'split'}-{key}"):
        return st.columns(spec, **kwargs)


def fmt_db(value: float) -> str:
    """Format a dB value, including the infinite case."""
    if value == float("inf"):
        return "∞ dB"
    if value == float("-inf"):
        return "−∞ dB"
    return f"{value:.1f} dB".replace("-", "−")


_SUPERSCRIPT = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")


def sci(value: float, digits: int = 1) -> str:
    """Format a number as plain text in scientific notation, e.g. ``1.9 × 10⁸``."""
    mantissa, exponent = f"{value:.{digits}e}".split("e")
    return f"{mantissa.replace('-', '−')} × 10{str(int(exponent)).translate(_SUPERSCRIPT)}"


def num(value: float, fmt: str = ",.0f") -> str:
    """Format a number for LaTeX with thin spaces as thousands separators."""
    return format(value, fmt).replace(",", r"\,")
