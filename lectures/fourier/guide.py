"""The original narrated overview of the Fourier transform simulator."""

import streamlit as st

from lectures.fourier import player
from lectures.lec01 import fourier_lab

player.styles()
with st.container(key="guide-nav", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    st.page_link("lectures/fourier/page.py", label="시뮬레이터", icon=":material/arrow_back:")
    st.page_link("lectures/fourier/discovery.py", label="발견 강의와 필기노트", icon=":material/school:")
    player.video_link(label=f"Fourier Lab · 주제별 영상 {len(fourier_lab.LABS)}편")
    fourier_lab.link(label="Python 실습")
    st.page_link("lectures/home.py", label="홈", icon=":material/home:")
player.watch("퓨리에 변환, 원에 감아 이해하기")
