"""The Fourier transform simulator: one self-contained HTML page in a full-height frame."""

from pathlib import Path

import streamlit as st

from lectures.fourier import player
from lectures.lec01 import fourier_lab as lab

HERE = Path(__file__).parent
SIMULATOR = HERE / "simulator.html"


def simulator(theme: str | None) -> str:
    """The page follows the site's light or dark theme through ``data-theme``."""
    page = SIMULATOR.read_text(encoding="utf-8")
    intro = lab.assets(scoped=True) + "".join(
        lab.fragment(key, include_example=False) for key in ("clock", "code", "compare")
    )
    page = page.replace("<!-- PYTHON_LAB -->", intro)
    return page.replace('<html lang="ko">', f'<html lang="ko" data-theme="{theme}">', 1) if theme else page


st.html(HERE / "page.css")
with st.container(key="fourier-nav", horizontal=True, vertical_alignment="center"):
    st.page_link("lectures/home.py", label="홈", icon=":material/arrow_back:")
    st.page_link("lectures/fourier/guide.py", label="입문 영상", icon=":material/play_circle:")
    player.video_link(label="주제별 영상")
    player.problem_link("p01", "연습문제 풀이")
    lab.link(label="Python 실습")
with st.container(key="fourier-simulator"):
    st.iframe(simulator(st.context.theme.type), height=900, alt="퓨리에 변환 시뮬레이터")
