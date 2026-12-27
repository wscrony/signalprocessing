"""Lecture 1. The URL keeps the original section names for existing bookmarks."""

from html import escape
from pathlib import Path

import streamlit as st

from lectures.lec01 import common as cm
from lectures.lec01 import (
    fourier_lab,
    s0_overview,
    s1_signal,
    s2_processing,
    s3_noise,
    s4_distortion,
    s5_extraction,
    s6_models,
    s7_math,
    s8_summary,
    s9_quiz,
)
from lectures.lec01.checkpoint import checkpoints
from lectures.lec01.videos import GUIDE, PREVIEW, SERIES
from sp import course, ui
from sp.handouts import lecture_downloads

LEC = course.lecture(1)
# Stable URL value, navigation label, material icon, page title, section.
PARTS = (
    (cm.OVERVIEW, "강의 개요", "space_dashboard", "신호 처리 입문", s0_overview),
    (cm.SIGNAL, "신호란 무엇일까?", "show_chart", "신호란 무엇일까?", s1_signal),
    (cm.PROCESSING, "신호 처리의 원리", "tune", "신호 처리의 원리", s2_processing),
    (cm.NOISE, "잡음 제거", "ecg_heart", "잡음 속 심장 박동 찾기", s3_noise),
    (cm.DISTORTION, "왜곡 보정", "filter_hdr", "흐린 사진과 메아리 되돌리기", s4_distortion),
    (cm.EXTRACTION, "정보 추출", "radar", "레이더로 거리와 속도 구하기", s5_extraction),
    (cm.MODEL, "모델의 역할", "model_training", "어떤 모델이 좋은 모델일까?", s6_models),
    (cm.MATH, "신호 처리의 수학", "function", "신호 처리의 수학", s7_math),
    (cm.SUMMARY, "핵심 정리", "menu_book", "핵심 개념과 공식", s8_summary),
    (cm.QUIZ, "연습 문제", "fact_check", "연습 문제", s9_quiz),
)
# Start of the corresponding explanation in the original lecture, in seconds.
CUES = {
    cm.SIGNAL: 42,
    cm.PROCESSING: 170,
    cm.NOISE: 276,
    cm.DISTORTION: 331,
    cm.EXTRACTION: 375,
    cm.MODEL: 473,
    cm.MATH: 677,
    cm.SUMMARY: 744,
}
GROUPS = {0: "기초 개념", 3: "응용 실험", 6: "이론과 복습"}


def current_part() -> int:
    labels = [part[0] for part in PARTS]
    requested = st.query_params.get(cm.KEY, cm.OVERVIEW)
    # A jump button changes session_state before rerunning the script. Otherwise
    # respect a freshly opened link, including the browser's back button.
    state = st.session_state
    if cm.KEY not in state or state.get("_l1_last") == state[cm.KEY]:
        state[cm.KEY] = requested if requested in labels else cm.OVERVIEW
    label = state[cm.KEY] if state[cm.KEY] in labels else cm.OVERVIEW
    state["_l1_last"] = state[cm.KEY] = label
    if requested != label:
        if label == cm.OVERVIEW:
            del st.query_params[cm.KEY]
        else:
            st.query_params[cm.KEY] = label
    return labels.index(label)


def sidebar(index: int) -> None:
    with st.sidebar:
        st.page_link("lectures/home.py", label="전체 강의", icon=":material/arrow_back:")
        st.html('<div class="l1-brand"><span>01</span>신호 처리 입문</div>')
        for i, (label, title, icon, _, _) in enumerate(PARTS):
            if i in GROUPS:
                st.html(f'<div class="l1-group">{GROUPS[i]}</div>')
            st.button(
                title,
                icon=f":material/{icon}:",
                key=f"l1-nav-{i}",
                width="stretch",
                on_click=ui._goto,
                args=(cm.KEY, label),
                type="primary" if index == i else "tertiary",
            )
        fourier_lab.link()


