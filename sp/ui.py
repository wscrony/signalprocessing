"""Reusable page elements: the lecture header, callouts, simulator panels, tabs.

Every lecture is built from these, so pages stay consistent and a new lecture
only has to supply its content.
"""

from __future__ import annotations

import html
from contextlib import contextmanager
from pathlib import Path
from typing import Callable, Iterable, Sequence

import streamlit as st

from sp.course import Lecture

_CSS = Path(__file__).with_name("style.css")
_PDF_DIR = Path(__file__).resolve().parents[1] / "output" / "pdf"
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


def lecture_downloads(lecture: Lecture) -> None:
    """Offer the same handouts in the interactive lesson and its video guide."""
    materials = (
        ("notes", "강의 노트 PDF", "강의를 들으며 빈칸을 채우고 마지막에 연습문제를 풀어 보세요."),
        ("solutions", "정답과 풀이 PDF", "문제를 먼저 푼 뒤 계산 과정과 답을 확인하세요."),
    )
    with st.container(key="lecture-downloads", horizontal=True, gap="xsmall", width="content"):
        for suffix, label, hint in materials:
            path = _PDF_DIR / f"{lecture.url_path}-{suffix}.pdf"
            if path.is_file():
                st.download_button(
                    label,
                    path.read_bytes(),
                    file_name=path.name,
                    mime="application/pdf",
                    icon=":material/download:",
                    help=hint,
                    on_click="ignore",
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


def metrics(items: Sequence[tuple], columns: int | None = None) -> None:
    """A row of read-outs.  Each item is (label, value) or (label, value, help)."""
    cols = st.columns(columns or len(items))
    for col, item in zip(cols, items):
        label, value, *rest = item
        col.metric(label, value, help=rest[0] if rest else None)


def fmt_db(value: float) -> str:
    """Format a dB value, including the infinite case."""
    if value == float("inf"):
        return "∞ dB"
    if value == float("-inf"):
        return "−∞ dB"
    return f"{value:.1f} dB".replace("-", "−")


def num(value: float, fmt: str = ",.0f") -> str:
    """Format a number for LaTeX with thin spaces as thousands separators."""
    return format(value, fmt).replace(",", r"\,")
