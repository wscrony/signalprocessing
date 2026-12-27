"""Lecture companion. The PDF, hand calculation and selected video share an episode number."""

import re
from html import escape
from urllib.parse import quote

import streamlit as st

from sp import course, quiz, ui
from sp.captions import transcript
from sp.handouts import lecture_downloads
from sp.lesson import Lesson
from sp.quick_checks import PYTHON_CHECKS
from sp.series import ROOT, TERMS, Episode, board, demo_book, module, trace
from sp.source_topics import TOPICS

SHARED = ROOT / "lectures/lec01"
PLAYER = ROOT / "lectures/fourier"


def video_link(ep: Episode, label=None, *, current=False):
    st.page_link(
        course.lecture(ep.n).page,
        label=label or ep.label,
        query_params={"watch": str(ep.i)},
        icon=":material/volume_up:" if current else ":material/play_circle:",
        disabled=current,
    )


def playlist(n, current=None):
    with st.popover("영상 13편 + 보충", icon=":material/playlist_play:"):
        st.page_link(
            "lectures/source_lab.py", label="원 강의 보충 영상 · 실습 6개",
            query_params={"n": str(n)}, icon=":material/ondemand_video:",
        )
        st.caption("실험 · 수식 · Python · 노트 빈칸")
        for i, lab in enumerate(module(n, "walk").LABS, 1):
            video_link(Episode(n, i), f"{i}. {lab[0]}　·　노트 {i}쪽", current=i == current)
        st.divider()
        st.caption("문제별 손계산 풀이")
        for i in range(4, 14):
            ep = Episode(n, i)
            video_link(ep, f"{ep.label}　·　노트 {ep.page}쪽", current=i == current)


def downloads(n):
    lec = course.lecture(n)
    with st.container(horizontal=True, vertical_alignment="center", gap="xsmall"):
        lecture_downloads(lec)
        st.download_button(
            "파이썬 실습 노트북",
            demo_book(n),
            file_name=f"{lec.url_path}-practice.ipynb",
            mime="application/x-ipynb+json",
            icon=":material/code:",
            help="Jupyter에서 열고 위에서부터 순서대로 실행하세요. Python 3과 NumPy가 필요합니다.",
            on_click="ignore",
        )


def glossary(n):
    extra = module(n, "extras")
    for term, (name, explain) in zip(TERMS[n].split("|"), extra.GLOSSARY, strict=True):
        st.markdown(f"**{name}** ({term})　{explain}")


def reading(n, part):
    extra = module(n, "extras")
    sec, term, summary = TOPICS[n][part - 1]
    source = course.lecture(n).video_url
    with st.expander(f"원 강의에서 이어 보기 · {term}", icon=":material/smart_display:"):
        st.write(summary)
        st.markdown(f"[{term} · 원 강의 {sec // 60}:{sec % 60:02d}부터 보기]({source}&t={sec}s)")
    with st.expander("먼저 읽기 · 예시와 주요 용어", icon=":material/menu_book:"):
        st.write(extra.PRIMER)
        glossary(n)
    with st.container(horizontal=True, vertical_alignment="center"):
        video_link(Episode(n, part), module(n, "walk").LABS[part - 1][0] + " · 영상으로 따라 하기")
        playlist(n)
    st.caption(f"노트 {part}쪽 · 필기 6쪽　/　{extra.GOALS[part - 1]}")


def links(n, part):
    with st.container(horizontal=True, vertical_alignment="center"):
        if part == 4:
            playlist(n)
            for i in range(7, 14):
                video_link(Episode(n, i))
        else:
            video_link(Episode(n, part + 3), f"확인 문제 {part} · 손계산 풀이")


@st.fragment
def python_demo(n, i):
    _, _, _, code, _ = module(n, "walk").LABS[i - 1]
    current = st.select_slider("실행할 줄", options=list(range(1, len(code) + 1)), key=f"line-{n}-{i}")
    a, b = st.columns([1.3, 1])
    with a:
        lines = ["import numpy as np"] + [line for line, _ in code[:current]]
        st.code("\n".join(lines), language="python")
    with b:
        st.caption(f"{current}번째 줄 실행 결과")
        st.code(trace(n, i)[current - 1], language="text", wrap_lines=True)
    st.info(board(n, i)["formulas"][current - 1], icon=":material/functions:")
    st.markdown(code[current - 1][1])


