"""Interactive Fourier experiments with individual narrated lessons."""

import json
from html import escape
from pathlib import Path

import streamlit as st

from lectures.fourier import episodes, player

HERE = Path(__file__).parent


def set_view(name: str, number: int) -> None:
    st.query_params.update({"view": name, "lab": str(number)})


def switch_lesson() -> None:
    set_view("video", st.session_state["explorer_film"])


def watch(number: int) -> None:
    player.styles()
    with st.container(key="guide-nav", horizontal=True, vertical_alignment="center"):
        st.button("실험실", icon=":material/arrow_back:", on_click=set_view, args=("lab", number), type="tertiary")
        selected = st.selectbox(
            "실험별 해설 영상",
            list(range(1, len(episodes.TITLES) + 1)),
            index=number - 1,
            format_func=lambda i: f"{i:02}  {episodes.TITLES[i - 1]}",
            key="explorer_film",
            label_visibility="collapsed",
            width=206,
            on_change=switch_lesson,
        )
        label = "표본 8개로 직접 계산하기" if selected == 3 else "이 실험 해 보기"
        st.button(
            label, icon=":material/graphic_eq:", on_click=set_view, args=("steps" if selected == 3 else "lab", selected)
        )
        name = episodes.example(selected)
        st.download_button(
            "Python 예제",
            (player.MEDIA / (name + ".txt")).read_bytes(),
            file_name=name,
            mime="text/x-python",
            icon=":material/download:",
            on_click="ignore",
        )
    if selected == 3:
        player.watch("배열에서 푸리에 변환까지", winding=True)
    else:
        player.watch(episodes.TITLES[selected - 1], experiment=selected)


def lab(steps: bool, number: int) -> None:
    source = (HERE / "explorer.html").read_text(encoding="utf-8")
    theme = st.context.theme.type
    if theme in ("light", "dark"):
        source = source.replace('<html lang="ko">', f'<html lang="ko" data-theme="{theme}">', 1)
    start = "steps" if steps else str(number)
    media = escape(json.dumps(episodes.media_urls()))
    source = source.replace("<body>", f'<body data-start="{start}" data-media="{media}">', 1)

    st.html(HERE / "page.css")
    st.html(
        "<style>@media(max-width:540px){.st-key-fourier-nav button{min-width:0;padding:0 3px}"
        ".st-key-fourier-nav button p{font-size:13px}}"
        '@media(max-width:380px){.st-key-fourier-nav [data-testid="stIconMaterial"]{display:none}}'
        "</style>"
    )
    with st.container(key="fourier-nav", horizontal=True, vertical_alignment="center"):
        st.page_link("lectures/home.py", label="홈", icon=":material/arrow_back:")
        st.button(
            "영상 목록", icon=":material/playlist_play:", type="tertiary", on_click=set_view, args=("video", number)
        )
        st.page_link("lectures/fourier/page.py", label="기존 실험", icon=":material/graphic_eq:")
        st.page_link("lectures/lec01/fourier.py", label="Python 실습", icon=":material/code:")
    with st.container(key="fourier-simulator"):
        st.iframe(source, height=900, alt="푸리에 변환 실험실 · 7가지 시각화")


view = st.query_params.get("view")
param = st.query_params.get("lab", "")
default = 3 if view in ("steps", "video") else 1
current = int(param) if param in tuple(map(str, range(1, len(episodes.TITLES) + 1))) else default
if view == "video":
    watch(current)
else:
    lab(view == "steps", 3 if view == "steps" else current)
