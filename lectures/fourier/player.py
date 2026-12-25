"""Shared playback, transcripts and downloads for the Fourier introduction and labs."""

from html import escape
from pathlib import Path
from urllib.parse import quote

import streamlit as st

from lectures.lec01 import fourier_lab as lab
from sp.captions import seconds, transcript

HERE = Path(__file__).parent
SHARED = HERE.parent / "lec01"
MEDIA = HERE.parents[1] / "assets" / "fourier"
FILES = MEDIA / "lab"
VIDEOS = "lectures/fourier/videos.py"
GROUPS = {0: "시계에서 코드로", 4: "회전에서 수식으로", 9: "시간과 크기", 14: "계산과 응용"}


def video_link(topic: str = "clock", *, label: str) -> None:
    st.page_link(VIDEOS, label=label, icon=":material/playlist_play:", query_params={"lab": topic})


def materials(number: int) -> None:
    """Match the shared workbook and solution sheet to the currently selected topic."""
    exercise_page = 20 + (number - 1) // 3
    extra = "　Quiz 27–28쪽" if number == len(lab.LABS) else ""
    st.caption(f"필기 {number}쪽　연습문제 {number}번은 {exercise_page}쪽{extra}")
    with st.container(horizontal=True, gap="xsmall", key="lecture-downloads"):
        for name, label, mime in (
            ("notes.pdf", "강의 노트 PDF", "application/pdf"),
            ("solutions.pdf", "정답과 풀이 PDF", "application/pdf"),
            (f"{number:02}.py.txt", "영상 예제 .py", "text/x-python"),
        ):
            path = FILES / name
            if path.is_file():
                st.download_button(
                    label,
                    path.read_bytes(),
                    file_name=f"fourier-lab-{name.removesuffix('.txt')}",
                    mime=mime,
                    icon=":material/download:",
                    on_click="ignore",
                )


def styles() -> None:
    st.html(SHARED / "guide.css")
    st.html(HERE / "guide.css")


def code_transcript(vtt: str, sentences: str, source: str) -> str:
    """Each Python chapter cue explains one executable line. Keep its original seek button."""
    anchors = []
    recording = False
    for block in vtt.strip().split("\n\n"):
        if block.startswith("NOTE "):
            recording = block.startswith("NOTE Python")
        elif recording:
            stamp = block.partition(" --> ")[0]
            anchors.append(f'<button class="sentence" data-time="{seconds(stamp)}"><time>{stamp[3:8]}</time>')
    lines = [line for line in source.splitlines() if line.strip()]
    if len(lines) != len(anchors) or any(anchor not in sentences for anchor in anchors):
        return sentences  # Don't suggest incorrect timestamps for a partially updated episode.
    for i, (anchor, line) in enumerate(zip(anchors, lines), 1):
        code = f'<code class="lab-statement" data-line="{i}">{escape(line)}</code>'
        sentences = sentences.replace(anchor, anchor + code, 1)
    return sentences


def watch(title: str, *, number: int | None = None, question: str = "") -> None:
    """Load only this episode. The video contains captions, with a separate clickable WebVTT transcript."""
    stem = MEDIA / "guide" if number is None else FILES / f"{number:02}"
    video = stem.with_suffix(".mp4")
    subtitles = stem.with_suffix(".ko.vtt")
    if not video.is_file() or not subtitles.is_file():
        st.warning("영상 또는 자막을 찾지 못했습니다. 잠시 후 다시 열어 주세요.")
        if number:
            materials(number)
        return
    vtt = subtitles.read_text(encoding="utf-8")
    sentences, duration = transcript(vtt)
    if number is None:
        tag, kicker, prefix = "fourier", "특별 시뮬레이터", ""
        cover, filename = "퓨리에 변환,<br>원에 감아 보기", "fourier.ko.vtt"
    else:
        tag, prefix = f"lab-{number:02}", f"<span>{number:02}</span>"
        kicker = f"FOURIER LAB &nbsp; / &nbsp; {number:02} of {len(lab.LABS)}"
        cover = escape(question or title).replace("\n", "<br>")
        filename = f"fourier-lab-{number:02}.ko.vtt"
        source = stem.with_suffix(".py.txt")
        if source.is_file():
            sentences = code_transcript(vtt, sentences, source.read_text(encoding="utf-8"))
    st.html(
        f'<div class="guide-title"><h1>{prefix}{escape(title)}</h1>'
        f"<p>{duration} &nbsp;·&nbsp; 한국어 AI 해설과 자막</p></div>"
    )

    with st.container(key=f"walkthrough-{tag}"):
        screen, panel = st.columns([2.1, 1], gap="medium")
        with screen:
            st.video(video, alt=f"{title} 영상 해설")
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
            if 'class="lab-statement"' in sentences:
                html = html.replace(
                    '<button aria-pressed="false" data-view="chapters">',
                    '<button aria-pressed="false" data-view="python" title="코드 한 줄을 누르면 설명을 재생합니다">Python</button>'
                    '<button aria-pressed="false" data-view="chapters">',
                )
            art = (HERE / "wound.svg").read_text(encoding="utf-8")
            if number:
                art = art.replace("#1b1730", "#66f4d9").replace("#c78f00", "#779ed3")
            st.html(
                html.replace("1강 영상", f"{escape(title)} 영상")
                .replace("SIGNAL PROCESSING &nbsp; / &nbsp; __NUMBER__", kicker)
                .replace("__NUMBER__", tag)
                .replace("__ART__", quote(art))
                .replace("__COVER__", cover)
                .replace("__TRANSCRIPT__", sentences),
                unsafe_allow_javascript=True,
            )
            st.download_button(
                "한국어 자막 받기",
                vtt.encode(),
                file_name=filename,
                mime="text/vtt",
                icon=":material/download:",
                on_click="ignore",
                width="stretch",
            )
    if number:
        materials(number)