def example(n, i, *, with_paper=True):
    term, question, steps, _, blank = module(n, "walk").LABS[i - 1]
    ui.heading(term, "영상 예제")
    st.code(board(n, i)["model"], language="text", wrap_lines=True)
    st.markdown(f"**{question}**")
    for j, line in enumerate(steps, 1):
        st.markdown(f"**{j}.** {line}")
    with st.container(border=True):
        st.markdown("**Python · 한 줄씩 따라가기**")
        st.caption("영상의 고정 입력으로 미리 실행한 결과입니다. 값을 바꿀 때는 위의 실습 노트북을 이용하세요.")
        python_demo(n, i)
    if with_paper:
        paper(n, i)


@st.fragment
def paper(n, i):
    blank = module(n, "walk").LABS[i - 1][-1]
    item = board(n, i)
    options = blank[1].split()
    st.markdown(f"**노트 6쪽 · 필기 {i}**")
    st.write(blank[0])
    pick = st.radio(
        "먼저 종이에 식을 적고 값을 골라 보세요.",
        range(3),
        index=None,
        format_func=lambda j: f"{'ABC'[j]}　{options[j]}",
        horizontal=True,
        key=f"paper-{n}-{i}",
        persist_state="session",
    )
    saved = f"paper-checked-{n}-{i}"
    if st.button("선택 확인", key=f"paper-submit-{n}-{i}", disabled=pick is None):
        st.session_state[saved] = pick
    if pick is not None and st.session_state.get(saved) == pick:
        if pick == item["answer"]:
            st.success(blank[0].replace("□", options[pick]))
            st.write(blank[2])
        else:
            st.info("첫 단계부터 다시 확인하세요. " + item["working"][0])
        with st.expander("계산 과정과 정답 확인"):
            for j, line in enumerate(item["working"], 1):
                st.write(f"{j}. {line}")
            st.write(blank[2])
    else:
        st.caption("답을 고르고 ‘선택 확인’을 누르면 손계산 풀이가 열립니다.")
    expr, prompt, result = PYTHON_CHECKS[n][i - 1]
    st.markdown("**Python으로 확인하기**　" + prompt)
    st.code(f"print({expr})", language="python")
    with st.expander("실행 결과와 비교하기"):
        st.write(result)


def _apply_settings(values):
    st.session_state.update(values)


@st.fragment
def replay(lesson, i):
    n = lesson.number
    item = board(n, i)
    topic = lesson.topics[i - 1]
    st.caption("버튼을 차례로 눌러 영상 속 설정을 불러오세요. 마지막 설정이 Python 예제와 같습니다.")
    with st.container(horizontal=True, gap="xsmall"):
        for j, step in enumerate(item["steps"]):
            st.button(
                f"{j}　{step['label']}",
                key=f"preset-{n}-{i}-{j}",
                on_click=_apply_settings,
                args=(step["values"],),
            )
    with ui.sim(topic.lab_title, f"l{n:02}-p{i}"):
        topic.lab()


