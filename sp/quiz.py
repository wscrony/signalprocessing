"""Self-check questions with instant feedback.

Two kinds of question are supported: multiple choice (``Choice``) and a typed
number (``Numeric``).  Results live in ``st.session_state`` so they survive a
change of section.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import streamlit as st

from sp.transfer import ITEMS

_STORE = "_sp_quiz"


@dataclass(frozen=True)
class Choice:
    qid: str
    prompt: str
    options: tuple[str, ...]
    answer: int
    explain: str
    hint: str | None = None
    level: str = "중"


@dataclass(frozen=True)
class Numeric:
    qid: str
    prompt: str
    answer: float
    tol: float
    explain: str
    unit: str = ""
    hint: str | None = None
    level: str = "중"
    step: float | None = None
    fmt: str | None = None


Question = Choice | Numeric


def _results() -> dict:
    return st.session_state.setdefault(_STORE, {})


def is_correct(q: Question, given) -> bool:
    """Grade an answer.  Numeric answers are accepted within ``q.tol``."""
    if given is None:
        return False
    if isinstance(q, Choice):
        return int(given) == q.answer
    return abs(float(given) - q.answer) <= q.tol


def _answer_text(q: Question) -> str:
    if isinstance(q, Choice):
        return q.options[q.answer]
    value = f"{q.answer:g}"
    return f"{value} {q.unit}".strip()


def _render(q: Question, number: int | None) -> None:
    results = _results()
    with st.container(border=True, key=f"quiz-{q.qid}"):
        head = f"**문제 {number}**" if number is not None else "**확인 문제**"
        level_color = "orange" if q.level == "상" else "blue"
        st.markdown(f"{head} :{level_color}-badge[난이도 {q.level}]")
        st.markdown(q.prompt)

        if isinstance(q, Choice):
            given = st.radio(
                "보기",
                options=list(range(len(q.options))),
                format_func=lambda i: q.options[i],
                index=None,
                key=f"quiz_in_{q.qid}",
                label_visibility="collapsed",
                persist_state="session",
            )
        else:
            given = st.number_input(
                f"답 ({q.unit})" if q.unit else "답",
                value=None,
                step=q.step,
                format=q.fmt,
                key=f"quiz_in_{q.qid}",
                placeholder="숫자를 입력하세요",
                persist_state="session",
                width=260,
            )

        with st.container(horizontal=True, vertical_alignment="center"):
            checked = st.button("채점하기", key=f"quiz_btn_{q.qid}", disabled=given is None)
            if q.hint:
                with st.popover("Hint", icon=":material/lightbulb:", type="tertiary"):
                    st.markdown(q.hint)

        if checked:
            results[q.qid] = {"given": given, "correct": is_correct(q, given)}

        result = results.get(q.qid)
        if result is None:
            return
        if result["given"] != given:
            st.caption("답을 바꿨습니다. 다시 채점해 보세요.")
            return
        if result["correct"]:
            st.success(f"**정답입니다.** {q.explain}", icon=":material/check_circle:")
        else:
            st.error(
                "**오답입니다.** Hint를 보고 다시 풀어 보거나, 아래 해설을 펼쳐 확인하세요.", icon=":material/cancel:"
            )
            with st.expander("정답과 해설 보기"):
                st.markdown(f"**정답: {_answer_text(q)}**\n\n{q.explain}")


@st.fragment
def ask(q: Question) -> None:
    """One stand-alone check question (reruns on its own)."""
    _render(q, None)


def application(number: int):
    prompt, solution = ITEMS[number]
    st.markdown("#### 조건을 바꿔 설명해 보세요")
    st.markdown(prompt)
    with st.expander("풀이와 내 설명 비교하기", icon=":material/school:"):
        st.markdown(solution)
        st.caption(
            "수치와 결론을 확인한 뒤, 그 결과가 나오는 이유를 자기 말로 설명해 보세요. 이 문항은 스스로 점검합니다."
        )


def _reset(questions: Sequence[Question]) -> None:
    # A callback runs before the widgets are created on either type of rerun.
    for q in questions:
        _results().pop(q.qid, None)
        st.session_state.pop(f"quiz_in_{q.qid}", None)


def score(questions: Sequence[Question]) -> tuple[int, int]:
    """Count graded and correct answers, excluding edits awaiting a new grade."""
    results = _results()
    done = [
        q for q in questions
        if q.qid in results and results[q.qid]["given"] == st.session_state.get(f"quiz_in_{q.qid}")
    ]
    return len(done), sum(1 for q in done if results[q.qid]["correct"])


@st.fragment
def quiz(questions: Sequence[Question], key: str, *, practice: bool = False) -> None:
    """A numbered set of questions with a running score."""
    head = st.container()  # filled last, so the score includes the answer just graded

    for i, q in enumerate(questions, start=1):
        _render(q, i)

    # Editing a graded answer invalidates its score until it is graded again.
    graded, right = score(questions)
    with head:
        with st.container(horizontal=True, vertical_alignment="center"):
            st.markdown(f"**{len(questions)}문제 중 {graded}문제 채점, {right}문제 정답**")
            st.button(
                "처음부터 다시 풀기",
                key=f"{key}_reset",
                type="tertiary",
                icon=":material/restart_alt:",
                on_click=_reset,
                args=(questions,),
            )
        st.progress(graded / max(len(questions), 1))

    if graded == len(questions):
        if right == len(questions):
            message = "이 실험의 추가 문제를 모두 맞혔습니다." if practice else "모든 문제를 맞혔습니다. 다음 강의로 넘어가도 좋습니다."
            st.success(message, icon=":material/verified:")
        else:
            st.info(
                f"{len(questions) - right}문제가 남았습니다. 틀린 문제의 해설을 읽고, 관련 주제의 실험으로 "
                "돌아가 직접 확인해 보세요.",
                icon=":material/replay:",
            )