def header(index: int) -> None:
    sub = "약 90분 &nbsp;·&nbsp; 10개 주제" if index == 0 else f"신호 처리 입문 &nbsp; / &nbsp; {index + 1:02d} of 10"
    seconds = CUES.get(PARTS[index][0])
    url = LEC.video_url
    if seconds is not None:
        url += f"&t={seconds}s"
    timing = f"{seconds // 60:02d}:{seconds % 60:02d}부터" if seconds is not None else LEC.video_length
    jump = st.session_state.pop("_sp_scroll_top", False)
    # Attach the effect to the changing title. Two identical script-only blocks
    # on consecutive page changes would otherwise be reused by Streamlit.
    effect = (
        """
    <script>
    requestAnimationFrame(() => {
      const main = document.querySelector('[data-testid="stMain"]');
      if (main) main.scrollTo({top:0,behavior:"instant"});
      if (matchMedia('(max-width: 768px)').matches) {
        const close = document.querySelector('[data-testid="stSidebarCollapseButton"] button');
        if (close && close.getBoundingClientRect().right > 0) close.click();
      }
    });
    </script>"""
        if jump
        else ""
    )
    st.html(
        f"""
    <div class="l1-head sp-html">
      <div class="l1-meta">
        <div><strong>LECTURE 01</strong><span>{sub}</span></div>
        <a href="{escape(url)}" target="_blank" rel="noopener noreferrer"
           title="Barry Van Veen · {LEC.title} ({timing})"><i></i>원 강의 보기<small>{timing}</small></a>
      </div>
      <h1>{PARTS[index][3]}</h1>
      {"<p>심전도, 사진, 레이더를 직접 다루며 신호에서 원하는 정보를 꺼내는 법을 배웁니다.</p>" if index == 0 else ""}
    </div>{effect}""",
        unsafe_allow_javascript=jump,
    )


def pager(index: int) -> None:
    with st.container(key="l1-pager", horizontal=True, horizontal_alignment="distribute"):
        if index:
            st.button(
                PARTS[index - 1][1],
                icon=":material/arrow_back:",
                key=f"lec01_prev_{index}",
                on_click=ui._goto,
                args=(cm.KEY, PARTS[index - 1][0]),
            )
        if index + 1 < len(PARTS):
            st.button(
                PARTS[index + 1][1] if index else "첫 개념부터 시작하기",
                icon=":material/arrow_forward:",
                icon_position="right",
                type="primary",
                key=f"lec01_next_{index}",
                on_click=ui._goto,
                args=(cm.KEY, PARTS[index + 1][0]),
            )
        else:
            ui.jump_button("강의 개요로", cm.KEY, cm.OVERVIEW, "l1-return")
            st.page_link(
                course.lecture(2).page, label="2강 · 신호 처리의 역사",
                icon=":material/arrow_forward:", query_params={"part": "overview"},
            )


st.html(Path(__file__).with_name("lesson.css"))
active = current_part()
sidebar(active)
header(active)
with st.container(key="l1-guide", horizontal=True, vertical_alignment="center", gap="small"):
    episode = SERIES[active]
    label = {
        cm.OVERVIEW: f"주제별 영상 강의 · {len(SERIES)}편",
        cm.QUIZ: "사이트 Quiz 풀이",
    }.get(episode.section, "이 주제 영상 보기")
    st.page_link(GUIDE, label=label, icon=":material/play_circle:", query_params={"topic": episode.topic})
    if episode.section == cm.OVERVIEW:
        st.page_link(GUIDE, label="5분 미리보기", icon=":material/preview:", query_params={"topic": PREVIEW.topic})
    elif episode.section == cm.QUIZ:
        st.page_link(GUIDE, label="노트 문제 풀이", icon=":material/playlist_play:", query_params={"topic": "11"})
    if episode.section in (cm.OVERVIEW, cm.DISTORTION):
        fourier_lab.link()
    lecture_downloads(LEC)
checkpoints(active)
PARTS[active][-1].render()
pager(active)
ui.footer(
    f'참고 강의 &nbsp; Barry Van Veen, <a href="{course.PLAYLIST_URL}" target="_blank" rel="noopener">'
    "Introduction and Background</a> · 별도 표기가 없는 실험은 학습용 합성 데이터를 사용합니다."
)
