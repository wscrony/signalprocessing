"""Shared navigation and teaching sequence for the introductory course."""

from html import escape
from pathlib import Path

import streamlit as st

from sp import course, quiz, series_ui, ui
from sp.lesson import Lesson, Topic
from sp.series import module

_CSS = Path(__file__).resolve().parents[1] / "lectures/lec01/lesson.css"


def _jump(part: int):
    st.query_params["part"] = str(part)
    st.session_state["_sp_scroll_top"] = True


def _link(n: int):
    lec = course.lecture(n)
    st.page_link(lec.page, label=f"{n}강 · {lec.short}", icon=":material/article:")


def _sidebar(lesson: Lesson, titles: list[str], active: int):
    n = lesson.number
    with st.sidebar:
        st.page_link("lectures/home.py", label="전체 강의", icon=":material/arrow_back:")
        st.html(f'<div class="l1-brand"><span>{n:02}</span>{escape(course.lecture(n).short)}</div>')
        st.html('<div class="l1-group">강의 순서</div>')
        for i, title in enumerate(titles, 1):
            st.button(
                f"{i:02}　{title}",
                key=f"l1-nav-{n:02}-{i}",
                type="primary" if i == active else "tertiary",
                on_click=_jump,
                args=(i,),
                width="stretch",
            )
        st.html('<div class="l1-group">이어 공부하기</div>')
        _link(n - 1)
        if n < len(course.LECTURES):
            _link(n + 1)
        if n in (2, 5, 8, 12, 14):
            st.page_link("lectures/fourier/page.py", label="푸리에 변환 실험실", icon=":material/graphic_eq:")


def _header(lesson: Lesson, title: str, part: int):
    lec = course.lecture(lesson.number)
    video = escape(lec.video_url or course.PLAYLIST_URL)
    label = "원 강의" if lec.video_url else "원 강의 목록"
    duration = lec.video_length if lec.video_url else f"{lec.number}번째"
    st.html(
        f'<div class="l1-head sp-html"><div class="l1-meta"><div><strong>LECTURE {lec.number:02}</strong>'
        f"<span>{part:02} / {len(lesson.topics) + 1:02}</span></div>"
        f'<a href="{video}" target="_blank" rel="noopener noreferrer" title="{escape(lec.title)}">'
        f"<i></i>{label}<small>{duration}</small></a></div>"
        f"<h1>{escape(lesson.title if part == 1 else title)}</h1></div>"
    )
    if part == 1:
        st.markdown(lesson.lead)
    series_ui.downloads(lec.number)


@st.fragment
def _lab(topic: Topic, key: str):
    with ui.sim(topic.lab_title, key):
        topic.lab()


def _teach(lesson: Lesson, part: int):
    n = lesson.number
    key = f"l{n:02}-p{part}"
    topic = lesson.topics[part - 1]
    extra = module(n, "extras")
    series_ui.reading(n, part)
    if part == 1:
        ui.heading(topic.title, "개념")
    ui.key_idea(topic.idea, key)
    st.markdown(topic.theory)
    ui.try_it(topic.tasks, key, "결과를 예상하고 확인해 보세요")
    with st.expander("실험 전에 예측하기", icon=":material/lightbulb:"):
        quiz.ask(extra.PREDICT[part - 1])
    _lab(topic, key)
    ui.heading("식으로 확인하기", "수식")
    for i, line in enumerate(topic.steps, 1):
        st.markdown(f"**{i}.** {line}")
    ui.formula(topic.formula, key, symbols=topic.symbols)
    with ui.example("직접 계산해 보기", expanded=True):
        st.markdown(topic.example)
    series_ui.example(n, part)
    quiz.ask(topic.check)
    series_ui.links(n, part)
    with st.expander("조건을 바꿔 한 번 더 풀기"):
        quiz.quiz(extra.CHECKS[part - 1], f"extra_{n}_{part}")


def _review(lesson: Lesson):
    ui.heading("핵심 정리")
    for line in lesson.summary:
        st.markdown(f"- {line}")
    with st.expander("세 실험의 식과 기호 다시 보기", icon=":material/functions:"):
        for i, topic in enumerate(lesson.topics, 1):
            ui.formula(topic.formula, f"recap-{lesson.number}-{i}", topic.symbols, topic.title)
    ui.heading("종합 문제", "확인")
    series_ui.links(lesson.number, 4)
    quiz.quiz(lesson.questions, f"lec{lesson.number:02}_quiz")
    quiz.application(lesson.number)
    with st.expander("더 연습하기 · 추가 문제 10개"):
        quiz.quiz(module(lesson.number, "extras").FINAL, f"extra_{lesson.number}_final")


def render(lesson: Lesson):
    n = lesson.number
    choice = st.query_params.get("watch")
    if choice in {str(i) for i in range(1, 14)}:
        series_ui.watch(lesson, int(choice))
        return
    titles = [t.title for t in lesson.topics] + ["정리와 연습 문제"]
    active = next((i for i in range(1, len(titles) + 1) if st.query_params.get("part") == str(i)), 1)
    st.html(_CSS)
    st.html(
        '<style>[class*="st-key-l1-nav-"] button{height:auto;min-height:2.65rem;padding-block:.4rem}'
        '[class*="st-key-l1-nav-"] button p{white-space:normal;word-break:keep-all;text-align:left}</style>'
    )
    _sidebar(lesson, titles, active)
    _header(lesson, titles[active - 1], active)
    ui._scroll_to_top_if_requested()
    if active < len(titles):
        _teach(lesson, active)
    else:
        _review(lesson)
    with st.container(key="l1-pager", horizontal=True, horizontal_alignment="distribute"):
        if active > 1:
            st.button(
                titles[active - 2],
                icon=":material/arrow_back:",
                key=f"lec{n:02}_previous",
                on_click=_jump,
                args=(active - 1,),
            )
        else:
            _link(n - 1)
        if active < len(titles):
            st.button(
                titles[active],
                icon=":material/arrow_forward:",
                icon_position="right",
                type="primary",
                key=f"lec{n:02}_next",
                on_click=_jump,
                args=(active + 1,),
            )
        elif n < len(course.LECTURES):
            _link(n + 1)
        else:
            st.page_link("lectures/home.py", label="전체 강의로", icon=":material/home:")
    with st.expander("참고 자료", icon=":material/menu_book:"):
        st.caption("원 강의의 주제 순서에 따라 구성한 한국어 수업입니다. 실험에는 학습용 데이터를 사용합니다.")
        for label, url in lesson.references:
            st.markdown(f"- [{label}]({url})")
