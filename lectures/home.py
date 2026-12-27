"""Home: what the site is, a first hands-on moment, and the course outline."""

from __future__ import annotations

import html

import streamlit as st

from lectures.lec01 import common as cm
from sp import course, dsp, theme, ui
from sp.handouts import course_downloads

FIRST = course.lecture(1)
POSTER = "assets/fourier/poster.jpg"


@st.fragment
def _hero_demo() -> None:
    with ui.sim("먼저 한 번 만져 보세요", "hero"):
        M = st.slider("이웃한 값 몇 개를 평균 낼까요? (M)", 1, 41, 1, 2, key="home_m", persist_state="session")
        t, s, x, _ = cm.ecg_case(sigma=0.12, seed=3, duration=2.6)
        y = dsp.moving_average(x, M)
        fig = theme.figure(height=300, xtitle="시간 (s)", ytitle="전압 (mV)")
        theme.line(fig, t, x, "측정한 ECG", theme.RAW, width=1, unit="mV")
        theme.line(fig, t, y, f"{M}개씩 평균 낸 결과", theme.OUT, unit="mV")
        fig.update_yaxes(range=[-0.7, 1.4])
        theme.show(fig, "home_plot")
        sl = slice(cm.ECG_MARGIN, -cm.ECG_MARGIN)
        snr = dsp.snr_db(s[sl], y[sl])
        if M == 1:
            note = "심전도(ECG)를 측정한 예입니다. 슬라이더를 오른쪽으로 옮기면 잔잔한 잡음이 줄어듭니다."
        elif M <= 11:
            note = f"신호 대 잡음비(SNR)는 {snr:.1f} dB입니다. 더 많은 값을 평균 내면 뾰족한 봉우리는 어떻게 될까요?"
        else:
            note = (
                f"평균을 내면 잡음과 함께 뾰족한 봉우리도 낮아집니다. 신호 대 잡음비는 {snr:.1f} dB입니다. "
                "1강에서 어떤 길이가 적절한지 비교합니다."
            )
        st.caption(note)


def _syllabus() -> str:
    rows = []
    for lec in course.LECTURES:
        if lec.ready:
            label = "신호 처리 입문" if lec.number == 1 else lec.short
            start = lec.url_path if lec.number == 1 else f"{lec.url_path}?part=overview"
            title = f'<a href="{start}" target="_self">{html.escape(label)}</a>'
            title += f'<div class="sp-topic">{html.escape(lec.title)}</div>'
            topics = f'<div class="sp-topic">{html.escape(lec.topics)}</div>'
            state, cls = "공부할 수 있음", "open"
            if lec.number > 1:
                state = f'<a href="{lec.url_path}?watch=1" target="_self" aria-label="{lec.number}강 영상 보기">영상 13편</a>'

        else:
            title, topics, state, cls = html.escape(lec.title), "", "준비 중", ""
        rows.append(
            f'<tr class="{cls}"><td class="n">{lec.number}</td><td>{title}{topics}</td>'
            f'<td class="d">{lec.video_length}</td><td class="sp-state">{state}</td></tr>'
        )
    return (
        '<table class="sp-syllabus sp-html"><thead><tr><th>강</th><th>제목</th>'
        '<th class="d">원 강의 길이</th><th>학습 자료</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table>"
    )


left, right = st.columns([1, 1.05], gap="large", vertical_alignment="center")
with left:
    st.html(
        '<div class="sp-hero sp-html">'
        '<h1>만지면서 배우는 <span class="sp-nowrap">signal processing</span></h1>'
        '<p class="sp-lead">개념을 읽고, 수식을 한 줄씩 유도하고, 예제를 풀고, simulator에서 값을 직접 바꿔 가며 '
        "확인하는 학습 사이트입니다. 강의 영상을 한 번 보는 것으로는 남지 않던 것들이, 손으로 움직여 보면 남습니다.</p>"
        "</div>"
    )
    if st.button(
        f"{FIRST.number}강 {FIRST.title} 시작하기", type="primary", icon=":material/play_arrow:", key="home_start"
    ):
        st.switch_page(FIRST.page)
