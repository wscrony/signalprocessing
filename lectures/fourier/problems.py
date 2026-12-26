"""One video per exercise, with the same question numbers as the workbook."""

from dataclasses import dataclass

import streamlit as st

from lectures.fourier import player
from lectures.lec01 import fourier_lab as lab
from tools.notes.fourier_practice import PRACTICE, QUIZ, Problem


@dataclass(frozen=True)
class Exercise:
    key: str
    problem: Problem
    page: int
    topic: int

    @property
    def title(self) -> str:
        return ("Quiz " if self.key.startswith("q") else "Practice ") + self.key[1:]


EXERCISES = {}
for i, question in enumerate(PRACTICE, 1):
    code = f"p{i:02}"
    EXERCISES[code] = Exercise(code, question, 20 + (i - 1) // 3, {20: 18, 21: 9}.get(i, i))
for i, question in enumerate(QUIZ, 1):
    code = f"q{i:02}"
    EXERCISES[code] = Exercise(code, question, 27 + (i - 1) // 4, 19)


def render(key: str) -> None:
    item = EXERCISES[key]
    problem = item.problem
    topic = list(lab.LABS)[item.topic - 1]
    options = list(EXERCISES)
    index = options.index(key)
    player.styles()
    with st.container(key="guide-nav", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        with st.container(horizontal=True, width="content", gap="xsmall", vertical_alignment="center"):
            player.video_link(topic, label=f"강의 {item.topic:02}로")
            lab.link(topic, "이 주제 실습")
        with st.container(
            key="guide-switch", horizontal=True, width="content", vertical_alignment="center", gap="xsmall"
        ):
            if index:
                player.problem_link(options[index - 1], "이전", icon="chevron_left")
            with (
                st.popover(f"풀이 목록 · {len(options)}편", icon=":material/playlist_play:", key=f"solve-{key}"),
                st.container(key="guide-playlist"),
            ):
                page = None
                for code, entry in EXERCISES.items():
                    if entry.page != page:
                        page = entry.page
                        st.caption(f"{entry.title.split()[0]}　·　노트 {page}쪽")
                    st.page_link(
                        player.VIDEOS,
                        label=f"{code[1:]}　{entry.problem.title}",
                        query_params={"solve": code},
                        icon=":material/volume_up:" if code == key else ":material/play_circle:",
                        disabled=code == key,
                        width="stretch",
                    )
            if index + 1 < len(options):
                st.page_link(
                    player.VIDEOS,
                    query_params={"solve": options[index + 1]},
                    label="다음",
                    icon=":material/chevron_right:",
                    icon_position="right",
                )

    player.watch(problem.title, exercise=item)
    with st.container(key="solve-question"):
        st.markdown(f"**{item.title}　·　노트 {item.page}쪽**　{problem.kind}")
        st.text(problem.prompt)
        st.text(problem.data)
    with st.expander("정답과 손계산 확인하기"):
        st.write(problem.answer)
        st.write(problem.working)
    player.downloads()
