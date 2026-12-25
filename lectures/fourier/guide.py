"""Narrated walkthrough of the Fourier simulator with a synchronized transcript."""

from html import escape
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from lectures.lec01 import fourier_lab
from sp.captions import transcript

HERE = Path(__file__).parent
SHARED = HERE.parent / "lec01"  # the player panel and its style are the same as in lecture 1
MEDIA = HERE.parents[1] / "assets" / "fourier"
VIDEO = MEDIA / "guide.mp4"
SUBTITLES = MEDIA / "guide.ko.vtt"
TITLE = "퓨리에 변환, 원에 감아 이해하기"

st.html(SHARED / "guide.css")
st.html(HERE / "guide.css")
with st.container(key="guide-nav", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    st.page_link("lectures/fourier/page.py", label="시뮬레이터", icon=":material/arrow_back:")
    fourier_lab.link(label="Python 실습")
    st.page_link("lectures/home.py", label="홈", icon=":material/home:")

vtt = SUBTITLES.read_text(encoding="utf-8")
sentences, duration = transcript(vtt)
st.html(f'<div class="guide-title"><h1>{escape(TITLE)}</h1><p>{duration} &nbsp;·&nbsp; 한국어 AI 해설과 자막</p></div>')

with st.container(key="walkthrough-fourier"):
    player, panel = st.columns([2.1, 1], gap="medium")
    with player:
        st.video(VIDEO, alt="퓨리에 변환 영상 해설")
        st.html(
            '<div class="guide-tools"><button data-rewind>↶ 5초 전</button>'
            "<button data-repeat>이 문장 다시 듣기</button>"
            '<label>재생 속도 <select aria-label="재생 속도">'
            '<option value="0.75">0.75×</option><option value="1" selected>1×</option>'
            '<option value="1.25">1.25×</option><option value="1.5">1.5×</option>'
            "</select></label></div>"
        )
    with panel:
        html = (SHARED / "guide.html").read_text(encoding="utf-8")
        art = quote((HERE / "wound.svg").read_text(encoding="utf-8"))
        st.html(
            html.replace("1강 영상", "퓨리에 변환 영상")
            .replace("SIGNAL PROCESSING &nbsp; / &nbsp; __NUMBER__", "특별 시뮬레이터")
            .replace("__NUMBER__", "fourier")
            .replace("__ART__", art)
            .replace("__COVER__", "퓨리에 변환,<br>원에 감아 보기")
            .replace("__TRANSCRIPT__", sentences),
            unsafe_allow_javascript=True,
        )
        st.download_button(
            "한국어 자막 받기",
            vtt.encode(),
            file_name="fourier.ko.vtt",
            mime="text/vtt",
            icon=":material/download:",
            on_click="ignore",
            width="stretch",
        )
