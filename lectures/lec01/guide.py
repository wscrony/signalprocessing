"""Screen walkthrough for lecture one. Video and transcript share the same WebVTT file."""

from html import escape
from pathlib import Path

import streamlit as st

from sp import course
from sp.handouts import lecture_downloads

HERE = Path(__file__).parent
MEDIA = HERE.parents[1] / "assets" / "lecture01"
CAPTIONS = MEDIA / "guide.ko.vtt"
VIDEO = MEDIA / "guide.mp4"


def transcript(vtt: str) -> str:
    """Build chapter links and individual sentence links from our chaptered WebVTT."""
    parts = []
    chapter = ""
    for block in vtt.strip().split("\n\n")[1:]:
        header, _, body = block.partition("\n")
        if header.startswith("NOTE "):
            chapter = escape(header[5:])
            continue
        start = header.split(" --> ")[0]
        h, m, s = start.split(":")
        seconds = int(h) * 3600 + int(m) * 60 + float(s)
        clock = start[3:8]
        if chapter:
            parts.append(f'<h3><button data-time="{seconds}"><time>{clock}</time>{chapter}</button></h3>')
            chapter = ""
        sentence = escape(" ".join(body.splitlines()))
        parts.append(
            f'<button class="sentence" data-time="{seconds}"><time>{clock}</time><span>{sentence}</span></button>'
        )
    return "\n".join(parts)


st.html(HERE / "guide.css")
st.page_link("lectures/lec01/page.py", label="1강으로 돌아가기", icon=":material/arrow_back:")
st.html(
    '<div class="guide-title"><h1>화면으로 배우는 신호 처리</h1>'
    "<p>1강 &nbsp;·&nbsp; 5분 20초 &nbsp;·&nbsp; 한국어 AI 해설과 자막</p></div>"
)
vtt = CAPTIONS.read_text(encoding="utf-8")
with st.container(key="walkthrough"):
    player, panel = st.columns([2.1, 1], gap="medium")
    with player:
        # Korean captions are part of the frames, including in fullscreen on mobile.
        st.video(VIDEO, alt="심전도부터 연습 문제까지, 신호 처리 입문 화면 해설")
        st.html(
            '<div class="guide-tools"><button data-rewind>↶ 5초 전</button>'
            "<button data-repeat>이 문장 다시 듣기</button>"
            '<label>재생 속도 <select aria-label="재생 속도">'
            '<option value="0.75">0.75×</option><option value="1" selected>1×</option>'
            '<option value="1.25">1.25×</option><option value="1.5">1.5×</option>'
            "</select></label></div>"
        )
        lecture_downloads(course.lecture(1))
    with panel:
        html = (HERE / "guide.html").read_text(encoding="utf-8")
        st.html(html.replace("__TRANSCRIPT__", transcript(vtt)), unsafe_allow_javascript=True)
        st.download_button(
            "한국어 자막 받기",
            vtt.encode(),
            file_name="lecture-01.ko.vtt",
            mime="text/vtt",
            icon=":material/download:",
            on_click="ignore",
            width="stretch",
        )
