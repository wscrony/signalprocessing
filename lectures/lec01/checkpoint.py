"""Require a deliberate choice before showing feedback."""

import streamlit as st

from lectures.lec01.guided import CHECKS, PAGES


def solved(page: int) -> bool:
    return st.session_state.get(f"note_checked_{page}") == CHECKS[page].correct


def ask(page: int) -> None:
    check = CHECKS[page]
    st.caption(check.given)
    selected = st.radio(
        check.question,
        range(len(check.choices)),
        format_func=lambda n: f"{check.labels[n]}　{check.choices[n]}",
        index=None,
        horizontal=True,
        key=f"note_choice_{page}",
        persist_state="session",
    )
    key = f"note_checked_{page}"
    if st.button("선택 확인", key=f"note_submit_{page}", disabled=selected is None):
        st.session_state[key] = selected
    if selected is not None and selected == st.session_state.get(key):
        if solved(page):
            st.success(f"맞았습니다. {check.choices[selected]}　·　{check.hint}")
        else:
            st.info(check.hint)


def prompt(page: int) -> None:
    with st.expander(f"노트 {page}쪽  ·  {CHECKS[page].question}", icon=":material/edit_note:"):
        ask(page)


def checkpoints(section: int) -> None:
    for page in PAGES[section]:
        if page not in (2, 6, 7):  # These prompts are embedded in the corresponding experiments.
            prompt(page)