with right:
    _hero_demo()

st.space("medium")
with st.container(horizontal=True, vertical_alignment="center"):
    st.page_link("lectures/lec02/page.py", query_params={"part": "overview"}, label="2강 · 신호 처리의 역사", icon=":material/history_edu:")
    st.page_link("lectures/lec07/page.py", query_params={"part": "overview"}, label="7강 · 시스템의 성질", icon=":material/tune:")
    st.page_link("lectures/lec11/page.py", query_params={"part": "overview"}, label="11강 · 임펄스 응답", icon=":material/graphic_eq:")

ui.heading("한 강의를 공부하는 순서")
st.markdown(
    "먼저 강의 노트를 열어 예측을 적어 보세요. 2~14강에는 같은 계산을 코드로 확인할 파이썬 실습 노트북도 있습니다.\n\n"
    "1. **개념** 무엇을 왜 하는지 그림과 함께 읽습니다. 결론을 먼저 보고 세부로 들어갑니다.\n"
    "2. **실험** 결과를 예상하고 슬라이더를 움직입니다. 그림에서 예상과 다른 점을 찾아보세요.\n"
    "3. **수식** 기호가 무엇을 뜻하는지 확인하고, 계산을 한 단계씩 따라갑니다.\n"
    "4. **예제** 작은 숫자로 처음부터 끝까지 손으로 풉니다.\n"
    "5. **확인 문제와 종합 문제** 답을 채점하고 해설을 읽습니다. 틀렸다면 실험에서 조건 하나를 바꿔 확인하세요."
)

ui.heading("특별 시뮬레이터")
art, words = st.columns([1, 1.05], gap="large", vertical_alignment="center")
with art:
    st.image(POSTER, alt="신호를 원에 감아 무게중심을 재는 퓨리에 변환 그림")
with words:
    st.markdown(
        "**퓨리에 변환**\n\n신호를 원에 감고 무게중심을 재면 숨은 주파수가 드러납니다. "
        "감는 속도를 직접 바꾸고, 소리에서 고음을 지우고, 역변환과 DFT까지 그림과 함께 유도합니다."
    )
    st.page_link(
        "lectures/fourier/discovery.py",
        label="푸리에 변환을 처음부터 발견하기 · 영상과 필기노트",
        icon=":material/school:",
    )
    st.page_link("lectures/fourier/page.py", label="시뮬레이터 열기", icon=":material/graphic_eq:")
    st.page_link("lectures/fourier/explorer.py", label="푸리에 변환 실험실 · 7가지 실험", icon=":material/waves:")
    st.page_link("lectures/fourier/guide.py", label="영상 해설 보기", icon=":material/play_circle:")

ui.heading("강의 목록")
st.markdown(
    f"순서는 Barry Van Veen 교수의 공개 강의 시리즈 [Introduction and Background]({course.PLAYLIST_URL})를 따릅니다. "
    "2~14강에는 강의마다 실험 영상 3편과 문제별 풀이 영상 10편이 있습니다. 강의 제목을 누르면 개요에서 실험, 핵심 정리, 연습 문제로 이동할 수 있습니다."
)
st.markdown(
    "**원본 대조 보충편**　각 강의에 보충 영상 1편과 실습 6개를 더했습니다. "
    "원 강의에서 예제가 나온 시각을 찾고, 보충 노트에 직접 계산한 다음 Python으로 확인하세요."
)
course_downloads()
st.html(_syllabus())

ui.footer(
    "이 사이트의 설명, 예제, simulator는 각 강의의 주제를 직접 실험하며 공부할 수 있도록 새로 구성한 것입니다. "
    f'원 강의는 <a href="{course.PLAYLIST_URL}" target="_blank" rel="noopener">YouTube 재생목록</a>에서 볼 수 있습니다. '
    f'소스 코드는 <a href="{course.REPO_URL}" target="_blank" rel="noopener">GitHub</a>에 있습니다.'
)