def _panel(ep, title, vtt):
    pages = f"노트 {ep.page}쪽" + (" · 필기 6쪽" if ep.i <= 3 else "")
    sentences, duration = transcript(vtt)
    sentences = re.sub(
        r'(<button class="sentence" data-time="[\d.]+")(?=><time>[^<]+</time><span>(?:빈칸에 적기|직접 계산|출력 예상) · )',
        r'\1 data-write="true"',
        sentences,
    )
    html = (SHARED / "guide.html").read_text(encoding="utf-8")
    html = html.replace("</script>", (PLAYER / "writing.js").read_text(encoding="utf-8") + "</script>")
    art = (PLAYER / "wound.svg").read_text(encoding="utf-8").replace("#1b1730", "#66f4d9").replace("#c78f00", "#779ed3")
    tag = f"lab-series-{ep.slug}"
    display = escape(title)
    panel = (
        html.replace("1강 영상", display + " 영상")
        .replace("SIGNAL PROCESSING &nbsp; / &nbsp; __NUMBER__", f"LECTURE {ep.n:02}　/　{ep.label}　/　{pages}")
        .replace("__NUMBER__", tag)
        .replace("__ART__", quote(art))
        .replace("__COVER__", display)
        .replace("__TRANSCRIPT__", sentences)
    )
    st.html(
        f'<div class="guide-title"><h1><span>{ep.n:02}</span>{display}</h1>'
        f"<p>{ep.label}　·　{pages}　·　{duration}　·　한국어 AI 해설과 자막</p></div>"
    )
    if ep.i <= 3:
        st.caption("목차에서 Simulator 조작이나 원하는 Python 줄을 선택하세요. 영상 아래에서 같은 실험과 필기를 따라 할 수 있습니다.")
    with st.container(key=f"walkthrough-{tag}"):
        screen, side = st.columns([2.1, 1], gap="medium")
        with screen:
            st.video(ep.stem.with_suffix(".mp4"), alt=title + " 영상 해설")
            stop = (
                "손계산 전 멈춤</label><button data-write-next data-solve>먼저 풀기</button>"
                if ep.i > 3
                else "빈칸에서 멈춤</label><button data-write-next>필기 시작</button>"
            )
            st.html(
                '<div class="guide-tools"><button data-rewind>↶ 5초 전</button>'
                "<button data-repeat>이 문장 다시 듣기</button>"
                '<label>재생 속도 <select aria-label="재생 속도">'
                '<option value="0.75">0.75×</option><option value="1" selected>1×</option>'
                '<option value="1.25">1.25×</option><option value="1.5">1.5×</option>'
                '</select></label><label class="write-stop"><input type="checkbox" data-stop> ' + stop + "</div>"
            )
        with side:
            st.html(panel, unsafe_allow_javascript=True)
            st.download_button(
                "한국어 자막 받기",
                vtt.encode(),
                file_name=f"lecture-{ep.slug}.ko.vtt",
                mime="text/vtt",
                icon=":material/download:",
                on_click="ignore",
                width="stretch",
            )


def watch(lesson: Lesson, i: int):
    n = lesson.number
    ep = Episode(n, i)
    part = ep.page if i <= 6 else 4
    lec = course.lecture(n)
    st.html(SHARED / "guide.css")
    st.html(PLAYER / "guide.css")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.page_link(lec.page, label=f"{n}강 본문", query_params={"part": str(part)}, icon=":material/arrow_back:")
        playlist(n, current=i)
        if i > 1:
            video_link(Episode(n, i - 1), "이전 영상")
        if i < 13:
            video_link(Episode(n, i + 1), "다음 영상")
        else:
            st.page_link(lec.page, label="핵심 정리", query_params={"part": "summary"})
            if n < 14:
                video_link(Episode(n + 1, 1), f"{n + 1}강 시작")
    title = module(n, "walk").LABS[i - 1][0] if i <= 3 else f"{lec.short} · {ep.label} 풀이"
    track = ep.stem.with_suffix(".ko.vtt")
    if track.is_file() and ep.stem.with_suffix(".mp4").is_file():
        _panel(ep, title, track.read_text(encoding="utf-8"))
    else:
        st.warning("영상 파일을 읽을 수 없습니다. 아래에서 같은 예제의 계산 과정을 확인하세요.")
    downloads(n)
    if i <= 3:
        video_link(Episode(n, i + 3), f"확인 문제 {i} 풀이로 이동")
        with st.expander("Simulator · 영상과 같은 조건으로 실험하기"):
            replay(lesson, i)
        with st.expander("노트 6쪽 · 빈칸 직접 채우기"):
            paper(n, i)
        with st.expander("영상 속 예제와 Python 다시 보기"):
            example(n, i, with_paper=False)
    else:
        if i <= 12:
            quiz.ask(lesson.problems[i - 4])
        else:
            quiz.application(n)
        with st.expander("한 줄씩 손계산 확인하기"):
            for j, line in enumerate(module(n, "walk").STEPS[i - 4], 1):
                st.markdown(f"**{j}.** {line}")
