"""Interactive Fourier experiments and the narrated introduction to winding."""

from pathlib import Path

import streamlit as st

from lectures.fourier import player

HERE = Path(__file__).parent


def set_view(name: str) -> None:
    st.query_params["view"] = name


def watch() -> None:
    player.styles()
    with st.container(key="guide-nav", horizontal=True, vertical_alignment="center"):
        st.button("실험실", icon=":material/arrow_back:", on_click=set_view, args=("lab",), type="tertiary")
        st.button("표본 8개로 직접 계산하기", icon=":material/graphic_eq:", on_click=set_view, args=("steps",))
        st.download_button(
            "Python 예제",
            (player.MEDIA / "fourier_steps.py.txt").read_bytes(),
            file_name="fourier_steps.py",
            mime="text/x-python",
            icon=":material/download:",
            on_click="ignore",
        )
    player.watch("배열에서 푸리에 변환까지", winding=True)


def lab(steps: bool) -> None:
    source = (HERE / "explorer.html").read_text(encoding="utf-8")
    theme = st.context.theme.type
    if theme in ("light", "dark"):
        source = source.replace('<html lang="ko">', f'<html lang="ko" data-theme="{theme}">', 1)
    if steps:
        source = source.replace("<body>", '<body data-start="steps">', 1)

    st.html(HERE / "page.css")
    st.html(
        '<style>@media(max-width:540px){.st-key-fourier-nav button{min-width:0;padding:0 3px}'
        '.st-key-fourier-nav button p{font-size:13px}}'
        '@media(max-width:380px){.st-key-fourier-nav [data-testid="stIconMaterial"]{display:none}}'
        "</style>"
    )
    with st.container(key="fourier-nav", horizontal=True, vertical_alignment="center"):
        st.page_link("lectures/home.py", label="홈", icon=":material/arrow_back:")
        st.button("입문 영상", icon=":material/play_circle:", type="tertiary", on_click=set_view, args=("video",))
        st.page_link("lectures/fourier/page.py", label="기존 실험", icon=":material/graphic_eq:")
        st.page_link("lectures/lec01/fourier.py", label="Python 실습", icon=":material/code:")
    with st.container(key="fourier-simulator"):
        st.iframe(source, height=900, alt="푸리에 변환 실험실 · 7가지 시각화")


if st.query_params.get("view") == "video":
    watch()
else:
    lab(st.query_params.get("view") == "steps")
