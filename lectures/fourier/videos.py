"""One Fourier Lab video per simulator, with a bookmarkable topic and a shared workbook."""

import streamlit as st

from lectures.fourier import player, problems
from lectures.lec01 import fourier_lab as lab

# The player cover asks the opening question. The page title retains the simulator name.
QUESTIONS = {
    "clock": "시계의 한 바퀴는\n몇 시간일까요?",
    "code": "두 번째 점은\n왜 아래에 찍힐까요?",
    "compare": "세 봉우리는\n어디에 모일까요?",
    "sweep": "속도를 훑으면 왜\n봉우리가 생길까요?",
    "euler": "회전을 한 줄로\n표현하는 방법",
    "formula": "점 하나와 적분은\n어떻게 다를까요?",
    "why": "주파수가 맞으면\n왜 더해질까요?",
    "offset": "평균 높이를 빼면\n무엇이 바뀔까요?",
    "linear": "두 신호를 합치면\n좌표도 더해질까요?",
    "sum": "점을 더 많이 찍으면\n평균이 달라질까요?",
    "time": "관찰 시간을\n두 배로 늘리면?",
    "phase": "크기가 같은데\n방향이 다른 이유는?",
    "limit": "짧은 신호의 봉우리는\n왜 넓을까요?",
    "inverse": "화살표 네 개로\n사각파 만들기",
    "dft": "3 Hz는 FFT의\n몇 번째 칸일까요?",
    "mix": "마이크가 한순간에\n읽는 값은?",
    "edit": "어느 봉우리를\n줄여야 할까요?",
    "image": "세로줄 하나가\n사진의 밝기를\n얼마나 바꿀까요?",
    "quiz": "같은 결과가 왜\n세 가지 숫자로 보일까요?",
}

solve = st.query_params.get("solve", "")
if solve in problems.EXERCISES:
    problems.render(solve)
    st.stop()

topics = list(lab.LABS)
topic = st.query_params.get("lab", topics[0])
if topic not in lab.LABS:
    topic = topics[0]
index = topics.index(topic)
review = st.query_params.get("mode") == "review"


def params(key: str) -> dict[str, str]:
    return {"lab": key, "mode": "review"} if review else {"lab": key}


def adjacent(key: str, *, forward: bool) -> None:
    st.page_link(
        player.VIDEOS,
        query_params=params(key),
        label="다음" if forward else "이전",
        icon=":material/chevron_right:" if forward else ":material/chevron_left:",
        icon_position="right" if forward else "left",
        help=lab.LABS[key],
    )


player.styles()
with st.container(key="guide-nav", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    with st.container(horizontal=True, vertical_alignment="center", width="content", gap="xsmall"):
        lab.link(topic, "이 주제 실습")
        player.problem_link(f"p{index + 1:02}", "연습문제 풀이")
        st.page_link(
            player.VIDEOS,
            query_params={"lab": topic} if review else {"lab": topic, "mode": "review"},
            label="상세 강의로" if review else "짧은 복습 영상",
            icon=":material/school:" if review else ":material/fast_forward:",
        )
    with st.container(key="guide-switch", horizontal=True, width="content", vertical_alignment="center", gap="xsmall"):
        if index:
            adjacent(topics[index - 1], forward=False)
        with (
            st.popover(f"영상 목록 · {len(topics)}편", icon=":material/playlist_play:", key=f"lab-list-{topic}"),
            st.container(key="guide-playlist"),
        ):
            for i, key in enumerate(topics):
                if i in player.GROUPS:
                    st.caption(player.GROUPS[i])
                st.page_link(
                    player.VIDEOS,
                    label=f"{i + 1:02}　{lab.LABS[key]}",
                    query_params=params(key),
                    icon=":material/volume_up:" if key == topic else ":material/play_circle:",
                    help=QUESTIONS[key].replace("\n", " "),
                    disabled=key == topic,
                    width="stretch",
                )
        if index + 1 < len(topics):
            adjacent(topics[index + 1], forward=True)

player.watch(lab.LABS[topic], number=index + 1, question=QUESTIONS[topic], review=review)
with st.container(horizontal=True, gap="small", vertical_alignment="center"):
    st.page_link("lectures/fourier/guide.py", label="Fourier 입문 영상", icon=":material/play_circle:")
    st.page_link("lectures/fourier/page.py", label="전체 시뮬레이터", icon=":material/graphic_eq:")
    st.page_link("lectures/home.py", label="홈", icon=":material/home:")
